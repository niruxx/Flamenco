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
        { value: "power", label: I18n.tr("Power") },
        { value: "sleep", label: I18n.tr("Sleep") },
        { value: "lid", label: I18n.tr("Laptop lid") },
        { value: "buttons", label: I18n.tr("Power button") },
        { value: "power-menu", label: I18n.tr("Power menu") },
        { value: "password-dialog", label: I18n.tr("Password dialog") }
    ]
    title: I18n.tr("Power")
    subtitle: I18n.tr("Power profiles, sleep, and what the lid and power button do.")

    readonly property var pw: Settings.data.power
    property var logind: ({})          // effective values from logind
    property var draft: ({})           // edits not applied yet
    property bool loaded: false
    readonly property bool dirty: Object.keys(draft).some(k => draft[k] !== logind[k])
    readonly property var actions: [
        { value: "suspend", label: I18n.tr("Sleep (suspend)") },
        { value: "hibernate", label: I18n.tr("Hibernate") },
        { value: "suspend-then-hibernate", label: I18n.tr("Suspend, then hibernate") },
        { value: "lock", label: I18n.tr("Lock the screen only") },
        { value: "ignore", label: I18n.tr("Do nothing") },
        { value: "poweroff", label: I18n.tr("Power off") }
    ]
    // "menu" = logind ignores the key and a shortcut opens Flamenco's power menu
    readonly property bool powerKeyMenu: Settings.data.keyboard.shortcuts.some(sc => sc.key === "XF86PowerOff" && sc.type === "flamenco" && sc.value === "power")

    function value(k) {
        return draft[k] ?? logind[k] ?? "";
    }
    function set(k, v) {
        const d = Object.assign({}, draft);
        d[k] = v;
        draft = d;
    }
    function load() {
        if (!getter.running)
            getter.running = true;
    }
    function applyLogind() {
        const spec = {};
        for (const k of ["HandleLidSwitch", "HandleLidSwitchExternalPower", "HandleLidSwitchDocked", "HandlePowerKey"])
            spec[k] = value(k);
        runner.command = Paths.termHold(Paths.shellQuote(Paths.bin) + " power logind apply --json " + Paths.shellQuote(JSON.stringify(spec)));
        runner.running = true;
    }
    function setPowerKey(v) {
        // the "menu" choice is logind=ignore + an XF86PowerOff shortcut
        const others = Settings.data.keyboard.shortcuts.filter(sc => sc.key !== "XF86PowerOff");
        if (v === "menu") {
            Keyboard.setShortcuts(others.concat([{ key: "XF86PowerOff", type: "flamenco", value: "power", title: I18n.tr("Power menu") }]));
            set("HandlePowerKey", "ignore");
        } else {
            if (others.length !== Settings.data.keyboard.shortcuts.length)
                Keyboard.setShortcuts(others);
            set("HandlePowerKey", v);
        }
    }

    Component.onCompleted: {
        load();
        Keyboard.load();
        Power.refreshProfiles();
    }

    Process {
        id: getter
        command: [Paths.bin, "power", "logind", "get"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.logind = JSON.parse(text);
                    page.draft = {};
                    page.loaded = true;
                } catch (e) {}
            }
        }
    }
    Process {
        id: runner
        onExited: page.load()
    }

    Group {
        pane: "power"
        title: I18n.tr("Power profile")
        SettingRow {
            id: profileRow
            title: Power.profileName
            subtitle: Power.profileId === "power-saver" ? I18n.tr("Longer battery, lower performance") : Power.profileId === "performance" ? I18n.tr("Maximum performance, more power and heat") : I18n.tr("Balance performance and power use")
            icon: Power.profileIcon
            PanePicker {
                width: Math.min(profileRow.controlWidth, Math.max(needed, Power.profileOptions.length * 130 * Theme.scale))
                options: Power.profileOptions
                current: Power.profileId
                onSelected: v => Power.setProfile(v)
            }
        }
        SettingRow {
            visible: !!Power.profileError || !Power.hasPerformance
            title: Power.profileError ? I18n.tr("Power profiles") : I18n.tr("Performance unavailable")
            subtitle: Power.profileError || I18n.tr("The active power service does not offer a performance profile.")
            icon: "info"
        }
    }

    Group {
        pane: "power"
        eligible: Power.hasBattery
        title: I18n.tr("Battery")
        SettingRow {
            title: Power.percent + "%" + (Power.charging ? I18n.tr(", charging") : "")
            subtitle: Power.timeLeft
            icon: Power.icon
        }
    }

    Group {
        pane: "power"
        eligible: Power.hasBattery
        title: I18n.tr("Battery warnings")
        SwitchRow {
            title: I18n.tr("Warn when the battery runs low")
            subtitle: I18n.tr("A notification at the low level, and a critical one (it shows even with Do Not Disturb) at the critical level")
            icon: "battery_alert"
            target: page.pw
            key: "batteryWarnings"
        }
        SliderRow { visible: page.pw.batteryWarnings; title: I18n.tr("Low"); icon: "battery_2_bar"; target: page.pw; key: "batteryWarnLow"; from: 10; to: 40; stepSize: 1; suffix: "%" }
        SliderRow { advanced: true; visible: page.pw.batteryWarnings; title: I18n.tr("Critical"); icon: "battery_alert"; target: page.pw; key: "batteryWarnCritical"; from: 3; to: 20; stepSize: 1; suffix: "%" }
        ChoiceRow {
            visible: page.pw.batteryWarnings
            advanced: true
            title: I18n.tr("When it's nearly empty")
            subtitle: (page.pw.batteryEmptyAction || "none") === "none" ? I18n.tr("Nothing: it runs until the battery gives out")
                : I18n.tr("At ") + Math.max(2, Math.min(page.pw.batteryWarnLow - 1, page.pw.batteryWarnCritical) - 5) + I18n.tr("%, after a minute's warning (plugging in cancels it)")
            icon: "battery_0_bar"
            target: page.pw
            key: "batteryEmptyAction"
            segWidth: 96
            options: [{ value: "none", label: I18n.tr("Nothing") }, { value: "suspend", label: I18n.tr("Suspend") }, { value: "hibernate", label: I18n.tr("Hibernate") }, { value: "poweroff", label: I18n.tr("Shut down") }]
        }
        SettingRow {
            visible: page.pw.batteryWarnings
            title: I18n.tr("Try it")
            subtitle: I18n.tr("Shows the low battery warning")
            icon: "science"
            FButton { text: I18n.tr("Show a test"); variant: "tonal"; onClicked: BatteryAlerts.test() }
        }
    }

    // Zero remains the disabled value for existing configs and idle monitors.
    // Remember each positive timeout separately across shell restarts.
    component TimerSwitch: SettingRow {
        id: timerRow
        required property var target
        required property string key
        required property int fallback
        readonly property int minutes: target[key]
        function setEnabledTimer(on) {
            if (on === (minutes > 0))
                return;
            const saved = Settings.data.power.savedIdleMinutes;
            if (!on) {
                const updated = Object.assign({}, saved);
                updated[key] = minutes;
                Settings.data.power.savedIdleMinutes = updated;
            }
            target[key] = on ? (saved[key] || fallback) : 0;
        }
        FSwitch {
            accessibleName: timerRow.title
            checked: timerRow.minutes > 0
            onToggled: on => timerRow.setEnabledTimer(on)
        }
    }

    Group {
        pane: "sleep"
        title: I18n.tr("Auto-lock")
        SwitchRow {
            title: I18n.tr("Lock when idle")
            icon: "lock_clock"
            target: Settings.data.lock
            key: "autoLock"
        }
        SliderRow {
            visible: Settings.data.lock.autoLock
            title: Power.hasBattery ? I18n.tr("Lock after, plugged in") : I18n.tr("Lock after")
            icon: "timer"
            target: Settings.data.lock
            key: "idleMinutes"
            from: 1; to: 60; stepSize: 1; suffix: " min"
        }
        SliderRow {
            visible: Settings.data.lock.autoLock && Power.hasBattery
            title: I18n.tr("Lock after, on battery")
            icon: "battery_5_bar"
            target: Settings.data.lock
            key: "idleMinutesBattery"
            from: 1; to: 60; stepSize: 1; suffix: " min"
        }
    }

    Group {
        pane: "sleep"
        title: I18n.tr("Screen off when idle")
        TimerSwitch {
            title: I18n.tr("Turn screens off, plugged in")
            icon: "monitor"
            target: Settings.data.lock
            key: "screenOffMinutes"
            fallback: 15
        }
        SliderRow {
            visible: Settings.data.lock.screenOffMinutes > 0
            title: I18n.tr("Screen timeout, plugged in")
            icon: "timer"
            target: Settings.data.lock
            key: "screenOffMinutes"
            from: 1; to: 90; stepSize: 1; suffix: " min"
        }
        TimerSwitch {
            title: I18n.tr("Turn screens off, on battery")
            subtitle: Power.hasBattery ? "" : I18n.tr("Applies only when running on battery power")
            icon: "battery_5_bar"
            target: Settings.data.lock
            key: "screenOffMinutesBattery"
            fallback: 7
        }
        SliderRow {
            visible: Settings.data.lock.screenOffMinutesBattery > 0
            title: I18n.tr("Screen timeout, on battery")
            icon: "timer"
            target: Settings.data.lock
            key: "screenOffMinutesBattery"
            from: 1; to: 90; stepSize: 1; suffix: " min"
        }
    }

    Group {
        pane: "sleep"
        title: I18n.tr("Automatic sleep")
        SwitchRow {
            title: I18n.tr("Allow the computer to sleep")
            subtitle: I18n.tr("Turning this off blocks suspend. Auto-lock and screen timers work independently.")
            icon: "bedtime"
            target: page.pw
            key: "allowSleep"
        }
        SwitchRow {
            visible: page.pw.allowSleep
            title: I18n.tr("Lock the screen before sleeping")
            subtitle: I18n.tr("Also covers closing the lid and suspends started elsewhere")
            icon: "lock"
            target: page.pw
            key: "lockOnSleep"
        }
        TimerSwitch {
            visible: page.pw.allowSleep
            title: I18n.tr("Sleep when idle, plugged in")
            icon: "power"
            target: page.pw
            key: "idleSuspendAC"
            fallback: 30
        }
        SliderRow {
            visible: page.pw.allowSleep && page.pw.idleSuspendAC > 0
            title: I18n.tr("Sleep after, plugged in")
            icon: "timer"
            target: page.pw
            key: "idleSuspendAC"
            from: 5; to: 240; stepSize: 5; suffix: " min"
        }
        TimerSwitch {
            visible: page.pw.allowSleep
            title: I18n.tr("Sleep when idle, on battery")
            icon: "battery_5_bar"
            target: page.pw
            key: "idleSuspendBattery"
            fallback: 15
        }
        SliderRow {
            visible: page.pw.allowSleep && page.pw.idleSuspendBattery > 0
            title: I18n.tr("Sleep after, on battery")
            icon: "timer"
            target: page.pw
            key: "idleSuspendBattery"
            from: 5; to: 120; stepSize: 5; suffix: " min"
        }
        ChoiceRow {
            visible: page.pw.allowSleep && (page.pw.idleSuspendBattery > 0 || page.pw.idleSuspendAC > 0)
            title: I18n.tr("Idle sleep means")
            subtitle: ({ suspend: I18n.tr("Suspend: quick to wake, uses a little battery"), hibernate: I18n.tr("Hibernate: saves to disk and powers off (needs swap set up for it)"),
                         "suspend-then-hibernate": I18n.tr("Suspend, then hibernate after a while (systemd's HibernateDelaySec)") })[page.pw.idleSleep || "suspend"]
            icon: "bedtime"
            target: page.pw
            key: "idleSleep"
            segWidth: 130
            options: [{ value: "suspend", label: I18n.tr("Suspend") }, { value: "hibernate", label: I18n.tr("Hibernate") }, { value: "suspend-then-hibernate", label: I18n.tr("Both") }]
        }
    }

    Group {
        pane: "password-dialog"
        advanced: true
        title: I18n.tr("Password dialog")
        SwitchRow {
            title: I18n.tr("Flamenco's password dialog")
            subtitle: !page.pw.polkitAgent ? I18n.tr("Off: another polkit agent has to be running, or apps can't ask for your password")
                : !PolkitAuth.available ? I18n.tr("Your Quickshell was built without polkit support, so another agent (polkit-gnome, polkit-kde…) is needed")
                : PolkitAuth.other !== "" ? PolkitAuth.other + I18n.tr(" is running and answers instead. Take it out of your startup (niri: its spawn-at-startup line) and log in again")
                : I18n.tr("When an app (or Flamenco) needs your password for something that changes the system")
            icon: "admin_panel_settings"
            target: page.pw
            key: "polkitAgent"
        }
        SettingRow {
            visible: page.pw.polkitAgent && PolkitAuth.available
            title: I18n.tr("Try it")
            subtitle: I18n.tr("Asks for your password the way apps do (nothing is changed)")
            icon: "science"
            Row {
                spacing: 6
                FButton {
                    text: I18n.tr("Test")
                    variant: "tonal"
                    onClicked: Quickshell.execDetached(["pkexec", "--disable-internal-agent", "true"])
                }
                FButton {
                    text: I18n.tr("Check again")
                    variant: "text"
                    onClicked: PolkitAuth.findOthers()
                }
            }
        }
    }

    Group {
        pane: "power-menu"
        title: I18n.tr("Power menu")
        SettingRow {
            title: I18n.tr("Hold to confirm")
            subtitle: I18n.tr("How long to hold each button before it acts, so a stray click can't log you out. 0 s acts on a click.")
            icon: "touch_app"
            FButton {
                text: page.pw.holdLogout === 0 && page.pw.holdReboot === 0 && page.pw.holdShutdown === 0 ? I18n.tr("Back to 0.5 s") : I18n.tr("All instant")
                variant: "tonal"
                onClicked: {
                    const v = page.pw.holdLogout === 0 && page.pw.holdReboot === 0 && page.pw.holdShutdown === 0 ? 0.5 : 0;
                    page.pw.holdLogout = v;
                    page.pw.holdReboot = v;
                    page.pw.holdShutdown = v;
                }
            }
        }
        SliderRow { title: I18n.tr("Log out"); subtitle: page.pw.holdLogout === 0 ? I18n.tr("Instant") : ""; icon: "logout"; target: page.pw; key: "holdLogout"; from: 0; to: 10; stepSize: 0.5; decimals: 1; suffix: " s" }
        SliderRow { title: I18n.tr("Restart"); subtitle: page.pw.holdReboot === 0 ? I18n.tr("Instant") : ""; icon: "restart_alt"; target: page.pw; key: "holdReboot"; from: 0; to: 10; stepSize: 0.5; decimals: 1; suffix: " s" }
        SliderRow { title: I18n.tr("Shut down"); subtitle: page.pw.holdShutdown === 0 ? I18n.tr("Instant") : ""; icon: "power_settings_new"; target: page.pw; key: "holdShutdown"; from: 0; to: 10; stepSize: 0.5; decimals: 1; suffix: " s" }
        SliderRow { advanced: true; title: I18n.tr("Countdown"); subtitle: page.pw.countdown > 0 ? I18n.tr("Actions that aren't held count down first; Esc cancels") : I18n.tr("Off: they run at once (or once held)"); icon: "timer"; target: page.pw; key: "countdown"; from: 0; to: 15; stepSize: 1; suffix: " s" }
        SwitchRow { advanced: true; title: I18n.tr("Hibernate button"); icon: "downloading"; target: page.pw; key: "menuHibernate" }
        SwitchRow { advanced: true; title: I18n.tr("Firmware setup button"); subtitle: I18n.tr("Restarts into the computer's UEFI setup"); icon: "developer_board"; target: page.pw; key: "menuFirmware" }
        SwitchRow { advanced: true; title: I18n.tr("Switch user button"); subtitle: Power.canSwitchUser ? I18n.tr("Back to the login screen, this session kept") : I18n.tr("Needs a login manager that can (LightDM's dm-tool, GDM)"); icon: "switch_account"; target: page.pw; key: "menuSwitchUser" }
        SettingRow {
            title: I18n.tr("Open the power menu")
            subtitle: I18n.tr("Mod+Escape, or the power button in the bar")
            icon: "power_settings_new"
            FButton {
                text: I18n.tr("Try it")
                variant: "text"
                onClicked: {
                    Panels.settingsOpen = false;
                    Panels.open("power", "");
                }
            }
        }
    }

    Group {
        pane: "lid"
        title: I18n.tr("Laptop lid")
        SettingRow {
            visible: page.loaded && !page.logind.hasLid
            title: I18n.tr("No lid detected")
            subtitle: I18n.tr("These apply on laptops; you can still set them")
            icon: "info"
        }
        SettingRow {
            title: I18n.tr("When closed on battery")
            icon: "battery_full"
            FDropdown { implicitWidth: 260; options: page.actions; current: page.value("HandleLidSwitch"); onSelected: v => page.set("HandleLidSwitch", v) }
        }
        SettingRow {
            title: I18n.tr("When closed while plugged in")
            icon: "power"
            FDropdown { implicitWidth: 260; options: page.actions; current: page.value("HandleLidSwitchExternalPower"); onSelected: v => page.set("HandleLidSwitchExternalPower", v) }
        }
        SettingRow {
            title: I18n.tr("When closed with an external monitor")
            subtitle: I18n.tr("Docked")
            icon: "desktop_windows"
            FDropdown { implicitWidth: 260; options: page.actions; current: page.value("HandleLidSwitchDocked"); onSelected: v => page.set("HandleLidSwitchDocked", v) }
        }
    }

    Group {
        pane: "buttons"
        title: I18n.tr("Power button")
        SettingRow {
            title: I18n.tr("When pressed")
            icon: "power_settings_new"
            FDropdown {
                implicitWidth: 260
                options: [{ value: "menu", label: I18n.tr("Show the power menu") }].concat(page.actions.filter(a => a.value !== "lock"))
                current: page.powerKeyMenu && page.value("HandlePowerKey") === "ignore" ? "menu" : page.value("HandlePowerKey")
                onSelected: v => page.setPowerKey(v)
            }
        }
    }

    GridLayout {
        columns: width < 540 * Theme.scale ? 1 : 3
        visible: page.activePane === "lid" || page.activePane === "buttons" || page.dirty
        Layout.fillWidth: true
        columnSpacing: Theme.sp2
        rowSpacing: Theme.sp2
        FButton {
            text: I18n.tr("Apply lid & power button")
            icon: "admin_panel_settings"
            disabled: !page.dirty || runner.running
            onClicked: page.applyLogind()
        }
        FButton {
            visible: page.logind.managed ?? false
            text: I18n.tr("Back to system defaults")
            variant: "outlined"
            onClicked: {
                runner.command = Paths.termHold(Paths.shellQuote(Paths.bin) + " power logind reset");
                runner.running = true;
            }
        }
        FText {
            Layout.fillWidth: true
            text: page.dirty ? I18n.tr("Lid and power-button changes need your password (systemd-logind).") : I18n.tr("Apply changes to update system-wide settings.")
            dim: true
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fsSm
        }
    }
}
