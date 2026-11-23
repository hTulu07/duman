// Duman Calendar — Month at a glance
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property date today: new Date()
    Timer { interval: 60000; running: true; repeat: true; onTriggered: parent.today = new Date() }
    // 42 cells, Monday first
    readonly property var cells: {
        const first = new Date(today.getFullYear(), today.getMonth(), 1);
        const offset = (first.getDay() + 6) % 7;
        const days = new Date(today.getFullYear(), today.getMonth() + 1, 0).getDate();
        const out = [];
        for (let i = 0; i < 42; ++i) { const d = i - offset + 1; out.push(d >= 1 && d <= days ? d : 0); }
        while (out.length > 35 && out.slice(-7).every(d => d === 0)) out.splice(-7, 7);
        return out;
    }

    fullRepresentation: Card {
        id: c
        launch: "korganizer"
        Layout.preferredWidth: 164
        Layout.preferredHeight: 164
        padding: 12
        ColumnLayout {
            anchors.fill: parent
            spacing: 2
            Text {
                text: Qt.formatDate(today, "MMMM").toUpperCase()
                color: c.amber
                font.pixelSize: 11
                font.weight: Font.Bold
                font.letterSpacing: 0.5
            }
            GridLayout {
                columns: 7
                rowSpacing: 0
                columnSpacing: 0
                Layout.fillWidth: true
                Layout.fillHeight: true
                Repeater {
                    model: ["M", "T", "W", "T", "F", "S", "S"]
                    Text {
                        text: modelData
                        color: index > 4 ? Theme.muted : c.subtext
                        font.pixelSize: 9
                        font.weight: Font.DemiBold
                        horizontalAlignment: Text.AlignHCenter
                        Layout.fillWidth: true
                    }
                }
                Repeater {
                    model: cells
                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        readonly property bool isToday: modelData === today.getDate()
                        Rectangle {
                            anchors.centerIn: parent
                            width: 18; height: 18; radius: 9
                            color: c.amber
                            visible: parent.isToday
                        }
                        Text {
                            anchors.centerIn: parent
                            text: modelData > 0 ? modelData : ""
                            color: parent.isToday ? Theme.rail : (index % 7 > 4 ? Theme.muted : c.text)
                            font.pixelSize: 10
                            font.weight: parent.isToday ? Font.Bold : Font.Normal
                        }
                    }
                }
            }
        }
    }
}
