"""Build the town comparison data from the three AK OGA editions and VGRdL.

Run with paths to downloads 202358, 224078, 224079 and vgrdl_r2b3_bs2025_1.xlsx
in that order. Sources and definitions are in README.md.
"""

import csv
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import median

import openpyxl

OUTPUT = Path(__file__).resolve().parents[2] / "frontend/public/market-history.json"
YEARS = list(range(2014, 2025))
# AK OGA 2025, national medians in figures 4-56 and 4-196.
NATIONAL = {
    "house": [1400, 1470, 1570, 1650, 1740, 1950, 2140, 2470, 2750, 2420, 2400],
    "land": [100, 110, 120, 130, 140, 160, 170, 190, 200, 200, 200],
}
CPI = [94, 94.5, 95, 96.4, 98.1, 99.5, 100, 103.1, 110.2, 116.7, 119.3]


def band(value):
    bounds = [int(v) for v in re.findall(r"\d+", value)]
    if value.startswith("bis"):
        return [0, bounds[0]]
    if value.endswith("mehr"):
        return [bounds[0], None]
    if len(bounds) != 2:
        raise ValueError(value)
    return bounds


def median_band(values):
    low = median(v[0] for v in values)
    high = median(v[1] if v[1] is not None else float("inf") for v in values)
    return [low, None if high == float("inf") else high]


def market_rows(path, edition):
    if edition == 2025:
        data = Path(path).read_bytes()
    else:
        with zipfile.ZipFile(path) as archive:
            suffix = "utf8.csv" if edition == 2021 else ".csv"
            data = archive.read(
                next(n for n in archive.namelist() if n.endswith(suffix))
            )
    try:
        decoded = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = data.decode("cp1252")
    return csv.DictReader(io.StringIO(decoded), delimiter=";")


def build(paths):
    areas = {}
    state_bands = defaultdict(list)
    editions = [
        (2025, paths[2], 55, 199),
        (2023, paths[1], 55, 210),
        (2021, paths[0], 58, 229),
    ]
    for edition, path, house, land in editions:
        for row in market_rows(path, edition):
            raw = row.get("Subkr_ID") or row["Land_Subkreis_ID"]
            key = str(int(float(raw.replace(",", ".")))).zfill(9)
            name = (row.get("Subkr_Name_kurz") or row["Land_Subkreisname"]).strip()
            year = int(row.get("BERJ") or row["Berichtsjahr"])
            if edition == 2025:
                areas.setdefault(key, {"name": name, "house": {}, "land": {}})
            for metric, column in [("house", house), ("land", land)]:
                value = band(row[f"Abb_4_{column}"])
                state_bands[key[:2], metric, year].append(value)
                # Avoid joining reassigned subdistrict codes across editions.
                if key in areas and (
                    key.endswith("0000") or areas[key]["name"] == name
                ):
                    areas[key][metric][year] = value

    regions = {}
    book = openpyxl.load_workbook(paths[3], read_only=True, data_only=True)
    for sheet, metric, scale in [("2.4", "income", 1), ("3", "population", 1000)]:
        rows = iter(book[sheet].values)
        for _ in range(5):
            header = next(rows)
        for row in rows:
            key = "DE" if row[1] == "DE" else str(row[2])
            if key != "DE" and not re.fullmatch(r"\d{2}|\d{5}", key):
                continue
            region = regions.setdefault(key, {"name": row[7]})
            region[metric] = {
                year: round(row[header.index(year)] * scale) for year in YEARS
            }
    for (state, metric, year), values in state_bands.items():
        regions[state].setdefault(metric, {})[year] = median_band(values)
    for metric, values in NATIONAL.items():
        regions["DE"][metric] = dict(zip(YEARS, values, strict=True))
    for city in ("02", "11"):
        regions[city + "000"] = {
            k: regions[city][k] for k in ("name", "income", "population")
        }
    assert len(areas) == 505 and all(key[:5] in regions for key in areas)
    return {
        "cpi": dict(zip(YEARS, CPI, strict=True)),
        "regions": regions,
        "areas": areas,
    }


if __name__ == "__main__":
    OUTPUT.write_text(
        json.dumps(build(sys.argv[1:]), ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
