import QtQuick
import qs.Commons

// Keep each pane mounted so switching tabs preserves drafts and pending actions.
// Controls without a pane (status, save buttons, etc.) stay accessible throughout.
Page {
    id: root
    compactSettings: true
    property var panes: []
    property string requestedPane: ""
    readonly property var availablePanes: panes.filter(option => option.available !== false)
    readonly property string activePane: availablePanes.some(option => option.value === requestedPane)
        ? requestedPane : (availablePanes[0]?.value ?? "")

    onActivePaneChanged: {
        cancelFlick();
        contentY = 0;
    }

    PanePicker {
        visible: root.availablePanes.length > 1
        options: root.availablePanes
        current: root.activePane
        onSelected: v => root.requestedPane = v
    }
}
