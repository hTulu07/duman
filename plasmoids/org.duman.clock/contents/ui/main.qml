// Duman Clock — dot-matrix HH:mm at the end of the bar; full date in the tooltip.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    property date now: new Date()
    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: root.now = new Date()
    }
    toolTipMainText: Qt.formatTime(now, "HH:mm")
    toolTipSubText: Qt.formatDate(now, "dddd, d MMMM yyyy")

    fullRepresentation: Item {
        Layout.preferredWidth: label.implicitWidth + 16
        Layout.minimumWidth: Layout.preferredWidth
        Text {
            id: label
            anchors.centerIn: parent
            text: Qt.formatTime(root.now, "HH:mm")
            color: Theme.text
            font.family: Theme.dot
            font.pixelSize: 20
            font.weight: Font.Black
        }
    }
}
