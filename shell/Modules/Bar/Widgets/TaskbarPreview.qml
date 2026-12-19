import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets

PopupWindow {
    id: root

    property Item target: null
    readonly property var wins: target?.wins ?? []
    // Nested niri's older dmabuf protocol cannot safely capture windows.
    readonly property bool canCapture: !Quickshell.screens.some(s => s.name === "winit")
    anchor.item: target
    anchor.edges: Theme.barPos === "bottom" ? Edges.Top : Theme.barPos === "left" ? Edges.Right : Theme.barPos === "right" ? Edges.Left : Edges.Bottom
    anchor.gravity: anchor.edges
    visible: !!target?.visible && wins.length > 0 && !Panels.activeWindowMenu
    onVisibleChanged: if (!visible) target = null
    color: "transparent"
    implicitWidth: 256
    implicitHeight: Math.min(wins.length * 172 + 12, (screen?.height ?? 900) * 0.7)

    Timer {
        interval: 220
        running: root.visible && !root.target?.hovered && !overPreview.hovered
        onTriggered: root.target = null
    }

    Rectangle {
        anchors.fill: parent
        radius: Theme.rLg
        color: Theme.popupBg
        border.color: Theme.border
        HoverHandler { id: overPreview }

        ListView {
            id: list
            anchors.fill: parent
            anchors.margins: 6
            clip: true
            model: root.visible ? root.wins : []
            delegate: Rectangle {
                id: card
                required property var modelData
                width: list.width
                height: 172
                radius: Theme.rSm
                color: "transparent"

                Loader {
                    id: shot
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: 6
                    width: parent.width - 12
                    height: 132
                    readonly property var sourceWindow: root.canCapture ? ToplevelManager.toplevels.values.find(t => t.appId === card.modelData.app_id && t.title === card.modelData.title) ?? null : null
                    active: sourceWindow !== null
                    sourceComponent: Item {
                        readonly property bool ready: capture.hasContent
                        ScreencopyView {
                            id: capture
                            anchors.centerIn: parent
                            readonly property real aspect: hasContent && sourceSize.height > 0 ? sourceSize.width / sourceSize.height : 16 / 9
                            width: Math.min(parent.width, parent.height * aspect)
                            height: width / aspect
                            captureSource: shot.sourceWindow
                            live: false
                        }
                    }
                }
                AppIcon {
                    anchors.centerIn: shot
                    visible: !shot.item?.ready
                    implicitSize: 52
                    name: Apps.iconFor(card.modelData.app_id)
                }
                FText {
                    anchors.horizontalCenter: parent.horizontalCenter
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 8
                    width: parent.width - 16
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                    text: card.modelData.title || card.modelData.app_id
                }
                StateLayer {
                    onClicked: {
                        Niri.focusWindow(card.modelData.id);
                        root.target = null;
                    }
                }
            }
        }
    }
}
