import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets

// The desktop's right-click menu: wallpaper, widgets, a terminal, the display and
// appearance settings.
PanelWindow {
    id: root

    required property bool shown
    required property point at
    required property string screenName
    signal dismissed()

    function run(f) {
        dismissed();
        f();
    }

    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.namespace: shown ? "flamenco-desktop-menu" : "flamenco-dismiss"
    WlrLayershell.keyboardFocus: shown ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    color: "transparent"

    MouseArea {
        anchors.fill: parent
        focus: root.shown
        Keys.onEscapePressed: root.dismissed()
        acceptedButtons: Qt.AllButtons
        onPressed: root.dismissed()
    }

    Rectangle {
        visible: root.shown
        width: 250
        height: col.implicitHeight + 12
        x: Math.max(0, Math.min(root.at.x, root.width - width))
        y: Math.max(0, Math.min(root.at.y, root.height - height))
        radius: Theme.rLg
        color: Theme.popupBg
        border.width: 1
        border.color: Theme.alpha(Theme.border, 0.7)

        ColumnLayout {
            id: col
            anchors.fill: parent
            anchors.margins: 6
            spacing: 0
            MenuItemRow { label: I18n.tr("Change wallpaper…"); leadIcon: "wallpaper"; onActivated: root.run(() => Panels.open("wallpaper", root.screenName)) }
            MenuItemRow { label: I18n.tr("Next wallpaper"); leadIcon: "shuffle"; onActivated: root.run(() => Wallpapers.random(root.screenName)) }
            Rectangle { Layout.fillWidth: true; Layout.margins: 4; implicitHeight: 1; color: Theme.alpha(Theme.text, 0.08) }
            MenuItemRow { label: I18n.tr("Add or arrange widgets"); leadIcon: "widgets"; onActivated: root.run(() => Panels.editWidgets(root.screenName)) }
            MenuItemRow {
                label: Settings.data.desktop.enabled ? I18n.tr("Hide desktop widgets") : I18n.tr("Show desktop widgets")
                leadIcon: Settings.data.desktop.enabled ? "visibility_off" : "visibility"
                onActivated: root.run(() => Settings.data.desktop.enabled = !Settings.data.desktop.enabled)
            }
            Rectangle { Layout.fillWidth: true; Layout.margins: 4; implicitHeight: 1; color: Theme.alpha(Theme.text, 0.08) }
            MenuItemRow { label: I18n.tr("Open a terminal"); leadIcon: "terminal"; onActivated: root.run(() => Quickshell.execDetached(Paths.term([]))) }
            MenuItemRow { label: I18n.tr("Files"); leadIcon: "folder_open"; onActivated: root.run(() => Paths.openUrl(Paths.home)) }
            Rectangle { Layout.fillWidth: true; Layout.margins: 4; implicitHeight: 1; color: Theme.alpha(Theme.text, 0.08) }
            MenuItemRow { label: I18n.tr("Display settings"); leadIcon: "monitor"; onActivated: root.run(() => Panels.openSettings("displays")) }
            MenuItemRow { label: I18n.tr("Appearance"); leadIcon: "palette"; onActivated: root.run(() => Panels.openSettings("appearance")) }
            MenuItemRow { label: I18n.tr("Settings"); leadIcon: "settings"; onActivated: root.run(() => Panels.openSettings("")) }
        }
    }
}
