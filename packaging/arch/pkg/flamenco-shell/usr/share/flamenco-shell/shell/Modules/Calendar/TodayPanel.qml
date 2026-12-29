import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Notifications

// What the clock opens: the calendar, with the notifications
// beside it (below it on a narrow screen).
Variants {
    model: Panels.screensFor("today")

    OverlayPanel {
        id: panel
        name: "today"
        motionArea: "calendar"
        readonly property bool inbox: Notifs.own      // mako keeps no list to show
        readonly property bool stacked: inbox && modelData.width < 800 * Theme.scale
        cardWidth: Math.round((inbox && !stacked ? 760 : 400) * Theme.scale)
        onOpened: {
            resetScroll();
            if (inbox)
                Notifs.markRead();
        }

        GridLayout {
            width: parent.width
            columns: panel.stacked ? 1 : 3
            columnSpacing: Theme.sp4
            rowSpacing: Theme.sp4

            // made anew each time, so it opens on today
            Loader {
                id: days
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.alignment: Qt.AlignTop
                active: panel.visible
                sourceComponent: CalendarView {}
            }
            Rectangle {
                visible: panel.inbox
                Layout.fillWidth: panel.stacked
                Layout.fillHeight: !panel.stacked
                implicitWidth: 1
                implicitHeight: 1
                color: Theme.surfaceStroke
            }
            NotificationInbox {
                visible: panel.inbox
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.alignment: Qt.AlignTop
                // as tall as the calendar, then the list scrolls
                maxListHeight: Math.max(260 * Theme.scale, days.implicitHeight - 120 * Theme.scale)
            }
        }
    }
}
