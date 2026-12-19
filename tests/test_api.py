"""Uçtan uca test: SQL Server yerine geçici bir SQLite veritabanıyla tüm uçları dener."""
import os
import sqlite3
import sys
import tempfile
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
os.environ["API_KEY"] = "test-key"

import database  # noqa: E402
import schema  # noqa: E402


class SqliteSession(database.Session):
    def _params(self, params):
        out = []
        for p in params:
            if isinstance(p, bool):
                p = int(p)
            elif isinstance(p, (datetime, date)):
                p = p.isoformat()
            out.append(p)
        return tuple(out)


class SqliteDatabase(database.Database):
    dialect = "sqlite"
    path = Path(tempfile.mkdtemp()) / "test.db"

    def connect(self):
        c = sqlite3.connect(self.path)
        c.execute("PRAGMA foreign_keys = ON")
        return c

    @contextmanager
    def session(self):
        connection = self.connect()
        s = SqliteSession(connection, "sqlite")
        try:
            yield s
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def build_db():
    c = sqlite3.connect(SqliteDatabase.path)
    for stmt in schema.to_sqlite():
        if isinstance(stmt, tuple):
            c.execute(*stmt)
        else:
            c.execute(stmt)
    c.commit()
    c.close()


database.Database = SqliteDatabase
build_db()

from fastapi.testclient import TestClient  # noqa: E402

import main_api  # noqa: E402

client = TestClient(main_api.app)
H = {"X-API-KEY": "test-key"}


def call(method, url, expected=200, **kw):
    r = getattr(client, method)(url, headers=H, **kw)
    assert r.status_code == expected, f"{method.upper()} {url} -> {r.status_code}: {r.text}"
    return r.json()


