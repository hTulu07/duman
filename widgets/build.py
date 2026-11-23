#!/usr/bin/env python3
"""Generates the Duman desktop widgets (one plasmoid per card, shared Card.qml)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

CARD = r'''// Shared card look for the Duman desktop widgets: graphite surface, 1 px line, 6 px corners.
import QtQuick
import QtQuick.Effects
import org.kde.plasma.plasma5support as P5Support

Item {
    id: card
    default property alias content: inner.data
    // click the card: run `launch` (shell command) or call `action` (function)
    property string launch: ""
    property var action: null
    readonly property bool clickable: launch !== "" || action !== null
    property real padding: 14
    readonly property color amber: Theme.accent
    readonly property color text: Theme.text
    readonly property color subtext: Theme.dim
    property color tint: "transparent"   // kept for compatibility; Duman cards are never tinted

    Rectangle {
        id: bg
        anchors.fill: parent
        anchors.margins: 6
        radius: Theme.radius
        color: Theme.card
        border.width: 1
        border.color: Theme.line2
        visible: false
    }
    MultiEffect {
        source: bg
        anchors.fill: bg
        shadowEnabled: true
        shadowColor: Qt.rgba(0, 0, 0, 0.35)
        shadowBlur: 0.4
        shadowVerticalOffset: 2
        paddingRect: Qt.rect(20, 20, bg.width + 40, bg.height + 40)
    }
    Rectangle {
        anchors.fill: bg
        radius: bg.radius
        color: "transparent"
        border.width: 1
        border.color: clickArea.containsMouse ? Qt.alpha(Theme.accent, 0.55) : "transparent"
        Behavior on border.color { ColorAnimation { duration: 120 } }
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

HEAD = '''import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
'''

WIDGETS = {
"calendar": ("Duman Calendar", "Month at a glance", 164, 164, HEAD + r'''
PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property date today: new Date()
    Timer { interval: 60000; running: true; repeat: true; onTriggered: parent.today = new Date() }
    // 42 cells, Monday first
    readonly property var cells: {
        const first = new Date(today.getFullYear(), today.getMonth(), 1);
        const offset = (first.getDay() + 6) % 7;
        const days = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate();
        const out = [];
        for (let i = 0; i < 42; ++i) { const d = i - offset + 1; out.push(d >= 1 && d <= days ? d : 0); }
        while (out.length > 35 && out.slice(-7).every(d => d === 0)) out.splice(-7, 7);
        return out;
    }

    fullRepresentation: Card {
        id: c
        launch: "korganizer"
        Layout.preferredWidth: 164
        Layout.preferredHeight: 164
        padding: 12
        ColumnLayout {
            anchors.fill: parent
            spacing: 2
            Text {
                text: Qt.formatDate(today, "MMMM").toUpperCase()
                color: c.amber
                font.pixelSize: 11
                font.weight: Font.Bold
                font.letterSpacing: 0.5
            }
            GridLayout {
                columns: 7
                rowSpacing: 0
                columnSpacing: 0
                Layout.fillWidth: true
                Layout.fillHeight: true
                Repeater {
                    model: ["M", "T", "W", "T", "F", "S", "S"]
                    Text {
                        text: modelData
                        color: index > 4 ? Theme.muted : c.subtext
                        font.pixelSize: 9
                        font.weight: Font.DemiBold
                        horizontalAlignment: Text.AlignHCenter
                        Layout.fillWidth: true
                    }
                }
                Repeater {
                    model: cells
                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        readonly property bool isToday: modelData === today.getDate()
                        Rectangle {
                            anchors.centerIn: parent
                            width: 18; height: 18; radius: 9
                            color: c.amber
                            visible: parent.isToday
                        }
                        Text {
                            anchors.centerIn: parent
                            text: modelData > 0 ? modelData : ""
                            color: parent.isToday ? Theme.rail : (index % 7 > 4 ? Theme.muted : c.text)
                            font.pixelSize: 10
                            font.weight: parent.isToday ? Font.Bold : Font.Normal
                        }
                    }
                }
            }
        }
    }
}
'''),
"weather": ("Duman Weather", "Current weather for your location (wttr.in)", 164, 164, HEAD + r'''
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property var w: null

    // location: Istanbul (set by the user); refreshed every 30 minutes
    P5Support.DataSource {
        engine: "executable"
        interval: 30 * 60 * 1000
        connectedSources: ["curl -s --max-time 15 'https://wttr.in/?format=j1'"]
        onNewData: (source, data) => {
            try { root.w = JSON.parse(data.stdout); } catch (e) {}
        }
    }
    function icon(code, night) {
        code = Number(code);
        if (code === 113) return night ? "weather-clear-night" : "weather-clear";
        if (code === 116) return night ? "weather-few-clouds-night" : "weather-few-clouds";
        if (code === 119 || code === 122) return "weather-overcast";
        if ([143, 248, 260].includes(code)) return "weather-fog";
        if ([200, 386, 389, 392, 395].includes(code)) return "weather-storm";
        if ([179, 227, 230, 323, 326, 329, 332, 335, 338, 368, 371].includes(code)) return "weather-snow";
        if ([182, 185, 281, 284, 311, 314, 317, 320, 350, 362, 365, 374, 377].includes(code)) return "weather-freezing-rain";
        if ([176, 263, 266, 293, 296, 353].includes(code)) return "weather-showers-scattered";
        return "weather-showers";
    }
    readonly property var cur: w ? w.current_condition[0] : null
    readonly property var day: w ? w.weather[0] : null
    readonly property bool night: { const h = new Date().getHours(); return h < 6 || h >= 19; }

    fullRepresentation: Card {
        id: c
        launch: "gtk-launch org.kde.kweather"
        Layout.preferredWidth: 164
        Layout.preferredHeight: 164
        padding: 14
        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            Text {
                text: w ? w.nearest_area[0].areaName[0].value : "Weather"
                color: c.text
                font.pixelSize: 13
                font.weight: Font.DemiBold
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: cur ? cur.temp_C + "°" : "--"
                color: c.text
                font.family: Theme.mono
                font.pixelSize: 40
                font.weight: Font.Medium
            }
            Item { Layout.fillHeight: true }
            Kirigami.Icon {
                source: cur ? root.icon(cur.weatherCode, root.night) : "weather-none-available"
                Layout.preferredWidth: 26
                Layout.preferredHeight: 26
            }
            Text {
                text: cur ? cur.weatherDesc[0].value.trim() : "Loading…"
                color: c.text
                font.pixelSize: 11
                font.weight: Font.DemiBold
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: day ? "H:" + day.maxtempC + "°  L:" + day.mintempC + "°" : ""
                color: c.subtext
                font.pixelSize: 11
            }
        }
    }
}
'''),
"system": ("Duman System", "Duman version, uptime and live CPU, memory, disk and battery", 344, 150, HEAD + r'''import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    property string osName: "Duman Linux"
    property string plasma: ""
    property int uptimeMin: 0
    property int disk: 0
    property int battery: -1
    P5Support.DataSource {
        engine: "executable"
        interval: 60000
        connectedSources: [". /etc/os-release; echo \"$NAME $VERSION_ID\"; plasmashell --version | cut -d' ' -f2; cut -d. -f1 /proc/uptime; df --output=pcent / | tail -1; cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -1"]
        onNewData: (source, data) => {
            const l = (data.stdout || "").trim().split("\n");
            root.osName = l[0] || root.osName;
            root.plasma = l[1] || "";
            root.uptimeMin = Math.floor((parseInt(l[2]) || 0) / 60);
            root.disk = parseInt(l[3]) || 0;
            root.battery = l.length > 4 ? parseInt(l[4]) : -1;
        }
    }
    readonly property string uptime: {
        const d = Math.floor(uptimeMin / 1440), h = Math.floor(uptimeMin % 1440 / 60), m = uptimeMin % 60;
        return (d ? d + "d " : "") + (h ? h + "h " : "") + m + "m";
    }

    component Ring: ColumnLayout {
        id: ring
        property real value: 0
        property string label
        property bool lowIsBad: false
        spacing: 4
        Layout.fillWidth: true
        Canvas {
            id: cv
            Layout.alignment: Qt.AlignHCenter
            width: 50; height: 50
            property real v: Math.max(0, Math.min(100, ring.value))
            property bool warn: ring.lowIsBad ? v < 20 : v > 85
            onVChanged: requestPaint()
            onWarnChanged: requestPaint()
            onPaint: {
                const ctx = getContext("2d");
                ctx.reset();
                ctx.lineWidth = 5;
                ctx.lineCap = "round";
                ctx.strokeStyle = Theme.line2;
                ctx.beginPath(); ctx.arc(25, 25, 21, 0, 2 * Math.PI); ctx.stroke();
                ctx.strokeStyle = warn ? Theme.red : Theme.accent;
                ctx.beginPath(); ctx.arc(25, 25, 21, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * v / 100); ctx.stroke();
            }
            Text {
                anchors.centerIn: parent
                text: Math.round(ring.value) + "%"
                color: Theme.text
                font.pixelSize: 11
                font.weight: Font.DemiBold
            }
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: ring.label
            color: Theme.dim
            font.pixelSize: 10
        }
    }

    fullRepresentation: Card {
        id: c
        launch: "plasma-systemmonitor"
        Layout.preferredWidth: 344
        Layout.preferredHeight: 150
        ColumnLayout {
            anchors.fill: parent
            spacing: 10
            RowLayout {
                spacing: 10
                Rectangle {
                    width: 30; height: 30; radius: Theme.radius
                    color: c.amber
                    Kirigami.Icon { anchors.centerIn: parent; width: 18; height: 18; source: "fedora-mac-symbolic"; isMask: true; color: Theme.rail }
                }
                ColumnLayout {
                    spacing: 0
                    Text { text: root.osName; color: c.text; font.pixelSize: 13; font.weight: Font.DemiBold }
                    Text { text: "KDE Plasma " + root.plasma + "  ·  up " + root.uptime; color: c.subtext; font.pixelSize: 11 }
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Ring { value: cpu.value || 0; label: "CPU" }
                Ring { value: ram.value || 0; label: "Memory" }
                Ring { value: root.disk; label: "Disk" }
                Ring { visible: root.battery >= 0; value: root.battery; label: "Battery"; lowIsBad: true }
            }
        }
    }
}
'''),
}

import extra_widgets
extra_widgets.add(WIDGETS, HEAD)

for key, spec in WIDGETS.items():
    name, desc, w, h, qml = spec[:5]
    extra = spec[5] if len(spec) > 5 else {}
    pid = "org.duman.widget." + key
    PL = os.path.join(HERE, "..", "plasmoids")
    d = os.path.join(PL, pid, "contents", "ui")
    os.makedirs(d, exist_ok=True)
    meta = {"KPlugin": {"Authors": [{"Name": "Hüseyin Tülü"}], "Category": "Date and Time" if key in ("clock", "calendar") else "System Information",
            "Description": desc, "Icon": "preferences-desktop", "Id": pid, "License": "MIT", "Name": name, "Version": "1.0"},
            "KPackageStructure": "Plasma/Applet", "X-Plasma-API-Minimum-Version": "6.0"}
    json.dump(meta, open(os.path.join(PL, pid, "metadata.json"), "w"), indent=4, ensure_ascii=False)
    open(os.path.join(d, "Card.qml"), "w").write(CARD)
    open(os.path.join(d, "main.qml"), "w").write("// " + name + " — " + desc + "\n" + qml)
    for rel, text in extra.items():
        os.makedirs(os.path.dirname(os.path.join(PL, pid, rel)), exist_ok=True)
        open(os.path.join(PL, pid, rel), "w").write(text)
    link = os.path.expanduser("~/.local/share/plasma/plasmoids/" + pid)
    if not os.path.islink(link):
        os.symlink(os.path.abspath(os.path.join(PL, pid)), link)
    print("built", pid)
