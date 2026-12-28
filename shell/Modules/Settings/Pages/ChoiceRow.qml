import QtQuick
import qs.Services
import qs.Widgets
import "PageContext.js" as PageContext

SettingRow {
    id: root
    property var target
    property string key
    property var options: []
    property int segWidth: 96
    // options marked `advanced` only show with the rest of the fine-tuning, or while picked
    readonly property var shownOptions: Panels.advanced ? options : options.filter(o => !o.advanced || o.value === target?.[key])
    Component.onCompleted: if (options.some(o => o.advanced)) PageContext.noteAdvanced(root)
    signal edited
    PanePicker {
        allowMenu: root.dense
        implicitWidth: Math.min(root.controlWidth, root.shownOptions.length * root.segWidth)
        options: root.shownOptions
        current: root.target[root.key]
        onSelected: v => {
            root.target[root.key] = v;
            root.edited();
        }
    }
}
