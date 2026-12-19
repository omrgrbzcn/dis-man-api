"""Veritabanı şemasının tek kaynağı.
Buradan hem SQL Server betiği (script.sql) hem test için SQLite şeması üretilir."""

NOW = "__now__"

# Sütun: (ad, tip, boş olabilir mi, varsayılan)
# tip: 'id' = IDENTITY birincil anahtar
TABLES = []


def table(name, columns, pk=None, fks=(), uniques=(), checks=()):
    TABLES.append(dict(name=name, columns=columns, pk=pk, fks=list(fks),
                       uniques=list(uniques), checks=list(checks)))


def col(name, typ, null=True, default=None):
    return dict(name=name, type=typ, null=null, default=default)


def fk(cols, ref, ref_cols, cascade=False):
    return dict(cols=cols, ref=ref, ref_cols=ref_cols, cascade=cascade)


# --- Sözlük (lookup) tabloları ---
table("USER_TYPES", [col("user_typesID", "id"), col("user_type", "varchar(50)")])
table("DISASTERS", [
    col("disasterID", "id"),
    col("disaster_code", "varchar(20)", False),
    col("disaster_name", "nvarchar(50)"),
    col("disaster_desc", "nvarchar(100)"),
], uniques=[["disaster_code"]])
table("AGE_GROUPS", [
    col("age_groupID", "id"),
    col("age_group_code", "varchar(20)", False),
    col("age_group_name", "nvarchar(50)", False),
], uniques=[["age_group_code"]])
table("FAMILY_STATUSES", [
    col("statusID", "id"),
    col("status_code", "varchar(20)", False),
    col("status_name", "nvarchar(50)", False),
], uniques=[["status_code"]])
table("FAMILY_PLANS", [
    col("planID", "id"),
    col("plan_code", "varchar(30)", False),
    col("plan_name", "nvarchar(50)", False),
], uniques=[["plan_code"]])
table("ILLNESSES", [col("illnessID", "id"), col("illnes_desc", "nvarchar(50)")])
table("MEDICINES", [col("medID", "id"), col("med_desc", "nvarchar(50)")])
table("REC_ADDRESS_TYPES", [
    col("rec_address_typeID", "id"),
    col("rec_address_type_name", "nvarchar(50)", False),
])
table("USER_SKILLS", [
    col("skillID", "id"),
    col("skill_name", "nvarchar(50)"),
    col("skill_desc", "nvarchar(100)"),
    col("needs_cert", "bit", False, 0),
])
table("EQUIPMENT", [col("equipmentID", "id"), col("equipment_name", "nvarchar(50)", False)])
table("HAZARD_TYPES", [
    col("hazard_typeID", "id"),
    col("hazard_code", "varchar(30)", False),
    col("hazard_name", "nvarchar(50)", False),
], uniques=[["hazard_code"]])
table("NEED_STATUSES", [
    col("need_statusID", "id"),
    col("status_code", "varchar(20)", False),
    col("status_name", "nvarchar(50)", False),
], uniques=[["status_code"]])
table("REPORT_TYPES", [
    col("report_typeID", "id"),
    col("disasterID", "int", False),
    col("report_code", "varchar(30)", False),
    col("report_title", "nvarchar(50)", False),
    col("report_subtitle", "nvarchar(100)"),
    col("is_urgent", "bit", False, 0),
    col("is_safe", "bit", False, 0),
], fks=[fk(["disasterID"], "DISASTERS", ["disasterID"])],
    uniques=[["disasterID", "report_code"]])

# --- Kullanıcı ---
table("USERS", [
    col("userID", "id"),
    col("user_typesID", "int", False, 1),
    col("username", "nvarchar(50)", False),
    col("phone", "nvarchar(20)", False),
    col("passwordHash", "char(60)", False),
    col("mail", "nvarchar(100)"),
    col("is_active", "bit", False, 1),
    col("create_date", "datetime2", True, NOW),
    col("update_date", "datetime2"),
], fks=[fk(["user_typesID"], "USER_TYPES", ["user_typesID"])], uniques=[["phone"]])

