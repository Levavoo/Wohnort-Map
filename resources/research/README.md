# Research resources and comparable German projects

A curated research notebook for improving Wohnort-Map. These links are **references and candidates**, not approved data dependencies. Before implementation, check indicator definitions, geographic coverage, licensing, redistribution terms, currency, update cadence and reproducibility.

Last reviewed: 2026-12-18.

## Similar German projects — first investigation targets

| Project | Link | Why investigate | Status in Wohnort-Map | Next action |
|---|---|---|---|---|
| IW-Gemeindecheck Daseinsvorsorge (Institut der deutschen Wirtschaft) | [IW study](https://www.iwkoeln.de/presse/pressemitteilungen/matthias-diermeier-konrad-doliesen-melinda-fremerey-hendrik-boehmer-jan-felix-engler-jan-wendt-iw-gemeindecheck-wie-gut-ist-meine-gemeinde-versorgt.html) | Municipality-level infrastructure and accessibility; methodology and downloadable data worth comparing with our model. | Research candidate; no integration verified. | Inspect raw-data license, 100 m grid accessibility calculations, indicator definitions and potential non-overlapping data. |
| Deutschlandatlas (Bund/BBSR) | [Portal](https://deutschlandatlas.bund.de/) · [Downloads](https://deutschlandatlas.bund.de/service/daten-herunterladen/aktuelle-downloaddaten/aktuelle-downloaddateien) | Regional quality-of-life, childcare, healthcare, schools, infrastructure and mobility. | **Already integrated**, see [December 2026 indicators](../2026-12/INDICATORS.md), [source notes](../2026-12/README.md) and [atlas builder](../2026-12/build_atlas.py). | Compare the next releases to our existing HA26 data; avoid duplicating indicators; inspect geographic resolution. |
| INKAR (BBSR) | [INKAR](https://www.inkar.de/) | Broad regional indicator catalogue, longitudinal comparisons, structural and demographic variables. | Research candidate; integration not verified. | Compare available municipality vs district indicators, metadata, history and download/reuse terms. |
| Wegweiser Kommune (Bertelsmann Stiftung) | [Portal](https://www.wegweiser-kommune.de/) | Demographic outlook, municipal financial conditions, education and local development. | Research candidate; integration not verified. | Check geographic coverage, especially small municipalities; forecast methodology and reuse terms. |

## Other candidate data portals

- [Landatlas](https://www.landatlas.de/) — rural living conditions, services and accessibility.
- [GovData](https://www.govdata.de/) — discovery of federal, state and municipal open data.
- [Geoportal Bayern](https://geoportal.bayern.de/) — Bavarian spatial datasets.
- [Geoportal Baden-Württemberg](https://www.geoportal-bw.de/) — regional planning and environmental geodata.
- [Open.NRW](https://open.nrw/) — North Rhine-Westphalia open-data catalogue.
- [Geoportal Brandenburg](https://geoportal.brandenburg.de/) — Brandenburg spatial datasets.
- [Geoportal Hessen](https://www.geoportal.hessen.de/) — Hessian geodata.

## Highest-value unresolved data gaps

Existing indicators and explicit limitations are documented in [INDICATORS.md](../2026-12/INDICATORS.md). Prioritise:

1. **Childcare capacity:** actual free Kita places, waiting times, fees, hours, and Kita access times (existing Betreuung quote is only district-level).
2. **Healthcare capacity:** practices accepting patients, appointment waiting times, pediatricians and emergency access (existing measures mostly use modelled car travel times).
3. **Housing availability and affordability:** current offers, housing supply, actual transaction prices, local taxes/fees (current house/land prices are regional bands).
4. **Door-to-door mobility:** realistic commute, transit timetable/frequency, evening and weekend connections (do not substitute straight-line distance).
5. **Education detail:** catchments, after-school care, school capacity/closure trends and accessible secondary schools.
6. **Local long-term risks:** flooding, noise, heat, infrastructure closure and municipal demographic prospects.
7. **Employment fit:** occupations and salary ranges within realistic commute times.

## Source assessment template

For each new source, record:

- **Provider / URL / dataset / license:** include attribution and redistribution requirements.
- **Indicators:** definition, unit, numerator/denominator and population covered.
- **Geography:** municipality (AGS), Landkreis, raster or point; year of administrative boundaries.
- **Time:** measurement year, publication date, refresh cadence and latest observed coverage.
- **Quality:** missing values, suppressed data, proxies vs observed values and known biases.
- **Technical integration:** format/API, access restrictions, download volume, join key and transformation effort.
- **Added decision value:** which existing indicators are improved, replaced or complemented.
- **Status:** candidate / evaluated / rejected / integrated, with reason.

**Rule:** Missing values are unknown, not zero. District-level data copied across municipalities must be labelled and must not imply differences within a district. Distinguish observed capacity from physical proximity and source coverage from scoring confidence.
