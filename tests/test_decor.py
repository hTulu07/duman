import os, re, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "theme"))


class DecorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import decor
        decor.aurorae()
        cls.dir = decor.AUR

    def read(self, name):
        with open(os.path.join(self.dir, name)) as f:
            return f.read()

    def test_close_is_red_dot(self):
        s = self.read("close.svg")
        self.assertIn("#d71921", s)
        self.assertIn("<circle", s)

    def test_min_max_are_short_bars(self):
        for n in ("minimize.svg", "maximize.svg"):
            s = self.read(n)
            self.assertNotIn("<circle", s)
            hs = [float(h) for h in re.findall(r'<rect x="[\d.]+" y="[\d.]+" width="[\d.]+" height="([\d.]+)" rx="1"', s)]
            self.assertTrue(hs and max(hs) <= 2.5, n)

    def test_rc(self):
        rc = self.read("Dumanrc")
        self.assertIn("TitleAlignment=Left", rc)
        self.assertGreaterEqual(int(re.search(r"ButtonHeight=(\d+)", rc).group(1)), 16)

    def test_square_top_corners(self):
        # rounded corner pieces stuck out past the title bar ("anlamsız çıkıntı") → plain square frame
        s = self.read("decoration.svg")
        for gid in ("decoration-topleft", "decoration-topright", "decoration-inactive-topleft"):
            g = re.search(r'<g id="%s"[^>]*>(.*?)</g>' % gid, s).group(1)
            self.assertNotIn(" A", g, gid)


if __name__ == "__main__":
    unittest.main()
