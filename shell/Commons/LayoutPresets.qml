pragma Singleton

import QtQuick
import Quickshell

// The settings adapter and the Flamenco preset use the same values. Keep
// translated labels separate so initial settings do not depend on I18n.
Singleton {
    readonly property var barDefaults: ({
        length: "full", align: "center", arrange: "spread", iconScale: 1,
        startAction: "launcher", startLabel: "", startIcon: "apps"
    })

    readonly property var flamenco: ({
        appearance: { palette: "noir", mode: "dark", accentOverride: "#897bff", screenFrame: false, blendPanels: true, roundness: 1, panelOpacity: 0.98, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "attached", length: "full", height: 48, margin: 0, radius: 0, border: false, workspaceStyle: "pills", batteryStyle: "pill", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "right",
               startIcon: "distro", startLabel: "", startAction: "launcher",
               left: ["launcher", "workspaces"], center: ["media"],
               right: ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery", "notifications", "quicksettings", "clock"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1 },
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
        visualizer: { style: "ribbon", colors: "accent", motion: "smooth" },
        launcher: { placement: "center" },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    readonly property var flamenco10: ({
        appearance: { palette: "noir", mode: "dark", accentOverride: "#897bff", screenFrame: false, blendPanels: true, roundness: 1, panelOpacity: 0.98, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "attached", length: "full", height: 48, margin: 0, radius: 0, border: false, workspaceStyle: "pills", batteryStyle: "pill", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "center",
               startIcon: "apps", startLabel: "", startAction: "launcher",
               left: ["launcher", "workspaces"], center: ["clock", "media"],
               right: ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery", "notifications", "quicksettings"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1 },
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
        visualizer: { style: "ribbon", colors: "accent", motion: "smooth" },
        launcher: { placement: "center" },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    readonly property var sections: Object.keys(flamenco).concat(["desktop"])
    readonly property var appearanceKeys: ["palette", "screenFrame", "frameWidth", "frameRadius", "mode", "roundness", "panelOpacity", "uiOpacity", "barOpacity", "popupOpacity", "switcherOpacity", "settingsOpacity", "blur", "blendPanels", "shadows", "motionStyle", "panelEffect", "pageEffect", "accentOverride"]

    function choices() {
        return [
            Object.assign({ id: "flamenco", label: I18n.tr("Flamenco"), icon: "local_fire_department", hint: I18n.tr("An extended top bar with the launcher, media and clock built in") }, flamenco),
            Object.assign({ id: "flamenco-1.0", label: I18n.tr("Flamenco 1.0"), icon: "local_fire_department", hint: I18n.tr("The original Flamenco layout, with an extended top bar") }, flamenco10),
            { id: "nocturne", label: I18n.tr("Nocturne"), icon: "dark_mode", hint: I18n.tr("A midnight desktop with rounded panels and violet accents"),
              appearance: { palette: "nocturne", mode: "dark", accentOverride: "#897bff", roundness: 1.5, panelOpacity: 1, uiOpacity: 1, barOpacity: 1, popupOpacity: 1, dimBehindPanels: false, blendPanels: false, shadows: true, blur: true, panelEffect: "bloom", pageEffect: "fade" },
              bar: { position: "top", style: "islands", length: "full", align: "center", arrange: "spread", height: 40, margin: 8, radius: 20, border: false, hide: "never", workspaceStyle: "dots",
                     batteryStyle: "icon", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "right",
                     startIcon: "distro", startLabel: "", startAction: "launcher",
                     left: ["launcher", "workspaces"], center: [],
                     right: ["quicksettings", "notifications", "audio", "network", "power"] },
              control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1 },
              dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
              visualizer: { style: "ribbon", colors: "accent", motion: "smooth" },
              launcher: { placement: "bottom", width: 680, view: "list" },
              desktop: { enabled: true, style: "card", opacity: 1, widgets: [
                    { id: "nocturne-media", type: "media", screen: "", x: 0.385, y: 0.018, size: "l", text: "" },
                    { id: "nocturne-apps", type: "apps", screen: "", x: 0.018, y: 0.17, size: "l", text: "" },
                    { id: "nocturne-system", type: "system", screen: "", x: 0.018, y: 0.5, size: "l", text: "" },
                    { id: "nocturne-note", type: "note", screen: "", x: 0.018, y: 0.79, size: "m", text: "“Code is like humor. When you have to explain it, it’s bad.” — Cory House" }
                ] },
              dock: { enabled: false }, notifications: { position: "top-right", panelPlacement: "center-right" } },
            { id: "unity", label: I18n.tr("Unity"), icon: "dock_to_left", hint: I18n.tr("Ubuntu Unity: a thin dark top panel, the launcher down the left with the Dash button, Ubuntu orange"),
              appearance: { palette: "unity", mode: "dark", accentOverride: "", roundness: 0.6, panelOpacity: 0.92, blur: true, screenFrame: false, blendPanels: false, shadows: true },
              // the Ubuntu font when it's installed (ttf-ubuntu-font-family, or Get themes → Fonts)
              fonts: ["Ubuntu", "Ubuntu Sans"], monoFonts: ["Ubuntu Mono", "Ubuntu Sans Mono"],
              // the top panel: the app in front on the left; indicators, the clock and the session menu on the right
              bar: { position: "top", style: "attached", length: "full", arrange: "spread", height: 28, iconScale: 0.9, border: false, hide: "never", workspaceStyle: "dots",
                     batteryStyle: "icon", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "right",
                     left: ["window"], center: [],
                     right: ["recording", "privacy", "updates", "tray", "keyboard", "network", "bluetooth", "audio", "mic", "battery", "notifications", "clock", "power"] },
              // the launcher: down the whole left edge, always there
              dock: { enabled: true, style: "unity", position: "left", autoHide: false, magnify: false, iconSize: 44, spacing: 6, opacity: 1, labels: true, showRunning: true,
                      parts: { launcher: true, overview: true, clock: true, weather: true } },
              // Flamenco Launcher opens from the bottom; notifications (NotifyOSD) at the top right
              notifications: { position: "top-right" } },
            { id: "classic", label: I18n.tr("Classic"), icon: "desktop_windows", hint: I18n.tr("Taskbar at the bottom, Windows-style"),
              appearance: { screenFrame: false, blendPanels: false, roundness: 0.5 },
              bar: { position: "bottom", style: "attached", height: 44, margin: 0, radius: 0, border: true, hide: "never", hideOnOverview: false,
                     workspaceStyle: "numbers", taskbarTitles: true, taskbarScope: "screen", batteryStyle: "icon", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "center",
                     startIcon: "flamenco", startLabel: I18n.tr("Start"), startAction: "startmenu",
                     left: ["launcher", "separator", "taskbar"], center: [],
                     right: ["recording", "privacy", "tray", "keyboard", "network", "audio", "battery", "notifications", "quicksettings", "clock"] },
              dock: { enabled: false }, notifications: { position: "bottom-right" } },
        ];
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
