# Deutschland-Terminal · Ressourcenstand 2. Dezember 2026

Datenstand für Levavoo/Wohnort-Map, Basiscommit c8bd9e5a1114f4015a6721432ffca1fac4594437. Alle CSV-Dateien sind UTF-8. Gebietsschlüssel als Text lesen, einschließlich führender Nullen. Die Tabellen lassen sich direkt mit pandas, DuckDB oder einem Tabellenkalkulationsprogramm untersuchen. Leere numerische Felder bedeuten fehlende Angaben. Die Datenbank auf dem eigenen Rechner wurde nicht abgefragt.

[Ergänzung vom 4. Dezember · Datenprüfung, Deutschlandatlas und detaillierte Gewichtung](INDICATORS.md)

## Verwendung im Fork

In einer bereits vorhandenen backend/.env den bisherigen, datierten DELFI-Eintrag durch `OEPNV_GTFS_URLS=https://mobi.nrw/gtfs-deutschland-gesamt.zip` ersetzen, sofern es sich um den Standardfeed handelt. Eigene Feeds bleiben konfigurierbar. Der Import folgt der Herausgeber-Weiterleitung und verwendet den Cache der konkreten Edition. Bei OSM lädt ein bewusst ausgelöster Neuimport mit OSM_FORCE_IMPORT=1 auch den Extrakt neu und prüft beim Geofabrik-Server dessen Prüfsumme vor dem Dateiaustausch. Für den normalen Betrieb gelten die bestehenden PostGIS- und Importvoraussetzungen des Forks. Der Testlauf umfasste 19 Backendtests; kein Vollimport der deutschen PBF oder Fahrpläne in eine produktive Datenbank.

## Datenentscheidungen

