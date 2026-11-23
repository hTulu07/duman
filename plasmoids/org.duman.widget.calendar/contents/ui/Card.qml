// Shared card look for the Duman desktop widgets: graphite surface, 1 px line, 6 px corners.
import QtQuick
import QtQuick.Effects
import org.kde.plasma.plasma5support as P5Support

Item {
    id: card
    default property alias content: inner.data
    // click the card: run `launch` (shell command) or call `action` (function)
    property string launch: ""
    property var action: null
    readonly property bool clickable: launch !== "" || action !== null
    property real padding: 14
    readonly property color amber: Theme.accent
    readonly property color text: Theme.text
    readonly property color subtext: Theme.dim
    property color tint: "transparent"   // kept for compatibility; Duman cards are never tinted

    Rectangle {
        id: bg
        anchors.fill: parent
        anchors.margins: 6
        radius: Theme.radius
        color: Theme.card
        border.width: 1
        border.color: Theme.line2
        visible: false
    }
    MultiEffect {
        source: bg
        anchors.fill: bg
        shadowEnabled: true
        shadowColor: Qt.rgba(0, 0, 0, 0.35)
        shadowBlur: 0.4
        shadowVerticalOffset: 2
        paddingRect: Qt.rect(20, 20, bg.width + 40, bg.height + 40)
    }
    Rectangle {
        anchors.fill: bg
        radius: bg.radius
        color: "transparent"
        border.width: 1
        border.color: clickArea.containsMouse ? Qt.alpha(Theme.accent, 0.55) : "transparent"
        Behavior on border.color { ColorAnimation { duration: 120 } }
    }
    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (source) => disconnectSource(source)
    }
    function run(cmd) { runner.connectSource(cmd) }
    MouseArea {
        id: clickArea
        anchors.fill: bg
        enabled: card.clickable
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: card.action ? card.action() : card.run(card.launch)
    }
    Item {
        id: inner
        anchors.fill: parent
        anchors.margins: card.padding + 6
    }
}
