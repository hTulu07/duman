import os, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "wallpaper"))
sys.path.insert(0, os.path.join(ROOT, "theme"))


class WallpaperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import make
        cls.make = make
        cls.dir = tempfile.mkdtemp()
        cls.png, cls.blur = make.main(cls.dir)
        from PIL import Image
        cls.img = Image.open(cls.png).convert("RGB")

    def test_size(self):
        self.assertEqual(self.img.size, (3840, 2160))

    def test_corner_is_bg(self):
        r, g, b = self.img.getpixel((10, 10))
        for got, want in zip((r, g, b), (0x15, 0x15, 0x15)):
            self.assertLessEqual(abs(got - want), 6)

    def test_coil_brighter_than_bg(self):
        cx, cy, r = self.make.COIL
        self.assertGreaterEqual(sum(self.img.getpixel((int(cx + r * .8), cy))) - 0x15 * 3, 20)

    def test_coil_centre_hollow(self):
        cx, cy, r = self.make.COIL
        self.assertLessEqual(sum(self.img.getpixel((cx, cy))) - 0x15 * 3, 15)

    def test_grid_line_lighter(self):
        y = 60
        self.assertGreater(sum(self.img.getpixel((self.make.GRID * 3, y))), sum(self.img.getpixel((self.make.GRID * 3 + 20, y))))

    def test_label_drawn(self):
        x, y = self.make.LABEL_POS
        crop = self.img.crop((x, y, x + 400, y + 40)).convert("L")
        lo, hi = crop.getextrema()
        self.assertGreater(hi - lo, 40)

    def test_blur_exists(self):
        self.assertTrue(os.path.getsize(self.blur) > 0)


if __name__ == "__main__":
    unittest.main()
