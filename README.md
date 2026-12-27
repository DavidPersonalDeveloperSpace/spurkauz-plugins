![Spurkauz • Was hast du übersehen?](docs/assets/banner.png)

# Spurkauz für Codex

Prüfe Untertitel vor dem Export, teste die Lösung eines Krimis oder übe für eine mündliche Prüfung. Alle drei Werkzeuge lassen sich im Browser ausprobieren und einzeln in Codex installieren.

**[Eigene SRT prüfen und korrigieren](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/srt/)** · Wähle eine Datei aus oder füge Text ein. Gehe zum betroffenen Untertitel, prüfe den Vorschlag und speichere eine separate Kopie. Die Datei bleibt auf deinem Gerät.

**[Untertitel in Git und GitHub Actions prüfen](integrations/srt/README.md)** · Der Python-Prüfer findet unter anderem Überlappungen und leere Untertitel. Er arbeitet auch ohne Video, Codex oder API-Schlüssel. Die mitgelieferten Beispiele zeigen, wie ein Versatz von 200 ms eine Prüfung scheitern lässt.

Ohne Datei ausprobieren? Wähle **Beispiel prüfen**. Ein Untertitel beginnt 200 ms zu früh, der letzte endet 600 ms nach dem Video. Übernimm die Vorschläge einzeln und prüfe das Ergebnis. Die letzten 20 übernommenen Vorschläge kannst du schrittweise zurücknehmen, bis du den Text selbst bearbeitest.

[English guide](README.en.md) · [Aktuelle Downloads](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/releases/latest) · [Fehler melden](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/issues/new?template=fehler.md)

**Direkt im Browser ausprobieren** · Ohne Installation und ohne Codex

