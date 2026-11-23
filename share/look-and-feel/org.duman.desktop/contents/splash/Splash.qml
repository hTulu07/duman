// Duman splash: near-black screen, dot-matrix "DUMAN" and a row of dots that light up red per stage.
import QtQuick

Rectangle {
    id: root
    color: "#151515"
    property int stage

    onStageChanged: if (stage == 1) fadeIn.running = true

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Text {
            id: mark
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -24
            text: "DUMAN"
            color: "#eeeeec"
            font.family: "Doto"
            font.weight: Font.Black
            font.pixelSize: 64
            font.letterSpacing: 6
        }

        // ksplash reports stages 1..6
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: mark.bottom
            anchors.topMargin: 36
            spacing: 10
            Repeater {
                model: 6
                Rectangle {
                    width: 10; height: 10; radius: 5
                    color: index < root.stage ? "#d71921" : "#333331"
                    Behavior on color { ColorAnimation { duration: 300 } }
                }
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
