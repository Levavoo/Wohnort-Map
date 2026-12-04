# Datenprüfung und detailliertes Suchprofil · 4. Dezember 2026

Die Karte enthält 10.981 Gebiete. Für 10.752 ist eine positive Einwohnerzahl im Register zum 31.12.2025 belegt. Nur diese kommen im detaillierten Profil für die Rangliste infrage. Die übrigen 229 bleiben auf der Karte. Dazu gehören gemeindefreie Gebiete.

Mit den voreingestellten Gewichten und 80 % Mindestabdeckung erscheinen 10.392 Orte. 5.782 verfügen über sämtliche gewichteten Angaben. 5.704 der 10.392 haben keinen nutzbaren klassischen Gesamtwert. Das einfache Profil verwendet weiter die selektive Stichprobe mit 4.955 klassischen Datensätzen. Die beiden Punkteskalen sind nicht direkt vergleichbar.

## Bestand im Windows-Paket

Die Zahlen beziehen sich auf die 10.752 Gebiete mit bestätigter Bevölkerung. Wiederholte Kreiswerte zählen als verfügbar, liefern aber keine Differenzierung innerhalb des Kreises.

| Bereich | Indikatoren | Orte mit Angabe | Aussagegrenze |
|---|---|---:|---|
| Schulen | Grundschule, Sekundarstufen I und II | je 10.749 | Modellierte Pkw-Minuten 2021–24, keine individuelle Route oder Schulqualität |
| Kita | Betreuungsquoten unter 3 und 3 bis unter 6, Kinder je Kraft | je 10.752 | Kreis, Quoten 2024 einschließlich Tagespflege, Personal 2025 in altersgemischten Gruppen ohne Schulkinder |
| Gesundheit | Notaufnahme, Hausarzt, Apotheke | 10.749 / 10.749 / 10.752 | Pkw-Modell 2024 / 2021 / 2024, keine Wartezeiten |
| Alltag | Lebensmittel, Gigabit | 10.749 / 10.752 | Pkw-Modell 2021 und verfügbare Anschlüsse Ende 2025 |
| Immobilien | Haus und Bauland | je 10.752 mit Band | Regionale Spannen 2024. Offene Obergrenzen liefern keine Punkte. Trends bleiben Kontext |
| Sicherheit | Gewalt, Wohnungseinbruch, Diebstahl, Gesamt | je 10.752 | PKS 2025 je 100.000 im Kreis. Deliktgruppen überschneiden sich |
| Wirtschaft | Einkommen, Arbeitslosigkeit | je 10.752 | Kreis, 2024 und November 2026 |
| Natur | Waldfläche | 6.523 | Gemeinde 2024. Fehlende Werte bleiben offen |
| Verkehr und Studium | Linienflughafen, Hochschulort | je 10.752 ohne Fachfilter | Luftlinie ab Gemeindemitte. Fach, Art und DFG-Rang schränken die Hochschulauswahl ein |
| Bevölkerung | Dichte, Wachstum, Minderjährige | je 10.752 | Dichte mit Bevölkerung 2025, Wachstum im Jahresmittel 2019–24, Minderjährige im Kreis 2024 |
| Klassische Teilwerte | Luft, Klima, Verkehrssicherheit, ÖPNV | 4.854 / 4.854 / 4.433 / 4.841 | Selektive Abdeckung. Im detaillierten Ausgangsprofil jeweils Gewicht null |

Die Einwohnerzahl selbst hat Unter- und Obergrenzen. Kartenpunkte für Einrichtungen im gewählten Ort ergänzen die Suche. Eine bundesweit vergleichbare Kita-Wegzeit, freie Plätze, Schulbezirke, verlässliche Lärmwerte, Freizeitangebote und lokale Naturgefahren fehlen weiterhin. Fehlende Werte werden nicht aus anderen Merkmalen geschätzt.

## Bewertung

