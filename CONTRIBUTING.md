# Mitwirken

Ein guter Fehlerbericht enthält eine kurze Beschreibung, die betroffene Version, Schritte zum Nachstellen, die Erwartung und das beobachtete Ergebnis. Nutze erfundene Beispiele. Bitte keine privaten Lernunterlagen, unveröffentlichten Filme, vollständigen lokalen Pfade, Kundendaten oder Kontodaten anhängen.

## Änderungen testen

- Führe `python3 -B -m unittest discover -s tests -v` und `node --test tests/browser.test.cjs` im Projektordner aus.
- Verwende bei Änderungen an der SRT-Prüfung in beiden Implementierungen denselben Grenzfall.
- Prüfe bei Änderungen am Lernablauf den Fall „Atelier Nord“ und eine Frage, zu der das Reglement schweigt.
- Ändere einen Fall in der Quelldatei. Erzeuge eine frische Spielseite unter einem freien Dateinamen und vergleiche sie vor dem Ersetzen mit der bisherigen Fassung.

```sh
python3 plugins/fallprobe/skills/fallprobe/scripts/fallprobe.py --ohne-spoiler --html Runde.html
```

Mit `python3 -B tools/pages.py` vergleichst du alle fünf generierten Seiten. `python3 -B tools/pages.py --schreiben` erzeugt sie aus den Quellen neu und ersetzt die fünf Dateien. Prüfe vorher lokale Änderungen. Die erste Referenz liegt in `docs/elf-sekunden.html`. Öffne auch `docs/index.html` bei schmaler und breiter Ansicht. Der Prüflauf vergleicht den generierten Inhalt mit der eingecheckten Version.

## Version und Paket

Aktualisiere bei einer neuen gemeinsamen Ausgabe die drei Manifeste, die Anzeige im Katalog und das Änderungsprotokoll. Prüfe jede neue Datei vor Aufnahme in die Paketliste von `tools/release.py`. Änderungen gehören vor der Paketbildung in einen sauberen Git-Commit. Das Skript arbeitet nur lokal. Es lädt keine Dateien hoch.

Codebeiträge müssen mit der MIT-Lizenz vereinbar sein. Für eigene oder fremde Grafiken und neue Spielinhalte bitte den Rechteumfang gesondert erläutern.