table("RECOVERY_ADDRESSES", [
    col("rec_addressID", "id"),
    col("rec_address_typeID", "int", False),
    col("userID", "int", False),
    col("rec_address_name", "nvarchar(50)"),
    col("city", "nvarchar(50)"),
    col("district", "nvarchar(50)"),
    col("quarter", "nvarchar(50)"),
    col("street", "nvarchar(50)"),
    col("building", "nvarchar(50)"),
    col("floor", "nvarchar(50)"),
    col("door_number", "nvarchar(50)"),
    col("address_decs", "nvarchar(250)"),
    col("update_date", "datetime2", True, NOW),
], fks=[fk(["rec_address_typeID"], "REC_ADDRESS_TYPES", ["rec_address_typeID"]),
        fk(["userID"], "USERS", ["userID"], cascade=True)])

table("USER_LOCATIONS", [
    col("locationID", "id"),
    col("userID", "int", False),
    col("latitude", "decimal(9,6)", False),
    col("longitude", "decimal(9,6)", False),
    col("accuracy_m", "int"),
    col("recorded_at", "datetime2", False, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)])

table("USER_ILLNESSES", [col("userID", "int", False), col("illnessID", "int", False)],
      pk=["userID", "illnessID"],
      fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
           fk(["illnessID"], "ILLNESSES", ["illnessID"])])

table("USER_MEDICINES", [
    col("user_medID", "id"),
    col("userID", "int", False),
    col("medID", "int", False),
    col("dose", "nvarchar(100)"),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
        fk(["medID"], "MEDICINES", ["medID"])])

table("PETS", [
    col("petID", "id"),
    col("userID", "int", False),
    col("pet_name", "nvarchar(50)"),
    col("pet_kind", "nvarchar(50)"),
    col("pet_note", "nvarchar(100)"),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)])

# --- Aile ---
table("FAMILY", [
    col("familyID", "id"),
    col("userID", "int", False),
    col("family_name", "nvarchar(50)", False),
    col("relation", "nvarchar(50)"),
    col("family_phone", "nvarchar(20)"),
    col("family_have_phone", "bit", False, 1),
    col("is_verified", "bit", False, 0),
    col("linked_userID", "int"),
    col("age_groupID", "int", False, 1),
    col("lives_with_me", "bit", False, 1),
    col("statusID", "int", False, 1),
    col("planID", "int", False, 1),
    col("status_note", "nvarchar(250)"),
    col("status_updated_by", "nvarchar(100)"),
    col("status_updated_at", "datetime2"),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
        fk(["linked_userID"], "USERS", ["userID"]),
        fk(["age_groupID"], "AGE_GROUPS", ["age_groupID"]),
        fk(["statusID"], "FAMILY_STATUSES", ["statusID"]),
        fk(["planID"], "FAMILY_PLANS", ["planID"])])

table("FAMILY_ILLNESSES", [col("familyID", "int", False), col("illnessID", "int", False)],
      pk=["familyID", "illnessID"],
      fks=[fk(["familyID"], "FAMILY", ["familyID"], cascade=True),
           fk(["illnessID"], "ILLNESSES", ["illnessID"])])

table("PHONE_VERIFICATIONS", [
    col("verificationID", "id"),
    col("userID", "int", False),
    col("phone", "nvarchar(20)", False),
    col("code_hash", "char(60)", False),
    col("expires_at", "datetime2", False),
    col("is_used", "bit", False, 0),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)])

# --- Gönüllü ---
table("VOLUNTEERS", [
    col("userID", "int", False),
    col("is_active", "bit", False, 1),
    col("is_available", "bit", False, 1),
    col("night_ok", "bit", False, 0),
    col("radius_km", "int", False, 2),
    col("helped_count", "int", False, 0),
    col("join_date", "datetime2", True, NOW),
], pk=["userID"], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)],
    checks=["[radius_km] BETWEEN 1 AND 10"])

table("VOLUNTEER_SKILLS", [
    col("userID", "int", False),
    col("skillID", "int", False),
    col("cert_status", "varchar(20)", False, "none"),
    col("cert_file", "nvarchar(255)"),
    col("cert_updated_at", "datetime2"),
], pk=["userID", "skillID"],
    fks=[fk(["userID"], "VOLUNTEERS", ["userID"], cascade=True),
         fk(["skillID"], "USER_SKILLS", ["skillID"])],
    checks=["[cert_status] IN ('none','pending','verified')"])

table("VOLUNTEER_EQUIPMENT", [col("userID", "int", False), col("equipmentID", "int", False)],
      pk=["userID", "equipmentID"],
      fks=[fk(["userID"], "VOLUNTEERS", ["userID"], cascade=True),
           fk(["equipmentID"], "EQUIPMENT", ["equipmentID"])])

