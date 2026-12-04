"""Extract the October 2026 Deutschlandatlas release. Optional argument: cached CSV directory."""

import csv
import io
import sys
from pathlib import Path
from urllib.request import urlopen

BASE = "https://deutschlandatlas.bund.de/fileadmin/Downloaddateien/HA26/"
FIELDS = {
    "GEM1221": {"p_harzt": "doctor"},
    "GEM1222": {
        "p_grunds": "primary",
        "p_sek_1": "secondary",
        "p_sek_2": "upper",
        "p_notfall": "emergency",
        "p_markt": "grocery",
    },
    "GEM1224": {"p_apo": "pharmacy", "bev_entw": "growth"},
    "GEM1225": {"v_breitb1000": "gigabit"},
    "KRS1224": {
        "kbetr_u3": "u3",
        "kbetr_ue3": "kita",
        "kbtr_pks": "staff",
        "bev_u18": "young",
    },
}


def build():
    merged = {}
    for source, fields in FIELDS.items():
        name = f"Deutschlandatlas_{source}_HA26.csv"
        data = (
            (Path(sys.argv[1]) / name).read_bytes()
            if len(sys.argv) > 1
            else urlopen(BASE + name, timeout=90).read()
        )
        reader = csv.reader(io.StringIO(data.decode("latin1")), delimiter=";")
        header = [s.strip() for s in next(reader)]
        seen = set()
        for values in reader:
            if values and values[0] == "Ende der Tabelle.":
                break
            key = values[0].zfill(8)
            if source.startswith("KRS"):
                key = key[:5]
            if key in seen or not key.isdigit():
                raise ValueError((source, key))
            seen.add(key)
            row = merged.setdefault(key, {"key": key})
            for field, label in fields.items():
                raw = values[header.index(field)].strip().replace(",", ".")
                if raw and float(raw) != -9999:
                    row[label] = float(raw)
        if len(seen) < (390 if source.startswith("KRS") else 10000):
            raise ValueError(source)
    with (Path(__file__).parent / "tables" / "atlas.csv").open(
        "w", newline="", encoding="utf8"
    ) as f:
        writer = csv.DictWriter(
            f,
            ["key", *(k for group in FIELDS.values() for k in group.values())],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(merged[k] for k in sorted(merged))


if __name__ == "__main__":
    build()
