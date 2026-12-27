"""Build the three standalone catalogues and a source ZIP. Never uploads files."""
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
CATALOG = ".agents/plugins/marketplace.json"
EXTRAS = {
    "fallprobe": {"skills/fallprobe/assets/nachtfahrt.json", "skills/fallprobe/assets/spiel.html.in",
                  "skills/fallprobe/scripts/fallprobe.py", "skills/fallprobe/scripts/regeln.py",
                  "skills/fallprobe/assets/faehre.json", "skills/fallprobe/assets/schliessfach.json",
                  "skills/fallprobe/assets/labor.html.in"},
    "pruefgespraech": {"Start-im-Chat.txt", "skills/pruefgespraech/references/atelier.md",
                       "skills/pruefgespraech/scripts/lernplan.py", "skills/pruefgespraech/assets/atelier.json",
                       "skills/pruefgespraech/assets/plan.js", "skills/pruefgespraech/assets/raum.js",
                       "skills/pruefgespraech/assets/raum.html.in"},
    "schnittkontrolle": {"skills/schnittkontrolle/assets/probe.srt",
                          "skills/schnittkontrolle/scripts/pruefen.py",
                          "skills/schnittkontrolle/scripts/auswertung.py"},
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def allowed():
    files = {CATALOG, "README.md", "README.en.md", "CONTRIBUTING.md", "CHANGELOG.md", "HINWEISE.md",
             "LICENSE", "SECURITY.md", ".gitattributes", ".gitignore", ".github/ISSUE_TEMPLATE/fehler.md",
             ".github/ISSUE_TEMPLATE/rueckmeldung.md", ".github/pull_request_template.md",
             ".github/workflows/checks.yml", "docs/.nojekyll",
             "docs/index.html", "docs/start.html", "docs/elf-sekunden.html", "tests/test_plugins.py", "tests/test_release.py",
             "tests/browser.test.cjs", "tests/test_erweiterungen.py", "tools/release.py", "tools/pages.py",
             "docs/faehre.html", "docs/schliessfach.html", "docs/bericht.html", "docs/lernraum.html"}
    files.add("tests/test_integration.py")
    for item in ("README.md", "subtitle-check.yml", "examples/good.srt", "examples/overlap.srt",
                 "tools/spurkauz/check.py", "tools/spurkauz/vendor/LICENSE",
                 "tools/spurkauz/vendor/pruefen.py", "tools/spurkauz/vendor/auswertung.py"):
        files.add("integrations/srt/" + item)
    for asset in ("banner.png", "kauz.svg", "studio.css", "studio.js"):
        files.add("docs/assets/" + asset)
    files.add("docs/assets/spurkauz-social.png")
    for route in ("srt", "fallprobe", "pruefgespraech"):
        files.add("docs/" + route + "/index.html")
    for name in EXTRAS:
        files.add("docs/assets/" + name + "-social.png")
        files.add("docs/assets/" + name + ".svg")
        common = {"plugin.json", "README.md", "LICENSE", "HINWEISE.md", "assets/banner.png",
                  "assets/icon.png", "skills/" + name + "/SKILL.md",
                  "skills/" + name + "/agents/openai.yaml", "skills/" + name + "/assets/icon.png"}
        files.update("plugins/" + name + "/" + item for item in common | EXTRAS[name])
    return files


def archive(label, files):
    destination = OUT / (label + ".zip")
    with ZipFile(destination, "w") as out:
        for path, data in sorted(files.items()):
            item = ZipInfo(label + "/" + path, (2026, 12, 25, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            out.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(destination) as check:
        if check.testzip() is not None:
            raise ValueError("Defektes Archiv " + label)
    return hashlib.sha256(destination.read_bytes()).hexdigest() + "  " + destination.name


def build():
    if git("status", "--porcelain", "--untracked-files=no").strip():
        raise SystemExit("Vor dem Paketbau Änderungen prüfen und committen.")
    commit = git("rev-parse", "HEAD").decode().strip()
    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != ROOT:
        raise SystemExit("Eigenständige Git-Arbeitskopie erforderlich.")
    paths = set(git("ls-tree", "-r", "--name-only", commit).decode().splitlines())
    if paths != allowed():
        raise SystemExit("Paketliste und Commit unterscheiden sich. Prüfe " + repr(sorted(paths ^ allowed())))
    data = {key: git("show", commit + ":" + key) for key in sorted(paths)}
    catalogue = json.loads(data[CATALOG])
    versions = {json.loads(data["plugins/"+name+"/plugin.json"])["version"] for name in EXTRAS}
    if len(versions) != 1:
        raise SystemExit("Abweichende Versionsnummern.")
    version = versions.pop()
    OUT.mkdir(exist_ok=True)
    records = [archive("spurkauz-plugins-" + version, data)]
    for item in catalogue["plugins"]:
        key = item["name"]
        name = "spurkauz-" + key
        subset = {p: b for p, b in data.items() if p.startswith("plugins/" + key + "/")
                  or p in ("LICENSE", "HINWEISE.md")}
        local = {"name": name, "plugins": [item],
                 "interface": {"displayName": "Spurkauz · " + key}}
        subset[CATALOG] = (json.dumps(local, ensure_ascii=False, indent=2)+"\n").encode()
        extra = ""
        if key == "fallprobe":
            subset["elf-sekunden.html"] = data["docs/elf-sekunden.html"]
            for demo in ("faehre.html", "schliessfach.html"):
                subset[demo] = data["docs/" + demo]
            extra = "Drei Offline-Fälle von leicht bis schwer. Starte mit elf-sekunden.html, faehre.html oder schliessfach.html.\n"
        elif key == "pruefgespraech":
            subset["lernraum.html"] = data["docs/lernraum.html"]
            extra = "Öffne lernraum.html im Browser. Die Textversion liegt in plugins/pruefgespraech/Start-im-Chat.txt.\n"
        elif key == "schnittkontrolle":
            subset["bericht.html"] = data["docs/bericht.html"]
            extra = "Öffne bericht.html für eine Musterprüfung.\n"
        subset["README.md"] = (
            f"# Spurkauz · {key} {version}\n\n{extra}\n"
            f"[Anleitung und Beispiele](plugins/{key}/README.md) · [Nutzung](HINWEISE.md)\n\n"
            "Für Codex im entpackten Hauptordner neben dieser README ausführen. "
            "Diese Befehle fügen den lokalen Katalog und das Plugin hinzu. "
            "Behalte den Ordner. Wenn du bereits das Gesamtpaket nutzt, brauchst du diesen Einzelkatalog nicht.\n\n"
            f"\x60\x60\x60sh\ncodex plugin marketplace add .\ncodex plugin add {key}@{name}\n\x60\x60\x60\n"
        ).encode()
        records.append(archive(name + "-" + version, subset))
    (OUT / "SHA256SUMS").write_bytes(("\n".join(sorted(records)) + "\n").encode())
    print("Commit", commit)
    print("\n".join(records))


if __name__ == "__main__":
    build()
