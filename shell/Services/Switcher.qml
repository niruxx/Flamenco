pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// The app switcher (Alt+Tab): the windows, most recent first, picked while Alt
// is held. `flamenco switcher next|prev` (Alt+Tab, Alt+Shift+Tab) open it or move
// along; letting go of Alt, Enter or a click goes there, Esc cancels.
Singleton {
    id: root

    // Niri owns Meta+Tab. Sync just its highlights, independently of window borders.
    readonly property string recentColors: Settings.ready && !Niri.hyprland && Quickshell.env("NIRI_SOCKET")
        ? [Theme.palette.accent, Theme.palette.error].map(c => String(Qt.color(c)).slice(0, 7)).join(" ") : ""
    onRecentColorsChanged: if (recentColors) paletteDelay.restart()
    Timer {
        id: paletteDelay
        interval: 1200
        onTriggered: {
            if (!root.recentColors) return;
            if (paletteWriter.running) {
                restart();
                return;
            }
            paletteWriter.command = [Paths.bin, "compositor", "recent-colors", ...root.recentColors.split(" ")];
            paletteWriter.running = true;
        }
    }
    Process { id: paletteWriter }

    property var list: []                 // the windows when it opened, in that order
    property int index: 0
    readonly property bool open: Panels.current === "switcher"
    readonly property var selected: list[index] ?? null

    // A fast chord can finish before the layer receives keyboard focus.
    // Abandon a stranded switcher without focusing a stale selection.
    Timer {
        id: idle
        interval: 8000
        onTriggered: root.cancel()
    }
    onOpenChanged: {
        if (open)
            idle.restart();
        else
            idle.stop();
    }
    function activity() {
        if (open)
            idle.restart();
    }
    function step(dir) {
        if (!open) {
            list = Niri.mru;
            if (list.length === 0)
                return;
            // the first press goes to the window before this one
            index = list.length > 1 ? (dir > 0 ? 1 : list.length - 1) : 0;
            Panels.open("switcher", "");
            return;
        }
        activity();
        if (list.length)
            index = (index + dir + list.length) % list.length;
    }
    function activate() {
        if (!open)
            return;
        const w = selected;
        Panels.close();
        if (w)
            Niri.focusWindow(w.id);
    }
    function cancel() {
        if (open)
            Panels.close();
    }
    Connections {
        target: Quickshell
        function onScreensChanged() {
            if (root.open && !Quickshell.screens.some(s => s.name === Panels.screen))
                root.cancel();
        }
    }
    Connections {
        target: Niri
        function onFocusedOutputChanged() {
            if (root.open && Niri.focusedOutput && Niri.focusedOutput !== Panels.screen)
                root.cancel();
        }
        function onFocusedWindowIdChanged() {
            // Niri reports null while an exclusive layer holds focus.
            if (root.open && Niri.focusedWindowId !== null)
                root.cancel();
        }
        function onOverviewOpenChanged() {
            if (Niri.overviewOpen)
                root.cancel();
        }
        function onWindowsChanged() {
            if (!root.open)
                return;
            // Replacing an unchanged model destroys its live preview delegates.
            const remaining = root.list.filter(w => Niri.windows.some(x => x.id === w.id));
            if (remaining.length === root.list.length)
                return;
            root.list = remaining;
            root.index = Math.min(root.index, Math.max(0, root.list.length - 1));
            if (root.list.length === 0)
                root.cancel();
        }
    }
}
