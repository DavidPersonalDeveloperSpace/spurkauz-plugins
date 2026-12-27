![Spurkauz Schnittkontrolle](assets/banner.png)

# Schnittkontrolle

Entdecke technische Probleme in fertigen 9:16-Videos und externen Untertiteln vor dem Upload. Die Eingaben bleiben unverändert. Du erhältst JSON und bei Bedarf einen druckbaren HTML-Bericht mit Filter.

> Prüfe mit $schnittkontrolle den Exportordner einschließlich Unterordnern. Miss die Lautheit, zeige doppelte Exporte und schlecht lesbare Untertitel. Erstelle einen neuen HTML-Bericht.

## Gleich ausprobieren

[Eigene Untertitel im Browser prüfen](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/start.html#srt). Öffne eine SRT-Datei in UTF-8 oder füge den Inhalt ein. Für den Vergleich mit dem Videoende kannst du die Laufzeit ergänzen. Ein Block, der nur Formatierung wie `<i></i>` enthält, erhält den Hinweis „Text fehlt.“ Die Datei bleibt auf deinem Gerät.

Für Git-Projekte gibt es eine [separate SRT-Prüfung mit GitHub-Actions-Vorlage](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/tree/main/integrations/srt). Sie funktioniert ohne Video und ohne Plugin-Installation.

Befehle im Pluginordner neben dieser README ausführen. Für die Textprüfung genügt Python ab 3.9.

```sh
python3 -B skills/schnittkontrolle/scripts/pruefen.py --demo --bericht Probe.html
```

Öffne `Probe.html`. In [probe.srt](skills/schnittkontrolle/assets/probe.srt) überschneidet sich Block 2 mit Block 1 um 200 ms. Block 3 endet 600 ms zu spät. Deshalb meldet die Demo Rückgabewert 1.

## Eigene Dateien

Für MP4-Dateien muss [FFprobe](https://ffmpeg.org/ffprobe.html) als `ffprobe` im Suchpfad liegen. Für `--ton` zusätzlich [FFmpeg](https://ffmpeg.org/ffmpeg.html) mit dem Filter `loudnorm` bereitstellen. Die optionalen Messungen dekodieren die erste Tonspur vollständig und können bei langen Dateien dauern.

```sh
python3 -B skills/schnittkontrolle/scripts/pruefen.py --ordner "Exporte" --rekursiv --ton --bericht Abnahme.html
python3 -B skills/schnittkontrolle/scripts/pruefen.py --paar "Film A.mp4" "Film A.srt" --paar "Film B.mp4" "Film B.srt" --lesbarkeit
python3 -B skills/schnittkontrolle/scripts/pruefen.py --srt Untertitel.srt --dauer-ms 27000 --lesbarkeit
```

Der Ordnerdurchlauf paart gleiche Namen vor der letzten Endung innerhalb eines Verzeichnisses ohne Beachtung der Großschreibung. `A.mp4` und `A.de.srt` benötigen eine ausdrückliche Zuordnung über `--paar`. Fehlende und mehrdeutige Zuordnungen erscheinen als Befund. Versteckte Dateien, versteckte Verzeichnisse und symbolische Links werden bei der Ordnersuche übersprungen. Ohne `--rekursiv` bleibt die Prüfung auf ein Verzeichnis begrenzt.

| Prüfung | Umfang |
|---|---|
| Untertitel | Nummerierte UTF-8-SRT mit Komma-Millisekunden, Reihenfolge, Überschneidungen und Dateiende bei bekannter Dauer. |
| Lesbarkeit | Aktiv im Ordnermodus oder mit `--lesbarkeit`. Höchstens 2 Zeilen à 36 Zeichen, 17 Zeichen/s. Die Geschwindigkeit zählt Zeilenübergänge als je ein Leerzeichen. Einfache Format-Tags zählen nicht mit. |
| Video | Bildformat 9:16 nach Drehung, Tonspur und bytegleiche MP4-Dateien innerhalb desselben Prüflaufs. Dauer aus dem Container, auf Millisekunden gerundet. |
| Lautheit | Mit `--ton` integrierte Lautheit der ersten Tonspur, echter Spitzenpegel und Stille. Vorgabe −19 bis −12 LUFS und maximal −1 dBTP. |

Alle Grenzwerte sind Arbeitsvorgaben für dieses Projekt. Andere Ziele sind etwa `--lesbarkeit --zeichen-s 20 --zeilenlaenge 40 --ton --lufs -20 -13 --spitze -2`. Passe sie an das Briefing an. Bei einer sehr kurzen Spur ist die integrierte Lautheit eventuell nicht messbar. Die Zeitlimits für FFprobe und die Lautheitsmessung betragen 30 bzw. 180 Sekunden pro Datei.

**Rückgabewerte** · 0 bedeutet kein Befund in den gewählten Prüfungen. 1 meldet einen Befund oder eine fehlende Voraussetzung. 2 steht für Aufruf- oder Ausgabefehler. Der HTML-Bericht überschreibt keine vorhandene Datei. Dateinamen und relative Ordnernamen können darin sichtbar sein.

Kontrolliere Sprache, tatsächliche Synchronität, inhaltliche Vollständigkeit, Bildausschnitt und Nutzungsrechte separat. Die Prüfung umfasst keine vollständige Dekodierung der Videobilder.

[Skill](skills/schnittkontrolle/SKILL.md) · [Nutzung](HINWEISE.md)
