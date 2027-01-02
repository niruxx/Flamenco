import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    title: I18n.tr("Gaming")
    panes: [
        { value: "mode", label: I18n.tr("Game Mode") },
        { value: "display", label: I18n.tr("Game display") },
        { value: "controllers", label: I18n.tr("Game controllers") }
    ]
    subtitle: activePane === "mode"
        ? I18n.tr("Choose what changes while you play. You can also add Game Mode to Quick Settings.")
        : activePane === "controllers"
            ? I18n.tr("USB and Bluetooth profiles apply to matching controllers in compatible SDL games launched from Flamenco. Restart the game after changes.")
            : I18n.tr("Choose how games use your display and set resolution overrides for individual titles.")
    onActivePaneChanged: if (activePane === "display") Displays.refresh()

    readonly property var cfg: Settings.data.gaming
    property var tools: []

    Process {
        running: page.activePane === "mode"
        command: ["sh", "-c", "for tool in gamemoderun mangohud wl-copy; do command -v $tool >/dev/null && echo $tool; done; exit 0"]
        stdout: StdioCollector {
            onStreamFinished: page.tools = text.trim().split("\n")
        }
    }

    Group {
        pane: "mode"
        title: I18n.tr("Activation")
        SettingRow {
            title: I18n.tr("Game Mode")
            subtitle: GameMode.manual ? I18n.tr("On until you turn it off or restart Flamenco.")
                : GameMode.detected && GameMode.active ? I18n.tr("Active for %1").arg(GameMode.appId)
                : I18n.tr("Turn on manually for any game.")
            icon: "sports_esports"
            FSwitch {
                accessibleName: I18n.tr("Game Mode")
                checked: GameMode.active
                onToggled: GameMode.toggle()
            }
        }
        SwitchRow {
            title: I18n.tr("Detect games automatically")
            subtitle: I18n.tr("Turn on when a recognized game has focus and off when you switch away.")
            icon: "auto_awesome"
            target: page.cfg
            key: "autoGameMode"
        }
        TextRow {
            visible: page.cfg.autoGameMode
            title: I18n.tr("Additional game IDs")
            subtitle: I18n.tr("Enter window app IDs separated by commas.")
            placeholder: "mygame, game.exe"
            icon: "add_circle"
            target: page.cfg
            key: "extraGameIds"
        }
    }

    Group {
        pane: "mode"
        title: I18n.tr("While Game Mode is on")
        SwitchRow {
            title: I18n.tr("Silence notifications")
            subtitle: Mako.on ? I18n.tr("Hide all but critical alerts in mako.")
                : I18n.tr("Hide popups and sounds except for critical alerts and apps set to always pop up.")
            icon: "notifications_off"
            target: page.cfg
            key: "quietNotifications"
        }
        SwitchRow {
            title: I18n.tr("Pause live wallpapers")
            subtitle: I18n.tr("Pause video and animated backgrounds on all displays.")
            icon: "wallpaper"
            target: page.cfg
            key: "pauseWallpaper"
        }
        SwitchRow {
            title: I18n.tr("Keep awake")
            subtitle: I18n.tr("Pause automatic locking, screen blanking and idle sleep. You can still lock manually.")
            icon: "coffee"
            target: page.cfg
            key: "keepAwake"
        }
        SwitchRow {
            title: I18n.tr("Hide on-screen indicators")
            subtitle: I18n.tr("Adjust volume, microphone and brightness without showing a popup.")
            icon: "visibility_off"
            target: page.cfg
            key: "hideOsd"
        }
    }

    Group {
        pane: "mode"
        title: I18n.tr("Game launch options")
        SwitchRow {
            title: I18n.tr("Feral GameMode")
            subtitle: page.tools.includes("gamemoderun") ? I18n.tr("Request performance optimizations while the game runs.")
                : I18n.tr("Install gamemode to enable performance optimizations.")
            enabled: page.tools.includes("gamemoderun") || page.cfg.feralGameMode
            opacity: enabled ? 1 : 0.6
            icon: "rocket_launch"
            target: page.cfg
            key: "feralGameMode"
        }
        SwitchRow {
            title: I18n.tr("MangoHud overlay")
            subtitle: page.tools.includes("mangohud") ? I18n.tr("Show frame rate and hardware statistics in compatible games.")
                : I18n.tr("Install mangohud to enable the performance overlay.")
            enabled: page.tools.includes("mangohud") || page.cfg.mangoHud
            opacity: enabled ? 1 : 0.6
            icon: "monitoring"
            target: page.cfg
            key: "mangoHud"
        }
        SettingRow {
            title: I18n.tr("Native games launched by Flamenco")
            id: launchInfo
            readonly property string steamCommand: "flamenco game -- %command%"
            subtitle: I18n.tr("These options apply at launch, even with Game Mode off. For Steam, copy this launch command.") + "\n" + steamCommand
            icon: "terminal"
            FButton {
                visible: page.tools.includes("wl-copy")
                text: I18n.tr("Copy command")
                onClicked: Quickshell.execDetached(["wl-copy", launchInfo.steamCommand])
            }
        }
    }

    GamingSection { pane: "display" }

    property var devices: []
    property string problem: ""

    Process {
        id: scan
        command: [Paths.bin, "controllers", "list"]
        running: page.activePane === "controllers"
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text);
                    page.problem = result.error || "";
                    page.devices = result.devices || [];
                } catch (e) {
                    page.problem = I18n.tr("Could not read controllers.");
                }
            }
        }
    }

    Group {
        pane: "controllers"
        title: I18n.tr("Game controllers")
        SettingRow {
            title: scan.running ? I18n.tr("Scanning…") : page.problem ? I18n.tr("Check SDL2 installation") :
                page.devices.length ? I18n.tr("Connected gamepads") + " · " + page.devices.length : I18n.tr("No compatible gamepads detected")
            subtitle: page.problem || I18n.tr("Connect or pair your controller, then refresh.")
            icon: "sports_esports"
            FButton {
                text: I18n.tr("Refresh")
                disabled: scan.running
                onClicked: scan.running = true
            }
        }
    }

    Repeater {
        model: page.devices
        delegate: Group {
            id: pad
            pane: "controllers"
            required property var modelData
            title: modelData.name + " · " + modelData.bus
            readonly property var profile: Settings.data.controllerProfiles[modelData.guid] || ({})

            function update(key, enabled) {
                const profiles = Object.assign({}, Settings.data.controllerProfiles);
                const options = Object.assign({}, profile);
                if (enabled)
                    options[key] = true;
                else
                    delete options[key];
                delete options.mapping;
                if (key && Object.keys(options).length)
                    profiles[modelData.guid] = Object.assign(options, { mapping: modelData.mapping });
                else
                    delete profiles[modelData.guid];
                Settings.data.controllerProfiles = profiles;
            }

            Repeater {
                model: [
                    { key: "a", other: "b", label: I18n.tr("Swap A and B") },
                    { key: "x", other: "y", label: I18n.tr("Swap X and Y") },
                    { key: "leftshoulder", other: "rightshoulder", label: I18n.tr("Swap shoulder buttons") },
                    { key: "lefty", label: I18n.tr("Invert left stick vertically") },
                    { key: "righty", label: I18n.tr("Invert right stick vertically") }
                ]
                delegate: SettingRow {
                    id: option
                    required property var modelData
                    visible: pad.modelData.mapping.includes("," + modelData.key + ":")
                        && (!modelData.other || pad.modelData.mapping.includes("," + modelData.other + ":"))
                    title: modelData.label
                    FSwitch {
                        accessibleName: option.title
                        checked: !!pad.profile[option.modelData.key]
                        onToggled: enabled => pad.update(option.modelData.key, enabled)
                    }
                }
            }
            SettingRow {
                title: I18n.tr("Default mapping")
                FButton {
                    text: I18n.tr("Reset")
                    disabled: !pad.profile.mapping
                    onClicked: pad.update("", false)
                }
            }
        }
    }
}
