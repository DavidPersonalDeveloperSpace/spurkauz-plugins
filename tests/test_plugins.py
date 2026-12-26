"""Lokale Prüffälle, keine externen Dienste und keine Mediendateien notwendig."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
def skill(name):
    return ROOT / "plugins" / name / "skills" / name

sys.path[:0] = [str(skill(name) / "scripts") for name in ("fallprobe", "schnittkontrolle")]
import fallprobe
import pruefen


class Mystery(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((fallprobe.ASSETS / "nachtfahrt.json").read_text(encoding="utf-8"))

    def test_from_plain_clues(self):
        # Gegenprobe ohne Vorgabe der zulässigen Mengen.
        rows = self.data["zeilen"]
        expected = set()
        for key, (time, weight, color, receipt) in rows.items():
            tests = [int(time[-2:]) > 17 - 3, int(weight.split()[0]) == 16 + 2 * 2.5,
                     color in ("Rot", "Weiß"), int(receipt[0]) == 2 * int(receipt[1])]
            for i, cond in enumerate(tests):
                self.assertEqual(cond, rows[key][i] in self.data["spuren"][i]["erlaubt"])
            if all(tests):
                expected.add(key)
        result = fallprobe.analyse(self.data)
        self.assertEqual({result["eindeutig"]}, expected)
        self.assertEqual([len(x) for x in result["ohne_einzelne_spur"]], [2] * 4)

    def test_ambiguous(self):
        self.data["zeilen"]["X"] = self.data["zeilen"]["F"]
        with self.assertRaisesRegex(ValueError, "Mehrdeutig"):
            fallprobe.analyse(self.data)

    def test_impossible(self):
        self.data["spuren"][1]["erlaubt"] = ["17 kg"]
        with self.assertRaisesRegex(ValueError, "Widerspruch"):
            fallprobe.analyse(self.data)

    def test_bad_key(self):
        self.data["loesung"] = "D"
        with self.assertRaisesRegex(ValueError, "Lösungsschlüssel"):
            fallprobe.analyse(self.data)

    def test_redundant(self):
        self.data["spuren"].append(self.data["spuren"][0])
        with self.assertRaisesRegex(ValueError, "entbehrliche"):
            fallprobe.analyse(self.data)

    def test_unknown_value(self):
        self.data["spuren"][0]["erlaubt"].append("08:50")
        with self.assertRaisesRegex(ValueError, "unbekannte"):
            fallprobe.analyse(self.data)

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, "Doppelter"):
            json.loads('{"A":1,"A":2}', object_pairs_hook=fallprobe.no_duplicates)

    def test_game_is_current(self):
        self.assertEqual(fallprobe.render(self.data), (ROOT / "docs" / "elf-sekunden.html").read_text(encoding="utf-8"))

    def test_text_safety(self):
        self.data["titel"] = "</script><p>Text</p>"
        doc = fallprobe.render(self.data)
        self.assertNotIn(self.data["titel"], doc)
        self.assertIn(r"\u003c/script\u003e", doc)


class Video(unittest.TestCase):
    def test_example(self):
        path = skill("schnittkontrolle") / "assets/probe.srt"
        result = pruefen.run([(None, path)], 5000)[0]
        self.assertEqual(result["zeitangaben"], 3)
        self.assertEqual(len(result["befunde"]), 2)
        self.assertIn("Überlappung", result["befunde"][0])
        self.assertIn("600 ms", result["befunde"][1])

    def test_valid(self):
        s = "\ufeff1\r\n00:00:00,000 --> 00:00:01,000\r\nÖl\r\n\r\n2\r\n00:00:01,000 --> 00:00:02,000\r\nEnde"
        self.assertEqual(pruefen.subtitles(s, 2000), (2, []))

    def test_subtitles_require_text_after_formatting(self):
        header = "1\n00:00:00,000 --> 00:00:01,000\n"
        for limits in (None, (17, 36)):
            for body in ("", "<i></i>", "<B> </B>", '<font color="red"><u> </u></font>'):
                with self.subTest(body=body, limits=limits):
                    self.assertEqual(pruefen.subtitles(header + body, 1000, limits),
                                     (1, ["Block 1 – Text fehlt."]))
            for body in ("<i>Hallo</i>", "2 < 3", "<b></b>\nHallo"):
                with self.subTest(body=body, limits=limits):
                    self.assertEqual(pruefen.subtitles(header + body, 1000, limits), (1, []))

    def test_malformed(self):
        for s in ["", "1\n00:00:00,000 --> 00:00:01,000", "1\n00:61:00,000 --> 00:62:00,000\nText",
                  "1\n00:00:01,000 --> 00:00:01,000\nX",
                  "1\n00:00:00,010 --> 00:00:00,900\nX\n2\n00:00:00,900 --> 00:00:01,000\nY"]:
            with self.subTest(s=s):
                self.assertTrue(pruefen.subtitles(s, 1000)[1])

    def test_rotation(self):
        video = {"codec_type": "video", "width": 1920, "height": 1080,
                 "side_data_list": [{"rotation": -90}]}
        result, errors = pruefen.inspect({"format": {"duration":"1.0"},
                                         "streams":[video, {"codec_type":"audio"}]})
        self.assertEqual(errors, [])
        self.assertEqual(result["breite"], 1080)

    def test_no_sound_and_wrong_ratio(self):
        _, errors = pruefen.inspect({"format": {"duration":1},
                                    "streams":[{"codec_type":"video","width":900,"height":700}]})
        self.assertEqual(len(errors), 2)

    def test_duplicate_across_two_names(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(pruefen, "probe", return_value=({"dauer_ms":1000}, [])):
            a, b, sub = [Path(folder) / x for x in ("a.mp4", "b.mp4", "s.srt")]
            for file in (a, b):
                file.write_bytes(b"identical sample")
            sub.write_text("1\n00:00:00,000 --> 00:00:01,000\nTest", encoding="utf-8")
            one, two = pruefen.run([(a, sub), (b, sub)])
            self.assertTrue(one["ok"])
            self.assertFalse(two["ok"])
            self.assertIn("bytegleich", two["befunde"][0])

    def test_failed_probe(self):
        with patch.object(pruefen, "probe", side_effect=ValueError("Fehler")):
            self.assertFalse(pruefen.run([(Path("x.mp4"), Path("y.srt"))])[0]["ok"])


class Package(unittest.TestCase):
    def test_catalogue(self):
        catalogue = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(len(catalogue["plugins"]), 3)
        for entry in catalogue["plugins"]:
            name = entry["name"]
            path = ROOT / entry["source"]["path"]
            self.assertEqual(json.loads((path / "plugin.json").read_text(encoding="utf-8"))["name"], name)
            self.assertTrue((skill(name) / "SKILL.md").is_file())
            self.assertTrue((skill(name) / "agents/openai.yaml").is_file())


if __name__ == "__main__":
    unittest.main()
