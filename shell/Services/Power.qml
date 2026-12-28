pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Services.UPower
import qs.Commons
import Quickshell.Io

// Battery + power profiles + session actions.
Singleton {
    id: root

    readonly property var device: UPower.displayDevice
    readonly property bool hasBattery: device?.isLaptopBattery ?? false
    readonly property real percent: Math.round((device?.percentage ?? 0) * 100)
    readonly property bool activelyCharging: device?.state === UPowerDeviceState.Charging
    readonly property bool charging: activelyCharging || device?.state === UPowerDeviceState.FullyCharged
    readonly property string icon: {
        if (charging)
            return "battery_charging_full";
        if (percent >= 95)
            return "battery_full";
        const bars = Math.max(0, Math.min(6, Math.floor(percent / 15)));
        return "battery_" + bars + "_bar";
    }
    readonly property string timeLeft: {
        const s = charging ? device?.timeToFull : device?.timeToEmpty;
        if (!s)
            return "";
        const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
        return (h > 0 ? h + "h " : "") + m + "m" + (charging ? I18n.tr(" until full") : I18n.tr(" left"));
    }

    readonly property bool onBattery: hasBattery && device?.state === UPowerDeviceState.Discharging

    // "Allow sleep" off: block every kind of sleep (lid, idle, menu, suspend key) while the shell runs
    Process {
        running: !Settings.data.power.allowSleep
        command: ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch:handle-suspend-key:handle-hibernate-key", "--who=Flamenco", "--why=Sleep is turned off in Flamenco Settings", "--mode=block", "sleep", "infinity"]
    }

    // Both PPD implementations publish the same D-Bus API. Only use native
    // TuneD calls when the bridge is absent, preserving tuned-ppd mappings.
    property var profileState: ({})
    property string profileError: ""
    readonly property bool nativeTuned: profileState.backend === "tuned"
    readonly property string profileId: nativeTuned ? profileState.current
        : PowerProfiles.profile === PowerProfile.Performance ? "performance"
        : PowerProfiles.profile === PowerProfile.PowerSaver ? "power-saver" : "balanced"
    readonly property string profileName: profileId === "performance" ? I18n.tr("Performance")
        : profileId === "power-saver" ? I18n.tr("Power saver") : profileId === "balanced" ? I18n.tr("Balanced")
        : (profileState.name || "TuneD")
    readonly property string profileIcon: profileId === "performance" ? "rocket_launch" : profileId === "power-saver" ? "eco" : "balance"
    readonly property bool hasPerformance: nativeTuned ? profileState.choices.includes("performance") : PowerProfiles.hasPerformanceProfile
    readonly property var profileOptions: [
        { value: "power-saver", label: I18n.tr("Power saver"), icon: "eco" },
        { value: "balanced", label: I18n.tr("Balanced"), icon: "balance" },
        { value: "performance", label: I18n.tr("Performance"), icon: "rocket_launch" }
    ].filter(p => nativeTuned ? profileState.choices.includes(p.value) : p.value !== "performance" || hasPerformance)

    property string pendingProfile: ""
    function refreshProfiles(requested = "") {
        if (profileQuery.running) {
            if (requested)
                pendingProfile = requested;
            return;
        }
        profileQuery.command = [Paths.bin, "power", "profiles"].concat(requested ? [requested] : []);
        profileQuery.running = true;
    }

    Component.onCompleted: refreshProfiles()
    Timer {
        interval: 30000
        repeat: true
        running: root.nativeTuned
        onTriggered: root.refreshProfiles()
    }
    Process {
        id: profileQuery
        onExited: {
            if (root.pendingProfile) {
                const requested = root.pendingProfile;
                root.pendingProfile = "";
                Qt.callLater(() => root.setProfile(requested));
            }
        }
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text);
                    root.profileError = result.error || "";
                    if (!result.error)
                        root.profileState = result;
                } catch (e) {
                    root.profileError = I18n.tr("Could not read power profiles.");
                }
            }
        }
    }

    function setProfile(id) {
        if (!profileOptions.some(p => p.value === id))
            return;
        if (nativeTuned)
            refreshProfiles(id);
        else
            PowerProfiles.profile = id === "performance" ? PowerProfile.Performance : id === "power-saver" ? PowerProfile.PowerSaver : PowerProfile.Balanced;
    }

    function cycleProfile() {
        if (!profileOptions.length)
            return;
        const i = profileOptions.findIndex(p => p.value === profileId);
        setProfile(profileOptions[(i + 1) % profileOptions.length].value);
    }

    function hibernate() {
        Quickshell.execDetached(["systemctl", "hibernate"]);
    }
    function suspendThenHibernate() {
        Quickshell.execDetached(["systemctl", "suspend-then-hibernate"]);
    }
    // sleep after being idle: suspend, hibernate, or suspend and hibernate later (Settings → Power)
    function idleSleep() {
        const how = Settings.data.power.idleSleep || "suspend";
        how === "hibernate" ? hibernate() : how === "suspend-then-hibernate" ? suspendThenHibernate() : suspend();
    }
    function suspend() {
        Quickshell.execDetached(["systemctl", "suspend"]);
    }
    function rebootFirmware() {
        Quickshell.execDetached(["systemctl", "reboot", "--firmware-setup"]);
    }
    // back to the login screen, leaving this session running (LightDM, GDM)
    function switchUser() {
        Quickshell.execDetached(["sh", "-c", "command -v dm-tool >/dev/null && exec dm-tool switch-to-greeter; command -v gdmflexiserver >/dev/null && exec gdmflexiserver"]);
    }
    property bool canSwitchUser: false
    Process {
        running: true
        command: ["sh", "-c", "command -v dm-tool || command -v gdmflexiserver"]
        onExited: code => root.canSwitchUser = code === 0
    }
    function reboot() {
        Quickshell.execDetached(["systemctl", "reboot"]);
    }
    function shutdown() {
        Quickshell.execDetached(["systemctl", "poweroff"]);
    }
    function logout() {
        if (Settings.data.session.logout === "niri" && Niri.isNiri)
            Niri.action("quit");                   // niri asks "Exit niri?" itself
        else
            Niri.action("quit", "--skip-confirmation");
    }
}
