"""Austausch zwischen Prüfgespräch, lokalem Lernplan und Browser."""
from datetime import date, timedelta
from pathlib import Path
import argparse
import json
import re
import sys


LABELS = ["offen", "mit Hilfe", "nach Nachfrage", "selbständig"]
FIELDS = ("thema", "stelle", "quelle", "frage", "nachfrage", "loesung")


def check(ok, error):
    if not ok:
        raise ValueError(error)


def schedule(data, today=None):
    today = today or date.today()
    check(isinstance(data, dict) and type(data.get("version")) == int and data["version"] == 1, "Formatversion 1 erwartet.")
    cards, records = data.get("karten"), data.get("verlauf")
    check(isinstance(cards, list) and 1 <= len(cards) <= 300, "1 bis 300 Karten erforderlich.")
    check(isinstance(records, list) and len(records) <= 20000, "Ungültiger Verlauf.")
    by_id, latest = {}, {}
    for c in cards:
        check(isinstance(c, dict) and isinstance(c.get("id"), str)
              and re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", c["id"]) and c["id"] not in by_id, "Ungültige oder doppelte Karten-ID.")
        check(all(isinstance(c.get(k), str) and c[k].strip() and len(c[k].encode("utf-16-le")) <= 6000
                  for k in FIELDS), "Karte fehlt ein Pflichtfeld oder Text zu lang.")
        by_id[c["id"]] = c
    prior = date.min
    for r in records:
        check(isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"] in by_id
              and type(r.get("stand")) == int and r["stand"] in range(4), "Ungültige Bewertung oder unbekannte Karte.")
        raw = r.get("tag")
        check(isinstance(raw, str) and re.fullmatch(r"20\d\d-\d\d-\d\d", raw), "Datum als JJJJ-MM-TT angeben.")
        when = date.fromisoformat(raw)
        check(prior <= when <= today, "Datum in der Zukunft oder Reihenfolge falsch.")
        prior = when
        key, grade = r["id"], r["stand"]
        previous, count = latest.get(key, (None, 0))[:2]
        count = min(5, count + int(not count or previous != when)) if grade == 3 else 0
        delay = [0, 3, 7, 14, 30, 60][count] if count else [1, 1, 2][grade]
        latest[key] = (when, count, grade, when + timedelta(days=delay))
    plan = []
    for key, card in by_id.items():
        _, _, grade, due = latest.get(key, (None, 0, -1, today))
        plan.append({"id": key, "thema": card["thema"], "stelle": card["stelle"], "frage": card["frage"],
                     "faellig": due.isoformat(), "heute": due <= today, "stand": LABELS[grade] if grade >= 0 else "neu"})
    return sorted(plan, key=lambda x: (x["faellig"], (LABELS + ["neu"]).index(x["stand"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datei", nargs="?", type=Path, help="Lernstand aus JSON, sonst Demo")
    parser.add_argument("--wert", nargs=2, action="append", metavar=("ID", "0-3"), default=[])
    parser.add_argument("--ausgabe", type=Path, help="Lernstand in eine neue JSON-Datei schreiben")
    parser.add_argument("--faellig", action="store_true", help="Nur heutige und überfällige Fragen")
    args = parser.parse_args()
    if args.wert and not args.ausgabe:
        parser.error("Für neue Bewertungen --ausgabe verwenden.")
    if args.ausgabe and args.ausgabe.suffix.lower() != ".json":
        parser.error("Als Ausgabe eine .json-Datei angeben.")
    try:
        if args.datei:
            data = json.loads(args.datei.read_text(encoding="utf-8-sig"))
        else:
            file = Path(__file__).resolve().parents[1] / "assets/atelier.json"
            data = {"version": 1, "karten": json.loads(file.read_text(encoding="utf-8")), "verlauf": []}
        schedule(data)
        for key, value in args.wert:
            data["verlauf"].append({"id": key, "tag": date.today().isoformat(), "stand": int(value)})
        plan = schedule(data)
        if args.ausgabe:
            public = {"version": 1, "karten": [{k: c[k] for k in ("id", *FIELDS)} for c in data["karten"]],
                      "verlauf": [{k: r[k] for k in ("tag", "id", "stand")} for r in data["verlauf"]]}
            output = json.dumps(public, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
            with args.ausgabe.open("xb") as file:
                file.write(output)
        print(json.dumps([x for x in plan if not args.faellig or x["heute"]], ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print("Lernstand konnte nicht verarbeitet werden –", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
