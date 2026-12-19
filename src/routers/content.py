"""Sabit içerikler (CSV): ilk yardım, toplanma alanları, yakın yerler, simülasyon, çanta kataloğu."""
from typing import Optional

from fastapi import APIRouter, HTTPException

import csv_store
from deps import distance_m

router = APIRouter(prefix="/content", tags=["İçerik (CSV)"])


@router.get("/first-aid")
def first_aid():
    topics = {}
    for row in csv_store.read("first-aid"):
        topic = topics.setdefault(row["topic"], {
            "topic": row["topic"], "keywords": row["keywords"].split("|"), "steps": []})
        topic["steps"].append(row["step_text"])
    return list(topics.values())


@router.get("/gathering-areas")
def gathering_areas():
    equipment = csv_store.read("area-equipment")
    return [{**a, "latitude": float(a["latitude"]), "longitude": float(a["longitude"]),
             "equipment": [{"item": e["item"], "count": int(e["count"])}
                           for e in equipment if e["area_id"] == a["area_id"]]}
            for a in csv_store.read("gathering-areas")]


@router.get("/nearby")
def nearby(kind: Optional[str] = None, latitude: Optional[float] = None, longitude: Optional[float] = None):
    """Toplanma alanı, eczane, hastane. Konum verilirse yakından uzağa sıralanır.
    Uygulama bu listeyi önceden indirip internetsiz kullanabilir."""
    places = []
    for p in csv_store.read("nearby-places"):
        if kind and p["kind"] != kind:
            continue
        item = {**p, "latitude": float(p["latitude"]), "longitude": float(p["longitude"])}
        if latitude is not None and longitude is not None:
            item["distance_m"] = distance_m(latitude, longitude, item["latitude"], item["longitude"])
        places.append(item)
    if latitude is not None and longitude is not None:
        places.sort(key=lambda p: p["distance_m"])
    return places


@router.get("/simulation")
def simulation():
    return [{**r, "step_no": int(r["step_no"]), "is_dont": csv_store.as_bool(r["is_dont"])}
            for r in csv_store.read("simulation")]


@router.get("/{name}")
def raw_content(name: str):
    """CSV dosyasını olduğu gibi verir: bag-catalog, need-items, ..."""
    if name not in csv_store.FILES:
        raise HTTPException(status_code=404, detail=f"İçerik yok. Seçenekler: {sorted(csv_store.FILES)}")
    return csv_store.read(name)
