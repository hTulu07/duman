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
        self.assertEqual(cp["Colors:Window"]["DecorationFocus"], "215,25,33")
        self.assertEqual(cp["Colors:Window"]["BackgroundNormal"], "27,27,27")
        self.assertEqual(cp["Colors:Selection"]["BackgroundNormal"], "215,25,33")
        self.assertEqual(cp["General"]["Name"], "Duman")

    def test_kitty(self):
        k = self.read("kitty-duman.conf")
        self.assertIn("background #151515", k)
        self.assertIn("cursor #d71921", k)

    def test_theme_qml(self):
        q = self.read("Theme.qml")
        self.assertIn("pragma Singleton", q)
        self.assertIn('"#ffc300"', q)
        self.assertIn('"Doto"', q)
        self.assertIn('"Space Mono"', q)

    def test_gtk(self):
        self.assertIn("@define-color accent_color #d71921;", self.read("gtk.css"))


if __name__ == "__main__":
    unittest.main()
