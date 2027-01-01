import QtQuick
import qs.Commons
import qs.Services

// Keep each pane mounted so switching tabs preserves drafts and pending actions.
// Controls without a pane (status, save buttons, etc.) stay accessible throughout.
Page {
    id: root
    compactSettings: true
    property var panes: []
    property string requestedPane: ""
    readonly property var availablePanes: panes.filter(option => option.available !== false && (!option.advanced || Panels.advanced))
    readonly property string activePane: availablePanes.some(option => option.value === requestedPane)
        ? requestedPane : (availablePanes[0]?.value ?? "")

    hasAdvanced: advancedPanes.includes("") || advancedPanes.includes(activePane) || panes.some(option => option.advanced)

    onActivePaneChanged: {
        cancelFlick();
        contentY = 0;
    }

    PanePicker {
        underline: true
        visible: root.availablePanes.length > 1
        options: root.availablePanes
        current: root.activePane
        onSelected: v => root.requestedPane = v
    }
}
