// One notification row: app icon, app name + time, summary, short body; dismiss on hover.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Rectangle {
    id: n
    required property var model
    property string when
    signal dismiss()
    radius: Theme.radius
    color: hover.hovered ? Theme.raised : Qt.alpha(Theme.raised, 0.55)
    implicitHeight: row.implicitHeight + 16
    HoverHandler { id: hover }
    RowLayout {
        id: row
        anchors.fill: parent
        anchors.margins: 8
        spacing: 8
        Kirigami.Icon {
            Layout.alignment: Qt.AlignTop
            Layout.preferredWidth: 20; Layout.preferredHeight: 20
            source: n.model.applicationIconName || n.model.iconName || "dialog-information"
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 1
            RowLayout {
                Layout.fillWidth: true
                Text { Layout.fillWidth: true; text: n.model.applicationName || ""; color: Theme.dim; font.family: Theme.sans; font.pixelSize: 10; elide: Text.ElideRight }
                Text { text: n.when; color: Theme.dim; font.family: Theme.mono; font.pixelSize: 10; visible: !hover.hovered }
            }
            Text { Layout.fillWidth: true; text: n.model.summary || ""; color: Theme.text; font.family: Theme.sans; font.pixelSize: 12; font.weight: Font.Medium; wrapMode: Text.WordWrap; maximumLineCount: 2; elide: Text.ElideRight }
            Text {
                Layout.fillWidth: true
                text: n.model.body || ""
                visible: text.length > 0
                textFormat: Text.StyledText
                color: Theme.dim
                font.family: Theme.sans
                font.pixelSize: 11
                wrapMode: Text.WordWrap
                maximumLineCount: 2
                elide: Text.ElideRight
            }
        }
    }
    Kirigami.Icon {
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: 6
        width: 14; height: 14
        visible: hover.hovered
        source: "window-close-symbolic"
        isMask: true
        color: closeMouse.containsMouse ? Theme.accent : Theme.dim
        MouseArea { id: closeMouse; anchors.fill: parent; anchors.margins: -4; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: n.dismiss() }
    }
}
