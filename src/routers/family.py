"""Aile: telefonla doğrulanarak eklenen üyeler; birbirinin adına durum bildirme."""
import os
import secrets
from datetime import datetime, timedelta

import bcrypt
from fastapi import APIRouter, HTTPException

from deps import db, lookup_id, normalize_phone, not_found, now, require_user
from routers.users import set_illness_links
from schemas import FamilyIn, FamilyStatusIn, NamesIn, SendCodeIn

router = APIRouter(tags=["Aile"])

CODE_MINUTES = 10

_SELECT = (
    "SELECT f.[familyID], f.[userID], f.[family_name], f.[relation], f.[family_phone], "
    "f.[family_have_phone], f.[is_verified], f.[linked_userID], f.[lives_with_me], "
    "a.[age_group_code], a.[age_group_name], st.[status_code], st.[status_name], "
    "p.[plan_code], p.[plan_name], f.[status_note], f.[status_updated_by], f.[status_updated_at] "
    "FROM [FAMILY] f "
    "JOIN [AGE_GROUPS] a ON a.[age_groupID] = f.[age_groupID] "
    "JOIN [FAMILY_STATUSES] st ON st.[statusID] = f.[statusID] "
    "JOIN [FAMILY_PLANS] p ON p.[planID] = f.[planID] "
)


def _as_datetime(value):
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", ""))
    return value


def _with_illnesses(s, members):
    if not members:
        return members
    ids = [m["familyID"] for m in members]
    marks = ", ".join("?" for _ in ids)
    rows = s.fetch_all(
        "SELECT fi.[familyID], i.[illnes_desc] FROM [FAMILY_ILLNESSES] fi "
        f"JOIN [ILLNESSES] i ON i.[illnessID] = fi.[illnessID] WHERE fi.[familyID] IN ({marks}) "
        "ORDER BY i.[illnessID]",
        ids,
    )
    for m in members:
        m["illnesses"] = [r["illnes_desc"] for r in rows if r["familyID"] == m["familyID"]]
    return members


def _member(s, family_id):
    rows = s.fetch_all(_SELECT + "WHERE f.[familyID] = ?", (family_id,))
    if not rows:
        raise not_found("Aile üyesi")
    return _with_illnesses(s, rows)[0]


@router.get("/users/{user_id}/family")
def list_family(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        rows = s.fetch_all(_SELECT + "WHERE f.[userID] = ? ORDER BY f.[familyID]", (user_id,))
        return _with_illnesses(s, rows)


@router.post("/users/{user_id}/family/send-code", status_code=201)
def send_code(user_id: int, body: SendCodeIn):
    """Aile üyesinin telefonuna 4 haneli doğrulama kodu gönderir.
    Not: SMS servisi bağlı değil; demo için kod yanıtta döner (SMS_DEMO=0 ile kapatılır)."""
    phone = normalize_phone(body.phone)
    code = f"{secrets.randbelow(10000):04d}"
    expires_at = now() + timedelta(minutes=CODE_MINUTES)
    with db.session() as s:
        user = require_user(s, user_id)
        if user["phone"] == phone:
            raise HTTPException(status_code=422, detail="Kendi numaranı aile üyesi olarak ekleyemezsin.")
        verification_id = s.insert("PHONE_VERIFICATIONS", {
            "userID": user_id,
            "phone": phone,
            "code_hash": bcrypt.hashpw(code.encode(), bcrypt.gensalt()).decode(),
            "expires_at": expires_at,
            "is_used": False,
            "create_date": now(),
        }, pk="verificationID")
    result = {"verification_id": verification_id, "phone": phone, "expires_at": expires_at}
    if os.getenv("SMS_DEMO", "1") != "0":
        result["demo_code"] = code
    return result


@router.post("/users/{user_id}/family", status_code=201)
def add_family_member(user_id: int, body: FamilyIn):
    with db.session() as s:
        require_user(s, user_id)
        phone, verified, linked_user = None, False, None
        if body.phone:
            phone = normalize_phone(body.phone)
            if body.verification_id is None or not body.code:
                raise HTTPException(status_code=422,
                                    detail="Telefon numarası için doğrulama kodu gerekli.")
            v = s.fetch_one(
                "SELECT [phone], [code_hash], [expires_at], [is_used] FROM [PHONE_VERIFICATIONS] "
                "WHERE [verificationID] = ? AND [userID] = ?",
                (body.verification_id, user_id),
            )
            valid = (
                v is not None
                and v["phone"] == phone
                and not v["is_used"]
                and _as_datetime(v["expires_at"]) >= now()
                and bcrypt.checkpw(body.code.strip().encode(), v["code_hash"].strip().encode())
            )
            if not valid:
                raise HTTPException(status_code=400, detail="Kod yanlış ya da süresi dolmuş.")
            s.execute("UPDATE [PHONE_VERIFICATIONS] SET [is_used] = ? WHERE [verificationID] = ?",
                      (True, body.verification_id))
            verified = True
            linked_user = s.scalar("SELECT [userID] FROM [USERS] WHERE [phone] = ?", (phone,))

        family_id = s.insert("FAMILY", {
            "userID": user_id,
            "family_name": body.name.strip(),
            "relation": body.relation.strip(),
            "family_phone": phone,
            "family_have_phone": phone is not None,
            "is_verified": verified,
            "linked_userID": linked_user,
            "age_groupID": lookup_id(s, "AGE_GROUPS", "age_groupID", "age_group_code",
                                     body.age_group, "yaş grubu"),
            "lives_with_me": body.lives_with_me,
            "statusID": 1,
            "planID": 1,
            "create_date": now(),
        }, pk="familyID")
        set_illness_links(s, "FAMILY_ILLNESSES", "familyID", family_id, body.illnesses)
        return _member(s, family_id)


@router.post("/family/{family_id}/status")
def update_family_status(family_id: int, body: FamilyStatusIn):
    """Aile üyesi adına durum ve karar bildirir (ör. telefonu evde kalan biri için)."""
    with db.session() as s:
        _member(s, family_id)
        values = {"status_updated_by": body.updated_by, "status_updated_at": now()}
        if body.status is not None:
            values["statusID"] = lookup_id(s, "FAMILY_STATUSES", "statusID", "status_code",
                                           body.status, "durum")
        if body.plan is not None:
            values["planID"] = lookup_id(s, "FAMILY_PLANS", "planID", "plan_code", body.plan, "karar")
        if body.note is not None:
            values["status_note"] = body.note
        sets = ", ".join(f"[{k}] = ?" for k in values)
        s.execute(f"UPDATE [FAMILY] SET {sets} WHERE [familyID] = ?", (*values.values(), family_id))
        return _member(s, family_id)


@router.post("/family/{family_id}/illnesses")
def set_family_illnesses(family_id: int, body: NamesIn):
    with db.session() as s:
        _member(s, family_id)
        set_illness_links(s, "FAMILY_ILLNESSES", "familyID", family_id, body.names)
        return _member(s, family_id)


@router.post("/family/{family_id}/delete")
def delete_family_member(family_id: int):
    with db.session() as s:
        count = s.execute("DELETE FROM [FAMILY] WHERE [familyID] = ?", (family_id,))
        if count == 0:
            raise not_found("Aile üyesi")
        return {"deleted": family_id}
