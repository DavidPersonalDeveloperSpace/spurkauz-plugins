---
name: schnittkontrolle
license: MIT (Anleitung und Code, Ausnahmen siehe HINWEISE.md)
description: Prüfe lokale 9:16-Exporte einzeln oder als Ordner. Erkenne überlappende, zu lange oder zu schnelle SRT-Untertitel, fehlende Tonspuren und identische MP4s. Miss auf Wunsch LUFS und dBTP und erstelle einen visuellen Prüfbericht.
---

# Schnittkontrolle

Nutze [pruefen.py](scripts/pruefen.py) mit [auswertung.py](scripts/auswertung.py) und Python ab 3.9. Im Skillordner starten, Nutzerdaten durch absolute Pfade ansprechen. Die Quelldateien bleiben unverändert. Keine Uploads oder Veröffentlichung.

- Für einen Exportordner `python3 -B scripts/pruefen.py --ordner "/Pfad/Exporte"`. Nur bei gewünschter Prüfung der Unterordner `--rekursiv` ergänzen. Gleiche Dateistämme im selben Verzeichnis gehören zusammen. Keine Varianten raten. Mehrdeutiges und fehlende Partner im Bericht erklären.
- Für explizite Zuordnungen `--paar Video.mp4 Text.srt --paar Video2.mp4 Text2.srt` in einem einzigen Aufruf nutzen, damit doppelte Exporte auffallen. Für Lesetempo, Zeichen pro Zeile und Zeilenzahl `--lesbarkeit` ergänzen. Im Ordnermodus ist sie bereits aktiv.
- Für eine reine SRT-Prüfung `--srt Untertitel.srt --dauer-ms 5000 --lesbarkeit` mit der tatsächlichen Laufzeit. Ohne bekannte Dauer nach der Laufzeit fragen, falls kein Video vorliegt. Für die Demo `--demo` aufrufen. Die [Testdatei](assets/probe.srt) enthält bewusst zwei Fehler.
- Für Tonprüfung oder vollständige Abnahme `--ton` ergänzen. FFprobe wird für MP4 benötigt. FFmpeg dekodiert zur Lautheitsmessung die erste Tonspur. Ein nicht messbarer Wert ist kein bestandener Test. Unterscheide Stille, eine fehlende Tonspur und fehlende Hilfsprogramme.
- Für einen visuellen Bericht `--bericht Bericht.html` ergänzen. Nur neue Dateien verwenden. Der Bericht kann relative Datei- und Ordnernamen enthalten. Behalte ihn lokal, außer eine Weitergabe wurde ausdrücklich beauftragt.
- Standardziele sind 9:16, 2 Zeilen, 36 Zeichen je Zeile, 17 Zeichen/s, −19 bis −12 LUFS und höchstens −1 dBTP. Passe sie an das Briefing an, etwa mit `--zeichen-s 20 --zeilenlaenge 40 --lufs -20 -13 --spitze -2`. Das sind anpassbare Arbeitswerte ohne Plattformgarantie.
- Gib erst blockierende Fehler mit Datei, Eintragsnummer und SRT-Block aus. Nenne eine konkrete Korrektur pro Befund. Erkläre Abweichungen zur Vorgabe, beabsichtigte Mehrfachausgaben und offene Sichtprüfungen. Rückgabewert 1 bedeutet Prüfbedarf, 2 einen Aufruf- oder Ausgabefehler. 0 betrifft nur die gewählten Prüfungen. Bildinhalt, Sprachverständlichkeit, Synchronität, Rechte und vollständige Dekodierung des Bilds bleiben offen.
