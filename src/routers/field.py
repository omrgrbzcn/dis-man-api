"""Afet anı ve sonrası: anlık bildirimler, ihtiyaç talepleri, tehlike işaretleri,
sel bildirimleri ve triaj sonuçları. Listeleme uçları AFAD paneli içindir."""
from typing import Optional

from fastapi import APIRouter, HTTPException

from deps import db, lookup_id, not_found, now, require_user
from schemas import FloodReportIn, HazardIn, NeedIn, QuickReportIn, TriageIn

router = APIRouter(tags=["Afet anı ve sonrası"])

# ---------------------------------------------------------------------------
# Anlık bildirimler (Binadan çıktım, Sıkıştım, Bina yıkıldı...)
# ---------------------------------------------------------------------------

_REPORT_SELECT = (
    "SELECT q.[reportID], q.[userID], u.[username], u.[phone], d.[disaster_code], r.[report_code], "
    "r.[report_title], r.[report_subtitle], r.[is_urgent], r.[is_safe], q.[latitude], q.[longitude], "
    "q.[is_cancelled], q.[create_date] "
    "FROM [QUICK_REPORTS] q "
    "JOIN [REPORT_TYPES] r ON r.[report_typeID] = q.[report_typeID] "
    "JOIN [DISASTERS] d ON d.[disasterID] = r.[disasterID] "
    "JOIN [USERS] u ON u.[userID] = q.[userID] "
)


@router.get("/reports/types")
def report_types(disaster: Optional[str] = None):
    sql = ("SELECT r.[report_typeID], d.[disaster_code], r.[report_code], r.[report_title], "
           "r.[report_subtitle], r.[is_urgent], r.[is_safe] FROM [REPORT_TYPES] r "
           "JOIN [DISASTERS] d ON d.[disasterID] = r.[disasterID] ")
    params = ()
    if disaster:
        sql += "WHERE d.[disaster_code] = ? "
        params = (disaster,)
    with db.session() as s:
        return s.fetch_all(sql + "ORDER BY r.[report_typeID]", params)


@router.post("/users/{user_id}/reports", status_code=201)
def send_report(user_id: int, body: QuickReportIn):
    with db.session() as s:
        require_user(s, user_id)
        disaster_id = lookup_id(s, "DISASTERS", "disasterID", "disaster_code", body.disaster, "afet")
        type_id = s.scalar(
            "SELECT [report_typeID] FROM [REPORT_TYPES] WHERE [disasterID] = ? AND [report_code] = ?",
            (disaster_id, body.report_code),
        )
        if type_id is None:
            raise HTTPException(status_code=422, detail=f"Geçersiz bildirim: {body.report_code}")
        report_id = s.insert("QUICK_REPORTS", {
            "userID": user_id, "report_typeID": type_id, "latitude": body.latitude,
            "longitude": body.longitude, "is_cancelled": False, "create_date": now(),
        }, pk="reportID")
        return s.fetch_one(_REPORT_SELECT + "WHERE q.[reportID] = ?", (report_id,))


