#database.py
import pyodbc
import bcrypt

class Database:
    def __init__(self):
        self.server = r'localhost\sqlexpress'
        self.database = 'dismanagerDB'

        self.connect_string = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"Trusted_Connection=yes;"
        )
        self.master_connect = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={self.server};"
            f"DATABASE=master;"
            f"Trusted_Connection=yes;"
        )
    def create_database(self):
        try:
            with pyodbc.connect(self.master_connect, autocommit=True) as connect:
                cursor = connect.cursor() 
                cursor.execute(f"SELECT db_id('{self.database}')")
        except Exception as error:
            print(f"Create Database: {error}")
