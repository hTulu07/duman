#!/usr/bin/env python3
"""Duman Glyph edge light: a thin light strip just above the bar that plays short patterns.

  charge  — yellow, fills left → right once (AC adapter plugged in; detected here by polling sysfs)
  done    — white, blinks twice (a long task finished; any script or tool hook can send it)
  notify  — red, blinks three times (not wired by default, available over D-Bus)

D-Bus:   org.duman.Glyph  /Glyph  org.duman.Glyph.Flash(kind)
CLI:     glyphd.py --flash done      (sends the D-Bus call and exits)

The window is click-through (WindowTransparentForInput). On Wayland its position, "keep above" and
"no focus" come from a KWin rule matched on the app id "duman-glyph" (installed by apply.sh)."""
import glob, math, os, sys

from PyQt6.QtCore import QObject, QRectF, Qt, QTimer, pyqtSlot, QElapsedTimer
from PyQt6.QtDBus import QDBusConnection, QDBusInterface
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QGuiApplication
from PyQt6.QtWidgets import QApplication, QWidget

SERVICE, PATH, IFACE = "org.duman.Glyph", "/Glyph", "org.duman.Glyph"
HEIGHT = 18          # window height; the strip itself is 5 px, the rest is glow
BAR = 52             # Duman bar height
PATTERNS = {         # kind -> (colour, style, repeats, duration ms per repeat)
    "charge": ("#ffc300", "sweep", 1, 1400),
    "done": ("#eeeeec", "blink", 2, 900),
    "notify": ("#d71921", "blink", 3, 700),
}


def pattern_level(style, x, p):
    """Brightness 0..1 at horizontal position x (0..1) for progress p (0..1) of one repeat."""
    if style == "blink":
        return math.sin(math.pi * p)
    head = p * 1.25                       # sweep: a bright head moving right, lit trail behind it
    if x > head:
        return 0.0
    return max(0.25, 1.0 - (head - x) * 1.5) * (1.0 if p < 0.85 else (1 - p) / 0.15)


class Strip(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool | Qt.WindowType.WindowTransparentForInput
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Duman Glyph")
        geo = QGuiApplication.primaryScreen().geometry()
        self.setGeometry(geo.x(), geo.y() + geo.height() - BAR - HEIGHT, geo.width(), HEIGHT)
        self.queue, self.current = [], None
        self.clock = QElapsedTimer()
        self.tick = QTimer(self, interval=16, timeout=self.update)

    def flash(self, kind):
        if kind in PATTERNS:
            self.queue.append(kind)
            if self.current is None:
                self.next()

    def next(self):
        if not self.queue:
            self.current = None
            self.tick.stop()
            self.hide()
            return
        self.current = PATTERNS[self.queue.pop(0)]
        self.clock.start()
        self.show()
        self.tick.start()

    def paintEvent(self, _):
        if not self.current:
            return
        colour, style, repeats, dur = self.current
        t = self.clock.elapsed()
        if t >= repeats * dur:
            QTimer.singleShot(0, self.next)
            return
        p = (t % dur) / dur
        qp = QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        steps = 48
        grad = QLinearGradient(0, 0, w, 0)
        for i in range(steps + 1):
            x = i / steps
            edge = min(1.0, x * 6, (1 - x) * 6)               # fade out at both screen edges
            c = QColor(colour)
            c.setAlphaF(max(0.0, min(1.0, pattern_level(style, x, p) * edge)))
            grad.setColorAt(x, c)
        for spread, alpha in ((16, 0.30), (10, 0.55), (5, 1.0), (5, 1.0)):   # glow layers, strip last (twice: solid)
            qp.setOpacity(alpha)
            qp.fillRect(QRectF(0, h - 1 - spread, w, spread), grad)
        qp.end()


class Bus(QObject):
    def __init__(self, strip):
        super().__init__()
        self.strip = strip

    @pyqtSlot(str)
    def Flash(self, kind):
        self.strip.flash(kind)


def ac_online():
    for f in glob.glob("/sys/class/power_supply/*/online"):
        try:
            if open(f).read().strip() == "1":
                return True
        except OSError:
            pass
    return False


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--flash":
        QDBusInterface(SERVICE, PATH, IFACE, QDBusConnection.sessionBus()).call("Flash", sys.argv[2])
        return
    app = QApplication(sys.argv)
    app.setDesktopFileName("duman-glyph")
    app.setQuitOnLastWindowClosed(False)
    strip = Strip()
    bus = Bus(strip)
    conn = QDBusConnection.sessionBus()
    if not conn.registerService(SERVICE):
        sys.exit("org.duman.Glyph is already running")
    conn.registerObject(PATH, IFACE, bus, QDBusConnection.RegisterOption.ExportAllSlots)
    state = {"ac": ac_online()}

    def poll():
        now = ac_online()
        if now and not state["ac"]:
            strip.flash("charge")
        state["ac"] = now
    QTimer(app, interval=2000, timeout=poll).start()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
