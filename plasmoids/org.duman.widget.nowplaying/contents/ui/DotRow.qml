// A row of dots, the first `on` of `count` lit in `color`.
import QtQuick
Row {
    id: row
    property int count: 20
    property real value: 0          // 0..100
    property color color: Theme.accent
    property color offColor: "#c9c9c4"
    property real dot: 9
    spacing: 4
    Repeater {
        model: row.count
        Rectangle {
            width: row.dot; height: row.dot; radius: row.dot / 2
            color: index < Math.round(row.value / 100 * row.count) ? row.color : row.offColor
        }
    }
}
