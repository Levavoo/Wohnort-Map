# Verbesserungsplan für den Wohnort-Finder

## 1. Hochschulsuche eindeutig machen

Der aktuelle Datenbestand enthält für Tiermedizin die fünf Hochschulorte Berlin, Gießen, Hannover, Leipzig und München. Im detaillierten Profil schränkt die Fachwahl die Zielhochschulen für die Entfernungsberechnung ein. Eine Gemeinde ohne Hochschule kann weiterhin ein Treffer sein. „Verkehr & Hochschulen“ enthält das Gewicht der Nähe, „Hochschulen“ separat die Standortmerkmale.

Eine gemeinsame Filtergruppe „Hochschulen“ mit Fach, Hochschulart und Suchmodus einführen. Beim bewussten Auswählen eines Fachs „Hochschule im Ort“ als vorgeschlagene Voreinstellung verwenden. „Hochschule im Umkreis“ mit expliziter Grenze anbieten. Bestehende gespeicherte Näheprofile und Links auf ihre bisherige Bedeutung abbilden. Für den Ortsmodus den Hochschulort stabil mit dem Gemeindeschlüssel verknüpfen. Die Ebene für Standortmarker bleibt unter „Ebenen“ und heißt „Hochschulstandorte anzeigen“. DFG-Rang als Forschungsförderungsrang beschriften.

Abnahme: Bei ganz Deutschland, ausschließlich Tiermedizin, ohne weitere Anforderungen und unabhängig von vorhandenen klassischen Scores genau die fünf Orte finden. Hessen + Niedersachsen ergeben Gießen und Hannover. Eine Nachbargemeinde kann nur im Umkreismodus passen. Getrennte Zähler für passende Hochschulorte und Wohnorte mit erfülltem Gesamtprofil anzeigen. Karte, Trefferliste, Vergleich, gespeichertes Profil und URL mit derselben Auswahl prüfen. [Referenz der LMU](https://www.lmu.de/de/studium/studienangebot/alle-studienfaecher-und-studiengaenge/tiermedizin-staatsexamen-hauptfach-5459.html)

## 2. Ortsdetails in der Kartenansicht halten

Der aktuelle Link öffnet die interne Route /region/[slug]. Nur /finder verwendet das neue Layout. „Ortsprofil“ als erweiterte Seitenansicht im Finder umsetzen, mobil als Vollbild mit „Zurück zur Karte“. Bestehende Inhalte zu Kaufpreisen, Delikten, Einrichtungen und Quellen übernehmen. Alte Direktlinks einschließlich Abschnittsankern auf die entsprechende neue Ansicht führen.

Abnahme: Aus der Rangliste einen Ort öffnen, Details lesen und zurückgehen. Ausgewählte Länder, Filter, Kartenebene, Kartenausschnitt, Ranglistensortierung und Position bleiben erhalten. Browser-Zurück, Neuladen und mobile Navigation prüfen.

## 3. Gemeinsames Wörterbuch für Filter und Ergebnisse

Jeder Indikator bekommt eine Definition mit Name, Einheit, Zeitraum, räumlicher Ebene, Datenquelle, Mess- oder Modellverfahren, Bewertungsrichtung und Regel für fehlende Werte. Filter, Kartenlegende, Vergleich und Ortsprofil verwenden dieselben Einträge. Kurze Angaben direkt am Wert zeigen. „Wie berechnet?“ öffnet die Details mit einem durchgerechneten Beispiel für den konkreten Ort.

- Waldanteil als Flächenanteil der Gemeinde anzeigen. Persönliche Gewichtung und Idealwert separat erklären.
- Klima und Luftqualität als zusammengesetzte Bestandswerte kennzeichnen. Für Klima die Herkunft von Hitze- und Sommertagen sowie Niederschlagskennzahl prüfen. Im Import wird mehr Niederschlag als günstig behandelt. Diese Annahme offenlegen und fachlich überprüfen. Für Luftqualität die tatsächlich berücksichtigten Schadstoffe benennen. Rohwerte pro Ort nur bei belegter Herkunft und passendem Berichtszeitraum ausweisen.
- Mobilität, Schulen und Hochschulen als eigenständige Gruppen beschriften. Jede Entfernung trägt die Methode, etwa „Grundschule · Pkw-Minuten“ oder „Hochschulort · Luftlinie in km“.
- „Verfügbares Einkommen privater Haushalte je Einwohner“ mit „€/Jahr · Kreis · Berichtsjahr“ anzeigen. Erläutern, dass Steuern, Sozialbeiträge und Transfers berücksichtigt werden, alle Einwohner in den Nenner eingehen und der Wert eine regionale Haushaltskennzahl ist. [Amtliche Definition](https://data.gov.de/suche/daten/verfugbares-einkommen-der-privaten-haushalte-je-einwohner-in-euro-kreisebene)

Abnahme: Eine Testperson kann anhand des Ortsprofils erklären, was gemessen wurde, welches Gebiet der Wert beschreibt und wie daraus Punkte entstehen. Mit einem gemessenen Wert, einem zusammengesetzten Wert und einer Datenlücke testen.

## 4. Fußläufigkeit als eigenes Kriterium

Erster Pilot mit Grundschulen, Haltestellen und Hochschulstandorten in einer Stadt und einer ländlichen Nachbargemeinde. Eingänge, Campuskoordinaten, Fußwegenetz und Abdeckung prüfen. Als Startpunkt im Ortsprofil einen gewählten Kartenpunkt anbieten. Für den deutschlandweiten Vergleich einen eigenen Gemeindewert definieren, etwa den einwohnergewichteten Median der Gehzeit aus bewohnten Rasterzellen zum nächsten geeigneten Ziel. Auch Ziele über Gemeindegrenzen hinweg berücksichtigen. Herkunft, Netzstand und Quelle am Wert anzeigen.

Abnahme: Pflichtgrenze und Ideal in Gehminuten funktionieren getrennt. Testfälle mit Fluss und Brücke, Ziel in der Nachbargemeinde, falschem Campus und fehlendem Weg. Ein nicht berechenbarer Weg bleibt offen. Pkw-Zeiten und Luftlinien bleiben mit ihren ursprünglichen Einheiten sichtbar. Erst nach dokumentierter regionaler Abdeckung für überregionale Ranglisten freischalten.

## 5. Erneute Nutzerprüfung und Auslieferung

Die Testperson führt ohne Anleitung vier Aufgaben durch: Tiermedizin bundesweit und in zwei Ländern suchen, Einkommen und Klimapunkte erklären, einen fußläufig erreichbaren Schulstandort prüfen und vom Ortsprofil in dieselbe Suche zurückkehren. Abweichungen zwischen erwarteten und tatsächlichen Treffern festhalten. Pro Schritt die betroffenen Pfade im Browser prüfen und bei funktionalen Änderungen den Windows-Launcher für den nächsten Test aktualisieren.