table("HELP_CALLS", [
    col("callID", "id"),
    col("requester_userID", "int"),
    col("title", "nvarchar(100)", False),
    col("call_desc", "nvarchar(250)"),
    col("skillID", "int"),
    col("latitude", "decimal(9,6)", False),
    col("longitude", "decimal(9,6)", False),
    col("call_status", "varchar(20)", False, "open"),
    col("accepted_userID", "int"),
    col("create_date", "datetime2", True, NOW),
    col("accepted_at", "datetime2"),
    col("completed_at", "datetime2"),
], fks=[fk(["requester_userID"], "USERS", ["userID"]),
        fk(["accepted_userID"], "USERS", ["userID"]),
        fk(["skillID"], "USER_SKILLS", ["skillID"])],
    checks=["[call_status] IN ('open','accepted','completed','cancelled')"])

table("CALL_DISMISSALS", [col("userID", "int", False), col("callID", "int", False)],
      pk=["userID", "callID"],
      fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
           fk(["callID"], "HELP_CALLS", ["callID"], cascade=True)])

# --- Afet anı ve sonrası bildirimleri ---
table("QUICK_REPORTS", [
    col("reportID", "id"),
    col("userID", "int", False),
    col("report_typeID", "int", False),
    col("latitude", "decimal(9,6)"),
    col("longitude", "decimal(9,6)"),
    col("is_cancelled", "bit", False, 0),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
        fk(["report_typeID"], "REPORT_TYPES", ["report_typeID"])])

table("NEED_REQUESTS", [
    col("needID", "id"),
    col("userID", "int", False),
    col("item_name", "nvarchar(50)", False),
    col("quantity", "int", False, 1),
    col("note", "nvarchar(250)"),
    col("need_statusID", "int", False, 1),
    col("latitude", "decimal(9,6)"),
    col("longitude", "decimal(9,6)"),
    col("create_date", "datetime2", True, NOW),
    col("update_date", "datetime2"),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True),
        fk(["need_statusID"], "NEED_STATUSES", ["need_statusID"])],
    checks=["[quantity] > 0"])

table("HAZARDS", [
    col("hazardID", "id"),
    col("userID", "int"),
    col("hazard_typeID", "int", False),
    col("latitude", "decimal(9,6)", False),
    col("longitude", "decimal(9,6)", False),
    col("confirmations", "int", False, 1),
    col("is_active", "bit", False, 1),
    col("create_date", "datetime2", True, NOW),
    col("resolved_at", "datetime2"),
], fks=[fk(["userID"], "USERS", ["userID"]),
        fk(["hazard_typeID"], "HAZARD_TYPES", ["hazard_typeID"])])

table("FLOOD_REPORTS", [
    col("flood_reportID", "id"),
    col("userID", "int", False),
    col("water_level", "varchar(20)", False),
    col("is_rising", "bit", False, 0),
    col("note", "nvarchar(250)"),
    col("latitude", "decimal(9,6)"),
    col("longitude", "decimal(9,6)"),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)],
    checks=["[water_level] IN ('ankle','knee','waist','impassable')"])

table("TRIAGE_RESULTS", [
    col("triageID", "id"),
    col("userID", "int", False),
    col("triage_level", "varchar(20)", False),
    col("note", "nvarchar(500)"),
    col("latitude", "decimal(9,6)"),
    col("longitude", "decimal(9,6)"),
    col("create_date", "datetime2", True, NOW),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)],
    checks=["[triage_level] IN ('red','yellow','green','critical')"])

# --- Hazırlık ---
table("USER_BAG_ITEMS", [
    col("userID", "int", False),
    col("item_code", "varchar(50)", False),
    col("is_packed", "bit", False, 0),
    col("expiry_date", "date"),
    col("update_date", "datetime2", True, NOW),
], pk=["userID", "item_code"], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)])

table("USER_PREP", [
    col("userID", "int", False),
    col("prep_code", "varchar(30)", False),
    col("completed_at", "datetime2", True, NOW),
], pk=["userID", "prep_code"], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)])


# --- Oturum ("Beni hatırla") ---
table("USER_SESSIONS", [
    col("sessionID", "id"),
    col("userID", "int", False),
    col("token_hash", "char(64)", False),
    col("create_date", "datetime2", True, NOW),
    col("last_used", "datetime2"),
], fks=[fk(["userID"], "USERS", ["userID"], cascade=True)], uniques=[["token_hash"]])


