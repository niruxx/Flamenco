pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Live compositor state. On niri: `niri msg --json event-stream`. On Hyprland:
// its event socket + `hyprctl -j`. On the others (Umbriel, Sway, Scroll, Mango, labwc):
// `flamenco wm events`. All of them end up in niri's model, so the rest of the shell doesn't
// care which compositor it runs on.
Singleton {
    id: root

    // decided the same way as compositor() in bin/flamenco
    readonly property string compositor: {
        const vars = { hyprland: "HYPRLAND_INSTANCE_SIGNATURE", niri: "NIRI_SOCKET", umbriel: "UMBRIEL_SOCKET",
            mango: "MANGO_INSTANCE_SIGNATURE", scroll: "SCROLLSOCK", sway: "SWAYSOCK", labwc: "LABWC_PID" };
        const named = String(Quickshell.env("XDG_CURRENT_DESKTOP") || "").toLowerCase().split(":").filter(d => d in vars);
        const running = Object.keys(vars).filter(c => !!Quickshell.env(vars[c]));
        return named.find(c => running.includes(c)) ?? running.concat(named)[0] ?? "niri";
    }
    readonly property string label: ({ hyprland: "Hyprland", umbriel: "Umbriel", mango: "Mango", scroll: "Scroll", sway: "Sway", labwc: "labwc" })[compositor] ?? "niri"
    readonly property bool isNiri: compositor === "niri"
    readonly property bool hyprland: compositor === "hyprland"
    readonly property bool bridged: !isNiri && !hyprland        // through `flamenco wm`
    // what the compositor can do, for the pages and menus that depend on it
    readonly property bool hasOverview: compositor !== "sway" && compositor !== "labwc"
    readonly property bool hasColumns: isNiri || ["umbriel", "mango", "scroll"].includes(compositor)
    // labwc lets other programs focus, close and maximize windows, but not move or resize them
    readonly property bool canPlace: compositor !== "labwc"
    readonly property bool ownCorners: isNiri || compositor === "umbriel"

    property var workspaces: []          // sorted by output, then idx
    property var windows: []
    property var focusedWindowId: null
    property bool overviewOpen: false
    property var layouts: []
    property int layoutIndex: 0

    readonly property var focusedWindow: windows.find(w => w.id === focusedWindowId) ?? null
    // The window you're working in. When the shell's own panels (quick settings,
    // the launcher…) take keyboard focus, niri reports no focused window; this
    // keeps the last one as long as its workspace is still the focused one, so
    // the bar doesn't drop it. On an empty workspace it's null.
    property var lastFocusedId: null
    onFocusedWindowIdChanged: {
        if (focusedWindowId === null)
            return;
        lastFocusedId = focusedWindowId;
        mruIds = [focusedWindowId].concat(mruIds.filter(id => id !== focusedWindowId)).slice(0, 200);
    }
    // windows, most recently focused first (the app switcher's order)
    property var mruIds: []
    readonly property var mru: {
        const remaining = new Map(windows.map(w => [w.id, w]));
        const ordered = [];
        for (const id of mruIds) {
            if (remaining.has(id)) {
                ordered.push(remaining.get(id));
                remaining.delete(id);
            }
        }
        return ordered.concat(Array.from(remaining.values()));
    }
    readonly property var activeWindow: {
        if (focusedWindow)
            return focusedWindow;
        const last = windows.find(w => w.id === lastFocusedId);
        return last && workspaces.some(ws => ws.id === last.workspace_id && ws.is_focused) ? last : null;
    }
    readonly property var activeWindowId: activeWindow?.id ?? null
    readonly property string focusedOutput: workspaces.find(w => w.is_focused)?.output ?? ""
    readonly property string currentLayout: layouts[layoutIndex] ?? ""

    function workspacesOn(output) {
        return workspaces.filter(w => w.output === output);
    }

    function windowsOn(workspaceId) {
        return windows.filter(w => w.workspace_id === workspaceId);
    }

    function action(...args) {
        if (bridged) {
            const line = args.map(String);
            if (bridge.running)
                bridge.write(JSON.stringify(line) + "\n");
            else
                Quickshell.execDetached([Paths.bin, "wm", "action", ...line]);
            return;
        }
        if (!hyprland) {
            Quickshell.execDetached(["niri", "msg", "action", ...args]);
            return;
        }
        // Hyprland: the CLI translates niri action names, in whichever syntax
        // this Hyprland accepts (Lua `hl.dsp.*` or the classic dispatchers)
        Quickshell.execDetached([Paths.bin, "hypr-dispatch", ...args.map(String)]);
    }

    function focusWorkspace(ws) {
        if (bridged)
            action("focus-workspace", "--workspace-id", String(ws.id), "--output", ws.output, String(ws.idx));
        else if (hyprland)
            action("focus-workspace", String(ws.id));
        else if (ws.output && ws.output !== focusedOutput)
            Quickshell.execDetached(["sh", "-c", 'niri msg action focus-monitor "$1" && niri msg action focus-workspace "$2"', "sh", ws.output, String(ws.idx)]);
        else
            action("focus-workspace", String(ws.idx));
    }

    function focusWindow(id) {
        action("focus-window", "--id", String(id));
    }

    function closeWindow(id) {
        action("close-window", "--id", String(id));
    }

    // ── window menu actions (bar window title) ──
    function moveWindowToWorkspace(win, ws) {
        if (bridged) {
            action("move-window-to-workspace", "--window-id", String(win.id), "--workspace-id", String(ws.id), "--output", ws.output, String(ws.idx));
            return;
        }
        if (hyprland) {
            action("move-window-to-workspace", "--window-id", String(win.id), String(ws.id));
            return;
        }
        // niri resolves a workspace index on the focused monitor, a name anywhere.
        // For another monitor's unnamed workspace, take the window there first.
        if (ws.name || ws.output === focusedOutput)
            action("move-window-to-workspace", "--window-id", String(win.id), "--focus", "false", ws.name || String(ws.idx));
        else
            Quickshell.execDetached(["sh", "-c", 'niri msg action focus-window --id "$1" && niri msg action move-window-to-monitor "$2" && niri msg action move-window-to-workspace --focus false "$3"', "sh", String(win.id), ws.output, String(ws.idx)]);
    }

    function moveWindowToMonitor(win, output) {
        if (hyprland) {
            const ws = workspaces.find(w => w.output === output && w.is_active);
            if (ws)
                moveWindowToWorkspace(win, ws);
            return;
        }
        action("move-window-to-monitor", "--id", String(win.id), output);
    }

    function toggleFloating(win) {
        action("toggle-window-floating", "--id", String(win.id));
    }

    function toggleFullscreen(win) {
        action("fullscreen-window", "--id", String(win.id));
    }

    // SIGKILL the app's process: for windows that don't answer a normal close
    function forceQuit(win) {
        if (win?.pid > 0)
            Quickshell.execDetached(["kill", "-KILL", String(win.pid)]);
    }

    function sortWorkspaces(list) {
        return list.slice().sort((a, b) => a.output === b.output ? a.idx - b.idx : String(a.output).localeCompare(String(b.output)));
    }

    function handle(line) {
        let ev;
        try {
            ev = JSON.parse(line);
        } catch (e) {
            return;
        }

        if (ev.WorkspacesChanged) {
            // Biri includes hidden scratchpads in the event stream, unlike msg workspaces.
            workspaces = sortWorkspaces(ev.WorkspacesChanged.workspaces.filter(w => !w.is_hidden));
        } else if (ev.WorkspaceActivated) {
            const { id, focused } = ev.WorkspaceActivated;
            const target = workspaces.find(w => w.id === id);
            if (!target)
                return;
            workspaces = workspaces.map(w => {
                const n = Object.assign({}, w);
                if (w.output === target.output)
                    n.is_active = w.id === id;
                if (focused)
                    n.is_focused = w.id === id;
                return n;
            });
        } else if (ev.WorkspaceActiveWindowChanged) {
            const { workspace_id, active_window_id } = ev.WorkspaceActiveWindowChanged;
            workspaces = workspaces.map(w => w.id === workspace_id ? Object.assign({}, w, { active_window_id }) : w);
        } else if (ev.WindowsChanged) {
            windows = ev.WindowsChanged.windows;
            focusedWindowId = windows.find(w => w.is_focused)?.id ?? null;
        } else if (ev.WindowOpenedOrChanged) {
            const win = ev.WindowOpenedOrChanged.window;
            const i = windows.findIndex(w => w.id === win.id);
            const copy = windows.slice();
            if (i >= 0)
                copy[i] = win;
            else
                copy.push(win);
            windows = copy;
            if (win.is_focused)
                focusedWindowId = win.id;
        } else if (ev.WindowLayoutsChanged) {
            // sizes and places (niri 25.05+), e.g. for the resize panel
            const lay = {};
            for (const c of ev.WindowLayoutsChanged.changes ?? [])
                lay[c[0]] = c[1];
            if (Object.keys(lay).length)
                windows = windows.map(w => lay[w.id] ? Object.assign({}, w, { layout: lay[w.id] }) : w);
        } else if (ev.WindowClosed) {
            windows = windows.filter(w => w.id !== ev.WindowClosed.id);
        } else if (ev.WindowFocusChanged) {
            focusedWindowId = ev.WindowFocusChanged.id ?? null;
        } else if (ev.KeyboardLayoutsChanged) {
            layouts = ev.KeyboardLayoutsChanged.keyboard_layouts.names;
            layoutIndex = ev.KeyboardLayoutsChanged.keyboard_layouts.current_idx;
        } else if (ev.KeyboardLayoutSwitched) {
            layoutIndex = ev.KeyboardLayoutSwitched.idx;
        } else if (ev.OverviewOpenedOrClosed) {
            overviewOpen = ev.OverviewOpenedOrClosed.is_open;
        }
    }

    // ── Umbriel, Sway, Scroll, Mango, labwc ──
    // One long-lived process: state comes out of it as JSON lines, actions go in.
    function patch(line) {
        let d;
        try {
            d = JSON.parse(line);
        } catch (e) {
            return;
        }
        if (d.workspaces)
            workspaces = sortWorkspaces(d.workspaces);
        if (d.windows) {
            windows = d.windows;
            focusedWindowId = windows.find(w => w.is_focused)?.id ?? null;
        }
        if (d.layouts)
            layouts = d.layouts;
        if (d.layoutIndex !== undefined)
            layoutIndex = d.layoutIndex;
        if (d.overviewOpen !== undefined)
            overviewOpen = d.overviewOpen;
        if (d.outputsAsleep !== undefined)
            outputsAsleep = d.outputsAsleep;
    }

    Process {
        id: bridge
        running: root.bridged
        stdinEnabled: true
        command: [Paths.bin, "wm", "events", "--stdin"]
        stdout: SplitParser {
            onRead: line => root.patch(line)
        }
        stderr: SplitParser {
            onRead: line => console.warn(line)
        }
        onExited: if (root.bridged) bridgeRetry.start()
    }

    Timer {
        id: bridgeRetry
        interval: 3000
        onTriggered: bridge.running = true
    }

    // ── Hyprland ──
    property bool outputsAsleep: false
    property var beforeBlank: null
    property int snapshotRetries: 0

    function rememberWorkspace() {
        if (!hyprland)
            return;
        recovery.stop();
        const ws = workspaces.find(w => w.is_focused);
        beforeBlank = ws && windowsOn(ws.id).length ? ws : null;
    }

    function refreshOutputs(waking = false) {
        // niri pushes complete workspace/window changes over its event stream.
        if (!hyprland)
            return;
        if (waking && beforeBlank)
            recovery.restart();
        snapshotRetries = 4;
        hyprRefresh.restart();
    }

    // If reconnecting outputs put us on an empty desktop, return to the
    // previously occupied workspace once. Never create or move a workspace.
    Timer {
        id: recovery
        interval: 4000
        onTriggered: root.beforeBlank = null
    }

    function restoreWorkspace() {
        if (!recovery.running || !beforeBlank || outputsAsleep)
            return;
        const previous = workspaces.find(w => w.id === beforeBlank.id);
        const current = workspaces.find(w => w.is_focused);
        if (!previous || !current || !workspacesOn(beforeBlank.output).length || !windows.length)
            return;
        if (!previous.is_active && windowsOn(previous.id).length
                && !workspaces.some(w => w.is_active && windowsOn(w.id).length))
            focusWorkspace(previous);
        recovery.stop();
        beforeBlank = null;
    }

    function hyprApply(text) {
        let d;
        try {
            d = JSON.parse(text);
        } catch (e) {
            return false;
        }
        // These three IPC replies can straddle a monitor unplug/replug.
        // Keep the last good model until the replies describe the same outputs.
        if (!Array.isArray(d?.mon) || !Array.isArray(d.ws) || !Array.isArray(d.cl))
            return false;
        // A mirrored output has no independent active workspace.
        const monitors = d.mon.filter(m => m.name !== "FALLBACK" && (!m.mirrorOf || m.mirrorOf === "none"));
        outputsAsleep = !monitors.length || monitors.some(m => m.dpmsStatus === false);
        if (!monitors.length || !d.ws.length || monitors.every(m => m.dpmsStatus === false)
                || monitors.some(m => !d.ws.some(w => w.id === m.activeWorkspace?.id && w.monitor === m.name))
                || (!d.cl.length && d.ws.some(w => w.windows > 0)))
            return false;
        const active = {};
        let focusedMon = "";
        for (const m of monitors) {
            active[m.name] = m.activeWorkspace?.id;
            if (m.focused)
                focusedMon = m.name;
        }
        workspaces = sortWorkspaces((d.ws ?? []).filter(w => w.id > 0).map(w => ({
                        id: w.id,
                        idx: w.id,
                        name: /^\d+$/.test(String(w.name)) ? "" : w.name,
                        output: w.monitor,
                        is_active: active[w.monitor] === w.id,
                        is_focused: active[w.monitor] === w.id && w.monitor === focusedMon
                    })));
        windows = (d.cl ?? []).filter(c => c.mapped !== false).map(c => ({
                    id: c.address,
                    app_id: c.class || c.initialClass || "",
                    title: c.title || "",
                    workspace_id: c.workspace?.id,
                    pid: c.pid ?? 0,
                    is_floating: !!c.floating,
                    is_focused: c.focusHistoryID === 0
                }));
        focusedWindowId = windows.find(w => w.is_focused)?.id ?? null;
        restoreWorkspace();
        return true;
    }

    function hyprApplyDevices(text) {
        let keyboards;
        try {
            keyboards = JSON.parse(text).keyboards ?? [];
        } catch (e) {
            return;
        }
        const kb = keyboards.find(k => k.main) ?? keyboards[0];
        if (kb) {
            const codes = String(kb.layout || "").split(",").filter(x => x);
            layouts = codes.length > 1 ? codes.map((c, i) => i === (kb.active_layout_index ?? 0) ? kb.active_keymap : c) : [kb.active_keymap];
            layoutIndex = Math.max(0, kb.active_layout_index ?? 0);
        }
    }

    Process {
        id: hyprQuery
        command: ["sh", "-c", "printf '{\"ws\":%s,\"cl\":%s,\"mon\":%s}' \"$(hyprctl -j workspaces)\" \"$(hyprctl -j clients)\" \"$(hyprctl -j monitors)\""]
        stdout: StdioCollector {
            onStreamFinished: {
                if (root.hyprApply(text)) {
                    root.snapshotRetries = 0;
                    snapshotRetry.stop();
                } else if (root.snapshotRetries > 0) {
                    root.snapshotRetries--;
                    snapshotRetry.restart();
                }
            }
        }
    }

    Timer {
        id: snapshotRetry
        interval: 400
        onTriggered: hyprRefresh.restart()
    }

    Timer {
        id: hyprRefresh
        interval: 60
        onTriggered: if (!hyprQuery.running) hyprQuery.running = true; else restart()
    }

    // Keyboard lists are independent of window focus, titles and workspace changes.
    Process {
        id: hyprDevices
        command: ["hyprctl", "-j", "devices"]
        stdout: StdioCollector {
            onStreamFinished: root.hyprApplyDevices(text)
        }
    }
    Timer {
        id: hyprDeviceRefresh
        interval: 60
        onTriggered: if (!hyprDevices.running) hyprDevices.running = true; else restart()
    }

    function hyprEvent(line) {
        const event = line.split(">>", 1)[0];
        if (event.startsWith("monitoradded") || event.startsWith("monitorremoved"))
            snapshotRetries = 4;
        if (["activelayout", "configreloaded", "deviceadded", "deviceremoved"].includes(event))
            hyprDeviceRefresh.restart();
        if (["activelayout", "submap", "openlayer", "closelayer", "screencast", "bell", "urgent"].includes(event))
            return;
        hyprRefresh.restart();
    }

    Socket {
        id: hyprEvents
        path: (Quickshell.env("XDG_RUNTIME_DIR") || "") + "/hypr/" + (Quickshell.env("HYPRLAND_INSTANCE_SIGNATURE") || "") + "/.socket2.sock"
        connected: root.hyprland
        parser: SplitParser {
            onRead: data => root.hyprEvent(data)
        }
        onConnectedChanged: {
            if (connected) {
                root.refreshOutputs();
                hyprDeviceRefresh.restart();
            } else if (root.hyprland) {
                hyprReconnect.start();
            }
        }
    }

    Timer {
        id: hyprReconnect
        interval: 3000
        onTriggered: hyprEvents.connected = true
    }

    Component.onCompleted: if (hyprland) {
        hyprRefresh.start();
        hyprDeviceRefresh.start();
    }

    // ── niri ──
    Process {
        id: events
        running: root.isNiri
        command: ["niri", "msg", "--json", "event-stream"]
        stdout: SplitParser {
            onRead: line => root.handle(line)
        }
        onExited: if (root.isNiri) retry.start()
    }

    Timer {
        id: retry
        interval: 3000
        onTriggered: events.running = true
    }
}
