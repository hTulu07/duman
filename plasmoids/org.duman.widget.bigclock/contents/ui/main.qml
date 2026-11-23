// Duman Big Clock — Large dot-matrix clock and date for the desktop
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
                text: root.now.toLocaleDateString(Qt.locale("en_US"), "dddd · d MMMM").toUpperCase()
                color: Theme.dim
                font.family: Theme.mono
                font.pixelSize: 14
                font.letterSpacing: 3
                leftPadding: 6
            }
        }
    }
}
