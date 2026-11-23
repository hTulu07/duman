// Clickable section title that expands a part of the card (Sound output, Notifications).
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Rectangle {
    id: h
    property string title
    property string info
    property bool open: false
    signal toggled()
    implicitHeight: 30
    radius: Theme.radius
    color: mouse.containsMouse ? Theme.raised : "transparent"
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: h.toggled() }
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 6
        anchors.rightMargin: 6
        Text { text: h.title.toUpperCase(); color: h.open ? Theme.accent : Theme.dim; font.family: Theme.sans; font.pixelSize: 10; font.weight: Font.DemiBold; font.letterSpacing: 1 }
        Item { Layout.fillWidth: true }
        Text { text: h.info; color: Theme.dim; font.family: Theme.mono; font.pixelSize: 11 }
        Kirigami.Icon {
            Layout.preferredWidth: 12; Layout.preferredHeight: 12
            source: "go-next-symbolic"; isMask: true; color: Theme.dim
            rotation: h.open ? 90 : 0
            Behavior on rotation { NumberAnimation { duration: 120 } }
        }
    }
}
