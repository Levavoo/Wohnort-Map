"""Approximate distances to reported university towns, across state borders."""

import json
from functools import cache, lru_cache
from math import asin, cos, radians, sin, sqrt

from app.services.regional_context import TABLES


@cache
def directory():
    return json.loads((TABLES / "universities.json").read_text(encoding="utf8"))


def distance(lat, lon, site):
    a = sin(radians(site["lat"] - lat) / 2) ** 2
    a += cos(radians(lat)) * cos(radians(site["lat"])) * sin(radians(site["lon"] - lon) / 2) ** 2
    return 12742 * asin(sqrt(min(1, a)))


@lru_cache(maxsize=128)
def candidates(field, kind, top):
    data = directory()
    places = {}
    for s in data["sites"]:
        if field and field not in s["fields"] or kind and kind != s["kind"]:
            continue
        ranks = data["ranks"].get(s["dfg"], [])
        if top and (not ranks or ranks[0]["rank"] > top):
            continue
        places.setdefault((s["lat"], s["lon"]), s)
    return tuple(places.values())


@lru_cache(maxsize=128)
def host_keys(field, kind, top):
    mapping = json.loads((TABLES / "university_hosts.json").read_text(encoding="utf8"))
    return frozenset(mapping[str(site["id"])] for site in candidates(field, kind, top))


def active(p):
    return bool(
        p.university_mode in {"host", "radius"}
        or p.university_weight
        or p.university_km is not None
        or p.university_field
        or p.university_kind
        or p.university_top
    )


def evaluate(region, p):
    """A subject/type/rank alone implies a 30 km requirement. Weight alone has no cutoff."""
    if p.university_mode == "host":
        from app.services.regional_context import population_key
        matched = population_key(region.ars) in host_keys(p.university_field, p.university_kind, p.university_top)
        return ("matched", 0, "Passender Hochschulort.") if matched else ("failed", None, "Kein passender Hochschulort.")
    lat, lon = region.centroid_lat, region.centroid_lon
    if lat is None or lon is None:
        return "unknown", None, "Gemeindekoordinaten fehlen."
    radius = p.university_km
    if radius is None and (p.university_mode == "radius" or p.university_field or p.university_kind or p.university_top):
        radius = 30
    best = float("inf")
    nearest = None
    for site in candidates(p.university_field, p.university_kind, p.university_top):
        if abs(site["lat"] - lat) * 111 > min(best, radius if radius is not None else best):
            continue
        km = distance(lat, lon, site)
        if km < best:
            best, nearest = km, site
    if nearest is None or (radius is not None and best > radius):
        return "failed", None, f"Kein passender Hochschulort im Verzeichnis bis {radius} km."
    return (
        "matched",
        best,
        f"{nearest['town']} · {nearest['name']} · ca. {best:.1f} km Luftlinie zum Hochschulort.",
    )


def blend(score, km, p):
    if not p.university_weight or km is None:
        return score
    base = sum(
        getattr(p, k + "_weight")
        for k in ("climate", "air", "safety", "demographics", "amenities", "landuse", "oepnv")
    )
    proximity = max(0, 100 - km)
    return round(
        ((score or 0) * base + proximity * p.university_weight) / (base + p.university_weight), 2
    )
