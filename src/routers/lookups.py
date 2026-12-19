"""Sözlük tabloları: uygulamadaki seçenek listeleri."""
from fastapi import APIRouter

from deps import db

router = APIRouter(tags=["Sözlükler"])


@router.get("/lookups")
def lookups():
    with db.session() as s:
        return {
            "disasters": s.fetch_all(
                "SELECT [disasterID], [disaster_code], [disaster_name], [disaster_desc] "
                "FROM [DISASTERS] ORDER BY [disasterID]"),
            "age_groups": s.fetch_all(
                "SELECT [age_groupID], [age_group_code], [age_group_name] FROM [AGE_GROUPS] ORDER BY [age_groupID]"),
            "family_statuses": s.fetch_all(
                "SELECT [statusID], [status_code], [status_name] FROM [FAMILY_STATUSES] ORDER BY [statusID]"),
            "family_plans": s.fetch_all(
                "SELECT [planID], [plan_code], [plan_name] FROM [FAMILY_PLANS] ORDER BY [planID]"),
            "illnesses": s.fetch_all(
                "SELECT [illnessID], [illnes_desc] FROM [ILLNESSES] ORDER BY [illnessID]"),
            "skills": s.fetch_all(
                "SELECT [skillID], [skill_name], [skill_desc], [needs_cert] FROM [USER_SKILLS] ORDER BY [skillID]"),
            "equipment": s.fetch_all(
                "SELECT [equipmentID], [equipment_name] FROM [EQUIPMENT] ORDER BY [equipmentID]"),
            "hazard_types": s.fetch_all(
                "SELECT [hazard_typeID], [hazard_code], [hazard_name] FROM [HAZARD_TYPES] ORDER BY [hazard_typeID]"),
            "need_statuses": s.fetch_all(
                "SELECT [need_statusID], [status_code], [status_name] FROM [NEED_STATUSES] ORDER BY [need_statusID]"),
            "address_types": s.fetch_all(
                "SELECT [rec_address_typeID], [rec_address_type_name] FROM [REC_ADDRESS_TYPES] "
                "ORDER BY [rec_address_typeID]"),
            "report_types": s.fetch_all(
                "SELECT r.[report_typeID], d.[disaster_code], r.[report_code], r.[report_title], "
                "r.[report_subtitle], r.[is_urgent], r.[is_safe] "
                "FROM [REPORT_TYPES] r JOIN [DISASTERS] d ON d.[disasterID] = r.[disasterID] "
                "ORDER BY r.[report_typeID]"),
        }
