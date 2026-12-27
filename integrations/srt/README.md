# Untertitel vor dem Zusammenführen prüfen

[English instructions](#check-subtitles-before-merging) · [Eine Datei im Browser bearbeiten](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/srt/)

Spurkauz prüft SRT-Dateien auf Nummerierung, Zeitformat, Reihenfolge, Überschneidungen und sichtbaren Text. Für eine einzelne Datei genügt Python ab 3.9. Der Prüfer verändert die Dateien nicht und sendet nichts ins Netz.

## Zwei Beispiele in einer Minute

Lade [den Quellcode](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/archive/refs/heads/main.zip) herunter, entpacke ihn und öffne ein Terminal im Ordner `integrations/srt`. Führe die Befehle einzeln aus.

```sh
python3 -I -B tools/spurkauz/check.py examples/good.srt
python3 -I -B tools/spurkauz/check.py examples/overlap.srt
```

Der erste Test besteht. Im [zweiten Beispiel](examples/overlap.srt) beginnt Block 2 bei 1,800 Sekunden, während Block 1 bis 2,000 Sekunden läuft. Die Ausgabe nennt Block 2 und die Überschneidung. Ändere in einer Kopie die zweite Startzeit auf `00:00:02,000` und prüfe sie erneut.

## Im eigenen Projekt

1. Kopiere den Ordner `tools/spurkauz` samt `vendor` und Lizenz nach `tools/spurkauz` in deinem Projekt. Lass die Beispiele draußen, da eines absichtlich fehlschlägt.
2. Prüfe mit `python3 -I -B tools/spurkauz/check.py "Mein Clip.srt"` eine Datei. Ohne Dateinamen prüft der Befehl die Arbeitskopien aller in Git erfassten SRT-Dateien ab dem aktuellen Ordner. Speichere Änderungen im Editor vor der Prüfung.
3. Optional für GitHub Actions. Lies [die Vorlage](subtitle-check.yml) und kopiere sie nach `.github/workflows/subtitle-check.yml`. Sie prüft passende Pull Requests und lässt sich manuell starten. Die Vorlage ist hier inaktiv. Prüfe vorher dein Actions-Kontingent. GitHub-Runner lesen das Repository. Dateinamen und Befunde erscheinen im Protokoll. Prüfe vertrauliche Untertitel lokal.

Mit `--reading` kommen drei redaktionelle Zielwerte dazu. Höchstens zwei Zeilen, 36 Zeichen pro Zeile und 17 Zeichen pro Sekunde. Die Prüfung umfasst weder das Videoende noch Übersetzung oder Synchronität mit dem Ton.

| Rückgabewert | Bedeutung |
|---|---|
| 0 | Alle geprüften Dateien ohne Befund |
| 1 | Mindestens ein Untertitel benötigt Prüfung |
| 2 | Keine Dateien gefunden oder Eingabefehler, auch bei gleichzeitigen Befunden |

Erwartet werden reguläre UTF-8-Dateien mit höchstens 100.000 Zeichen. Symbolische Links, NUL-Zeichen und andere Dateitypen werden abgelehnt. Die Ausgabe nennt höchstens 20 Befunde je Datei und enthält keine Untertiteltexte.

## Check subtitles before merging

Download [the source ZIP](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/archive/refs/heads/main.zip), extract it and open `integrations/srt`. Run the two commands above separately with Python 3.9+. The first file passes. The second fails because cue 2 starts 200 ms early. Changing its start to `00:00:02,000` fixes the overlap.

Copy only `tools/spurkauz` with its vendor directory and license into your project. Run `python3 -I -B tools/spurkauz/check.py "my clip.srt"` to check a single file or omit the path to check the working copies of all Git-tracked SRT files below the current directory. The checker reads UTF-8 files of up to 100,000 characters, rejects symlinks and NUL bytes, and never modifies captions. It checks numbering, timing syntax, overlap and visible text. Use `--reading` to add limits of two lines, 36 characters per line and 17 characters per second. Review translation, video duration and speech sync separately.

Exit code 0 means no findings, 1 indicates caption problems and 2 means invalid input or no files. The optional [workflow template](subtitle-check.yml) runs on matching pull requests and manual dispatch once copied to `.github/workflows/subtitle-check.yml`. Hosted runners read the repository. Logs include filenames and German findings. Check your Actions plan and use the local command for private material.

[Report a false positive or share how you used the checker](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/issues/new?template=rueckmeldung.md). Omit sensitive paths, client details and unpublished content.

The [MIT-licensed engine](tools/spurkauz/vendor/LICENSE) is copied unchanged from [Spurkauz at 1e870ca](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/tree/1e870cabffab7b79c7e53643d3c0bfafccbf24d2/plugins/schnittkontrolle/skills/schnittkontrolle/scripts). Repository tests compare both copies byte for byte. After an update, copy the complete `tools/spurkauz` folder again.
