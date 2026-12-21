from types import SimpleNamespace

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings
from app.models import Region, RegionScoreSnapshot
from app.schemas.recommendation import RecommendationInput
from app.services.explore import explore
from app.services.match_map import build_match_map
from app.services.scoring import ScoringService
from app.services.universities import blend, directory, evaluate


def preferences(**changes):
    return RecommendationInput(
        climate_weight=1,
        air_weight=0,
        safety_weight=0,
        demographics_weight=0,
        amenities_weight=0,
        landuse_weight=0,
        oepnv_weight=0,
        **changes,
    )


def test_edition_integrity():
    data = directory()
    sites = data["sites"]
    assert len({s["state"] for s in sites}) == 16
    assert len({s["id"] for s in sites}) == 687
    assert sum(s["students"] for s in sites) + 4070 + 1547 == 2864160
    assert len(data["ranks"]) == 113
    assert {s["town"] for s in sites if "Tiermedizin" in s["fields"]} == {
        "Berlin",
        "Hannover",
        "Leipzig",
        "Gießen",
        "München",
    }
    for ranks in data["ranks"].values():
        assert ranks[0]["field"] == "Gesamt" and ranks[0]["count"] == 113
        for r in ranks:
            assert 1 <= r["rank"] <= r["count"] and r["millions"] > 0


def test_same_institution_must_meet_all_conditions():
    berlin = SimpleNamespace(centroid_lat=52.52, centroid_lon=13.41)
    assert evaluate(berlin, preferences(university_field="Tiermedizin"))[0] == "matched"
    assert (
        evaluate(
            berlin, preferences(university_field="Tiermedizin", university_kind="Fachhochschulen")
        )[0]
        == "failed"
    )
    assert evaluate(berlin, preferences(university_top=1))[0] == "failed"
    berlin.centroid_lat = None
    assert evaluate(berlin, preferences(university_km=50))[0] == "unknown"
    assert blend(40, 20, preferences(university_weight=1)) == 60
    assert blend(40, 20, preferences()) == 40


def test_map_and_finder_filter_before_limit_and_agree_on_score():
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        session.connection().connection.create_function("to_regclass", 1, lambda _: None)
        for i, (name, lat, lon, score) in enumerate(
            [("Potsdam", 52.4, 13.06, 90), ("Rand Berlin", 52.52, 13.2, 50)]
        ):
            region = Region(
                ars=str(i),
                name=name,
                state_name="Brandenburg",
                state_code="12",
                level="gemeinde",
                centroid_lat=lat,
                centroid_lon=lon,
            )
            session.add(region)
            session.flush()
            session.add(
                RegionScoreSnapshot(
                    region_id=region.id,
                    period=settings.default_score_period,
                    score_climate=score,
                    coverage_climate=1,
                )
            )
        session.commit()
        service = ScoringService(session)
        assert (
            service.get_recommendations(
                preferences(state_code="12"), limit=1, include_details=False
            )
            .items[0]
            .name
            == "Potsdam"
        )
        p = preferences(
            state_code="12", university_field="Tiermedizin", university_km=20, university_weight=4
        )
        result = service.get_recommendations(p, limit=1, include_details=False).items[0]
        assert result.name == "Rand Berlin" and "FU Berlin" in result.reason
        features = {
            f["properties"]["name"]: f["properties"]
            for f in build_match_map(session, p)["features"]
        }
        assert features["Potsdam"]["status"] == "failed"
        assert features[result.name]["status"] == "matched"
        assert features[result.name]["score"] == result.score_profile
        workspace = {row["name"]: row for row in explore(session, p)}
        for name, feature in features.items():
            assert workspace[name]["status"] == feature["status"]
            assert workspace[name]["score"] == feature["score"]
        assert workspace[result.name]["uni"] < 20
        assert workspace["Potsdam"]["uni"] > 20
        # Both towns qualify here. Weighting must reorder them before the limit.
        broader = p.model_copy(update={"university_km": 60})
        ranked = service.get_recommendations(broader, limit=1).items[0]
        assert ranked.name == "Rand Berlin"
        assert "Hochschulnähe" in ranked.calculation_details[-1]


def test_veterinary_host_municipalities_and_radius():
    from app.services.universities import host_keys

    hosts = host_keys("Tiermedizin", None, None)
    assert hosts == {"11000000", "09162000", "06531005", "03241001", "14713000"}
    assert {key for key in hosts if key[:2] in {"03", "06"}} == {"06531005", "03241001"}
    neighbour = SimpleNamespace(ars="06531007", centroid_lat=50.58, centroid_lon=8.63)
    assert evaluate(neighbour, preferences(university_field="Tiermedizin", university_mode="host"))[0] == "failed"
    assert evaluate(neighbour, preferences(university_field="Tiermedizin", university_mode="radius"))[0] == "matched"
