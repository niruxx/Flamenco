pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Monitor configuration through the compositor (`flamenco display …`).
Singleton {
    id: root

    property var outputs: []            // see `flamenco display list --json`
    property bool loading: lister.running
    property bool busy: applier.running || saver.running || preferenceWriter.running
    property string status: ""
    property bool identifying: false

    signal applied(bool ok)
    signal saved(bool ok)

    function refresh() {
        if (!lister.running)
            lister.running = true;
        if (xwaylandMismatch && !xwayland.running)
            xwaylandDelay.restart();
    }

    readonly property string primary: {
        const saved = Settings.data.displays.primary;
        return outputs.find(o => o.enabled && o.name === saved)?.name
            || outputs.find(o => o.enabled && o.primary)?.name || "";
    }
    readonly property string preferredScreen: Settings.ready
        ? Quickshell.screens.find(s => s.name === Settings.data.displays.primary)?.name ?? "" : ""
    property bool xwaylandMismatch: false
    onPreferredScreenChanged: {
        xwaylandMismatch = false;
        if (preferredScreen)
            xwaylandDelay.restart();
    }
    Timer {
        id: xwaylandDelay
        interval: 750
        onTriggered: if (root.preferredScreen && Quickshell.env("DISPLAY")) {
            if (xwayland.running)
                return;
            // Refreshing a previous warning should never change the user's layout.
            const args = [Paths.bin, "display", "xwayland-primary", root.preferredScreen];
            if (root.xwaylandMismatch)
                args.push("--check");
            xwayland.command = args;
            xwayland.running = true;
        }
    }
    Process {
        id: xwayland
        stdout: StdioCollector {
            onStreamFinished: {
                if (xwayland.command[3] === root.preferredScreen)
                    root.xwaylandMismatch = text.trim() === "mismatch";
            }
        }
        onExited: if (root.preferredScreen && command[3] !== root.preferredScreen) xwaylandDelay.restart()
    }
    function setPrimary(name) {
        if (busy || confirming || !outputs.some(o => o.enabled && o.name === name))
            return;
        preferenceWriter.command = [Paths.bin, "display", "primary", name];
        preferenceWriter.running = true;
    }
    function setIcc(name, profile, option = "icc") {
        const field = {"icc": "iccProfile", "hdr-icc": "hdrIccProfile", "icc-intent": "iccIntent"}[option];
        if (busy || confirming || !outputs.some(o => o.name === name && o[field] !== undefined))
            return;
        preferenceWriter.command = [Paths.bin, "display", option, name, profile];
        preferenceWriter.running = true;
    }
    function setLease(name, on) {
        if (busy || confirming || !Niri.isNiri)
            return;
        preferenceWriter.command = [Paths.bin, "display", "drm-lease", name, on ? "on" : "off"];
        preferenceWriter.running = true;
    }
    function setHdr(name, mode, white) {
        if (busy || confirming) return;
        preferenceWriter.command = [Paths.bin, "display", "hdr", name, mode].concat(white === undefined ? [] : [String(white)]);
        preferenceWriter.running = true;
    }
    function setAppOutput(name) {
        if (busy || confirming || !Niri.isNiri)
            return;
        preferenceWriter.command = [Paths.bin, "display", "app-output", name || "--default"];
        preferenceWriter.running = true;
    }
    Process {
        id: preferenceWriter
        stderr: StdioCollector { id: preferenceErrors }
        onExited: code => {
            if (command[2] === "drm-lease") {
                root.status = code === 0 ? I18n.tr("VR headset preference saved.")
                    : I18n.tr("Could not change DRM leasing. Keep another display enabled and check the compositor configuration.")
                root.refresh();
            } else if (["icc", "icc-intent", "hdr-icc"].includes(command[2])) {
                root.status = code === 0 ? I18n.tr("ICC preference saved.")
                    : command[2] === "hdr-icc" ? I18n.tr("Could not save HDR calibration. Enable HDR and choose a full-range RGB PQ display profile with a cICP tag.")
                    : command[2] === "icc-intent" ? I18n.tr("Could not save the rendering intent. Check compositor support and configuration.")
                    : I18n.tr("Could not save the ICC profile. Check the RGB profile and display configuration.")
                        + (Niri.bridged && preferenceErrors.text.trim() ? " (" + preferenceErrors.text.trim().split("\n").pop().replace(/^flamenco: /, "") + ")" : "");
                root.refresh();
            } else if (command[2] === "hdr") {
                root.status = code === 0 && Niri.bridged ? I18n.tr("HDR preference saved.")
                    : code === 0 ? I18n.tr("HDR preference saved. Restart Biri to refresh color management.")
                    : I18n.tr("Could not save HDR settings. Check the output configuration.");
                root.refresh();
            } else if (command[2] === "app-output") {
                if (code === 0)
                    Settings.data.displays.appOutput = command[3] === "--default" ? "" : command[3];
                root.status = code === 0 ? I18n.tr("New app display saved.")
                    : I18n.tr("Could not save the display for new apps. Check the Niri configuration.");
            } else if (code === 0) {
                Settings.data.displays.primary = command[3];
                root.status = I18n.tr("Primary display saved.");
            } else {
                root.status = I18n.tr("Could not save the primary display. Check the compositor configuration.");
            }
        }
    }

    // Editable layout derived from the current state.
    function specFrom(list) {
        return list.map(o => ({
                    name: o.name,
                    enabled: o.enabled && !o.drmLease,
                    drmLease: o.drmLease,
                    mode: o.current ?? o.modes.find(m => m.preferred) ?? o.modes[0] ?? null,
                    scale: o.scale || 1,
                    transform: o.transform,
                    x: o.x,
                    y: o.y,
                    maxBpc: o.maxBpc,
                    colorMode: o.colorMode,
                    sdrBrightness: o.sdrBrightness,
                    bitDepth: o.bitDepth,
                    vrr: o.vrrEnabled,
                    vrrSupported: o.vrrSupported
                }));
    }

    function apply(spec) {
        applier.command = [Paths.bin, "display", "apply", "--json", JSON.stringify(spec)];
        applier.running = true;
    }

    function save(spec) {
        saver.command = [Paths.bin, "display", "save", "--json", JSON.stringify(spec)];
        saver.running = true;
    }

    // ── apply → confirm → keep / revert ──
    property var pendingSpec: null
    property var revertSpec: null
    property int countdown: 0
    readonly property bool confirming: countdown > 0

    function tryApply(spec) {
        revertSpec = specFrom(outputs);
        // Leave the driver's automatic bit depth alone on unrelated edits.
        pendingSpec = spec.map(o => Object.assign({}, o));
        for (const output of pendingSpec) {
            const old = revertSpec.find(o => o.name === output.name);
            if (old && old.maxBpc === output.maxBpc) {
                delete old.maxBpc;
                delete output.maxBpc;
            } else if (old && old.maxBpc === 0) {
                old.maxBpc = outputs.find(o => o.name === old.name)?.liveBpc;
            }
        }
        apply(pendingSpec);
        countdown = 15;
        tick.restart();
    }

    function keep() {
        tick.stop();
        countdown = 0;
        if (pendingSpec)
            save(pendingSpec);
        pendingSpec = null;
    }

    function revert() {
        tick.stop();
        countdown = 0;
        if (revertSpec)
            apply(revertSpec);
        pendingSpec = null;
        status = I18n.tr("Reverted to the previous display settings");
    }

    Timer {
        id: tick
        interval: 1000
        repeat: true
        onTriggered: {
            root.countdown -= 1;
            if (root.countdown <= 0)
                root.revert();
        }
    }

    // ── never leave every screen off (see `flamenco display fallback`) ──
    readonly property int screenCount: Quickshell.screens.length
    onScreenCountChanged: if (Settings.data.displays.fallback) fallbackDelay.restart()
    Component.onCompleted: if (Settings.data.displays.fallback) fallbackDelay.restart()

    function checkFallback() {
        fallbackDelay.restart();
    }

    // let hotplug settle before deciding
    Timer {
        id: fallbackDelay
        interval: 1500
        onTriggered: if (!fallback.running) fallback.running = true
    }

    Process {
        id: fallback
        command: [Paths.bin, "display", "fallback"]
        stdout: StdioCollector {
            onStreamFinished: {
                if (text.trim()) {
                    root.status = text.trim().split("\n").pop();
                    root.refresh();
                }
            }
        }
    }

    function identify() {
        identifying = true;
        identifyTimer.restart();
    }

    Timer {
        id: identifyTimer
        interval: 2500
        onTriggered: root.identifying = false
    }

    Process {
        id: lister
        command: [Paths.bin, "display", "list", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.outputs = JSON.parse(text);
                } catch (e) {
                    root.status = I18n.tr("Couldn't read displays from niri");
                }
            }
        }
    }

    Process {
        id: applier
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) root.status = text.trim().split("\n").pop()
        }
        onExited: code => {
            root.applied(code === 0);
            root.refresh();
        }
    }

    Process {
        id: saver
        stdout: StdioCollector {
            onStreamFinished: if (text.trim()) root.status = text.trim().split("\n").pop()
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) root.status = text.trim().split("\n").pop()
        }
        onExited: code => root.saved(code === 0)
    }
}
