// Quick toggle tile: icon + title + small state line. Active = amber.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Rectangle {
    id: tile
    property string iconName
    property string title
    property string subtitle
    property bool active: false
    signal clicked()
    signal details()

    implicitHeight: 52
    radius: Theme.radius
    color: active ? Theme.accent : (mouse.containsMouse ? Qt.lighter(Theme.raised, 1.15) : Theme.raised)
    Behavior on color { ColorAnimation { duration: 120 } }

    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        cursorShape: Qt.PointingHandCursor
        onClicked: (e) => e.button === Qt.RightButton ? tile.details() : tile.clicked()
    }
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 8
        spacing: 8
        Kirigami.Icon {
            Layout.preferredWidth: 16
            Layout.preferredHeight: 16
            source: tile.iconName
            isMask: true
            color: tile.active ? Theme.rail : Theme.text
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            Text {
                Layout.fillWidth: true
                text: tile.title
                color: tile.active ? Theme.rail : Theme.text
                font.family: Theme.sans
                font.pixelSize: 12
                font.weight: Font.Medium
                elide: Text.ElideRight
            }
            Text {
                Layout.fillWidth: true
                text: tile.subtitle
                visible: text.length > 0
                color: tile.active ? Qt.alpha(Theme.rail, 0.75) : Theme.dim
                font.family: Theme.sans
                font.pixelSize: 10
                elide: Text.ElideRight
            }
        }
    }
}
