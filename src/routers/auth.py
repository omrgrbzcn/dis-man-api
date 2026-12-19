"""Kayıt, giriş ve "Beni hatırla" oturumu. Kayıt telefon numarasıyla yapılır.

"Beni hatırla" seçilirse sunucu rastgele bir oturum anahtarı (token) üretir.
Uygulama şifreyi değil bu anahtarı saklar; veritabanında anahtarın yalnızca
SHA-256 özeti tutulur. Çıkış yapınca anahtar silinir."""
import hashlib
import secrets

import bcrypt
from fastapi import APIRouter, HTTPException

from deps import db, normalize_phone, now, require_user
from schemas import LoginIn, RegisterIn, TokenIn

router = APIRouter(prefix="/auth", tags=["Giriş ve kayıt"])


def _pw(password: str) -> bytes:
    # bcrypt en fazla 72 bayt kullanır.
    return password.encode("utf-8")[:72]


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _with_session(s, user_id, remember):
    """Kullanıcı bilgisini döndürür; remember ise yeni oturum anahtarı ekler."""
    user = dict(require_user(s, user_id))
    if remember:
        token = secrets.token_urlsafe(32)
        s.insert("USER_SESSIONS", {
            "userID": user_id,
            "token_hash": _hash_token(token),
            "create_date": now(),
            "last_used": now(),
        }, pk="sessionID")
        user["token"] = token
    return user


@router.post("/register", status_code=201)
def register(body: RegisterIn):
    phone = normalize_phone(body.phone)
    hashed = bcrypt.hashpw(_pw(body.password), bcrypt.gensalt()).decode()
    with db.session() as s:
        if s.scalar("SELECT [userID] FROM [USERS] WHERE [phone] = ?", (phone,)) is not None:
            raise HTTPException(status_code=409, detail="Bu telefon numarasıyla kayıtlı bir hesap var.")
        user_id = s.insert("USERS", {
            "user_typesID": 1,
            "username": body.username.strip(),
            "phone": phone,
            "passwordHash": hashed,
            "is_active": True,
            "create_date": now(),
        }, pk="userID")
        # Bu numarayı daha önce ailesine ekleyenlerin kaydını bu hesaba bağla.
        s.execute(
            "UPDATE [FAMILY] SET [linked_userID] = ? WHERE [family_phone] = ? AND [linked_userID] IS NULL",
            (user_id, phone),
        )
        return _with_session(s, user_id, body.remember)


@router.post("/login")
def login(body: LoginIn):
    phone = normalize_phone(body.phone)
    with db.session() as s:
        row = s.fetch_one(
            "SELECT [userID], [passwordHash], [is_active] FROM [USERS] WHERE [phone] = ?", (phone,)
        )
        if row is None or not bcrypt.checkpw(_pw(body.password), row["passwordHash"].strip().encode()):
            raise HTTPException(status_code=401, detail="Telefon numarası ya da şifre yanlış.")
        if not row["is_active"]:
            raise HTTPException(status_code=403, detail="Hesap kapalı.")
        return _with_session(s, row["userID"], body.remember)


@router.post("/session")
def resume_session(body: TokenIn):
    """Uygulama açılınca kayıtlı oturum anahtarıyla otomatik giriş."""
    with db.session() as s:
        session = s.fetch_one(
            "SELECT [sessionID], [userID] FROM [USER_SESSIONS] WHERE [token_hash] = ?",
            (_hash_token(body.token),),
        )
        if session is None:
            raise HTTPException(status_code=401, detail="Oturumun süresi doldu, yeniden giriş yap.")
        user = require_user(s, session["userID"])
        if not user["is_active"]:
            raise HTTPException(status_code=403, detail="Hesap kapalı.")
        s.execute("UPDATE [USER_SESSIONS] SET [last_used] = ? WHERE [sessionID] = ?",
                  (now(), session["sessionID"]))
        return user


@router.post("/logout")
def logout(body: TokenIn):
    with db.session() as s:
        s.execute("DELETE FROM [USER_SESSIONS] WHERE [token_hash] = ?", (_hash_token(body.token),))
        return {"ok": True}
