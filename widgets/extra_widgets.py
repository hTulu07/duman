"""Now Playing and Pomodoro cards for the Duman desktop widgets (used by build.py)."""

NOWPLAYING = r"""import QtQuick.Effects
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
"""

POMODORO = r"""import org.kde.notificationmanager as NotificationManager

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property int focusMin: 25
    // every fourth break is a long one
    readonly property int breakMin: doneToday > 0 && doneToday % 4 === 0 ? 15 : 5
    property bool onBreak: false
    property bool running: false
    property int remaining: focusMin * 60
    readonly property int total: (onBreak ? breakMin : focusMin) * 60

    // today's count survives restarts
    readonly property string today: Qt.formatDate(new Date(), "yyyy-MM-dd")
    readonly property int doneToday: Plasmoid.configuration.countDate === today ? Plasmoid.configuration.count : 0
    function addDone() {
        Plasmoid.configuration.count = doneToday + 1;
        Plasmoid.configuration.countDate = today;
    }

    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source) => disconnectSource(source)
    }
    function notify(title, body) {
        shell.connectSource("notify-send -a Pomodoro -i chronometer '" + title + "' '" + body + "'");
    }

    // Do Not Disturb while focusing
    NotificationManager.Settings { id: notif }
    function setFocusMode(on) {
        if (on) {
            const d = new Date();
            d.setSeconds(d.getSeconds() + remaining);
            notif.notificationsInhibitedUntil = d;
        } else {
            notif.notificationsInhibitedUntil = undefined;
        }
        notif.save();
    }

    function start() { running = true; if (!onBreak) setFocusMode(true); }
    function pause() { running = false; if (!onBreak) setFocusMode(false); }
    function reset() { pause(); onBreak = false; remaining = focusMin * 60; }
    function finish() {
        if (!onBreak) {
            setFocusMode(false);
            addDone();
            onBreak = true;
            remaining = breakMin * 60;
            notify("Focus done", "Nice work! Take a " + breakMin + " minute break.");
        } else {
            onBreak = false;
            running = false;
            remaining = focusMin * 60;
            notify("Break over", "Ready for the next focus session?");
        }
    }
    Timer {
        interval: 1000
        repeat: true
        running: root.running
        onTriggered: root.remaining > 1 ? root.remaining-- : root.finish()
    }

    fullRepresentation: Card {
        id: c
        Layout.preferredWidth: 352
        Layout.preferredHeight: 150
        readonly property color accent: root.onBreak ? Theme.green : c.amber

        RowLayout {
            anchors.fill: parent
            spacing: 18

            Canvas {
                id: ring
                Layout.preferredWidth: 104
                Layout.preferredHeight: 104
                property real frac: root.total > 0 ? root.remaining / root.total : 0
                property color col: c.accent
                onFracChanged: requestPaint()
                onColChanged: requestPaint()
                onPaint: {
                    const ctx = getContext("2d"), r = width / 2 - 6;
                    ctx.reset();
                    ctx.lineWidth = 8;
                    ctx.lineCap = "round";
                    ctx.strokeStyle = Theme.line2;
                    ctx.beginPath(); ctx.arc(width / 2, height / 2, r, 0, 2 * Math.PI); ctx.stroke();
                    ctx.strokeStyle = col;
                    ctx.beginPath(); ctx.arc(width / 2, height / 2, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * frac); ctx.stroke();
                }
                Column {
                    anchors.centerIn: parent
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: Math.floor(root.remaining / 60) + ":" + String(root.remaining % 60).padStart(2, "0")
                        color: c.text
                        font.family: Theme.mono
                        font.pixelSize: 24
                        font.weight: Font.DemiBold
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: root.onBreak ? "Break" : "Focus"
                        color: c.accent
                        font.pixelSize: 11
                        font.weight: Font.Bold
                    }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 4
                Text {
                    text: root.onBreak ? "Time to rest" : (root.running ? "Focusing…" : "Ready to focus")
                    color: c.text
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                }
                Text {
                    text: root.onBreak ? "Stand up, drink some water" : "Do Not Disturb turns on while you focus"
                    color: c.subtext
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
                Item { Layout.fillHeight: true }
                Row {
                    spacing: 5
                    Repeater {
                        model: Math.max(4, Math.min(8, root.doneToday))
                        Rectangle {
                            anchors.verticalCenter: parent.verticalCenter
                            width: 8; height: 8; radius: 4
                            color: index < root.doneToday ? c.amber : Theme.line2
                        }
                    }
                    Text { text: "  " + root.doneToday + " today"; color: c.subtext; font.pixelSize: 10 }
                }
                RowLayout {
                    spacing: 8

                    component Btn: Rectangle {
                        id: b
                        property string icon
                        property bool primary: false
                        signal clicked()
                        implicitWidth: primary ? 64 : 34
                        implicitHeight: 30
                        radius: Theme.radius
                        color: primary ? c.accent : ma.containsMouse ? Theme.line2 : Theme.raised
                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 16; height: 16
                            source: b.icon
                            isMask: true
                            color: b.primary ? Theme.rail : Theme.text
                        }
                        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
                    }
                    Btn { primary: true; icon: root.running ? "media-playback-pause" : "media-playback-start"; onClicked: root.running ? root.pause() : root.start() }
                    Btn { icon: "media-skip-forward"; onClicked: root.finish() }
                    Btn { icon: "view-refresh"; onClicked: root.reset() }
                }
            }
        }
    }
}
"""

POMODORO_CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0">
  <kcfgfile name=""/>
  <group name="General">
    <entry name="count" type="Int"><default>0</default></entry>
    <entry name="countDate" type="String"><default></default></entry>
  </group>
</kcfg>
"""


def add(widgets, head):
    widgets["nowplaying"] = ("Duman Now Playing", "Current song with album art; the card takes the album colour",
                             352, 150, head + NOWPLAYING)
    widgets["pomodoro"] = ("Duman Pomodoro", "25 minute focus / 5 minute break timer with Do Not Disturb while you focus",
                           352, 150, head + POMODORO, {"contents/config/main.xml": POMODORO_CONFIG})
