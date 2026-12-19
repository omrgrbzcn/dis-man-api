"""Gönüllü müdahaleciler ve yardım çağrıları."""
from typing import Optional

from fastapi import APIRouter, HTTPException

from deps import db, distance_m, last_location, not_found, now, require_user
from schemas import CertificateIn, HelpCallIn, IdsIn, UserRefIn, VolunteerIn

router = APIRouter(tags=["Gönüllü müdahaleci"])


def _volunteer_row(s, user_id):
    return s.fetch_one(
        "SELECT [userID], [is_active], [is_available], [night_ok], [radius_km], [helped_count], [join_date] "
        "FROM [VOLUNTEERS] WHERE [userID] = ?",
        (user_id,),
    )


def _require_active_volunteer(s, user_id):
    row = _volunteer_row(s, user_id)
    if row is None or not row["is_active"]:
        raise HTTPException(status_code=409, detail="Önce gönüllü olmalısın.")
    return row


def _volunteer(s, user_id):
    row = _volunteer_row(s, user_id)
    if row is None:
        return {"is_volunteer": False, "skills": [], "equipment": []}
    skills = s.fetch_all(
        "SELECT vs.[skillID], sk.[skill_name], sk.[needs_cert], vs.[cert_status], vs.[cert_file], "
        "vs.[cert_updated_at] FROM [VOLUNTEER_SKILLS] vs "
        "JOIN [USER_SKILLS] sk ON sk.[skillID] = vs.[skillID] WHERE vs.[userID] = ? ORDER BY vs.[skillID]",
        (user_id,),
    )
    equipment = s.fetch_all(
        "SELECT e.[equipmentID], e.[equipment_name] FROM [VOLUNTEER_EQUIPMENT] ve "
        "JOIN [EQUIPMENT] e ON e.[equipmentID] = ve.[equipmentID] WHERE ve.[userID] = ? "
        "ORDER BY e.[equipmentID]",
        (user_id,),
    )
    return {"is_volunteer": bool(row["is_active"]), **row, "skills": skills, "equipment": equipment,
            "verified_certs": sum(1 for x in skills if x["cert_status"] == "verified")}