@router.get("/users/{user_id}/reports")
def user_reports(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return s.fetch_all(_REPORT_SELECT + "WHERE q.[userID] = ? ORDER BY q.[reportID] DESC", (user_id,))


@router.post("/reports/{report_id}/cancel")
def cancel_report(report_id: int):
    with db.session() as s:
        count = s.execute("UPDATE [QUICK_REPORTS] SET [is_cancelled] = ? WHERE [reportID] = ?",
                          (True, report_id))
        if count == 0:
            raise not_found("Bildirim")
        return s.fetch_one(_REPORT_SELECT + "WHERE q.[reportID] = ?", (report_id,))


@router.get("/reports")
def list_reports(disaster: Optional[str] = None, urgent_only: bool = False,
                 include_cancelled: bool = False):
    """AFAD paneli: gelen anlık bildirimler, en yenisi üstte."""
    where, params = [], []
    if disaster:
        where.append("d.[disaster_code] = ?")
        params.append(disaster)
    if urgent_only:
        where.append("r.[is_urgent] = ?")
        params.append(True)
    if not include_cancelled:
        where.append("q.[is_cancelled] = ?")
        params.append(False)
    sql = _REPORT_SELECT + (("WHERE " + " AND ".join(where) + " ") if where else "")
    with db.session() as s:
        return s.fetch_all(sql + "ORDER BY q.[reportID] DESC", params)


# ---------------------------------------------------------------------------
# İhtiyaç ve destek
# ---------------------------------------------------------------------------

_NEED_SELECT = (
    "SELECT n.[needID], n.[userID], u.[username], u.[phone], n.[item_name], n.[quantity], n.[note], "
    "ns.[need_statusID], ns.[status_code], ns.[status_name], n.[latitude], n.[longitude], "
    "n.[create_date], n.[update_date] "
    "FROM [NEED_REQUESTS] n "
    "JOIN [NEED_STATUSES] ns ON ns.[need_statusID] = n.[need_statusID] "
    "JOIN [USERS] u ON u.[userID] = n.[userID] "
)
LAST_NEED_STATUS = 4  # İhtiyaç giderildi


@router.get("/users/{user_id}/needs")
def user_needs(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return s.fetch_all(_NEED_SELECT + "WHERE n.[userID] = ? ORDER BY n.[needID] DESC", (user_id,))


@router.post("/users/{user_id}/needs", status_code=201)
def create_need(user_id: int, body: NeedIn):
    with db.session() as s:
        require_user(s, user_id)
        need_id = s.insert("NEED_REQUESTS", {
            "userID": user_id, "item_name": body.item_name.strip(), "quantity": body.quantity,
            "note": body.note, "need_statusID": 1, "latitude": body.latitude,
            "longitude": body.longitude, "create_date": now(),
        }, pk="needID")
        return s.fetch_one(_NEED_SELECT + "WHERE n.[needID] = ?", (need_id,))


@router.post("/needs/{need_id}/advance")
def advance_need(need_id: int):
    """Talebi bir sonraki duruma geçirir: alındı → yola çıktı → teslim edildi → giderildi."""
    with db.session() as s:
        current = s.scalar("SELECT [need_statusID] FROM [NEED_REQUESTS] WHERE [needID] = ?", (need_id,))
        if current is None:
            raise not_found("Talep")
        next_status = min(int(current) + 1, LAST_NEED_STATUS)
        s.execute("UPDATE [NEED_REQUESTS] SET [need_statusID] = ?, [update_date] = ? WHERE [needID] = ?",
                  (next_status, now(), need_id))
        return s.fetch_one(_NEED_SELECT + "WHERE n.[needID] = ?", (need_id,))


@router.post("/needs/{need_id}/status/{status_code}")
def set_need_status(need_id: int, status_code: str):
    with db.session() as s:
        status_id = lookup_id(s, "NEED_STATUSES", "need_statusID", "status_code", status_code, "durum")
        count = s.execute("UPDATE [NEED_REQUESTS] SET [need_statusID] = ?, [update_date] = ? "
                          "WHERE [needID] = ?", (status_id, now(), need_id))
        if count == 0:
            raise not_found("Talep")
        return s.fetch_one(_NEED_SELECT + "WHERE n.[needID] = ?", (need_id,))


@router.get("/needs")
def list_needs(status: Optional[str] = None):
    """AFAD paneli / lojistik: tüm talepler."""
    with db.session() as s:
        if status:
            return s.fetch_all(_NEED_SELECT + "WHERE ns.[status_code] = ? ORDER BY n.[needID] DESC", (status,))
        return s.fetch_all(_NEED_SELECT + "ORDER BY n.[needID] DESC")


# ---------------------------------------------------------------------------
# İkincil tehlikeler
# ---------------------------------------------------------------------------

_HAZARD_SELECT = (
    "SELECT h.[hazardID], h.[userID], ht.[hazard_code], ht.[hazard_name], h.[latitude], h.[longitude], "
    "h.[confirmations], h.[is_active], h.[create_date], h.[resolved_at] "
    "FROM [HAZARDS] h JOIN [HAZARD_TYPES] ht ON ht.[hazard_typeID] = h.[hazard_typeID] "
)


@router.get("/hazards")
def list_hazards(active_only: bool = True):
    with db.session() as s:
        if active_only:
            return s.fetch_all(_HAZARD_SELECT + "WHERE h.[is_active] = ? ORDER BY h.[hazardID] DESC", (True,))
        return s.fetch_all(_HAZARD_SELECT + "ORDER BY h.[hazardID] DESC")


@router.post("/hazards", status_code=201)
def create_hazard(body: HazardIn):
    with db.session() as s:
        if body.user_id is not None:
            require_user(s, body.user_id)
        type_id = lookup_id(s, "HAZARD_TYPES", "hazard_typeID", "hazard_code", body.hazard_type, "tehlike")
        hazard_id = s.insert("HAZARDS", {
            "userID": body.user_id, "hazard_typeID": type_id, "latitude": body.latitude,
            "longitude": body.longitude, "confirmations": 1, "is_active": True, "create_date": now(),
        }, pk="hazardID")
        return s.fetch_one(_HAZARD_SELECT + "WHERE h.[hazardID] = ?", (hazard_id,))


@router.post("/hazards/{hazard_id}/confirm")
def confirm_hazard(hazard_id: int):
    """"Ben de gördüm"."""
    with db.session() as s:
        count = s.execute("UPDATE [HAZARDS] SET [confirmations] = [confirmations] + 1 WHERE [hazardID] = ?",
                          (hazard_id,))
        if count == 0:
            raise not_found("Tehlike")
        return s.fetch_one(_HAZARD_SELECT + "WHERE h.[hazardID] = ?", (hazard_id,))


@router.post("/hazards/{hazard_id}/resolve")
def resolve_hazard(hazard_id: int):
    """"Artık yok"."""
    with db.session() as s:
        count = s.execute("UPDATE [HAZARDS] SET [is_active] = ?, [resolved_at] = ? WHERE [hazardID] = ?",
                          (False, now(), hazard_id))
        if count == 0:
            raise not_found("Tehlike")
        return s.fetch_one(_HAZARD_SELECT + "WHERE h.[hazardID] = ?", (hazard_id,))


# ---------------------------------------------------------------------------
# Sel bildirimi ve triaj
# ---------------------------------------------------------------------------

@router.post("/flood-reports", status_code=201)
def create_flood_report(body: FloodReportIn):
    with db.session() as s:
        require_user(s, body.user_id)
        report_id = s.insert("FLOOD_REPORTS", {
            "userID": body.user_id, "water_level": body.water_level, "is_rising": body.is_rising,
            "note": body.note, "latitude": body.latitude, "longitude": body.longitude, "create_date": now(),
        }, pk="flood_reportID")
        return s.fetch_one("SELECT * FROM [FLOOD_REPORTS] WHERE [flood_reportID] = ?", (report_id,))


@router.get("/flood-reports")
def list_flood_reports(user_id: Optional[int] = None):
    with db.session() as s:
        if user_id is not None:
            return s.fetch_all("SELECT * FROM [FLOOD_REPORTS] WHERE [userID] = ? "
                               "ORDER BY [flood_reportID] DESC", (user_id,))
        return s.fetch_all("SELECT * FROM [FLOOD_REPORTS] ORDER BY [flood_reportID] DESC")


@router.post("/triage", status_code=201)
def create_triage(body: TriageIn):
    with db.session() as s:
        require_user(s, body.user_id)
        triage_id = s.insert("TRIAGE_RESULTS", {
            "userID": body.user_id, "triage_level": body.level, "note": body.note,
            "latitude": body.latitude, "longitude": body.longitude, "create_date": now(),
        }, pk="triageID")
        return s.fetch_one("SELECT * FROM [TRIAGE_RESULTS] WHERE [triageID] = ?", (triage_id,))


@router.get("/triage")
def list_triage(user_id: Optional[int] = None):
    with db.session() as s:
        if user_id is not None:
            return s.fetch_all("SELECT * FROM [TRIAGE_RESULTS] WHERE [userID] = ? ORDER BY [triageID] DESC",
                               (user_id,))
        return s.fetch_all("SELECT * FROM [TRIAGE_RESULTS] ORDER BY [triageID] DESC")