[Untertitel testen](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/start.html#schnittkontrolle) · [Einen Fall lösen](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/fallprobe/) · [Eine mündliche Prüfung üben](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/pruefgespraech/)

**Offline ausprobieren** · Über **Code → Download ZIP** den Projektordner herunterladen, entpacken und [docs/index.html](docs/index.html) im Browser öffnen. Auf GitHub zeigt der Dateilink den Quelltext.

| Plugin | Was es prüft | Beispiel |
|---|---|---|
| [Fallprobe](plugins/fallprobe/README.md) | Gibt es für Tabelle, Ereignisfolge oder Zahlencode genau eine Lösung? | Vier Personen, acht Gondeln, ein verschwundener Film. |
| [Schnittkontrolle](plugins/schnittkontrolle/README.md) | Passen Ton, Untertitel und Seitenverhältnis im Exportordner? | Zwei Fehler in einem Fünf-Sekunden-Clip finden. |
| [Prüfgespräch](plugins/pruefgespraech/README.md) | Welche Antwort gelingt schon selbständig und was musst du wiederholen? | Eine Ausnahme in den Ausleihregeln eines Ateliers erklären. |

## Direkt von GitHub installieren

Für Schnittkontrolle in einer kompatiblen Codex-CLI den Katalog einmal hinzufügen und das Plugin installieren.

```sh
codex plugin marketplace add DavidPersonalDeveloperSpace/spurkauz-plugins
codex plugin add schnittkontrolle@spurkauz
```

In einem neuen Chat ausprobieren mit „Prüfe mit $schnittkontrolle die Beispieluntertitel und erkläre mir beide Zeitfehler.“ Für Fallprobe oder Prüfgespräch den Installationsbefehl unten auswählen.

## Alternativ aus dem entpackten Projekt installieren

Im entpackten Hauptverzeichnis, direkt neben dieser README, fügt der folgende Befehl den lokalen Katalog zu Codex hinzu. Behalte den Ordner anschließend an diesem Ort.

```sh
codex plugin marketplace add .
codex plugin list --marketplace spurkauz --available --json
```

Wähle die Zeile für dein Plugin. Alle Befehle setzen eine Codex-CLI mit Unterstützung für lokale Plugins voraus.

```sh
codex plugin add fallprobe@spurkauz
codex plugin add schnittkontrolle@spurkauz
codex plugin add pruefgespraech@spurkauz
```

In einem neuen Chat kannst du zum Beispiel schreiben „Starte mit $pruefgespraech den Demofall im Atelier Nord.“ Wenn du ein einzelnes Release-ZIP verwendest, nimm die Befehle aus dessen README. Einzelpakete haben einen eigenen Katalognamen. Verwende pro Plugin einen Installationsweg.

## Ohne Installation

- **Fallprobe** bietet drei Runden. Prüfe ein Frachtbuch in [Elf Sekunden](docs/elf-sekunden.html), ordne Geräusche in [Die letzte Fähre](docs/faehre.html) oder knacke das Schließfach in [Postlagernd](docs/schliessfach.html). Eigene Fälle kannst du mit Python prüfen und als HTML-Datei teilen.
- **Schnittkontrolle** prüft im Browser SRT-Zeiten und Lesbarkeit. Der [Musterbericht](docs/bericht.html) zeigt dieselbe Übung vor und nach der Korrektur. Das Skript ergänzt Ordnerprüfung und MP4-Analyse mit FFprobe. Die optionale Lautheitsmessung benötigt FFmpeg.
- **Prüfgespräch** bietet im [Lernraum](docs/lernraum.html) sechs Übungsfälle, eigene Karten, Nachfragen, Selbstbewertung und einen speicherbaren Wiederholungsplan. Für freie Rückfragen kopiere die [Textvorlage](plugins/pruefgespraech/Start-im-Chat.txt) in einen geeigneten Lernchat.

## Was lokal bleibt

Die Demos und Python-Skripte laden deine Eingaben nicht hoch. Du kannst im Lernraum bewusst einen lokalen Lernstand speichern oder als JSON mit Quellenauszügen exportieren. Die Plugins benötigen keine eigenen API-Schlüssel. Wenn du Codex oder einen anderen KI-Dienst mit Dateien oder Texten arbeiten lässt, gelten dessen Datenverarbeitung und Kontoeinstellungen. Für sensible Dateien empfiehlt sich der direkte lokale Aufruf der Skripte.

## Aus der Praxis

Welche Stelle hast du nach der Prüfung anders geschnitten? Was hat bei deiner eigenen Aufgabe gefehlt? [Rückmeldung auf GitHub geben](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/issues/new?template=rueckmeldung.md). Die Antworten sind öffentlich. Bitte keine Originaldateien, persönlichen Daten oder unveröffentlichten Inhalte teilen.

**Haupt-Maintainer** [@davidamon09-ui](https://github.com/davidamon09-ui) betreut die drei Plugins, prüft Fehlermeldungen und veröffentlicht neue Versionen. [Mitwirken](CONTRIBUTING.md) · [Tests auf GitHub](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/actions/workflows/checks.yml)

## Entwicklung

Python 3.9 oder neuer, ohne weitere Python-Pakete. Für die zusätzlichen Browserlogik-Tests ist Node.js ab 18 erforderlich. Unter Windows kannst du je nach Installation `py -3` anstelle von `python3` verwenden.

```sh
python3 -B -m unittest discover -s tests -v
node --test tests/browser.test.cjs
python3 -B tools/pages.py
python3 -B tools/release.py
```

Der letzte Befehl erzeugt drei Einzelpakete und einen Gesamtkatalog aus dem letzten lokalen Git-Commit. Prüfsummen liegen in `dist/SHA256SUMS`. Eine Änderung am Fall benötigt eine neu erzeugte Spielseite. Details stehen in [CONTRIBUTING.md](CONTRIBUTING.md).

[What's inside (English)](README.en.md) · [Änderungen](CHANGELOG.md) · [Sicherheit](SECURITY.md) · [Codex-Dokumentation](https://developers.openai.com/plugins/build/plugins)

**Lizenz** — Code und Skill-Anleitungen stehen unter [MIT](LICENSE). Für die drei Beispielfälle, die Marke und die Grafiken gelten die [gesonderten Hinweise](HINWEISE.md).
