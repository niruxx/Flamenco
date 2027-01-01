import QtQuick
import qs.Commons
import qs.Widgets

SettingRow {
    id: root
    readonly property var appearance: Settings.data.appearance
    subtitle: appearance.accentOverride || I18n.tr("Palette default")
    Flow {
        spacing: Theme.sp1
        width: Math.min(root.controlWidth, colors.count * (Math.round(26 * Theme.scale) + spacing) - spacing)
        Repeater {
            id: colors
            model: ["", "#897bff", "#9b7bff", "#f272c8", "#ff5d73", "#ff8a4c", "#f5c542", "#7bd88f", "#3ec7c2", "#5b9cff"]
            Rectangle {
                id: swatch
                required property string modelData
                readonly property bool selected: root.appearance.accentOverride.toLowerCase() === modelData
                width: Math.round(26 * Theme.scale)
                height: width
                radius: width / 2
                color: modelData || Theme.basePalette.accent
                activeFocusOnTab: true
                Accessible.role: Accessible.RadioButton
                Accessible.name: modelData || I18n.tr("Palette default")
                Accessible.checkable: true
                Accessible.checked: selected
                Accessible.onPressAction: choose()
                Keys.onSpacePressed: choose()
                Keys.onReturnPressed: choose()
                function choose() { root.appearance.accentOverride = modelData; }
                FIcon {
                    anchors.centerIn: parent
                    visible: swatch.selected || !swatch.modelData
                    icon: swatch.selected ? "check" : "palette"
                    color: Theme.onColor(swatch.color)
                    size: Math.round(16 * Theme.scale)
                }
                TapHandler { onTapped: swatch.choose() }
                HoverHandler { cursorShape: Qt.PointingHandCursor }
                FocusRing {}
            }
        }
    }
}
