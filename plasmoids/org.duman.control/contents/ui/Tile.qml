// Quick toggle: a round plate with a line icon and a label under it (Nothing quick settings).
// Active = light plate with a dark icon; `alert` toggles (Do not disturb) turn red instead.
// Left click toggles, right click opens the related settings page.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

Item {
    id: tile
    property string iconName
    property string title
    property string subtitle
    property bool active: false
    property bool alert: false
    signal clicked()
    signal details()

    implicitWidth: 76
    implicitHeight: 84

    Rectangle {
        id: plate
        anchors.horizontalCenter: parent.horizontalCenter
        width: 56; height: 56; radius: 28
        color: tile.active ? (tile.alert ? Theme.accent : Theme.text)
             : (mouse.containsMouse ? "#2a2a2a" : "#1d1d1d")
        Behavior on color { ColorAnimation { duration: 120 } }
        Kirigami.Icon {
            anchors.centerIn: parent
            width: 22; height: 22
            source: tile.iconName
            isMask: true
            color: tile.active && !tile.alert ? "#111111" : Theme.text
        }
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: plate.bottom
        anchors.topMargin: 6
        width: parent.width
        horizontalAlignment: Text.AlignHCenter
        text: tile.title.toUpperCase()
        color: tile.active ? Theme.text : Theme.dim
        font.family: Theme.mono
        font.pixelSize: 9
        font.letterSpacing: 0.5
        elide: Text.ElideRight
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        cursorShape: Qt.PointingHandCursor
        onClicked: (e) => e.button === Qt.RightButton ? tile.details() : tile.clicked()
    }
    PC3.ToolTip { text: tile.subtitle; visible: mouse.containsMouse && tile.subtitle !== "" }
}
