import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import typecraft as tc


class Specimens(unittest.TestCase):
    def test_chart(self):
        for n, full, half in [(24,12,0),(13,6,1),(8,4,0),(3,1,1),(1,0,1)]:
            expected = "▓"*full + "▒"*half + "░"*(25-full-half)
            self.assertEqual(tc.bar(n,50,25,"▓▒░"), expected)
        self.assertEqual(tc.bar(3,50,25,"█▌░"), "█▌"+"░"*23)
        self.assertEqual(tc.bar(1,100,25,"▓▒░"), "▒"+"░"*24)
        self.assertEqual(tc.percent(1,3000), "<0.1%")
        self.assertEqual(tc.percent(2999,3000), ">99.9%")
        self.assertEqual(tc.percent(1,3), "33.3%")

    def test_small_value_is_visible(self):
        text = tc.render([{"chart":[["A",1],["B",3999]], "unit":"calls","total":4000}])
        self.assertTrue(text.startswith("<0.1% (1) — A\n"+"░"*25))

    def test_refuse_bad_data(self):
        for rows, total in [([["a",49]],50),([["a",51]],50),([["a",-1]],1),
                            ([["a",None]],1),([["a",True]],1),([["a",0]],0)]:
            with self.assertRaises(ValueError):
                tc.render([{"chart":rows, "total":total, "unit":"calls"}])
        for block in [{"timeline":[["day",2,1]],"people":10}, {"table":[["a"],[1,2]]},
                      {"chart":[["a",1]],"total":1,"unit":""}, {"spark":[1,None],"caption":"Calls"},
                      {"spark":[2,3]}, {"heading":"a","math":"b"}]:
            with self.assertRaises(ValueError):
                tc.render([block])

    def test_typography(self):
        for token in ["https://example.org/A?x=1&y=2", "عربی", "👩🏽‍🔬", "e\u0301", "Hélène", "@".join(("name","example.invalid")),
                      "#News", "@Kai", "x²", "𝗔", "2 + 3 = 5", "`x = f(42)`", "$a + b$"]:
            self.assertIn(token, tc.style_text("Hello "+token))
        self.assertEqual(tc.style_text("Ab 12!"),"𝗔𝗯 𝟭𝟮!")
        self.assertEqual(tc.style_text("Brand 𝗔"),tc.style_text(tc.style_text("Brand 𝗔")))
        self.assertEqual(tc.cells("e\u0301字"),3)

    def test_punctuation(self):
        self.assertEqual(tc.style_text("“We’ll go…”"), "“𝗪𝗲’𝗹𝗹 𝗴𝗼…”")
        self.assertEqual(tc.style_text("A—B"), "𝗔—𝗕")
        for word in ("Zoë’s", "e\u0301’s", "x²", "“@Rose”", "“https://example.org”", "“عربی”"):
            self.assertEqual(tc.style_text(word), word)

    def test_markers_and_terminal(self):
        dots = {"list":["Clay","Glaze"], "marker":"◦"}
        self.assertEqual(tc.render([dots]), "◦ Clay\n◦ Glaze")
        self.assertEqual(tc.render([dots],layout="plain"), "- Clay\n- Glaze")
        with self.assertRaises(ValueError):
            tc.render([{"list":["Clay"], "marker":"x\ny"}])
        sample = tc.render(tc.read_json(tc.ROOT / "specimens/night.json"),"terminal","grid")
        self.assertIn("[ Night mail ]",sample)
        self.assertIn("====............",sample)
        self.assertIn("############....",sample)
        self.assertFalse(any(c in sample for c in "𝗡█░▓"))
        self.assertEqual(tc.render([{"emphasis":"Hand"}], "terminal"), "Hand")
        output = subprocess.check_output([sys.executable,tc.__file__,"--symbols","dot points"],text=True)
        self.assertIn("•",output)
        self.assertIn("◦",output)

    def test_explicit_typesetting(self):
        def run(doc, *flags):
            return subprocess.run([sys.executable, tc.__file__, *flags], input=json.dumps(doc),
                                  text=True, capture_output=True)
        prose = ["First light.", "Bring a torch."]
        for doc in (prose, {"original":"First light. Bring a torch.", "blocks":prose},
                    [{"emphasis":"عربی"}], [{"text":"Already “quoted”."}]):
            r = run(doc, "--typeset", "--check")
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, "")
            self.assertIn("No visible treatment", r.stderr)
        self.assertEqual(run(prose).stdout, "First light.\n\nBring a torch.")
        self.assertEqual(run([{"heading":"First light."}], "--typeset").stdout, "𝗙𝗶𝗿𝘀𝘁 𝗹𝗶𝗴𝗵𝘁.")
        self.assertEqual(run([{"heading":"عربی"}], "--typeset", "--style", "notebook").stdout, "「 عربی 」")
        self.assertEqual(run([{"list":prose}], "--typeset").returncode, 0)
        self.assertEqual(run({"original":"  A", "blocks":[]}, "--layout", "plain").stdout, "  A")

    def test_linkedin_copy(self):
        def copy(doc, *flags):
            return subprocess.run([sys.executable, tc.__file__, "--linkedin", *flags],
                                  input=json.dumps(doc), text=True, capture_output=True)

        doc = [{"heading":"Dusk"}, {"list":["North","South"]}, "https://example.org/sky"]
        original = tc.render(doc)
        result = copy(doc, "--typeset", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "𝗗𝘂𝘀𝗸\n\u200b\n◦ North\n◦ South\n\u200b\nhttps://example.org/sky")
        self.assertIn(f"{len(original)+2} code points", result.stderr)
        self.assertEqual(result.stdout.replace("\u200b", ""), original)
        self.assertEqual(copy([result.stdout]).stdout, result.stdout)
        self.assertEqual(copy(["A\n\n\nB\n"]).stdout, "A\n\u200b\n\u200b\nB\n")
        self.assertEqual(copy(["A", "B"], "--typeset").returncode, 2)
        self.assertEqual(copy(["A", "B"], "--layout", "plain").returncode, 2)

    def test_original(self):
        original = "  Hello!\r\n\r\ne\u0301 🐈\n"
        doc = {"original":original,"blocks":[{"heading":"Hello!"}]}
        self.assertEqual(tc.render(doc,layout="plain"),original)
        self.assertEqual(tc.render(doc),"𝗛𝗲𝗹𝗹𝗼!")

    def test_night(self):
        text = tc.render(tc.read_json(tc.ROOT / "specimens/night.json"))
        self.assertIn("𝟳𝟱% (𝟭𝟴) — 𝗥𝗲𝗽𝗹𝗶𝗲𝘀\n"+"█"*12+"░"*4+"\n↳ ᴛʜʀᴇᴇ",text)
        self.assertIn("25% (6) — New threads",text)

    def test_grid_and_fallback(self):
        doc = tc.read_json(tc.ROOT / "specimens/signal.json")
        grid = tc.render(doc,layout="grid")
        rows = [tc.cells(r) for r in grid.splitlines() if r.startswith(("┌","│","├","└")) and r.endswith(("┐","│","┤","┘"))]
        self.assertEqual(rows,[22]*7)
        self.assertIn("12 J ∕ 4 s = 3 W",grid)
        self.assertIn("Fig. 1 · Calls per hour",grid)
        for narrow in (tc.render(doc,layout="grid",width=12),tc.render(doc)):
            self.assertIn("Band II · Dusk 4 · Dawn 8",narrow)
            self.assertIn("Two pulses",narrow)
            self.assertIn("Receiver → Log → Archive", narrow)
        self.assertNotIn("│",tc.table([["x"],["שלום"]],32,True))

    def test_all_specimens(self):
        for item in (tc.ROOT / "specimens").glob("*.json"):
            for style in (p.stem for p in (tc.ROOT / "styles").glob("*.json")):
                for layout in ("flow","grid","plain"):
                    self.assertTrue(tc.render(tc.read_json(item),style,layout))
        windows = tc.render(tc.read_json(tc.ROOT / "specimens/windows.json"),layout="grid")
        self.assertIn("20% (12)   45% (38)   70% (96)",windows)

    def test_contexts(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args):
                return subprocess.run([sys.executable,tc.__file__,*args],env={**os.environ,"KHUDI_LAYER_DATA":tmp},
                                      capture_output=True,text=True,check=True).stdout
            default = run("--sample","night")
            selected = run("--sample","night","--style","notebook")
            self.assertNotEqual(default,selected)
            self.assertEqual(list(Path(tmp).iterdir()),[])
            run("--settings","save","field","--style","notebook")
            run("--settings","default","--preset","field")
            self.assertEqual(run("--sample","night"),selected)
            self.assertEqual(run("--sample","night","--context","team"),default)
            run("--settings","undo")
            self.assertEqual(run("--sample","night"),default)
            run("--settings","reset","field")
            self.assertEqual(json.loads(run("--settings","show")),{})
            run("--settings","forget")
            self.assertEqual(list(Path(tmp).iterdir()),[])
