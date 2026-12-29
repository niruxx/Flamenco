import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets
import "PageContext.js" as PageContext

SettingRow {
    id: root
    property var target
    property string key
    property var options: []
    property string placeholder: I18n.tr("Select…")
    // options marked `advanced` only show with the rest of the fine-tuning, or while picked
    readonly property var shownOptions: Panels.advanced ? options : options.filter(o => !o.advanced || o.value === target?.[key])
    Component.onCompleted: if (options.some(o => o.advanced)) PageContext.noteAdvanced(root)
    signal edited
    FDropdown {
        implicitWidth: root.dense ? Math.min(root.controlWidth, 260) : 280
        options: root.shownOptions
        current: root.target[root.key]
        placeholder: root.placeholder
        onSelected: v => {
            root.target[root.key] = v;
            root.edited();
        }
    }
}
