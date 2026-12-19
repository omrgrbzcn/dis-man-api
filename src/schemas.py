"""İstek gövdeleri (POST)."""
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field

AgeGroup = Literal["adult", "child", "baby", "elderly"]
FamilyStatusCode = Literal["unknown", "safe", "noPhone", "needsHelp"]
FamilyPlanCode = Literal["none", "stayHome", "goToGathering", "goToRelative", "needsPickup"]
DisasterCode = Literal["earthquake", "flood", "fire"]


class Location(BaseModel):
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)


class RegisterIn(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    phone: str
    password: str = Field(min_length=6, max_length=72)
    remember: bool = False


class LoginIn(BaseModel):
    phone: str
    password: str
    remember: bool = False


class TokenIn(BaseModel):
    token: str = Field(min_length=10, max_length=200)


class AddressIn(BaseModel):
    address_desc: str = Field(min_length=1, max_length=250)
    city: Optional[str] = Field(None, max_length=50)
    district: Optional[str] = Field(None, max_length=50)
    quarter: Optional[str] = Field(None, max_length=50)
    street: Optional[str] = Field(None, max_length=50)
    building: Optional[str] = Field(None, max_length=50)
    floor: Optional[str] = Field(None, max_length=50)
    door_number: Optional[str] = Field(None, max_length=50)


class NamesIn(BaseModel):
    """Hastalık listesi gibi metin listeleri. Liste tamamen değiştirilir."""
    names: list[str] = Field(default_factory=list)


class MedicineIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    dose: Optional[str] = Field(None, max_length=100)


class PetIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    kind: Optional[str] = Field(None, max_length=50)
    note: Optional[str] = Field(None, max_length=100)


class LocationIn(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_m: Optional[int] = Field(None, ge=0)


class SendCodeIn(BaseModel):
    phone: str


class FamilyIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    relation: str = Field(min_length=1, max_length=50)
    age_group: AgeGroup = "adult"
    lives_with_me: bool = True
    phone: Optional[str] = None
    verification_id: Optional[int] = None
    code: Optional[str] = None
    illnesses: list[str] = Field(default_factory=list)


class FamilyStatusIn(BaseModel):
    status: Optional[FamilyStatusCode] = None
    plan: Optional[FamilyPlanCode] = None
    note: Optional[str] = Field(None, max_length=250)
    updated_by: str = Field("Aile üyesi", max_length=100)


class BagItemIn(BaseModel):
    is_packed: Optional[bool] = None
    expiry_date: Optional[date] = None
    clear_expiry: bool = False


class QuickReportIn(Location):
    disaster: DisasterCode
    report_code: str


class NeedIn(Location):
    item_name: str = Field(min_length=1, max_length=50)
    quantity: int = Field(1, ge=1, le=1000)
    note: Optional[str] = Field(None, max_length=250)


class HazardIn(BaseModel):
    user_id: Optional[int] = None
    hazard_type: Literal["roadCollapse", "gasLeak", "powerLine", "damagedBuilding", "flooding", "fire"]
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class FloodReportIn(Location):
    user_id: int
    water_level: Literal["ankle", "knee", "waist", "impassable"]
    is_rising: bool = False
    note: Optional[str] = Field(None, max_length=250)


class TriageIn(Location):
    user_id: int
    level: Literal["red", "yellow", "green", "critical"]
    note: Optional[str] = Field(None, max_length=500)


class VolunteerIn(BaseModel):
    is_available: Optional[bool] = None
    night_ok: Optional[bool] = None
    radius_km: Optional[int] = Field(None, ge=1, le=10)


class IdsIn(BaseModel):
    ids: list[int] = Field(default_factory=list)


class CertificateIn(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)


class HelpCallIn(BaseModel):
    requester_user_id: Optional[int] = None
    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=250)
    skill_id: Optional[int] = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class UserRefIn(BaseModel):
    user_id: int
