pragma Singleton

import QtQuick
import Quickshell

// The settings adapter and the Flamenco layout use the same values. Keep
// translated labels separate so initial settings do not depend on I18n.
Singleton {
    // the bar's shape options, for saved layouts that leave them out
    readonly property var barDefaults: ({
        length: "full", align: "center", arrange: "spread", iconScale: 1, endMargin: 0,
        startLabel: "", startIcon: "apps"
    })

    // one wide notch along the top, panels opening under their buttons. Bar size,
    // ends and widget order are Noctalia's defaults; the panels are Flamenco's own.
    readonly property var flamenco: ({
        appearance: { screenFrame: false, blendPanels: true, roundness: 1, panelOpacity: 1, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "notch", length: "full", arrange: "spread", endMargin: 180, height: 34, margin: 0, radius: 12, border: false, hide: "never", hideOnOverview: false,
               workspaceStyle: "numbers", batteryStyle: "icon", batteryPercent: true, statsStyle: "text", statsTemp: true, clockLayout: "time", clockAlign: "center",
               startIcon: "flamenco", startLabel: "",
               left: ["launcher", "wallpaper", "workspaces"], center: ["clock"],
               right: ["recording", "privacy", "media", "tray", "notifications", "clipboard", "network", "bluetooth", "audio", "brightness", "battery", "quicksettings", "power"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1, activityPlacement: "bar", wallpaperPlacement: "bar" },
        visualizer: { style: "bars", colors: "accent", motion: "smooth", band: true, bandPosition: "top", bandHeight: 120, bandOpacity: 0.85, symmetric: true },
        launcher: { placement: "bottom", width: 672, view: "list", maxResults: 7, startMenu: false },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    // What a new install starts with: Flamenco, plus what picking it leaves alone
    // (colors, the frame's size, the dashboard).
    readonly property var defaults: Object.assign({}, flamenco, {
        appearance: Object.assign({ palette: "noir", mode: "dark", accentOverride: "#897bff", frameWidth: 6, frameRadius: 15 }, flamenco.appearance),
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" }
    })

    // Flamenco 2.0 (id flamenco-legacy): the earlier default, with a slimmer bar
    readonly property var legacy: ({
        appearance: { palette: "noir", mode: "dark", accentOverride: "#897bff", screenFrame: true, frameWidth: 6, frameRadius: 15, blendPanels: true, roundness: 1, panelOpacity: 0.98, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "attached", length: "full", height: 36, margin: 0, radius: 0, border: false, workspaceStyle: "pills", batteryStyle: "outline", batteryPercent: false, statsStyle: "text", statsTemp: false, clockLayout: "time", clockAlign: "right",
               startIcon: "distro", startLabel: "",
               left: ["launcher", "workspaces"], center: ["media"],
               right: ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery", "notifications", "clock", "quicksettings"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1, activityPlacement: "bar", wallpaperPlacement: "bar" },
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
        visualizer: { style: "ribbon", colors: "accent", motion: "smooth" },
        launcher: { placement: "bottom", width: 672, view: "list", maxResults: 7, startMenu: false },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    // what Flamenco also sets, as it is without that layout. Not in Flamenco 2.0:
    // picking that one shouldn't turn off a visualizer somebody set up.
    readonly property var extras: ({
        visualizer: { band: false, bandPosition: "bottom", bandHeight: 220, bandOpacity: 0.85, symmetric: false }
    })

    readonly property var sections: Object.keys(defaults).concat(["desktop"])
    readonly property var appearanceKeys: ["palette", "screenFrame", "frameWidth", "frameRadius", "mode", "roundness", "panelOpacity", "uiOpacity", "barOpacity", "popupOpacity", "switcherOpacity", "settingsOpacity", "blur", "blendPanels", "shadows", "motionStyle", "panelEffect", "pageEffect", "accentOverride"]

    function choices() {
        return [
            Object.assign({ id: "flamenco", label: I18n.tr("Flamenco"), icon: "local_fire_department", hint: I18n.tr("One wide notch with panels opening under the button you press and a visualizer below it") }, flamenco),
            Object.assign({ id: "flamenco-legacy", label: I18n.tr("Flamenco 2.0"), icon: "history", hint: I18n.tr("An extended top bar with the launcher, media and clock built in") }, legacy)
        ];
    }

    // Layouts don't put widgets on the desktop. An early version of Flamenco did, marked with its
    // id: those go when a layout is picked, somebody's own stay.
    function clearPlaced(settings) {
        const all = Array.from(settings.desktop.widgets || []), own = all.filter(w => !w.layout);
        if (own.length !== all.length)
            settings.desktop.widgets = own;
    }

    // Switching away from Flamenco: the extras the next layout doesn't mention go back.
    function leave(settings, from, to) {
        if (from !== "flamenco" || to.id === from)
            return;
        const reset = {};
        for (const section in extras) {
            reset[section] = {};
            for (const key in extras[section])
                if ((to[section] ?? {})[key] === undefined)
                    reset[section][key] = extras[section][key];
        }
        applySections(settings, reset);
    }

    // everything picking a layout changes
    function apply(settings, from, to) {
        leave(settings, from, to);
        clearPlaced(settings);
        applySections(settings, to);
    }

    function applySections(settings, layout) {
        for (const section of sections) {
            const values = layout[section] ?? {};
            for (const key in values) {
                const value = values[key];
                settings[section][key] = Array.isArray(value) ? value.slice() : value;
            }
        }
    }
}
