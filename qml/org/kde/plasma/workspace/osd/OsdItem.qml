/*
    Duman OSD: line icon · a row of 20 dots (last lit dot red) · dot-matrix percentage.
    Same properties as Plasma's OsdItem.qml (org.kde.plasma.workspace.osd), which this file replaces through
    QML_IMPORT_PATH (see lockscreen/duman-lockscreen.sh). Based on the original by Martin Klapetek and
    Kai Uwe Broulik.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

RowLayout {
    id: root

    property int timeout: 1800
    property var osdValue
    property int osdMaxValue: 100
    property string osdAdditionalText: ""
    property string icon
    property bool showingProgress: false

    readonly property int dots: 20
    readonly property real fraction: showingProgress ? Math.max(0, Math.min(1, Number(osdValue) / 100)) : 0
    readonly property int lit: Math.round(fraction * dots)
    readonly property bool muted: icon.indexOf("muted") >= 0 || (showingProgress && Number(osdValue) === 0)

    spacing: 16

    Kirigami.Icon {
        Layout.leftMargin: 6
        Layout.preferredWidth: 22
        Layout.preferredHeight: 22
        Layout.alignment: Qt.AlignVCenter
        source: root.icon.endsWith("-symbolic") || root.icon === "" ? root.icon : root.icon + "-symbolic"
        isMask: true
        color: root.muted ? "#d71921" : "#eeeeec"
        visible: root.icon !== ""
    }

    // progress: dots
    Row {
        visible: root.showingProgress
        spacing: 5
        Layout.alignment: Qt.AlignVCenter
        Repeater {
            model: root.dots
            Rectangle {
                width: 9; height: 9; radius: 4.5
                color: index >= root.lit ? "#2e2e2e"
                     : index === root.lit - 1 ? "#d71921"
                     : (Number(root.osdValue) > 100 ? "#ffc300" : "#eeeeec")
            }
        }
    }

    Text {
        visible: root.showingProgress
        Layout.preferredWidth: 72
        Layout.rightMargin: 6
        Layout.alignment: Qt.AlignVCenter
        horizontalAlignment: Text.AlignRight
        text: Math.round(Number(root.osdValue))
        color: Number(root.osdValue) > 100 ? "#ffc300" : "#eeeeec"
        font.family: "Doto"
        font.weight: Font.Black
        font.pixelSize: 30
    }

    // text-only OSDs (keyboard layout, "Microphone muted", display switch…)
    Text {
        visible: !root.showingProgress
        Layout.fillWidth: true
        Layout.rightMargin: 6
        horizontalAlignment: Text.AlignHCenter
        text: root.osdValue ?? ""
        color: "#eeeeec"
        font.family: "Space Mono"
        font.pixelSize: 14
        elide: Text.ElideRight
    }
}
