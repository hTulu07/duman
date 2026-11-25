// Duman notification cards: light grey cards stacked in the top-right corner, newest on top.
// Plasma's own popups are pushed off-screen by the KWin rule "duman-hide-notifications" (notify/install.sh);
// critical notifications still use Plasma's popup. Do not disturb: no cards.
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.notificationmanager as NotificationManager

Item {
    id: cards
    property var settings          // NotificationManager.Settings from main.qml
    readonly property int cardWidth: 380
    readonly property int gap: 10

    NotificationManager.Notifications {
        id: popups
        showExpired: false
        showDismissed: false
        showJobs: false
        limit: NotificationManager.Server.inhibited ? 0 : 3    // Do not disturb: no cards
        groupMode: NotificationManager.Notifications.GroupDisabled
        sortMode: NotificationManager.Notifications.SortByDate
        sortOrder: Qt.DescendingOrder
        blacklistedDesktopEntries: cards.settings ? cards.settings.popupBlacklistedApplications : []
        blacklistedNotifyRcNames: cards.settings ? cards.settings.popupBlacklistedServices : []
        // critical ones keep Plasma's own popup (the KWin rule only hides normal notification windows)
        urgencies: NotificationManager.Notifications.NormalUrgency
                   | (cards.settings && cards.settings.lowPriorityPopups ? NotificationManager.Notifications.LowUrgency : 0)
    }

    property var heights: ({})
    function yFor(i) {
        let y = 16;
        for (let k = 0; k < i; ++k) y += (heights[k] || 120) + gap;
        return y;
    }

    Repeater {
        model: popups
        delegate: PlasmaCore.Dialog {
            id: win
            required property int index
            required property var model
            function idx() { return popups.index(win.index, 0); }   // fresh each time: stored indexes go stale
            type: PlasmaCore.Dialog.OnScreenDisplay
            location: PlasmaCore.Types.Floating
            backgroundHints: PlasmaCore.Types.NoBackground
            flags: Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
            title: "Duman Notification"
            visible: true
            x: Screen.virtualX + Screen.width - cards.cardWidth - 16
            y: Screen.virtualY + cards.yFor(index)

            mainItem: Rectangle {
                id: card
                width: cards.cardWidth
                height: col.implicitHeight + 32
                radius: 24
                color: "#e6e6e2"
                onHeightChanged: { const h = cards.heights; h[win.index] = height; cards.heights = h; }

                // 6 s on screen, paused while the pointer is over the card; then it goes to the history
                Timer {
                    id: life
                    interval: 6000
                    running: true
                    onTriggered: {
                        win.visible = false;               // the model does not always drop expired rows at once
                        const h = cards.heights; h[win.index] = -cards.gap; cards.heights = h;
                        popups.expire(win.idx());
                    }
                }

                HoverHandler {
                    onHoveredChanged: hovered ? life.stop() : life.restart()
                }
                TapHandler {
                    onTapped: win.model.hasDefaultAction ? popups.invokeDefaultAction(win.idx(), NotificationManager.Notifications.Close)
                                                        : popups.close(win.idx())
                }

                ColumnLayout {
                    id: col
                    anchors { left: parent.left; right: parent.right; top: parent.top; margins: 16 }
                    spacing: 6
                    RowLayout {
                        spacing: 10
                        Kirigami.Icon {
                            Layout.preferredWidth: 26; Layout.preferredHeight: 26
                            source: win.model.applicationIconName || "preferences-desktop-notification"
                        }
                        Text {
                            Layout.fillWidth: true
                            text: ((win.model.applicationName || "") + " · now").toUpperCase()
                            color: "#77766f"; font.family: "Space Mono"; font.pixelSize: 10; font.letterSpacing: 1
                            elide: Text.ElideRight
                        }
                        Rectangle { width: 7; height: 7; radius: 3.5; color: "#d71921" }
                        Text {
                            text: "✕"; color: "#77766f"; font.pixelSize: 13
                            TapHandler { onTapped: popups.close(win.idx()) }
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: win.model.summary || ""
                        visible: text !== ""
                        color: "#111111"; font.family: "Space Grotesk"; font.weight: Font.DemiBold; font.pixelSize: 14
                        wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight
                    }
                    Text {
                        Layout.fillWidth: true
                        text: win.model.body || ""
                        visible: text !== ""
                        textFormat: Text.StyledText
                        color: "#555555"; font.family: "Space Grotesk"; font.pixelSize: 13
                        wrapMode: Text.Wrap; maximumLineCount: 4; elide: Text.ElideRight
                    }
                    Flow {
                        Layout.fillWidth: true
                        Layout.topMargin: 4
                        spacing: 8
                        visible: (win.model.actionNames || []).length > 0
                        Repeater {
                            model: win.model.actionNames || []
                            Rectangle {
                                required property int index
                                required property string modelData
                                height: 30; radius: 15
                                width: lab.implicitWidth + 26
                                color: index === 0 ? "#d71921" : "#d4d4cf"
                                Text {
                                    id: lab
                                    anchors.centerIn: parent
                                    text: (win.model.actionLabels || [])[parent.index] || parent.modelData
                                    color: parent.index === 0 ? "#ffffff" : "#111111"
                                    font.family: "Space Mono"; font.pixelSize: 11
                                }
                                TapHandler { onTapped: popups.invokeAction(win.idx(), parent.modelData, NotificationManager.Notifications.Close) }
                            }
                        }
                    }
                }
            }
        }
    }
}
