import QtQuick
import qs.Commons
import qs.Services
import qs.Modules.Settings.Pages

Page {
    id: page
    compactSettings: true
    title: I18n.tr("Desktop preferences")
    subtitle: I18n.tr("Choose how you open apps, read the time and receive notifications.")
    readonly property var d: Settings.data

    Group {
        title: I18n.tr("Bar clock") + "  ·  " + Time.time
        ChoiceRow {
            title: I18n.tr("Time format")
            icon: "schedule"
            target: page.d.general
            key: "use24h"
            options: [{ value: false, label: I18n.tr("12-hour") }, { value: true, label: I18n.tr("24-hour") }]
        }
        ChoiceRow {
            title: I18n.tr("Layout")
            icon: "calendar_month"
            target: page.d.bar
            key: "clockLayout"
            segWidth: 118
            options: [{ value: "time", label: I18n.tr("Time only") }, { value: "inline", label: I18n.tr("Time • date") }, { value: "stacked", label: I18n.tr("Time over date") }]
        }
        SwitchRow { title: I18n.tr("Show seconds"); icon: "timer"; target: page.d.general; key: "showSeconds" }
    }
    Group {
        title: I18n.tr("Launcher & dock")
        ChoiceRow {
            title: I18n.tr("App view")
            icon: "apps"
            target: page.d.launcher
            key: "view"
            options: [{ value: "list", label: I18n.tr("List") }, { value: "grid", label: I18n.tr("Grid") }]
        }
        SwitchRow { title: I18n.tr("Show dock"); icon: "dock_to_bottom"; target: page.d.dock; key: "enabled" }
        ChoiceRow {
            visible: page.d.dock.enabled
            title: I18n.tr("Dock position")
            icon: "open_with"
            target: page.d.dock
            key: "position"
            options: [
                { value: "top", label: I18n.tr("Top center") }, { value: "bottom", label: I18n.tr("Bottom") },
                { value: "left", label: I18n.tr("Left") }, { value: "right", label: I18n.tr("Right") }
            ]
        }
        SwitchRow { visible: page.d.dock.enabled; title: I18n.tr("Auto-hide"); icon: "visibility_off"; target: page.d.dock; key: "autoHide" }
    }
    Group {
        title: I18n.tr("Desktop")
        SwitchRow { title: I18n.tr("Frame the screen"); icon: "crop_free"; target: page.d.appearance; key: "screenFrame" }
        DropdownRow {
            title: I18n.tr("Notification position")
            icon: "notifications"
            target: page.d.notifications
            key: "position"
            options: [
                { value: "top-left", label: I18n.tr("Top left") }, { value: "top-center", label: I18n.tr("Top center") },
                { value: "top-right", label: I18n.tr("Top right") }, { value: "bottom-left", label: I18n.tr("Bottom left") },
                { value: "bottom-right", label: I18n.tr("Bottom right") }
            ]
        }
        SliderRow { title: I18n.tr("Animation speed"); subtitle: I18n.tr("0% turns animations off"); icon: "animation"; target: page.d.appearance; key: "animSpeed"; from: 0; to: 2; stepSize: 0.05; factor: 100; suffix: "%" }
    }
}
