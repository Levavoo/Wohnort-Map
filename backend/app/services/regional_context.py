"""Look up the versioned settlement datasets by their publisher's geographic keys."""
import csv
from collections import defaultdict
from functools import cache
from pathlib import Path

TABLES = Path(__file__).resolve().parents[3] / "resources" / "2026-12" / "tables"


def rows(table: str):
    with (TABLES / f"{table}.csv").open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


@cache
def population_register() -> dict[str, int]:
    return {r["municipality_key"]: int(r["residents"]) for r in rows("municipal_population_2025")}


def population_key(ars: str) -> str:
    # Hanau acquired a new AGS on becoming an independent city in 2026.
    return "06435014" if ars == "06415000" else ars


def population_in_range(value: int, minimum: int | None, maximum: int | None) -> bool:
    return (minimum is None or value >= minimum) and (maximum is None or value <= maximum)


def eligible_municipalities(minimum: int | None, maximum: int | None) -> list[str]:
    keys = [key for key, value in population_register().items()
            if population_in_range(value, minimum, maximum)]
    if "06435014" in keys:
        keys.append("06415000")
    return keys


@cache
def district_data():
    crime = defaultdict(list)
    for row in rows("recorded_crime"):
        crime[row["district_key"]].append(row)
    income = {}
    for row in rows("income"):
        key = row["district_key"]
        if key not in income or row["year"] > income[key]["year"]:
            income[key] = row
    unemployment = {row["district_key"]: row for row in rows("unemployment")}
    return crime, income, unemployment


def settlement_context(ars: str) -> dict:
    key = population_key(ars)
    historical_district = key[:5]
    labour_district = "06415" if key == "06435014" else historical_district
    crime, income, unemployment = district_data()
    return {
        "residents": population_register().get(key),
        "crime": crime.get(historical_district, []),
        "income": income.get(historical_district),
        "unemployment": unemployment.get(labour_district),
    }
