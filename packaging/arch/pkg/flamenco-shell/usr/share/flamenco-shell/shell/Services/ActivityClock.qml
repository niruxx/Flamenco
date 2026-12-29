pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Anchor the clock to real time so panel animations, sleep and shell reloads
// don't lose ticks. Only control actions and completion change the saved state.
Singleton {
    id: root
    property real now: Date.now()
    readonly property var state: saved.clock ?? ({})
    readonly property bool active: !!state.kind
    readonly property bool countdown: state.kind === "timer"
    readonly property bool running: active && state.started > 0
    readonly property bool finished: !!state.finished
    readonly property string label: state.label || (countdown ? I18n.tr("Timer") : I18n.tr("Stopwatch"))
    readonly property real elapsed: (state.elapsed || 0) + (running ? Math.max(0, now - state.started) : 0)
    readonly property int seconds: countdown ? Math.max(0, Math.ceil((state.duration - elapsed) / 1000)) : Math.floor(elapsed / 1000)
    readonly property real progress: countdown ? Math.min(1, elapsed / state.duration) : 0
    readonly property string display: format(seconds)

    function format(value) {
        const two = n => String(n).padStart(2, "0");
        const minutes = Math.floor(value / 60);
        return (minutes >= 60 ? Math.floor(minutes / 60) + ":" + two(minutes % 60) : minutes) + ":" + two(value % 60);
    }
    function parseDuration(text) {
        const m = /^(\d{1,4})(?::([0-5]\d))?$/.exec(text.trim());
        return m ? Number(m[1]) * 60 + Number(m[2] || 0) : 0;
    }
    function start(seconds, label) {
        if (active || !Number.isFinite(seconds) || seconds < 0) return;
        now = Date.now();
        saved.clock = {kind: seconds ? "timer" : "stopwatch", duration: seconds * 1000,
            label: label.trim(), elapsed: 0, started: now};
    }
    function toggle() {
        tick();
        if (!active || finished) return;
        saved.clock = Object.assign({}, state, {elapsed, started: running ? 0 : now});
    }
    // seconds: more time, or (negative) less, down to one second left
    function extend(seconds = 60) {
        if (!countdown) return;
        now = Date.now();
        saved.clock = Object.assign({}, state, {duration: Math.max(elapsed + 1000, state.duration + seconds * 1000),
            started: finished ? now : state.started, finished: false});
    }
    function cancel() {
        saved.clock = {};
    }
    function tick() {
        now = Date.now();
        if (running && countdown && elapsed >= state.duration) {
            saved.clock = Object.assign({}, state, {started: 0, elapsed: state.duration, finished: true});
            Quickshell.execDetached(["notify-send", "-a", "Flamenco", "-i", "alarm-symbolic", "--",
                I18n.tr("Time’s up"), label]);
        }
    }

    Timer {
        interval: 250
        repeat: true
        running: root.running
        onTriggered: root.tick()
    }
    Timer { id: saveDelay; interval: 80; onTriggered: file.writeAdapter() }
    FileView {
        id: file
        path: Paths.runDir + "/flamenco-activity-clock.json"
        printErrors: false
        onLoaded: root.tick()
        onAdapterUpdated: saveDelay.restart()
        JsonAdapter {
            id: saved
            property var clock: ({})
        }
    }
}
