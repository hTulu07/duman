// Dot-row slider (11 pills, the current one red) with a clickable icon on the left and the value on the right.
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
        Layout.preferredHeight: 20
        readonly property real frac: s.to > s.from ? Math.max(0, Math.min(1, (s.value - s.from) / (s.to - s.from))) : 0
        // 11 short pills: lit ones white, the one under the value red
        Row {
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width
            spacing: 4
            readonly property int n: 11
            readonly property int lit: Math.round(track.frac * (n - 1))
            Repeater {
                model: 11
                Rectangle {
                    width: (track.width - 4 * 10) / 11
                    height: drag.containsMouse || drag.pressed ? 12 : 10
                    radius: height / 2
                    anchors.verticalCenter: parent.verticalCenter
                    color: index === parent.lit ? Theme.accent : index < parent.lit ? Theme.text : "#262626"
                }
            }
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
