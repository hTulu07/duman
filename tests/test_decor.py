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


    def test_active_title_has_red_line(self):
        # a red dot in the corner piece gets squeezed to the border width by Aurorae, so only the underline is used
        s = self.read("decoration.svg")
        g = lambda gid: re.search(r'<g id="%s"[^>]*>(.*?)</g>' % gid, s).group(1)
        self.assertIn('fill="#d71921"', g("decoration-top"))
        self.assertNotIn("#d71921", g("decoration-inactive-topleft"))
        self.assertNotIn("#d71921", g("decoration-inactive-top"))


    def test_task_dots(self):
        import decor
        decor.desktoptheme()
        s = open(os.path.join(decor.DTH, "widgets", "tasks.svg")).read()
        for state in ("normal", "focus", "hover", "attention", "minimized"):
            self.assertIn(f'id="{state}-bottom"', s)
            self.assertIn(f'id="{state}-hint-left-margin"', s)
        focus = re.search(r'<g id="focus-bottom"[^>]*>(.*?)</g>', s).group(1)
        self.assertIn("#d71921", focus)


if __name__ == "__main__":
    unittest.main()