# --- Başlangıç verileri ---
SEEDS = [
    ("USER_TYPES", ["user_typesID", "user_type"], [(1, "user"), (2, "admin"), (3, "officer")]),
    ("DISASTERS", ["disasterID", "disaster_code", "disaster_name", "disaster_desc"], [
        (1, "earthquake", "Deprem", "Deprem öncesi, anı ve sonrası"),
        (2, "flood", "Sel", "Sel ve su baskını"),
        (3, "fire", "Yangın", "Orman ve bina yangını"),
    ]),
    ("AGE_GROUPS", ["age_groupID", "age_group_code", "age_group_name"], [
        (1, "adult", "Yetişkin"), (2, "child", "Çocuk"), (3, "baby", "Bebek"), (4, "elderly", "Yaşlı"),
    ]),
    ("FAMILY_STATUSES", ["statusID", "status_code", "status_name"], [
        (1, "unknown", "Durum bilinmiyor"), (2, "safe", "Güvende"),
        (3, "noPhone", "Telefonu yanında değil"), (4, "needsHelp", "Yardım gerekiyor"),
    ]),
    ("FAMILY_PLANS", ["planID", "plan_code", "plan_name"], [
        (1, "none", "Henüz karar yok"), (2, "stayHome", "Evde kalıyor"),
        (3, "goToGathering", "Toplanma alanına gidiyor"), (4, "goToRelative", "Akrabaya gidiyor"),
        (5, "needsPickup", "Alınması gerekiyor"),
    ]),
    ("ILLNESSES", ["illnessID", "illnes_desc"], [
        (1, "Diyabet"), (2, "Kalp hastalığı"), (3, "Yüksek tansiyon"), (4, "Astım / KOAH"),
        (5, "Epilepsi"), (6, "Böbrek hastalığı (diyaliz)"), (7, "Ciddi alerji"),
        (8, "Hareket kısıtlılığı"), (9, "Görme engeli"), (10, "İşitme engeli"), (11, "Hamilelik"),
    ]),
    ("REC_ADDRESS_TYPES", ["rec_address_typeID", "rec_address_type_name"],
     [(1, "ev"), (2, "iş"), (3, "okul")]),
    ("USER_SKILLS", ["skillID", "skill_name", "skill_desc", "needs_cert"], [
        (1, "Ehliyetli Sürücü", "Sürücü", 0),
        (2, "Tercüman", "Tercüman / işaret dili", 0),
        (3, "Sağlık Çalışanı", "Sağlık Çalışanı", 1),
        (4, "Arama Kurtarma", "Arama Kurtarma", 1),
        (5, "KPR", "Kalp Masajı", 1),
        (6, "İlk Yardım", "İlk Yardım", 1),
        (7, "Psikolojik Destek", "Psikolojik ilk yardım", 0),
        (8, "Elektrik / Gaz Ustası", "Elektrik ve gaz tesisatı", 0),
    ]),
    ("EQUIPMENT", ["equipmentID", "equipment_name"], [
        (1, "İlk yardım çantası"), (2, "El feneri"), (3, "Araç"), (4, "Kriko / levye"),
        (5, "Jeneratör"), (6, "Battaniye"),
    ]),
    ("HAZARD_TYPES", ["hazard_typeID", "hazard_code", "hazard_name"], [
        (1, "roadCollapse", "Yol çöktü"), (2, "gasLeak", "Gaz kaçağı"),
        (3, "powerLine", "Kopan elektrik teli"), (4, "damagedBuilding", "Hasarlı bina"),
        (5, "flooding", "Su birikintisi"), (6, "fire", "Yangın"),
    ]),
    ("NEED_STATUSES", ["need_statusID", "status_code", "status_name"], [
        (1, "received", "Talep alındı"), (2, "onTheWay", "Yola çıktı"),
        (3, "delivered", "Teslim edildi"), (4, "resolved", "İhtiyaç giderildi"),
    ]),
    ("REPORT_TYPES", ["report_typeID", "disasterID", "report_code", "report_title",
                      "report_subtitle", "is_urgent", "is_safe"], [
        (1, 1, "safe", "Binadan çıktım", "Güvendeyim", 0, 1),
        (2, 1, "trapped", "Sıkıştım", "Enkaz altındayım", 1, 0),
        (3, 1, "collapsed", "Bina yıkıldı", "Bulunduğum bina", 1, 0),
        (4, 1, "injured", "Yaralıyım", "Tıbbi yardım lazım", 1, 0),
        (5, 1, "someone_trapped", "Biri enkaz altında", "Yakınımda ses var", 1, 0),
        (6, 1, "gas_fire", "Gaz kaçağı ya da yangın", "Çevremde", 0, 0),
        (7, 2, "safe", "Güvendeyim", "Yüksek bir yerdeyim", 0, 1),
        (8, 2, "water_trapped", "Suyla mahsur kaldım", "Çıkamıyorum", 1, 0),
        (9, 2, "car_trapped", "Araçta mahsurum", "Su yükseliyor", 1, 0),
        (10, 2, "injured", "Yaralıyım", "Tıbbi yardım lazım", 1, 0),
        (11, 2, "rising", "Su yükseliyor", "Bulunduğum sokakta", 0, 0),
        (12, 3, "safe", "Güvendeyim", "Yangından uzaktayım", 0, 1),
        (13, 3, "fire_trapped", "Yangının içinde kaldım", "Çıkış yok", 1, 0),
        (14, 3, "smoke", "Dumandan etkilendim", "Nefes almakta zorlanıyorum", 1, 0),
        (15, 3, "injured", "Yaralıyım", "Tıbbi yardım lazım", 1, 0),
        (16, 3, "approaching", "Yangın yaklaşıyor", "Evime ya da sokağıma", 0, 0),
    ]),
    ("HELP_CALLS", ["callID", "title", "call_desc", "skillID", "latitude", "longitude", "call_status"], [
        (1, "Bilinç kaybı", "Yaşlı bir kişi yere düştü, cevap vermiyor (örnek)", 5, 40.7591, 30.3631, "open"),
        (2, "Kanayan yaralı", "Kolunda derin bir kesik var (örnek)", 6, 40.7612, 30.3668, "open"),
        (3, "Enkaz altında ses", "Az hasarlı binanın girişinde (örnek)", 4, 40.7695, 30.3702, "open"),
        (4, "Panik atak", "Toplanma alanında genç bir kadın (örnek)", 7, 40.7768, 30.3790, "open"),
    ]),
]

