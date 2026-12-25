"""Prüft Tabelle, Zeitfolge oder Zifferncode und erzeugt eine HTML-Spielrunde."""
import argparse
import json
import sys
import regeln
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def string(x):
    return isinstance(x, str) and x.strip() == x and bool(x)


def unique_texts(items):
    return (isinstance(items, list) and bool(items) and all(map(string, items))
            and len({s.casefold() for s in items}) == len(items))


def analyse(data):
    check(isinstance(data, dict), "Erwartet wird ein JSON-Objekt.")
    if data.get("art", "tabelle") != "tabelle":
        return regeln.solve(data)
    for key in ("titel", "ort", "akte", "einleitung", "frage", "liste", "wahl", "loesung", "ende"):
        check(string(data.get(key)), "Fehlender oder ungültiger Text für " + key)
    check(data.get("motiv") in (None, "bergbahn"), "Unbekanntes Motiv.")
    rows, cols, clues = (data.get(key) for key in ("zeilen", "spalten", "spuren"))
    check(unique_texts(cols) and len(cols) <= 5, "1 bis 5 eindeutige Spalten erforderlich.")
    check(isinstance(rows, dict) and 2 <= len(rows) <= 30 and unique_texts(list(rows)),
          "2 bis 30 Zeilen mit eindeutigen Kürzeln erforderlich.")
    check(data["loesung"] in rows, "Lösung fehlt im Verzeichnis.")
    for label, row in rows.items():
        check(isinstance(row, list) and len(row) == len(cols) and all(map(string, row)),
              "Unvollständige Zeile " + label)
    check(isinstance(clues, list) and 2 <= len(clues) <= 12, "2 bis 12 Spuren erforderlich.")
    filters = []
    for i, clue in enumerate(clues, 1):
        err = "Spur " + str(i)
        check(isinstance(clue, dict) and all(string(clue.get(k))
              for k in ("titel", "text", "tipp", "grund", "feld")), err + " ist unvollständig.")
        check(clue["feld"] in cols, err + " verweist auf eine unbekannte Spalte.")
        field = cols.index(clue["feld"])
        values = clue.get("erlaubt")
        check(unique_texts(values), err + " braucht eindeutige erlaubte Werte.")
        check(set(values) <= {row[field] for row in rows.values()}, err + " enthält unbekannte Werte.")
        filters.append({k for k, row in rows.items() if row[field] in values})

    def candidates(skip=None):
        left = set(rows)
        for i, valid in enumerate(filters):
            if i != skip:
                left &= valid
        return sorted(left)

    result = candidates()
    check(result, "Widerspruch. Keine Zeile passt zu allen Spuren.")
    check(len(result) == 1, "Mehrdeutig. Möglich bleiben " + ", ".join(result))
    check(result[0] == data["loesung"], "Lösungsschlüssel weicht vom Ergebnis ab. Ermittelt wurde " + result[0])
    leave_out = [candidates(i) for i in range(len(filters))]
    redundant = [str(i + 1) for i, left in enumerate(leave_out) if len(left) == 1]
    check(not redundant, "Für die eindeutige Lösung entbehrliche Spuren " + ", ".join(redundant))
    report = {"eindeutig": result[0], "ohne_einzelne_spur": leave_out, "suchraum": len(rows)}
    if regeln.shortcut(rows, result[0]):
        report["warnung"] = "Die Zeile mit den meisten Wertübereinstimmungen ist allein richtig. Tabelle variieren."
    return report


def render(data):
    analyse(data)
    form = "spiel.html.in" if data.get("art", "tabelle") == "tabelle" else "labor.html.in"
    template = (ASSETS / form).read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
    return template.replace("@@DATEN@@", payload)


def no_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        check(key not in obj, "Doppelter JSON-Schlüssel " + key)
        obj[key] = value
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fall", type=Path, nargs="?", default=ASSETS / "nachtfahrt.json")
    parser.add_argument("--ohne-spoiler", action="store_true", help="Lösung nicht ins Terminal schreiben")
    parser.add_argument("--html", type=Path, help="Neue HTML-Datei für die Gruppe")
    parser.add_argument("--streng", action="store_true", help="Häufigkeitstreffer als Fehler behandeln")
    args = parser.parse_args()
    try:
        data = json.loads(args.fall.read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicates)
        result = analyse(data)
        if result.get("warnung"):
            check(not args.streng, "Tabelle hat eine strukturelle Abkürzung.")
            if args.ohne_spoiler:
                print("Redaktioneller Hinweis zur Tabellenstruktur. Bitte vor Weitergabe überprüfen.", file=sys.stderr)
        if args.html:
            check(args.html.suffix.lower() == ".html", "Die Ausgabe muss auf .html enden.")
            content = render(data)
            with args.html.open("x", encoding="utf-8") as file:
                file.write(content)
        if args.ohne_spoiler:
            print("Genau eine Lösung. Jede einzelne Spur wird benötigt.")
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        print("Prüfung abgebrochen –", "Falldaten oder Ziel prüfen." if args.ohne_spoiler and isinstance(exc, ValueError) else exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
