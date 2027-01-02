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
        readonly property bool stacked: inbox && modelData.width < 920 * Theme.scale
        cardWidth: Math.round((inbox && !stacked ? 896 : 472) * Theme.scale)
        cardPadding: modelData.width < 500 * Theme.scale ? Theme.sp4 : Theme.sp5 + Theme.sp1
        onOpened: {
            resetScroll();
            if (inbox)
                Notifs.markRead();
        }

        GridLayout {
            width: parent.width
            columns: panel.stacked ? 1 : 2
            columnSpacing: Theme.sp5
            rowSpacing: Theme.sp4

            // made anew each time, so it opens on today
            Rectangle {
                radius: Theme.rXxl
                color: Theme.surfaceHigh
                readonly property int padding: width < 360 * Theme.scale ? Theme.sp3 : Theme.sp5
                implicitHeight: days.implicitHeight + padding * 2
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.alignment: Qt.AlignTop
                Loader {
                    id: days
                    anchors.fill: parent
                    anchors.margins: parent.padding
                    active: panel.visible
                    sourceComponent: CalendarView {}
                }
            }
            NotificationInbox {
                visible: panel.inbox
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.fillHeight: !panel.stacked
                // as tall as the calendar, then the list scrolls
                maxListHeight: Math.max(260 * Theme.scale, days.implicitHeight - 120 * Theme.scale)
            }
        }
    }
}
