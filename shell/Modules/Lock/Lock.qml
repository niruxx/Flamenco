import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Services.Pam
import qs.Commons
import qs.Services
import qs.Widgets

// Session lock (ext-session-lock) + PAM auth + idle auto-lock.
Scope {
    id: root

    property bool locked: false
    onLockedChanged: {
        Hooks.run(locked ? "lock" : "unlock");
        if (!locked)
            Niri.refreshOutputs();
    }
    property bool unlocking: false
    property real exitProgress: 0
    property real cover: 0
    property string buffer: ""
    property bool authenticating: false
    property string errorText: ""
    property int shakeCount: 0

    readonly property var cfg: Settings.data.lock

    function lock() {
        if (cfg.backend === "command" && cfg.command.trim() !== "") {
            Quickshell.execDetached(["sh", "-c", cfg.command]);
            return;
        }
        if (locked && !unlocking)
            return;
        // A new lock request (including suspend) cancels an authenticated exit.
        exitMotion.stop();
        reveal.stop();
        cover = 0;
        exitProgress = 0;
        buffer = "";
        errorText = "";
        unlocking = false;
        editingWidgets = false;
        LoginLayout.refresh();
        locked = true;
        Fingerprint.refresh();
    }

    property bool editingWidgets: false

    function editWidgets() {
        if (!locked || unlocking || authenticating || (LoginLayout.shared && (!LoginLayout.ready || LoginLayout.locked)))
            return;
        buffer = "";
        editingWidgets = true;
    }

    function submit() {
        if (!locked || unlocking || authenticating || editingWidgets || buffer === "")
            return;
        errorText = "";
        authenticating = true;
        pam.start();
    }

    function granted() {
        if (!locked || unlocking)
            return;
        editingWidgets = false;
        unlocking = true;
        buffer = "";
        errorText = "";
        cover = exitMotion.duration > 0 && reveal.duration > 0 ? 1 : 0;
        exitMotion.start();
    }

    PamContext {
        id: pam
        config: "login"
        onPamMessage: {
            if (responseRequired)
                respond(root.buffer);
        }
        onCompleted: result => {
            root.authenticating = false;
            if (result === PamResult.Success) {
                root.granted();
            } else {
                root.errorText = I18n.tr("Wrong password");
                root.buffer = "";
                root.shakeCount++;
            }
        }
        onError: () => {
            root.authenticating = false;
            root.errorText = I18n.tr("Authentication error");
        }
    }

    // ── fingerprint ──
    // A second PAM check that waits for a finger the whole time the screen is
    // locked, next to the password one. It uses the shell's own PAM file
    // (assets/pam/fingerprint: pam_fprintd only), so /etc/pam.d isn't touched.
    readonly property bool fpWanted: locked && !unlocking && cfg.fingerprint && Fingerprint.enrolled
    property string fpText: ""
    property bool fpError: false
    property int fpQuickFails: 0
    property real fpStartedAt: 0

    onFpWantedChanged: fpWanted ? fpStart() : fpStop()

    function fpStart() {
        if (fprint.active)
            return;
        fpStartedAt = Date.now();
        fprint.start();
    }

    function fpStop() {
        fpRetry.stop();
        if (fprint.active)
            fprint.abort();
        fpText = "";
        fpError = false;
        fpQuickFails = 0;
    }

    // after a timeout or too many misses, start again; stop if it keeps failing at once (no reader)
    function fpAgain() {
        fpQuickFails = Date.now() - fpStartedAt < 3000 ? fpQuickFails + 1 : 0;
        if (fpWanted && fpQuickFails < 3)
            fpRetry.restart();
    }

    PamContext {
        id: fprint
        configDirectory: Quickshell.shellDir + "/assets/pam"
        config: "fingerprint"
        onPamMessage: {
            if (responseRequired) {
                respond("");
                return;
            }
            if (messageIsError && !/time/i.test(message)) {
                root.fpError = true;
                root.fpText = I18n.tr("Not recognized, try again");
                fpClear.restart();
            }
        }
        onCompleted: result => {
            if (result === PamResult.Success) {
                if (pam.active)
                    pam.abort();
                root.authenticating = false;
                root.granted();
            } else {
                root.fpAgain();
            }
        }
        onError: () => root.fpAgain()
    }

    Timer {
        id: fpRetry
        interval: 1500
        onTriggered: if (root.fpWanted) root.fpStart()
    }
    Timer {
        id: fpClear
        interval: 2500
        onTriggered: {
            root.fpError = false;
            root.fpText = "";
        }
    }

    // One clock for every output. Only successful PAM can start this animation.
    Anim {
        id: exitMotion
        target: root
        property: "exitProgress"
        to: 1
        motionRole: "exit"
        area: "lock"
        onFinished: {
            if (!root.unlocking)
                return;
            root.locked = false;
            root.unlocking = false;
            if (root.cover > 0)
                reveal.start();
        }
    }

    Anim {
        id: reveal
        target: root
        property: "cover"
        to: 0
        motionRole: "fade"
        area: "lock"
    }

    // Map behind the secure surface during its exit. The wallpaper fades
    // away over the unlocked desktop without intercepting clicks or keys.
    Variants {
        model: root.locked || root.cover > 0 || root.cfg.backend === "flamenco" ? Quickshell.screens : []
        PanelWindow {
            id: bridge
            required property ShellScreen modelData
            screen: modelData
            visible: root.cover > 0
            color: "transparent"
            anchors { top: true; bottom: true; left: true; right: true }
            exclusionMode: ExclusionMode.Ignore
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.namespace: "flamenco-unlock"
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            mask: Region {}
            Rectangle {
                anchors.fill: parent
                visible: still.status !== Image.Ready
                color: "#191622"
                opacity: root.cover
            }
            LockWallpaper {
                id: still
                anchors.fill: parent
                output: bridge.modelData
                opacity: root.cover
            }
        }
    }

    WlSessionLock {
        locked: root.locked

        WlSessionLockSurface {
            id: surface
            color: "#191622"
            LockSurface {
                anchors.fill: parent
                focus: true
                ctx: root
                output: surface.screen
            }
        }
    }

    DisplayPower { id: displays }

    // ── idle ──
    // lock and screen off: separate times on battery and plugged in (Settings → Lock & Login)
    IdleMonitor {
        readonly property int minutes: Power.onBattery ? (Settings.data.lock.idleMinutesBattery ?? 5) : Settings.data.lock.idleMinutes
        enabled: Settings.data.lock.autoLock && !Toggles.caffeine && !GameMode.keepAwake
        timeout: Math.max(1, minutes) * 60
        respectInhibitors: true
        onIsIdleChanged: if (isIdle) root.lock()
    }

    IdleMonitor {
        readonly property int minutes: Power.onBattery ? (Settings.data.lock.screenOffMinutesBattery ?? 7) : Settings.data.lock.screenOffMinutes
        enabled: minutes > 0 && !Toggles.caffeine && !GameMode.keepAwake && !displays.resuming
        timeout: Math.max(1, minutes) * 60
        respectInhibitors: true
        // Ignore stale idle events during a settings reload. If the timer is
        // disabled while blanked, it can no longer report the next input.
        onIsIdleChanged: displays.idleChanged(enabled && isIdle)
        onEnabledChanged: if (!enabled && displays.blanked && !displays.sleeping) displays.wake()
    }

    // suspend after being idle (separate timers on battery / plugged in)
    IdleMonitor {
        readonly property int minutes: Power.onBattery ? Settings.data.power.idleSuspendBattery : Settings.data.power.idleSuspendAC
        enabled: minutes > 0 && Settings.data.power.allowSleep && !Toggles.caffeine && !GameMode.keepAwake && !displays.resuming
        timeout: Math.max(1, minutes) * 60
        respectInhibitors: true
        onIsIdleChanged: if (isIdle) {
            if (Settings.data.power.lockOnSleep)
                root.lock();
            Power.idleSleep();
        }
    }

    // logind: PrepareForSleep(true) right before any suspend (lid, idle, menu, systemctl)
    // and Session.Lock for `loginctl lock-session` / HandleLidSwitch=lock
    readonly property string sessionPath: {
        const id = Quickshell.env("XDG_SESSION_ID") || "";
        // D-Bus object paths escape a leading digit as _3X
        return id ? "/org/freedesktop/login1/session/" + (/^[0-9]/.test(id) ? "_3" + id[0] + id.slice(1) : id) : "";
    }
    Timer {
        id: reconnectLogind
        interval: 3000
        onTriggered: loginSignals.running = true
    }
    Process {
        id: loginSignals
        running: true
        onExited: {
            if (displays.sleeping)
                displays.resume();
            reconnectLogind.restart();
        }
        command: ["gdbus", "monitor", "--system", "--dest", "org.freedesktop.login1"]
        stdout: SplitParser {
            onRead: line => {
                if (line.includes("PrepareForSleep (true")) {
                    displays.beforeSleep();
                    if (Settings.data.power.lockOnSleep)
                        root.lock();
                } else if (line.includes("PrepareForSleep (false")) {
                    displays.resume();
                } else if (line.includes(".Session.Lock ") && (!root.sessionPath || line.startsWith(root.sessionPath + ":")))
                    root.lock();
            }
        }
    }

    IpcHandler {
        target: "lock"
        function lock(): void {
            root.lock();
        }
        function isLocked(): bool {
            return root.locked;
        }
    }
}
