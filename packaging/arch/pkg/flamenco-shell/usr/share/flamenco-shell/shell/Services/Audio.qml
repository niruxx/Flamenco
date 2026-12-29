pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Pipewire
import qs.Commons

Singleton {
    id: root

    readonly property PwNode sink: Pipewire.defaultAudioSink
    readonly property PwNode source: Pipewire.defaultAudioSource
    readonly property real volume: sink?.audio?.volume ?? 0
    readonly property bool muted: sink?.audio?.muted ?? false
    readonly property real micVolume: source?.audio?.volume ?? 0
    readonly property bool micMuted: source?.audio?.muted ?? false

    readonly property var sinks: Pipewire.nodes.values.filter(n => n.isSink && !n.isStream && n.audio)
    readonly property var sources: Pipewire.nodes.values.filter(n => !n.isSink && !n.isStream && n.audio)
    // PipeWire categorizes a playback stream by the sink it feeds.
    // Capture streams read a source, so their isSink flag is false.
    readonly property var streams: Pipewire.nodes.values.filter(n => n.isStream && n.isSink && n.audio)

    // Apps recording audio: capture streams, minus ones that only listen to an
    // output's monitor (volume meters, visualizers like cava) and the shell itself.
    readonly property var captures: Pipewire.nodes.values.filter(n => n.isStream && !n.isSink && n.audio)
    // Not "recording you" either: effects and filters that sit on the mic all the time
    // (EasyEffects, echo cancelling, noise suppression), volume meters (pavucontrol's
    // "Peak detect", Plasma's applet…), and streams an app holds open but has paused
    // (corked: a call app between calls, a browser tab that asked once)
    readonly property var candidates: captures.filter(n => {
        const p = n.properties ?? {};
        if (p["stream.monitor"] === "true" || p["stream.capture.sink"] === "true" || p["node.passive"] === "true")
            return false;
        const who = [p["application.name"], p["application.id"], p["application.process.binary"], p["node.name"]].join(" ");
        if (/quickshell|easyeffects|pavucontrol|pwvucontrol|plasma-pa|kmix|helvum|qpwgraph|echo-cancel|noise|filter-chain|effect_input/i.test(who))
            return false;
        return !/peak detect|level ?meter/i.test(p["media.name"] ?? "");
    })
    property var corked: []                  // node ids of paused capture streams (pactl)
    readonly property var recorders: candidates.filter(n => !corked.includes(String(n.id)) && !corked.includes(String((n.properties ?? {})["object.serial"] ?? "")))
    readonly property bool micInUse: recorders.length > 0
    readonly property string micUsers: [...new Set(recorders.map(n => streamName(n)))].join(", ")

    function streamName(n) {
        const p = n?.properties ?? {};
        if (/quickshell/i.test(p["application.name"] ?? "") || /quickshell/i.test(p["application.process.binary"] ?? ""))
            return I18n.tr("Flamenco sounds");
        if (/^webrtc voiceengine$/i.test(p["application.name"] || "") && p["application.process.binary"])
            return p["application.process.binary"];
        return p["application.name"] || p["media.name"] || n?.description || n?.name || I18n.tr("App");
    }
    // what a stream is playing ("Song – Artist", a tab's title), when it says more than the app's name
    function streamTitle(n) {
        const p = n?.properties ?? {};
        const t = p["media.name"] ?? "";
        const app = streamName(n);
        return t && t !== app && !/^(playback|audio stream|output|record|capture)$/i.test(t) ? t : "";
    }
    function streamIcon(n) {
        const p = n?.properties ?? {};
        return p["application.icon-name"] || p["application.process.binary"] || "";
    }

    // ── the mixer ──
    // Apps' streams, one entry per app (a browser's tabs together): {key, name, icon, nodes}
    function groupsOf(nodes) {
        const out = [];
        for (const n of nodes) {
            const p = n.properties ?? {};
            const key = p["application.process.binary"] || p["application.name"] || n.name || String(n.id);
            let g = out.find(x => x.key === key);
            if (!g) {
                g = { key: key, name: streamName(n), icon: streamIcon(n) || streamName(n).toLowerCase(), nodes: [] };
                out.push(g);
            }
            g.nodes.push(n);
        }
        return out.sort((a, b) => a.name.localeCompare(b.name));
    }
    readonly property var streamGroups: groupsOf(streams)
    readonly property var recorderGroups: groupsOf(recorders)
    readonly property real maxAppVolume: Settings.data.sound.mixerBoost ? 1.5 : 1

    function streamVolume(n) {
        return n?.audio?.volume ?? 0;
    }
    function setStreamVolume(n, v) {
        if (!n?.audio)
            return;
        n.audio.muted = false;
        n.audio.volume = Math.max(0, Math.min(maxAppVolume, v));
    }
    function toggleStreamMute(n) {
        if (n?.audio)
            n.audio.muted = !n.audio.muted;
    }
    // an app's volume is its loudest stream's; setting it sets them all
    function groupVolume(g) {
        return Math.max(0, ...g.nodes.map(n => streamVolume(n)));
    }
    function groupMuted(g) {
        return g.nodes.length > 0 && g.nodes.every(n => n.audio?.muted);
    }
    function setGroupVolume(g, v) {
        for (const n of g.nodes)
            setStreamVolume(n, v);
    }
    function toggleGroupMute(g) {
        const m = !groupMuted(g);
        for (const n of g.nodes)
            if (n.audio)
                n.audio.muted = m;
    }
    // send an app's streams to another output (or, for a recording app, take them from another input).
    // pipewire-pulse's indices are object serials; without it, WirePlumber's target metadata.
    function moveGroup(g, device) {
        const target = device?.properties?.["object.serial"] ?? "";
        for (const n of g.nodes) {
            const serial = n.properties?.["object.serial"] ?? "";
            const pulse = n.isSink ? "move-source-output" : "move-sink-input";
            Quickshell.execDetached(["sh", "-c", 'pactl "$1" "$2" "$3" 2>/dev/null || pw-metadata "$4" target.object "$5"', "sh", pulse, String(serial), device.name, String(n.id), String(target || device.name)]);
        }
    }

    readonly property string icon: muted || volume <= 0 ? "volume_off" : volume < 0.34 ? "volume_mute" : volume < 0.67 ? "volume_down" : "volume_up"

    function nodeName(n) {
        return n?.description || n?.nickname || n?.name || I18n.tr("Unknown");
    }

    function setVolume(v) {
        if (!sink?.audio)
            return;
        sink.audio.muted = false;
        sink.audio.volume = Math.max(0, Math.min(1.5, v));
        Sounds.volumeChanged();
    }

    function step(delta) {
        setVolume(volume + delta);
    }

    function toggleMute() {
        if (sink?.audio)
            sink.audio.muted = !sink.audio.muted;
    }

    function setMicVolume(v) {
        if (!source?.audio)
            return;
        source.audio.muted = false;
        source.audio.volume = Math.max(0, Math.min(1.5, v));
    }

    function toggleMicMute() {
        if (source?.audio)
            source.audio.muted = !source.audio.muted;
    }

    function setDefaultSink(n) {
        Pipewire.preferredDefaultAudioSink = n;
    }

    function setDefaultSource(n) {
        Pipewire.preferredDefaultAudioSource = n;
    }

    PwObjectTracker {
        objects: [root.sink, root.source]
    }
    // bind app streams too, so their volume can be read and changed
    PwObjectTracker {
        objects: root.streams
    }
    // and capture streams, so their properties (who's recording) can be read
    PwObjectTracker {
        objects: root.captures
    }

    // ── paused capture streams: PipeWire nodes don't say, pulse's source-outputs do ──
    // (checked only while something has a capture stream open)
    Timer {
        interval: 3000
        repeat: true
        triggeredOnStart: true
        running: root.candidates.length > 0
        onRunningChanged: if (!running) root.corked = []
        onTriggered: if (!corkedProc.running) corkedProc.running = true
    }
    Process {
        id: corkedProc
        command: ["pactl", "-f", "json", "list", "source-outputs"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const ids = [];
                    for (const o of JSON.parse(text)) {
                        const p = o.properties ?? {};
                        if (o.corked)
                            ids.push(String(p["object.id"] ?? ""), String(p["object.serial"] ?? o.index ?? ""));
                    }
                    const next = ids.filter(x => x !== "");
                    if (JSON.stringify(next) !== JSON.stringify(root.corked))
                        root.corked = next;
                } catch (e) {}
            }
        }
    }
}
