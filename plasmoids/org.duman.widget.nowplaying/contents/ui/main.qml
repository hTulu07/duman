// Duman Now Playing — Current song on a spinning record, Glyph strip while playing
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool hasTrack: !!player && player.track !== ""
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing

    // The automatic choice can land on a player without metadata (a browser tab). Then switch to one that has a
    // track, preferring one that is playing.
    Instantiator {
        id: players
        model: mpris
        delegate: QtObject { required property int index; required property var container }
    }
    function pickPlayer() {
        if (root.hasTrack) return;
        let best = -1;
        for (let i = 0; i < players.count; ++i) {
            const c = players.objectAt(i) ? players.objectAt(i).container : null;
            if (!c || !c.track) continue;
            if (best < 0 || c.playbackStatus === Mpris.PlaybackStatus.Playing) best = i;
        }
        if (best >= 0) mpris.currentIndex = best;
    }
    Timer { interval: 2000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.pickPlayer() }

    component Btn: Kirigami.Icon {
        id: b
        property var onTap
        property color tint: Theme.text
        width: 22; height: 22
        isMask: true
        color: ma.containsMouse ? Theme.accent : tint
        MouseArea { id: ma; anchors.fill: parent; anchors.margins: -6; hoverEnabled: true; onClicked: b.onTap() }
    }

    fullRepresentation: Card {
        id: c
        variant: "black"
        glyph: true
        glyphActive: root.playing
        action: () => root.player && root.player.canRaise ? root.player.Raise() : c.run("gtk-launch com.spotify.Client")
        Layout.preferredWidth: 352
        Layout.preferredHeight: 176
        RowLayout {
            anchors.fill: parent
            spacing: 14
            // record: grooves + red label, spins while playing
            Item {
                Layout.preferredWidth: 104
                Layout.preferredHeight: 104
                Item {
                    id: disc
                    anchors.fill: parent
                    Repeater {
                        model: 9
                        Rectangle {
                            anchors.centerIn: parent
                            width: 104 - index * 10; height: width; radius: width / 2
                            color: index % 2 ? "#111" : "#1d1d1d"
                        }
                    }
                    Rectangle { anchors.centerIn: parent; width: 26; height: 26; radius: 13; color: Theme.accent }
                    Rectangle { x: 60; y: 46; width: 4; height: 4; radius: 2; color: "#111" }
                    RotationAnimation on rotation { running: root.playing; from: 0; to: 360; duration: 4000; loops: Animation.Infinite }
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2
                Label { text: "Now playing"; onLight: false }
                Item { Layout.preferredHeight: 4 }
                Text {
                    text: root.hasTrack ? root.player.track : root.player ? root.player.identity : "No music"
                    color: c.text
                    font.family: Theme.sans
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Text {
                    text: root.hasTrack ? root.player.artist : root.player ? "No track info" : "Click to open Spotify"
                    color: c.subtext
                    font.family: Theme.sans
                    font.pixelSize: 12
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Item { Layout.fillHeight: true }
                Row {
                    spacing: 18
                    visible: !!root.player
                    Btn { source: "media-skip-backward-symbolic"; onTap: () => root.player.Previous() }
                    Btn { source: root.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic"; tint: Theme.yellow; onTap: () => root.player.PlayPause() }
                    Btn { source: "media-skip-forward-symbolic"; onTap: () => root.player.Next() }
                }
            }
        }
    }
}
