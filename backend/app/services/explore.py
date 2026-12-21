"""Small, geometry-independent rows shared by the map, ranking and comparison."""

from functools import cache, lru_cache

from app.services import universities
from app.services.match_map import assess_region, municipality_scores
from app.services.regional_context import district_data, population_key, population_register, rows
from app.services.scoring import CATEGORY_LABELS, ScoringService


@cache
def atlas():
    result = {}
    for row in rows("atlas"):
        key = row.pop("key")
        result[key] = {k: float(v) for k, v in row.items() if v}
    return result


@cache
def airports():
    return [
        {"lat": float(r["latitude"]), "lon": float(r["longitude"])}
        for r in rows("scheduled_airports")
    ]


@lru_cache(maxsize=20000)
def airport_distance(lat, lon):
    if lat is None or lon is None:
        return None
    return min((universities.distance(lat, lon, s) for s in airports()), default=None)


@cache
def forest():
    return {
        r["region_ars"]: float(r["forest_share_pct"])
        for r in rows("municipal_land_use_2024")
        if r["forest_share_pct"]
    }


@lru_cache(maxsize=80000)
def nearest(lat, lon, field, kind, top):
    if lat is None or lon is None:
        return None
    best = float("inf")
    for site in universities.candidates(field, kind, top):
        if abs(site["lat"] - lat) * 111 < best:
            best = min(best, universities.distance(lat, lon, site))
    return None if best == float("inf") else best


def explore(session, preferences):
    p = ScoringService.apply_preset_weights(preferences)
    crime, income, labour = district_data()
    hosts = universities.host_keys(p.university_field, p.university_kind, p.university_top)
    output = []
    for r, s in session.exec(municipality_scores()):
        key = population_key(r.ars)
        district = key[:5]
        pop = population_register().get(key)
        status, score, reasons = assess_region(r, s, p, pop)
        offenses = next((x for x in crime.get(district, []) if x["offense_code"] == "------"), {})
        rates = {
            x["offense_code"]: float(x["rate_per_100k"])
            for x in crime.get(district, [])
            if x["rate_per_100k"]
        }
        wage = income.get(district, {})
        jobs = labour.get("06415" if key == "06435014" else district, {})
        output.append(
            {
                **atlas().get(district, {}),
                **atlas().get(key, {}),
                "airport": airport_distance(r.centroid_lat, r.centroid_lon),
                "violent": rates.get("892000"),
                "burglary": rates.get("435*00"),
                "theft": rates.get("****00"),
                "university_host": key in hosts,
                "ars": r.ars,
                "slug": r.slug or r.ars,
                "name": r.name,
                "district": r.district_name,
                "lat": r.centroid_lat,
                "lon": r.centroid_lon,
                "pop": pop,
                "status": status,
                "score": score,
                "reasons": reasons,
                "density": pop / r.area_km2 if pop is not None and r.area_km2 else None,
                "forest": forest().get(key),
                "crime": float(offenses["rate_per_100k"])
                if offenses.get("rate_per_100k")
                else None,
                "income": int(wage["disposable_income_eur_per_resident"])
                if wage.get("disposable_income_eur_per_resident")
                else None,
                "jobs": float(jobs["rate_pct"]) if jobs.get("rate_pct") else None,
                "uni": nearest(
                    r.centroid_lat,
                    r.centroid_lon,
                    p.university_field,
                    p.university_kind,
                    p.university_top,
                ),
                "categories": {
                    k: getattr(s, "score_" + k) if s and getattr(s, "coverage_" + k) > 0 else None
                    for k in CATEGORY_LABELS
                },
            }
        )
    return output
