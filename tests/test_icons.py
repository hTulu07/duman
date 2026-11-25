import os, re, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
import importlib.util


def load_build():
    spec = importlib.util.spec_from_file_location("duman_icons_build", os.path.join(ROOT, "icons", "build.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def saturated(svg):
    for h in re.findall(r"#([0-9a-fA-F]{6})\b", svg):
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        if max(r, g, b) - min(r, g, b) > 12:
            return h
    return None


class IconsTest(unittest.TestCase):
    """Every app icon is a white line glyph on a dark round plate (Tabler outline set + a few hand-drawn)."""
    @classmethod
    def setUpClass(cls):
        build = load_build()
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

    def test_other_apps_are_glyphs_too(self):
        for name in ("spectacle", "gimp", "okular", "steam_icon_2379780"):
            s = self.read(name + ".svg")
            self.assertIn('fill="#1d1d1d"', s, name)
            self.assertIn('stroke="#eeeeec"', s, name)
            self.assertIsNone(saturated(s), name)

    def test_unknown_app_gets_fallback_glyph(self):
        self.assertEqual(self.b.tabler_for("some.unknown.App"), self.b.FALLBACK)

    def test_every_mapped_tabler_icon_is_vendored(self):
        for t in set(self.b.APP_ICONS.values()) | {self.b.FALLBACK}:
            self.assertTrue(os.path.exists(os.path.join(self.b.TABLER, t + ".svg")), t)

    def test_index_lists_dirs(self):
        idx = open(os.path.join(self.b.OUT, "index.theme")).read()
        self.assertIn("scalable/apps", idx)
        self.assertIn("Inherits=Papirus-Dark", idx)


if __name__ == "__main__":
    unittest.main()
