"""Rebuild the pinned edition from Destatis XLSX, GeoNames DE.zip and DFG TSV."""

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent
FIELDS = "Gesamt|Geisteswissenschaften|Sozial- und Verhaltenswissenschaften|Biologie|Medizin|Agrar, Forst und Tiermedizin|Chemie|Physik|Mathematik|Geowissenschaften|Maschinenbau und Produktion|Wärme- und Verfahrenstechnik|Materialwissenschaft|Informatik, System- und Elektrotechnik|Bauwesen und Architektur".split(
    "|"
)


def rankings(path):
    with open(path, encoding="utf-8-sig") as stream:
        data = list(csv.reader(stream, delimiter="\t"))
    assert data[0][2:17] == "Gesamt GEI SOZ BIO MED AFT CHE PHY MAT GEO MPT WVT MWT ISE BAU".split()
    result = {}
    for col, field in enumerate(FIELDS, 2):
        values = {
            r[0]: float(r[col].replace(".", "").replace(",", "."))
            for r in data[1:]
            if r[0].isdigit()
        }
        positive = sorted((v for v in values.values() if v > 0), reverse=True)
        for key, value in values.items():
            if value > 0:
                result.setdefault(key, []).append(
                    dict(
                        field=field,
                        rank=positive.index(value) + 1,
                        count=len(positive),
                        millions=value,
                    )
                )
    return result


def build(book, archive, funding):
    with (ROOT / "university_locations.csv").open(encoding="utf8") as f:
        links = list(csv.DictReader(f))
    wanted = {r["geonames"] for r in links}
    with zipfile.ZipFile(archive) as z, io.TextIOWrapper(z.open("DE.txt"), encoding="utf8") as f:
        places = {a[0]: a[4:6] for line in f if (a := line.split("\t"))[0] in wanted}
    rows = list(
        openpyxl.load_workbook(book, read_only=True, data_only=True)["csv-21311-12"].values
    )[1:]
    ranks = rankings(funding)
    assert len(ranks) == 113 and set(ranks) == {r["dfg"] for r in links if r["dfg"]}
    sites = []
    for link in links:
        i = int(link["row"])
        row = rows[i]
        kind, state, name, site = row[1:5]
        assert (name if site == "Zusammen" else site) == link["source_label"]
        lat, lon = map(float, places[link["geonames"]])
        sites.append(
            dict(
                id=i,
                name=name.strip(),
                location=link["source_label"].strip(),
                kind=kind.split(" (")[0],
                state=state,
                town=link["town"],
                lat=lat,
                lon=lon,
                students=row[7],
                fields=link["fields"].split("|") if link["fields"] else [],
                dfg=link["dfg"] or None,
            )
        )
    output = ROOT / "tables/universities.json"
    output.write_text(
        json.dumps(dict(sites=sites, ranks=ranks), ensure_ascii=False, separators=(",", ":"))
        + "\n",
        encoding="utf8",
    )
    print(len(sites), len(places), len(ranks), sum(s["students"] for s in sites))


if __name__ == "__main__":
    build(*sys.argv[1:])
