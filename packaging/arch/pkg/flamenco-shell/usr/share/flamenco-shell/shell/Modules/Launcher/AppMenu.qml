import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import qs.Commons
import qs.Services
import qs.Widgets

// The launcher's right-click menu for an app or a folder (also the Menu key, or
// Shift+F10). Up and Down move in it, Enter picks, Esc closes just the menu.
QQC.Popup {
    id: menu
    required property var config               // Settings.data.launcher
    property var entry: null
    property int index: -1
    signal launched(var entry)
    signal ran(var action)
    signal pinToggled(var entry)
    signal organized(var entry)
    signal folderOpened(string id)

    readonly property bool pinned: (config.pinned || []).includes(entry?.id)
    readonly property bool docked: Settings.data.dock.pinned.includes(entry?.id)
    // { label, icon, run } or { line: true }
    readonly property var items: {
        const e = entry;
        if (!e)
            return [];
        if (e.isFolder)
            return [
                { label: I18n.tr("Open"), icon: "folder_open", run: () => folderOpened(e.id) },
                { label: I18n.tr("Rename or ungroup…"), icon: "edit", run: () => organized(e) }
            ];
        const own = Array.from(e.actions ?? []).slice(0, 6).map(a => ({ label: a.name, icon: "subdirectory_arrow_right", run: () => ran(a) }));
        const out = [{ label: I18n.tr("Open"), icon: "open_in_new", run: () => launched(e) }].concat(own, [{ line: true },
            { label: pinned ? I18n.tr("Unpin from launcher") : I18n.tr("Pin to launcher"), icon: pinned ? "keep_off" : "keep", run: () => pinToggled(e) }]);
        if (Settings.data.dock.enabled)
            out.push({ label: docked ? I18n.tr("Unpin from dock") : I18n.tr("Pin to dock"), icon: "dock_to_bottom",
                run: () => docked ? Settings.listRemove(Settings.data.dock, "pinned", e.id) : Settings.listAdd(Settings.data.dock, "pinned", e.id) });
        if ((config.folders || []).length)
            out.push({ label: I18n.tr("Move to folder…"), icon: "drive_file_move", run: () => organized(e) });
        out.push({ line: true }, { label: I18n.tr("Edit launcher…"), icon: "edit", run: () => Panels.editLauncher(e.id) });
        return out;
    }

    // at a point of the launcher's window, kept inside it
    function show(e, at) {
        entry = e;
        index = -1;
        x = Math.round(Math.max(Theme.sp2, Math.min(at.x, parent.width - width - Theme.sp2)));
        y = Math.round(Math.max(Theme.sp2, at.y + implicitHeight > parent.height - Theme.sp2 ? at.y - implicitHeight : at.y));
        open();
    }
    function pick(i) {
        const item = items[i];
        if (!item?.run)
            return;
        close();
        item.run();
    }
    function step(by) {
        let i = index < 0 && by < 0 ? 0 : index;
        do
            i = (i + by + items.length) % items.length;
        while (items[i].line);
        index = i;
    }

    width: Math.round(240 * Theme.scale)
    padding: 6
    modal: true
    dim: false
    focus: true
    enter: Transition { Anim { property: "opacity"; from: 0; to: 1; area: "launcher"; motionRole: "feedback" } }
    exit: Transition { Anim { property: "opacity"; to: 0; area: "launcher"; motionRole: "feedback" } }
    background: Rectangle {
        radius: Theme.rLg
        color: Theme.surfaceHigh
        border.width: 1
        border.color: Theme.border
    }
    contentItem: ColumnLayout {
        spacing: 0
        focus: true
        Keys.onPressed: event => {
            if (event.key === Qt.Key_Down) menu.step(1);
            else if (event.key === Qt.Key_Up) menu.step(-1);
            else if ([Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space].includes(event.key)) menu.pick(menu.index);
            else return;
            event.accepted = true;
        }
        Repeater {
            model: menu.items
            ColumnLayout {
                id: slot
                required property var modelData
                required property int index
                Layout.fillWidth: true
                spacing: 0
                Rectangle {
                    visible: !!slot.modelData.line
                    Layout.fillWidth: true
                    Layout.margins: 4
                    implicitHeight: 1
                    color: Theme.alpha(Theme.text, 0.1)
                }
                MenuItemRow {
                    visible: !slot.modelData.line
                    label: slot.modelData.label ?? ""
                    leadIcon: slot.modelData.icon ?? ""
                    color: menu.index === slot.index ? Theme.alpha(Theme.accent, 0.2) : "transparent"
                    onActivated: menu.pick(slot.index)
                }
            }
        }
    }
}
