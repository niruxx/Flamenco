import QtQuick
import QtQuick.Layouts
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    title: I18n.tr("Flatpak permissions")
    subtitle: I18n.tr("Override what a Flatpak app can reach. Changes are saved as your own overrides and apply the next time the app starts.")
        + " " + I18n.tr("For fonts installed in your home folder, set User fonts to Read.")

    property bool available: true
    property var apps: []
    property string app: ""
    property var info: null
    property string status: ""

    panes: page.info ? groups.map(g => ({ value: g.key, label: g.title })) : []
    readonly property var groups: [
        { key: "filesystems", title: I18n.tr("Files and folders") },
        { key: "shared", title: I18n.tr("Network & sharing") },
        { key: "sockets", title: I18n.tr("Display, sound & services") },
        { key: "devices", title: I18n.tr("Devices") },
        { key: "features", title: I18n.tr("Features") }
    ]
    readonly property var labels: ({
            "network": I18n.tr("Internet and network"),
            "ipc": I18n.tr("Share memory with other apps (IPC)"),
            "wayland": I18n.tr("Wayland display"),
            "x11": I18n.tr("X11 display"),
            "fallback-x11": I18n.tr("X11 when Wayland isn't there"),
            "pulseaudio": I18n.tr("Sound (PulseAudio / PipeWire)"),
            "session-bus": I18n.tr("Full session bus (D-Bus)"),
            "system-bus": I18n.tr("Full system bus (D-Bus)"),
            "ssh-auth": I18n.tr("SSH agent"),
            "pcsc": I18n.tr("Smart cards"),
            "cups": I18n.tr("Printing (CUPS)"),
            "gpg-agent": I18n.tr("GPG agent"),
            "dri": I18n.tr("GPU acceleration"),
            "input": I18n.tr("Input devices (game controllers)"),
            "usb": I18n.tr("USB devices"),
            "kvm": I18n.tr("Virtualization (KVM)"),
            "shm": I18n.tr("Shared memory"),
            "all": I18n.tr("All devices (webcams, controllers…)"),
            "bluetooth": I18n.tr("Bluetooth"),
            "devel": I18n.tr("Development syscalls (debuggers)"),
            "multiarch": I18n.tr("Run 32-bit programs"),
            "canbus": I18n.tr("CAN bus"),
            "per-app-dev-shm": I18n.tr("Private /dev/shm"),
            "home": I18n.tr("Home folder"),
            "host": I18n.tr("All files"),
            "host-os": I18n.tr("System libraries and programs"),
            "host-etc": I18n.tr("System configuration (/etc)"),
            "xdg-data/fonts": I18n.tr("User fonts (~/.local/share/fonts)"),
            "xdg-download": I18n.tr("Downloads"),
            "xdg-documents": I18n.tr("Documents"),
            "xdg-pictures": I18n.tr("Pictures"),
            "xdg-music": I18n.tr("Music"),
            "xdg-videos": I18n.tr("Videos"),
            "xdg-desktop": I18n.tr("Desktop"),
            "xdg-config": I18n.tr("App configuration (~/.config)"),
            "xdg-run/pipewire-0": I18n.tr("PipeWire (screen and camera)")
        })

    Component.onCompleted: lister.running = true

    function select(id) {
        app = id;
        info = null;
        loadInfo();
    }
    function loadInfo() {
        if (!app)
            return;
        infoProc.command = [Paths.bin, "flatpak", "info", app];
        infoProc.running = true;
    }
    function change(key, name, want) {
        const c = {};
        c[key] = {};
        c[key][name] = want;
        run([Paths.bin, "flatpak", "set", app, "--json", JSON.stringify(c)]);
    }
    function run(cmd) {
        setter.command = cmd;
        setter.running = true;
    }
    function stateOf(row, key) {
        if (key === "filesystems" && row.state === "allow" && row.access === "ro")
            return "ro";
        return row.state;
    }

    Process {
        id: lister
        command: [Paths.bin, "flatpak", "list"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const d = JSON.parse(text);
                    page.available = d.available;
                    page.apps = d.apps;
                    if (!page.app && d.apps.length)
                        page.select(d.apps[0].id);
                } catch (e) {}
            }
        }
    }

    Process {
        id: infoProc
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.info = JSON.parse(text);
                } catch (e) {}
            }
        }
    }

    Process {
        id: setter
        stdout: StdioCollector {
            onStreamFinished: page.status = text.trim()
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) page.status = text.trim().split("\n").pop()
        }
        onExited: page.loadInfo()
    }

    Group {
        visible: !page.available
        SettingRow {
            title: I18n.tr("Flatpak isn't installed")
            subtitle: I18n.tr("Install the flatpak package to manage Flatpak apps here")
            icon: "inventory_2"
        }
    }

    Group {
        visible: page.available
        SettingRow {
            title: page.apps.length ? I18n.tr("App") : I18n.tr("No Flatpak apps installed")
            subtitle: page.info ? page.app + (page.info.hasOverrides ? I18n.tr(" · has your overrides") : "") : ""
            icon: "apps"
            RowLayout {
                spacing: 8
                visible: page.apps.length > 0
                AppIcon {
                    implicitSize: 28
                    name: page.app
                }
                FDropdown {
                    implicitWidth: 260
                    options: page.apps.map(a => ({ value: a.id, label: a.name || a.id }))
                    current: page.app
                    searchable: true
                    onSelected: v => page.select(v)
                }
            }
        }
        SettingRow {
            visible: page.info !== null && page.info.hasOverrides
            title: I18n.tr("Reset this app")
            subtitle: I18n.tr("Drop your overrides and use what the app asks for")
            icon: "restart_alt"
            FButton {
                text: I18n.tr("Reset")
                variant: "tonal"
                onClicked: page.run([Paths.bin, "flatpak", "reset", page.app])
            }
        }
    }

    Repeater {
        model: page.info ? page.groups : []
        delegate: Group {
            id: grp
            pane: modelData.key
            required property var modelData
            title: modelData.title
            Repeater {
                model: page.info.permissions[grp.modelData.key] || []
                delegate: SettingRow {
                    id: prow
                    required property var modelData
                    title: page.labels[modelData.name] || modelData.name
                    subtitle: (modelData.requested ? I18n.tr("Requested by the app") : I18n.tr("Not requested")) + " · " + (modelData.effective ? (modelData.access === "ro" ? "read-only" : "allowed") : "blocked")
                    icon: modelData.effective ? "check_circle" : "block"
                    FSegmented {
                        readonly property bool fs: grp.modelData.key === "filesystems"
                        implicitWidth: options.length * 82
                        options: fs ? [{ value: "default", label: I18n.tr("Default") }, { value: "ro", label: I18n.tr("Read") }, { value: "allow", label: I18n.tr("Allow") }, { value: "deny", label: I18n.tr("Deny") }]
                                    : [{ value: "default", label: I18n.tr("Default") }, { value: "allow", label: I18n.tr("Allow") }, { value: "deny", label: I18n.tr("Deny") }]
                        current: page.stateOf(prow.modelData, grp.modelData.key)
                        onSelected: v => page.change(grp.modelData.key, prow.modelData.name, v === "allow" && fs ? "rw" : v)
                    }
                }
            }
        }
    }

    FText {
        Layout.fillWidth: true
        visible: page.status !== ""
        text: page.status
        dim: true
        wrapMode: Text.Wrap
    }
}
