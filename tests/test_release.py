"""Smoke tests for package integrity and local entry points."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import release


def command(name, script, *args):
    path = ROOT / "plugins" / name / "skills" / name / "scripts" / script
    return subprocess.run([sys.executable, "-B", str(path), *args], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8")


class PublicFiles(unittest.TestCase):
    def test_allowed_paths_and_references(self):
        for name in release.allowed():
            file = ROOT / name
            self.assertTrue(file.is_file() and not file.is_symlink(), name)
            if name.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                    if link.startswith(("https://", "#")):
                        continue
                    target = (file.parent / link.split("#")[0]).resolve()
                    self.assertIn(target.relative_to(ROOT).as_posix(), release.allowed())

    def test_brand_and_versions(self):
        cat = json.loads((ROOT / release.CATALOG).read_text(encoding="utf-8"))
        self.assertEqual(cat["name"], "spurkauz")
        self.assertEqual(set(release.EXTRAS), {p["name"] for p in cat["plugins"]})
        for item in cat["plugins"]:
            p = ROOT / item["source"]["path"]
            config = json.loads((p / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual((p / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
            self.assertEqual((p / "HINWEISE.md").read_bytes(), (ROOT / "HINWEISE.md").read_bytes())
            self.assertIn(config["version"], (ROOT / "docs/index.html").read_text(encoding="utf-8"))
            icon = config["extensions"]["com.openai"]["interface"]["logo"]
            self.assertTrue((p / icon).is_file())
            self.assertEqual((p / icon).read_bytes(),
                             (p / "skills" / item["name"] / "assets/icon.png").read_bytes())

    def test_demo_return_code(self):
        p = command("schnittkontrolle", "pruefen.py", "--demo")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(len(json.loads(p.stdout)[0]["befunde"]), 2)

    def test_invalid_args(self):
        p = command("schnittkontrolle", "pruefen.py", "--demo", "--dauer-ms", "23")
        self.assertEqual(p.returncode, 2)

    def test_spoiler_free_export_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "Probe neu.html"
            args = ["fallprobe", "fallprobe.py", "--ohne-spoiler", "--html", str(target)]
            p = command(*args)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertNotIn("eindeutig", p.stdout)
            self.assertEqual(target.read_text(encoding="utf-8"), (ROOT / "docs/elf-sekunden.html").read_text(encoding="utf-8"))
            target.write_bytes(b"keep")
            self.assertEqual(command(*args).returncode, 1)
            self.assertEqual(target.read_bytes(), b"keep")

    def test_malformed_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "probe.json"
            path.write_bytes(b'{"titel":"A","titel":"B"}')
            p = command("fallprobe", "fallprobe.py", str(path))
            self.assertEqual(p.returncode, 1)
            self.assertIn("Doppelter", p.stderr)

    def test_no_external_runtime_dependencies(self):
        for name in ("docs/elf-sekunden.html", "docs/index.html"):
            page = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotRegex(page, r'(?:src|action)="(?:http|//)')
            for link in re.findall(r'(?:src|href)="(assets/[^"]+)"', page):
                self.assertTrue((ROOT / "docs" / link).is_file(), link)


if __name__ == "__main__":
    unittest.main()