| Thema | Befund und Verwendung | Quelle |
|---|---|---|
| Gebiete und Bevölkerung | BKG-Import mit lokalen VG25-Tabellen bzw. VG250-EW-Dienst weiterverwenden. Grenzen separat datieren. GV-ISys weist für Fläche und Bevölkerung inzwischen den 31.12.2025 aus. Für Berechnungen zum 31.12.2024 wurde ausdrücklich das passende Gemeindeverzeichnis 2024 benutzt. Altersstruktur weiterhin über Regionalstatistik, Tabellen 12411-01-01-5 und 12411-02-03-5. Die Ausgabejahre jeder Abfrage und den lokalen Import getrennt erfassen. | [GV-ISys](https://www.statistikportal.de/de/gemeindeverzeichnis), [Archiv 2024](https://www.destatis.de/DE/Themen/Laender-Regionen/Regionales/Gemeindeverzeichnis/Administrativ/Archiv/GVAuszugJ/31122024_Auszug_GV.html), [BKG](https://gdz.bkg.bund.de/index.php/default/open-data/verwaltungsgebiete-1-250-000-stand-01-01-vg250-01-01.html) |
| Flächennutzung | Der bestehende Import liest ein festes Workbook von 2019. Neue Daten zum 31.12.2024 sind separat auf Gemeinde- und Kreisebene vorbereitet. Die bundesweite Kreistabelle stammt aus der Hauptausgabe 2026 des Deutschlandatlas. Auf Gemeindeebene bleiben Lücken ausdrücklich sichtbar. Der bundesweite 2019-Import wird nicht mit einer Teillieferung überschrieben. | [Regionalstatistik Bodenfläche](https://www.regionalstatistik.de/genesis/online?operation=table&code=33111-01-03-5), [Siedlungsfläche](https://www.regionalstatistik.de/genesis/online?operation=table&code=33111-02-02-5), [Deutschlandatlas](https://deutschlandatlas.bund.de/service/daten-herunterladen/aktuelle-downloaddaten/aktuelle-downloaddateien) |
| Schulen und Kitas | Geofabrik als breite Standortbasis behalten. Aktuelles Extraktdatum allein belegt keine vollständige örtliche Erfassung. Landes-Schulverzeichnisse über den Schulabgleich prüfen. Die Kita-Statistik 22541-0103 reicht bis 01.03.2026 und eignet sich als Vergleichszahl je Land, kommunale Verzeichnisse für einzelne Standorte. Freie Plätze bleiben unbekannt. | [Geofabrik](https://download.geofabrik.de/europe/germany/), [Schulabgleich mit Quellen je Land](https://schulabgleich.osm-verkehrswende.org/), [Destatis Kita](https://genesis.destatis.de/datenbank/online/table/22541-0103) |
| Kliniken | Amtliches Krankenhausverzeichnis vom 31.12.2024, veröffentlicht 2026. Nur Blatt KHV_2024 verwendet. Standortname und Adresse ermöglichen den späteren räumlichen Abgleich mit OSM. Ein Träger kann mehrere Standorte führen; Tageskliniken kommen vor. Bettenzahl und Standortname belegen für sich keine Notaufnahme. | [Statistische Ämter](https://www.statistikportal.de/de/veroeffentlichungen/krankenhausverzeichnis) |
| Flughäfen | OurAirports als zusätzliche Punktquelle. Auszug mit scheduled_service=yes für Deutschland und seine neun Nachbarländer; Heliports und geschlossene Anlagen ausgeschlossen. Erhebungsstand des einzelnen Eintrags kann abweichen. | [OurAirports-Daten](https://github.com/davidmegginson/ourairports-data), [Felddefinitionen](https://ourairports.com/help/data-dictionary.html) |
| Hauspreise | AK OGA, Immobilienmarktbericht Deutschland 2025, Abb. 4-55. Preisband für freistehende Ein- und Zweifamilienhäuser in €/m² Wohnfläche, nach Herausgeber-Subkreis und Jahr. Der Export enthält 2023 und 2024. Keine exakte Eurozahl aus einer Intervallmitte ableiten. Die Subkreis-ID ist kein Gemeinde-AGS. | [Daten und zugehörige Geometrien](https://redaktion-akoga.niedersachsen.de/startseite/download/daten_der_immobilienmarktberichte/download-daten-des-immobilienmarktberichtes-201850.html), [Bericht und Legende](https://redaktion-akoga.niedersachsen.de/download/224020) |
| Mieten | Deutschlandatlas stellt Angebotsmieten bereit. Zensus 2022 eignet sich als historischer Vergleich für Bestandsmieten nach Wohnungsgröße/Baualter. Verkaufs-, Angebots- und Bestandsindikatoren getrennt führen. | [Deutschlandatlas](https://deutschlandatlas.bund.de/service/daten-herunterladen), [Zensus](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Zensus2022/_inhalt.html) |
| ÖPNV | Die Konfiguration referenzierte 13.04.2026. Der stabile DELFI-Link leitete bei der Prüfung auf das ZIP vom 30.11.2026; ZIP-Signatur stichprobenartig geprüft. Fahrplandaten beschreiben das geplante Angebot. | [DELFI-Datensatz](https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/deutschlandweite-sollfahrplandaten-gtfs), [stabiler Download](https://mobi.nrw/gtfs-deutschland-gesamt.zip) |
| Straßenverkehrsunfälle | Bestehende automatische Jahresauswahl behalten. Originalverzeichnis listet Unfallorte2025_EPSG25832_CSV.zip. Es umfasst Unfälle mit Personenschaden. | [Unfallatlas](https://www.statistikportal.de/de/karten/unfallatlas), [Downloadkatalog](https://www.opengeodata.nrw.de/produkte/transport_verkehr/unfallatlas/) |
| Klima und Luft | DWD-Verzeichnis für aktuelle Stationsdaten und UBA-v4-Komponenten-API waren erreichbar. Der Fork nutzt für das Klima ein kurzes Beobachtungsfenster (Standard 365 Tage) und für Luft einen Abruf von 7 Tagen mit kürzeren Rückfallfenstern. Als kurzfristige Beobachtungen kennzeichnen. Für Langzeitvergleiche DWD-Historie und qualitätsgesicherte UBA-Jahreswerte separat verwenden. | [DWD historische Stationsdaten](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/), [UBA](https://luftdaten.umweltbundesamt.de/api/air-data/v4/doc) |
| Polizeilich registrierte Kriminalität | BKA PKS 2025, T01 Kreise V1.1. Fälle, Deliktschlüssel und amtliche Häufigkeitszahl je 100.000 Einwohner. Gruppen können sich überschneiden. Der Schlüssel ------ bezeichnet die veröffentlichte Gesamtsumme. | [BKA-Originaldatei](https://www.bka.de/SharedDocs/Downloads/DE/Publikationen/PolizeilicheKriminalstatistik/2025/Kreis/Faelle/KR-F-01-T01-Kreise-Faelle-HZ_xls.xlsx?__blob=publicationFile&v=1) |
| Arbeitsmarkt und Einkommen | BA: November 2026, Arbeitslosenquote insgesamt bezogen auf alle zivilen Erwerbspersonen. VGRdL: Tabelle 2.4, verfügbares Einkommen pro Einwohner in Euro, 2019–2024 extrahiert. Beim Vergleich Gebietsreformen berücksichtigen: Hanau kommt in der BA-Geografie als eigener Kreis vor. BA-Pendlerdaten 2025 ergänzen später Wohnort und Arbeitsort. | [BA-Originalarchiv](https://statistik.arbeitsagentur.de/Statistikdaten/Detail/Aktuell/iiia4/gemeinde-arbeitslose-quoten/arbeitslose-quoten-dlk-0-zip.zip?__blob=publicationFile&v=1), [VGR der Länder](https://www.statistikportal.de/de/veroeffentlichungen/einkommen-der-privaten-haushalte), [BA-Pendler](https://statistik.arbeitsagentur.de/) |
| Postleitzahlen und Ortsbeschreibungen | Bestehende OSM-PLZ-Flächen, BKG-Zuordnung und optionale Wikidata-/Wikipedia-Verweise behalten. Nach einem neuen OSM-/Grenzstand den PLZ-Abgleich gesondert ausführen. Diese Daten unterstützen die Suche; sie sind keine Bewertungsindikatoren. | [Geofabrik](https://download.geofabrik.de/europe/germany/), [Wikidata](https://www.wikidata.org/) |

## Datenqualität und geografische Auflösung

Der Vergleichsbestand des Deutschlandatlas umfasst 400 Kreisgebiete auf dem Gebietsstand 31.12.2024; die BA-Datei für November 2026 enthält 401. Zeitvergleiche über Gebietsänderungen benötigen eine explizite Zuordnung. Sämtliche Originalquellen behalten ihre eigene Periodik. Der Abruf am 2. Dezember 2026 bezeichnet allein den Prüfzeitpunkt.

Die 2024er Gemeinde-Flächenwerte wurden aus amtlichen Flächen in Hektar berechnet. Für Siedlungs- und Verkehrsfläche werden Bergbaubetrieb und Tagebau/Grube/Steinbruch abgezogen. Quadratmeter pro Person verwenden den GV-Bevölkerungsstand desselben Tages. Auf Null gerundete Werte und explizite Nullzeichen der Quelle werden von fehlenden bzw. nicht veröffentlichten Werten unterschieden. Bei identischen Verwaltungseinheiten werden Stadtstaaten und kreisfreie Städte über ihre amtlichen Schlüssel aufgelöst. Bundesweit fehlende Teilabrufe bleiben leer. Für Düsseldorf liefert die Rechnung einen Siedlungs-/Verkehrsanteil von 61,74969 %, gerundet identisch mit 61,75 % im Deutschlandatlas.

Quellenangabe für Flächenerhebung und Gemeindeverzeichnis: Statistische Ämter des Bundes und der Länder, Deutschland, 2026, bearbeitet. Für Kreisdaten: Deutschlandatlas, laufende Raumbeobachtung des BBSR, jeweilige Datenbasis laut Indikatorenverzeichnis. Für Hauspreise: AK OGA, Immobilienmarktbericht Deutschland 2025, Abb. 4-55. Für Straftaten: Bundeskriminalamt, PKS 2025. Für Arbeitslosenquoten: Statistik der Bundesagentur für Arbeit. Für Einkommen: Arbeitskreis Volkswirtschaftliche Gesamtrechnungen der Länder. Für Klinikstandorte: Statistische Ämter des Bundes und der Länder, Krankenhausverzeichnis 2024. Für Flughäfen: OurAirports.

## Umfang der vorbereiteten Dateien

| Datei in tables/ | Inhalt |
|---|---|
| municipal_population_2025.csv | 10,753 Gemeinden mit Einwohnerzahl am 31.12.2025, achtstelligem AGS und Gemeindenamen. Gemeindefreie Gebiete sind ausgeschlossen. |
| recorded_crime.csv | 16.400 Zeilen, 41 publizierte Deliktschlüssel/Gruppen in 400 Kreisen. |
| unemployment.csv | 401 Kreisgebiete, Berichtsmonat November 2026. |
| income.csv | 400 Kreisgebiete × sechs Jahre, 2019 bis 2024. |
| housing_price_bands.csv | 1.010 Gebiets-Jahres-Zeilen. Die Kartenlegende bezieht sich auf freistehende Ein- und Zweifamilienhäuser. |
| hospital_sites_2024.csv | 2.758 Standortzeilen; keine Geokoordinaten im Auszug. |
| scheduled_airports.csv | 147 Standorte mit gemeldetem Linienverkehr; 39 davon in Deutschland. |
| district_land_use_2024.csv | Bundesweite Vergleichsebene: 400 Kreise, jeweils drei Flächenanteile. |
| municipal_land_use_2024.csv | 10.754 Gemeinde-Referenzzeilen; Wald, Landwirtschaft und Verkehr bei 6.525 Gemeinden belegt, beide zusätzlichen SuV-Maße bei 396. Kein flächendeckender Ersatz für alle fünf Gemeindewerte. |

Die Tabellen sind vorbereitete Quelldaten, die direkt gelesen werden können. Ihre Anzeige in der Web-App fällt in die späteren Karten- und UI-Schritte. manifest.json enthält Dateiprüfsummen, Rohdaten-Prüfsummen, Beobachtungsstände und fehlende Werte. Der Eintrag für die Gemeindedaten führt die erfolgreich abgerufenen regionalen Teilbestände einzeln auf. Fehlende Abrufe wurden durch Zugriffs- und Größenbeschränkungen des amtlichen Dienstes beziehungsweise der Arbeitsumgebung begrenzt. Es wurden keine Kreisdurchschnitte auf Gemeindeebene kopiert.

## Zeitreihen im Ortsprofil

`build_trends.py` erzeugt `frontend/public/market-history.json`. Eingaben in dieser Reihenfolge:

- [AK OGA 2021](https://redaktion-akoga.niedersachsen.de/download/202358), Karten 4-58 und 4-229, Berichtsjahr 2020.
- [AK OGA 2023](https://redaktion-akoga.niedersachsen.de/download/224078), Karten 4-55 und 4-210, Berichtsjahre 2021–2022.
- [AK OGA 2025](https://redaktion-akoga.niedersachsen.de/download/224079), Karten 4-55 und 4-199, Berichtsjahre 2023–2024.
- [VGR der Länder](https://www.statistikportal.de/sites/default/files/2026-11/vgrdl_r2b3_bs2025_1.xlsx), Tabellen 2.4 und 3 für Deutschland, Länder und Kreise.

Die Konstanten stammen aus dem [Immobilienmarktbericht Deutschland 2025](https://redaktion-akoga.niedersachsen.de/download/224020), Abb. 4-56 und 4-196, und dem [Verbraucherpreisindex 61111-0001](https://genesis.destatis.de/datenbank/online/statistic/61111/table/61111-0001). Gemeinsames Endjahr ist 2024. Beim Aktualisieren auch Zeitfenster und Beschriftungen anpassen.

Marktgebiete werden über die ersten fünf Stellen der auf neun Ziffern ergänzten Subkreis-ID dem Kreis zugeordnet. Bei mehreren Teilgebieten wählt der Nutzer das Gebiet. Historische Teilgebiete werden nur bei gleicher ID und gleicher Bezeichnung übernommen. Auch dann können Grenzen und Marktsegmente variieren. Für Hanau gilt der frühere Main-Kinzig-Kreis. Preisgrenzen sind offen nach oben oder schließen die Obergrenze aus. Länderwerte begrenzen den ungewichteten Median der jeweiligen Marktgebiete. Die Spannen für Veränderungen folgen aus dem Verhältnis der jeweils entgegengesetzten Preisgrenzen. Sie beschreiben mögliche Werte und sind keine statistischen Konfidenzintervalle.

## Hochschulen · Ergänzung vom 3. Dezember 2026

Der Finder, die Ergebniskarte und die Ortsprofile verwenden `tables/universities.json` über `GET /api/v1/universities`. Nach einem Update das Backend neu starten. Ein Datenbankimport entfällt.

- [Statistisches Bundesamt, Studierende an Hochschulen, WS 2025/26](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bildung-Forschung-Kultur/Hochschulen/Publikationen/Downloads-Hochschulen/statistischer-bericht-studierende-hochschulen-endg-2110410267005.xlsx?__blob=publicationFile&v=3), Tabelle csv-21311-12, bearbeitet. 687 Standortmeldungen in allen 16 Ländern. Teilmeldungen ersetzen die jeweilige Summe. Eine Meldung kann eine ganze Hochschule, einen Teilstandort oder Fernstudierende umfassen. Die zwei nur auf Kreisebene gemeldeten Einträge der LMU (4.070) und TH Deggendorf (1.547) fehlen auf der Karte. Zusammen mit den 2.858.543 erfassten Studierenden ergibt sich die Bundessumme.
- Ortsreferenzen nach [GeoNames DE](https://download.geonames.org/export/dump/DE.zip), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), ausgewählt und mit Meldungen verknüpft. 289 Punkte. Die Luftlinie vom Gemeindemittelpunkt berücksichtigt auch Hochschulorte in anderen Bundesländern. Abweichungen zur Campusadresse und Pendelzeit sind möglich.
- Fachprofile in `university_locations.csv` sind redaktionelle Orientierungshilfen aus Hochschulart und ausgewählten bekannten Fachangeboten. 235 der 687 Meldungen haben mindestens ein Fachprofil. Fehlende Tags und Ränge schließen Einrichtungen bei entsprechendem Filter aus. Aktuelle Studiengänge und ihren konkreten Standort bitte im [Hochschulkompass](https://www.hochschulkompass.de/) prüfen.
- [DFG-Förderatlas 2024, Web-7](https://foerderatlas.dfg.de/daten/dfg-bewilligungen-fuer-2020-bis-2022-nach-hochschulen-und-fachgebieten-2/), [Datentabelle](https://datawrapper.dwcdn.net/SkWL7/1/dataset.csv). Eigene Rangberechnung nach absoluten Bewilligungen 2020–2022 unter 113 einzeln ausgewiesenen Einrichtungen. Gleiche veröffentlichte Beträge teilen den Rang. Fachränge beziehen sich je Gebiet auf positive Beträge. Sammelzeilen entfallen. Der Gesamtrang umfasst auch weitere Förderbereiche. Verbundzuordnungen der DFG bleiben erhalten. Alle zugeordneten Standorte teilen den Hochschulrang. Größe und Forschungsintensität beeinflussen die Position. Lehrqualität und einzelne Studiengänge lassen sich daraus nicht ableiten.

Ohne Hochschulwünsche bleibt die Sortierung unverändert. Art, Fach und DFG-Gesamtrang müssen auf dieselbe Meldung zutreffen. Ohne expliziten Radius gilt für diese Filter 30 km. Reine Gewichtung setzt keine Entfernungsgrenze. Nähe ergibt max(0, 100 − Luftlinie in km). Der Finder mittelt diesen Wert mit dem bisherigen Profilwert, gewichtet mit dem Nähegewicht und der Summe der bisherigen Gewichte. Die Karte nutzt dieselbe Berechnung. Fehlende Wohnortkoordinaten verhindern eine Distanzprüfung.

### Daten neu erzeugen

Mit Python und openpyxl im Ressourcenordner ausführen.

```sh
python build_universities.py stud.xlsx DE.zip dataset.csv
```

Die Eingabedateien entsprechen den drei oben verlinkten Downloads. Die Zuordnungstabelle ist an diese Destatis-Ausgabe gebunden. Bei einer neuen Ausgabe Zeilen, Standorte, Fächer und DFG-IDs erneut prüfen, die Summen abgleichen und Manifest sowie Tests aktualisieren. GeoNames aktualisiert seinen Download laufend. Die Prüfsummen dokumentieren den verwendeten Stand.
