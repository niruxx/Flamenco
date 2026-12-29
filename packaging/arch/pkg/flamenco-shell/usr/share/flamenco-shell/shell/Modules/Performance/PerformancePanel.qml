import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// Everything about how the computer is doing, opened from the bar's CPU / RAM widgets, the
// System tile in quick settings or "task manager" in the launcher: an overview (SystemOverview)
// and every process (ProcessList). Nothing in it is polled while it's closed.
Variants {
    model: Panels.screensFor("performance")

    OverlayPanel {
        id: panel
        name: "performance"
        hAlign: "right"
        cardWidth: Math.round(680 * Theme.scale)

        readonly property bool processes: Panels.performanceTab === "processes"
        readonly property real bodyHeight: Math.max(240, Math.min(620 * Theme.scale, modelData.height - Theme.barHeight - 220 * Theme.scale))
        exclusiveKeyboard: processes
        onOpened: resetScroll()

        ColumnLayout {
            width: parent.width
            spacing: Theme.sp3

            RowLayout {
                Layout.fillWidth: true
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0
                    FText { Layout.fillWidth: true; text: I18n.tr("Performance"); font.pixelSize: Theme.fsXl; font.weight: Font.Bold }
                    FText { text: I18n.tr("Up ") + SystemStats.uptimeText; dim: true; font.pixelSize: Theme.fsSm }
                }
                FButton {
                    text: "btop"
                    icon: "monitoring"
                    variant: "tonal"
                    implicitHeight: 32
                    onClicked: {
                        Panels.close();
                        Paths.start(Paths.term(["btop"]));
                    }
                }
            }

            FSegmented {
                Layout.fillWidth: true
                options: [{ value: "overview", label: I18n.tr("Overview") }, { value: "processes", label: I18n.tr("Processes") }]
                current: Panels.performanceTab
                onSelected: v => Panels.performanceTab = v
            }

            FScroll {
                visible: !panel.processes
                Layout.fillWidth: true
                implicitHeight: Math.min(contentHeight, panel.bodyHeight)
                contentHeight: overview.implicitHeight
                Loader {
                    id: overview
                    width: parent.width
                    active: panel.visible && !panel.processes
                    sourceComponent: SystemOverview { live: panel.shouldShow }
                }
            }
            Loader {
                visible: panel.processes
                Layout.fillWidth: true
                active: panel.visible && panel.processes
                sourceComponent: ProcessList {
                    live: panel.shouldShow
                    listHeight: panel.bodyHeight - 50 * Theme.scale
                }
            }
        }
    }
}