@router.get("/users/{user_id}/volunteer")
def get_volunteer(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return _volunteer(s, user_id)


@router.post("/users/{user_id}/volunteer")
def join_or_update_volunteer(user_id: int, body: VolunteerIn):
    """Gönüllü olur ya da ayarları (müsaitlik, gece, mesafe) günceller."""
    with db.session() as s:
        require_user(s, user_id)
        values = {k: v for k, v in body.model_dump().items() if v is not None}
        if _volunteer_row(s, user_id) is None:
            s.insert("VOLUNTEERS", {"userID": user_id, "is_active": True,
                                    "is_available": values.get("is_available", True),
                                    "night_ok": values.get("night_ok", False),
                                    "radius_km": values.get("radius_km", 2),
                                    "helped_count": 0, "join_date": now()})
        else:
            values["is_active"] = True
            sets = ", ".join(f"[{k}] = ?" for k in values)
            s.execute(f"UPDATE [VOLUNTEERS] SET {sets} WHERE [userID] = ?", (*values.values(), user_id))
        return _volunteer(s, user_id)


@router.post("/users/{user_id}/volunteer/leave")
def leave_volunteer(user_id: int):
    with db.session() as s:
        _require_active_volunteer(s, user_id)
        s.execute("UPDATE [VOLUNTEERS] SET [is_active] = ?, [is_available] = ? WHERE [userID] = ?",
                  (False, False, user_id))
        # Üstlendiği çağrılar başkasına açılır.
        s.execute("UPDATE [HELP_CALLS] SET [call_status] = 'open', [accepted_userID] = NULL, "
                  "[accepted_at] = NULL WHERE [accepted_userID] = ? AND [call_status] = 'accepted'",
                  (user_id,))
        return _volunteer(s, user_id)


@router.post("/users/{user_id}/volunteer/skills")
def set_volunteer_skills(user_id: int, body: IdsIn):
    """Beceri listesini değiştirir. Var olan becerilerin belge durumu korunur."""
    with db.session() as s:
        _require_active_volunteer(s, user_id)
        wanted = set(body.ids)
        valid = {r["skillID"] for r in s.fetch_all("SELECT [skillID] FROM [USER_SKILLS]")}
        unknown = wanted - valid
        if unknown:
            raise HTTPException(status_code=422, detail=f"Geçersiz beceri: {sorted(unknown)}")
        current = {r["skillID"] for r in s.fetch_all(
            "SELECT [skillID] FROM [VOLUNTEER_SKILLS] WHERE [userID] = ?", (user_id,))}
        for skill_id in current - wanted:
            s.execute("DELETE FROM [VOLUNTEER_SKILLS] WHERE [userID] = ? AND [skillID] = ?", (user_id, skill_id))
        for skill_id in sorted(wanted - current):
            s.insert("VOLUNTEER_SKILLS", {"userID": user_id, "skillID": skill_id, "cert_status": "none"})
        return _volunteer(s, user_id)


@router.post("/users/{user_id}/volunteer/skills/{skill_id}/certificate")
def upload_certificate(user_id: int, skill_id: int, body: CertificateIn):
    """Belge yüklendi olarak işaretler; durum 'pending' olur. Onayı yetkili verir."""
    with db.session() as s:
        _require_active_volunteer(s, user_id)
        count = s.execute(
            "UPDATE [VOLUNTEER_SKILLS] SET [cert_status] = 'pending', [cert_file] = ?, [cert_updated_at] = ? "
            "WHERE [userID] = ? AND [skillID] = ?",
            (body.file_name, now(), user_id, skill_id),
        )
        if count == 0:
            raise not_found("Beceri")
        return _volunteer(s, user_id)


@router.post("/admin/volunteers/{user_id}/skills/{skill_id}/verify")
def verify_certificate(user_id: int, skill_id: int):
    """AFAD yetkilisi belgeyi onaylar."""
    with db.session() as s:
        count = s.execute(
            "UPDATE [VOLUNTEER_SKILLS] SET [cert_status] = 'verified', [cert_updated_at] = ? "
            "WHERE [userID] = ? AND [skillID] = ?",
            (now(), user_id, skill_id),
        )
        if count == 0:
            raise not_found("Beceri")
        return _volunteer(s, user_id)


@router.post("/users/{user_id}/volunteer/equipment")
def set_volunteer_equipment(user_id: int, body: IdsIn):
    with db.session() as s:
        _require_active_volunteer(s, user_id)
        valid = {r["equipmentID"] for r in s.fetch_all("SELECT [equipmentID] FROM [EQUIPMENT]")}
        unknown = set(body.ids) - valid
        if unknown:
            raise HTTPException(status_code=422, detail=f"Geçersiz ekipman: {sorted(unknown)}")
        s.execute("DELETE FROM [VOLUNTEER_EQUIPMENT] WHERE [userID] = ?", (user_id,))
        for equipment_id in sorted(set(body.ids)):
            s.insert("VOLUNTEER_EQUIPMENT", {"userID": user_id, "equipmentID": equipment_id})
        return _volunteer(s, user_id)


# ---------------------------------------------------------------------------
# Yardım çağrıları
# ---------------------------------------------------------------------------

_CALL_SELECT = (
    "SELECT c.[callID], c.[requester_userID], c.[title], c.[call_desc], c.[skillID], sk.[skill_name], "
    "c.[latitude], c.[longitude], c.[call_status], c.[accepted_userID], c.[create_date], "
    "c.[accepted_at], c.[completed_at] "
    "FROM [HELP_CALLS] c LEFT JOIN [USER_SKILLS] sk ON sk.[skillID] = c.[skillID] "
)


def _call(s, call_id):
    row = s.fetch_one(_CALL_SELECT + "WHERE c.[callID] = ?", (call_id,))
    if row is None:
        raise not_found("Çağrı")
    return row


@router.post("/calls", status_code=201)
def create_call(body: HelpCallIn):
    with db.session() as s:
        if body.requester_user_id is not None:
            require_user(s, body.requester_user_id)
        call_id = s.insert("HELP_CALLS", {
            "requester_userID": body.requester_user_id, "title": body.title, "call_desc": body.description,
            "skillID": body.skill_id, "latitude": body.latitude, "longitude": body.longitude,
            "call_status": "open", "create_date": now(),
        }, pk="callID")
        return _call(s, call_id)


@router.get("/calls")
def list_calls(status: Optional[str] = None):
    """AFAD paneli: tüm çağrılar."""
    with db.session() as s:
        if status:
            return s.fetch_all(_CALL_SELECT + "WHERE c.[call_status] = ? ORDER BY c.[callID] DESC", (status,))
        return s.fetch_all(_CALL_SELECT + "ORDER BY c.[callID] DESC")


@router.get("/users/{user_id}/calls")
def nearby_calls(user_id: int):
    """Gönüllünün yakınındaki açık çağrılar (mesafe ayarına göre) ve üstlendiği çağrı."""
    with db.session() as s:
        volunteer = _require_active_volunteer(s, user_id)
        skill_ids = {r["skillID"] for r in s.fetch_all(
            "SELECT [skillID] FROM [VOLUNTEER_SKILLS] WHERE [userID] = ?", (user_id,))}
        active = s.fetch_all(_CALL_SELECT + "WHERE c.[accepted_userID] = ? AND c.[call_status] = 'accepted'",
                             (user_id,))
        dismissed = {r["callID"] for r in s.fetch_all(
            "SELECT [callID] FROM [CALL_DISMISSALS] WHERE [userID] = ?", (user_id,))}
        location = last_location(s, user_id)
        calls = []
        if volunteer["is_available"]:
            for c in s.fetch_all(_CALL_SELECT + "WHERE c.[call_status] = 'open' ORDER BY c.[callID]"):
                if c["callID"] in dismissed:
                    continue
                c["has_skill"] = c["skillID"] is None or c["skillID"] in skill_ids
                if location:
                    c["distance_m"] = distance_m(location["latitude"], location["longitude"],
                                                 c["latitude"], c["longitude"])
                    if c["distance_m"] > int(volunteer["radius_km"]) * 1000:
                        continue
                else:
                    c["distance_m"] = None
                calls.append(c)
            calls.sort(key=lambda c: (c["distance_m"] is None, c["distance_m"] or 0))
        return {
            "is_available": bool(volunteer["is_available"]),
            "has_skills": bool(skill_ids),
            "location_known": location is not None,
            "active_call": active[0] if active else None,
            "calls": calls,
        }


@router.post("/calls/{call_id}/accept")
def accept_call(call_id: int, body: UserRefIn):
    with db.session() as s:
        _require_active_volunteer(s, body.user_id)
        count = s.execute(
            "UPDATE [HELP_CALLS] SET [call_status] = 'accepted', [accepted_userID] = ?, [accepted_at] = ? "
            "WHERE [callID] = ? AND [call_status] = 'open'",
            (body.user_id, now(), call_id),
        )
        if count == 0:
            _call(s, call_id)
            raise HTTPException(status_code=409, detail="Bu çağrı artık açık değil.")
        return _call(s, call_id)


@router.post("/calls/{call_id}/complete")
def complete_call(call_id: int, body: UserRefIn):
    """"Ulaştım, yardım ettim"."""
    with db.session() as s:
        count = s.execute(
            "UPDATE [HELP_CALLS] SET [call_status] = 'completed', [completed_at] = ? "
            "WHERE [callID] = ? AND [accepted_userID] = ? AND [call_status] = 'accepted'",
            (now(), call_id, body.user_id),
        )
        if count == 0:
            _call(s, call_id)
            raise HTTPException(status_code=409, detail="Bu çağrıyı sen üstlenmemişsin.")
        s.execute("UPDATE [VOLUNTEERS] SET [helped_count] = [helped_count] + 1 WHERE [userID] = ?",
                  (body.user_id,))
        return _call(s, call_id)


@router.post("/calls/{call_id}/release")
def release_call(call_id: int, body: UserRefIn):
    """"Gidemiyorum, başkasına aktar"."""
    with db.session() as s:
        count = s.execute(
            "UPDATE [HELP_CALLS] SET [call_status] = 'open', [accepted_userID] = NULL, [accepted_at] = NULL "
            "WHERE [callID] = ? AND [accepted_userID] = ? AND [call_status] = 'accepted'",
            (call_id, body.user_id),
        )
        if count == 0:
            _call(s, call_id)
            raise HTTPException(status_code=409, detail="Bu çağrıyı sen üstlenmemişsin.")
        return _call(s, call_id)


@router.post("/calls/{call_id}/dismiss")
def dismiss_call(call_id: int, body: UserRefIn):
    """"Geç": çağrı bu gönüllüye bir daha gösterilmez."""
    with db.session() as s:
        require_user(s, body.user_id)
        _call(s, call_id)
        exists = s.scalar("SELECT COUNT(*) AS [n] FROM [CALL_DISMISSALS] WHERE [userID] = ? AND [callID] = ?",
                          (body.user_id, call_id))
        if not exists:
            s.insert("CALL_DISMISSALS", {"userID": body.user_id, "callID": call_id})
        return {"dismissed": call_id}
