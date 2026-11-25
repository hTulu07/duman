// Duman Menu — black round button with a red dot; opens the app drawer: search, every app as a plate grid, session buttons.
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
        Layout.preferredWidth: 492
        Layout.preferredHeight: 540
        Layout.minimumWidth: 492
        Layout.minimumHeight: 540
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

        Rectangle { anchors.fill: parent; color: Theme.black; radius: 24; border.width: 1; border.color: "#1fffffff" }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 12
            spacing: 8

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 36
                radius: 18
                color: "#151515"
                border.width: 1
                border.color: search.activeFocus ? Theme.accent : "transparent"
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
                        Keys.onDownPressed: list.moveCurrentIndexDown()
                        Keys.onUpPressed: list.moveCurrentIndexUp()
                        Keys.onTabPressed: list.moveCurrentIndexRight()
                        Keys.onReturnPressed: popup.launch(list.currentIndex)
                        Keys.onEnterPressed: popup.launch(list.currentIndex)
                    }
                }
            }

            // drawer: every app as a round line-icon plate with its name, 5 per row
            GridView {
                id: list
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                model: popup.model
                cellWidth: Math.floor(width / 5)
                cellHeight: 96
                highlightMoveDuration: 0
                keyNavigationWraps: true
                boundsBehavior: Flickable.StopAtBounds
                QQC2.ScrollBar.vertical: QQC2.ScrollBar { }
                delegate: Item {
                    id: cell
                    required property int index
                    required property var model
                    readonly property bool current: GridView.isCurrentItem
                    width: list.cellWidth
                    height: list.cellHeight
                    MouseArea {
                        id: m
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: popup.launch(cell.index)
                        onContainsMouseChanged: if (containsMouse) list.currentIndex = cell.index
                    }
                    Rectangle {
                        id: ring
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 6
                        width: 58; height: 58; radius: 29
                        color: "transparent"
                        border.width: 2
                        border.color: cell.current ? Theme.accent : "transparent"
                    }
                    Kirigami.Icon {
                        anchors.centerIn: ring
                        width: 50; height: 50
                        source: cell.model.decoration
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 70
                        width: parent.width - 8
                        horizontalAlignment: Text.AlignHCenter
                        text: cell.model.display
                        color: cell.current ? Theme.text : Theme.dim
                        font.family: Theme.mono
                        font.pixelSize: 10
                        elide: Text.ElideRight
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: list.count === 0 && popup.searching && !runner.querying
                    text: "No results"
                    color: Theme.dim; font.family: Theme.mono; font.pixelSize: 12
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
