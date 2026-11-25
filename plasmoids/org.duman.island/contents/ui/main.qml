// Duman Island — the part of the bar that changes with what is going on, in this order:
//   1. Glyph Matrix timer running (end time in ~/.cache/duman/timer) → red dot + mm:ss
//   2. a notification arrived in the last 6 s → app name + summary
//   3. a player with a track → spinning record + title / artist (click: raise player)
//   otherwise it takes no space.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.mpris as Mpris
import org.kde.notificationmanager as NotificationManager

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground

    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; onTriggered: root.now = new Date() }

    // timer from the Glyph Matrix card
    property real timerEnd: 0
    P5Support.DataSource {
        engine: "executable"
        interval: 2000
        connectedSources: ["cat \"$HOME/.cache/duman/timer\" 2>/dev/null || echo 0"]
        onNewData: (source, data) => root.timerEnd = Number((data.stdout || "0").trim()) || 0
    }
    readonly property int timerLeft: Math.max(0, Math.round((timerEnd - now.getTime()) / 1000))

    // newest notification, shown for 6 s after it arrives
    NotificationManager.Notifications {
        id: notes
        showExpired: true
        showDismissed: true
        showJobs: false
        groupMode: NotificationManager.Notifications.GroupDisabled
        sortMode: NotificationManager.Notifications.SortByDate
        sortOrder: Qt.DescendingOrder
        property int last: count
        onCountChanged: {
            if (count > last && count > 0) {
                const i = index(0, 0);
                root.noteApp = data(i, NotificationManager.Notifications.ApplicationNameRole) || "";
                root.noteText = data(i, NotificationManager.Notifications.SummaryRole) || "";
                noteTimer.restart();
            }
            last = count;
        }
    }
    property string noteApp: ""
    property string noteText: ""
    Timer { id: noteTimer; interval: 6000 }

    // player (same choice rule as the Now Playing card: prefer one with a track)
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool hasTrack: !!player && !!player.track
    readonly property bool playing: hasTrack && player.playbackStatus === Mpris.PlaybackStatus.Playing
    Instantiator {
        id: players
        model: mpris
        delegate: QtObject { required property int index; required property var container }
    }
    Timer {
        interval: 2000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: {
            if (root.hasTrack) return;
            for (let i = 0; i < players.count; ++i) {
                const c = players.objectAt(i) ? players.objectAt(i).container : null;
                if (c && c.track) { mpris.currentIndex = i; return; }
            }
        }
    }

    readonly property string mode: timerLeft > 0 ? "timer" : noteTimer.running ? "note" : hasTrack ? "music" : ""

    fullRepresentation: Item {
        Layout.preferredWidth: root.mode === "" ? 0 : row.implicitWidth + 24
        Layout.minimumWidth: Layout.preferredWidth
        Layout.maximumWidth: Layout.preferredWidth
        Layout.fillHeight: true
        visible: root.mode !== ""
        Behavior on Layout.preferredWidth { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }

        // thin dividers on both sides, like the mockup
        Rectangle { anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; width: 1; height: 26; color: "#333331" }
        Rectangle { anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; width: 1; height: 26; color: "#333331" }

        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: if (root.mode === "music" && root.player.canRaise) root.player.Raise()
        }

        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: 10

            // timer
            Rectangle { visible: root.mode === "timer"; width: 8; height: 8; radius: 4; color: "#d71921" }
            Text {
                visible: root.mode === "timer"
                text: Math.floor(root.timerLeft / 60) + ":" + String(root.timerLeft % 60).padStart(2, "0")
                color: "#eeeeec"; font.family: "Doto"; font.weight: Font.Black; font.pixelSize: 20
            }

            // notification
            Rectangle { visible: root.mode === "note"; width: 8; height: 8; radius: 4; color: "#d71921" }
            Column {
                visible: root.mode === "note"
                Text { text: root.noteApp.toUpperCase(); color: "#7d7b76"; font.family: "Space Mono"; font.pixelSize: 9; font.letterSpacing: 1 }
                Text { text: root.noteText; color: "#eeeeec"; font.family: "Space Grotesk"; font.pixelSize: 12; width: Math.min(implicitWidth, 220); elide: Text.ElideRight }
            }

            // music
            Item {
                visible: root.mode === "music"
                width: 30; height: 30
                Repeater {
                    model: 4
                    Rectangle {
                        anchors.centerIn: parent
                        width: 30 - index * 7; height: width; radius: width / 2
                        color: index === 3 ? "#d71921" : (index % 2 ? "#111111" : "#222222")
                    }
                }
                Rectangle { x: 18; y: 12; width: 3; height: 3; radius: 1.5; color: "#111"; visible: true }
                RotationAnimation on rotation { running: root.playing; from: 0; to: 360; duration: 4000; loops: Animation.Infinite }
            }
            Column {
                visible: root.mode === "music"
                Text { text: root.hasTrack ? root.player.track : ""; color: "#eeeeec"; font.family: "Space Grotesk"; font.weight: Font.DemiBold; font.pixelSize: 12; width: Math.min(implicitWidth, 180); elide: Text.ElideRight }
                Text { text: root.hasTrack ? root.player.artist : ""; color: "#8f8d87"; font.family: "Space Mono"; font.pixelSize: 10; width: Math.min(implicitWidth, 180); elide: Text.ElideRight }
            }
        }
    }
}
