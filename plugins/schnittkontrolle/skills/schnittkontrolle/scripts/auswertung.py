"""Optionale Zusatzprüfungen. Keine Änderungen an der Eingabe."""
from collections import defaultdict
from html import escape
import json
import math
from pathlib import Path
import re
import subprocess
import unicodedata


def scan(folder, recursive):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("Gültigen Ordner ohne symbolischen Link auswählen.")
    pairs = defaultdict(lambda: {".mp4": [], ".srt": []})

    def walk(directory):
        for path in sorted(directory.iterdir(), key=lambda p: p.name):
            if path.name.startswith(".") or path.is_symlink():
                continue
            if recursive and path.is_dir():
                walk(path)
            ext = path.suffix.casefold()
            if ext in (".mp4", ".srt") and path.is_file():
                relative = path.parent.relative_to(folder)
                stem = unicodedata.normalize("NFC", path.stem).casefold()
                pairs[(relative, stem)][ext].append(path)

    walk(folder)
    if not pairs:
        raise ValueError("Keine MP4- oder SRT-Dateien gefunden.")
    for files in pairs.values():
        video, sub = files[".mp4"], files[".srt"]
        why = []
        if len(video) > 1 or len(sub) > 1:
            why.append("Mehrdeutige Zuordnung. Dateien eindeutig benennen oder --paar verwenden.")
        if not video:
            why.append("Zugehöriges Video fehlt.")
        if not sub:
            why.append("Zugehörige SRT fehlt.")
        yield (video[0] if len(video) == 1 else None, sub[0] if len(sub) == 1 else None,
               why, [str(f.relative_to(folder)) for f in video + sub])


def visible_text(line):
    return re.sub(r"</?(?:i|b|u|font)(?:\s+[^>]*)?>", "", line, flags=re.I).strip()


def readability(lines, duration, cps, length):
    clean = [visible_text(x) for x in lines]
    clean = [unicodedata.normalize("NFC", line) for line in clean if line]
    if not clean:
        return []
    size = max(map(len, clean))
    issues = []
    if len(clean) > 2:
        issues.append(f"{len(clean)} Zeilen. Auf zwei Zeilen kürzen oder teilen.")
    if size > length:
        issues.append(f"Längste Zeile hat {size} Zeichen. Ziel höchstens {length}.")
    if duration > 0:
        speed = len(" ".join(clean)) * 1000 / duration
        if speed > cps:
            issues.append(f"{speed:.1f} Zeichen/s. Text kürzen oder länger zeigen (Ziel {cps:g}).".replace(".", ",", 1))
    return issues


def levels(path, quiet, loud, peak):
    """Erster Audiostream, integrierte Lautheit und True Peak vor der Normalisierung."""
    args = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-loglevel", "info",
            "-protocol_whitelist", "file", "-f", "mov", "-i", str(path.resolve()),
            "-map", "0:a:0", "-vn", "-sn", "-dn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    result = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=180)
    report = result.stderr.decode("utf-8", "replace")
    matches = re.findall(r'\{\s*"input_i".*?\}', report, re.S)
    if result.returncode or not matches:
        raise ValueError("Lautheitsmessung fehlgeschlagen. Audiospur in FFmpeg prüfen.")
    try:
        data = json.loads(matches[-1])
        integrated, tp = float(data["input_i"]), float(data["input_tp"])
        if any(math.isnan(num) or num == math.inf for num in (integrated, tp)):
            raise ValueError()
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("Lautheitsdaten fehlen oder sind ungültig.") from exc
    issues = []
    if tp == -math.inf:
        issues.append("Kein messbares Tonsignal. Stummschaltung oder Export prüfen.")
    elif integrated == -math.inf:
        issues.append("Lautheit nicht messbar. Dauer und Pegel prüfen.")
    elif not quiet <= integrated <= loud:
        issues.append(f"{integrated:g} LUFS außerhalb des Ziels {quiet:g} bis {loud:g} LUFS.")
    if tp > peak:
        issues.append(f"Spitzenpegel {tp:g} dBTP über dem Ziel von {peak:g} dBTP.")
    return {"lufs": integrated if math.isfinite(integrated) else None,
            "dbtp": tp if math.isfinite(tp) else None}, issues


def page(rows, checks):
    content = []
    for row in rows:
        meta = []
        name = " · ".join(row.get("dateien", [])) or " · ".join(filter(None, (row["video"], row["srt"])))
        title = "Ohne Befund" if row["ok"] else "Prüfen"
        if "breite" in row:
            meta.extend([f'{row["breite"]} × {row["hoehe"]}', "Tonspur" if row["tonspur"] else "Ohne Tonspur"])
        if "dauer_ms" in row:
            meta.append(f'{row["dauer_ms"]/1000:g} s')
        if "zeitangaben" in row:
            meta.append(f'{row["zeitangaben"]} Zeitblöcke')
        if "lufs" in row:
            for key, unit in (("lufs", "LUFS"), ("dbtp", "dBTP")):
                meta.append(("–" if row[key] is None else str(row[key])) + " " + unit)
        errors = "".join("<li>" + escape(issue) + "</li>" for issue in row["befunde"])
        content.append('<article class="{}"><span>{}</span><small>EXPORT {:02}</small><h2>{}</h2><p>{}</p>{}</article>'.format(
            "pass" if row["ok"] else "warn", title, row["nr"], escape(name), " · ".join(meta),
            "<ul>" + errors + "</ul>" if errors else ""))
    count = sum(not r["ok"] for r in rows)
    head = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';base-uri 'none'">
<title>Schnittkontrolle · Spurkauz</title><style>
*{box-sizing:border-box}body{margin:0 auto;width:min(92%,920px);font:16px/1.5 system-ui,sans-serif;background:#faf9f1;color:#142438;padding:40px 0}
header{background:#142438;color:white;padding:clamp(20px,4vw,48px);border-radius:16px;margin-bottom:20px}strong,small{font:700 13px monospace;letter-spacing:1.6px}
strong{color:#ffbc43}h1{font-size:clamp(30px,5vw,58px);letter-spacing:-.05em;line-height:1.1;margin:20px 0}
h2{font-size:21px;letter-spacing:-.03em;margin:12px 0 0;overflow-wrap:anywhere}p{color:#4b596a;margin:5px 0 12px}
article{background:white;border:1px solid #d5dad9;border-left:6px solid #337966;border-radius:10px;padding:21px 24px 12px;margin:17px 0;break-inside:avoid}
span{float:right;color:#19614f;font-weight:650;font-size:14px}.warn{border-left-color:#ac442c}.warn span{color:#9e371e}
ul{padding-left:21px}li{margin:6px 0}input:checked~.pass{display:none}label{cursor:pointer}input{width:18px;height:18px;vertical-align:middle}
@media print{body{padding:0}header,strong{color:black;background:white}header{padding:0}label,input{display:none}input:checked~.pass{display:block}}
</style></head><body><header><strong>SPURKAUZ &nbsp; / &nbsp; SCHNITTKONTROLLE</strong>"""
    return (head + f"<h1>{count} von {len(rows)} prüfen</h1>" + escape(checks)
            + '</header><input type="checkbox" id="filter"> <label for="filter">Nur Einträge mit Befund</label>'
            + "".join(content) + "<p>Ein technischer Befund ist eine Einladung zur Sichtung. Sprache, Synchronität, "
            + "Ausschnitt und Nutzungsrechte gesondert prüfen. Der Druck enthält alle Einträge.</p></body></html>\n")
