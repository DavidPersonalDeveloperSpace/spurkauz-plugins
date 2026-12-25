"""Regressionsfälle für die lokal ausführbaren Funktionen."""
from datetime import date
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pages
import auswertung
import fallprobe
import pruefen
import regeln
sys.path.insert(0, str(pages.folder("pruefgespraech") / "scripts"))
import lernplan


def example(stem):
    return json.loads((fallprobe.ASSETS / (stem + ".json")).read_text(encoding="utf-8"))


def execute(module, *args):
    return subprocess.run([sys.executable, "-B", module.__file__, *args], capture_output=True,
                          encoding="utf-8", cwd=ROOT, timeout=30)


class Logic(unittest.TestCase):
    def test_examples_are_not_shortcuts(self):
        for name, count in (("nachtfahrt", 8), ("faehre", 120), ("schliessfach", 720)):
            d = example(name)
            r = fallprobe.analyse(d)
            self.assertNotIn("warnung", r)
            self.assertEqual(r["suchraum"], count)
            self.assertTrue(all(len(group) > 1 for group in r["ohne_einzelne_spur"]))

    def test_order_from_witnesses(self):
        data = example("faehre")
        result = []
        for term in permutations("ABCDE"):
            # A Schranke, B Motor, C Münze, D Leine, E Sirene.
            a, b, c, d, e = (term.index(letter) for letter in "ABCDE")
            if c < a and c < e and abs(a-d) >= 2 and b == e+1 and abs(b-d) == 1:
                result.append("".join(term))
        self.assertEqual(result, [fallprobe.analyse(data)["eindeutig"]])

    def test_code_from_receipts(self):
        matches = []
        for a, b, c in permutations("0123456789", 3):
            digits = set((a, b, c))
            if digits & set("10693") or a != "5":
                continue
            if len(digits & set("842")) != 2 or (b == "4") + (c == "2") != 1:
                continue
            if len(digits & set("874")) == 1 and b != "7" and c != "4":
                matches.append(a+b+c)
        self.assertEqual(matches, [fallprobe.analyse(example("schliessfach"))["eindeutig"]])

    def test_four_positions_including_initial_zero(self):
        pop = regeln.population({"art": "code", "stellen": 4})
        self.assertEqual(len(pop), 5040)
        self.assertIn("0123", pop)
        self.assertNotIn("0122", pop)

    def test_order_constraints_are_validated(self):
        for k, v in (("regel", "zufall"), ("b", "C"), ("a", "Z")):
            d = example("faehre")
            d["spuren"][0][k] = v
            with self.assertRaises(ValueError):
                fallprobe.analyse(d)

    def test_invalid_receipts(self):
        for k, v in (("versuch", "001"), ("treffer", True), ("treffer", 4), ("versetzt", -1)):
            data = example("schliessfach")
            data["spuren"][0][k] = v
            with self.assertRaises(ValueError):
                fallprobe.analyse(data)

    def test_wrong_key_and_ambiguous(self):
        for name in ("schliessfach", "faehre"):
            d = example(name)
            d["loesung"] = "xyz"
            with self.assertRaisesRegex(ValueError, "Lösungsschlüssel"):
                fallprobe.analyse(d)
            d["spuren"].pop()
            with self.assertRaisesRegex(ValueError, "Mehrdeutig"):
                fallprobe.analyse(d)

    def test_strict_refuses_frequency_shortcut(self):
        d = example("nachtfahrt")
        good = d["zeilen"][d["loesung"]]
        d["zeilen"] = {"Z": good}
        d["loesung"] = "Z"
        for i, bad in enumerate(["21:11", "17 kg", "Blau", "26"]):
            d["zeilen"][str(i)] = good[:i] + [bad] + good[i+1:]
            d["spuren"][i]["erlaubt"] = [good[i]]
        self.assertIn("warnung", fallprobe.analyse(d))
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "probe.json"
            target = Path(t) / "test.html"
            p.write_text(json.dumps(d), encoding="utf-8")
            self.assertEqual(execute(fallprobe, p, "--streng", "--html", target).returncode, 1)
            self.assertFalse(target.exists())

    def test_tied_frequency_is_not_a_unique_shortcut(self):
        self.assertFalse(regeln.shortcut({"A": ["1","2"], "B": ["1","3"]}, "A"))

    def test_generated_pages_are_current(self):
        self.assertEqual(len(list(pages.pages())), 5)
        for name, src in pages.pages():
            self.assertEqual(src, (ROOT / "docs" / (name+".html")).read_text(encoding="utf-8"))
            self.assertNotIn("@@", src)

    def test_untrusted_case_title(self):
        d = example("faehre")
        d["titel"] = "A</script><img src=x>"
        self.assertNotIn(d["titel"], fallprobe.render(d))


