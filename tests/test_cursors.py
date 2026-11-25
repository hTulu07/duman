import os, struct, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
import importlib.util


def load_build():
    spec = importlib.util.spec_from_file_location("duman_cursors_build", os.path.join(ROOT, "cursors", "build.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def toc(path):
    data = open(path, "rb").read()
    magic, hsize, version, n = struct.unpack_from("<4sIII", data, 0)
    entries = [struct.unpack_from("<III", data, 16 + 12 * i) for i in range(n)]
    return magic, data, entries


class CursorsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PyQt6.QtGui import QGuiApplication
        cls.app = QGuiApplication.instance() or QGuiApplication(["t", "-platform", "offscreen"])
        build = load_build()
        cls.out = build.build()

    def test_default_has_all_sizes(self):
        magic, data, entries = toc(os.path.join(self.out, "cursors", "default"))
        self.assertEqual(magic, b"Xcur")
        self.assertEqual(sorted(e[1] for e in entries), [24, 32, 48, 64])

    def test_hotspot_scaled(self):
        _, data, entries = toc(os.path.join(self.out, "cursors", "default"))
        pos = [e[2] for e in entries if e[1] == 64][0]
        hsize, typ, size, ver, w, h, xh, yh, delay = struct.unpack_from("<IIIIIIIII", data, pos)
        self.assertEqual((w, h, xh, yh), (64, 64, 12, 6))

    def test_wait_is_animated(self):
        _, _, entries = toc(os.path.join(self.out, "cursors", "wait"))
        self.assertEqual(len(entries), 4 * 12)

    def test_aliases_and_index(self):
        self.assertEqual(os.readlink(os.path.join(self.out, "cursors", "left_ptr")), "default")
        idx = open(os.path.join(self.out, "index.theme")).read()
        self.assertIn("Inherits=breeze_cursors", idx)


if __name__ == "__main__":
    unittest.main()
