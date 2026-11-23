#!/usr/bin/env python3
"""Rebuilds ~/.local/share/plasma/shells/org.kde.plasma.desktop as a copy of the system shell with the
Duman lock screen patched in. Runs at every login (plasma-workspace env script), so the copy always
matches the installed Plasma. If the patch no longer fits, the lock screen is left unmodified."""
import os, shutil, sys, tempfile

SYS = "/usr/share/plasma/shells/org.kde.plasma.desktop"
DEST = os.path.expanduser("~/.local/share/plasma/shells/org.kde.plasma.desktop")

CLOCK = '''        // Duman lock clock: big dot-matrix time (red colon), English date in Space Mono — no logo
        ColumnLayout {
            id: clock
            property Item shadow: clockShadow
            property date now: new Date()
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.10
            spacing: Kirigami.Units.largeSpacing
            Timer { interval: 1000; running: true; repeat: true; onTriggered: clock.now = new Date() }
            Row {
                Layout.alignment: Qt.AlignHCenter
                PlasmaComponents3.Label {
                    text: Qt.formatTime(clock.now, "HH")
                    color: "#eeeeec"; font.family: "Doto"; font.weight: Font.Black; font.pixelSize: 150
                }
                PlasmaComponents3.Label {
                    text: ":"
                    color: "#d71921"; font.family: "Doto"; font.weight: Font.Black; font.pixelSize: 150
                }
                PlasmaComponents3.Label {
                    text: Qt.formatTime(clock.now, "mm")
                    color: "#eeeeec"; font.family: "Doto"; font.weight: Font.Black; font.pixelSize: 150
                }
            }
            PlasmaComponents3.Label {
                text: clock.now.toLocaleDateString(Qt.locale("en_US"), "dddd · d MMMM").toUpperCase()
                color: "#7d7b76"
                font.family: "Space Mono"
                font.pixelSize: 16
                font.letterSpacing: 4
                Layout.alignment: Qt.AlignHCenter
            }
        }

'''

def patch(s):
    a = s.index('        Clock {\n            id: clock')
    b = s.index('        ListModel {\n            id: users')
    s = s[:a] + CLOCK + s[b:]
    reps = [
        ('            height: lockScreenRoot.height + Kirigami.Units.gridUnit * 3\n            focus: true',
         '            y: lockScreenRoot.height * 0.26\n            height: lockScreenRoot.height + Kirigami.Units.gridUnit * 3\n            focus: true'),
        ('visible: !lockScreenUi.softwareRendering && config.alwaysShowClock', 'visible: !lockScreenUi.softwareRendering'),
        ('alwaysShowClock: config.alwaysShowClock && !config.hideClockWhenIdle', 'alwaysShowClock: true'),
    ]
    for old, new in reps:
        if s.count(old) != 1:
            raise ValueError("anchor not found: " + old[:40])
        s = s.replace(old, new)
    return s

if "--remove" in sys.argv:
    shutil.rmtree(DEST, ignore_errors=True)
    sys.exit()

tmp = tempfile.mkdtemp(prefix=".duman-shell-", dir=os.path.dirname(DEST) if os.path.isdir(os.path.dirname(DEST)) else None)
new = os.path.join(tmp, "shell")
shutil.copytree(SYS, new)
ui = os.path.join(new, "contents/lockscreen/LockScreenUi.qml")
try:
    src = open(ui).read()
    open(ui, "w").write(patch(src))
    status = "patched"
except Exception as e:
    status = "unpatched (%s)" % e
for need in ("metadata.json", "contents/views/Desktop.qml", "contents/lockscreen/LockScreen.qml"):
    if not os.path.exists(os.path.join(new, need)):
        shutil.rmtree(tmp); sys.exit("copy incomplete, keeping system shell")
old = DEST + ".old"
shutil.rmtree(old, ignore_errors=True)
if os.path.exists(DEST):
    os.rename(DEST, old)
os.rename(new, DEST)
shutil.rmtree(old, ignore_errors=True)
shutil.rmtree(tmp, ignore_errors=True)
print("shell copy rebuilt, lock screen", status)
