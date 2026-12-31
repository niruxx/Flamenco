import QtQuick
import qs.Commons

Rectangle {
    required property Item controls
    anchors.fill: controls
    anchors.margins: -Theme.sp3
    scale: controls.scale
    visible: controls.visible
    z: 1
    radius: Theme.rLg
    color: Theme.alpha(Theme.mix(Theme.surface, Theme.shadow, Theme.dark ? 0.18 : 0.84),
                       Math.max(0.94, Theme.switcherOp))
    border.color: Theme.alpha(Theme.accent, 0.35)
    MouseArea { anchors.fill: parent }
}
