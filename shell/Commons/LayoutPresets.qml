pragma Singleton

import QtQuick
import Quickshell

// The settings adapter and the Flamenco preset use the same values. Keep
// translated labels separate so initial settings do not depend on I18n.
Singleton {
    readonly property var barDefaults: ({
        length: "full", align: "center", arrange: "spread", iconScale: 1,
        startLabel: "", startIcon: "apps"
    })

    readonly property var flamenco: ({
        appearance: { palette: "noir", mode: "dark", accentOverride: "#897bff", screenFrame: true, frameWidth: 6, frameRadius: 15, blendPanels: true, roundness: 1, panelOpacity: 0.98, motionStyle: "expressive", panelEffect: "bloom", pageEffect: "slide" },
        bar: { position: "top", style: "attached", length: "full", height: 48, margin: 0, radius: 0, border: false, workspaceStyle: "pills", batteryStyle: "outline", batteryPercent: false, statsStyle: "text", statsTemp: false, clockLayout: "time", clockAlign: "right",
               startIcon: "distro", startLabel: "",
               left: ["launcher", "workspaces"], center: ["media"],
               right: ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery", "notifications", "clock", "quicksettings"] },
        control: { style: "grid", placement: "bar", align: "auto", width: 480, columns: 2, panelSpacing: 1 },
        dashboard: { style: "tabs", placement: "bar", width: 720, panelSpacing: 1.25, defaultTab: "overview" },
        visualizer: { style: "ribbon", colors: "accent", motion: "smooth" },
        launcher: { placement: "bottom", width: 672, view: "list", maxResults: 7 },
        dock: { enabled: false }, notifications: { position: "top-right" }
    })

    readonly property var sections: Object.keys(flamenco).concat(["desktop"])
    readonly property var appearanceKeys: ["palette", "screenFrame", "frameWidth", "frameRadius", "mode", "roundness", "panelOpacity", "uiOpacity", "barOpacity", "popupOpacity", "switcherOpacity", "settingsOpacity", "blur", "blendPanels", "shadows", "motionStyle", "panelEffect", "pageEffect", "accentOverride"]

    function choices() {
        return [
            Object.assign({ id: "flamenco", label: I18n.tr("Flamenco"), icon: "local_fire_department", hint: I18n.tr("An extended top bar with the launcher, media and clock built in") }, flamenco),
            { id: "unity", label: I18n.tr("Unity"), icon: "dock_to_left", hint: I18n.tr("Slim top panel with the launcher on the left"),
              appearance: { palette: flamenco.appearance.palette, mode: flamenco.appearance.mode, accentOverride: flamenco.appearance.accentOverride, roundness: 0.6, panelOpacity: 0.92, blur: true, screenFrame: false, blendPanels: false, shadows: true },
              // the Ubuntu font when it's installed (ttf-ubuntu-font-family, or Get themes → Fonts)
              fonts: ["Ubuntu", "Ubuntu Sans"], monoFonts: ["Ubuntu Mono", "Ubuntu Sans Mono"],
              // the top panel: the app in front on the left; indicators, the clock and the session menu on the right
              bar: { position: "top", style: "attached", length: "full", arrange: "spread", height: 28, iconScale: 0.9, border: false, hide: "never", workspaceStyle: "dots",
                     batteryStyle: "icon", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "right",
                     left: ["window"], center: [],
                     right: ["recording", "privacy", "updates", "tray", "keyboard", "network", "bluetooth", "audio", "mic", "battery", "notifications", "clock", "power"] },
              launcher: { placement: "top-left", view: "grid" },
              // the dock: down the whole left edge, always there
              dock: { enabled: true, style: "unity", position: "left", autoHide: false, magnify: false, iconSize: 44, spacing: 6, opacity: 1, labels: true, showRunning: true,
                      parts: { launcher: true, overview: true, clock: true, weather: true } },
              // Notifications (NotifyOSD) at the top right
              notifications: { position: "top-right" } },
            { id: "classic", label: I18n.tr("Classic"), icon: "desktop_windows", hint: I18n.tr("Taskbar at the bottom, Windows-style"),
              appearance: { screenFrame: true, blendPanels: false, roundness: 0.5 },
              bar: { position: "bottom", style: "attached", height: 44, margin: 0, radius: 0, border: true, hide: "never", hideOnOverview: false,
                     workspaceStyle: "numbers", taskbarTitles: true, taskbarScope: "screen", batteryStyle: "icon", statsStyle: "text", statsTemp: false, clockLayout: "inline", clockAlign: "center",
                     startIcon: "flamenco", startLabel: I18n.tr("Start"),
                     left: ["launcher", "separator", "taskbar"], center: [],
                     right: ["recording", "privacy", "tray", "keyboard", "network", "audio", "battery", "notifications", "quicksettings", "clock"] },
              launcher: { placement: "bottom-left", view: "grid" },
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
