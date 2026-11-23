// Thin slider with a clickable icon on the left and the value in mono on the right.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: s
    property string iconName
    property real from: 0
    property real to: 100
    property real value: 0
    property bool showValue: true
    signal moved(real v)
    signal iconClicked()
    spacing: 8

    Kirigami.Icon {
        Layout.preferredWidth: 16
        Layout.preferredHeight: 16
        source: s.iconName
        isMask: true
        color: iconMouse.containsMouse ? Theme.accent : Theme.dim
        MouseArea { id: iconMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: s.iconClicked() }
    }
    Item {
        id: track
        Layout.fillWidth: true
        Layout.preferredHeight: 18
        readonly property real frac: s.to > s.from ? Math.max(0, Math.min(1, (s.value - s.from) / (s.to - s.from))) : 0
        Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width; height: 4; radius: 2; color: Theme.line2 }
        Rectangle { anchors.verticalCenter: parent.verticalCenter; width: parent.width * track.frac; height: 4; radius: 2; color: Theme.accent }
        Rectangle {
            x: parent.width * track.frac - width / 2
            anchors.verticalCenter: parent.verticalCenter
            width: drag.pressed || drag.containsMouse ? 12 : 10
            height: width; radius: width / 2
            color: Theme.text
        }
        MouseArea {
            id: drag
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            function apply(mx) { s.moved(s.from + Math.max(0, Math.min(1, mx / width)) * (s.to - s.from)); }
            onPressed: (e) => apply(e.x)
            onPositionChanged: (e) => { if (pressed) apply(e.x); }
            onWheel: (w) => s.moved(Math.max(s.from, Math.min(s.to, s.value + (w.angleDelta.y > 0 ? 1 : -1) * (s.to - s.from) / 20)))
        }
    }
    Text {
        visible: s.showValue
        Layout.preferredWidth: 30
        horizontalAlignment: Text.AlignRight
        text: Math.round(track.frac * 100)
        color: Theme.dim
        font.family: Theme.mono
        font.pixelSize: 11
    }
}
