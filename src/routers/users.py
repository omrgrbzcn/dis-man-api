"""Profil: adres, hastalıklar, ilaçlar, evcil hayvanlar, konum, hazırlık."""
from fastapi import APIRouter

from deps import db, get_or_create, last_location, not_found, now, require_user
from schemas import AddressIn, LocationIn, MedicineIn, NamesIn, PetIn

router = APIRouter(prefix="/users/{user_id}", tags=["Profil"])

HOME_ADDRESS_TYPE = 1  # REC_ADDRESS_TYPES: 1 = ev


def _address(s, user_id):
    return s.fetch_one(
        "SELECT [rec_addressID], [rec_address_name], [city], [district], [quarter], [street], "
        "[building], [floor], [door_number], [address_decs] AS [address_desc], [update_date] "
        "FROM [RECOVERY_ADDRESSES] WHERE [userID] = ? AND [rec_address_typeID] = ?",
        (user_id, HOME_ADDRESS_TYPE),
    )


def _illnesses(s, user_id):
    rows = s.fetch_all(
        "SELECT i.[illnessID], i.[illnes_desc] FROM [USER_ILLNESSES] ui "
        "JOIN [ILLNESSES] i ON i.[illnessID] = ui.[illnessID] WHERE ui.[userID] = ? ORDER BY i.[illnessID]",
        (user_id,),
    )
    return rows


def _medicines(s, user_id):
    return s.fetch_all(
        "SELECT um.[user_medID], m.[medID], m.[med_desc] AS [name], um.[dose] FROM [USER_MEDICINES] um "
        "JOIN [MEDICINES] m ON m.[medID] = um.[medID] WHERE um.[userID] = ? ORDER BY um.[user_medID]",
        (user_id,),
    )


def _pets(s, user_id):
    return s.fetch_all(
        "SELECT [petID], [pet_name] AS [name], [pet_kind] AS [kind], [pet_note] AS [note] "
        "FROM [PETS] WHERE [userID] = ? ORDER BY [petID]",
        (user_id,),
    )


def set_illness_links(s, table, owner_col, owner_id, names):
    """Hastalık listesini tamamen değiştirir; listede olmayan hastalıkları sözlüğe ekler."""
    s.execute(f"DELETE FROM [{table}] WHERE [{owner_col}] = ?", (owner_id,))
    seen = set()
    for name in names:
        if not name or not name.strip():
            continue
        illness_id = get_or_create(s, "ILLNESSES", "illnessID", "illnes_desc", name[:50])
        if illness_id in seen:
            continue
        seen.add(illness_id)
        s.insert(table, {owner_col: owner_id, "illnessID": illness_id})


@router.get("")
def get_profile(user_id: int):
    with db.session() as s:
        user = require_user(s, user_id)
        family_count = s.scalar("SELECT COUNT(*) AS [n] FROM [FAMILY] WHERE [userID] = ?", (user_id,))
        return {
            **user,
            "address": _address(s, user_id),
            "illnesses": _illnesses(s, user_id),
            "medicines": _medicines(s, user_id),
            "pets": _pets(s, user_id),
            "family_count": family_count,
            "last_location": last_location(s, user_id),
        }


@router.get("/address")
def get_address(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return _address(s, user_id)


@router.post("/address")
def save_address(user_id: int, body: AddressIn):
    values = {
        "city": body.city, "district": body.district, "quarter": body.quarter,
        "street": body.street, "building": body.building, "floor": body.floor,
        "door_number": body.door_number, "address_decs": body.address_desc, "update_date": now(),
    }
    with db.session() as s:
        require_user(s, user_id)
        existing = _address(s, user_id)
        if existing is None:
            s.insert("RECOVERY_ADDRESSES", {
                "rec_address_typeID": HOME_ADDRESS_TYPE, "userID": user_id,
                "rec_address_name": "Ev", **values,
            }, pk="rec_addressID")
        else:
            sets = ", ".join(f"[{k}] = ?" for k in values)
            s.execute(f"UPDATE [RECOVERY_ADDRESSES] SET {sets} WHERE [rec_addressID] = ?",
                      (*values.values(), existing["rec_addressID"]))
        return _address(s, user_id)


@router.get("/illnesses")
def get_illnesses(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return _illnesses(s, user_id)


@router.post("/illnesses")
def set_illnesses(user_id: int, body: NamesIn):
    with db.session() as s:
        require_user(s, user_id)
        set_illness_links(s, "USER_ILLNESSES", "userID", user_id, body.names)
        return _illnesses(s, user_id)


@router.get("/medicines")
def get_medicines(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return _medicines(s, user_id)


@router.post("/medicines", status_code=201)
def add_medicine(user_id: int, body: MedicineIn):
    with db.session() as s:
        require_user(s, user_id)
        med_id = get_or_create(s, "MEDICINES", "medID", "med_desc", body.name)
        s.insert("USER_MEDICINES", {"userID": user_id, "medID": med_id, "dose": body.dose,
                                    "create_date": now()}, pk="user_medID")
        return _medicines(s, user_id)


@router.post("/medicines/{user_med_id}/delete")
def delete_medicine(user_id: int, user_med_id: int):
    with db.session() as s:
        count = s.execute("DELETE FROM [USER_MEDICINES] WHERE [user_medID] = ? AND [userID] = ?",
                          (user_med_id, user_id))
        if count == 0:
            raise not_found("İlaç")
        return _medicines(s, user_id)


@router.get("/pets")
def get_pets(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return _pets(s, user_id)


@router.post("/pets", status_code=201)
def add_pet(user_id: int, body: PetIn):
    with db.session() as s:
        require_user(s, user_id)
        s.insert("PETS", {"userID": user_id, "pet_name": body.name, "pet_kind": body.kind,
                          "pet_note": body.note}, pk="petID")
        return _pets(s, user_id)


@router.post("/pets/{pet_id}/delete")
def delete_pet(user_id: int, pet_id: int):
    with db.session() as s:
        count = s.execute("DELETE FROM [PETS] WHERE [petID] = ? AND [userID] = ?", (pet_id, user_id))
        if count == 0:
            raise not_found("Evcil hayvan")
        return _pets(s, user_id)


@router.post("/location", status_code=201)
def save_location(user_id: int, body: LocationIn):
    with db.session() as s:
        require_user(s, user_id)
        s.insert("USER_LOCATIONS", {"userID": user_id, "latitude": body.latitude,
                                    "longitude": body.longitude, "accuracy_m": body.accuracy_m,
                                    "recorded_at": now()}, pk="locationID")
        return last_location(s, user_id)


@router.get("/prep")
def get_prep(user_id: int):
    with db.session() as s:
        require_user(s, user_id)
        return s.fetch_all("SELECT [prep_code], [completed_at] FROM [USER_PREP] WHERE [userID] = ?",
                           (user_id,))


@router.post("/prep/{prep_code}/complete")
def complete_prep(user_id: int, prep_code: str):
    prep_code = prep_code[:30]
    with db.session() as s:
        require_user(s, user_id)
        exists = s.scalar("SELECT COUNT(*) AS [n] FROM [USER_PREP] WHERE [userID] = ? AND [prep_code] = ?",
                          (user_id, prep_code))
        if not exists:
            s.insert("USER_PREP", {"userID": user_id, "prep_code": prep_code, "completed_at": now()})
        return s.fetch_all("SELECT [prep_code], [completed_at] FROM [USER_PREP] WHERE [userID] = ?",
                           (user_id,))
