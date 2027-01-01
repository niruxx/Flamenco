import QtQuick
import qs.Commons
import qs.Widgets

SettingRow {
    id: root
    FSwitch {
        accessibleName: root.title
        checked: Theme.dark
        onToggled: on => Settings.data.appearance.mode = on ? "dark" : "light"
    }
}
