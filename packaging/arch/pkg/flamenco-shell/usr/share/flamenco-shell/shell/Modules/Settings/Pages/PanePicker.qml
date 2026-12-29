import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Widgets

// Measure translated labels at the current scale before choosing the control.
Item {
    id: root
    property var options: []
    property var current
    property bool allowMenu: true
    signal selected(var value)

    Layout.fillWidth: true
    Layout.minimumWidth: 0
    implicitHeight: useMenu ? menu.implicitHeight : tabs.implicitHeight
    readonly property bool useMenu: allowMenu && width < needed
    readonly property real needed: options.reduce((widest, option) =>
        Math.max(widest, metrics.advanceWidth(option.label) + (option.icon ? Theme.iconSize + Theme.sp1 : 0)),
        24 * Theme.scale) * options.length + (options.length * Theme.sp3 * 2) + Theme.sp2

    FontMetrics {
        id: metrics
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fsSm
        font.weight: Font.DemiBold
    }
    FSegmented {
        id: tabs
        anchors.fill: parent
        visible: !root.useMenu
        options: root.options
        current: root.current
        onSelected: v => root.selected(v)
    }
    FDropdown {
        id: menu
        anchors.fill: parent
        visible: root.useMenu
        options: root.options
        current: root.current
        onSelected: v => root.selected(v)
    }
}
