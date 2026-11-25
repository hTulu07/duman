// Duman Glyph Matrix — 25x25 dot display: clock, music wave, charging, 25 min timer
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

    // modes: auto picks music → charging → clock; a click walks auto → clock → music → battery → timer
    readonly property var modes: ["auto", "clock", "music", "battery", "timer"]
    property int modeIndex: 0
    readonly property string chosen: modes[modeIndex]
    readonly property string mode: chosen !== "auto" ? chosen
        : playing ? "music" : charging ? "battery" : "clock"

    Mpris.Mpris2Model { id: mpris }
    readonly property bool playing: !!mpris.currentPlayer && mpris.currentPlayer.playbackStatus === Mpris.PlaybackStatus.Playing
    property int percent: -1
    property bool charging: false
    P5Support.DataSource {
        engine: "executable"
        interval: 20000
        connectedSources: ["b=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1); [ -n \"$b\" ] && cat \"$b/capacity\" \"$b/status\""]
        onNewData: (source, data) => {
            const l = (data.stdout || "").trim().split("\n");
            root.percent = l[0] ? parseInt(l[0]) : -1;
            root.charging = l[1] === "Charging";
        }
    }
    P5Support.DataSource { id: sh; engine: "executable"; onNewData: (s) => disconnectSource(s) }

    property int timerLeft: 25 * 60
    // the bar's island shows the countdown too: it reads the end time from ~/.cache/duman/timer
    onChosenChanged: {
        if (chosen === "timer") {
            timerLeft = 25 * 60;
            sh.connectSource("mkdir -p \"$HOME/.cache/duman\" && echo " + (Date.now() + timerLeft * 1000) + " > \"$HOME/.cache/duman/timer\"");
        } else {
            sh.connectSource("rm -f \"$HOME/.cache/duman/timer\"");
        }
    }
    Timer {
        interval: 1000; repeat: true
        running: root.chosen === "timer" && root.timerLeft > 0
        onTriggered: {
            root.timerLeft -= 1;
            if (root.timerLeft === 0) {
                sh.connectSource("notify-send -a Duman -i alarm-symbolic 'Timer done' '25 minutes are up.'");
                root.modeIndex = 0;
            }
        }
    }

    // 3x5 digits, drawn at 2x (6x10 dots)
    readonly property var font3x5: ({
        "0": ["111","101","101","101","111"], "1": ["010","110","010","010","111"],
        "2": ["111","001","111","100","111"], "3": ["111","001","111","001","111"],
        "4": ["101","101","111","001","001"], "5": ["111","100","111","001","111"],
        "6": ["111","100","111","101","111"], "7": ["111","001","001","001","001"],
        "8": ["111","101","111","101","111"], "9": ["111","101","111","001","111"] })

    fullRepresentation: Card {
        id: c
        variant: "black"
        action: () => root.modeIndex = (root.modeIndex + 1) % root.modes.length
        Layout.preferredWidth: 352
        Layout.preferredHeight: 352
        ColumnLayout {
            anchors.fill: parent
            spacing: 8
            Label {
                onLight: false
                text: "Glyph · " + (root.chosen === "auto" ? "auto · " : "") + root.mode
                    + (root.mode === "timer" ? " · " + Math.floor(root.timerLeft / 60) + ":" + String(root.timerLeft % 60).padStart(2, "0") : "")
            }
            Canvas {
                id: cv
                Layout.fillWidth: true
                Layout.fillHeight: true
                property real t: 0
                readonly property int n: 25
                Timer {
                    interval: (root.mode === "music" || root.mode === "battery") ? 90 : 1000
                    running: true; repeat: true; triggeredOnStart: true
                    onTriggered: { cv.t += interval; cv.requestPaint(); }
                }
                function digit(grid, ch, x0, y0, v) {
                    const g = root.font3x5[ch];
                    for (let r = 0; r < 5; ++r) for (let q = 0; q < 3; ++q)
                        if (g[r][q] === "1") for (let dy = 0; dy < 2; ++dy) for (let dx = 0; dx < 2; ++dx)
                            grid[(y0 + r * 2 + dy) * n + x0 + q * 2 + dx] = v;
                }
                function pair(grid, text, y0, v) {      // two 2x digits centred: 6 + 2 + 6 = 14 wide
                    digit(grid, text[0], 5, y0, v);
                    digit(grid, text[1], 13, y0, v);
                }
                onPaint: {
                    const ctx = getContext("2d");
                    ctx.reset();
                    const grid = new Array(n * n).fill(0);   // 0 off, 1 white, 2 red, 3 yellow
                    const now = new Date();
                    if (root.mode === "clock") {
                        pair(grid, Qt.formatTime(now, "HH"), 1, 1);
                        pair(grid, Qt.formatTime(now, "mm"), 14, 1);
                        grid[Math.min(23, Math.floor(now.getSeconds() * 24 / 60)) * n + 23] = 2;
                    } else if (root.mode === "timer") {
                        const m = String(Math.floor(root.timerLeft / 60)).padStart(2, "0");
                        const s = String(root.timerLeft % 60).padStart(2, "0");
                        pair(grid, m, 1, 1);
                        pair(grid, s, 14, 1);
                        const lit = Math.round(root.timerLeft / (25 * 60) * 23);
                        for (let r = 0; r < lit; ++r) grid[(23 - r) * n + 23] = 2;
                    } else if (root.mode === "music") {
                        for (let q = 1; q < n - 1; ++q) {
                            const h = root.playing ? Math.round(3 + 9 * Math.abs(Math.sin(t / 380 + q * 0.55) * Math.cos(t / 900 + q * 0.21))) : 1;
                            for (let r = 12 - h; r <= 12 + h; ++r) grid[r * n + q] = (r === 12 - h || r === 12 + h) ? 2 : 1;
                        }
                    } else {   // battery
                        for (let q = 2; q <= 21; ++q) { grid[6 * n + q] = 1; grid[18 * n + q] = 1; }
                        for (let r = 6; r <= 18; ++r) { grid[r * n + 2] = 1; grid[r * n + 21] = 1; }
                        for (let r = 10; r <= 14; ++r) grid[r * n + 22] = 1;
                        const full = Math.round(Math.max(0, root.percent) / 100 * 18);
                        const sweep = root.charging ? Math.floor(t / 150) % (full + 6) : -1;
                        for (let q = 0; q < full; ++q) for (let r = 8; r <= 16; ++r)
                            grid[r * n + 3 + q] = (q === sweep) ? 1 : 3;
                    }
                    const pitch = Math.min(width, height) / n;
                    const ox = (width - pitch * n) / 2, oy = (height - pitch * n) / 2;
                    const colors = ["#1c1c1c", "#eeeeec", "#d71921", "#ffc300"];
                    for (let i = 0; i < n * n; ++i) {
                        ctx.fillStyle = colors[grid[i]];
                        ctx.beginPath();
                        ctx.arc(ox + (i % n + 0.5) * pitch, oy + (Math.floor(i / n) + 0.5) * pitch, pitch * 0.36, 0, 2 * Math.PI);
                        ctx.fill();
                    }
                }
            }
        }
    }
}
