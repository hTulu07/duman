// Duman splash: graphite screen, small amber square, "duman" in mono and a thin amber progress line.
import QtQuick

Rectangle {
    id: root
    color: "#1c1a17"
    property int stage

    onStageChanged: if (stage == 1) fadeIn.running = true

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Row {
            id: mark
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -20
            spacing: 14
            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: 22; height: 22; radius: 6
                color: "#e0a04a"
            }
            Text {
                anchors.verticalCenter: parent.verticalCenter
                text: "duman"
                color: "#e8e2d6"
                font.family: "IBM Plex Mono"
                font.pixelSize: 30
                font.weight: Font.Medium
                font.letterSpacing: 1
            }
        }

        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: mark.bottom
            anchors.topMargin: 48
            width: 200
            height: 2
            color: "#33302a"
            Rectangle {
                height: parent.height
                color: "#e0a04a"
                // ksplash reports stages 1..6
                width: parent.width * Math.min(1, Math.max(0.04, root.stage / 6))
                Behavior on width { NumberAnimation { duration: 900; easing.type: Easing.OutCubic } }
            }
        }
    }

    OpacityAnimator {
        id: fadeIn
        target: content
        from: 0
        to: 1
        duration: 500
        easing.type: Easing.InOutQuad
    }
}
