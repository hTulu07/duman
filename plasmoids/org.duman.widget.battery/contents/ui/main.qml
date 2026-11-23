// Duman Battery — Battery level with yellow segments
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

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
        Layout.preferredWidth: 162
        Layout.preferredHeight: 162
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
