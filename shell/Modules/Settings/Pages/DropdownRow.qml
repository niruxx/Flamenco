import QtQuick
import qs.Commons
import qs.Widgets

SettingRow {
    id: root
    property var target
    property string key
    property var options: []
    property string placeholder: I18n.tr("Select…")
    signal edited
    FDropdown {
        implicitWidth: root.dense ? Math.min(root.controlWidth, 260) : 280
        options: root.options
        current: root.target[root.key]
        placeholder: root.placeholder
        onSelected: v => {
            root.target[root.key] = v;
            root.edited();
        }
    }
}
