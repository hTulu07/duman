#!/usr/bin/env python3
"""Rebuilds ~/.local/share/plasma/shells/org.kde.plasma.desktop as a copy of the system shell with the
Duman lock screen and logout screen patched in. Runs at every login (plasma-workspace env script), so the copy always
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
            // Duman info chips: battery · unread notifications (count written by the bar) · current song
            Row {
                id: chips
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: Kirigami.Units.largeSpacing
                spacing: 14
                property int battery: -1
                property int notes: 0
                P5Support.DataSource {
                    engine: "executable"
                    interval: 30000
                    connectedSources: ["b=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1); [ -n \\"$b\\" ] && cat \\"$b/capacity\\" || echo -1; cat \\"$HOME/.cache/duman/notifications\\" 2>/dev/null || echo 0"]
                    onNewData: (source, data) => {
                        const l = (data.stdout || "").trim().split("\\n");
                        chips.battery = parseInt(l[0]); chips.notes = parseInt(l[1]) || 0;
                    }
                }
                Mpris.Mpris2Model { id: lockMpris }
                readonly property var player: lockMpris.currentPlayer
                component Chip: Rectangle {
                    default property alias content: inner.data
                    height: 34; radius: 17
                    width: inner.implicitWidth + 28
                    color: "#cc000000"
                    border.width: 1; border.color: "#1fffffff"
                    Row { id: inner; anchors.centerIn: parent; spacing: 10 }
                }
                Chip {
                    visible: chips.battery >= 0
                    Row {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3
                        Repeater {
                            model: 5
                            Rectangle { required property int index; width: 14; height: 10; radius: 3; color: chips.battery > index * 20 ? "#ffc300" : "#333333" }
                        }
                    }
                    PlasmaComponents3.Label { text: chips.battery; color: "#eeeeec"; font.family: "Space Mono"; font.pixelSize: 12 }
                }
                Chip {
                    visible: chips.notes > 0
                    Rectangle { anchors.verticalCenter: parent.verticalCenter; width: 8; height: 8; radius: 4; color: "#d71921" }
                    PlasmaComponents3.Label { text: chips.notes + (chips.notes === 1 ? " notification" : " notifications"); color: "#eeeeec"; font.family: "Space Mono"; font.pixelSize: 12 }
                }
                Chip {
                    visible: !!chips.player && !!chips.player.track
                    Rectangle { anchors.verticalCenter: parent.verticalCenter; width: 20; height: 20; radius: 10; color: "#222222"
                        Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: "#d71921" } }
                    PlasmaComponents3.Label {
                        text: chips.player ? chips.player.track + (chips.player.artist ? " · " + chips.player.artist : "") : ""
                        color: "#eeeeec"; font.family: "Space Mono"; font.pixelSize: 12
                        width: Math.min(implicitWidth, 320); elide: Text.ElideRight
                    }
                }
            }
        }

'''

def patch(s):
    a = s.index('        Clock {\n            id: clock')
    b = s.index('        ListModel {\n            id: users')
    s = s[:a] + CLOCK + s[b:]
    s = s.replace("import org.kde.breeze.components\n",
                  "import org.kde.breeze.components\nimport org.kde.plasma.plasma5support as P5Support\n"
                  "import org.kde.plasma.private.mpris as Mpris\n", 1)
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

LOGOUT_BUTTON = '''// Duman logout button: round plate with a line icon, red when focused or hovered, label in Space Mono.
// Same API as Plasma's LogoutButton (icon.name, text with &mnemonic, onClicked, KeyNavigation, focus).
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import "timer.js" as AutoTriggerTimer

QQC2.AbstractButton {
    id: b
    readonly property bool hot: activeFocus || hovered
    implicitWidth: 108
    implicitHeight: 124
    Keys.onPressed: (event) => { AutoTriggerTimer.cancelAutoTrigger(); event.accepted = false; }
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()
    contentItem: Column {
        spacing: 12
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 78; height: 78; radius: 39
            color: b.hot ? "#d71921" : "#1d1d1d"
            border.width: 1
            border.color: b.hot ? "#d71921" : "#333331"
            Behavior on color { ColorAnimation { duration: 120 } }
            Kirigami.Icon {
                anchors.centerIn: parent
                width: 36; height: 36
                source: b.icon.name.endsWith("-symbolic") ? b.icon.name : b.icon.name + "-symbolic"
                isMask: true
                color: "#eeeeec"
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            width: b.width
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: b.text.replace("&", "").toUpperCase()
            color: b.hot ? "#eeeeec" : "#7d7b76"
            font.family: "Space Mono"
            font.pixelSize: 11
            font.letterSpacing: 1
        }
    }
}
'''

LOGOUT_CLOCK = '''    // Duman: dot-matrix clock instead of the user avatar
    Item {
        width: 600
        height: Kirigami.Units.gridUnit * 9
        anchors {
            horizontalCenter: parent.horizontalCenter
            bottom: parent.verticalCenter
        }
        property date now: new Date()
        Timer { interval: 1000; running: true; repeat: true; onTriggered: parent.now = new Date() }
        Row {
            id: clockRow
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            readonly property date now: parent.now
            Repeater {
                model: [Qt.formatTime(clockRow.now, "HH"), ":", Qt.formatTime(clockRow.now, "mm")]
                Text {
                    text: modelData
                    color: modelData === ":" ? "#d71921" : "#eeeeec"
                    font.family: "Doto"
                    font.weight: Font.Black
                    font.pixelSize: 96
                }
            }
        }
    }
'''

LOGOUT_DOTS = '''
        // Duman: countdown as a row of dots
        Row {
            Layout.alignment: Qt.AlignHCenter
            spacing: 6
            opacity: controls.hostRoot.countingDown ? 1 : 0
            Repeater {
                model: Math.round(controls.hostRoot.timeout)
                Rectangle {
                    width: 8; height: 8; radius: 4
                    color: index < controls.hostRoot.remainingTime ? "#d71921" : "#2e2e2e"
                }
            }
        }
'''


def patch_logout(root):
    d = os.path.join(root, "contents/logout")
    with open(os.path.join(d, "LogoutButton.qml"), "w") as f:
        f.write(LOGOUT_BUTTON)
    p = os.path.join(d, "LogoutControls.qml")
    s = open(p).read()
    a = s.index("    Item {\n        width: Kirigami.Units.gridUnit * 8")
    b = s.index("    ColumnLayout {\n        id: column")
    s = s[:a] + LOGOUT_CLOCK + s[b:]
    anchor = "            textFormat: Text.PlainText\n        }\n"
    i = s.index(anchor) + len(anchor)          # right after the countdown label
    s = s[:i] + LOGOUT_DOTS + s[i:]
    s = s.replace("font.pointSize: Kirigami.Theme.defaultFont.pointSize + 1", 'font.family: "Space Mono"; font.pixelSize: 13')
    s = s.replace("font.italic: true", "font.italic: false")
    open(p, "w").write(s)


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
try:
    patch_logout(new)
    status += ", logout patched"
except Exception as e:
    status += ", logout unpatched (%s)" % e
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
