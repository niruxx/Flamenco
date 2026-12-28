import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// ufw / firewalld. Reads without root where possible; changes are queued and
// applied together through polkit.
CompactPage {
    id: page
    panes: [
        { value: "status", label: I18n.tr("Status") },
        { value: "defaults", label: I18n.tr("Defaults"), available: page.backend === "ufw" },
        { value: "rules", label: I18n.tr("Rules"), available: page.backend === "ufw" },
        { value: "zones", label: I18n.tr("Zones"), available: page.backend === "firewalld" && page.running }
    ]
    title: I18n.tr("Firewall")
    subtitle: I18n.tr("Detects ufw or firewalld. Changes are collected below and applied together; Apply asks for administrator authentication.")

    property var st: ({ backend: "", conflict: false, ufw: { installed: false }, firewalld: { installed: false } })
    property bool loaded: false
    property string backend: ""            // which one this page manages
    property var ops: []                   // queued changes: [{ op, ..., label }]
    property string zone: ""               // firewalld zone being edited
    property string result: ""
    property bool resultFailed: false

    readonly property var ufw: st.ufw ?? ({})
    readonly property var fwd: st.firewalld ?? ({})
    readonly property var cur: backend === "ufw" ? ufw : backend === "firewalld" ? fwd : ({})
    readonly property bool running: cur.service?.active ?? false
    readonly property var zoneInfo: fwd.zoneInfo?.[zone] ?? ({ ports: [], services: [], target: "" })

    function refresh() {
        if (!getter.running)
            getter.running = true;
    }
    function queue(op, label) {
        ops = ops.concat([Object.assign({ label: label }, op)]);
    }
    function unqueue(i) {
        ops = ops.filter((_, j) => j !== i);
    }
    function runInTerminal(args) {
        runner.command = Paths.termHold(Paths.shellQuote(Paths.bin) + " firewall " + args);
        runner.running = true;
    }
    function apply() {
        const spec = { backend: page.backend, ops: page.ops.map(o => { const c = Object.assign({}, o); delete c.label; return c; }) };
        // Run outside a terminal so the helper uses pkexec and the session's
        // polkit agent can present its password dialog.
        page.result = "";
        page.resultFailed = false;
        runner.command = [Paths.bin, "firewall", "apply", "--json", JSON.stringify(spec)];
        runner.running = true;
    }

    Component.onCompleted: refresh()

    Process {
        id: getter
        command: [Paths.bin, "firewall", "status", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.st = JSON.parse(text);
                    if (!page.backend || !page.st[page.backend]?.installed)
                        page.backend = page.st.backend;
                    if (!page.zone || !(page.fwd.zones ?? []).includes(page.zone))
                        page.zone = page.fwd.defaultZone ?? "";
                    page.loaded = true;
                } catch (e) {}
            }
        }
    }

    // the terminal closes when the user is done; then re-read everything
    Process {
        id: runner
        stdout: StdioCollector {
            onStreamFinished: if (text.trim() && !text.trim().endsWith("done")) page.result = text.trim()
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) page.result = text.trim()
        }
        onExited: exitCode => {
            page.resultFailed = exitCode !== 0;
            if (page.resultFailed && !page.result)
                page.result = I18n.tr("Firewall changes were cancelled or failed")
            page.ops = [];
            page.refresh();
        }
    }

    // Terminals may detach before sudo finishes. Refresh when a load writes
    // its cache, so cancelling never leaves a retry timer running.
    Instantiator {
        model: ["firewalld.json", "firewall-ufw.json"]
        delegate: FileView {
            required property string modelData
            path: Paths.cacheDir + "/" + modelData
            watchChanges: true
            printErrors: false
            onFileChanged: page.refresh()
        }
    }

    // ── pending changes ──
    Rectangle {
        visible: page.ops.length > 0
        Layout.fillWidth: true
        implicitHeight: pend.implicitHeight + Theme.sp4 * 2
        radius: Theme.rLg
        color: Theme.alpha(Theme.accent, 0.12)
        border.width: 1
        border.color: Theme.alpha(Theme.accent, 0.5)

        ColumnLayout {
            id: pend
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.margins: Theme.sp4
            spacing: 6

            FText { text: page.ops.length + (page.ops.length > 1 ? I18n.tr(" pending changes") : I18n.tr(" pending change")); font.weight: Font.Bold }
            Repeater {
                model: page.ops
                RowLayout {
                    required property var modelData
                    required property int index
                    Layout.fillWidth: true
                    FIcon { icon: "pending_actions"; size: 16; color: Theme.accent }
                    FText { Layout.fillWidth: true; text: modelData.label; elide: Text.ElideRight }
                    FIconButton { icon: "close"; size: 26; iconSize: 14; onClicked: page.unqueue(index) }
                }
            }
            RowLayout {
                spacing: 8
                FButton { text: I18n.tr("Apply"); icon: "admin_panel_settings"; disabled: runner.running; onClicked: page.apply() }
                FButton { text: I18n.tr("Discard"); variant: "outlined"; onClicked: page.ops = [] }
            }
        }
    }

    SettingRow {
        visible: page.result !== ""
        title: page.result
        icon: page.resultFailed ? "error" : "info"
        FIconButton { icon: "close"; onClicked: page.result = "" }
    }

    // ── status ──
    Group {
        pane: "status"
        title: I18n.tr("Status")

        SettingRow {
            visible: page.loaded && !page.backend
            title: I18n.tr("No firewall installed")
            subtitle: I18n.tr("ufw is simpler; firewalld adds zones (groups of rules per network)")
            icon: "shield"
            Row {
                spacing: 6
                FButton { text: I18n.tr("Install ufw"); variant: "tonal"; onClicked: Paths.start(Paths.termHold("sudo pacman -S --needed ufw")) }
                FButton { text: I18n.tr("Install firewalld"); variant: "tonal"; onClicked: Paths.start(Paths.termHold("sudo pacman -S --needed firewalld")) }
            }
        }

        SettingRow {
            visible: page.ufw.installed && page.fwd.installed
            title: I18n.tr("Manage")
            subtitle: page.st.conflict ? I18n.tr("Both are running, and their rules clash. Disable one of them.") : I18n.tr("Both are installed; only one should run")
            icon: page.st.conflict ? "warning" : "compare_arrows"
            FSegmented {
                implicitWidth: 260
                options: [{ value: "ufw", label: I18n.tr("ufw") }, { value: "firewalld", label: I18n.tr("firewalld") }]
                current: page.backend
                onSelected: v => page.backend = v
            }
        }

        SettingRow {
            visible: page.backend !== ""
            title: page.backend + (page.running ? I18n.tr(" is on") : I18n.tr(" is off"))
            subtitle: (page.cur.service?.enabled ? I18n.tr("Starts at boot") : I18n.tr("Doesn't start at boot")) + (page.backend === "ufw" && page.ufw.enabled !== undefined ? I18n.tr(" · rules ") + (page.ufw.enabled ? I18n.tr("enabled") : I18n.tr("disabled")) : "")
            icon: page.running ? "verified_user" : "gpp_bad"
            FSwitch {
                checked: page.running
                onToggled: c => page.queue({ op: c ? "enable" : "disable" }, (c ? I18n.tr("Turn on ") : I18n.tr("Turn off ")) + page.backend)
            }
        }
    }

    // ── ufw ──
    Group {
        pane: "defaults"
        eligible: page.backend === "ufw"
        title: I18n.tr("Defaults")
        SettingRow {
            title: I18n.tr("Incoming connections")
            subtitle: I18n.tr("What happens to traffic no rule mentions")
            icon: "call_received"
            FDropdown {
                implicitWidth: 220
                options: [{ value: "deny", label: I18n.tr("Deny (recommended)") }, { value: "reject", label: I18n.tr("Reject") }, { value: "allow", label: I18n.tr("Allow") }]
                current: page.ufw.incoming ?? ""
                onSelected: v => page.queue({ op: "default", policy: v, direction: "incoming" }, I18n.tr("Incoming default: ") + v)
            }
        }
        SettingRow {
            title: I18n.tr("Outgoing connections")
            icon: "call_made"
            FDropdown {
                implicitWidth: 220
                options: [{ value: "allow", label: I18n.tr("Allow (recommended)") }, { value: "deny", label: I18n.tr("Deny") }, { value: "reject", label: I18n.tr("Reject") }]
                current: page.ufw.outgoing ?? ""
                onSelected: v => page.queue({ op: "default", policy: v, direction: "outgoing" }, I18n.tr("Outgoing default: ") + v)
            }
        }
        SettingRow {
            title: I18n.tr("Logging")
            icon: "receipt_long"
            FDropdown {
                implicitWidth: 220
                options: [{ value: "off", label: I18n.tr("Off") }, { value: "low", label: I18n.tr("Low") }, { value: "medium", label: I18n.tr("Medium") }, { value: "high", label: I18n.tr("High") }, { value: "full", label: I18n.tr("Full") }]
                current: page.ufw.logging ?? ""
                onSelected: v => page.queue({ op: "logging", level: v }, I18n.tr("Logging: ") + v)
            }
        }
    }

    Group {
        pane: "rules"
        eligible: page.backend === "ufw"
        title: I18n.tr("Rules")

        SettingRow {
            visible: page.ufw.rules === null || page.ufw.rules === undefined
            title: I18n.tr("Reading rules needs your password")
            subtitle: I18n.tr("ufw only shows its rules to root. Flamenco keeps a copy after each change.")
            icon: "lock"
            FButton { text: I18n.tr("Load rules"); icon: "key"; disabled: runner.running; onClicked: page.runInTerminal("load") }
        }

        SettingRow {
            visible: Array.isArray(page.ufw.rules) && page.ufw.rules.length === 0
            title: I18n.tr("No rules")
            subtitle: I18n.tr("Everything incoming follows the default above")
            icon: "rule"
        }

        Repeater {
            model: Array.isArray(page.ufw.rules) ? page.ufw.rules : []
            SettingRow {
                id: rrow
                required property var modelData
                readonly property bool queuedDelete: page.ops.some(o => o.op === "delete" && o.num === modelData.num)
                title: modelData.to + "  ·  " + modelData.action.toLowerCase() + " " + modelData.direction.toLowerCase()
                subtitle: I18n.tr("from ") + modelData.from + (modelData.comment ? " · " + modelData.comment : "") + (queuedDelete ? I18n.tr(" · will be deleted") : "")
                icon: modelData.action === "ALLOW" ? "check_circle" : modelData.action === "LIMIT" ? "speed" : "block"
                FIconButton {
                    icon: "delete"
                    iconColor: Theme.error
                    disabled: rrow.queuedDelete
                    onClicked: page.queue({ op: "delete", num: rrow.modelData.num }, I18n.tr("Delete rule ") + rrow.modelData.num + ": " + rrow.modelData.to + " " + rrow.modelData.action.toLowerCase())
                }
            }
        }

        SettingRow {
            visible: (page.ufw.rulesTime ?? 0) > 0
            title: I18n.tr("Rules as of ") + I18n.locale.toString(new Date((page.ufw.rulesTime ?? 0) * 1000), Time.use24h ? "ddd HH:mm" : "ddd h:mm AP")
            icon: "history"
            FButton { text: I18n.tr("Reload"); variant: "tonal"; disabled: runner.running; onClicked: page.runInTerminal("load") }
        }

        // add a rule
        ColumnLayout {
            Layout.fillWidth: true
            Layout.margins: 12
            spacing: 8
            FText { text: I18n.tr("Add a rule"); font.weight: Font.Bold }
            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                FTextField { id: uPort; Layout.preferredWidth: 150; icon: "lan"; placeholder: I18n.tr("port or 6000:6010") }
                FSegmented { id: uProto; implicitWidth: 200; options: [{ value: "tcp", label: I18n.tr("TCP") }, { value: "udp", label: I18n.tr("UDP") }, { value: "", label: I18n.tr("Both") }]; current: "tcp"; onSelected: v => current = v }
                FDropdown { id: uAction; implicitWidth: 130; options: [{ value: "allow", label: I18n.tr("Allow") }, { value: "deny", label: I18n.tr("Deny") }, { value: "reject", label: I18n.tr("Reject") }, { value: "limit", label: I18n.tr("Limit") }]; current: "allow"; onSelected: v => current = v }
            }
            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                FTextField { id: uFrom; Layout.fillWidth: true; icon: "public"; placeholder: I18n.tr("from (optional): 192.168.1.0/24") }
                FTextField { id: uComment; Layout.fillWidth: true; icon: "label"; placeholder: I18n.tr("comment (optional)") }
                FButton {
                    text: I18n.tr("Add")
                    icon: "add"
                    disabled: uPort.text.trim() === ""
                    onClicked: {
                        const port = uPort.text.trim() + (uProto.current ? "/" + uProto.current : "");
                        page.queue({ op: "add", port: port, action: uAction.current, from: uFrom.text.trim(), comment: uComment.text.trim() }, uAction.current + " " + port + (uFrom.text.trim() ? I18n.tr(" from ") + uFrom.text.trim() : ""));
                        uPort.text = "";
                        uFrom.text = "";
                        uComment.text = "";
                    }
                }
            }
        }
    }

    // ── firewalld ──
    Group {
        pane: "zones"
        eligible: page.backend === "firewalld" && page.running
        title: I18n.tr("Zones")

        SettingRow {
            visible: !page.fwd.readable
            title: I18n.tr("Couldn't read firewalld")
            subtitle: I18n.tr("Load the configuration explicitly with sudo; opening this page won't trigger repeated polkit prompts.")
            icon: "warning"
            FButton {
                text: I18n.tr("Load with sudo")
                variant: "tonal"
                disabled: runner.running
                onClicked: page.runInTerminal("load-firewalld")
            }
        }

        SettingRow {
            visible: page.fwd.readable ?? false
            title: I18n.tr("Zone")
            subtitle: I18n.tr("Each zone is a set of rules; each network interface belongs to one") + (page.zone === page.fwd.defaultZone ? I18n.tr(" · this is the default zone") : "")
            icon: "workspaces"
            Row {
                spacing: 6
                FDropdown {
                    implicitWidth: 200
                    options: (page.fwd.zones ?? []).map(z => ({ value: z, label: z + (z === page.fwd.defaultZone ? I18n.tr(" (default)") : "") + ((page.fwd.activeZones ?? {})[z] ? I18n.tr(" · active") : "") }))
                    current: page.zone
                    onSelected: v => page.zone = v
                }
                FButton {
                    visible: page.zone !== page.fwd.defaultZone
                    text: I18n.tr("Make default")
                    variant: "tonal"
                    onClicked: page.queue({ op: "set-default-zone", zone: page.zone }, I18n.tr("Default zone: ") + page.zone)
                }
            }
        }

        Repeater {
            model: [].concat(...Object.keys(page.fwd.activeZones ?? {}).map(z => (page.fwd.activeZones[z] || []).map(i => ({ iface: i, zone: z }))))
            SettingRow {
                id: irow
                required property var modelData
                title: I18n.tr("Interface ") + modelData.iface
                subtitle: I18n.tr("In zone ") + modelData.zone
                icon: "settings_ethernet"
                FDropdown {
                    implicitWidth: 200
                    options: page.fwd.zones ?? []
                    current: irow.modelData.zone
                    onSelected: v => page.queue({ op: "zone-interface", zone: v, interface: irow.modelData.iface }, I18n.tr("Move ") + irow.modelData.iface + I18n.tr(" to ") + v)
                }
            }
        }
    }

    Group {
        pane: "zones"
        eligible: page.backend === "firewalld" && page.running && (page.fwd.readable ?? false)
        title: I18n.tr("Open in “") + page.zone + "”"

        Repeater {
            model: page.zoneInfo.ports ?? []
            SettingRow {
                id: prow
                required property string modelData
                title: modelData
                subtitle: I18n.tr("Port")
                icon: "lan"
                FIconButton { icon: "delete"; iconColor: Theme.error; onClicked: page.queue({ op: "remove-port", zone: page.zone, port: prow.modelData }, I18n.tr("Close ") + prow.modelData + I18n.tr(" in ") + page.zone) }
            }
        }
        Repeater {
            model: page.zoneInfo.services ?? []
            SettingRow {
                id: srow
                required property string modelData
                title: modelData
                subtitle: I18n.tr("Service")
                icon: "dns"
                FIconButton { icon: "delete"; iconColor: Theme.error; onClicked: page.queue({ op: "remove-service", zone: page.zone, name: srow.modelData }, I18n.tr("Remove ") + srow.modelData + I18n.tr(" from ") + page.zone) }
            }
        }
        SettingRow {
            visible: (page.zoneInfo.ports ?? []).length === 0 && (page.zoneInfo.services ?? []).length === 0
            title: I18n.tr("Nothing open in this zone")
            icon: "shield"
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 12
            spacing: 8
            FTextField { id: fPort; Layout.preferredWidth: 160; icon: "lan"; placeholder: I18n.tr("port or 6000-6010") }
            FSegmented { id: fProto; implicitWidth: 150; options: [{ value: "tcp", label: I18n.tr("TCP") }, { value: "udp", label: I18n.tr("UDP") }]; current: "tcp"; onSelected: v => current = v }
            FButton {
                text: I18n.tr("Open port")
                icon: "add"
                disabled: fPort.text.trim() === ""
                onClicked: {
                    const port = fPort.text.trim().replace("-", ":") + "/" + fProto.current;
                    page.queue({ op: "add-port", zone: page.zone, port: port }, I18n.tr("Open ") + port + I18n.tr(" in ") + page.zone);
                    fPort.text = "";
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 12
            Layout.topMargin: 0
            spacing: 8
            FDropdown {
                id: fService
                Layout.fillWidth: true
                placeholder: I18n.tr("Add a service (ssh, http, samba…)")
                options: (page.fwd.services ?? []).filter(x => !(page.zoneInfo.services ?? []).includes(x))
                current: ""
                onSelected: v => page.queue({ op: "add-service", zone: page.zone, name: v }, I18n.tr("Allow ") + v + I18n.tr(" in ") + page.zone)
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        FIconButton { icon: "refresh"; onClicked: page.refresh() }
        FText { text: getter.running ? I18n.tr("Reading firewall…") : ""; dim: true }
    }
}
