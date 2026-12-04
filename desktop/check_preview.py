"""Run in the unpacked payload directory with backend on PYTHONPATH."""

from unittest.mock import patch

from fastapi.testclient import TestClient

from desktop import app
from review import online  # noqa: I001

with TestClient(app, base_url="http://127.0.0.1") as client:
    assert client.get("/finder").status_code == 200
    info = client.get("/desktop-info").json()
    assert 0 < info["scored"] <= info["total"]
    payload = dict.fromkeys(
        (
            "climate_weight",
            "air_weight",
            "safety_weight",
            "demographics_weight",
            "amenities_weight",
            "landuse_weight",
            "oepnv_weight",
        ),
        2,
    )
    payload.update(university_field="Tiermedizin", university_km=40)
    assert client.post("/api/v1/recommendations", json=payload).json()["items"]
    states = client.post("/api/v1/recommendations/map", json=payload).json()["features"]
    assert len(states) == 16
    workspace = client.post("/api/v1/explore", json=payload).json()
    assert len(workspace) == info["total"]
    berlin = next(row for row in workspace if row["ars"] == "11000000")
    assert berlin["crime"] and berlin["income"] and berlin["uni"] < 40
    inhabited = [r for r in workspace if r["pop"]]
    assert len(inhabited) == 10752
    for key in ("primary", "secondary", "upper"):
        assert sum(r.get(key) is not None for r in inhabited) == 10749
    for key in ("u3", "kita", "staff", "airport", "violent", "gigabit"):
        assert all(r.get(key) is not None and r[key] >= 0 for r in inhabited)
    assert 0 < berlin["primary"] < 20 and 0 < berlin["staff"] < 15
    online.cache_clear()
    with patch("review.urlopen", side_effect=OSError("offline")):
        profile = client.get("/api/v1/regions/berlin").json()
        assert profile["offline_notice"] and profile["settlement"]["residents"]
        assert profile["geometry"] and profile["region"]["ars"] == "11000000"
    print("Preview checks passed", info)
