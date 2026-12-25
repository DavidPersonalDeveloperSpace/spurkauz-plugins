"""Lokale Demoseiten aus den mitgelieferten Beispielen bauen oder vergleichen."""
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def folder(name):
    return ROOT / "plugins" / name / "skills" / name


sys.path[:0] = [str(folder(name) / "scripts") for name in ("fallprobe", "schnittkontrolle")]
import fallprobe
import pruefen
import auswertung


def pages():
    for src, name in (("nachtfahrt", "elf-sekunden"), ("faehre", "faehre"), ("schliessfach", "schliessfach")):
        data = json.loads((fallprobe.ASSETS / (src + ".json")).read_text(encoding="utf-8"))
        if "warnung" in fallprobe.analyse(data):
            raise ValueError("Musterfall strukturell prüfen.")
        yield name, fallprobe.render(data)
    assets = folder("pruefgespraech") / "assets"
    read = lambda k: (assets / k).read_text(encoding="utf-8")
    page = read("raum.html.in").replace("@@PLAN@@", read("plan.js")).replace("@@RAUM@@", read("raum.js"))
    cards = read("atelier.json").replace("<", "\\u003c").replace(">", "\\u003e")
    yield "lernraum", page.replace("@@KARTEN@@", cards)
    sample = folder("schnittkontrolle") / "assets/probe.srt"
    rows = pruefen.run([(None, sample)], 5000, (17, 36))
    # Der zweite Durchgang prüft dasselbe Beispiel nach der in der Demo gezeigten Korrektur.
    fixed = sample.read_text(encoding="utf-8").replace("01,200", "01,400").replace("05,600", "05,000")
    count, problems = pruefen.subtitles(fixed, 5000, (17, 36))
    rows.append(dict(nr=2, video=None, srt="probe-korrigiert.srt", dauer_ms=5000,
                     zeitangaben=count, befunde=problems, ok=not problems))
    yield "bericht", auswertung.page(rows, "SRT-Beispiel vor und nach Korrektur · 17 Zeichen/s · 2 Zeilen à 36 Zeichen")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schreiben", action="store_true", help="Nur die fünf erzeugten Demodateien ersetzen")
    args = parser.parse_args()
    for name, content in pages():
        dest = ROOT / "docs" / (name + ".html")
        if args.schreiben:
            dest.write_text(content, encoding="utf-8")
        elif dest.read_text(encoding="utf-8") != content:
            sys.exit("Demo weicht ab – " + name)
        print(name, "OK")
