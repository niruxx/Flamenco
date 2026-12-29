import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services

// Display sleep and session locking are independent. Waking outputs never
// dismisses the lock, even when the first input arrives during suspend.
Scope {
    id: root

    property bool blanked: false
    property bool sleeping: false
    readonly property bool resuming: sleeping || settle.running
    property string pending: ""

    function idleChanged(idle) {
        if (sleeping)
            return;
        if (idle && !resuming && !blanked) {
            Niri.rememberWorkspace();
            blanked = true;
            request("power-off-monitors");
        } else if (!idle && blanked) {
            wake();
        }
    }

    function beforeSleep() {
        if (!blanked)
            Niri.rememberWorkspace();
        sleeping = true;
        settle.stop();
        pending = "";
    }

    function resume() {
        // Re-arm idle detection after logind and the display server have
        // caught up, so stale idle notifications don't immediately blank again.
        wake();
    }

    function wake() {
        blanked = false;
        settle.restart();
        sleeping = false;
        request("power-on-monitors");
    }

    // An input event can beat the off command to the compositor. Run the
    // final requested action after the in-flight command in that case.
    function request(action) {
        pending = action;
        dispatch();
    }

    function dispatch() {
        if (sleeping || power.running || !pending)
            return;
        const action = pending;
        pending = "";
        power.command = Niri.bridged ? [Paths.bin, "wm", "action", action]
                                     : Niri.hyprland ? [Paths.bin, "hypr-dispatch", action]
                                     : ["niri", "msg", "action", action];
        power.running = true;
    }

    Process {
        id: power
        onExited: code => {
            if (code !== 0)
                console.warn("Display power command failed:", command.join(" "));
            if (root.pending)
                Qt.callLater(root.dispatch);
            else if (!root.blanked && !root.sleeping)
                Niri.refreshOutputs(true);
        }
    }

    Timer {
        id: settle
        interval: 1800
        onTriggered: {
            // Some connectors are not available on the first resume event.
            // Niri has no per-output DPMS feedback. Reassert "on" once
            // after link training, without toggling a working display off.
            if (!root.sleeping && !root.blanked && (!Niri.hyprland || Niri.outputsAsleep))
                root.request("power-on-monitors");
            else
                Niri.refreshOutputs();
        }
    }
}
