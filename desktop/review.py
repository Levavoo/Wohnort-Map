"""Read-only snapshot adapters. Ranking, filters and settlement logic stay in the fork."""

import json
from functools import lru_cache
from http.client import HTTPException as TransportError
from urllib.parse import quote
from urllib.request import urlopen

from app.core.db import engine, get_session
from app.models import Region
from app.repositories.region_repository import RegionRepository
from app.schemas.recommendation import RecommendationInput
from app.schemas.region import (
    RegionBase,
    RegionDetailResponse,
    ScoreCoverage,
    ScoreFreshness,
    ScoreQualitySummary,
)
from app.services.match_map import build_match_map
from app.services.regional_context import settlement_context
from app.services.scoring import CATEGORY_LABELS, ScoringService
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlmodel import Session, select

router = APIRouter()
BASE = "https://api.wohnortkompass.oklabflensburg.de/api/v1/"
DB = Depends(get_session)


def stats():
    with engine.connect() as db:
        return {
            "mode": "Vorschau",
            "total": db.scalar(text("SELECT count(*) FROM region")),
            "scored": db.scalar(text("SELECT count(*) FROM region_score_snapshot")),
        }


@lru_cache(maxsize=32)
def online(path):
    try:
        with urlopen(BASE + path, timeout=12) as response:
            return json.load(response)
    except (OSError, TransportError, ValueError) as exc:
        raise HTTPException(503, "Online-Daten momentan nicht verfügbar.") from exc


def lookup(db, key):
    region = RegionRepository(db).get_by_ars(key)
    if region is None:
        raise HTTPException(404, "Gemeinde nicht gefunden")
    return region


def shapes(db, prefix):
    return {
        key: json.loads(value)
        for key, value in db.execute(
            text("SELECT ags,geometry FROM shapes WHERE ags LIKE :p"),
            {"p": prefix + "%"},
        )
    }


@router.get("/regions/state-boundaries")
def states(state_code: str | None = None, session: Session = DB):
    data = shapes(session, "DE")["DE"]
    if state_code:
        data["features"] = [
            f for f in data["features"] if f["properties"]["state_code"] == state_code
        ]
    return data


@router.post("/recommendations/map")
def match(payload: RecommendationInput, session: Session = DB):
    geo = (
        shapes(session, payload.state_code)
        if payload.state_code
        else states(None, session)
    )
    return build_match_map(session, payload, boundaries=geo)


@router.get("/regions")
@router.get("/regions/search/autocomplete")
def search(
    q: str = "",
    state_code: str | None = None,
    limit: int = Query(20, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    session: Session = DB,
):
    query = select(Region)
    if state_code:
        query = query.where(Region.state_code == state_code)
    term = q.strip().casefold()
    matches = [
        r
        for r in session.exec(query.order_by(Region.name))
        if term in r.name.casefold() or r.ars.startswith(term) or term in (r.slug or "")
    ]
    matches.sort(key=lambda r: not r.name.casefold().startswith(term))
    if not matches and term.isdigit() and len(term) == 5:
        return online(
            "regions/search/autocomplete?q=" + term + "&limit=" + str(min(limit, 50))
        )
    return {"items": matches[offset : offset + limit]}


@router.get("/regions/{key}")
def detail(key: str, session: Session = DB):
    r = lookup(session, key)
    context = settlement_context(r.ars)
    try:
        return dict(online("regions/" + r.ars), settlement=context)
    except HTTPException:
        snapshot = RegionRepository(session).get_score_snapshot(r.id)
        scores = {k: getattr(snapshot, "score_" + k, 0) for k in CATEGORY_LABELS}
        coverage = {k: getattr(snapshot, "coverage_" + k, 0) for k in CATEGORY_LABELS}
        scores["total"] = ScoringService.coverage_adjusted_total(scores, coverage)
        result = RegionDetailResponse(
            region=RegionBase.model_validate(r),
            settlement=context,
            scores=scores,
            coverage=ScoreCoverage(**coverage),
            freshness=ScoreFreshness(),
            quality=ScoreQualitySummary(),
            highlights=[],
            source_links=[],
            geometry=shapes(session, r.ars).get(r.ars),
        )
        return dict(
            result.model_dump(),
            offline_notice="Online-Ortsprofil nicht erreichbar. Fehlende Werte können als 0 erscheinen. Bitte nur verfügbare lokale Daten verwenden.",
        )


@router.get("/regions/{key}/{layer}/{category}")
def points(key: str, layer: str, category: str, session: Session = DB):
    if (
        layer not in ("amenities", "accidents")
        or not category.replace("_", "").isalnum()
    ):
        raise HTTPException(404)
    return online(f"regions/{lookup(session, key).ars}/{layer}/{quote(category)}")


@router.get("/compare")
def compare(ars: str, session: Session = DB):
    keys = [lookup(session, k.strip()).ars for k in ars.split(",")[:3]]
    try:
        return online("compare?ars=" + ",".join(keys))
    except HTTPException:
        p = RecommendationInput(**{k + "_weight": 1 for k in CATEGORY_LABELS})
        return ScoringService(session).get_recommendations(p, include_ars=keys)


@router.get("/metadata/indicators")
def metadata():
    return online("metadata/indicators")
