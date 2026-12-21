import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Calendar

ColumnLayout {
    id: root
    required property string section
    required property bool expanded
    required property real availableHeight
    property bool showLyrics: true
    readonly property bool lyricsVisible: section === "media" && Media.active && showLyrics
    readonly property real pageHeight: Math.max(480, Math.min(650 * Theme.scale, availableHeight - (lyricsVisible ? 150 : 0)))
    readonly property var pages: ({
        calendar: { title: I18n.tr("Calendar"), component: calendarPage },
        media: { title: I18n.tr("Media"), component: expanded ? player : media },
        weather: { title: I18n.tr("Weather"), component: expanded ? forecast : weather },
        system: { title: I18n.tr("System"), component: systemPage },
        wellbeing: { title: I18n.tr("Wellbeing"), component: wellbeing }
    })
    spacing: Theme.sp3
    function cycle(direction) {
        const names = Object.keys(pages).filter(name => name !== "wellbeing" || Wellbeing.enabled);
        Panels.controlDetail = names[(names.indexOf(section) + direction + names.length) % names.length];
    }
    Shortcut { enabled: root.visible; sequence: "Ctrl+Tab"; onActivated: root.cycle(1) }
    Shortcut { enabled: root.visible; sequences: ["Ctrl+Shift+Tab", "Ctrl+Backtab"]; onActivated: root.cycle(-1) }

    RowLayout {
        Layout.fillWidth: true
        FIconButton {
            icon: "arrow_back"
            accessibleName: I18n.tr("Quick settings")
            onClicked: Panels.controlDetail = ""
        }
        FText {
            Layout.fillWidth: true
            text: root.pages[root.section]?.title ?? ""
            font.pixelSize: Theme.fsXl
            font.weight: Font.Bold
        }
        FIconButton {
            visible: root.section === "media" && Media.active
            icon: "lyrics"
            accessibleName: I18n.tr("Synced lyrics")
            active: root.showLyrics
            onClicked: root.showLyrics = !root.showLyrics
        }
        FIconButton {
            icon: "settings"
            accessibleName: I18n.tr("Settings")
            onClicked: Panels.openSettings(root.section === "wellbeing" ? "wellbeing" : "clock")
        }
    }
    Loader {
        Layout.fillWidth: true
        Layout.minimumWidth: 0
        sourceComponent: root.pages[root.section]?.component ?? null
    }
    Loader {
        Layout.fillWidth: true
        active: root.visible && root.lyricsVisible
        visible: active
        sourceComponent: LyricsCard {}
    }
    Component { id: calendarPage; CalendarView {} }
    Component { id: media; MediaTab {} }
    Component { id: player; HubMedia { fillHeight: root.pageHeight; live: root.visible } }
    Component { id: systemPage; HubSystem { live: root.visible } }
    Component { id: wellbeing; HubWellbeing { fillHeight: root.pageHeight } }
    Component { id: weather; WeatherTab { onOpenSettings: p => Panels.openSettings(p) } }
    Component { id: forecast; HubWeather { fillHeight: root.pageHeight; onOpenSettings: p => Panels.openSettings(p) } }
}
