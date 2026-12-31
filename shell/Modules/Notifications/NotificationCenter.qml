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
        placement: "bar"
        cardWidth: Math.round(440 * Theme.scale)
        onOpened: Notifs.markRead()

        // tallest the list may grow before it scrolls
        readonly property real maxListHeight: Math.max(240, panel.modelData.height * 0.7 - 120)

        NotificationInbox {
            width: parent.width
            maxListHeight: panel.maxListHeight
        }
    }
}
