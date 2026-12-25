---
name: fallprobe
license: MIT (Anleitung und Code, Ausnahmen siehe HINWEISE.md)
description: Erstelle oder prüfe einen kooperativen Kurzkrimi mit Tabellenlogik, Ereignisfolge oder Zifferncode. Teste Eindeutigkeit, überflüssige Spuren und auffällige Tabellen. Exportiere eine eigenständige HTML-Spielrunde mit Tipps und Auflösung.
---

# Fallprobe

Trenne eine Spielanfrage von der Redaktion. Halte im Spiel die Lösung und die Prüfausgabe zurück. Wähle die Spielweise anhand der gewünschten Tätigkeit. Wenn die Gruppe keine Vorgabe macht, orientiere dich an der gewünschten Schwierigkeit.

| Art | Datenmuster | Prüfraum |
|---|---|---|
| Leicht, Tabelle | [Elf Sekunden](assets/nachtfahrt.json) | Eine von 2–30 Zeilen muss alle Hinweise erfüllen. |
| Mittel, Folge | [Die letzte Fähre](assets/faehre.json) | Alle Reihenfolgen von 3–7 unterschiedlichen Ereignissen. |
| Schwer, Code | [Postlagernd](assets/schliessfach.json) | 3 oder 4 verschiedene Ziffern. Null am Anfang ist möglich. |

1. Erfinde ein eigenes Motiv, einen konkreten Einsatz und eine Entscheidung, deren Folgen am Schluss sichtbar werden. Erstelle eine neue JSON-Datei nach dem gewählten Muster. Nutze das Muster nur für Struktur und Datentypen. Entferne bei eigenen Tabellenfällen das optionale Feld „motiv“. Lege die Lösung nicht in Dateinamen oder Titel offen.
2. Teile 2–12 Beweiskarten unter den Beteiligten auf. Jede braucht einen eindeutigen Text, einen Tipp und eine begründete Folgerung. Verwende plausible falsche Fährten. Vermeide Karten, die nur dieselbe Tatsache umformulieren.
3. Bei Tabellen prüft jede Karte eine Spalte mit erlaubten Textwerten. Verteile auch diese Werte auf unterschiedliche Kombinationen, damit Häufigkeiten die Lösung nicht verraten. Bei Folgen bedeutet „vor“ irgendwann vorher, „direkt“ unmittelbar vorher, „nebeneinander“ beliebige Reihenfolge ohne Zwischenraum, „zwischen“ exakt ein Ereignis dazwischen und „abstand“ mindestens eines dazwischen. Die Ereigniskennungen sind einzelne Großbuchstaben A bis G. Bei Codes zählen Treffer an der korrekten Stelle und versetzte Ziffern getrennt. Auch jeder Versuch braucht verschiedene Ziffern.
4. Prüfe den sichtbaren Wortlaut unabhängig von den hinterlegten Bedingungen. Decke die Lösung, den Ausgang und die maschinenlesbaren Regeln ab. Rekonstruiere jede Regel allein aus dem Text, einschließlich Zeitzonen, Maßeinheiten und eindeutiger Reihenfolge. Vergleiche die Ergebnisse mit den kodierten Regeln. Der Prüfer testet nur die kodierte Logik.
5. Starte im Skillordner `python3 -B scripts/fallprobe.py FALL.json --streng --ohne-spoiler --html Runde.html` mit den tatsächlichen Pfaden. Bei einer Redaktion ohne Spielpublikum darf der Schalter `--ohne-spoiler` entfallen. Für Programm und Vorlagen siehe [Prüfer](scripts/fallprobe.py), [Regeln](scripts/regeln.py), [Tabelle](assets/spiel.html.in) und [Folge und Code](assets/labor.html.in).
6. Bei Fehlern überarbeite neu entworfene Fälle und wiederhole die Prüfung. Verändere fremde Vorlagen nur auf Wunsch. Eindeutigkeit erfordert genau eine Lösung und mindestens zwei verbleibende Antworten beim Weglassen jeder einzelnen Spur. Der strenge Modus lehnt auch einen allein richtigen Häufigkeitstipp ab. Andere Ratewege müssen Menschen testen.
7. Spiele bei vorhandener Browserfunktion die Eingabe, einen Irrweg, die Lösung und den Neustart durch. Überreiche der Gruppe die HTML-Datei und einen spoilerfreien Einstieg. Die Datei enthält die Lösung im Quelltext und eignet sich für private Spielrunden.
