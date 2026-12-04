from collections import Counter, defaultdict

from sqlalchemy import and_, text
from sqlalchemy.orm import defer
from sqlmodel import Session, select

from app.core.config import settings
from app.models.region import Region
from app.models.score import RegionScoreSnapshot
from app.repositories.region_repository import RegionRepository
from app.schemas.recommendation import RecommendationInput
from app.services import universities
from app.services.regional_context import population_in_range, population_key, population_register
from app.services.scoring import CATEGORY_LABELS, ScoringService


def assess(
    snapshot: RegionScoreSnapshot | None, preferences: RecommendationInput, population: int | None,
    registered_population: int | None = None,
) -> tuple[str, float | None, list[str]]:
    failed = []
    missing = []
    if preferences.population_min is not None or preferences.population_max is not None:
        if registered_population is None:
            missing.append("Einwohnerzahl am 31.12.2025 fehlt.")
        elif not population_in_range(registered_population, preferences.population_min, preferences.population_max):
            failed.append(f"Einwohnerzahl {registered_population} außerhalb der gewählten Grenzen.")
    if snapshot is None:
        return "failed" if failed else "unknown", None, failed + missing + ["Kein Bewertungsdatensatz vorhanden."]
    scores = {}
    coverage = {}
    for key, label in CATEGORY_LABELS.items():
        scores[key] = getattr(snapshot, f"score_{key}")
        coverage[key] = getattr(snapshot, f"coverage_{key}")
        minimum = getattr(preferences, f"min_{key}_score")
        if minimum is None:
            continue
        if coverage[key] <= 0:
            missing.append(f"{label}: Daten fehlen.")
        elif scores[key] < minimum:
            failed.append(f"{label}: {scores[key]:.1f} (Minimum {minimum:g}).")
    mean_coverage = 100 * sum(coverage.values()) / len(coverage)
    if preferences.coverage_min is not None and mean_coverage < preferences.coverage_min:
        failed.append(f"Datenabdeckung: {mean_coverage:.1f} % (Minimum {preferences.coverage_min:g} %).")
    has_fit = any(coverage[key] > 0 and getattr(preferences, f"{key}_weight") > 0 for key in coverage)
    score = ScoringService.weighted_total(scores, preferences, coverage, population) if has_fit else None
    status = "failed" if failed else "unknown" if missing else "matched"
    return status, score, failed + missing


def build_match_map(session: Session, preferences: RecommendationInput, *, boundaries=None) -> dict:
    preferences = ScoringService.apply_preset_weights(preferences)
    state = preferences.state_code
    statement = municipality_scores()
    geometries = {}
    if state:
        statement = statement.where(Region.state_code == state)
        if boundaries is not None:
            geometries = boundaries
        elif session.execute(text("SELECT to_regclass('geo.municipality_boundary')")).scalar():
            geometries = dict(session.execute(text("""
                SELECT ags, ST_AsGeoJSON(ST_SimplifyPreserveTopology(geom, 0.0007), 5)::json
                FROM geo.municipality_boundary WHERE ags LIKE :prefix
            """), {"prefix": state + "%"}).all())

    counts = defaultdict(Counter)
    features = []
    for region, snapshot in session.exec(statement):
        registered = population_register().get(population_key(region.ars))
        status, score, reasons = assess_region(region, snapshot, preferences, registered)
        counts[region.state_code][status] += 1
        if state:
            geometry = geometries.get(region.ars)
            if geometry is None and region.centroid_lon is not None and region.centroid_lat is not None:
                geometry = {"type": "Point", "coordinates": [region.centroid_lon, region.centroid_lat]}
            features.append({"type": "Feature", "geometry": geometry, "properties": {
                "name": region.name, "ars": region.ars, "slug": region.slug or region.ars,
                "status": status, "score": score, "reasons": reasons, "population": registered,
                "period": snapshot.period if snapshot else None,
                "criteria": [
                    {"label": label, "value": getattr(snapshot, f"score_{key}")
                     if snapshot and getattr(snapshot, f"coverage_{key}") > 0 else None,
                     "minimum": getattr(preferences, f"min_{key}_score")}
                    for key, label in CATEGORY_LABELS.items()
                    if getattr(preferences, f"min_{key}_score") is not None
                ],
            }})
    if not state:
        features = (boundaries if boundaries is not None else RegionRepository(session).get_state_boundaries_geojson())["features"]
        for feature in features:
            props = feature["properties"]
            tally = counts[props["state_code"]]
            total = sum(tally.values())
            props.update(name=props["state_name"], total=total, matched=tally["matched"],
                         unknown=tally["unknown"], failed=tally["failed"],
                         score=100 * tally["matched"] / total if total else None,
                         status="matched" if total > tally["unknown"] else "unknown")
    return {"type": "FeatureCollection", "features": features}


def municipality_scores():
    statement = select(Region, RegionScoreSnapshot).outerjoin(
        RegionScoreSnapshot, and_(
            RegionScoreSnapshot.region_id == Region.id,
            RegionScoreSnapshot.profile_key == "base",
            RegionScoreSnapshot.period == settings.default_score_period,
        ),
    ).where(Region.level == "gemeinde").options(defer(RegionScoreSnapshot.explanation_json))
    return statement


def assess_region(region, snapshot, preferences, registered):
    status, score, reasons = assess(snapshot, preferences, region.population, registered)
    if universities.active(preferences):
        result, km, note = universities.evaluate(region, preferences)
        reasons.append(note)
        if result == "failed" or (result == "unknown" and status == "matched"):
            status = result
        if snapshot is not None:
            score = universities.blend(score, km, preferences)
    return status, score, reasons
