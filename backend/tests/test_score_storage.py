from sqlmodel import Session, SQLModel, create_engine

from app.models import Region, RegionScoreSnapshot


def test_score_timestamp_round_trip():
    """The existing schema stores UTC timestamps without timezone information."""
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        region = Region(ars="01001000", name="Flensburg", state_code="01", state_name="Schleswig-Holstein")
        session.add(region)
        session.flush()
        snapshot = RegionScoreSnapshot(region_id=region.id, period="current")
        session.add(snapshot)
        session.commit()
        session.refresh(snapshot)
        assert snapshot.updated_at.tzinfo is None
