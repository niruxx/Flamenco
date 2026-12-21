import QtQuick
import qs.Commons

// The shared dock shell, including the curved joins against the screen frame.
Rectangle {
    id: surface
    required property string edge
    required property int thickness
    readonly property var dockConfig: Settings.data.dock
    readonly property bool unityStyle: dockConfig.style === "unity"
    readonly property bool joined: !unityStyle && dockConfig.attachToFrame
    readonly property bool alongTop: edge === "top" || edge === "bottom"
    readonly property int fillet: joined ? Math.min(Math.round(32 * Theme.scale * dockConfig.roundness), Math.floor(thickness / 2)) : 0
    readonly property color background: joined ? Theme.barBg : Theme.panelBg

    radius: unityStyle ? 0 : Math.min(Theme.rXl * dockConfig.roundness, thickness / 2)
    topLeftRadius: joined && (edge === "top" || edge === "left") ? 0 : radius
    topRightRadius: joined && (edge === "top" || edge === "right") ? 0 : radius
    bottomLeftRadius: joined && (edge === "bottom" || edge === "left") ? 0 : radius
    bottomRightRadius: joined && (edge === "bottom" || edge === "right") ? 0 : radius
    color: unityStyle ? Theme.alpha(Theme.unitySurface, 0.82 * dockConfig.opacity)
        : Theme.alpha(background, background.a * dockConfig.opacity)
    border.width: dockConfig.border && !unityStyle && !joined ? 1 : 0
    border.color: Theme.alpha(Theme.border, 0.6 * dockConfig.opacity)
    FrameFillet { host: surface; visible: surface.fillet > 0; first: true }
    FrameFillet { host: surface; visible: surface.fillet > 0; first: false }

    Rectangle {
        visible: surface.unityStyle
        x: surface.edge === "left" ? parent.width - 1 : 0
        y: surface.edge === "top" ? parent.height - 1 : 0
        width: surface.alongTop ? parent.width : 1
        height: surface.alongTop ? 1 : parent.height
        color: Qt.rgba(1, 1, 1, 0.12)
    }
}
