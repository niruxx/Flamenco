import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    panes: [
        { value: "app-switcher", label: I18n.tr("App switcher") },
        { value: "super-key", label: I18n.tr("Super key") }
    ]
    title: I18n.tr("App switcher")
    subtitle: I18n.tr("Switch between open windows with Alt+Tab.")

    SuperKeyGroup { pane: "super-key" }

    Group {
        pane: "app-switcher"
        title: I18n.tr("App switcher")
        SettingRow {
            title: "Alt+Tab"
            subtitle: I18n.tr("Your windows as cards, most recent first. Hold Alt and press Tab to move, let go to switch.")
            icon: "select_window"
        }
        DropdownRow {
            title: I18n.tr("Layout")
            subtitle: ({
                cardpaper: I18n.tr("Tall cards with tilted neighbors"),
                cards: I18n.tr("Cards in a row, the picked one lifted"),
                compact: I18n.tr("A slim pill of icons; the picked one opens up with its title"),
                list: I18n.tr("One window per line, with its workspace")
            })[Settings.data.switcher.layout] ?? ""
            icon: "view_quilt"
            target: Settings.data.switcher
            key: "layout"
            options: [
                { value: "cardpaper", label: "CardPaper" },
                { value: "cards", label: I18n.tr("Cards") },
                { value: "compact", label: I18n.tr("Compact") },
                { value: "list", label: I18n.tr("List") }
            ]
        }
        SwitchRow {
            title: I18n.tr("Window previews")
            subtitle: I18n.tr("Show live windows while Alt+Tab is open. When capture is unavailable, show app icons.")
            icon: "preview"
            target: Settings.data.switcher
            key: "previews"
        }
    }
}
