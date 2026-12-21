"""Check the shipped offline network, including disconnected targets and route distances."""
import json
from pathlib import Path

import pytest


@pytest.mark.parametrize("area", ["giessen", "heuchelheim"])
def test_walking_routes_follow_edges_to_named_targets(area):
    folder = Path(__file__).resolve().parents[2] / "frontend/public/walking"
    data = json.loads((folder / f"{area}.json").read_text())
    edges = {tuple(edge) for edge in data["edges"]}
    for kind, routes in data["routes"].items():
        assert len(routes) == len(data["nodes"])
        if area == "heuchelheim" and kind == "campus":
            assert not any(routes)
            continue
        assert any(routes)
        for node, entry in enumerate(routes):
            if entry is None:
                continue
            distance, target, following = entry
            assert data["names"][target] and distance >= 0
            if following < 0:
                assert distance <= 15
                continue
            assert tuple(sorted((node, following))) in edges
            assert routes[following][1] == target
            assert routes[following][0] <= distance
