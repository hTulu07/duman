import os, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "wallpaper"))
sys.path.insert(0, os.path.join(ROOT, "theme"))


class WallpaperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import make
        cls.dir = tempfile.mkdtemp()
        cls.png, cls.blur = make.main(cls.dir)
        from PIL import Image
        cls.img = Image.open(cls.png).convert("RGB")

    def test_size(self):
        self.assertEqual(self.img.size, (3840, 2160))

    def test_corner_is_bg(self):
        r, g, b = self.img.getpixel((10, 10))
        for got, want in zip((r, g, b), (0x1c, 0x1a, 0x17)):
            self.assertLessEqual(abs(got - want), 6)

    def test_bottom_right_is_warm(self):
        r, g, b = self.img.getpixel((int(3840 * .9), int(2160 * .95)))
        self.assertGreaterEqual(r - b, 25)

    def test_grid_line_lighter(self):
        on = self.img.getpixel((400, 300))     # x = 80*5 (40 px grid at 2x scale)
        off = self.img.getpixel((420, 300))
        self.assertGreater(sum(on), sum(off))

    def test_blur_exists(self):
        self.assertTrue(os.path.getsize(self.blur) > 0)


if __name__ == "__main__":
    unittest.main()
