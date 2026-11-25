// Duman Control — a small pill on the bar ("● 2", red dot when there are notifications); click opens the control card: clock, status,
// quick toggles, sliders, sound output switching, notifications and session buttons.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.volume as Vol
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.bluezqt as BluezQt
import org.kde.notificationmanager as NotificationManager
import org.kde.plasma.private.brightnesscontrolplugin
import org.kde.plasma.private.batterymonitor
import org.kde.plasma.private.sessions as Sessions
import org.kde.plasma.workspace.dbus as DBus
import org.kde.kcmutils as KCMUtils
import org.kde.kitemmodels as KItemModels

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    toolTipMainText: "Control"
    toolTipSubText: notifications.count > 0 ? notifications.count + " notifications" : "No notifications"

    // bar pill; the dot blinks red three times when a notification arrives
    property int lastCount: 0
    // the lock screen runs in another process and cannot see this model: it reads the count from a file
    function publishCount() {
        run("mkdir -p \"$HOME/.cache/duman\" && echo " + notifications.count + " > \"$HOME/.cache/duman/notifications\"");
    }
    Component.onCompleted: publishCount()

    // Duman notification cards (replace Plasma's popups; see NotificationCards.qml)
    NotificationCards { settings: notifSettings }
    compactRepresentation: MouseArea {
        id: pill
        hoverEnabled: true
        Layout.preferredWidth: pillBg.width + 8
        Layout.minimumWidth: Layout.preferredWidth
        onClicked: root.expanded = !root.expanded
        Rectangle {
            id: pillBg
            anchors.centerIn: parent
            height: 30
            width: pillRow.implicitWidth + 26
            radius: 15
            color: pill.containsMouse || root.expanded ? Theme.line2 : Theme.raised
            Row {
                id: pillRow
                anchors.centerIn: parent
                spacing: 8
                Rectangle {
                    id: pillDot
                    anchors.verticalCenter: parent.verticalCenter
                    width: 8; height: 8; radius: 4
                    color: notifications.count > 0 ? Theme.accent : Theme.muted
                    SequentialAnimation {
                        id: blink
                        loops: 3
                        NumberAnimation { target: pillDot; property: "opacity"; to: 0.1; duration: 300 }
                        NumberAnimation { target: pillDot; property: "opacity"; to: 1; duration: 300 }
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: String(notifications.count)
                    color: Theme.text
                    font.family: Theme.mono
                    font.pixelSize: 12
                }
            }
        }
        Connections {
            target: notifications
            function onCountChanged() {
                if (notifications.count > root.lastCount) blink.restart();
                root.lastCount = notifications.count;
                root.publishCount();
            }
        }
    }

    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.now = new Date() }

    // "sound", "notifications" or ""
    property string openSection: ""
    function toggleSection(name) { openSection = openSection === name ? "" : name; }

    // ── helpers ──
    P5Support.DataSource { id: shell; engine: "executable"; onNewData: (source) => disconnectSource(source) }
    function run(cmd) { shell.connectSource(cmd); }
    function openKcm(name) { KCMUtils.KCMLauncher.openSystemSettings(name); }
    function ago(d) {
        const s = Math.max(0, (root.now - d) / 1000);
        return s < 60 ? "now" : s < 3600 ? Math.floor(s / 60) + "m" : s < 86400 ? Math.floor(s / 3600) + "h" : Math.floor(s / 86400) + "d";
    }

    // ── backends (from Gece Control) ──
    Sessions.SessionManagement { id: sm }
    readonly property var sink: Vol.PreferredDevice.sink
    readonly property var source: Vol.PreferredDevice.source

    PlasmaNM.EnabledConnections { id: nmEnabled }
    PlasmaNM.Handler { id: nmHandler }
    PlasmaNM.NetworkStatus { id: nmStatus }

    readonly property var bt: BluezQt.Manager
    readonly property bool btOn: bt.bluetoothOperational && !bt.bluetoothBlocked
    function btStatus() {
        if (!btOn) return "Off";
        for (var i = 0; i < bt.devices.length; ++i)
            if (bt.devices[i].connected) return bt.devices[i].name;
        return "On";
    }
    function toggleBt() {
        var enable = !bt.bluetoothOperational;
        bt.bluetoothBlocked = !enable;
        for (var i = 0; i < bt.adapters.length; ++i) bt.adapters[i].powered = enable;
    }

    NotificationManager.Settings { id: notifSettings }
    readonly property bool dnd: {
        var until = notifSettings.notificationsInhibitedUntil;
        return (!isNaN(until.getTime()) && Date.now() < until.getTime()) || notifSettings.notificationsInhibitedByApplication;
    }
    function toggleDnd() {
        if (dnd) {
            notifSettings.notificationsInhibitedUntil = undefined;
            notifSettings.revokeApplicationInhibitions();
        } else {
            var d = new Date(); d.setFullYear(d.getFullYear() + 1);
            notifSettings.notificationsInhibitedUntil = d;
        }
        notifSettings.save();
    }
    NotificationManager.Notifications {
        id: notifications
        showExpired: true
        showDismissed: true
        showJobs: false
        groupMode: NotificationManager.Notifications.GroupDisabled
    }

    DBus.Properties {
        id: nightLight
        busType: DBus.BusType.Session
        service: "org.kde.KWin.NightLight"
        path: "/org/kde/KWin/NightLight"
        iface: "org.kde.KWin.NightLight"
        readonly property bool configured: Boolean(properties.enabled)
        readonly property bool on: configured && !Boolean(properties.inhibited)
    }

    InhibitionControl { id: inhibition }
    PowerProfilesControl { id: profiles }
    readonly property var profileNames: ({ "power-saver": "Power save", "balanced": "Balanced", "performance": "Performance" })
    function cycleProfile() {
        var order = ["power-saver", "balanced", "performance"].filter(p => profiles.profiles.indexOf(p) >= 0);
        if (order.length === 0) return;
        var next = order[(order.indexOf(profiles.activeProfile) + 1) % order.length];
        run("gdbus call --system --dest org.freedesktop.UPower.PowerProfiles --object-path /org/freedesktop/UPower/PowerProfiles "
            + "--method org.freedesktop.DBus.Properties.Set org.freedesktop.UPower.PowerProfiles ActiveProfile \"<'" + next + "'>\"");
    }

    ScreenBrightnessControl { id: brightness; isSilent: true }
    property var mainDisplay: null
    Connections {
        target: brightness.displays
        function update() {
            const roles = ["displayName", "brightness", "maxBrightness"].map(r => target.KItemModels.KRoleNames.role(r));
            if (target.rowCount() < 1) { root.mainDisplay = null; return; }
            const idx = target.index(0, 0);
            root.mainDisplay = { name: target.data(idx, roles[0]), value: target.data(idx, roles[1]), max: target.data(idx, roles[2]) };
        }
        function onDataChanged() { update(); }
        function onModelReset() { update(); }
        function onRowsInserted() { update(); }
        function onRowsRemoved() { update(); }
    }

    property int batteryPercent: -1
    property string batteryState: ""
    P5Support.DataSource {
        engine: "executable"
        interval: 30000
        connectedSources: ["b=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1); [ -n \"$b\" ] && cat \"$b/capacity\" \"$b/status\""]
        onNewData: (source, data) => {
            const lines = (data.stdout || "").trim().split("\n");
            root.batteryPercent = lines[0] ? parseInt(lines[0]) : -1;
            root.batteryState = lines[1] || "";
        }
    }

    // ── sound output models ──
    Vol.PulseObjectFilterModel {
        id: sinks
        filterVirtualDevices: true
        filterOutInactiveDevices: true
        sourceModel: Vol.SinkModel {}
    }
    Vol.PulseObjectFilterModel {
        id: streams
        filters: [{ role: "VirtualStream", value: false }]
        sourceModel: Vol.SinkInputModel {}
    }

    readonly property string volumeIcon: !sink || sink.muted ? "audio-volume-muted-symbolic"
        : sink.volume > Vol.PulseAudio.NormalVolume * 0.66 ? "audio-volume-high-symbolic"
        : sink.volume > Vol.PulseAudio.NormalVolume * 0.33 ? "audio-volume-medium-symbolic" : "audio-volume-low-symbolic"

    fullRepresentation: Item {
        Layout.preferredWidth: 360
        Layout.preferredHeight: card.implicitHeight + 12
        Layout.minimumWidth: 360
        Layout.minimumHeight: Layout.preferredHeight
        Layout.maximumHeight: Layout.preferredHeight

        Rectangle {
            id: card
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 6 }
            implicitHeight: col.implicitHeight + 28
            radius: Theme.radius
            color: "transparent"      // the popup dialog already draws the background

            ColumnLayout {
                id: col
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 14 }
                spacing: 10

                // header: clock + status icons, date line
                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        text: Qt.formatTime(root.now, "HH:mm")
                        color: Theme.text
                        font.family: Theme.dot
                        font.weight: Font.Black
                        font.pixelSize: 40
                    }
                    Item { Layout.fillWidth: true }
                    Repeater {
                        model: [
                            { icon: nmEnabled.wirelessEnabled ? (nmStatus.connectivity === 4 ? "network-wireless-symbolic" : "network-wireless-disconnected-symbolic") : "network-wireless-offline-symbolic", on: nmEnabled.wirelessEnabled },
                            { icon: root.btOn ? "network-bluetooth-symbolic" : "network-bluetooth-inactive-symbolic", on: root.btOn },
                            { icon: root.volumeIcon, on: !!root.sink && !root.sink.muted },
                            { icon: root.batteryState === "Charging" ? "battery-good-charging-symbolic" : "battery-good-symbolic", on: true, hide: root.batteryPercent < 0 }
                        ]
                        Kirigami.Icon {
                            visible: !modelData.hide
                            Layout.preferredWidth: 14; Layout.preferredHeight: 14
                            source: modelData.icon
                            isMask: true
                            color: modelData.on ? Theme.text : Theme.muted
                        }
                    }
                }
                Text {
                    Layout.topMargin: -8
                    text: (root.now.toLocaleDateString(Qt.locale("en_US"), "dddd · d MMMM") + (root.batteryPercent >= 0 ? "  ·  " + root.batteryPercent + "%" : "")).toUpperCase()
                    color: Theme.dim
                    font.family: Theme.mono
                    font.pixelSize: 10
                    font.letterSpacing: 2
                }

                // quick toggles
                GridLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 8
                    columns: 4
                    rowSpacing: 10
                    columnSpacing: 0
                    Tile {
                        Layout.fillWidth: true
                        iconName: "network-wireless-symbolic"
                        title: "Wi-Fi"
                        subtitle: !nmEnabled.wirelessEnabled ? "Off" : (nmStatus.connectivity === 4 ? "Connected" : "Not connected")
                        active: nmEnabled.wirelessEnabled
                        onClicked: nmHandler.enableWireless(!nmEnabled.wirelessEnabled)
                        onDetails: root.openKcm("kcm_networkmanagement")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "network-bluetooth-symbolic"
                        title: "Bluetooth"
                        subtitle: root.btStatus()
                        active: root.btOn
                        onClicked: root.toggleBt()
                        onDetails: root.openKcm("kcm_bluetooth")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "notifications-disabled-symbolic"
                        title: "Focus"
                        subtitle: "Do not disturb · " + (root.dnd ? "on" : "off")
                        active: root.dnd
                        alert: true
                        onClicked: root.toggleDnd()
                        onDetails: root.openKcm("kcm_notifications")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "redshift-status-on"
                        title: "Night"
                        subtitle: nightLight.on ? "On" : "Off"
                        active: nightLight.on
                        onClicked: nightLight.configured ? NightLightInhibitor.toggleInhibition() : root.openKcm("kcm_nightlight")
                        onDetails: root.openKcm("kcm_nightlight")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "speedometer"
                        title: "Power"
                        subtitle: root.profileNames[profiles.activeProfile] || "Unavailable"
                        active: profiles.activeProfile === "performance"
                        onClicked: root.cycleProfile()
                        onDetails: root.openKcm("kcm_powerdevilprofilesconfig")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "system-suspend-uninhibited"
                        title: "Awake"
                        subtitle: inhibition.isManuallyInhibited ? "On" : "Off"
                        active: inhibition.isManuallyInhibited
                        onClicked: inhibition.isManuallyInhibited ? inhibition.uninhibit() : inhibition.inhibit("Duman Control")
                        onDetails: root.openKcm("kcm_powerdevilprofilesconfig")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "video-display-symbolic"
                        title: "Screen"
                        subtitle: "Display settings"
                        onClicked: { root.expanded = false; root.openKcm("kcm_kscreen"); }
                        onDetails: root.openKcm("kcm_kscreen")
                    }
                    Tile {
                        Layout.fillWidth: true
                        iconName: "configure-symbolic"
                        title: "Settings"
                        subtitle: "System Settings"
                        onClicked: { root.expanded = false; root.run("systemsettings"); }
                        onDetails: root.run("systemsettings")
                    }
                }

                // sliders
                DumanSlider {
                    Layout.fillWidth: true
                    visible: !!root.sink
                    iconName: root.volumeIcon
                    from: Vol.PulseAudio.MinimalVolume
                    to: Vol.PulseAudio.NormalVolume
                    value: root.sink ? root.sink.volume : 0
                    onMoved: (v) => { root.sink.volume = Math.round(v); root.sink.muted = false; }
                    onIconClicked: root.sink.muted = !root.sink.muted
                }
                DumanSlider {
                    Layout.fillWidth: true
                    visible: brightness.isBrightnessAvailable && !!root.mainDisplay
                    iconName: "brightness-high-symbolic"
                    from: root.mainDisplay && root.mainDisplay.max > 100 ? 1 : 0
                    to: root.mainDisplay ? root.mainDisplay.max : 100
                    value: root.mainDisplay ? root.mainDisplay.value : 0
                    onMoved: (v) => brightness.setBrightness(root.mainDisplay.name, Math.round(v))
                    onIconClicked: root.openKcm("kcm_kscreen")
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: Theme.line }

                // sound output
                SectionHeader {
                    Layout.fillWidth: true
                    Layout.topMargin: -4
                    title: "Sound output"
                    info: {
                        if (!root.sink) return "";
                        const p = root.sink.ports && root.sink.ports[root.sink.activePortIndex];
                        return p ? p.description : (root.sink.description || "");
                    }
                    open: root.openSection === "sound"
                    onToggled: root.toggleSection("sound")
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    visible: root.openSection === "sound"
                    spacing: 4
                    Text {
                        visible: sinks.count === 0
                        text: "No output devices"
                        color: Theme.dim; font.family: Theme.sans; font.pixelSize: 12
                    }
                    Repeater {
                        model: sinks
                        delegate: Rectangle {
                            required property var model
                            readonly property var dev: model.PulseObject
                            Layout.fillWidth: true
                            implicitHeight: 30
                            radius: Theme.radius
                            color: dev.default ? Qt.alpha(Theme.accent, 0.16) : (m.containsMouse ? Theme.raised : "transparent")
                            MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: dev.default = true }
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 8; anchors.rightMargin: 8
                                spacing: 8
                                Rectangle {
                                    Layout.preferredWidth: 10; Layout.preferredHeight: 10; radius: 5
                                    color: dev.default ? Theme.accent : "transparent"
                                    border.width: 1; border.color: dev.default ? Theme.accent : Theme.muted
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: dev.description || dev.name
                                    color: dev.default ? Theme.text : Theme.dim
                                    font.family: Theme.sans; font.pixelSize: 12
                                    elide: Text.ElideRight
                                }
                            }
                        }
                    }
                    Text {
                        Layout.topMargin: 4
                        visible: streams.count > 0
                        text: "APPS"
                        color: Theme.muted; font.family: Theme.sans; font.pixelSize: 9; font.weight: Font.DemiBold; font.letterSpacing: 1
                    }
                    Repeater {
                        model: streams
                        delegate: ColumnLayout {
                            required property var model
                            readonly property var st: model.PulseObject
                            Layout.fillWidth: true
                            spacing: 0
                            Text {
                                Layout.fillWidth: true
                                Layout.leftMargin: 24
                                text: st.client ? st.client.name : st.name
                                color: Theme.dim; font.family: Theme.sans; font.pixelSize: 11
                                elide: Text.ElideRight
                            }
                            DumanSlider {
                                Layout.fillWidth: true
                                iconName: st.muted ? "audio-volume-muted-symbolic" : "audio-volume-high-symbolic"
                                from: Vol.PulseAudio.MinimalVolume
                                to: Vol.PulseAudio.NormalVolume
                                value: st.volume
                                onMoved: (v) => { st.volume = Math.round(v); st.muted = false; }
                                onIconClicked: st.muted = !st.muted
                            }
                        }
                    }
                }

                // notifications
                SectionHeader {
                    Layout.fillWidth: true
                    title: "Notifications"
                    info: notifications.count > 0 ? String(notifications.count) : ""
                    open: root.openSection === "notifications"
                    onToggled: root.toggleSection("notifications")
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    visible: root.openSection === "notifications"
                    spacing: 4
                    Text {
                        visible: notifications.count === 0
                        text: "No notifications"
                        color: Theme.dim; font.family: Theme.sans; font.pixelSize: 12
                        Layout.leftMargin: 6
                    }
                    ListView {
                        id: notifList
                        Layout.fillWidth: true
                        Layout.preferredHeight: Math.min(contentHeight, 320)
                        visible: count > 0
                        clip: true
                        spacing: 4
                        model: notifications
                        delegate: NotificationItem {
                            width: ListView.view.width
                            when: root.ago(model.created)
                            onDismiss: notifications.close(notifications.index(index, 0))
                        }
                    }
                    Text {
                        Layout.alignment: Qt.AlignRight
                        visible: notifications.count > 0
                        text: "Clear all"
                        color: clearMouse.containsMouse ? Theme.accent : Theme.dim
                        font.family: Theme.sans; font.pixelSize: 11
                        MouseArea { id: clearMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: notifications.clear(NotificationManager.Notifications.ClearExpired) }
                    }
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: Theme.line }

                // footer
                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: -4
                    spacing: 2
                    IconButton {
                        iconName: !root.source || root.source.muted ? "microphone-sensitivity-muted-symbolic" : "audio-input-microphone-symbolic"
                        tip: !root.source ? "No microphone" : (root.source.muted ? "Microphone muted" : "Microphone on")
                        active: !!root.source && root.source.muted
                        onClicked: if (root.source) root.source.muted = !root.source.muted
                    }
                    IconButton { iconName: "camera-photo-symbolic"; tip: "Screenshot"; onClicked: root.run("spectacle -r") }
                    Item { Layout.fillWidth: true }
                    IconButton { iconName: "configure-symbolic"; tip: "System Settings"; onClicked: root.run("systemsettings") }
                    IconButton { iconName: "system-lock-screen-symbolic"; tip: "Lock"; onClicked: sm.lock() }
                    IconButton { iconName: "system-shutdown-symbolic"; tip: "Shut down / Restart"; onClicked: sm.requestLogoutPrompt() }
                }
            }
        }
    }
}
