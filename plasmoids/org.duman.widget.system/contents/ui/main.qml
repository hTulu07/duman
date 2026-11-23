// Duman System — Duman version, uptime and live CPU, memory, disk and battery
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.ksysguard.sensors as Sensors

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
