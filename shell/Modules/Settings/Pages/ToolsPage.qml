import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// The pages for things most people set up once or never, off the sidebar.
Page {
    id: page
    compactSettings: true
    title: I18n.tr("System tools")
    subtitle: I18n.tr("Set these up once, or leave them alone: everything works without them.")
    readonly property var tools: [
        { id: "firewall", icon: "shield", name: I18n.tr("Firewall"), about: I18n.tr("Choose which connections from the network are let in") },
        { id: "antivirus", icon: "bug_report", name: I18n.tr("Antivirus"), about: I18n.tr("Scan what you download with ClamAV") },
        { id: "keyring", icon: "key", name: I18n.tr("Keyring"), about: I18n.tr("Where apps keep your passwords") },
        { id: "flatpak", icon: "inventory_2", name: I18n.tr("Flatpak permissions"), about: I18n.tr("What each Flatpak app may see and use") },
        { id: "boot", icon: "rocket", name: I18n.tr("Boot splash"), about: I18n.tr("The picture shown while the computer starts") }
    ]

    Group {
        Repeater {
            model: page.tools
            SettingRow {
                id: tool
                required property var modelData
                title: modelData.name
                subtitle: modelData.about
                icon: modelData.icon
                FButton {
                    text: I18n.tr("Open")
                    Accessible.name: I18n.tr("Open") + " " + tool.title
                    variant: "tonal"
                    onClicked: Panels.settingsPage = tool.modelData.id
                }
            }
        }
    }
}
