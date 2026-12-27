"""Lokale technische Prüfung von MP4/SRT-Paaren. Kein Upload."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import auswertung

STAMP = r"(\d{2,3}):([0-5]\d):([0-5]\d),(\d{3})"
TIMING = re.compile(STAMP + r"[ \t]+-->[ \t]+" + STAMP, re.ASCII)


def ms(parts):
    h, m, s, fraction = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + fraction


def subtitles(text, duration_ms, limits=None):
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return 0, ["SRT ist leer."]
    problems = []
    last = count = 0
    for i, block in enumerate(re.split(r"\n[ \t]*\n(?:[ \t]*\n)*", text), 1):
        lines = block.split("\n")
        prefix = "Block " + str(i) + " – "
        if lines[0].strip() != str(i):
            problems.append(prefix + "Nummerierung prüfen.")
        match = TIMING.fullmatch(lines[1].strip()) if len(lines) >= 2 else None
        if not match:
            problems.append(prefix + "Zeitangabe fehlt oder ist ungültig.")
            continue
        if not any(auswertung.visible_text(s) for s in lines[2:]):
            problems.append(prefix + "Text fehlt.")
        if any("-->" in s for s in lines[2:]):
            problems.append(prefix + "Möglicherweise fehlt eine Leerzeile vor einer Zeitangabe.")
        start, end = ms(match.groups()[:4]), ms(match.groups()[4:])
        if start >= end:
            problems.append(prefix + "Ende liegt nicht nach dem Start.")
        if start < last:
            problems.append(prefix + "Überlappung oder falsche Reihenfolge.")
        if duration_ms is not None and end > duration_ms:
            problems.append(prefix + "Endet " + str(end - duration_ms) + " ms nach dem Video.")
        if limits:
            problems.extend(prefix + issue for issue in auswertung.readability(lines[2:], end - start, *limits))
        last = max(last, end)
        count += 1
    return count, problems


def inspect(info):
    tracks = info["streams"]
    picture = next((t for t in tracks if t.get("codec_type") == "video"
                    and not t.get("disposition", {}).get("attached_pic")), None)
    if not picture:
        raise ValueError("Keine Videospur gefunden.")
    duration = float(info["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Unbekannte Laufzeit.")
    width, height = int(picture["width"]), int(picture["height"])
    if min(width, height) <= 0:
        raise ValueError("Ungültige Bildmaße.")
    angle = next((x["rotation"] for x in picture.get("side_data_list", []) if "rotation" in x),
                 picture.get("tags", {}).get("rotate", 0))
    angle = float(angle) % 360
    if angle in (90, 270):
        width, height = height, width
    problems = []
    if angle not in (0, 90, 180, 270):
        problems.append("Unübliche Drehung. Bildlage manuell prüfen.")
    if picture.get("sample_aspect_ratio") not in (None, "1:1", "0:1"):
        problems.append("Nichtquadratische Pixel. Anzeigeformat manuell prüfen.")
    if width * 16 != height * 9:
        problems.append("Raster nach Drehung weicht vom Projektziel 9:16 ab.")
    audio = any(t.get("codec_type") == "audio" for t in tracks)
    if not audio:
        problems.append("Keine Tonspur vorhanden.")
    return {"breite": width, "hoehe": height, "dauer_ms": round(duration * 1000),
            "tonspur": audio}, problems


def probe(video):
    if not video.is_file() or video.suffix.lower() != ".mp4":
        raise ValueError("Lokale MP4-Datei fehlt.")
    process = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                              "-f", "mov", "-show_format", "-show_streams", "-of", "json",
                              str(video.resolve())], capture_output=True, timeout=30)
    if process.returncode:
        raise ValueError("FFprobe konnte die MP4-Datei nicht lesen.")
    return inspect(json.loads(process.stdout))


def fingerprint(file):
    digest = hashlib.sha256()
    with file.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.digest()



def run(pairs, duration=None, limits=None, audio=None):
    seen = {}
    reports = []
    for index, item in enumerate(pairs, 1):
        video, srt = item[:2]
        errors = list(item[2]) if len(item) > 2 else []
        report = {"nr": index, "video": video.name if video else None,
                  "srt": srt.name if srt else None, "befunde": errors}
        if len(item) > 3:
            report["dateien"] = item[3]
        reports.append(report)
        if duration is not None and not video:
            report["dauer_ms"] = duration
        if video:
            try:
                meta, found = probe(video)
                report.update(meta)
                errors.extend(found)
                video_id = fingerprint(video)
                if video_id in seen:
                    errors.append("MP4 ist bytegleich mit Eintrag " + str(seen[video_id]) + ".")
                else:
                    seen[video_id] = index
            except FileNotFoundError as ex:
                errors.append("FFprobe ist nicht im Suchpfad." if ex.filename == "ffprobe" else "Datei fehlt.")
            except ValueError as ex:
                errors.append(str(ex) if type(ex) is ValueError else "Ungültige Videometadaten.")
            except (TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError, OverflowError):
                errors.append("Video oder Metadaten unlesbar. Format prüfen.")
            if audio and report.get("tonspur"):
                try:
                    meta, found = auswertung.levels(video, *audio)
                    report.update(meta)
                    errors.extend(found)
                except FileNotFoundError:
                    errors.append("FFmpeg ist nicht im Suchpfad. Lautheit ungeprüft.")
                except (OSError, subprocess.SubprocessError):
                    errors.append("Lautheitsmessung abgebrochen. Datei oder Zeitlimit prüfen.")
                except ValueError as exc:
                    errors.append(str(exc))
        if srt:
            try:
                if srt.suffix.lower() != ".srt" or not srt.is_file():
                    raise ValueError("Lokale SRT-Datei fehlt.")
                count, found = subtitles(srt.read_text(encoding="utf-8-sig"), report.get("dauer_ms"), limits)
                report["zeitangaben"] = count
                errors.extend(found)
            except UnicodeDecodeError:
                errors.append("Textdatei nicht als UTF-8 lesbar.")
            except ValueError as ex:
                errors.append(str(ex))
            except OSError:
                errors.append("Textdatei nicht lesbar.")
        report["ok"] = not errors
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="Zwei absichtliche Zeitfehler")
    mode.add_argument("--paar", nargs=2, action="append", type=Path, metavar=("MP4", "SRT"))
    mode.add_argument("--srt", type=Path, help="Einzeldatei mit bekannter Laufzeit")
    mode.add_argument("--ordner", type=Path, help="Gleiche Dateistämme paaren")
    parser.add_argument("--rekursiv", action="store_true", help="Unterordner einbeziehen")
    parser.add_argument("--dauer-ms", type=int)
    parser.add_argument("--lesbarkeit", action="store_true", help="Zeilenzahl, Länge und Lesetempo")
    parser.add_argument("--zeichen-s", type=float, default=17)
    parser.add_argument("--zeilenlaenge", type=int, default=36)
    parser.add_argument("--ton", action="store_true", help="Erste Tonspur mit FFmpeg messen")
    parser.add_argument("--lufs", nargs=2, type=float, default=(-19, -12), metavar=("MIN", "MAX"))
    parser.add_argument("--spitze", type=float, default=-1, help="Obergrenze in dBTP")
    parser.add_argument("--bericht", type=Path, help="Neue HTML-Datei zusätzlich zum JSON anlegen")
    args = parser.parse_args()
    if args.rekursiv and not args.ordner:
        parser.error("--rekursiv erfordert --ordner.")
    if args.ton and not (args.paar or args.ordner):
        parser.error("--ton benötigt ein Video.")
    if not (all(map(math.isfinite, [args.zeichen_s, *args.lufs, args.spitze]))
            and args.zeichen_s > 0 and args.zeilenlaenge > 0 and args.lufs[0] < args.lufs[1]):
        parser.error("Grenzwerte prüfen.")
    if args.bericht and args.bericht.suffix.lower() != ".html":
        parser.error("Für den Bericht eine neue .html-Datei wählen.")
    if not args.srt and args.dauer_ms is not None:
        parser.error("--dauer-ms nur im SRT-Modus verwenden.")
    if args.demo:
        args.srt = Path(__file__).resolve().parents[1] / "assets/probe.srt"
        args.dauer_ms = 5000
    if args.srt and (not args.dauer_ms or args.dauer_ms <= 0):
        parser.error("--srt erfordert eine positive Laufzeit --dauer-ms.")
    limits = (args.zeichen_s, args.zeilenlaenge) if args.lesbarkeit or args.ordner else None
    audio = (*args.lufs, args.spitze) if args.ton else None
    checks = ["SRT-Zeiten"]
    if not args.srt:
        checks.append("MP4 · 9:16 · Tonspur · Kopien")
    if limits:
        checks.append(f"{limits[0]:g} Zeichen/s · 2 Zeilen à {limits[1]} Zeichen")
    if audio:
        checks.append(f"Ton {audio[0]:g} bis {audio[1]:g} LUFS · maximal {audio[2]:g} dBTP")
    try:
        pairs = (auswertung.scan(args.ordner, args.rekursiv) if args.ordner else
                 (args.paar or [(None, args.srt)]))
        result = run(pairs, args.dauer_ms, limits, audio)
        if args.bericht:
            with args.bericht.open("x", encoding="utf-8") as file:
                file.write(auswertung.page(result, " / ".join(checks)))
    except FileExistsError:
        parser.error("Bericht existiert bereits. Neuen Namen wählen.")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return int(any(not item["ok"] for item in result))


if __name__ == "__main__":
    sys.exit(main())
