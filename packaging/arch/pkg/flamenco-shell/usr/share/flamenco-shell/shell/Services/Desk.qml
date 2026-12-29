pragma Singleton

import QtQuick
import Quickshell
import qs.Commons

// Desktop widgets: what can be added, and the ones placed on each screen
// (Settings.data.desktop.widgets). Arranged in the editor that quick settings
// opens (Panels.editWidgets), drawn by Modules/Desktop.
Singleton {
    id: root

    readonly property var cfg: Settings.data.desktop
    readonly property var catalog: [
        { type: "clock", name: I18n.tr("Clock"), icon: "schedule", about: I18n.tr("The time and date, large") },
        { type: "weather", name: I18n.tr("Weather"), icon: "partly_cloudy_day", about: I18n.tr("Now, and the next few days") },
        { type: "system", name: I18n.tr("System"), icon: "monitoring", about: I18n.tr("Processor, memory and temperature") },
        { type: "media", name: I18n.tr("Now playing"), icon: "music_note", about: I18n.tr("Cover art and controls") },
        { type: "calendar", name: I18n.tr("Calendar"), icon: "calendar_month", about: I18n.tr("This month at a glance") },
        { type: "note", name: I18n.tr("Note"), icon: "sticky_note_2", about: I18n.tr("Type a note right on the desktop") },
        { type: "events", name: I18n.tr("Up next"), icon: "event_upcoming", about: I18n.tr("Coming events from your calendars") },
        { type: "greeting", name: I18n.tr("Greeting"), icon: "waving_hand", about: I18n.tr("Good morning, with your name and the day") },
        { type: "photo", name: I18n.tr("Photo frame"), icon: "photo", about: I18n.tr("A picture, or a slideshow of your wallpapers") },
        { type: "battery", name: I18n.tr("Battery"), icon: "battery_full", about: I18n.tr("Charge, time left and the power profile") },
        { type: "network", name: I18n.tr("Network"), icon: "network_check", about: I18n.tr("Speeds now and the last minutes") },
        { type: "apps", name: I18n.tr("App shortcuts"), icon: "apps", about: I18n.tr("Your pinned apps, a click away") },
        { type: "visualizer", name: I18n.tr("Visualizer"), icon: "graphic_eq", about: I18n.tr("Bars dancing to what's playing") },
        { type: "digital", name: I18n.tr("Digital clock"), icon: "timer_10", about: I18n.tr("The time with its seconds, compact") },
        { type: "now", name: I18n.tr("Weather now"), icon: "thermostat", about: I18n.tr("Only the weather right now") },
        { type: "graph", name: I18n.tr("System graph"), icon: "show_chart", about: I18n.tr("Processor load and temperature over time") },
        { type: "player", name: I18n.tr("Compact player"), icon: "album", about: I18n.tr("What's playing, small") },
        { type: "timer", name: I18n.tr("Timer"), icon: "timer", about: I18n.tr("A countdown to start, pause and extend") }
    ]

    function info(type) {
        return catalog.find(c => c.type === type) ?? { type, name: type, icon: "widgets", about: "" };
    }

    // the widgets on a screen; ones saved for a screen that isn't connected show on the first
    function on(screen) {
        const names = Quickshell.screens.map(s => s.name);
        const first = names[0] ?? "";
        return (cfg.widgets || []).filter(w => w.screen === screen || (!names.includes(w.screen) && screen === first));
    }

    // a stored 0–1 share of the screen → pixels, kept on screen and at least the shell's
    // edge distance (Theme.edge, the windows' gap) from its sides, like panels and the bar
    function px(share, total, size) {
        const m = Math.min(Theme.edge, Math.max(0, (total - size) / 2));
        return Math.max(m, Math.min(total - size - m, (Number(share) || 0) * total));
    }

    // where a dropped widget settles: on a grid of that same distance, and centered
    // when it's dropped close to the middle, so widgets line up with each other
    function snap(v, total, size) {
        const m = Math.min(Theme.edge, Math.max(0, (total - size) / 2));
        const step = Math.max(4, Theme.edge);
        const mid = (total - size) / 2;
        if (Math.abs(v - mid) < step * 1.5)
            return mid;
        const p = Math.round((v - m) / step) * step + m;
        return Math.max(m, Math.min(total - size - m, p));
    }

    function add(type, screen, x, y) {
        const id = Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
        cfg.widgets = (cfg.widgets || []).concat([{ id, type, screen, x, y, size: "m", text: "" }]);
        return id;
    }

    // a free-ish spot for a widget added with a click instead of a drag
    function addHere(type, screen) {
        const n = on(screen).length;
        return add(type, screen, 0.04 + (n % 6) * 0.03, 0.08 + (n % 6) * 0.06);
    }

    function update(id, changes) {
        cfg.widgets = (cfg.widgets || []).map(w => w.id === id ? Object.assign({}, w, changes) : w);
    }

    function remove(id) {
        cfg.widgets = (cfg.widgets || []).filter(w => w.id !== id);
    }

    function clear(screen) {
        const gone = on(screen).map(w => w.id);
        cfg.widgets = (cfg.widgets || []).filter(w => !gone.includes(w.id));
    }
}
