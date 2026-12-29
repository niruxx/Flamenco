pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Settings unloads while the capture is pending, so the timer lives here.
Singleton {
    id: root

    readonly property bool busy: remaining > 0 || wait.running || proc.running || back.running
    property bool reopen: false
    property int remaining: 0
    property int delay: 0
    property string screenName: ""
    property string mode: "region"

    function fromSettings(mode) {
        if (busy)
            return;
        root.mode = mode;
        screenName = Panels.targetScreen("");
        reopen = Panels.settingsOpen;
        Panels.settingsOpen = false;
        delay = Math.max(0, Math.min(30, Settings.data.screenshot.delay));
        remaining = delay;
        if (remaining)
            tick.start();
        else
            wait.start();
    }

    function cancel() {
        if (remaining <= 0)
            return;
        tick.stop();
        remaining = 0;
        restoreSettings();
    }

    function restoreSettings() {
        if (reopen) {
            reopen = false;
            Panels.openSettings("screenshots");
        }
    }

    Timer {
        id: tick
        interval: 1000
        repeat: true
        onTriggered: {
            if (--root.remaining === 0) {
                stop();
                wait.start();
            }
        }
    }

    Timer {
        id: wait
        // Let the compositor remove the countdown or finish closing Settings.
        interval: root.delay ? 100 : 450
        onTriggered: {
            proc.command = [Paths.bin, "screenshot", root.mode, "--delay", "0"];
            proc.running = true;
        }
    }

    Process {
        id: proc
        onExited: if (root.reopen) back.restart()
    }

    Timer {
        id: back
        interval: 400
        onTriggered: root.restoreSettings()
    }
}
