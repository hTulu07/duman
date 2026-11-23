// Duman Weather — Current weather for your location (wttr.in)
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
