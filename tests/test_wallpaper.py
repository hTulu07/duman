import os, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "wallpaper"))
sys.path.insert(0, os.path.join(ROOT, "theme"))


class WallpaperTest(unittest.TestCase):
    """Option 1 "nokta ızgara": pure black, faint dot grid, big dot-matrix ring from the bottom-left."""
    @classmethod
    def setUpClass(cls):
        import make
        cls.m = make
        cls.dir = tempfile.mkdtemp()
        cls.png, cls.blur = make.main(cls.dir)
        from PIL import Image
        cls.img = Image.open(cls.png).convert("L")

    def test_size(self):
        self.assertEqual(self.img.size, (3840, 2160))

    def test_background_near_black(self):
        self.assertLessEqual(self.img.getpixel((2, 2)), 12)

    def test_grid_dot_lighter_than_gap(self):
        g = self.m.GRID
        dot = self.img.getpixel((g // 2, g // 2))
        gap = self.img.getpixel((2, 2))
        self.assertGreaterEqual(dot - gap, 10)

    def test_ring_band_bright(self):
        cx, cy, r_in, r_out = self.m.RING
        r = (r_in + r_out) // 2
        crop = self.img.crop((cx + r - 40, cy - 40, cx + r + 40, cy + 40))   # band, right of centre
        self.assertGreaterEqual(crop.getextrema()[1], 45)

    def test_ring_inside_dark(self):
        cx, cy, r_in, _ = self.m.RING
        crop = self.img.crop((cx + r_in // 2 - 40, cy - 40, cx + r_in // 2 + 40, cy + 40))
        self.assertLessEqual(crop.getextrema()[1], 40)

    def test_blur_exists(self):
        self.assertTrue(os.path.getsize(self.blur) > 0)


if __name__ == "__main__":
    unittest.main()
