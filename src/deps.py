"""Ortak parçalar: veritabanı nesnesi, API anahtarı kontrolü ve yardımcılar."""
import math
import os
import re
import secrets
from datetime import datetime

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

import database

db = database.Database()

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)


def verify_api_key(key: str = Security(api_key_header)):
    expected = os.getenv("API_KEY")
    if not expected:
        raise HTTPException(status_code=500, detail="Sunucuda API_KEY tanımlı değil (.env).")
    if not key or not secrets.compare_digest(key, expected):
        raise HTTPException(status_code=401, detail="Incorrect API Key.")
    return key


def now():
    return datetime.now().replace(microsecond=0)


def not_found(what="Kayıt"):
    return HTTPException(status_code=404, detail=f"{what} bulunamadı.")


def require_user(s, user_id):
    user = s.fetch_one(
        "SELECT [userID], [username], [phone], [user_typesID], [is_active], [create_date] "
        "FROM [USERS] WHERE [userID] = ?",
        (user_id,),
    )
    if user is None:
        raise not_found("Kullanıcı")
    return user


def lookup_id(s, table, id_col, code_col, code, what):
    """Kodla sözlük tablosundan kimlik bulur, ör. 'safe' -> 2."""
    value = s.scalar(f"SELECT [{id_col}] FROM [{table}] WHERE [{code_col}] = ?", (code,))
    if value is None:
        raise HTTPException(status_code=422, detail=f"Geçersiz {what}: {code}")
    return value


def normalize_phone(phone: str) -> str:
    """'0555 123 45 67', '+90 555...' gibi yazımları '05551234567' biçimine çevirir."""
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("90") and len(digits) == 12:
        digits = "0" + digits[2:]
    if len(digits) == 10 and digits.startswith("5"):
        digits = "0" + digits
    if not (len(digits) == 11 and digits.startswith("05")):
        raise HTTPException(status_code=422, detail="Geçerli bir cep telefonu numarası girin (05xx xxx xx xx).")
    return digits


def get_or_create(s, table, id_col, text_col, text):
    """Serbest metinle gelen ilaç ya da hastalığı sözlükte bulur, yoksa ekler."""
    text = text.strip()
    existing = s.scalar(f"SELECT [{id_col}] FROM [{table}] WHERE [{text_col}] = ?", (text,))
    if existing is not None:
        return existing
    return s.insert(table, {text_col: text}, pk=id_col)


def distance_m(lat1, lon1, lat2, lon2):
    """İki koordinat arası kuş uçuşu mesafe (metre)."""
    r = 6371000
    p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
    dp = p2 - p1
    dl = math.radians(float(lon2) - float(lon1))
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(2 * r * math.asin(math.sqrt(a)))


def last_location(s, user_id):
    rows = s.fetch_all(
        "SELECT [latitude], [longitude], [recorded_at] FROM [USER_LOCATIONS] "
        "WHERE [userID] = ? ORDER BY [recorded_at] DESC, [locationID] DESC",
        (user_id,),
    )
    return rows[0] if rows else None
