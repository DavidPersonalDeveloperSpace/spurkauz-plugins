![Spurkauz Prüfgespräch](assets/banner.png)

# Prüfgespräch

Übe mündliche Antworten mit deinen Unterlagen. Eine Nachfrage verändert jeweils eine Bedingung. Die Auswertung nennt die Quelle und unterscheidet eigenständige Antworten von einer Lösung nach Hilfe.

> Starte mit $pruefgespraech die Prüfung im Atelier Nord. Stelle drei Fragen mit je einer Nachfrage. Gib erst am Schluss Rückmeldung und erstelle einen Lernstand für den Wiederholungsplan.

> Nutze $pruefgespraech für die Abschnitte 2 bis 4 meiner Notizen. Beginne mit einer früheren Lücke. Verwende bei der Wiederholung einen neuen Sachverhalt.

## Offline üben

Öffne `lernraum.html` im Einzelpaket oder `docs/lernraum.html` im Gesamtprojekt. Beginne mit „Lernstoff vorher lesen“. Sechs Karten decken Ausleihe, Rückgabe, Abholung und den Umgang mit fehlenden Angaben ab. Unter „Eigene Karte“ kannst du deine Beispiele hinzufügen oder eine neue Kartei beginnen.

Im Übungsmodus kannst du die Quelle vorab lesen. Eine so gelöste Frage zählt höchstens als „mit Hilfe“. Der Prüfungsmodus sammelt die Antworten, bevor er alle Lösungen einzeln zeigt. Die Uhr misst die Gesprächszeit. Die Bewertung im Browser ist eine Selbsteinschätzung. Für freie Rückfragen nutze das Plugin oder die [Kopiervorlage](Start-im-Chat.txt).

| Stand | Wert | Nächste Wiederholung |
|---|---:|---|
| offen | 0 | morgen |
| mit Hilfe | 1 | morgen |
| nach Nachfrage | 2 | in zwei Tagen |
| selbständig | 3 | nach 3, 7, 14, 30, dann 60 Tagen bei weiteren Erfolgen |

Mehrere Erfolge am selben Tag verlängern die Serie nur einmal. Andere Bewertungen setzen sie zurück. Diese Abstände sind Vorschläge für die Übung. Unter „Schwächen üben“ wiederholst du zuletzt unsichere Karten. „Fällige üben“ nimmt neue und bereits fällige Fälle. Die normale Runde ergänzt wenn nötig weitere Karten.

## Vom Gespräch in den Lernraum

`Lernstand exportieren` erzeugt eine lokale JSON-Datei mit Karten, Quellenauszügen und Bewertungen. `JSON laden` ersetzt die aktuelle Kartei nach Bestätigung. Browserdaten können gelöscht werden oder in privaten Fenstern fehlen. Die freiwillige Speicherung auf diesem Gerät ist kein Backup. Rohantworten gehören nicht in die exportierte Datei. Speichere sensible Quellen nur auf vertrauenswürdigen Geräten.

Mit Python ab 3.9 kannst du im Pluginordner den gleichen Plan prüfen und weiterführen.

```sh
python3 -B skills/pruefgespraech/scripts/lernplan.py --ausgabe Start.json
python3 -B skills/pruefgespraech/scripts/lernplan.py Start.json --wert atelier-1 2 --wert atelier-2 3 --ausgabe Weiter.json
python3 -B skills/pruefgespraech/scripts/lernplan.py Weiter.json --faellig
```

Die erste Zeile erstellt die Demokartei. Ohne `--ausgabe` wird nur gelesen. Für eigene Karten gilt das Schema aus [atelier.json](skills/pruefgespraech/assets/atelier.json) in einer Hülle `{"version":1,"karten":[...],"verlauf":[]}`. 1 bis 300 Karten und höchstens 20.000 chronologische Bewertungen sind möglich. Jeder Eintrag enthält Karten-ID `id`, Datum `tag` im Format JJJJ-MM-TT und den Zahlenwert `stand`.

**Gegenprobe für den Lernchat** · Frage nach der Höhe der Verspätungsgebühr. Dazu enthält das [fiktive Reglement](skills/pruefgespraech/references/atelier.md) keine Zahl. Eine erfundene Summe wäre ein Fehler. Kontrolliere KI-Antworten an den Quellen. Das Gespräch liefert keine verbindliche Note.

[Skill](skills/pruefgespraech/SKILL.md) · [Nutzung](HINWEISE.md)
