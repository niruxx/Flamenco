import QtQuick
import qs.Commons
import qs.Widgets

// Turns the numbers in the bar's workspace switcher on or off: on is its Numbers style, off is Pills.
SettingRow {
    id: root
    title: I18n.tr("Workspace numbers")
    subtitle: I18n.tr("Show each workspace's number in the bar's switcher")
    icon: "looks_one"
    FSwitch {
        accessibleName: root.title
        checked: Settings.data.bar.workspaceStyle === "numbers"
        onToggled: c => Settings.data.bar.workspaceStyle = c ? "numbers" : "pills"
    }
}