FK_ORDER = [t["name"] for t in TABLES]


# ---------------------------------------------------------------------------
# SQL Server (T-SQL)
# ---------------------------------------------------------------------------

def _tsql_value(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "N'" + str(v).replace("'", "''") + "'"


def _tsql_default(v):
    if v == NOW:
        return "(sysdatetime())"
    if isinstance(v, int):
        return f"(({v}))"
    return "('" + v + "')"


def to_tsql(db_name="dismanagerDB"):
    out = []
    w = out.append
    w("/* ============================================================")
    w("   dismanagerDB - Afet yönetimi uygulaması veritabanı")
    w("   SQL Server Express için. SSMS'te açıp tamamını çalıştırın (F5).")
    w("   Veritabanı yoksa oluşturur; tablolar varsa önce siler.")
    w("   ============================================================ */")
    w("USE [master]")
    w("GO")
    w(f"IF DB_ID(N'{db_name}') IS NULL CREATE DATABASE [{db_name}]")
    w("GO")
    w(f"USE [{db_name}]")
    w("GO")
    w("SET ANSI_NULLS ON")
    w("GO")
    w("SET QUOTED_IDENTIFIER ON")
    w("GO")
    w("")
    w("/* ---------- Eski tabloları sil (önce yabancı anahtarlar) ---------- */")
    w("DECLARE @sql NVARCHAR(MAX) = N'';")
    w("SELECT @sql += N'ALTER TABLE ' + QUOTENAME(OBJECT_SCHEMA_NAME(parent_object_id)) + N'.'"
      " + QUOTENAME(OBJECT_NAME(parent_object_id)) + N' DROP CONSTRAINT ' + QUOTENAME(name) + N';'")
    w("FROM sys.foreign_keys;")
    w("EXEC sp_executesql @sql;")
    w("GO")
    for t in reversed(TABLES):
        w(f"DROP TABLE IF EXISTS [dbo].[{t['name']}]")
    w("DROP TABLE IF EXISTS [dbo].[PROFILES]")
    w("GO")
    w("")
    w("/* ---------- Tablolar ---------- */")
    for t in TABLES:
        name = t["name"]
        lines = []
        pk = t["pk"]
        for c in t["columns"]:
            if c["type"] == "id":
                lines.append(f"\t[{c['name']}] [int] IDENTITY(1,1) NOT NULL")
                pk = pk or [c["name"]]
                continue
            typ = c["type"]
            if "(" in typ:
                base, rest = typ.split("(", 1)
                typ_sql = f"[{base}]({rest}"
            else:
                typ_sql = f"[{typ}]"
            line = f"\t[{c['name']}] {typ_sql} {'NULL' if c['null'] else 'NOT NULL'}"
            if c["default"] is not None:
                line += f" CONSTRAINT [DF_{name}_{c['name']}] DEFAULT {_tsql_default(c['default'])}"
            lines.append(line)
        pk_cols = ", ".join(f"[{p}] ASC" for p in pk)
        lines.append(f"\tCONSTRAINT [PK_{name}] PRIMARY KEY CLUSTERED ({pk_cols})")
        for u in t["uniques"]:
            lines.append(f"\tCONSTRAINT [UQ_{name}_{'_'.join(u)}] UNIQUE ({', '.join(f'[{x}]' for x in u)})")
        for i, ch in enumerate(t["checks"], 1):
            lines.append(f"\tCONSTRAINT [CK_{name}_{i}] CHECK ({ch})")
        w(f"CREATE TABLE [dbo].[{name}](")
        w(",\n".join(lines))
        w(") ON [PRIMARY]")
        w("GO")
    w("")
    w("/* ---------- Yabancı anahtarlar ---------- */")
    for t in TABLES:
        for f in t["fks"]:
            cname = f"FK_{t['name']}_{f['ref']}_{'_'.join(f['cols'])}"
            cols = ", ".join(f"[{c}]" for c in f["cols"])
            rcols = ", ".join(f"[{c}]" for c in f["ref_cols"])
            on = " ON DELETE CASCADE" if f["cascade"] else ""
            w(f"ALTER TABLE [dbo].[{t['name']}] WITH CHECK ADD CONSTRAINT [{cname}] "
              f"FOREIGN KEY({cols}) REFERENCES [dbo].[{f['ref']}] ({rcols}){on}")
    w("GO")
    w("")
    w("/* ---------- Başlangıç verileri ---------- */")
    for tname, cols, rows in SEEDS:
        w(f"SET IDENTITY_INSERT [dbo].[{tname}] ON")
        for r in rows:
            vals = ", ".join(_tsql_value(v) for v in r)
            w(f"INSERT [dbo].[{tname}] ({', '.join(f'[{c}]' for c in cols)}) VALUES ({vals})")
        w(f"SET IDENTITY_INSERT [dbo].[{tname}] OFF")
        w("GO")
    w("")
    return "\r\n".join(out) + "\r\n"


# ---------------------------------------------------------------------------
# SQLite (yalnızca testler için)
# ---------------------------------------------------------------------------

def to_sqlite():
    stmts = []
    for t in TABLES:
        lines = []
        pk = t["pk"]
        for c in t["columns"]:
            if c["type"] == "id":
                lines.append(f"[{c['name']}] INTEGER PRIMARY KEY AUTOINCREMENT")
                pk = None
                continue
            line = f"[{c['name']}] {c['type'].upper()} {'NULL' if c['null'] else 'NOT NULL'}"
            d = c["default"]
            if d == NOW:
                line += " DEFAULT CURRENT_TIMESTAMP"
            elif isinstance(d, int):
                line += f" DEFAULT {d}"
            elif d is not None:
                line += f" DEFAULT '{d}'"
            lines.append(line)
        if pk:
            lines.append(f"PRIMARY KEY ({', '.join(f'[{p}]' for p in pk)})")
        for u in t["uniques"]:
            lines.append(f"UNIQUE ({', '.join(f'[{x}]' for x in u)})")
        for ch in t["checks"]:
            lines.append(f"CHECK ({ch})")
        for f in t["fks"]:
            on = " ON DELETE CASCADE" if f["cascade"] else ""
            lines.append(f"FOREIGN KEY ({', '.join(f'[{c}]' for c in f['cols'])}) REFERENCES "
                         f"[{f['ref']}] ({', '.join(f'[{c}]' for c in f['ref_cols'])}){on}")
        stmts.append(f"CREATE TABLE [{t['name']}] (\n  " + ",\n  ".join(lines) + "\n);")
    for tname, cols, rows in SEEDS:
        for r in rows:
            ph = ", ".join("?" for _ in r)
            stmts.append((f"INSERT INTO [{tname}] ({', '.join(f'[{c}]' for c in cols)}) VALUES ({ph})", r))
    return stmts


if __name__ == "__main__":
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    (root / "script.sql").write_text(to_tsql(), encoding="utf-8-sig", newline="")
    print("script.sql yazıldı:", len(TABLES), "tablo")
