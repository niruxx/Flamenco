pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Super pressed and let go on its own, for the launcher or overview.
// Prefer a release-only compositor shortcut. Only the fallback needs input access.
Singleton {
    id: root

    readonly property var cfg: Settings.data.overview
    readonly property bool wanted: Settings.ready && cfg.superKeyAction !== "off"
    // "" (off) | starting | ready | permission (not in the input group) | no-keyboard | failed
    property string status: ""
    signal tapped

    property bool nativeBinding: false
    property bool fallback: false

    function configure() {
        if (!Settings.ready || setup.running)
            return;
        retry.stop();
        fallback = false;
        nativeBinding = false;
        proc.running = false;
        status = wanted ? "starting" : "";
        setup.enableTap = wanted;
        setup.command = [Paths.bin, "super-watch", wanted ? "--configure" : "--disable"];
        setup.running = true;
    }

    function start() {
        if (!fallback || !wanted || proc.running)
            return;
        status = "starting";
        proc.command = [Paths.bin, "super-watch", "--max-hold", String(cfg.superHold || 0.6)];
        proc.running = true;
    }

    onWantedChanged: Qt.callLater(configure)
    Component.onCompleted: Qt.callLater(configure)
    Connections {
        target: Settings
        function onReadyChanged() { Qt.callLater(root.configure); }
    }
    Connections {
        target: root.cfg
        function onSuperHoldChanged() {
            if (root.fallback)
                holdDelay.restart();
        }
    }

    Timer {
        id: holdDelay
        interval: 300
        onTriggered: {
            if (!root.fallback)
                return;
            if (proc.running) {
                proc.running = false;
                restart();
            } else {
                retry.stop();
                root.start();
            }
        }
    }

    Process {
        id: setup
        property bool enableTap
        onExited: code => {
            if (enableTap !== root.wanted) {
                Qt.callLater(root.configure);
                return;
            }
            if (!root.wanted)
                return;
            if (code === 0) {
                root.nativeBinding = true;
                root.status = "ready";
            } else if (code === 2) {
                root.fallback = true;
                root.start();
            } else {
                root.status = "failed";
                retry.restart();
            }
        }
    }

    Process {
        id: proc
        stdout: SplitParser {
            onRead: line => {
                if (line === "tap")
                    root.tapped();
                else if (line.startsWith("ready"))
                    root.status = "ready";
                else if (line === "error permission")
                    root.status = "permission";
                else if (line === "error no-keyboard")
                    root.status = "no-keyboard";
            }
        }
        onExited: code => {
            if (!root.wanted || !root.fallback)
                return;
            if (code === 3) {
                root.status = "permission";
                return;
            }
            // crashed or got killed: try again in a bit
            root.status = "failed";
            retry.start();
        }
    }

    Timer {
        id: retry
        interval: 5000
        onTriggered: if (root.wanted && !root.nativeBinding) root.fallback ? root.start() : root.configure()
    }
}
