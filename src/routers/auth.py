"""Kayıt ve giriş. Kayıt telefon numarasıyla yapılır (e-posta yok)."""
import bcrypt
from fastapi import APIRouter, HTTPException

from deps import db, normalize_phone, now, require_user
from schemas import LoginIn, RegisterIn

router = APIRouter(prefix="/auth", tags=["Giriş ve kayıt"])


def _pw(password: str) -> bytes:
    # bcrypt en fazla 72 bayt kullanır.
    return password.encode("utf-8")[:72]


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
        return require_user(s, user_id)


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
        return require_user(s, row["userID"])
