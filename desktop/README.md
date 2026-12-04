# Wohnort-Map für Windows x64

Nach `git pull --ff-only` die Datei `Wohnort-Map.exe` im Hauptordner per Doppelklick öffnen und das Konsolenfenster offen lassen. Der Browser öffnet den Finder automatisch. Falls die Standardbrowser-Zuordnung fehlt, die angezeigte lokale Adresse öffnen. Zum Beenden im Fenster Strg+C drücken. Die Anwendung entpackt ihre Laufzeit in einen eigenen temporären Ordner und entfernt ihn nach regulärem Ende. Ein erzwungener Abbruch kann diesen Ordner zurücklassen. Keine Administratorrechte nötig.

Die Version im Repository liest die mitgelieferten Dateien aus `desktop/runtime` relativ zur EXE und prüft deren SHA-256-Prüfsumme vor dem Entpacken. Den Ordner mit der EXE zusammen behalten. Ein separates Herunterladen oder Zusammensetzen der Teile entfällt.

## Was die Vorschau enthält

Das Paket enthält die Oberfläche dieses Forks, Python, FastAPI, eine SQLite-Kopie ausgewählter öffentlicher Daten und die Ressourcen des Forks. Sie startet auf einer freien lokalen Adresse. Der Browser benötigt Internet für Kartenkacheln von OpenStreetMap. Beim Öffnen von Profilen, Einrichtungen und Vergleichen fragt die Vorschau die öffentliche API von Wohnort-Kompass nach den gewählten Orten ab. Auch PLZ-Suchen ohne lokalen Treffer nutzen diesen Dienst. Persönliche Gewichtungen werden lokal ausgewertet. Bei Ausfall der API bleiben lokale Profildaten verfügbar. Externe Dienste können sich ändern.

Gemeinden, Landesgrenzen und Kategoriescores stammen von [Wohnort-Kompass, OK Lab Flensburg](https://wohnortkompass.oklabflensburg.de/). Das detaillierte Profil berechnet die Passung aus den Einzelwerten. [Abdeckung und Quellen](../resources/2026-12/INDICATORS.md). Der klassische lokale Scorebestand ist die Vereinigung der Top 100 je Bundesland und Kategorie. Damit sind auch alle sieben Einzelwerte der so ausgewählten Gemeinden verfügbar. Die Auswahl ist verzerrt. Ranglisten, Mindestwerte und Trefferquoten dienen der Funktionsprüfung. Orte ohne Snapshot bleiben auf der Karte sichtbar. Die vollständigen Originaldaten und ETL-Jobs sind nicht enthalten. Online-Profile können aktueller sein. Die angezeigte Zahl im Kopf der App beschreibt die lokale Abdeckung.

Gemeindegrenzen nach [GeoBasis-DE / BKG (2026), VG250](https://gdz.bkg.bund.de/), [Datenlizenz Deutschland – Namensnennung 2.0](https://www.govdata.de/dl-de/by-2-0), für die Anzeige vereinfacht und nach WGS84 transformiert. Weitere Quellen stehen unter resources/2026-12/README.md. Karten © OpenStreetMap-Mitwirkende.

## Optional mit eigener vollständiger Datenbank

Wer bereits eine befüllte, migrierte PostGIS-Datenbank des Forks betreibt, kann vor dem Start die Umgebungsvariable WOHNORT_DATABASE_URL auf seine SQLAlchemy-Verbindung mit postgresql+psycopg setzen. Dann startet die EXE das reguläre Backend mit Schemaprüfung. Die Datenbank muss laufen. Die Vorschau benötigt diese Einstellung nicht.

## Neubau

Im Frontend mit Node 22+ und npm ci die Abhängigkeiten installieren. Für den statischen Build WOHNORT_DESKTOP=1, NUXT_PUBLIC_API_BASE=/api/v1 und NUXT_PUBLIC_REPO_URL=https://github.com/Levavoo/Wohnort-Map setzen und npx nuxt generate ausführen.

Für den Paketbau Python 3.12 mit den Backend-Abhängigkeiten sowie shapely, pyproj und pyshp bereitstellen. Eine Kopie von backend/.env.example als backend/.env genügt für den Datenexport. Go 1.24+ muss im PATH stehen. In einem separaten leeren Arbeitsordner zuerst python /Pfad/zum/Repo/desktop/snapshot.py und danach python /Pfad/zum/Repo/desktop/build.py ausführen. Der erste Schritt lädt öffentliche Daten und speichert sie im Arbeitsordner zwischen. Für eine neue Datenedition mit einem frischen Ordner beginnen und Quellenstand sowie Attribution prüfen. Der zweite Schritt lädt die Windows-Laufzeit und erzeugt Wohnort-Map.exe. Das Ergebnis ist unsigniert.

Für einen Funktionstest payload.zip in einen separaten Ordner entpacken. Dort mit Python 3.12 und den passenden Laufzeitpaketen (unter Windows direkt mit dem enthaltenen python.exe) check_preview.py starten. Der Test prüft Finder, Deutschlandkarte und ein Ortsprofil bei simuliertem Internetausfall.


Der Build erzeugt zusätzlich im Arbeitsordner unter `repository/` die kleinere EXE für Git und das zugehörige Verzeichnis `desktop/runtime/`. Bei einem Update diese beiden Ausgaben gemeinsam ins Repository übernehmen und veraltete Teile entfernen. Für eine einzeln kopierbare EXE die größere Datei direkt im Arbeitsordner verwenden.
