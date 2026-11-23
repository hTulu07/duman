// Duman Menu — black round button with a red dot on the bar; opens a compact launcher: search, all apps, session buttons.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PC3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.private.sessions as Sessions
import org.kde.coreaddons as KCoreAddons

PlasmoidItem {
    id: root
    toolTipMainText: "Applications"
    toolTipSubText: ""
    preferredRepresentation: compactRepresentation

    KCoreAddons.KUser { id: kuser }
    Sessions.SessionManagement { id: sm }

    Kicker.RootModel {
        id: rootModel
        flat: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        Component.onCompleted: refresh()
    }
    readonly property var allApps: rootModel.count > 0 ? rootModel.modelForRow(0) : null

    Kicker.RunnerModel {
        id: runner
        mergeResults: true
        runners: ["krunner_services", "krunner_systemsettings", "calculator"]
        appletInterface: root
    }
    readonly property var results: runner.count > 0 ? runner.modelForRow(0) : null

    compactRepresentation: MouseArea {
        id: btn
        hoverEnabled: true
        Layout.preferredWidth: 40
        Layout.preferredHeight: 40
        Layout.minimumWidth: 40
        onClicked: root.expanded = !root.expanded
        Rectangle {
            anchors.centerIn: parent
            width: 36; height: 36
            radius: 18
            color: btn.containsMouse || root.expanded ? Theme.raised : Theme.black
            border.width: 1
            border.color: Theme.line2
            Rectangle {
                anchors.centerIn: parent
                width: 10; height: 10; radius: 5
                color: Theme.accent
            }
        }
    }

    fullRepresentation: PlasmaExtras.Representation {
        id: popup
        Layout.preferredWidth: 380
        Layout.preferredHeight: 480
        Layout.minimumWidth: 380
        Layout.minimumHeight: 480
        collapseMarginsHint: true

        readonly property bool searching: search.text.length > 0
        readonly property var model: searching ? root.results : root.allApps

        function launch(row) {
            if (!model || row < 0 || row >= model.count) return;
            model.trigger(row, "", null);
            root.expanded = false;
        }

        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) { search.text = ""; list.currentIndex = 0; search.forceActiveFocus(); }
            }
        }

        Rectangle { anchors.fill: parent; color: Theme.bg; radius: Theme.radius }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 12
            spacing: 8

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 36
                radius: Theme.radius
                color: Theme.surface
                border.width: 1
                border.color: search.activeFocus ? Theme.accent : Theme.line2
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 10; anchors.rightMargin: 10
                    spacing: 8
                    Kirigami.Icon { Layout.preferredWidth: 16; Layout.preferredHeight: 16; source: "search-symbolic"; isMask: true; color: Theme.dim }
                    QQC2.TextField {
                        id: search
                        Layout.fillWidth: true
                        background: null
                        color: Theme.text
                        placeholderText: "Search apps and settings"
                        placeholderTextColor: Theme.muted
                        font.family: Theme.sans
                        font.pixelSize: 13
                        onTextChanged: { runner.query = text; list.currentIndex = 0; }
                        Keys.onEscapePressed: root.expanded = false
                        Keys.onDownPressed: list.incrementCurrentIndex()
                        Keys.onUpPressed: list.decrementCurrentIndex()
                        Keys.onReturnPressed: popup.launch(list.currentIndex)
                        Keys.onEnterPressed: popup.launch(list.currentIndex)
                    }
                }
            }

            ListView {
                id: list
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                model: popup.model
                highlightMoveDuration: 0
                boundsBehavior: Flickable.StopAtBounds
                QQC2.ScrollBar.vertical: QQC2.ScrollBar { }
                delegate: Rectangle {
                    id: row
                    required property int index
                    required property var model
                    width: ListView.view.width
                    height: 36
                    radius: Theme.radius
                    color: ListView.isCurrentItem ? Theme.raised : (m.containsMouse ? Qt.alpha(Theme.raised, 0.6) : "transparent")
                    MouseArea {
                        id: m
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: popup.launch(row.index)
                        onContainsMouseChanged: if (containsMouse) list.currentIndex = row.index
                    }
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 8; anchors.rightMargin: 8
                        spacing: 10
                        Kirigami.Icon { Layout.preferredWidth: 22; Layout.preferredHeight: 22; source: row.model.decoration }
                        Text {
                            Layout.fillWidth: true
                            text: row.model.display
                            color: row.ListView.isCurrentItem ? Theme.text : Qt.alpha(Theme.text, 0.85)
                            font.family: Theme.sans
                            font.pixelSize: 13
                            elide: Text.ElideRight
                        }
                        Kirigami.Icon {
                            visible: row.ListView.isCurrentItem
                            Layout.preferredWidth: 12; Layout.preferredHeight: 12
                            source: "keyboard-enter-symbolic"; isMask: true; color: Theme.accent
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: list.count === 0 && popup.searching && !runner.querying
                    text: "No results"
                    color: Theme.dim; font.family: Theme.sans; font.pixelSize: 12
                }
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: Theme.line }

            RowLayout {
                Layout.fillWidth: true
                spacing: 4
                Text {
                    Layout.fillWidth: true
                    text: kuser.fullName || kuser.loginName
                    color: Theme.dim; font.family: Theme.sans; font.pixelSize: 12
                    elide: Text.ElideRight
                }
                Repeater {
                    model: [
                        { icon: "system-lock-screen-symbolic", tip: "Lock", act: () => sm.lock() },
                        { icon: "system-log-out-symbolic", tip: "Log out", act: () => sm.requestLogout() },
                        { icon: "system-reboot-symbolic", tip: "Restart", act: () => sm.requestReboot() },
                        { icon: "system-shutdown-symbolic", tip: "Shut down", act: () => sm.requestShutdown() }
                    ]
                    Rectangle {
                        implicitWidth: 30; implicitHeight: 28
                        radius: Theme.radius
                        color: bm.containsMouse ? Theme.raised : "transparent"
                        Kirigami.Icon { anchors.centerIn: parent; width: 16; height: 16; source: modelData.icon; isMask: true; color: bm.containsMouse ? Theme.text : Theme.dim }
                        MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { root.expanded = false; modelData.act(); } }
                        PC3.ToolTip { text: modelData.tip; visible: bm.containsMouse }
                    }
                }
            }
        }
    }
}
