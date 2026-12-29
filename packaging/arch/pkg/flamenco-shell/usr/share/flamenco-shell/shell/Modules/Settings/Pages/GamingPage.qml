import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    title: I18n.tr("Gaming")
    panes: [
        { value: "display", label: I18n.tr("Game display") },
        { value: "controllers", label: I18n.tr("Game controllers") }
    ]
    subtitle: activePane === "controllers"
        ? I18n.tr("USB and Bluetooth profiles apply to matching controllers in compatible SDL games launched from Flamenco. Restart the game after changes.")
        : I18n.tr("Choose how games use your display and set resolution overrides for individual titles.")
    Component.onCompleted: Displays.refresh()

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
