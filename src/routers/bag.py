"""Akıllı deprem çantası. Ürün kataloğu CSV'den (data/bag_items.csv),
kullanıcının işaretleri ve son kullanma tarihleri veritabanından gelir."""
from datetime import date, datetime

from fastapi import APIRouter, HTTPException

import csv_store
from deps import db, now, require_user
from schemas import BagItemIn

router = APIRouter(prefix="/users/{user_id}/bag", tags=["Deprem çantası"])

SOON_DAYS = 30


def _season(d: date) -> str:
    m = d.month
    if m in (9, 10, 11):
        return "autumn"
    if m in (12, 1, 2):
        return "winter"
    if m in (3, 4, 5):
        return "spring"
    return "summer"


def _as_date(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _household(s, user_id):
    rows = s.fetch_all(
        "SELECT a.[age_group_code] AS [code], COUNT(*) AS [n] FROM [FAMILY] f "
        "JOIN [AGE_GROUPS] a ON a.[age_groupID] = f.[age_groupID] "
        "WHERE f.[userID] = ? AND f.[lives_with_me] = ? GROUP BY a.[age_group_code]",
        (user_id, True),
    )
    counts = {r["code"]: int(r["n"]) for r in rows}
    household = {
        "adults": 1 + counts.get("adult", 0),  # kullanıcının kendisi + aynı evdeki yetişkinler
        "children": counts.get("child", 0),
        "babies": counts.get("baby", 0),
        "elderly": counts.get("elderly", 0),
    }
    household["people"] = sum(household.values())
    household["pets"] = int(s.scalar("SELECT COUNT(*) AS [n] FROM [PETS] WHERE [userID] = ?", (user_id,)))
    return household


def _expiry_state(expiry, today):
    if expiry is None:
        return "none"
    days = (expiry - today).days
    if days < 0:
        return "expired"
    if days <= SOON_DAYS:
        return "soon"
    return "ok"


def build_bag(s, user_id):
    today = date.today()
    season = _season(today)
    h = _household(s, user_id)
    scopes = {"always", season}
    if h["babies"]:
        scopes.add("baby")
    if h["children"]:
        scopes.add("child")
    if h["elderly"]:
        scopes.add("elderly")
    if h["pets"]:
        scopes.add("pet")
    basis = {"people": h["people"], "babies": h["babies"], "pets": h["pets"], "fixed": 1}

    items = []
    for row in csv_store.read("bag-catalog"):
        if row["scope"] not in scopes:
            continue
        qty = int(basis[row["qty_basis"]] * float(row["qty_factor"]))
        detail = f"{qty} {row['unit']}".strip()
        if row["note"]:
            detail = f"{detail}, {row['note']}"
        items.append({"item_code": row["item_code"], "category": row["category"], "name": row["name"],
                      "detail": detail, "perishable": csv_store.as_bool(row["perishable"])})

    # Profildeki ilaçlar çantaya kendiliğinden girer.
    meds = s.fetch_all(
        "SELECT um.[user_medID], m.[med_desc], um.[dose] FROM [USER_MEDICINES] um "
        "JOIN [MEDICINES] m ON m.[medID] = um.[medID] WHERE um.[userID] = ? ORDER BY um.[user_medID]",
        (user_id,),
    )
    for m in meds:
        detail = "En az 7 günlük" + (f", {m['dose']}" if m["dose"] else "")
        items.append({"item_code": f"med_{m['user_medID']}", "category": "İlk yardım ve sağlık",
                      "name": m["med_desc"], "detail": detail, "perishable": True})

    state = {r["item_code"]: r for r in s.fetch_all(
        "SELECT [item_code], [is_packed], [expiry_date] FROM [USER_BAG_ITEMS] WHERE [userID] = ?",
        (user_id,))}

    categories, alerts = {}, []
    packed = soon = expired = 0
    for item in items:
        st = state.get(item["item_code"])
        expiry = _as_date(st["expiry_date"]) if st else None
        item["is_packed"] = bool(st["is_packed"]) if st else False
        item["expiry_date"] = expiry
        item["expiry_state"] = _expiry_state(expiry, today) if item["perishable"] else "none"
        packed += item["is_packed"]
        if item["expiry_state"] in ("soon", "expired"):
            days = (expiry - today).days
            if item["expiry_state"] == "soon":
                soon += 1
                message = f"{item['name']}: son kullanma tarihine {days} gün kaldı"
            else:
                expired += 1
                message = f"{item['name']}: son kullanma tarihi geçti"
            alerts.append({"item_code": item["item_code"], "name": item["name"], "expiry_date": expiry,
                           "days_left": days, "message": message})
        categories.setdefault(item["category"], []).append(item)

    total = len(items)
    alerts.sort(key=lambda a: a["expiry_date"])
    return {
        "household": h,
        "season": season,
        "categories": [{"category": k, "items": v} for k, v in categories.items()],
        "progress": {
            "packed": packed, "total": total,
            "percent": round(packed * 100 / total) if total else 0,
            "complete": total > 0 and packed == total,
            "expiring_soon": soon, "expired": expired,
        },
        "alerts": alerts,
    }


@router.get("")
def get_bag(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return build_bag(s, user_id)


@router.get("/alerts")
def get_bag_alerts(user_id: int):
    """Son kullanma tarihi 30 gün içinde dolan ya da geçen ürünler (bildirim için)."""
    with db.session() as s:
        require_user(s, user_id)
        return build_bag(s, user_id)["alerts"]


@router.post("/{item_code}")
def update_bag_item(user_id: int, item_code: str, body: BagItemIn):
    with db.session() as s:
        require_user(s, user_id)
        bag = build_bag(s, user_id)
        codes = {i["item_code"] for c in bag["categories"] for i in c["items"]}
        if item_code not in codes:
            raise HTTPException(status_code=404, detail="Bu ürün çanta listende yok.")
        existing = s.fetch_one(
            "SELECT [is_packed], [expiry_date] FROM [USER_BAG_ITEMS] WHERE [userID] = ? AND [item_code] = ?",
            (user_id, item_code),
        )
        is_packed = body.is_packed if body.is_packed is not None else (
            bool(existing["is_packed"]) if existing else False)
        expiry = _as_date(existing["expiry_date"]) if existing else None
        if body.clear_expiry:
            expiry = None
        elif body.expiry_date is not None:
            expiry = body.expiry_date
        if existing is None:
            s.insert("USER_BAG_ITEMS", {"userID": user_id, "item_code": item_code, "is_packed": is_packed,
                                        "expiry_date": expiry, "update_date": now()})
        else:
            s.execute("UPDATE [USER_BAG_ITEMS] SET [is_packed] = ?, [expiry_date] = ?, [update_date] = ? "
                      "WHERE [userID] = ? AND [item_code] = ?",
                      (is_packed, expiry, now(), user_id, item_code))
        bag = build_bag(s, user_id)
        item = next(i for c in bag["categories"] for i in c["items"] if i["item_code"] == item_code)
        return {"item": item, "progress": bag["progress"], "alerts": bag["alerts"]}
