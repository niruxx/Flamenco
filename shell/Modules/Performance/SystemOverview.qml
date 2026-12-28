import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// The performance panel's overview: CPU, memory, temperatures, every core, the network,
// the GPU, the disks and the machine, with their history.
GridLayout {
    id: root

    property bool live: false                  // showing right now: collect the detailed stats
    columns: width < 520 * Theme.scale ? 1 : 2
    rowSpacing: Theme.sp3
    columnSpacing: Theme.sp3

    onLiveChanged: SystemStats.hold(live)
    Component.onDestruction: if (live) SystemStats.hold(false)

    function gb(v) {
        return v >= 100 ? Math.round(v) + "G" : v.toFixed(1) + "G";
    }

    // a card: an icon in a tinted square, the title, a big value on the right
    component Panel: Rectangle {
        id: pnl
        property string icon
        property string title
        property string value
        property color tint: Theme.accent
        default property alias content: body.data
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 1
        implicitHeight: head.height + body.childrenRect.height + 36
        radius: Theme.rXl
        color: Theme.alpha(Theme.text, 0.035)
        border.width: 1
        border.color: Theme.alpha(Theme.text, 0.07)

        Row {
            id: head
            x: 16
            y: 14
            spacing: 10
            Rectangle {
                width: 28
                height: 28
                radius: 8
                color: Theme.alpha(pnl.tint, 0.18)
                FIcon { anchors.centerIn: parent; icon: pnl.icon; size: 17; color: pnl.tint; fill: 1 }
            }
            FText { anchors.verticalCenter: parent.verticalCenter; text: pnl.title; font.weight: Font.Bold; font.pixelSize: Theme.fsMd }
        }
        FText {
            anchors.right: parent.right
            anchors.rightMargin: 16
            y: 10
            text: pnl.value
            color: pnl.tint
            font.pixelSize: Theme.fsXl
            font.weight: Font.Bold
        }
        Item {
            id: body
            x: 16
            y: head.y + head.height + 10
            width: pnl.width - 32
            height: pnl.height - y - 14
        }
    }

    // "label ……… value" rows
    component Facts: Column {
        property var rows: []                  // [[label, value]]
        width: parent ? parent.width : 0
        spacing: 3
        Repeater {
            model: parent.rows
            Item {
                required property var modelData
                width: parent.width
                height: 18
                FText { text: modelData[0]; dim: true; font.pixelSize: Theme.fsSm }
                FText { anchors.right: parent.right; text: modelData[1]; mono: true; font.pixelSize: Theme.fsSm; font.weight: Font.DemiBold }
            }
        }
    }

    // ── CPU ──
    Panel {
        icon: "memory"
        title: I18n.tr("CPU")
        value: Math.round(SystemStats.cpu * 100) + "%"
        tint: Theme.accent
        Column {
            width: parent.width
            spacing: 8
            FText { width: parent.width; text: (SystemStats.cpuModel || I18n.tr("Processor")) + " · " + SystemStats.cores + I18n.tr(" threads"); dim: true; font.pixelSize: Theme.fsXs; elide: Text.ElideRight }
            Facts {
                rows: [[I18n.tr("Clock"), SystemStats.cpuFreq ? (SystemStats.cpuFreq / 1000).toFixed(2) + I18n.tr(" GHz avg") : "—"],
                    [I18n.tr("Load (1/5/15)"), SystemStats.load.map(v => v.toFixed(2)).join("  ")],
                    [I18n.tr("Processes"), String(SystemStats.processCount || "—")],
                    [I18n.tr("Busiest core"), SystemStats.coreUsage.length ? Math.round(Math.max(...SystemStats.coreUsage) * 100) + "%" : "—"],
                    [I18n.tr("Temperature"), Math.round(SystemStats.temp) + " °C"]]
            }
            FLineGraph { width: parent.width; height: 44; values: SystemStats.cpuHistory; color: Theme.accent }
        }
    }

    // ── memory ──
    Panel {
        icon: "developer_board"
        title: I18n.tr("Memory")
        value: Math.round(SystemStats.mem * 100) + "%"
        tint: Theme.warning
        Column {
            width: parent.width
            spacing: 8
            FText { text: root.gb(SystemStats.memUsed) + " / " + root.gb(SystemStats.memTotal) + (SystemStats.swapTotal > 0 ? I18n.tr(" · swap ") + Math.round(SystemStats.swapUsed / SystemStats.swapTotal * 100) + "%" : ""); dim: true; font.pixelSize: Theme.fsXs }
            Facts {
                rows: [[I18n.tr("Used"), root.gb(SystemStats.memUsed) + " / " + root.gb(SystemStats.memTotal)],
                    [I18n.tr("Available"), root.gb(SystemStats.memAvailable)],
                    [I18n.tr("Cache"), root.gb(SystemStats.memCached)],
                    [I18n.tr("Shared"), SystemStats.memShared < 1 ? Math.round(SystemStats.memShared * 1024) + "M" : root.gb(SystemStats.memShared)],
                    [I18n.tr("Swap"), root.gb(SystemStats.swapUsed) + " / " + root.gb(SystemStats.swapTotal)]]
            }
            FLineGraph { width: parent.width; height: 44; values: SystemStats.memHistory; color: Theme.warning }
        }
    }

    // ── temperatures ──
    Panel {
        icon: "thermostat"
        title: I18n.tr("Temperature")
        value: Math.round(SystemStats.temp) + "°C"
        tint: Theme.accent2
        Column {
            width: parent.width
            spacing: 8
            Facts {
                rows: SystemStats.sensors.slice().sort((a, b) => b.temp - a.temp).slice(0, 4).map(s => [s.label === s.chip ? s.chip : s.label, Math.round(s.temp) + " °C"])
                    .concat([[I18n.tr("Power profile"), Power.profileName], [I18n.tr("Peak (last 90 s)"), Math.round(SystemStats.tempPeak) + " °C"]])
            }
            FLineGraph { width: parent.width; height: 44; values: SystemStats.tempHistory; max: 100; color: Theme.accent2 }
        }
    }

    // ── cores ──
    Panel {
        icon: "grid_view"
        title: I18n.tr("Cores")
        value: SystemStats.cores + ""
        tint: Theme.accent
        Grid {
            id: coreGrid
            width: parent.width
            columns: Math.min(8, Math.max(4, Math.ceil(Math.sqrt(SystemStats.cores * 1.6))))
            spacing: 6
            readonly property real cell: (width - (columns - 1) * spacing) / columns
            Repeater {
                model: SystemStats.coreUsage
                Rectangle {
                    required property real modelData
                    width: coreGrid.cell
                    height: 32
                    radius: 8
                    color: Theme.alpha(modelData > 0.85 ? Theme.error : Theme.accent, 0.08 + modelData * 0.5)
                    FText {
                        anchors.centerIn: parent
                        text: Math.round(modelData * 100)
                        mono: true
                        font.pixelSize: Theme.fsXs
                        font.weight: Font.Bold
                        color: modelData > 0.55 ? Theme.onAccent : Theme.text
                    }
                }
            }
        }
    }

    // ── network ──
    Panel {
        icon: "swap_vert"
        title: I18n.tr("Network")
        tint: Theme.accent3
        Column {
            width: parent.width
            spacing: 8
            Item {
                width: parent.width
                height: 22
                FText { text: "↓ " + SystemStats.formatBytes(SystemStats.netDown, true); mono: true; font.weight: Font.Bold }
                FText { anchors.right: parent.right; text: "↑ " + SystemStats.formatBytes(SystemStats.netUp, true); mono: true; font.weight: Font.Bold }
            }
            Facts {
                rows: [[I18n.tr("Connection"), Network.label],
                    [I18n.tr("Signal"), Network.ethernet ? I18n.tr("wired") : Network.signal + "%"],
                    [I18n.tr("Interface"), SystemStats.netIface || "—"],
                    [I18n.tr("IP address"), SystemStats.netIp || "—"],
                    [I18n.tr("Since shell start"), "↓ " + SystemStats.formatBytes(SystemStats.netRxTotal) + "  ↑ " + SystemStats.formatBytes(SystemStats.netTxTotal)]]
            }
            FLineGraph { width: parent.width; height: 44; values: SystemStats.netHistory; max: 0; color: Theme.accent3 }
        }
    }

    // ── GPU ──
    Panel {
        icon: "videogame_asset"
        title: I18n.tr("GPU")
        value: SystemStats.gpuBusy >= 0 ? Math.round(SystemStats.gpuBusy * 100) + "%" : ""
        tint: SystemStats.gpuBusy >= 0 ? SystemStats.colorFor("gpu", SystemStats.gpuBusy * 100, Theme.accent2) : Theme.accent2
        Column {
            width: parent.width
            spacing: 8
            // NVIDIA: asking it keeps the card awake, so it's off until switched on
            Item {
                visible: SystemStats.gpuName === "NVIDIA" || SystemStats.gpuNvidia
                width: parent.width
                height: 30
                FText { anchors.verticalCenter: parent.verticalCenter; text: I18n.tr("Watch the NVIDIA GPU"); font.pixelSize: Theme.fsSm }
                FSwitch {
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    checked: SystemStats.gpuNvidia
                    onToggled: c => SystemStats.gpuNvidia = c
                }
            }
            FText {
                visible: SystemStats.gpuBusy < 0
                width: parent.width
                wrapMode: Text.Wrap
                dim: true
                font.pixelSize: Theme.fsSm
                text: SystemStats.gpuName === "NVIDIA" ? I18n.tr("Asking nvidia-smi keeps the GPU awake (and using power), so it's off until you switch it on.")
                    : I18n.tr("No GPU usage to show: AMD and Intel cards report it through the kernel, NVIDIA through nvidia-smi.")
            }
            Facts {
                visible: SystemStats.gpuBusy >= 0
                rows: [[I18n.tr("Card"), SystemStats.gpuName || "GPU"],
                    [I18n.tr("Busy"), Math.round(SystemStats.gpuBusy * 100) + "%"],
                    [I18n.tr("Video memory"), SystemStats.gpuMemTotal ? root.gb(SystemStats.gpuMemUsed) + " / " + root.gb(SystemStats.gpuMemTotal) : "—"],
                    [I18n.tr("Temperature"), SystemStats.gpuTemp ? Math.round(SystemStats.gpuTemp) + " °C" : "—"]]
            }
        }
    }

    // ── disks ──
    Panel {
        icon: "hard_drive"
        title: I18n.tr("Disks")
        tint: Theme.accent2
        Column {
            width: parent.width
            spacing: 10
            Repeater {
                model: SystemStats.disks
                Column {
                    id: disk
                    required property var modelData
                    readonly property real used: modelData.size > 0 ? modelData.used / modelData.size : 0
                    width: parent.width
                    spacing: 4
                    Item {
                        width: parent.width
                        height: 18
                        FText { width: parent.width - amount.width - 8; text: disk.modelData.mount; dim: true; font.pixelSize: Theme.fsSm; elide: Text.ElideMiddle }
                        FText { id: amount; anchors.right: parent.right; text: SystemStats.formatBytes(disk.modelData.used) + " / " + SystemStats.formatBytes(disk.modelData.size); mono: true; font.pixelSize: Theme.fsSm; font.weight: Font.DemiBold }
                    }
                    Rectangle {
                        width: parent.width
                        height: 5
                        radius: 3
                        color: Theme.alpha(Theme.text, 0.08)
                        Rectangle {
                            width: parent.width * Math.min(1, disk.used)
                            height: parent.height
                            radius: 3
                            color: SystemStats.colorFor("disk", disk.used * 100, Theme.accent2)
                        }
                    }
                }
            }
        }
    }

    // ── the machine ──
    Panel {
        icon: "info"
        title: SystemStats.hostname || I18n.tr("This computer")
        tint: Theme.accent3
        Facts {
            rows: [[I18n.tr("Kernel"), SystemStats.kernel || "—"],
                [I18n.tr("Uptime"), SystemStats.uptimeText],
                [I18n.tr("Battery"), Power.hasBattery ? Power.percent + "% · " + (Power.charging ? "charging" : Power.onBattery ? I18n.tr("on battery") : I18n.tr("plugged in")) : "none"],
                [I18n.tr("Profile"), Power.profileName],
                [I18n.tr("Draw"), Power.device?.changeRate ? Math.abs(Power.device.changeRate).toFixed(1) + " W" : "—"]]
        }
    }
}
