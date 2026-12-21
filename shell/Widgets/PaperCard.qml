import QtQuick
import Quickshell.Widgets
import qs.Commons

ClippingRectangle {
    id: paper
    required property real distance
    required property bool stacked
    property bool profiles: false
    readonly property real depth: Math.min(1, Math.abs(distance))
    radius: Math.max(8, width * 0.055)
    color: Theme.surfaceHigh
    scale: 1 - depth * (profiles ? 0.25 : stacked ? 0.2 : 0.16)
    rotation: Math.sign(distance) * depth * (stacked ? 0 : 8)
    z: 10 - Math.abs(distance)
    Rectangle {
        z: 10
        anchors.fill: parent
        radius: paper.radius
        color: Qt.rgba(0, 0, 0, paper.depth * (paper.profiles ? 0.52 : 0.22))
        border.width: 2
        border.color: paper.profiles ? Qt.rgba(0.83, 0.76, 1, 1 - paper.depth) : Qt.rgba(1, 1, 1, 0.68 - paper.depth * 0.55)
    }
}
