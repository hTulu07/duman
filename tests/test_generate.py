import configparser, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "theme"))


class GenerateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import generate
        cls.out = tempfile.mkdtemp()
        generate.main(cls.out)

    def read(self, name):
        with open(os.path.join(self.out, name)) as f:
            return f.read()

    def test_colors_window_group(self):
        cp = configparser.ConfigParser(strict=False, interpolation=None)
        cp.optionxform = str
        cp.read_string(self.read("Duman.colors"))
        self.assertEqual(cp["Colors:Window"]["DecorationFocus"], "224,160,74")
        self.assertEqual(cp["Colors:Window"]["BackgroundNormal"], "28,26,23")
        self.assertEqual(cp["General"]["Name"], "Duman")

    def test_kitty(self):
        k = self.read("kitty-duman.conf")
        self.assertIn("background #1c1a17", k)
        self.assertIn("cursor #e0a04a", k)

    def test_theme_qml(self):
        q = self.read("Theme.qml")
        self.assertIn("pragma Singleton", q)
        self.assertIn('"#e0a04a"', q)
        self.assertIn("IBM Plex Mono", q)

    def test_gtk(self):
        self.assertIn("@define-color accent_color #e0a04a;", self.read("gtk.css"))


if __name__ == "__main__":
    unittest.main()
