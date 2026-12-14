import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from designflow.images import batch


class Images(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "exports"
        self.src = self.root / "样 图.png"
        Image.new("RGBA", (80, 40), (20, 10, 10, 0)).save(self.src)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "designflow", "images", *args],
                              text=True, capture_output=True)

    def test_blank_paths_do_not_select_working_directory(self):
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1]))
        for args in [("",), ("  ",), (self.src.name, "--out", "")]:
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, "-m", "designflow", "images", *args],
                                        cwd=self.root, env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_mismatch_reports_source_dimensions(self):
        result = self.cli(self.root, "--expect", "40x20")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)[0]["issues"][0]["actual"], [80, 40])
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_webp_fit_and_no_upscale(self):
        Image.new("RGB", (10, 20)).save(self.root / "other.jpg")
        result = self.cli(self.root, "--fit", "30x30", "--format", "webp", "--out", self.out)
        self.assertEqual(result.returncode, 0, result.stdout)
        rows = {r["file"]: r for r in batch(self.out)}
        self.assertEqual(rows["other.jpg.webp"]["height"], 20)
        self.assertEqual(rows["样 图.png.webp"]["height"], 15)
        self.assertTrue(rows["样 图.png.webp"]["transparent"])

    def test_jpeg_matte_is_explicit(self):
        self.assertIn("error", batch(self.src, out=self.out, fmt="jpg")[0])
        self.assertFalse(list(self.out.iterdir()))
        batch(self.src, out=self.out, fmt="jpg", background="#FFFFFF")
        with Image.open(self.out / "样 图.png.jpg") as result:
            self.assertEqual(result.format, "JPEG")
            self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))

    def test_palette_key_survives_png_conversion(self):
        Image.new("P", (3, 5), 0).save(self.src, transparency=0)
        row = batch(self.src, out=self.out, fmt="png")[0]
        self.assertFalse(row["alpha_channel"])
        self.assertTrue(row["transparency_key"])
        self.assertTrue(batch(self.out)[0]["transparent"])

    def test_exif_display_orientation_and_metadata_removal(self):
        photo = self.root / "rotated.jpg"
        exif = Image.Exif()
        exif[274], exif[315] = 6, "Synthetic Artist"
        Image.new("RGB", (40, 90)).save(photo, exif=exif)
        row = batch(photo, out=self.out, fmt="png")[0]
        self.assertEqual(row["width"], 90)
        with Image.open(self.out / row["output"]) as result:
            self.assertEqual(result.size, (90, 40))
            self.assertFalse(result.getexif())

    def test_same_stem_and_existing_output(self):
        Image.new("RGB", (2, 2)).save(self.root / "样 图.jpg")
        original = self.src.read_bytes()
        batch(self.root, out=self.out, fmt="png")
        self.assertEqual(len(list(self.out.iterdir())), 2)
        dest = self.out / "样 图.png.png"
        dest.write_bytes(b"preserve")
        self.assertIn("error", batch(self.src, out=self.out, fmt="png")[0])
        self.assertEqual(dest.read_bytes(), b"preserve")
        self.assertEqual(original, self.src.read_bytes())

    def test_bad_input_does_not_stop_other_exports(self):
        (self.root / "bad.png").write_bytes(b"not an image")
        result = self.cli(self.root, "--out", self.out)
        self.assertEqual(result.returncode, 2)
        self.assertIn("error", json.loads(result.stdout)[0])
        self.assertTrue((self.out / "样 图.png.png").exists())

    def test_invalid_options_do_not_write(self):
        for flags in [("--fit", "0x2"), ("--format", "jpg"), ("--out", self.root)]:
            with self.subTest(flags=flags):
                self.assertEqual(self.cli(self.root, *flags).returncode, 2)
        self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_symlinks_are_not_processed(self):
        alias = self.root / "link.png"
        alias.symlink_to(self.src)
        with self.assertRaises(ValueError):
            batch(alias)
        self.out.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            batch(self.src, out=self.out)

    def test_reject_multiframe_and_profiled_export(self):
        a = Image.new("RGB", (10, 10), "red")
        b = Image.new("RGB", (10, 10), "blue")
        a.save(self.src, save_all=True, append_images=[b])
        self.assertIn("error", batch(self.src)[0])
        b.save(self.src, icc_profile=b"dummy")
        self.assertIn("error", batch(self.src, out=self.out)[0])
        self.assertFalse(list(self.out.iterdir()))
