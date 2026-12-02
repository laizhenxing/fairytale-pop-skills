from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "compose.py"
CREAM = (247, 242, 232)


class ComposeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def image(self, name, size, color, fmt=None):
        path = self.root / name
        Image.new("RGB", size, color).save(path, format=fmt)
        return path

    def run_compose(self, original, generated, layout, output=None, expect=0):
        output = output or self.root / f"{layout}.png"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--original", str(original), "--generated", str(generated),
             "--layout", layout, "--output", str(output)],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, expect, result.stderr)
        return output, result

    def assert_pixel_close(self, image, position, expected):
        actual = image.getpixel(position)
        self.assertTrue(all(abs(a - e) <= 2 for a, e in zip(actual, expected)), (position, actual, expected))

    def test_horizontal_geometry_order_and_uncropped_original(self):
        original = self.image("original.jpg", (200, 100), (220, 40, 50))
        generated = self.image("generated.webp", (300, 400), (20, 80, 220))
        output, result = self.run_compose(original, generated, "horizontal")
        with Image.open(output) as image:
            self.assertEqual(image.size, (648, 432))
            self.assert_pixel_close(image, (166, 216), (220, 40, 50))
            self.assert_pixel_close(image, (482, 216), (20, 80, 220))
            self.assertEqual(image.getpixel((166, 32)), CREAM)
        self.assertIn("width=648 height=432", result.stdout)

    def test_vertical_geometry_order(self):
        original = self.image("original.png", (200, 100), (220, 40, 50))
        generated = self.image("generated.png", (300, 400), (20, 80, 220))
        output, _ = self.run_compose(original, generated, "vertical")
        with Image.open(output) as image:
            self.assertEqual(image.size, (332, 848))
            self.assertEqual(image.getpixel((166, 216)), (220, 40, 50))
            self.assertEqual(image.getpixel((166, 632)), (20, 80, 220))
            self.assertEqual(image.getpixel((166, 32)), CREAM)

    def test_refuses_overwrite_and_invalid_layout(self):
        original = self.image("original.png", (200, 100), (1, 2, 3))
        generated = self.image("generated.png", (300, 400), (4, 5, 6))
        output, _ = self.run_compose(original, generated, "horizontal")
        before = output.read_bytes()
        _, result = self.run_compose(original, generated, "horizontal", output, expect=1)
        self.assertIn("output exists", result.stderr)
        self.assertEqual(output.read_bytes(), before)
        _, result = self.run_compose(original, generated, "diagonal", expect=2)
        self.assertIn("invalid choice", result.stderr)

    def test_missing_input_is_a_clean_error(self):
        generated = self.image("generated.png", (300, 400), (4, 5, 6))
        _, result = self.run_compose(self.root / "missing.png", generated, "horizontal", expect=1)
        self.assertIn("cannot decode image", result.stderr)


if __name__ == "__main__":
    unittest.main()
