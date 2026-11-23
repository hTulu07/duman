// Duman Now Playing — Current song with album art; the card takes the album colour
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import QtQuick.Effects
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool hasTrack: !!player && player.track !== ""
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing
    Timer { interval: 1000; repeat: true; running: root.playing; onTriggered: if (root.player) root.player.updatePosition() }

    function fmt(us) {
        const t = Math.max(0, Math.floor(us / 1000000));
        return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0");
    }

    fullRepresentation: Card {
        id: c
        // raise the playing app, or open Spotify when nothing plays
        action: () => root.player && root.player.canRaise ? root.player.Raise() : c.run("gtk-launch com.spotify.Client")
        Layout.preferredWidth: 352
        Layout.preferredHeight: 150
        // the card takes the colour of the album art
        tint: "transparent"

        Kirigami.ImageColors { id: colors; source: art }

        RowLayout {
            anchors.fill: parent
            spacing: 14

            Item {
                Layout.preferredWidth: 104
                Layout.preferredHeight: 104
                Rectangle {
                    anchors.fill: parent
                    radius: Theme.radius
                    color: Theme.raised
                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 40; height: 40
                        source: "audio-x-generic-symbolic"
                        isMask: true
                        color: c.amber
                        visible: art.status !== Image.Ready
                    }
                }
                Image {
                    id: art
                    anchors.fill: parent
                    source: root.player ? root.player.artUrl : ""
                    fillMode: Image.PreserveAspectCrop
                    visible: false
                    onStatusChanged: if (status === Image.Ready) colors.update()
                }
                Rectangle { id: artMask; anchors.fill: parent; radius: 12; visible: false; layer.enabled: true }
                MultiEffect {
                    anchors.fill: parent
                    source: art
                    maskEnabled: true
                    maskSource: artMask
                    visible: art.status === Image.Ready
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 2
                Text {
                    text: root.hasTrack ? (root.player.identity || "").toUpperCase() : "NOT PLAYING"
                    color: Theme.dim
                    font.pixelSize: 10
                    font.weight: Font.Bold
                    font.letterSpacing: 0.6
                }
                Text {
                    text: root.hasTrack ? root.player.track : "Nothing is playing"
                    color: c.text
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Text {
                    text: root.hasTrack ? (root.player.artist || "") : "Play something in Spotify or Pengutune"
                    color: c.subtext
                    font.pixelSize: 12
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Item { Layout.fillHeight: true }
                Rectangle {
                    Layout.fillWidth: true
                    height: 4
                    radius: 2
                    color: Theme.line2
                    visible: root.hasTrack && root.player.length > 0
                    Rectangle {
                        height: parent.height
                        radius: 2
                        color: Theme.accent
                        width: root.hasTrack && root.player.length > 0 ? parent.width * Math.min(1, root.player.position / root.player.length) : 0
                    }
                    MouseArea {
                        anchors.fill: parent
                        anchors.margins: -6
                        enabled: root.hasTrack && root.player.canSeek
                        onClicked: (m) => root.player.position = root.player.length * Math.max(0, Math.min(1, m.x / width))
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    visible: root.hasTrack && root.player.length > 0
                    Text { text: root.hasTrack ? root.fmt(root.player.position) : ""; color: c.subtext; font.pixelSize: 10 }
                    Item { Layout.fillWidth: true }
                    Text { text: root.hasTrack ? "-" + root.fmt(root.player.length - root.player.position) : ""; color: c.subtext; font.pixelSize: 10 }
                }
                RowLayout {
                    Layout.alignment: Qt.AlignHCenter
                    spacing: 18
                    enabled: root.hasTrack
                    opacity: enabled ? 1 : 0.4

                    component Ctl: Kirigami.Icon {
                        signal clicked()
                        Layout.preferredWidth: 20
                        Layout.preferredHeight: 20
                        isMask: true
                        color: Theme.text
                        MouseArea { anchors.fill: parent; anchors.margins: -6; cursorShape: Qt.PointingHandCursor; onClicked: parent.clicked() }
                    }
                    Ctl { source: "media-skip-backward"; onClicked: root.player.Previous() }
                    Ctl {
                        source: root.playing ? "media-playback-pause" : "media-playback-start"
                        Layout.preferredWidth: 26
                        Layout.preferredHeight: 26
                        onClicked: root.player.PlayPause()
                    }
                    Ctl { source: "media-skip-forward"; onClicked: root.player.Next() }
                }
            }
        }
    }
}
