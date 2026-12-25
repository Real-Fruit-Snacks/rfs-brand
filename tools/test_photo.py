"""Exercise both photo crops without depending on a live browser or network."""

from io import BytesIO
from pathlib import Path
import re
import runpy
import tempfile
import unittest
from xml.etree import ElementTree as ET

from PIL import Image, ImageColor
import resvg_py


cover = runpy.run_path(str(Path(__file__).with_name("make-cover.py")))
photo_field = cover["photo_field"]
themes = cover["THEMES"]


def luminance(color):
    def linear(byte):
        s = byte / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    return sum(linear(v) * w for v, w in zip(color, (0.2126, 0.7152, 0.0722), strict=True))


class PhotoTests(unittest.TestCase):
    def test_flock_fits_the_frame(self):
        art = runpy.run_path(str(Path(__file__).with_name("make-afterglow.py")))
        flock = art["flock"]
        # An interpolated translation stays inside the bounds of its keyframes.
        glide = art["MOTION"].split("@keyframes glide {")[1].split("\n}")[0]
        moves = re.findall(r"translate\((-?\d+)(?:px)?,(-?\d+)(?:px)?\)", glide)
        self.assertGreaterEqual(len(moves), 4)
        for style, count in ((None, 5), ("flow", 3)):
            birds = ET.fromstring(flock(style))
            self.assertEqual(len(birds), count)
            self.assertEqual(len({bird.get("d") for bird in birds}), count)
            for bird in birds:
                with self.subTest(style=style, transform=bird.get("transform")):
                    path = ET.tostring(bird, encoding="unicode")
                    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="800">{path}</svg>'
                    alpha = Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=svg))).getchannel("A")
                    self.assertIsNotNone(alpha.getbbox())
                    left, top, right, bottom = alpha.getbbox()
                    for dx, dy in moves:
                        self.assertGreater(left + int(dx), 0)
                        self.assertLess(right + int(dx), 1600)
                        self.assertGreater(top + int(dy), 0)
                        self.assertLess(bottom + int(dy), 800)
        for style in ("orbit", "contour"):
            self.assertFalse(flock(style))

    def test_photo_never_resolves_arbitrary_paths(self):
        for value in ("", "../sea", "https://example.org/day.webp", True, [], None):
            with self.subTest(light=value), self.assertRaisesRegex(SystemExit, "Photo light"):
                photo_field({"light": value}, themes["dark"], 1200, 560)

    def test_photo_needs_v2(self):
        with self.assertRaisesRegex(SystemExit, "layout v2"):
            cover["compose"]({"layout": "v1", "panel": {"kind": "photo"}}, "dark", ".")

    def test_portable_checker_compares_both_lights_and_image_data(self):
        verifier = runpy.run_path(str(Path(__file__).with_name("verify-brand.py")))
        docs = Path(__file__).resolve().parents[1] / "docs" / "assets"
        with tempfile.TemporaryDirectory() as folder:
            def review():
                reporter = verifier["Reporter"](as_json=True)
                verifier["check_photo_pair"](folder, "sample", reporter)
                return reporter

            light = Path(folder) / "cover-light.svg"
            dark = Path(folder) / "cover-dark.svg"
            light.write_bytes((docs / "sample-photo-steel-light.svg").read_bytes())
            self.assertTrue(review().errors)
            dark.write_bytes((docs / "sample-photo-day-dark.svg").read_bytes())
            self.assertTrue(review().errors)
            dark.write_bytes((docs / "sample-photo-steel-dark.svg").read_bytes())
            good = review()
            self.assertEqual(good.errors, [])
            self.assertTrue(good.passed)
            dark.write_bytes(dark.read_bytes().replace(b"data:image/webp;base64,", b"data:image/webp;base64,!", 1))
            self.assertTrue(review().errors)

    def test_framing_and_title_contrast(self):
        for light, axis in [("dawn", .559), ("steel", .602), ("day", .630)]:
            for name, colors in themes.items():
                for w, h, left, right in [(1200, 560, 72, 552), (1280, 640, 64, 694)]:
                    with self.subTest(light=light, surface=name, width=w):
                        field = photo_field({"light": light}, colors, w, h)
                        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{field}</svg>'
                        image = ET.fromstring(svg).find("{*}image")
                        x, span = float(image.get("x")), float(image.get("width"))
                        self.assertGreaterEqual(x + span, w)
                        self.assertAlmostEqual(span / h, 16 / 9, places=5)
                        self.assertGreater(x + axis * span, right + 90)
                        if light == "dawn":
                            self.assertLessEqual(x + span * 1677 / 1920, w - 56)
                        pixels = Image.open(BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGB")
                        # Detect renderers that silently skip the embedded image.
                        self.assertGreater(pixels.crop((w - 300, 0, w, h)).convert("L").getextrema()[1], 150)
                        bounds = pixels.crop((left, 0, right, h)).getextrema()
                        # Combining the worst channel extremes gives a conservative bound.
                        backing = luminance([pair[int(name == "dark")] for pair in bounds])
                        ink = luminance(ImageColor.getrgb(colors["text"]))
                        self.assertGreaterEqual((max(ink, backing) + .05) / (min(ink, backing) + .05), 4.5)
