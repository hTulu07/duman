/*
 Duman window switcher (Alt+Tab): open windows as round line-icon plates on a black card,
 the selected one gets a red ring and a light caption. Structure follows KWin's "Large Icons"
 switcher by Martin Gräßlin.

 SPDX-License-Identifier: GPL-2.0-or-later
 */
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.kwin as KWin

KWin.TabBoxSwitcher {
    id: tabBox

    currentIndex: (instantiator.object as DumanDialog)?.currentIndex ?? currentIndex

    Instantiator {
        id: instantiator
        active: tabBox.visible
        delegate: DumanDialog { }
    }

    component DumanDialog: PlasmaCore.Dialog {
        property alias currentIndex: list.currentIndex
        location: PlasmaCore.Types.Floating
        backgroundHints: PlasmaCore.Types.NoBackground
        visible: tabBox.visible
        flags: Qt.ToolTip | Qt.X11BypassWindowManagerHint
        x: tabBox.screenGeometry.x + tabBox.screenGeometry.width * 0.5 - card.width * 0.5
        y: tabBox.screenGeometry.y + tabBox.screenGeometry.height * 0.5 - card.height * 0.5

        mainItem: Rectangle {
            id: card
            readonly property int cell: 96
            // screenGeometry can still be 0x0 when the card is first sized, so the row length is capped by a
            // constant (12 x 96 px fits a 1280 px screen) instead of being derived from the screen width
            readonly property int perRow: 12
            readonly property int n: Math.max(1, list.count)
            width: Math.min(n, perRow) * cell + 48
            height: Math.ceil(n / perRow) * 120 + 44
            radius: 28
            color: "#e6000000"
            border.width: 1
            border.color: "#1fffffff"

            GridView {
                id: list
                anchors.fill: parent
                anchors.margins: 22
                cellWidth: card.cell
                cellHeight: 120
                model: tabBox.model
                currentIndex: tabBox.currentIndex
                focus: true
                keyNavigationWraps: true
                highlightMoveDuration: 0
                interactive: false

                delegate: Item {
                    required property int index
                    required property var model
                    readonly property bool sel: index === list.currentIndex
                    width: card.cell
                    height: 120

                    Rectangle {
                        id: ring
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 4
                        width: 72; height: 72; radius: 36
                        color: "transparent"
                        border.width: 3
                        border.color: parent.sel ? "#d71921" : "transparent"
                    }
                    Kirigami.Icon {
                        anchors.centerIn: ring
                        width: 62; height: 62
                        source: parent.model.icon
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 86
                        width: card.cell - 8
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideRight
                        text: parent.model.caption
                        color: parent.sel ? "#eeeeec" : "#7d7b76"
                        font.family: "Space Mono"
                        font.pixelSize: 11
                    }
                    TapHandler {
                        onSingleTapped: list.currentIndex === index ? tabBox.model.activate(index) : list.currentIndex = index
                        onDoubleTapped: tabBox.model.activate(index)
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: list.count === 0
                    text: "NO OPEN WINDOWS"
                    color: "#7d7b76"
                    font.family: "Space Mono"
                    font.pixelSize: 12
                }
            }

            Connections {
                target: tabBox
                function onCurrentIndexChanged() { list.currentIndex = tabBox.currentIndex; }
            }
            Keys.onPressed: event => {
                if (event.key === Qt.Key_Left) list.moveCurrentIndexLeft();
                else if (event.key === Qt.Key_Right) list.moveCurrentIndexRight();
                else if (event.key === Qt.Key_Up) list.moveCurrentIndexUp();
                else if (event.key === Qt.Key_Down) list.moveCurrentIndexDown();
            }
        }

        onSceneGraphError: () => {}
    }
}
