import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pptx import Presentation
from pptx.util import Pt

from designflow.review import commerce, vi
from examples.make_demo import generate

EX = Path(__file__).resolve().parents[1] / "examples"


class Reviews(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.demo = Path(folder.name) / "fixture"
        generate(self.demo)
        self.deck = self.demo / "review.pptx"
        self.tile = self.demo / "images/tile.png"
        self.standard = EX / "vi-standard.json"

    def run_cli(self, code, *args):
        result = subprocess.run([sys.executable, "-m", "designflow", *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return json.loads(result.stdout if code != 2 else result.stderr)

    def test_vi_discrepancies(self):
        row, = self.run_cli(1, "vi", self.standard, EX / "vi-usage.json")
        self.assertEqual([i["rule"] for i in row["issues"]], ["colors", "min_clearance_px"])

    def test_vi_boundary_and_font(self):
        usage = dict(colors=["#0d3541"], fonts=["Example Mono"], logo_px=96, clearance_px=16)
        path = self.demo / "usage.json"
        path.write_text(json.dumps(usage))
        self.assertFalse(vi(self.standard, path)[0]["issues"])
        usage.update(fonts=["Other"], logo_px=95)
        path.write_text(json.dumps(usage))
        self.assertEqual({i["rule"] for i in vi(self.standard, path)[0]["issues"]},
                         {"fonts", "min_logo_px"})

    def test_vi_incomplete_invalid_or_ambiguous(self):
        path = self.demo / "usage.json"
        raw = (EX / "vi-usage.json").read_text()
        for bad in ["{}", raw.replace("120", "NaN"), raw.replace("120", "false"),
                    raw.replace("#0d3541", "red"), raw.replace("{", '{"fonts": [],')]:
            path.write_text(bad)
            with self.assertRaises(ValueError):
                vi(self.standard, path)

    def test_commerce_opaque_rgba_and_cutout(self):
        row, = self.run_cli(0, "commerce", EX / "slot.json", self.tile)
        self.assertTrue(row["alpha_channel"])
        self.assertFalse(row["transparent"])
        bad, = self.run_cli(1, "commerce", EX / "slot.json", self.tile.with_name("cutout.png"))
        self.assertEqual({i["rule"] for i in bad["issues"]}, {"height", "allow_transparency"})

    def test_format_from_contents_and_byte_limit(self):
        disguised = self.tile.with_suffix(".jpg")
        self.tile.rename(disguised)
        rules = json.loads((EX / "slot.json").read_text())
        rules.update(formats=["JPEG"], max_bytes=disguised.stat().st_size - 1)
        path = self.demo / "rules.json"
        path.write_text(json.dumps(rules))
        issues = commerce(path, disguised)[0]["issues"]
        self.assertEqual({i["rule"] for i in issues}, {"formats", "max_bytes"})
        rules["allow_transparency"] = "false"
        path.write_text(json.dumps(rules))
        with self.assertRaises(ValueError):
            commerce(path, disguised)

    def test_deck_finding_and_fixed_version(self):
        args = ["ppt", self.deck, "--min-pt", "18", "--max-chars", "120"]
        first, second = self.run_cli(1, *args)
        self.assertFalse(first["issues"])
        self.assertEqual(second["issues"][0]["actual"], 12)
        prs = Presentation(self.deck)
        prs.slides[1].shapes[1].text_frame.paragraphs[0].runs[0].font.size = Pt(18)
        prs.save(self.deck)
        self.run_cli(0, *args)

    def test_grouped_and_inherited_text(self):
        prs = Presentation()
        page = prs.slides.add_slide(prs.slide_layouts[6])
        group = page.shapes.add_group_shape()
        group.shapes.add_textbox(0, 0, 10000, 10000).text = "A B 中文"
        prs.save(self.deck)
        row, = self.run_cli(1, "ppt", self.deck, "--min-pt", "16", "--max-chars", "4")
        self.assertEqual(row["characters"], 4)
        self.assertEqual(row["unknown_size_runs"], 1)
        self.assertFalse(row["issues"])

    def test_dense_slide_and_malformed_archive(self):
        args = ["ppt", self.deck, "--min-pt", "10", "--max-chars", "20"]
        self.assertEqual(self.run_cli(1, *args)[0]["issues"][0]["rule"], "max_chars")
        self.deck.write_bytes(b"invalid")
        self.assertIn("error", self.run_cli(2, *args))
