import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

Variants {
    model: Panels.screensFor("notifications")

    OverlayPanel {
        id: panel
        // the drop-down; the shade (Settings → Notifications → Style) is NotificationShade
        name: Settings.data.notifications.style === "shade" ? "notifications-panel" : "notifications"
        hAlign: "right"
        // Follow the bell in the built-in layouts despite legacy side placement.
        placement: ["flamenco", "flamenco-legacy"].includes(Settings.data.appearance.layoutPreset) ? "bar" : (Settings.data.notifications.panelPlacement || "bar")
        cardWidth: Math.round(440 * Theme.scale)
        minPanelHeight: placement.startsWith("center-") ? Math.round(460 * Theme.scale) : 0
        onOpened: Notifs.markRead()

        // tallest the list may grow before it scrolls
        readonly property real maxListHeight: Math.max(240, panel.modelData.height * 0.7 - 120)

        NotificationInbox {
            width: parent.width
            height: panel.minPanelHeight > 0 ? parent.height : implicitHeight
            fill: panel.minPanelHeight > 0
            maxListHeight: panel.maxListHeight
        }
    }
}
