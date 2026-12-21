pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

Singleton {
    id: root

    property var info: ({})
    readonly property bool available: !!info.version
    readonly property bool profile: !!info.profile
    readonly property var settings: info.settings ?? ({})
    readonly property var pads: settings.pads ?? []
    readonly property string accent: String(Theme.accent)
    property string error: ""
    property string selectedApp: ""
    property string pane: "overview"
    property var pending: ({})
    readonly property bool busy: writer.running || commit.running

    function refresh() {
        if (!reader.running && !Niri.hyprland && Quickshell.env("NIRI_SOCKET"))
            reader.running = true;
    }
    function save(patch) {
        if (!profile) return;
        error = "";
        pending = Object.assign({}, pending, patch);
        commit.restart();
    }
    function edit(group, name, patch) {
        const entries = Object.assign({}, pending[group] ?? settings[group] ?? {});
        if (patch === null) delete entries[name];
        else entries[name] = Object.assign({}, entries[name] ?? {}, patch);
        save({[group]: entries});
    }
    function open(tab, app) {
        pane = tab;
        if (app) selectedApp = app;
        Panels.openSettings("biri");
    }
    function togglePad(name) {
        Niri.action("toggle-workspace-visibility", name, "--focus", "true");
        delayedRead.restart();
    }
    function syncThemeAndOutputs() {
        if (!profile || busy || error) return;
        if (settings.ring === "pulse" && settings.accent !== accent)
            save({accent: accent});
        for (const screen of Quickshell.screens) {
            const spec = settings.outputs?.[screen.name];
            if (spec?.axis === "auto" && spec.portrait !== (screen.height > screen.width))
                edit("outputs", screen.name, {portrait: screen.height > screen.width});
        }
    }

    Component.onCompleted: refresh()
    onAccentChanged: sync.restart()
    onInfoChanged: sync.restart()
    Timer { id: sync; interval: 500; onTriggered: root.syncThemeAndOutputs() }
    Timer { id: delayedRead; interval: 300; onTriggered: root.refresh() }
    Connections {
        target: Niri
        function onFocusedOutputChanged() { if (root.profile) sync.restart(); }
    }
    // Screen rotation can change the logical geometry without changing focus.
    readonly property string geometry: Quickshell.screens.map(s => s.name + s.width + "/" + s.height).join(",")
    onGeometryChanged: sync.restart()

    Process {
        id: reader
        command: [Paths.bin, "biri", "status"]
        stdout: StdioCollector {
            onStreamFinished: {
                if (!text.trim()) return;
                try { root.info = JSON.parse(text); } catch (_) { root.info = {}; }
            }
        }
        stderr: StdioCollector {}
    }
    Timer {
        id: commit
        interval: 150
        onTriggered: {
            if (writer.running || reader.running) { restart(); return; }
            writer.command = [Paths.bin, "biri", "set", JSON.stringify(root.pending)];
            root.pending = {};
            writer.running = true;
        }
    }
    Process {
        id: writer
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) root.error = text.trim()
        }
        onExited: (code, status) => {
            if (code !== 0 && !root.error) root.error = I18n.tr("Biri rejected the profile change.");
            if (code === 0 && JSON.parse(command[3]).outputs) Displays.refresh();
            delayedRead.restart();
        }
    }
}
