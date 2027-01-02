import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    panes: [
        { value: "about", label: I18n.tr("Overview") },
        { value: "details", label: I18n.tr("Specifications") },
        { value: "setup-health", label: I18n.tr("Setup & health") },
        { value: "reset", label: I18n.tr("Reset") }
    ]
    title: I18n.tr("System & About")
    subtitle: activePane === "reset"
        ? I18n.tr("Restore one area at a time. Installed themes and security preferences are kept.")
        : I18n.tr("Operating system, hardware and Flamenco configuration.")

    property var sys: null

    Component.onCompleted: about.running = true

    function bytes(n) {
        if (!n)
            return "";
        const gb = n / 1073741824;
        return gb >= 1000 ? (gb / 1024).toFixed(1) + " TB" : gb >= 10 ? Math.round(gb) + " GB" : gb.toFixed(1) + " GB";
    }
    function since(s) {
        const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
        return (d ? d + " d " : "") + (d || h ? h + " h " : "") + m + " min";
    }
    readonly property var rows: !sys ? [] : [
        { icon: "computer", label: I18n.tr("Computer"), value: sys.model ? sys.model + " · " + sys.hostname : sys.hostname },
        { icon: "deployed_code", label: I18n.tr("System"), value: sys.os + " · " + sys.arch },
        { hardware: true, icon: "memory", label: I18n.tr("Processor"), value: sys.cpu + (sys.cores ? " · " + sys.cores + I18n.tr(" threads") : "") },
        { hardware: true, icon: "developer_board", label: I18n.tr("Graphics"), value: sys.gpus.join("\n") },
        { hardware: true, icon: "memory_alt", label: I18n.tr("Memory"), value: bytes(sys.memTotal) + (sys.memAvailable ? " · " + bytes(sys.memAvailable) + I18n.tr(" free") : "") },
        { hardware: true, icon: "hard_drive", label: I18n.tr("Disk"), value: sys.diskTotal ? bytes(sys.diskUsed) + I18n.tr(" of ") + bytes(sys.diskTotal) + I18n.tr(" used") : "" },
        { icon: "terminal", label: I18n.tr("Kernel"), value: sys.kernel },
        { icon: "view_quilt", label: I18n.tr("Compositor"), value: ((Biri.available ? "Biri" : sys.compositor) + " " + sys.compositorVersion).trim() + (sys.session ? " · " + sys.session : "") },
        { icon: "deployed_code_history", label: I18n.tr("Quickshell"), value: sys.quickshell },
        { icon: "inventory_2", label: I18n.tr("Packages"), value: sys.packages },
        { icon: "schedule", label: I18n.tr("Up for"), value: sys.uptime ? since(sys.uptime) : "" }
    ].filter(r => r.value)

    Process {
        id: about
        command: [Paths.bin, "about", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.sys = JSON.parse(text);
                } catch (e) {}
            }
        }
    }

    Group {
        pane: "about"
        title: page.sys?.os || I18n.tr("System")
        SettingRow {
            title: page.sys ? [page.sys.model, page.sys.hostname].filter(Boolean).join(" · ") : I18n.tr("Flamenco Shell")
            subtitle: page.sys ? [
                I18n.tr("Kernel") + "  " + page.sys.kernel,
                I18n.tr("Flamenco Shell") + "  " + page.sys.flamenco,
                page.sys.uptime ? I18n.tr("Up for") + "  " + page.since(page.sys.uptime) : ""
            ].filter(Boolean).join("\n") : about.running ? I18n.tr("Loading…") : I18n.tr("System information unavailable")
        }
    }

    Group {
        pane: "about"
        eligible: !!page.sys
        title: I18n.tr("Hardware")
        ColumnLayout {
            Layout.fillWidth: true
            Layout.margins: Theme.sp3
            Layout.topMargin: Theme.sp1
            spacing: Theme.sp1
            Repeater {
                model: page.rows.filter(row => row.hardware)
                RowLayout {
                    required property var modelData
                    Layout.fillWidth: true
                    spacing: Theme.sp2
                    FText {
                        text: parent.modelData.label
                        dim: true
                        font.pixelSize: Theme.fsSm
                        Layout.preferredWidth: Math.round(100 * Theme.scale)
                        Layout.alignment: Qt.AlignTop
                        wrapMode: Text.Wrap
                    }
                    FText {
                        text: parent.modelData.value
                        font.pixelSize: Theme.fsSm
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                    }
                }
            }
        }
    }

    Group {
        pane: "about"
        title: I18n.tr("Configuration")
        SettingRow {
            title: page.sys ? [Biri.available ? "Biri" : page.sys.compositor, page.sys.compositorVersion].join(" ") : I18n.tr("Flamenco Shell")
            subtitle: Paths.configDir
            FButton {
                text: I18n.tr("Open folder")
                variant: "tonal"
                onClicked: Qt.openUrlExternally("file://" + Paths.configDir)
            }
        }
    }

    Group {
        pane: "about"
        SettingRow {
            title: I18n.tr("What's new")
            subtitle: I18n.tr("The latest changes to Flamenco")
            icon: "auto_awesome"
            FButton { text: I18n.tr("Show"); variant: "tonal"; onClicked: { Panels.settingsOpen = false; Panels.whatsNew = true; } }
        }
    }

    Group {
        pane: "details"
        title: I18n.tr("This computer")
        eligible: page.rows.length > 0
        Repeater {
            model: page.rows
            delegate: SettingRow {
                id: info
                required property var modelData
                title: modelData.label
                icon: modelData.icon
                FText {
                    width: Math.min(implicitWidth, info.controlWidth, 420)
                    text: info.modelData.value
                    horizontalAlignment: Text.AlignRight
                    wrapMode: Text.Wrap
                }
            }
        }
        SettingRow {
            title: I18n.tr("Copy the details")
            subtitle: I18n.tr("For bug reports")
            icon: "content_copy"
            FButton {
                text: I18n.tr("Copy")
                variant: "tonal"
                onClicked: Quickshell.execDetached(["wl-copy", page.rows.map(r => r.label + ": " + r.value.replace(/\n/g, ", ")).join("\n") + "\nFlamenco: " + page.sys.flamenco])
            }
        }
    }

    Group {
        pane: "setup-health"
        title: I18n.tr("Setup")
        SettingRow {
            title: I18n.tr("Run the setup again")
            subtitle: I18n.tr("The first-run tour: displays, look, wallpaper, sound, Bluetooth, sharing and keyring")
            icon: "assistant"
            FButton {
                text: I18n.tr("Open setup")
                variant: "tonal"
                onClicked: {
                    Panels.settingsOpen = false;
                    Panels.setupOpen = true;
                }
            }
        }
    }

    Group {
        pane: "setup-health"
        title: I18n.tr("Health")
        SettingRow {
            title: I18n.tr("System check")
            subtitle: I18n.tr("See which dependencies are installed and get the command for the rest")
            icon: "health_and_safety"
            FButton {
                text: I18n.tr("Open")
                variant: "tonal"
                onClicked: Panels.settingsPage = "system"
            }
        }
    }

    ResetSection { pane: "reset" }
}
