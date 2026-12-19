"""İlişkisel veritabanına ihtiyaç duymayan sabit içerikler (data/*.csv).
Dosyalar bir kez okunur ve bellekte tutulur."""
import csv
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

FILES = {
    "bag-catalog": "bag_items.csv",
    "first-aid": "first_aid.csv",
    "gathering-areas": "gathering_areas.csv",
    "area-equipment": "area_equipment.csv",
    "nearby-places": "nearby_places.csv",
    "simulation": "simulation_steps.csv",
    "need-items": "need_items.csv",
}


@lru_cache(maxsize=None)
def read(name):
    path = DATA_DIR / FILES[name]
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [dict(row) for row in csv.DictReader(f)]


def as_bool(value):
    return str(value).strip().lower() in ("1", "true", "evet", "yes")
