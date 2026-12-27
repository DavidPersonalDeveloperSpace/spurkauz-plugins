"""Run the portable subtitle checker in a clean, independent project."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "integrations/srt"
GOOD = (SRC / "examples/good.srt").read_bytes()
BAD = (SRC / "examples/overlap.srt").read_bytes()


class SrtIntegration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve()
        shutil.copytree(SRC / "tools", self.repo / "tools")
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)

    def check_run(self, expected, *args, cwd=None):
        p = subprocess.run([sys.executable, "-I", "-B", str(self.repo / "tools/spurkauz/check.py"), *args],
                           capture_output=True, text=True, cwd=cwd or self.repo)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def track(self, filename, data):
        path = self.repo / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        subprocess.run(["git", "add", "--", filename], cwd=self.repo, check=True)
        return path

    def test_examples(self):
        self.check_run(0, SRC / "examples/good.srt")
        self.assertIn("Block 2", self.check_run(1, SRC / "examples/overlap.srt"))
        self.assertEqual(BAD.replace(b"01,800", b"02,000"), GOOD)

    def test_no_files(self):
        self.assertIn("Nothing was checked", self.check_run(2))

    def test_track_working_copy(self):
        path = self.track("sub dir/Straße.SRT", GOOD)
        (self.repo / "untracked.srt").write_bytes(BAD)
        self.assertIn("parsed cues: 2", self.check_run(0))
        self.assertEqual(path.read_bytes(), GOOD)
        path.write_text("1\n00:00:00,000 --> 00:00:01,000\n<i></i>")
        self.assertIn("Text fehlt", self.check_run(1))

    def test_subdirectory(self):
        self.track("bad.srt", BAD)
        path = self.track("nested/demo.srt", GOOD)
        self.assertIn("Files: 1", self.check_run(0, cwd=path.parent))
        self.assertIn("Files: 2", self.check_run(1))

    def test_reading_is_optional_and_private(self):
        self.track("demo.srt", b"1\n00:00:00,000 --> 00:00:01,000\nprivate phrase private phrase private phrase")
        self.check_run(0)
        log = self.check_run(1, "--reading")
        self.assertIn("Zeichen/s", log)
        self.assertNotIn("private phrase", log)

    def test_invalid_input_takes_priority(self):
        self.track("overlap.srt", BAD)
        for data in (b"\xff", b"\0", b"x" * 100001):
            self.track("bad.srt", data)
            self.assertIn("flagged files: 1, input errors: 1", self.check_run(2))

    def test_link_and_linked_directory(self):
        path = self.track("dir/good.srt", GOOD)
        (self.repo / "other.srt").symlink_to(path)
        (self.repo / "shortcut").symlink_to(path.parent, target_is_directory=True)
        self.check_run(2, "other.srt")
        self.check_run(2, "shortcut/good.srt")

    def test_bom_and_crlf(self):
        self.track("bom.srt", b"\xef\xbb\xbf" + GOOD.replace(b"\n", b"\r\n"))
        self.check_run(0)

    def test_deleted_or_non_srt(self):
        path = self.track("a.srt", GOOD)
        path.rename(self.repo / "a.txt")
        self.check_run(2)
        self.check_run(2, "a.txt")

    def test_upstream(self):
        vendor = SRC / "tools/spurkauz/vendor"
        scripts = ROOT / "plugins/schnittkontrolle/skills/schnittkontrolle/scripts"
        for name in ("pruefen.py", "auswertung.py"):
            self.assertEqual((vendor / name).read_bytes(), (scripts / name).read_bytes())
        self.assertEqual((vendor / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())


if __name__ == "__main__":
    unittest.main()
