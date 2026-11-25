#!/usr/bin/env python3
"""Generates the Duman desktop widgets: one plasmoid per card, shared Card.qml + Label.qml + DotRow.qml.

Cards follow mockup B2: light (#e6e6e2) or black squares with 28 px corners, Space Mono labels,
Doto dot-matrix numbers, red + yellow accents. Strings are English."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(HERE, "..", "plasmoids")

# The Weather card reads `city=` from ~/.config/duman.conf at run time (no city → wttr.in guesses by IP).
# DUMAN_WEATHER_URL (build time) replaces the whole fetch, e.g. to test the offline state.
WEATHER_CMD = ("c=$(sed -n 's/^city=//p' \\\"$HOME/.config/duman.conf\\\" 2>/dev/null | head -1); echo \\\"$c\\\"; "
               "curl -s --max-time 15 \\\"https://wttr.in/$(echo \\\"$c\\\" | tr ' ' '+')?format=j1\\\"")
if os.environ.get("DUMAN_WEATHER_URL"):
    WEATHER_CMD = "echo; curl -s --max-time 15 '" + os.environ["DUMAN_WEATHER_URL"] + "'"
REMOVED = ("calendar", "pomodoro")

CARD = r'''// Shared Duman card: light or black square, optional Glyph strip, click → launch / action.
import QtQuick
import QtQuick.Effects
import org.kde.plasma.plasma5support as P5Support

Item {
    id: card
    default property alias content: inner.data
    property string launch: ""
    property var action: null
    property string variant: "light"            // "light" | "black"
    property bool glyph: false                  // show the Glyph strip at all
    property bool glyphActive: false            // pulse it (e.g. music playing)
    property real padding: 16
    readonly property bool clickable: launch !== "" || action !== null
    readonly property bool light: variant === "light"
    readonly property color text: light ? Theme.lightText : Theme.text
    readonly property color subtext: light ? "#6f6e69" : "#8f8d87"
    readonly property color off: light ? "#c9c9c4" : "#2e2e2e"

    Rectangle {
        id: bg
        anchors.fill: parent
        anchors.margins: 6
        radius: Theme.cardRadius
        color: card.light ? Theme.light : Theme.black
        border.width: card.light ? 0 : 1
        border.color: "#1fffffff"
        visible: false
    }
    MultiEffect {
        source: bg
        anchors.fill: bg
        shadowEnabled: true
        shadowColor: Qt.rgba(0, 0, 0, 0.5)
        shadowBlur: 0.6
        shadowVerticalOffset: 4
        paddingRect: Qt.rect(24, 24, bg.width + 48, bg.height + 48)
    }
    Rectangle {
        anchors.fill: bg
        radius: bg.radius
        color: "transparent"
        border.width: 2
        border.color: clickArea.containsMouse ? Qt.alpha(Theme.accent, 0.7) : "transparent"
        Behavior on border.color { ColorAnimation { duration: 120 } }
    }
    // Glyph strip: a short red light on the top edge
    Rectangle {
        id: strip
        x: bg.x + 26; y: bg.y + 9
        width: 46; height: 3; radius: 1.5
        color: Theme.accent
        visible: card.glyph && card.glyphActive
        SequentialAnimation on opacity {
            running: strip.visible
            loops: Animation.Infinite
            NumberAnimation { from: 1; to: 0.3; duration: 800; easing.type: Easing.InOutSine }
            NumberAnimation { from: 0.3; to: 1; duration: 800; easing.type: Easing.InOutSine }
        }
    }
    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (source) => disconnectSource(source)
    }
    function run(cmd) { runner.connectSource(cmd) }
    MouseArea {
        id: clickArea
        anchors.fill: bg
        enabled: card.clickable
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: card.action ? card.action() : card.run(card.launch)
    }
    Item {
        id: inner
        anchors.fill: parent
        anchors.margins: card.padding + 6
    }
}
'''

LABEL = r'''// Small uppercase Space Mono label used on every card.
import QtQuick
Text {
    property bool onLight: true
    color: onLight ? "#77766f" : "#8f8d87"
    font.family: Theme.mono
    font.pixelSize: 10
    font.letterSpacing: 1
    font.capitalization: Font.AllUppercase
}
'''

DOTROW = r'''// A row of dots, the first `on` of `count` lit in `color`.
import QtQuick
Row {
    id: row
    property int count: 20
    property real value: 0          // 0..100
    property color color: Theme.accent
    property color offColor: "#c9c9c4"
    property real dot: 9
    spacing: 4
    Repeater {
        model: row.count
        Rectangle {
            width: row.dot; height: row.dot; radius: row.dot / 2
            color: index < Math.round(row.value / 100 * row.count) ? row.color : row.offColor
        }
    }
}
'''

HEAD = '''import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
'''

EN = 'Qt.locale("en_US")'

WIDGETS = {
"bigclock": ("Duman Big Clock", "Large dot-matrix clock and date for the desktop", 560, 190, HEAD + r'''
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.now = new Date() }

    fullRepresentation: Item {
        Layout.preferredWidth: 560
        Layout.preferredHeight: 190
        P5Support.DataSource { id: sh; engine: "executable"; onNewData: (s) => disconnectSource(s) }
        MouseArea {
            anchors.fill: col
            cursorShape: Qt.PointingHandCursor
            onClicked: sh.connectSource("systemsettings kcm_clock")
        }
        Column {
            id: col
            spacing: 8
            Text {
                text: Qt.formatTime(root.now, "HH:mm")
                color: Theme.text
                font.family: Theme.dot
                font.weight: Font.Black
                font.pixelSize: 118
                font.letterSpacing: 4
            }
            Text {
                text: root.now.toLocaleDateString(''' + EN + r''', "dddd · d MMMM").toUpperCase()
                color: Theme.dim
                font.family: Theme.mono
                font.pixelSize: 14
                font.letterSpacing: 3
                leftPadding: 6
            }
        }
    }
}
'''),
"battery": ("Duman Battery", "Battery level with yellow segments", 176, 176, HEAD + r'''
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property int percent: -1
    property string chargeState: ""
    P5Support.DataSource {
        engine: "executable"
        interval: 30000
        connectedSources: ["b=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1); [ -n \"$b\" ] && cat \"$b/capacity\" \"$b/status\""]
        onNewData: (source, data) => {
            const l = (data.stdout || "").trim().split("\n");
            root.percent = l[0] ? parseInt(l[0]) : -1;
            root.chargeState = l[1] || "";
        }
    }
    fullRepresentation: Card {
        id: c
        variant: "black"
        launch: "systemsettings kcm_powerdevilprofilesconfig"
        Layout.preferredWidth: 176
        Layout.preferredHeight: 176
        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            Label { text: root.chargeState === "Charging" ? "Charging" : "Battery"; onLight: false; color: root.chargeState === "Charging" ? Theme.yellow : "#8f8d87" }
            Text {
                text: root.percent >= 0 ? root.percent : "--"
                color: c.text
                font.family: Theme.dot
                font.weight: Font.Black
                font.pixelSize: 52
            }
            Item { Layout.fillHeight: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: 3
                Repeater {
                    model: 5
                    Rectangle {
                        Layout.fillWidth: true
                        height: 26; radius: 4
                        color: root.percent > index * 20 ? Theme.yellow : "#333"
                    }
                }
            }
        }
    }
}
'''),
"weather": ("Duman Weather", "Current weather (wttr.in; city from ~/.config/duman.conf)", 176, 176, HEAD + r'''
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property var cur: null        // last good reading is kept when a fetch fails
    property string area: ""
    P5Support.DataSource {
        engine: "executable"
        interval: 15 * 60 * 1000
        connectedSources: ["WEATHER_CMD"]
        onNewData: (source, data) => {
            try {
                const out = data.stdout || "";
                const nl = out.indexOf("\n");
                const city = out.slice(0, nl).trim();
                const j = JSON.parse(out.slice(nl + 1));
                if (j.current_condition) root.cur = j.current_condition[0];
                root.area = city || (j.nearest_area ? j.nearest_area[0].areaName[0].value : "");
            } catch (e) {}
        }
    }
    fullRepresentation: Card {
        id: c
        launch: "gtk-launch org.kde.kweather"
        Layout.preferredWidth: 176
        Layout.preferredHeight: 176
        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            Label { text: root.area || "Weather" }
            Text {
                text: root.cur ? String(Math.round(Number(root.cur.temp_C))) + "°" : "--°"   // String(-0) is "0"
                color: c.text
                font.family: Theme.dot
                font.weight: Font.Black
                font.pixelSize: 52
            }
            Item { Layout.fillHeight: true }
            Text {
                text: root.cur ? root.cur.weatherDesc[0].value.trim().toLowerCase() : "no data"
                color: c.subtext
                font.family: Theme.sans
                font.pixelSize: 12
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
        }
    }
}
'''.replace("WEATHER_CMD", WEATHER_CMD)),
"system": ("Duman System", "CPU and memory as dot rows, temperature", 352, 176, HEAD + r'''import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: ramUsed; sensorId: "memory/physical/used"; updateRateLimit: 2000 }
    Sensors.Sensor { id: temp; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 4000 }
    property int cores: 0
    P5Support.DataSource {
        engine: "executable"
        connectedSources: ["nproc"]
        onNewData: (source, data) => { root.cores = parseInt(data.stdout) || 0; disconnectSource(source); }
    }
    fullRepresentation: Card {
        id: c
        launch: "plasma-systemmonitor"
        Layout.preferredWidth: 352
        Layout.preferredHeight: 176
        ColumnLayout {
            anchors.fill: parent
            spacing: 6
            Label { text: "CPU" + (root.cores ? " · " + root.cores + " cores" : "") }
            Item { Layout.preferredHeight: 4 }
            DotRow { count: 20; dot: 10; value: cpu.value || 0; color: Theme.accent; offColor: c.off }
            DotRow { count: 20; dot: 10; value: ram.value || 0; color: Theme.lightText; offColor: c.off }
            Item { Layout.fillHeight: true }
            RowLayout {
                Layout.fillWidth: true
                Text { text: "CPU " + Math.round(cpu.value || 0) + "%"; color: c.text; font.family: Theme.mono; font.pixelSize: 12 }
                Item { Layout.fillWidth: true }
                Text { text: "RAM " + ((ramUsed.value || 0) / 1073741824).toFixed(1) + " GB"; color: c.text; font.family: Theme.mono; font.pixelSize: 12 }
                Item { Layout.fillWidth: true }
                Text {
                    visible: temp.value > 0
                    text: Math.round(temp.value) + "°C"
                    color: temp.value > 85 ? Theme.accent : c.text
                    font.family: Theme.mono; font.pixelSize: 12
                }
            }
        }
    }
}
'''),
"nowplaying": ("Duman Now Playing", "Current song on a spinning record, Glyph strip while playing", 352, 176, HEAD + r'''import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool hasTrack: !!player && player.track !== ""
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing

    component Btn: Kirigami.Icon {
        id: b
        property var onTap
        property color tint: Theme.text
        width: 22; height: 22
        isMask: true
        color: ma.containsMouse ? Theme.accent : tint
        MouseArea { id: ma; anchors.fill: parent; anchors.margins: -6; hoverEnabled: true; onClicked: b.onTap() }
    }

    fullRepresentation: Card {
        id: c
        variant: "black"
        glyph: true
        glyphActive: root.playing
        action: () => root.player && root.player.canRaise ? root.player.Raise() : c.run("gtk-launch com.spotify.Client")
        Layout.preferredWidth: 352
        Layout.preferredHeight: 176
        RowLayout {
            anchors.fill: parent
            spacing: 14
            // record: grooves + red label, spins while playing
            Item {
                Layout.preferredWidth: 104
                Layout.preferredHeight: 104
                Item {
                    id: disc
                    anchors.fill: parent
                    Repeater {
                        model: 9
                        Rectangle {
                            anchors.centerIn: parent
                            width: 104 - index * 10; height: width; radius: width / 2
                            color: index % 2 ? "#111" : "#1d1d1d"
                        }
                    }
                    Rectangle { anchors.centerIn: parent; width: 26; height: 26; radius: 13; color: Theme.accent }
                    Rectangle { x: 60; y: 46; width: 4; height: 4; radius: 2; color: "#111" }
                    RotationAnimation on rotation { running: root.playing; from: 0; to: 360; duration: 4000; loops: Animation.Infinite }
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2
                Label { text: "Now playing"; onLight: false }
                Item { Layout.preferredHeight: 4 }
                Text {
                    text: root.hasTrack ? root.player.track : "No music"
                    color: c.text
                    font.family: Theme.sans
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Text {
                    text: root.hasTrack ? root.player.artist : "Click to open Spotify"
                    color: c.subtext
                    font.family: Theme.sans
                    font.pixelSize: 12
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Item { Layout.fillHeight: true }
                Row {
                    spacing: 18
                    visible: !!root.player
                    Btn { source: "media-skip-backward-symbolic"; onTap: () => root.player.Previous() }
                    Btn { source: root.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic"; tint: Theme.yellow; onTap: () => root.player.PlayPause() }
                    Btn { source: "media-skip-forward-symbolic"; onTap: () => root.player.Next() }
                }
            }
        }
    }
}
'''),
}


def build():
    for key in REMOVED:
        pid = "org.duman.widget." + key
        shutil.rmtree(os.path.join(PL, pid), ignore_errors=True)
        link = os.path.expanduser("~/.local/share/plasma/plasmoids/" + pid)
        if os.path.islink(link):
            os.remove(link)
    for key, (name, desc, w, h, qml) in WIDGETS.items():
        pid = "org.duman.widget." + key
        d = os.path.join(PL, pid, "contents", "ui")
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}],
                            "Category": "Date and Time" if key == "bigclock" else "System Information",
                            "Description": desc, "Icon": "preferences-desktop", "Id": pid, "License": "MIT",
                            "Name": name, "Version": "1.0"},
                "KPackageStructure": "Plasma/Applet", "X-Plasma-API-Minimum-Version": "6.0"}
        with open(os.path.join(PL, pid, "metadata.json"), "w") as f:
            json.dump(meta, f, indent=4, ensure_ascii=False)
        for fname, text in (("Card.qml", CARD), ("Label.qml", LABEL), ("DotRow.qml", DOTROW),
                            ("main.qml", f"// {name} — {desc}\n" + qml)):
            with open(os.path.join(d, fname), "w") as f:
                f.write(text)
        link = os.path.expanduser("~/.local/share/plasma/plasmoids/" + pid)
        if not os.path.islink(link):
            os.makedirs(os.path.dirname(link), exist_ok=True)
            os.symlink(os.path.abspath(os.path.join(PL, pid)), link)
        print("built", pid)


if __name__ == "__main__":
    build()
