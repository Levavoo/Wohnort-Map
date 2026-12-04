"""Build the portable review database from public municipality lists and BKG VG250."""

import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path
from urllib.request import urlopen

import pyproj
import shapefile
import shapely
from shapely.geometry import shape
from shapely.ops import transform
from sqlalchemy import text
from sqlmodel import Session, SQLModel, create_engine

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
os.environ.update(DATABASE_URL="sqlite://", DEFAULT_SCORE_PERIOD="current")
from app.models import Region, RegionScoreSnapshot
from app.services.regional_context import population_key, population_register

BASE = "https://api.wohnortkompass.oklabflensburg.de/api/v1/"
VG = "https://daten.gdz.bkg.bund.de/produkte/vg/vg250_ebenen_1231/aktuell/vg250_12-31.utm32s.shape.ebenen.zip"
CATEGORIES = [
    "climate",
    "air",
    "safety",
    "demographics",
    "amenities",
    "landuse",
    "oepnv",
]
cache = Path("cache")
cache.mkdir(exist_ok=True)


def fetch(name, path):
    file = cache / name
    if not file.exists():
        with urlopen(BASE + path, timeout=90) as response:
            data = json.load(response)
        file.write_text(json.dumps(data))
        time.sleep(1)
    return json.loads(file.read_text())


def boundaries():
    archive = Path("vg.zip")
    if not archive.exists():
        with urlopen(VG, timeout=180) as response:
            archive.write_bytes(response.read())
    project = pyproj.Transformer.from_crs(25832, 4326, always_xy=True).transform
    out = {}
    with zipfile.ZipFile(archive) as z:
        reader = shapefile.Reader(
            **{
                ext: io.BytesIO(z.read("vg250_ebenen_1231/VG250_GEM." + ext))
                for ext in ("shp", "shx", "dbf")
            }
        )
        for row in reader.iterShapeRecords():
            if row.record.GF != 4:
                continue
            key = row.record.AGS
            geom = shape(row.shape.__geo_interface__)
            out[key] = geom.union(out[key]) if key in out else geom
    return {
        k: shapely.to_geojson(
            shapely.set_precision(transform(project, g.simplify(90)), 0.00001)
        )
        for k, g in out.items()
    }


def build():
    geo = cache / "shapes.json"
    if not geo.exists():
        geo.write_text(json.dumps(boundaries()))
    shapes = json.loads(geo.read_text())
    shapes["DE"] = json.dumps(fetch("states", "regions/state-boundaries"))
    regions = {}
    for offset in range(0, 30000, 1000):
        batch = fetch(str(offset), f"regions?limit=1000&offset={offset}")["items"]
        regions.update({r["ars"]: r for r in batch if r["level"] == "gemeinde"})
        if len(batch) < 1000:
            break
    scores = {}
    for state in range(1, 17):
        for cat in CATEGORIES:
            batch = fetch(
                f"{state:02}-{cat}", f"rankings/top/{state:02}/{cat}?limit=100"
            )["items"]
            scores.update({r["ars"]: r for r in batch})
    if len(regions) < 10000 or len(scores) < 1000:
        raise ValueError("Incomplete snapshot")
    temp = Path("review.build.db")
    temp.unlink(missing_ok=True)
    engine = create_engine("sqlite:///" + str(temp))
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db:
        db.execute(
            text("CREATE TABLE shapes(ags TEXT PRIMARY KEY, geometry TEXT NOT NULL)")
        )
        db.execute(
            text("INSERT INTO shapes VALUES (:k,:v)"),
            [{"k": k, "v": v} for k, v in shapes.items()],
        )
        ordered = sorted(regions.items())
        db.bulk_insert_mappings(
            Region,
            [
                dict(r, id=i, population=population_register().get(population_key(k)))
                for i, (k, r) in enumerate(ordered, 1)
            ],
        )
        db.bulk_insert_mappings(
            RegionScoreSnapshot,
            [
                dict(
                    region_id=i,
                    period="current",
                    **{
                        prefix + c: scores[k][prefix + c]
                        for c in CATEGORIES
                        for prefix in ("score_", "coverage_")
                    },
                )
                for i, (k, r) in enumerate(ordered, 1)
                if k in scores
            ],
        )
        db.commit()
    engine.dispose()
    temp.replace("review.db")
    print(
        len(regions),
        "municipalities,",
        len(regions.keys() & scores.keys()),
        "scored,",
        len(regions.keys() & shapes.keys()),
        "polygons",
    )


if __name__ == "__main__":
    build()
