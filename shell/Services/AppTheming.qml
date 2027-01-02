pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons

// Pushes the shell palette + stylesheet options to Qt and GTK applications
// by calling `flamenco apps-theme` with a JSON spec on stdin.
Singleton {
    id: root

    readonly property var cfg: Settings.data.apps
    property string lastStatus: ""
    property bool busy: proc.running

    readonly property var spec: ({
            name: Theme.paletteName,
            dark: Theme.dark,
            colors: Theme.appPalette,
            caret: String(Theme.caret),
            radius: cfg.matchRoundness ? Theme.rSm : cfg.radius,
            fontFamily: Theme.fontFamily,
            monoFamily: Theme.monoFamily,
            fontSize: Math.round(10 * Theme.scale),
            options: {
                flatpak: cfg.flatpak,
                syncFonts: cfg.syncFonts,
                iconTheme: cfg.iconTheme,
                cursorTheme: cfg.cursorTheme,
                cursorTint: cfg.cursorTint === "accent" ? String(Theme.accent) : (cfg.cursorTint || ""),
                gtkTheme: cfg.gtkTheme,
                soundTheme: Settings.data.sound.theme,
                eventSounds: Settings.data.sound.eventSounds,
                kvantumTheme: cfg.kvantumTheme,
                cursorSize: cfg.cursorSize,
                scrollbars: cfg.scrollbars,
                buttons: cfg.buttons,
                accentSelection: cfg.accentSelection,
                contrast: cfg.contrast,
                qt: cfg.qt,
                qtStyle: cfg.qtStyle,
                qss: cfg.qss,
                kdeColors: cfg.kdeColors,
                customQss: cfg.customQss,
                gtk: cfg.gtk,
                gtk3: cfg.gtk3,
                gtk4: cfg.gtk4,
                gtkExtras: cfg.gtkExtras,
                customGtkCss: cfg.customGtkCss,
                apps: cfg.extraApps
            }
        })

    // Installed themes for the settings dropdowns (`flamenco list-themes --json`).
    property var installed: ({ icons: [], cursors: [], gtk: [], qtStyles: ["Fusion"], kvantum: [] })
    property bool scanning: lister.running

    function refreshInstalled() {
        if (!lister.running)
            lister.running = true;
    }

    Process {
        id: lister
        command: [Paths.bin, "list-themes", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.installed = JSON.parse(text);
                } catch (e) {
                    console.warn("[AppTheming] list-themes failed:", e);
                }
            }
        }
    }

    // only while apps follow the shell (not after going back to GNOME's or KDE's defaults)
    readonly property bool following: (cfg.scheme || "flamenco") === "flamenco"
    // what the dark mode switch does to apps, for the rows that show it
    readonly property string modeNote: {
        if (!following)
            return I18n.tr("Only changes Flamenco: apps use another desktop's defaults");
        if (!cfg.autoApply)
            return I18n.tr("Apps change after Apply now: Apply automatically is off");
        if (cfg.gtk && cfg.qt)
            return I18n.tr("GTK and Qt apps follow");
        return cfg.gtk ? I18n.tr("GTK apps follow; Qt app theming is off") : cfg.qt ? I18n.tr("Qt apps follow; GTK app theming is off")
            : I18n.tr("Only changes Flamenco: GTK and Qt app theming are off");
    }
    readonly property bool automatic: cfg.autoApply && following && Settings.ready
    onSpecChanged: if (automatic) debounce.restart()
    onAutomaticChanged: if (automatic) debounce.restart(); else debounce.stop()

    // Refresh when an app is installed or removed, without polling Flatpak.
    Connections {
        target: DesktopEntries.applications
        enabled: root.automatic && root.cfg.flatpak
        function onValuesChanged() { debounce.restart(); }
    }

    // Settings → App Theming → Color scheme: the shell's palette, or a desktop's defaults
    function useScheme(v) {
        cfg.scheme = v;
        debounce.stop();
        if (v === "flamenco") {
            apply();
            return;
        }
        lastStatus = I18n.tr("Resetting…");
        resetter.command = [Paths.bin, "apps-theme", "--reset", v];
        resetter.running = true;
    }
    Process {
        id: resetter
        onExited: code => root.lastStatus = code === 0 ? ((root.cfg.scheme === "kde" ? "KDE" : "GNOME") + I18n.tr(" defaults · ") + Qt.formatTime(new Date(), Time.use24h ? "HH:mm:ss" : "h:mm:ss AP")) : I18n.tr("Reset failed (exit ") + code + ")"
        stdout: StdioCollector {
            onStreamFinished: if (text.trim()) console.log("[AppTheming]", text.trim())
        }
    }

    function apply() {
        if (!following)
            return;
        if (proc.running) {
            debounce.restart();
            return;
        }
        proc.command = [Paths.bin, "apps-theme", "--json", JSON.stringify(spec)];
        proc.running = true;
    }

    Timer {
        id: debounce
        interval: 900
        onTriggered: root.apply()
    }

    Process {
        id: proc
        onExited: code => {
            root.lastStatus = code === 0 ? I18n.tr("Applied ") + Qt.formatTime(new Date(), Time.use24h ? "HH:mm:ss" : "h:mm:ss AP") : I18n.tr("Failed (exit ") + code + ")";
        }
        stdout: StdioCollector {
            onStreamFinished: if (text.trim()) console.log("[AppTheming]", text.trim())
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) root.lastStatus = text.trim().split("\n").pop()
        }
    }
}
