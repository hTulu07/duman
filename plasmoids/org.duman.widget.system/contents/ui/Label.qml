// Small uppercase Space Mono label used on every card.
import QtQuick
Text {
    property bool onLight: true
    color: onLight ? "#77766f" : "#8f8d87"
    font.family: Theme.mono
    font.pixelSize: 10
    font.letterSpacing: 1
    font.capitalization: Font.AllUppercase
}
