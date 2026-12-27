# Änderungen

## Im Hauptzweig

- Die [SRT-Integration](integrations/srt/README.md) prüft einzelne Dateien oder alle in Git erfassten Untertitel. Sie enthält eine optionale Vorlage für Pull Requests und zwei kleine Testdateien.

## 1.0.1

- Schnittkontrolle meldet „Text fehlt.“, wenn ein Untertitel nur leere Formatierungen wie `<i></i>` enthält. Das gilt im Browser und im Python-Skript auch bei ausgeschalteter Lesbarkeitsprüfung.
- Die Browserprobe öffnet eigene SRT-Dateien lokal. Die fünf Sekunden der Übung werden beim Wechsel zu eigenen Untertiteln zurückgesetzt. Ohne Laufzeit entfällt nur der Vergleich mit dem Videoende.
- Die Anleitungen führen direkt zur Installation aus GitHub und zur Rückmeldung nach einer eigenen Aufgabe.

## 1.0.0

- Fallprobe prüft jetzt auch Zeitfolgen und Zifferncodes. Ein optionaler strenger Modus erkennt eine Tabellenabkürzung. Drei eigenständige Spiele sind enthalten.
- Schnittkontrolle ordnet Exporte im Ordner zu, misst optional Lautheit und Spitzenpegel, analysiert Lesbarkeit und erstellt einen filterbaren HTML-Bericht.
- Prüfgespräch erhält eine lokale Übungs- und Prüfungssimulation mit eigenen Karten, Quellen, Themenauswertung, Wiederholungsterminen und JSON-Austausch.
- Alle fünf erzeugten Demoseiten lassen sich aus den Beispielen reproduzieren. Einzelpakete enthalten jeweils die passenden Demos.

## 0.2.0

Erste gemeinsame Spurkauz-Fassung für GitHub.

- Drei einzeln installierbare Plugins mit gemeinsamem Katalog, eigenen Anleitungen und Beispielen.
- Fallprobe erzeugt optional eine neutrale Spielseite und kann die Auflösung in der Konsolenausgabe zurückhalten.
- Schnittkontrolle enthält einen reproduzierbaren Test mit zwei absichtlichen Zeitfehlern.
- Prüfgespräch bietet eine Kopiervorlage und eine interaktive Selbstprüfung ohne Modellaufruf.
- Lokale Vorschau, automatische Tests und getrennte Downloadpakete.

## 0.1.0

Früher lokaler Prototyp unter dem Namen Werkstatt.
