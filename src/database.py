# database.py
"""SQL Server bağlantısı ve sorgu yardımcıları.

Bağlantı ayarları .env dosyasından okunur (yoksa varsayılanlar kullanılır):
  DB_SERVER=localhost\\sqlexpress
  DB_NAME=dismanagerDB
  DB_DRIVER=ODBC Driver 17 for SQL Server
"""
import os
from contextlib import contextmanager
from pathlib import Path


class Session:
    """Tek bir bağlantı üzerindeki sorgular. `with db.session() as s:` ile kullanılır;
    blok hatasız biterse kaydedilir (commit), hata olursa geri alınır (rollback)."""

    def __init__(self, connection, dialect="mssql"):
        self.connection = connection
        self.cursor = connection.cursor()
        self.dialect = dialect

    def _params(self, params):
        return tuple(params)

    def fetch_all(self, sql, params=()):
        self.cursor.execute(sql, self._params(params))
        if self.cursor.description is None:
            return []
        columns = [c[0] for c in self.cursor.description]
        return [dict(zip(columns, row)) for row in self.cursor.fetchall()]

    def fetch_one(self, sql, params=()):
        rows = self.fetch_all(sql, params)
        return rows[0] if rows else None

    def scalar(self, sql, params=()):
        row = self.fetch_one(sql, params)
        return None if row is None else next(iter(row.values()))

    def execute(self, sql, params=()):
        self.cursor.execute(sql, self._params(params))
        return self.cursor.rowcount

    def insert(self, table, values, pk=None):
        """Satır ekler. pk verilirse oluşan kimlik (IDENTITY) değerini döndürür."""
        columns = ", ".join(f"[{c}]" for c in values)
        marks = ", ".join("?" for _ in values)
        if pk is None:
            self.execute(f"INSERT INTO [{table}] ({columns}) VALUES ({marks})", values.values())
            return None
        if self.dialect == "mssql":
            sql = f"INSERT INTO [{table}] ({columns}) OUTPUT INSERTED.[{pk}] VALUES ({marks})"
        else:
            sql = f"INSERT INTO [{table}] ({columns}) VALUES ({marks}) RETURNING [{pk}]"
        self.cursor.execute(sql, self._params(values.values()))
        return int(self.cursor.fetchone()[0])


class Database:
    dialect = "mssql"

    def __init__(self):
        self.server = os.getenv("DB_SERVER", r"localhost\sqlexpress")
        self.database = os.getenv("DB_NAME", "dismanagerDB")
        self.driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

        self.connect_string = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"Trusted_Connection=yes;"
        )
        self.master_connect = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE=master;"
            f"Trusted_Connection=yes;"
        )

    def connect(self):
        import pyodbc
        return pyodbc.connect(self.connect_string)

    @contextmanager
    def session(self):
        connection = self.connect()
        session = Session(connection, self.dialect)
        try:
            yield session
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create_database(self, script_path=None):
        """script.sql dosyasını çalıştırır: veritabanını ve tabloları kurar.
        DİKKAT: mevcut tabloları silip yeniden oluşturur."""
        import pyodbc
        path = Path(script_path or Path(__file__).resolve().parent.parent / "script.sql")
        text = path.read_text(encoding="utf-8-sig")
        batches, current = [], []
        for line in text.splitlines():
            if line.strip().upper() == "GO":
                if current:
                    batches.append("\n".join(current))
                current = []
            else:
                current.append(line)
        if current and "".join(current).strip():
            batches.append("\n".join(current))
        try:
            with pyodbc.connect(self.master_connect, autocommit=True) as connect:
                cursor = connect.cursor()
                for batch in batches:
                    if batch.strip():
                        cursor.execute(batch)
            print(f"Veritabanı hazır: {self.database} ({len(batches)} parça çalıştı)")
        except Exception as error:
            print(f"Create Database: {error}")
            raise

    def ensure_ready(self):
        """Sunucu açılırken çağrılır. Veritabanı ya da tablolar yoksa script.sql'i çalıştırır.
        Varsa VERİLERE DOKUNMAZ; yalnızca sonradan eklenen tablo ve kayıtları ekler."""
        import pyodbc
        with pyodbc.connect(self.master_connect, autocommit=True) as connect:
            exists = connect.cursor().execute("SELECT DB_ID(?)", self.database).fetchone()[0]
        if exists is None:
            self.create_database()
            return "Veritabanı ilk kez kuruldu."
        with self.session() as s:
            if s.scalar("SELECT OBJECT_ID(N'dbo.USERS') AS [id]") is None:
                needs_script = True
            else:
                needs_script = False
                for sql in _MIGRATIONS:
                    s.execute(sql)
        if needs_script:
            self.create_database()
            return "Tablolar ilk kez kuruldu."
        return "Veritabanı hazır, kayıtlı veriler korundu."


# Var olan veritabanına sonradan eklenenler. Her biri tekrar çalışsa da zararsız.
_MIGRATIONS = [
    """IF OBJECT_ID(N'dbo.USER_SESSIONS') IS NULL
BEGIN
    CREATE TABLE [dbo].[USER_SESSIONS](
        [sessionID] [int] IDENTITY(1,1) NOT NULL,
        [userID] [int] NOT NULL,
        [token_hash] [char](64) NOT NULL,
        [create_date] [datetime2] NULL CONSTRAINT [DF_USER_SESSIONS_create_date] DEFAULT (sysdatetime()),
        [last_used] [datetime2] NULL,
        CONSTRAINT [PK_USER_SESSIONS] PRIMARY KEY CLUSTERED ([sessionID] ASC),
        CONSTRAINT [UQ_USER_SESSIONS_token_hash] UNIQUE ([token_hash]),
        CONSTRAINT [FK_USER_SESSIONS_USERS_userID] FOREIGN KEY([userID])
            REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
    )
END""",
    """IF NOT EXISTS (SELECT 1 FROM [dbo].[HAZARD_TYPES] WHERE [hazard_code] = 'fire')
    INSERT INTO [dbo].[HAZARD_TYPES] ([hazard_code], [hazard_name]) VALUES ('fire', N'Yangın')""",
]


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    Database().create_database()
