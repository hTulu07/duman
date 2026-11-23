// Duman Weather — Current weather in Istanbul (wttr.in)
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
    property var cur: null        // last good reading is kept when a fetch fails
    P5Support.DataSource {
        engine: "executable"
        interval: 15 * 60 * 1000
        connectedSources: ["curl -s --max-time 15 'https://wttr.in/?format=j1'"]
        onNewData: (source, data) => {
            try { const j = JSON.parse(data.stdout); if (j.current_condition) root.cur = j.current_condition[0]; } catch (e) {}
        }
    }
    fullRepresentation: Card {
        id: c
        launch: "gtk-launch org.kde.kweather"
        Layout.preferredWidth: 162
        Layout.preferredHeight: 162
        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            Label { text: "Istanbul" }
            Text {
                text: root.cur ? root.cur.temp_C + "°" : "--°"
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