class Media(unittest.TestCase):
    def test_readability_boundaries(self):
        self.assertEqual(auswertung.readability(["<i>12345678</i>", "01234567"], 1000, 17, 8), [])
        self.assertEqual(auswertung.readability(["a\u0308"], 1000, 1, 1), [])
        self.assertEqual(len(auswertung.readability(["zu lang", "x", "z"], 250, 17, 6)), 3)

    def test_times_and_readability_combined(self):
        s = "1\n00:00:00,000 --> 00:00:00,250\nEin langer Satz."
        self.assertEqual(len(pruefen.subtitles(s, 100, (17,36))[1]), 2)
        self.assertEqual(len(pruefen.subtitles(s, None, (17,36))[1]), 1)

    def test_pairing_in_separate_folders(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            for root in (d, d / "b"):
                root.mkdir(exist_ok=True)
                for name in ("TEST.Mp4","test.srt",".temp.srt"):
                    (root / name).touch()
            self.assertEqual(len(list(auswertung.scan(d, False))), 1)
            found = list(auswertung.scan(d, True))
            self.assertEqual(len(found), 2)
            self.assertTrue(all(x.parent == y.parent and not problems for x,y,problems,_ in found))

    def test_orphans_and_empty_folder(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            with self.assertRaises(ValueError):
                list(auswertung.scan(d, True))
            (d/"a.srt").touch()
            (d/"b.mp4").touch()
            self.assertTrue(all(x[2] for x in auswertung.scan(d, True)))

    def test_link_does_not_expand_scan(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d/"a.srt").touch()
            try:
                (d/"loop").symlink_to(d, target_is_directory=True)
            except OSError:
                self.skipTest("No symlink support")
            self.assertEqual(len(list(auswertung.scan(d, True))), 1)

    def test_measurement_silence_quiet_and_hot(self):
        for loudness, peak, count in [("-inf","-inf",1), ("-28","-7",1), ("-14","-1",0), ("-9","0",2)]:
            reply = {"input_i": loudness, "input_tp": peak}
            mock = subprocess.CompletedProcess([],0,stderr=("Info\n"+json.dumps(reply)).encode())
            with patch.object(auswertung.subprocess, "run", return_value=mock):
                levels, issues = auswertung.levels(Path("Demo.mp4"), -19, -12, -1)
            self.assertEqual(len(issues),count)
            json.dumps(levels,allow_nan=False)

    def test_invalid_meter_and_missing_audio_tool(self):
        with patch.object(auswertung.subprocess, "run", return_value=subprocess.CompletedProcess([],0,stderr=b"")):
            with self.assertRaises(ValueError):
                auswertung.levels(Path("A.mp4"),-19,-12,-1)
        with patch.object(pruefen,"probe",return_value=({"tonspur":True},[])), \
             patch.object(pruefen,"fingerprint",return_value=b"x"), \
             patch.object(auswertung,"levels",side_effect=FileNotFoundError()):
            r = pruefen.run([(Path("x.mp4"),None)], audio=(-19,-12,-1))
            self.assertIn("FFmpeg", r[0]["befunde"][0])

    def test_srt_still_checked_if_video_missing(self):
        p = pages.folder("schnittkontrolle")/"assets/probe.srt"
        r = pruefen.run([(Path("missing.mp4"),p)])[0]
        self.assertEqual(r["zeitangaben"],3)
        self.assertEqual(len(r["befunde"]),2)

    def test_html_report_escapes_titles(self):
        page = auswertung.page([{"nr":1, "srt":"<img>.srt", "video":None, "ok":False,
                                 "befunde":["</li><script>1</script>"]}], "Ziele")
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;img&gt;", page)

    def test_html_no_override(self):
        with tempfile.TemporaryDirectory() as t:
            report = Path(t)/"Test.html"
            self.assertEqual(execute(pruefen,"--demo","--bericht",report).returncode,1)
            self.assertIn("600 ms",report.read_text(encoding="utf-8"))
            report.write_bytes(b"keep")
            self.assertEqual(execute(pruefen,"--demo","--bericht",report).returncode,2)
            self.assertEqual(report.read_bytes(),b"keep")

    def test_configuration_errors(self):
        for args in [["--demo","--ton"], ["--demo","--zeichen-s","nan"],["--demo","--rekursiv"],
                     ["--demo","--lufs","-5","-21"]]:
            self.assertEqual(execute(pruefen,*args).returncode,2)


class Learning(unittest.TestCase):
    def setUp(self):
        cards = json.loads((pages.folder("pruefgespraech")/"assets/atelier.json").read_text(encoding="utf-8"))
        self.d = {"version":1,"karten":cards,"verlauf":[]}
        self.day = date(2026,1,1)

    def study(self, score, when="2026-01-01", index=0):
        self.d["verlauf"].append({"id":self.d["karten"][index]["id"],"stand":score,"tag":when})

    def test_due_dates(self):
        for k in range(4):
            self.study(k,index=k)
        dates = {x["id"]:x["faellig"] for x in lernplan.schedule(self.d,self.day)}
        self.assertEqual(list(map(dates.get, ("atelier-1","atelier-2","atelier-3","atelier-4"))),
                         ["2026-01-02","2026-01-02","2026-01-03","2026-01-04"])

    def test_repeat_and_lapse(self):
        self.d["karten"] = self.d["karten"][:1]
        self.study(3)
        self.study(3)
        self.assertEqual(lernplan.schedule(self.d,self.day)[0]["faellig"],"2026-01-04")
        self.study(3,"2026-01-04")
        self.assertEqual(lernplan.schedule(self.d,date(2026,1,4))[0]["faellig"],"2026-01-11")
        self.study(0,"2026-01-11")
        self.assertEqual(lernplan.schedule(self.d,date(2026,1,11))[0]["faellig"],"2026-01-12")

    def test_invalid_date_unknown_card_duplicate_id(self):
        self.study(0,"2026-02-31")
        with self.assertRaises(ValueError):
            lernplan.schedule(self.d,self.day)
        self.d["verlauf"]=[dict(id="fremd",tag="2026-01-01",stand=1)]
        with self.assertRaises(ValueError):
            lernplan.schedule(self.d,self.day)
        self.d["verlauf"]=[]
        self.d["karten"].append(self.d["karten"][0])
        with self.assertRaises(ValueError):
            lernplan.schedule(self.d,self.day)

    def test_future_and_out_of_order(self):
        self.study(3,"2026-01-03")
        with self.assertRaises(ValueError):
            lernplan.schedule(self.d,self.day)
        self.study(1)
        with self.assertRaises(ValueError):
            lernplan.schedule(self.d,date(2026,1,4))

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/"Plan.json"
            p=execute(lernplan,"--wert","atelier-1","2","--ausgabe",target)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertNotIn("loesung",p.stdout)
            self.assertEqual(len(json.loads(execute(lernplan,target,"--faellig").stdout)),5)
            self.assertEqual(execute(lernplan,"--ausgabe",target).returncode,1)
            self.assertEqual(execute(lernplan,"--wert","atelier-2","1").returncode,2)

    def test_export_drops_free_text(self):
        with tempfile.TemporaryDirectory() as t:
            p,q=Path(t)/"input.json",Path(t)/"output.json"
            self.study(2,when=date.today().isoformat())
            self.d["verlauf"][0]["antwort"]="Vertraulich"
            p.write_text(json.dumps(self.d),encoding="utf-8")
            self.assertEqual(execute(lernplan,p,"--ausgabe",q).returncode,0)
            self.assertNotIn("Vertraulich",q.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
