// Duman Weather — Current weather (wttr.in; city from ~/.config/duman.conf)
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
    property string area: ""
    P5Support.DataSource {
        engine: "executable"
        interval: 15 * 60 * 1000
        connectedSources: ["c=$(sed -n 's/^city=//p' \"$HOME/.config/duman.conf\" 2>/dev/null | head -1); echo \"$c\"; curl -s --max-time 15 \"https://wttr.in/$(echo \"$c\" | tr ' ' '+')?format=j1\""]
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
