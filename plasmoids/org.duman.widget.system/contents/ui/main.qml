// Duman System — CPU and memory as dot rows, temperature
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
        Layout.preferredWidth: 324
        Layout.preferredHeight: 162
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
