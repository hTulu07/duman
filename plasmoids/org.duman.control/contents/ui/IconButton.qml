// Small square icon button for the footer row.
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC3

Rectangle {
    id: b
    property string iconName
    property string tip
    property bool active: false
    signal clicked()
    implicitWidth: 34
    implicitHeight: 30
    radius: Theme.radius
    color: active ? Theme.accent : (mouse.containsMouse ? Theme.raised : "transparent")
    Kirigami.Icon {
        anchors.centerIn: parent
        width: 16; height: 16
        source: b.iconName
        isMask: true
        color: b.active ? Theme.rail : (mouse.containsMouse ? Theme.text : Theme.dim)
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
    PC3.ToolTip { text: b.tip; visible: mouse.containsMouse && b.tip.length > 0 }
}
