import QtQuick
import qs.Commons

Rectangle {
    required property Item controls
    anchors.fill: controls
    anchors.margins: -Theme.sp3
    scale: controls.scale
    visible: controls.visible
    z: 1
    radius: Theme.rXxl
    color: Theme.alpha(Theme.surface, Math.max(0.94, Theme.switcherOp))
    border.color: Theme.surfaceStroke
    MouseArea { anchors.fill: parent }
}