def test_all():
    # Anahtar kontrolü
    assert client.get("/").status_code == 200
    assert client.get("/lookups").status_code == 401
    assert client.get("/lookups", headers={"X-API-KEY": "yanlis"}).status_code == 401

    lk = call("get", "/lookups")
    assert len(lk["report_types"]) == 16 and len(lk["skills"]) == 8

    # Kayıt / giriş
    u = call("post", "/auth/register", 201, json={"username": "emir", "phone": "0555 111 22 33", "password": "123456"})
    uid = u["userID"]
    assert u["phone"] == "05551112233"
    call("post", "/auth/register", 409, json={"username": "x", "phone": "+90 555 111 22 33", "password": "123456"})
    call("post", "/auth/register", 422, json={"username": "x", "phone": "123", "password": "123456"})
    call("post", "/auth/login", 200, json={"phone": "5551112233", "password": "123456"})
    call("post", "/auth/login", 401, json={"phone": "05551112233", "password": "yanlis1"})

    # Beni hatırla: oturum anahtarı
    assert "token" not in call("post", "/auth/login", json={"phone": "05551112233", "password": "123456"})
    remembered = call("post", "/auth/login", json={"phone": "05551112233", "password": "123456", "remember": True})
    token = remembered["token"]
    assert call("post", "/auth/session", json={"token": token})["userID"] == uid
    call("post", "/auth/logout", json={"token": token})
    call("post", "/auth/session", 401, json={"token": token})

    # CORS (Flutter web) ve sağlık ucu
    pre = client.options("/auth/login", headers={"Origin": "http://localhost:5555",
                                                 "Access-Control-Request-Method": "POST",
                                                 "Access-Control-Request-Headers": "x-api-key,content-type"})
    assert pre.status_code == 200 and pre.headers["access-control-allow-origin"] == "http://localhost:5555"
    assert client.get("/health").json()["database"] == "ok"

    # Profil
    call("post", f"/users/{uid}/address", json={"address_desc": "Kemalpaşa Mah. 12. Sk. No 4 D 3, Serdivan"})
    a = call("post", f"/users/{uid}/address", json={"address_desc": "Yeni adres", "city": "Sakarya"})
    assert a["address_desc"] == "Yeni adres" and a["city"] == "Sakarya"
    ill = call("post", f"/users/{uid}/illnesses", json={"names": ["Diyabet", "Diyabet", "Migren"]})
    assert [i["illnes_desc"] for i in ill] == ["Diyabet", "Migren"]
    meds = call("post", f"/users/{uid}/medicines", 201, json={"name": "İnsülin", "dose": "sabah 10 ünite"})
    call("post", f"/users/{uid}/pets", 201, json={"name": "Pamuk", "kind": "kedi"})
    call("post", f"/users/{uid}/location", 201, json={"latitude": 40.7600, "longitude": 30.3640})
    p = call("get", f"/users/{uid}")
    assert p["address"]["address_desc"] == "Yeni adres" and len(p["pets"]) == 1 and p["last_location"]
    call("get", "/users/9999", 404)

    # Aile: telefonsuz bebek ve kodla doğrulanan anne
    baby = call("post", f"/users/{uid}/family", 201, json={
        "name": "Ela", "relation": "kızı", "age_group": "baby", "illnesses": ["Ciddi alerji"]})
    assert baby["family_have_phone"] in (0, False) and baby["illnesses"] == ["Ciddi alerji"]
    call("post", f"/users/{uid}/family", 422, json={"name": "Ayşe", "relation": "Anne", "phone": "05552223344"})
    code = call("post", f"/users/{uid}/family/send-code", 201, json={"phone": "05552223344"})
    call("post", f"/users/{uid}/family", 400, json={
        "name": "Ayşe", "relation": "Anne", "phone": "05552223344",
        "verification_id": code["verification_id"], "code": "0000" if code["demo_code"] != "0000" else "1111"})
    mom = call("post", f"/users/{uid}/family", 201, json={
        "name": "Ayşe", "relation": "Anne", "phone": "0555 222 33 44", "age_group": "elderly",
        "verification_id": code["verification_id"], "code": code["demo_code"]})
    assert mom["is_verified"] in (1, True)
    # Aynı kod ikinci kez kullanılamaz
    call("post", f"/users/{uid}/family", 400, json={
        "name": "Ayşe", "relation": "Anne", "phone": "05552223344",
        "verification_id": code["verification_id"], "code": code["demo_code"]})
    st = call("post", f"/family/{mom['familyID']}/status", json={
        "status": "noPhone", "plan": "goToGathering", "note": "Telefonu evde kaldı", "updated_by": "emir"})
    assert st["status_code"] == "noPhone" and st["plan_code"] == "goToGathering"
    call("post", f"/family/{mom['familyID']}/illnesses", json={"names": ["Yüksek tansiyon"]})
    assert len(call("get", f"/users/{uid}/family")) == 2
    # Anne sonradan kayıt olursa kayıt bağlanır
    mom_user = call("post", "/auth/register", 201, json={"username": "ayse", "phone": "05552223344", "password": "abcdef"})
    fam = call("get", f"/users/{uid}/family")
    assert any(m["linked_userID"] == mom_user["userID"] for m in fam)

    # Çanta
    bag = call("get", f"/users/{uid}/bag")
    assert bag["household"] == {"adults": 1, "children": 0, "babies": 1, "elderly": 1, "people": 3, "pets": 1}
    names = [i["item_code"] for c in bag["categories"] for i in c["items"]]
    assert "diapers" in names and "pet_food" in names and "glasses" in names
    assert any(n.startswith("med_") for n in names)
    water = next(i for c in bag["categories"] for i in c["items"] if i["item_code"] == "water")
    assert water["detail"].startswith("18 litre")
    soon = (date.today() + timedelta(days=10)).isoformat()
    r = call("post", f"/users/{uid}/bag/water", json={"is_packed": True, "expiry_date": soon})
    assert r["item"]["is_packed"] and r["item"]["expiry_state"] == "soon" and r["alerts"][0]["days_left"] == 10
    r = call("post", f"/users/{uid}/bag/water", json={"clear_expiry": True})
    assert r["item"]["is_packed"] and r["alerts"] == []
    call("post", f"/users/{uid}/bag/olmayan", 404, json={"is_packed": True})
    call("post", f"/users/{uid}/prep/simulation/complete")
    assert call("post", f"/users/{uid}/prep/simulation/complete")[0]["prep_code"] == "simulation"

    # Anlık bildirim
    rep = call("post", f"/users/{uid}/reports", 201, json={"disaster": "earthquake", "report_code": "trapped",
                                                          "latitude": 40.76, "longitude": 30.36})
    assert rep["is_urgent"] in (1, True)
    call("post", f"/users/{uid}/reports", 422, json={"disaster": "earthquake", "report_code": "car_trapped"})
    call("post", f"/reports/{rep['reportID']}/cancel")
    assert call("get", "/reports?urgent_only=true") == []
    assert len(call("get", "/reports?include_cancelled=true")) == 1
    assert len(call("get", "/reports/types?disaster=flood")) == 5

    # İhtiyaç
    need = call("post", f"/users/{uid}/needs", 201, json={"item_name": "Battaniye", "quantity": 2})
    for expected in ("onTheWay", "delivered", "resolved", "resolved"):
        assert call("post", f"/needs/{need['needID']}/advance")["status_code"] == expected
    call("post", f"/needs/{need['needID']}/status/received")
    assert len(call("get", "/needs?status=received")) == 1

    # Tehlike, sel, triaj
    hz = call("post", "/hazards", 201, json={"user_id": uid, "hazard_type": "gasLeak", "latitude": 40.7, "longitude": 30.3})
    assert call("post", f"/hazards/{hz['hazardID']}/confirm")["confirmations"] == 2
    call("post", f"/hazards/{hz['hazardID']}/resolve")
    assert call("get", "/hazards") == [] and len(call("get", "/hazards?active_only=false")) == 1
    call("post", "/flood-reports", 201, json={"user_id": uid, "water_level": "knee", "is_rising": True})
    call("post", "/flood-reports", 422, json={"user_id": uid, "water_level": "boy"})
    call("post", "/triage", 201, json={"user_id": uid, "level": "red", "note": "nefes hızlı"})
    assert len(call("get", f"/triage?user_id={uid}")) == 1

    # Gönüllü
    assert call("get", f"/users/{uid}/volunteer")["is_volunteer"] is False
    call("post", f"/users/{uid}/volunteer/skills", 409, json={"ids": [6]})
    v = call("post", f"/users/{uid}/volunteer", json={"radius_km": 2})
    assert v["is_volunteer"]
    call("post", f"/users/{uid}/volunteer", 422, json={"radius_km": 50})
    v = call("post", f"/users/{uid}/volunteer/skills", json={"ids": [5, 6]})
    assert len(v["skills"]) == 2
    call("post", f"/users/{uid}/volunteer/skills", 422, json={"ids": [99]})
    v = call("post", f"/users/{uid}/volunteer/skills/6/certificate", json={"file_name": "ilkyardim.pdf"})
    assert next(x for x in v["skills"] if x["skillID"] == 6)["cert_status"] == "pending"
    v = call("post", f"/admin/volunteers/{uid}/skills/6/verify")
    assert v["verified_certs"] == 1
    v = call("post", f"/users/{uid}/volunteer/skills", json={"ids": [6]})
    assert v["skills"][0]["cert_status"] == "verified"
    call("post", f"/users/{uid}/volunteer/equipment", json={"ids": [1, 2, 2]})
    nearby = call("get", f"/users/{uid}/calls")
    ids = [c["callID"] for c in nearby["calls"]]
    assert 1 in ids and 2 in ids and 4 not in ids  # 4 numaralı çağrı 2 km dışında
    call("post", "/calls/2/dismiss", json={"user_id": uid})
    assert 2 not in [c["callID"] for c in call("get", f"/users/{uid}/calls")["calls"]]
    call("post", "/calls/1/accept", json={"user_id": uid})
    call("post", "/calls/1/accept", 409, json={"user_id": uid})
    assert call("get", f"/users/{uid}/calls")["active_call"]["callID"] == 1
    call("post", "/calls/1/complete", json={"user_id": uid})
    assert call("get", f"/users/{uid}/volunteer")["helped_count"] == 1
    new_call = call("post", "/calls", 201, json={"title": "Yaralı", "latitude": 40.761, "longitude": 30.365, "skill_id": 6})
    call("post", f"/calls/{new_call['callID']}/accept", json={"user_id": uid})
    call("post", f"/calls/{new_call['callID']}/release", json={"user_id": uid})
    call("post", f"/users/{uid}/volunteer/leave")
    assert call("get", f"/users/{uid}/volunteer")["is_volunteer"] is False

    # İçerik (CSV)
    assert len(call("get", "/content/first-aid")) == 5
    areas = call("get", "/content/gathering-areas")
    assert areas[0]["equipment"]
    near = call("get", "/content/nearby?kind=pharmacy&latitude=40.76&longitude=30.36")
    assert near[0]["distance_m"] <= near[-1]["distance_m"]
    assert len(call("get", "/content/simulation")) == 10
    assert len(call("get", "/content/need-items")) == 9
    call("get", "/content/olmayan", 404)
    fire = call("post", "/hazards", 201, json={"hazard_type": "fire", "latitude": 40.76, "longitude": 30.36})
    assert fire["hazard_code"] == "fire"

    # Silmeler ve ilişkiler
    call("post", f"/users/{uid}/medicines/{meds[0]['user_medID']}/delete")
    call("post", f"/users/{uid}/medicines/{meds[0]['user_medID']}/delete", 404)
    call("post", f"/family/{baby['familyID']}/delete")
    assert len(call("get", f"/users/{uid}/family")) == 1
    print("TÜM TESTLER GEÇTİ")


if __name__ == "__main__":
    test_all()
