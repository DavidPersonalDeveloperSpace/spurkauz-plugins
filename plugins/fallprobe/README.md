![Spurkauz Fallprobe](assets/banner.png)

# Fallprobe

Finde heraus, ob ein Rätsel eindeutig lösbar ist, ob wirklich jede Spur gebraucht wird und ob die Tabelle zufällig die richtige Antwort verrät. Die fertige Spielseite funktioniert im Browser und enthält Tipps, Auflösung und Karten zum Ausdrucken.

> Baue mit $fallprobe eine Zeitfolge aus fünf Ereignissen im verlassenen Kino. Verteile die Hinweise auf die Gruppe und prüfe sie. Gib uns nur die Spielseite und verrate die Lösung nicht.

| Spiel | Was du tust | Mögliche Antworten |
|---|---|---:|
| [Elf Sekunden](skills/fallprobe/assets/nachtfahrt.json) | Frachtbuch mit Zeugenaussagen abgleichen | 8 |
| [Die letzte Fähre](skills/fallprobe/assets/faehre.json) | Geräusche in die richtige Reihenfolge bringen | 120 |
| [Postlagernd](skills/fallprobe/assets/schliessfach.json) | Code aus fünf Fehlversuchen ermitteln | 720 |

Die Links führen zu den Quelldaten **mit Lösungen**. Für eine spoilerfreie Runde die HTML-Fassungen im Download wählen.

## Ein Spiel erzeugen

Im Pluginordner neben dieser README, Python ab 3.9. Alle Befehle legen jeweils eine neue Spielseite an.

```sh
python3 -B skills/fallprobe/scripts/fallprobe.py --streng --ohne-spoiler --html Gondel.html
python3 -B skills/fallprobe/scripts/fallprobe.py skills/fallprobe/assets/faehre.json --ohne-spoiler --html Zeitfolge.html
python3 -B skills/fallprobe/scripts/fallprobe.py skills/fallprobe/assets/schliessfach.json --ohne-spoiler --html Code.html
```

Öffne die erzeugte Datei in einem aktuellen Browser. Bei der Folge die Ereignisse der Reihe nach wählen. Beim Code mit den Zifferntasten arbeiten. „Ohne Tipps“ blendet die Hilfen bei beiden Spielen aus. Die Auflösung ist im Quelltext enthalten.

## Eigener Fall

Kopiere eines der Datenmuster als `MeinFall.json`. Ersetze den Vorspann, die 2–12 Beweiskarten und den Schluss. Eine Karte enthält immer `titel`, `text`, `tipp` und `grund`. Der Lösungsschlüssel bleibt eine Zeichenkette, auch wenn sie mit Null beginnt.

- **Tabelle** · Bis zu fünf Spalten und 2–30 Zeilen als Text. Jede Karte nennt `feld` und `erlaubt` mit tatsächlich vorkommenden Werten. Mindestens eine falsche Zeile pro Spur muss an genau dieser Bedingung scheitern. Entferne das optionale Feld `motiv` für eine neutrale Kopfzeile.
- **Folge** · `art` ist `folge`. Verwende 3–7 verschiedene `ereignisse` mit Kennungen A bis G. `a` und `b` bezeichnen unterschiedliche Ereignisse. `vor` und `direkt` bedeuten irgendwann bzw. unmittelbar davor. `nebeneinander` heißt direkt benachbart in beliebiger Reihenfolge, `zwischen` genau ein Ereignis dazwischen und `abstand` mindestens eines. Die Lösung enthält die Kennungen in der richtigen Reihenfolge.
- **Code** · `art` ist `code` und `stellen` ist 3 oder 4. Verwende verschiedene Ziffern in jedem `versuch` und in der Lösung. `treffer` zählt die richtigen Stellen, `versetzt` ausschließlich richtige Ziffern am falschen Platz. Beide sind ganze Zahlen.

```sh
python3 -B skills/fallprobe/scripts/fallprobe.py MeinFall.json --streng
```

Die Ausgabe nennt den Suchraum, die eindeutige Lösung und alle Alternativen, wenn je eine Spur fehlt. Wird eine richtige Tabellenzeile allein durch die höchste Zahl von Übereinstimmungen mit anderen Zeilen bevorzugt, warnt der Prüfer. `--streng` lehnt den Fall dann ab. Auch ein sauberer Durchlauf belegt ausschließlich die kodierten Bedingungen. Lass eine Gruppe die Texte ohne Kenntnis der Daten lösen.

[Skill](skills/fallprobe/SKILL.md) · [Nutzung](HINWEISE.md)
