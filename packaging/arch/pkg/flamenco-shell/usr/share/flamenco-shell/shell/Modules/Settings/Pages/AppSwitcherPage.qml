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
            subtitle: ({ profiles: I18n.tr("A wide central preview with dimmed neighbors and an active window badge"),
                    cardpaper: I18n.tr("Tall cards with tilted neighbors"), stacked: I18n.tr("Overlapping wide previews"), cards: I18n.tr("Cards in a row, the picked one lifted"), grid: I18n.tr("Bigger cards in rows (↑ ↓ move a row)"), list: I18n.tr("One window per line, with its workspace"),
                    icons: I18n.tr("Big app icons, the picked window's title under them"), compact: I18n.tr("A slim pill of icons; the picked one opens up with its title"),
                    fullmaterial: I18n.tr("The whole screen: a Material surface with your windows as big cards in a grid"),
                    fullcards: I18n.tr("The whole screen: big cards in a row, the picked one forward and the rest set back"),
                    android: I18n.tr("Like Android's Recents: tall cards side by side, the app above each; swipe one up (or Delete) to close it") })[Settings.data.switcher.layout || "cards"] ?? ""
            icon: "view_quilt"
            target: Settings.data.switcher
            key: "layout"
            options: [{ value: "profiles", label: I18n.tr("Profiles"), advanced: true },
                { value: "cardpaper", label: "CardPaper", advanced: true }, { value: "stacked", label: I18n.tr("Stacked"), advanced: true },
                { value: "cards", label: I18n.tr("Cards") }, { value: "grid", label: I18n.tr("Grid") }, { value: "list", label: I18n.tr("List") }, { value: "icons", label: I18n.tr("Icons"), advanced: true },
                { value: "compact", label: I18n.tr("Compact"), advanced: true }, { value: "fullmaterial", label: I18n.tr("Full screen · Material"), advanced: true }, { value: "fullcards", label: I18n.tr("Full screen · Cards"), advanced: true },
                { value: "android", label: I18n.tr("Android (Recents)"), advanced: true }]
        }
        ChoiceRow {
            advanced: true
            title: I18n.tr("Style")
            subtitle: ({ tonal: I18n.tr("Material 3 tonal: the picked one tinted in your accent"), filled: I18n.tr("Material 3 filled: the picked one in your accent, solid"), outlined: I18n.tr("Material 3 outlined: see-through, outlined, the picked one in your accent") })[Settings.data.switcher.look || "tonal"] ?? ""
            icon: "style"
            target: Settings.data.switcher
            key: "look"
            segWidth: 100
            options: [{ value: "tonal", label: I18n.tr("Tonal") }, { value: "filled", label: I18n.tr("Filled") }, { value: "outlined", label: I18n.tr("Outlined") }]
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
