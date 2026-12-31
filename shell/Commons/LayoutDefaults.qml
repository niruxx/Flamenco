pragma Singleton

import QtQuick
import Quickshell

// Flamenco's one layout (Flamenco 2.0): an attached top bar in a thin screen frame.
// The settings adapter and Settings → Reset both start from these values.
Singleton {
    // the bar's shape options
    readonly property var barDefaults: ({
        length: "full", align: "center", arrange: "spread", iconScale: 1, endMargin: 0,
        startLabel: "", startIcon: "distro"
    })

    readonly property var defaults: ({
        appearance: { palette: "noir", mode: "dark", accentOverride: "#897bff", screenFrame: true, frameWidth: 6, frameRadius: 15, blendPanels: true, roundness: 1, panelOpacity: 0.98, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "attached", length: "full", arrange: "spread", endMargin: 0, height: 36, margin: 0, radius: 0, border: false,
               workspaceStyle: "pills", batteryStyle: "outline", batteryPercent: false, statsStyle: "text", statsTemp: false, clockLayout: "time", clockAlign: "right",
               startIcon: "distro", startLabel: "",
               left: ["launcher", "workspaces"], center: ["media"],
               right: ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery", "notifications", "clock", "quicksettings"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1, activityPlacement: "bar", wallpaperPlacement: "bar" },
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
        visualizer: { style: "ribbon", colors: "accent", motion: "smooth", band: false, bandPosition: "bottom", bandHeight: 220, bandOpacity: 0.85, symmetric: false },
        launcher: { placement: "bottom", width: 672, view: "list", maxResults: 7, startMenu: false },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    // What the removed notch layout set differently. Only used to upgrade settings that had it.
    readonly property var retiredNotch: ({
        appearance: { screenFrame: false, panelOpacity: 1 },
        bar: { workspaceStyle: "numbers", batteryStyle: "icon", batteryPercent: true, statsTemp: true, clockAlign: "center", startIcon: "flamenco" },
        visualizer: { style: "bars", band: true, bandPosition: "top", bandHeight: 120, symmetric: true }
    })
    readonly property var retiredNotchShape: ({ style: "notch", endMargin: 180, height: 34, radius: 12 })
    readonly property var retiredNotchWidgets: ({
        left: ["launcher", "wallpaper", "workspaces"], center: ["clock"],
        right: ["recording", "privacy", "media", "tray", "notifications", "clipboard", "network", "bluetooth", "audio", "brightness", "battery", "quicksettings", "power"]
    })

    // Moves settings from the notch layout to the defaults. Anything changed by hand stays.
    function leaveNotch(settings) {
        for (const section in retiredNotch)
            for (const key in retiredNotch[section])
                if (settings[section][key] === retiredNotch[section][key])
                    settings[section][key] = defaults[section][key];
        // the shape and the widget lists each belong together: a half-moved bar would have
        // the wrong corners, or the same widget twice
        const bar = settings.bar;
        if (bar.style === retiredNotchShape.style)
            for (const key in retiredNotchShape)
                if (bar[key] === retiredNotchShape[key])
                    bar[key] = defaults.bar[key];
        const sides = Object.keys(retiredNotchWidgets);
        if (sides.every(k => Array.from(bar[k] || []).join() === retiredNotchWidgets[k].join()))
            for (const k of sides)
                bar[k] = defaults.bar[k].slice();
        clearPlaced(settings);
    }

    // An early layout put widgets on the desktop, marked with its id. Those go, somebody's own stay.
    function clearPlaced(settings) {
        const all = Array.from(settings.desktop.widgets || []), own = all.filter(w => !w.layout);
        if (own.length !== all.length)
            settings.desktop.widgets = own;
    }

    function applySections(settings, layout) {
        for (const section in layout) {
            for (const key in layout[section]) {
                const value = layout[section][key];
                settings[section][key] = Array.isArray(value) ? value.slice() : value;
            }
        }
    }
}
