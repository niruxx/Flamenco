pragma Singleton

import QtQuick
import qs.Commons
import Quickshell
import Quickshell.Io

// Widgets placed on the login screen (press and hold the background to edit).
// Kept in <cache>/state/widgets.json, shared by everyone who uses this login
// screen. Positions are fractions of the screen, so a layout survives a
// resolution change. `flamenco-greeter widgets lock` turns editing off.
Singleton {
    id: root

    readonly property string cacheDir: Quickshell.env("FLAMENCO_GREETER_CACHE") || ""
    readonly property string bin: Quickshell.env("FLAMENCO_GREETER_BIN") || "flamenco-greeter"
    readonly property bool shared: cacheDir !== "" || helper.text() !== ""
    property bool ready: cacheDir !== ""
    property bool failed: false
    property bool pending: false
    property bool reading: false

    FileView {
        id: helper
        path: "/usr/lib/flamenco-greeter/widgets.py"
        blockLoading: true
        printErrors: false
    }

    // The session has no access to the greeter's private cache. Exchange
    // one layout per request and serialize writes during rapid edits.
    function refresh() {
        if (!shared || cacheDir || transfer.running || pending)
            return;
        ready = false;
        reading = true;
        transfer.running = true;
    }

    Process {
        id: transfer
        command: ["/usr/bin/python", "-I", helper.path]
        stdinEnabled: true
        onStarted: {
            const data = { widgets: adapter.widgets, clockX: adapter.clockX,
                clockY: adapter.clockY, clockStyle: adapter.clockStyle,
                positions: root.positions, showClock: root.showClock, showActions: root.showActions,
                showStatus: root.showStatus, showMedia: root.showMedia };
            write(JSON.stringify(root.reading ? null : data) + "\n");
        }
        stdout: SplitParser {
            onRead: line => {
                if (!root.reading) return;
                const data = JSON.parse(line);
                adapter.positions = data.positions;
                adapter.showClock = data.showClock;
                adapter.showActions = data.showActions;
                adapter.showMedia = data.showMedia;
                adapter.showStatus = data.showStatus;
                adapter.widgets = data.widgets;
                adapter.clockX = data.clockX;
                adapter.clockY = data.clockY;
                adapter.clockStyle = data.clockStyle;
                adapter.locked = data.locked;
                root.ready = true;
            }
        }
        onExited: code => {
            root.failed = code !== 0;
            if (root.failed)
                console.warn("Could not sync login widgets");
            if (root.pending)
                Qt.callLater(root.save);
        }
    }
    readonly property var positions: adapter.positions
    property alias showClock: adapter.showClock
    property alias showActions: adapter.showActions
    property alias showStatus: adapter.showStatus
    property alias showMedia: adapter.showMedia

    function moveBlock(name, x, y) {
        adapter.positions = Object.assign({}, positions, { [name]: { x, y } });
        save();
    }

    function resetPositions() {
        adapter.positions = {};
        moveClock(0.5, -1);
    }

    readonly property var widgets: adapter.widgets
    readonly property bool locked: adapter.locked

    readonly property string clockStyle: adapter.clockStyle
    readonly property real clockX: adapter.clockX
    readonly property real clockY: adapter.clockY

    function styleClock(style) {
        adapter.clockStyle = style;
        save();
    }

    function moveClock(x, y) {
        adapter.clockX = Math.max(0, Math.min(1, x));
        adapter.clockY = y === -1 ? -1 : Math.max(0, Math.min(1, y));
        save();
    }

    readonly property var sizes: [I18n.tr("Standard"), I18n.tr("Large"), I18n.tr("Extra large")]
    readonly property var factors: [1, 1.3, 1.6]
    property var metrics: ({})

    // single: only one on screen at a time (they show the same thing)
    readonly property var catalog: [
        { type: "clock", name: I18n.tr("Clock"), icon: "schedule", single: true },
        { type: "calendar", name: I18n.tr("Calendar"), icon: "calendar_month", single: true },
        { type: "weather", name: I18n.tr("Weather"), icon: "partly_cloudy_day", single: true },
        { type: "battery", name: I18n.tr("Battery"), icon: "battery_full", single: true },
        { type: "system", name: I18n.tr("System"), icon: "computer", single: true },
        { type: "resources", name: I18n.tr("Resources"), icon: "memory", single: true },
        { type: "network", name: I18n.tr("Network"), icon: "swap_vert", single: true },
        { type: "storage", name: I18n.tr("Storage"), icon: "hard_drive", single: true },
        { type: "note", name: I18n.tr("Note"), icon: "sticky_note_2", single: false }
    ]

    function info(type) {
        return catalog.find(c => c.type === type) ?? null;
    }

    function has(type) {
        return widgets.some(w => w.type === type);
    }

    // spots tried in order for a new widget: the sides, clear of the clock and login card
    readonly property var slots: [[0.84, 0.32], [0.16, 0.46], [0.16, 0.68], [0.84, 0.68], [0.16, 0.5], [0.84, 0.5], [0.5, 0.86]]

    function add(type, config) {
        if (!info(type) || widgets.length >= 64) return;
        const candidates = type === "resources" ? [[0.16, 0.54], [0.84, 0.45], ...slots]
            : ["network", "storage"].includes(type) ? [[0.84, 0.32], [0.84, 0.56], ...slots] : slots;
        const free = candidates.find(s => !widgets.some(w => Math.hypot(w.x - s[0], w.y - s[1]) < 0.12)) ?? [0.5, 0.5];
        const w = {
            id: Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36),
            type: type,
            x: free[0],
            y: free[1],
            config: config ?? {}
        };
        adapter.widgets = widgets.concat([w]);
        save();
        return w.id;
    }

    function remove(id) {
        adapter.widgets = widgets.filter(w => w.id !== id);
        save();
    }

    function move(id, x, y) {
        update(id, w => Object.assign({}, w, { x: Math.max(0, Math.min(1, x)), y: Math.max(0, Math.min(1, y)) }));
    }

    function configure(id, key, value) {
        update(id, w => Object.assign({}, w, { config: Object.assign({}, w.config, { [key]: value }) }));
    }

    function update(id, fn) {
        adapter.widgets = widgets.map(w => w.id === id ? fn(w) : w);
        save();
    }

    function save() {
        if (cacheDir) {
            file.writeAdapter();
            return;
        }
        if (!ready || locked) return;
        pending = transfer.running;
        if (!pending) {
            reading = false;
            transfer.running = true;
        }
    }

    FileView {
        id: file
        path: root.cacheDir ? root.cacheDir + "/state/widgets.json" : ""
        blockLoading: true
        atomicWrites: true
        printErrors: false

        JsonAdapter {
            id: adapter
            property var widgets: []
            property var positions: ({})
            property bool showClock: true
            property bool showActions: true
            property bool showStatus: true
            property bool showMedia: true
            property bool locked: false
            property string clockStyle: I18n.tr("Google Sans")
            property real clockX: 0.5
            property real clockY: -1  // center above login until moved
        }
    }
}
