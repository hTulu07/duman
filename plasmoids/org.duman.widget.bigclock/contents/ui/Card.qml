// Shared Duman card: light or black square, optional Glyph strip, click → launch / action.
import QtQuick
import QtQuick.Effects
import org.kde.plasma.plasma5support as P5Support

Item {
    id: card
    default property alias content: inner.data
    property string launch: ""
    property var action: null
    property string variant: "light"            // "light" | "black"
    property bool glyph: false                  // show the Glyph strip at all
    property bool glyphActive: false            // pulse it (e.g. music playing)
    property real padding: 16
    readonly property bool clickable: launch !== "" || action !== null
    readonly property bool light: variant === "light"
    readonly property color text: light ? Theme.lightText : Theme.text
    readonly property color subtext: light ? "#6f6e69" : "#8f8d87"
    readonly property color off: light ? "#c9c9c4" : "#2e2e2e"

    Rectangle {
        id: bg
        anchors.fill: parent
        anchors.margins: 6
        radius: Theme.cardRadius
        color: card.light ? Theme.light : Theme.black
        border.width: card.light ? 0 : 1
        border.color: "#1fffffff"
        visible: false
    }
    MultiEffect {
        source: bg
        anchors.fill: bg
        shadowEnabled: true
        shadowColor: Qt.rgba(0, 0, 0, 0.5)
        shadowBlur: 0.6
        shadowVerticalOffset: 4
        paddingRect: Qt.rect(24, 24, bg.width + 48, bg.height + 48)
    }
    Rectangle {
        anchors.fill: bg
        radius: bg.radius
        color: "transparent"
        border.width: 2
        border.color: clickArea.containsMouse ? Qt.alpha(Theme.accent, 0.7) : "transparent"
        Behavior on border.color { ColorAnimation { duration: 120 } }
    }
    // Glyph strip: a short red light on the top edge
    Rectangle {
        id: strip
        x: bg.x + 26; y: bg.y + 9
        width: 46; height: 3; radius: 1.5
        color: Theme.accent
        visible: card.glyph && card.glyphActive
        SequentialAnimation on opacity {
            running: strip.visible
            loops: Animation.Infinite
            NumberAnimation { from: 1; to: 0.3; duration: 800; easing.type: Easing.InOutSine }
            NumberAnimation { from: 0.3; to: 1; duration: 800; easing.type: Easing.InOutSine }
        }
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