1. Gruppe und Einzelwert erhalten je ein Gewicht von 0 bis 5. Das Gruppengewicht verteilt sich proportional auf ihre aktiven Einzelwerte. Beispiel mit Gruppengewicht 4 und zwei Einzelgewichten 3 und 1 ergibt effektive Gewichte 3 und 1.
2. Der Idealwert oder besser ergibt 100 Punkte. In der ungünstigen Richtung sinkt die Punktzahl linear bis null. Die Ausgangswerte und Referenzen stehen in [detailed.ts](../../frontend/utils/detailed.ts). Bei verschobenem Ideal bleibt der Abstand zum Nullpunkt mindestens ein Viertel der ursprünglichen Spanne. Diese Annahmen sind persönliche Orientierungshilfen.
3. Die Passung ist die gewichtete Summe geteilt durch das verfügbare Gewicht. Abdeckung ist verfügbares geteilt durch geplantes Gewicht. Bei lückenhaften Daten können Orte mit fehlenden teuren Preisbändern zu gut abschneiden. Für einen strengen Vergleich 100 % wählen oder ein verbindliches Budget setzen.
4. Eine Pflichtgrenze gilt auch bei Gewicht null. Ein Gruppenminimum setzt alle innerhalb der Gruppe gewichteten Werte voraus. Überlappt ein Preisband das Budget, bleibt die Prüfung offen. Eine sicher verfehlte Grenze hat Vorrang. Bei reiner Grenzsuche gibt es keine Punktwertung.
5. Die Deutschlandkarte zeigt bei Pflichtgrenzen den Trefferanteil unter entscheidbaren Fällen, sonst den Median der Treffer. Bei anderen Kennzahlen bleibt der regionale Kontext sichtbar. Die Legende zeigt die jeweiligen Schwellen. Bei ausreichender Streuung folgen die Punktfarben den Fünfteln der Verteilung.
6. Profile, Notizen und Merkliste liegen im Browser der jeweiligen lokalen Adresse. Unter „Meine Profile“ lässt sich ein Entwurf speichern, laden, unter anderem Namen kopieren oder löschen. Die URL enthält die angewendeten Filter. Die klassischen Ortsseiten und die bisherige Empfehlungs-API behalten ihre eigene Methodik.

## Herkunft und Wiederholung

[Deutschlandatlas, Herbst 2026](https://deutschlandatlas.bund.de/service/daten-herunterladen/aktuelle-downloaddaten/aktuelle-downloaddateien) und [vollständige Quellen je Kennzahl](https://deutschlandatlas.bund.de/fileadmin/Downloaddateien/HA26/Indikatoren_Deutschlandatlas_HA26.pdf). Datenbasis sind die Erreichbarkeitsmodelle des Thünen-Instituts (S. Neumeier, T. Osigus), © OpenStreetMap-Mitwirkende, Schulverzeichnisse der Länder, amtliche Kinder- und Jugendhilfe sowie Bevölkerungsstatistik der Statistischen Ämter des Bundes und der Länder, laufende Raumbeobachtung des BBSR und Breitbandatlas/Gigabit-Grundbuch. Weitere Quellen stehen in [README.md](README.md).

`python resources/2026-12/build_atlas.py` erzeugt die Tabelle aus fünf HA26-Dateien. Fünfstellige Schlüssel stehen für Kreise, achtstellige für Gemeinden. Leere Felder und der Fehlcode −9999 bleiben unbekannt. Unterschiedliche Gebietsstände werden über gleiche Schlüssel verbunden. Für Hanau gilt bei historischen Daten der frühere Schlüssel. Grenzänderungen bei gleichbleibendem Schlüssel können die Vergleichbarkeit beeinträchtigen. Prüfsummen stehen im Manifest.

Tests mit Node 24 über `node --test frontend/tests/detailed.test.mjs`. Der Pakettest in `desktop/check_preview.py` prüft auch die Zuordnung und bundesweite Abdeckung der neuen Rohwerte.
