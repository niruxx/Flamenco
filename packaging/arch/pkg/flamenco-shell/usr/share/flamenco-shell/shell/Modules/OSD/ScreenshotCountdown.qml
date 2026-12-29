import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets

PanelWindow {
    id: win
    visible: Screenshot.remaining > 0
    screen: Quickshell.screens.find(s => s.name === Screenshot.screenName) ?? Quickshell.screens[0]
    anchors.top: true
    margins.top: Theme.sp4
    implicitWidth: content.implicitWidth + 2 * Theme.sp4
    implicitHeight: content.implicitHeight + 2 * Theme.sp3
    color: "transparent"
    exclusionMode: ExclusionMode.Normal
    exclusiveZone: 0
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: "flamenco-screenshot-countdown"
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None

    Rectangle {
        anchors.fill: parent
        radius: Theme.rXl
        color: Theme.surface
        border.color: Theme.surfaceStroke
        RowLayout {
            id: content
            anchors.centerIn: parent
            spacing: Theme.sp3
            Rectangle {
                implicitWidth: Theme.controlHeight
                implicitHeight: implicitWidth
                radius: Theme.rLg
                color: Theme.accentContainer
                FText {
                    anchors.centerIn: parent
                    text: Screenshot.remaining
                    color: Theme.onAccentContainer
                    font.pixelSize: Theme.fsLg
                    font.weight: Font.Bold
                }
            }
            ColumnLayout {
                spacing: Theme.sp1
                FText {
                    text: Screenshot.mode === "region" ? I18n.tr("Area selection")
                        : Screenshot.mode === "window" ? I18n.tr("Window capture") : I18n.tr("Screen capture")
                    font.weight: Font.DemiBold
                }
                Rectangle {
                    Layout.fillWidth: true
                    implicitWidth: Math.round(128 * Theme.scale)
                    implicitHeight: 4
                    radius: 2
                    color: Theme.surfaceHighest
                    Rectangle {
                        id: bar
                        property real fraction: 1
                        height: parent.height
                        radius: parent.radius
                        color: Theme.accent
                        width: parent.width * (timer.running ? bar.fraction : Screenshot.remaining / Math.max(1, Screenshot.delay))
                        NumberAnimation {
                            id: timer
                            target: bar
                            property: "fraction"
                            from: 1
                            to: 0
                            duration: Screenshot.delay * 1000
                            running: win.visible && Theme.spatialMotion("panels")
                        }
                    }
                }
            }
            FButton { text: I18n.tr("Cancel"); variant: "tonal"; onClicked: Screenshot.cancel() }
        }
    }
}
