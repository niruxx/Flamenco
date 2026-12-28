import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

LoginWidgetCard {
    id: root
    required property var widget
    property bool editing: false
    readonly property string kind: widget?.type ?? "resources"
    readonly property var stats: LoginLayout.metrics
    readonly property var info: LoginLayout.info(kind)

    function bytes(value) {
        if (value == null) return "—"
        const units = ["B", "KiB", "MiB", "GiB", "TiB"]
        let i = 0
        while (value >= 1024 && i < units.length - 1) {
            value /= 1024
            i++
        }
        return value.toFixed(i ? 1 : 0) + " " + units[i]
    }

    component Meter: Column {
        id: meter
        required property string label
        property var usage
        property var temp
        property string detail: temp == null ? "— °C" : Math.round(temp) + " °C"
        property color tint: Theme.accent
        width: 250
        spacing: 6
        Item {
            width: parent.width
            height: 20
            FText { height: parent.height; text: meter.label; font.weight: Font.Medium; font.pixelSize: 14 }
            FText {
                anchors.right: amount.left
                anchors.rightMargin: 14
                height: parent.height
                text: meter.detail
                font.pixelSize: 12
                dim: true
            }
            FText {
                id: amount
                anchors.right: parent.right
                height: parent.height
                width: 44
                horizontalAlignment: Text.AlignRight
                text: meter.usage == null ? "—" : Math.round(meter.usage) + "%"
                font.weight: Font.Bold
                font.pixelSize: 14
            }
        }
        Rectangle {
            width: parent.width
            height: 8
            radius: 4
            color: Theme.alpha(meter.tint, 0.18)
            Rectangle {
                width: parent.width * Math.min(100, Math.max(0, meter.usage ?? 0)) / 100
                height: parent.height
                radius: 4
                color: meter.tint
                Behavior on width { NumberAnimation { duration: 350; easing.type: Easing.OutCubic } }
            }
        }
    }

    Column {
        spacing: 14
        Row {
            spacing: 9
            FIcon { icon: root.info?.icon ?? ""; size: 22; color: Theme.accent }
            FText { height: 22; text: root.info?.name ?? ""; font.pixelSize: 17; font.weight: Font.Bold }
        }
        Meter {
            visible: root.kind === "resources"
            label: "CPU"
            usage: root.stats.cpu
            temp: root.stats.cpuTemp
        }
        Repeater {
            model: root.kind === "resources" ? Math.max(1, root.stats.gpus?.length ?? 0) : 0
            Meter {
                required property int index
                label: (root.stats.gpus?.length ?? 0) > 1 ? "GPU " + (index + 1) : "GPU"
                usage: root.stats.gpus?.[index]?.usage
                temp: root.stats.gpus?.[index]?.temp
                tint: Theme.accent
            }
        }
        Meter {
            visible: root.kind !== "network"
            readonly property bool disk: root.kind === "storage"
            readonly property var used: disk ? root.stats.diskUsed : root.stats.ramUsed
            readonly property var total: disk ? root.stats.diskTotal : root.stats.ramTotal
            label: disk ? I18n.tr("Root /") : "RAM"
            usage: total ? 100 * used / total : null
            detail: root.bytes(used) + " / " + root.bytes(total)
        }
        Repeater {
            model: root.kind === "network" ? ["download", "upload"] : []
            Row {
                required property string modelData
                FIcon { icon: modelData; size: 20; color: Theme.accent; width: 28 }
                FText { width: 92; height: 20; text: parent.modelData === "download" ? I18n.tr("Download") : I18n.tr("Upload") }
                FText {
                    width: 130
                    height: 20
                    horizontalAlignment: Text.AlignRight
                    text: root.bytes(root.stats[parent.modelData]) + "/s"
                    font.weight: Font.Bold
                }
            }
        }
    }
}
