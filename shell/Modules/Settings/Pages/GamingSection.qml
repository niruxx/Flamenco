import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

Group {
    id: root
    title: I18n.tr("Game display")
    readonly property var cfg: Settings.data.gaming
    property bool available: false
    property string selected: ""
    readonly property var output: Displays.outputs.find(o => !Niri.hyprland && o.enabled
        && o.name === Settings.data.displays.appOutput) ?? Displays.outputs.find(o => o.name === Niri.focusedOutput && o.enabled)
    readonly property var games: Apps.all.filter(e => (e.categories ?? []).includes("Game"))
        .map(e => {
            // Steam desktop shortcuts only forward a URL to the running client.
            // Save the AppID that Steam passes to the launch option instead.
            const command = Array.from(e.command).join(" ");
            const steam = command.match(/steam:\/\/(?:rungameid|run)\/(\d+)/i);
            if (!steam && /(?:^|[ /])(?:com\.valvesoftware\.)?steam(?:\.sh)?(?: |$)/i.test(command))
                return null;
            return { value: steam ? steam[1] : e.id.replace(/\.desktop$/, ""), label: e.name, utility: !steam && e.categories.includes("Utility") };
        }).filter(g => g !== null)
    readonly property string gameId: selected === "" ? custom.text.trim().replace(/\.desktop$/, "") : selected
    readonly property bool utility: games.some(g => g.value === gameId && g.utility)
    readonly property var resolutions: {
        const sizes = ["1280x720", "1920x1080", "2560x1440", "3840x2160"];
        for (const o of Displays.outputs)
            for (const m of o.modes) {
                const size = m.w + "x" + m.h;
                if (!sizes.includes(size))
                    sizes.push(size);
            }
        return [{ value: "", label: root.utility ? I18n.tr("Desktop window") : I18n.tr("Use native resolution") },
                { value: "off", label: I18n.tr("Bypass Gamescope") }]
            .concat(sizes.map(s => ({ value: s, label: s.replace("x", " × ") })));
    }

    function setOverride(key, value) {
        const next = Object.assign({}, cfg.overrides);
        if (value)
            next[key] = value;
        else
            delete next[key];
        cfg.overrides = next;
    }

    Process {
        running: root.visible
        command: ["sh", "-c", "command -v gamescope"]
        onExited: code => root.available = code === 0
    }
    property string sessionError: ""
    Process {
        id: session
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) root.sessionError = text.trim()
        }
        onExited: code => {
            Paths.refreshRemotePlay();
            if (code && !root.sessionError)
                root.sessionError = I18n.tr("Could not change the Remote Play session.");
        }
    }
    SettingRow {
        title: I18n.tr("Remote Play for all apps")
        subtitle: {
            if (session.running)
                return I18n.tr("Updating the session…");
            if (Paths.remoteActive)
                return Paths.remotePlay.size.join(" × ") + " · " + I18n.tr("New apps share Gamescope. Turn off to restore normal launches. Existing windows stay in their session.");
            if (Niri.hyprland)
                return I18n.tr("Session-wide routing requires Niri. Individual games can still use Gamescope.");
            if (!root.available)
                return I18n.tr("Install Gamescope to use Remote Play.");
            return I18n.tr("Send new apps, terminals and games to one fullscreen Gamescope session on the display for new apps. Quit and reopen Steam after switching. Remote viewers may see any app you open.");
        }
        icon: "cast"
        FSwitch {
            accessibleName: I18n.tr("Remote Play for all apps")
            checked: Paths.remoteActive
            enabled: !session.running && (checked || (root.available && !Niri.hyprland))
            onToggled: on => {
                root.sessionError = "";
                session.command = [Paths.bin, "remote-play", on ? "on" : "off"];
                session.running = true;
            }
        }
    }
    SettingRow {
        visible: !!root.sessionError
        title: I18n.tr("Remote Play")
        subtitle: root.sessionError
        icon: "warning"
    }
    SettingRow {
        visible: Paths.remoteActive
        title: I18n.tr("Shared display active")
        subtitle: I18n.tr("Per-game resolution overrides are paused. To switch back from a terminal, run flamenco remote-play off.")
        icon: "info"
    }
    SwitchRow {
        title: I18n.tr("Preserve native game resolution")
        subtitle: I18n.tr("Launch games through Gamescope at the physical resolution of the display for new apps. Desktop scaling stays unchanged.")
        icon: "sports_esports"
        target: root.cfg
        key: "nativeResolution"
    }
    SettingRow {
        visible: root.cfg.nativeResolution
        icon: root.available ? "monitor" : "warning"
        title: root.available ? I18n.tr("Display at launch") : I18n.tr("Gamescope is missing")
        subtitle: {
            if (!root.available)
                return I18n.tr("Install gamescope to enable resolution control. Games launch normally without it.");
            const o = root.output;
            if (!o?.current)
                return I18n.tr("Detected when the game starts");
            const rotated = ["90", "270", "flipped-90", "flipped-270"].includes(o.transform);
            return o.name + " · " + (rotated ? o.current.h : o.current.w) + " × " + (rotated ? o.current.w : o.current.h);
        }
    }
    SettingRow {
        visible: root.cfg.nativeResolution
        title: I18n.tr("Steam launch options")
        subtitle: I18n.tr("In the game’s Properties → General, paste") + "  flamenco game -- %command%"
        icon: "terminal"
        FButton {
            text: I18n.tr("Copy")
            onClicked: Quickshell.execDetached(["wl-copy", "flamenco game -- %command%"])
        }
    }
    SettingRow {
        id: picker
        visible: root.cfg.nativeResolution
        title: I18n.tr("Per-game override")
        icon: "videogame_asset"
        FDropdown {
            implicitWidth: Math.min(picker.controlWidth, 260)
            options: [{ value: "", label: I18n.tr("Steam AppID or custom ID") }].concat(root.games)
            current: root.selected
            onSelected: v => root.selected = v
        }
    }
    SettingRow {
        id: entry
        visible: root.cfg.nativeResolution && !root.selected
        title: I18n.tr("Game ID")
        subtitle: I18n.tr("Use the numeric AppID for Steam games.")
        FTextField {
            id: custom
            implicitWidth: Math.min(entry.controlWidth, 260)
            placeholder: "730"
        }
    }
    SettingRow {
        id: resolution
        visible: root.cfg.nativeResolution && !!root.gameId
        title: I18n.tr("Game resolution")
        subtitle: root.utility ? I18n.tr("Game utilities open in a desktop window unless you choose a Gamescope resolution.")
            : I18n.tr("Gamescope scales the game to fill the display. Select native to remove an override.")
        FDropdown {
            implicitWidth: Math.min(resolution.controlWidth, 260)
            options: root.resolutions
            current: root.cfg.overrides[root.gameId] ?? ""
            onSelected: v => root.setOverride(root.gameId, v)
        }
    }
    Repeater {
        model: root.cfg.nativeResolution ? Object.keys(root.cfg.overrides) : []
        delegate: SettingRow {
            id: saved
            required property string modelData
            title: root.games.find(g => g.value === modelData)?.label || modelData
            subtitle: root.cfg.overrides[modelData] === "off" ? I18n.tr("Bypass Gamescope") : (root.cfg.overrides[modelData] || "")
            FButton {
                text: I18n.tr("Remove")
                onClicked: root.setOverride(saved.modelData, "")
            }
        }
    }
}
