import os, re, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "icons"))


def saturated(svg):
    for h in re.findall(r"#([0-9a-fA-F]{6})\b", svg):
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        if max(r, g, b) - min(r, g, b) > 12:
            return h
    return None


class IconsTest(unittest.TestCase):
    """Option C: bar apps get white line glyphs on a dark round plate, every other app icon is greyscale."""
    @classmethod
    def setUpClass(cls):
        import build
        cls.b = build
        build.main()
        cls.apps = os.path.join(build.OUT, "scalable", "apps")

    def read(self, name):
        with open(os.path.join(self.apps, name)) as f:
            return f.read()

    def test_glyph_icons_for_bar_apps(self):
        for name in ("kitty", "org.kde.dolphin", "claude-desktop", "app.zen_browser.zen", "steam"):
            s = self.read(name + ".svg")
            self.assertIn('fill="#1d1d1d"', s, name)
            self.assertIn('stroke="#eeeeec"', s, name)

    def test_other_apps_greyscale(self):
        s = self.read("spectacle.svg")
        self.assertIsNone(saturated(s))

    def test_glyphs_not_greyed_over(self):
        self.assertNotIn("kitty", self.b.grey_names())

    def test_index_lists_dirs(self):
        idx = open(os.path.join(self.b.OUT, "index.theme")).read()
        self.assertIn("scalable/apps", idx)
        self.assertIn("Inherits=Papirus-Dark", idx)


if __name__ == "__main__":
    unittest.main()
