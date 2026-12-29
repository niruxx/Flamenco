import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    panes: [
        { value: "launcher", label: I18n.tr("Launcher") },
        { value: "search", label: I18n.tr("Search") },
        { value: "clipboard", label: I18n.tr("Clipboard") }
    ]
    title: I18n.tr("Launcher")
    subtitle: I18n.tr("Browse apps alphabetically or type to search. Type  =  for the calculator,  >  to run a command,  ;  for clipboard history, or  /  for files.")
    readonly property var l: Settings.data.launcher

    Group {
        pane: "launcher"
        title: I18n.tr("Flamenco Launcher")
        DropdownRow {
            title: I18n.tr("Position")
            subtitle: I18n.tr("Choose where the app finder opens on screen")
            icon: "open_with"
            target: page.l
            key: "placement"
            options: [{ value: "center", label: I18n.tr("Screen center") }, { value: "bar", label: I18n.tr("By the bar") },
                { value: "top-left", label: I18n.tr("Top left") }, { value: "top", label: I18n.tr("Top center") }, { value: "top-right", label: I18n.tr("Top right") },
                { value: "bottom-left", label: I18n.tr("Bottom left") }, { value: "bottom", label: I18n.tr("Bottom center") }, { value: "bottom-right", label: I18n.tr("Bottom right") }]
        }
        SwitchRow { title: I18n.tr("Start menu"); subtitle: I18n.tr("A floating card with search on top, and your account and the power button below"); icon: "web_asset"; target: page.l; key: "startMenu" }
        SliderRow { advanced: true; title: I18n.tr("Width"); icon: "width"; target: page.l; key: "width"; from: 420; to: 960; stepSize: 4; suffix: "px" }
        SettingRow {
            title: I18n.tr("Preview")
            icon: "visibility"
            FButton {
                text: I18n.tr("Open launcher")
                variant: "tonal"
                icon: "apps"
                onClicked: Panels.open("launcher", "")
            }
        }
    }

    Group {
        pane: "search"
        title: I18n.tr("Search")
        ChoiceRow {
            title: I18n.tr("View")
            subtitle: (page.l.view || "list") === "grid" ? I18n.tr("Apps as a grid with categories until you type, then the list of results") : I18n.tr("List with categories and sorting. Drag one app onto another to create a folder.")
            icon: "apps"
            target: page.l
            key: "view"
            segWidth: 100
            options: [{ value: "list", label: I18n.tr("List"), icon: "view_list" }, { value: "grid", label: I18n.tr("Grid"), icon: "grid_view" }]
        }
        SettingRow {
            title: I18n.tr("Pinned apps")
            subtitle: (page.l.pinned || []).length ? (page.l.pinned || []).map(id => Apps.all.find(e => e.id === id)?.name ?? id).join(", ") + I18n.tr(". Shown in the Pinned filter") : I18n.tr("Alt+P in the launcher pins an app, as does its right-click menu; the default order puts pins first")
            icon: "keep"
            FButton { visible: (page.l.pinned || []).length > 0; text: I18n.tr("Unpin all"); variant: "text"; onClicked: page.l.pinned = [] }
        }
        SwitchRow { title: I18n.tr("Open windows"); subtitle: I18n.tr("Typing finds windows by title or app, Enter switches to it"); icon: "select_window"; target: page.l; key: "searchWindows" }
        SwitchRow { title: I18n.tr("Settings"); subtitle: I18n.tr("Flamenco's pages and options, Enter opens it"); icon: "settings"; target: page.l; key: "searchSettings" }
        SwitchRow { title: I18n.tr("Session actions"); subtitle: I18n.tr("Lock, suspend, hibernate; log out, restart and shut down open the power menu to confirm"); icon: "power_settings_new"; target: page.l; key: "searchSession" }
        SwitchRow { title: I18n.tr("Files"); subtitle: I18n.tr("Type / and a name to find files and folders in your home folder (instant with plocate)"); icon: "folder_open"; target: page.l; key: "files" }
        SwitchRow { title: I18n.tr("Web search"); subtitle: I18n.tr("\"Search the web for …\" last in the results"); icon: "travel_explore"; target: page.l; key: "webSearch" }
        DropdownRow {
            visible: page.l.webSearch
            title: I18n.tr("Search engine")
            icon: "public"
            target: page.l
            key: "webEngine"
            options: [{ value: "duckduckgo", label: I18n.tr("DuckDuckGo") }, { value: "google", label: I18n.tr("Google") }, { value: "bing", label: I18n.tr("Bing") },
                { value: "brave", label: I18n.tr("Brave Search") }, { value: "startpage", label: I18n.tr("Startpage") }, { value: "ecosia", label: I18n.tr("Ecosia") }]
        }
    }

    Group {
        pane: "search"
        title: I18n.tr("Behaviour")
        SliderRow { advanced: true; title: I18n.tr("Visible results"); icon: "format_list_numbered"; target: page.l; key: "maxResults"; from: 4; to: 14; stepSize: 1 }
        SwitchRow { title: I18n.tr("Calculator"); icon: "calculate"; target: page.l; key: "calculator" }
        SwitchRow { title: I18n.tr("Clipboard in the launcher"); subtitle: I18n.tr("Type ; to search the clipboard history"); icon: "content_paste"; target: page.l; key: "clipboard" }
        SwitchRow { title: I18n.tr("Emoji"); subtitle: I18n.tr("Type : and a name, Enter copies it. Recently used come first."); icon: "mood"; target: page.l; key: "emoji" }
        SwitchRow { title: I18n.tr("Colors"); subtitle: I18n.tr("Type # for a color picker on screen, or # and a hex code for its RGB and HSL"); icon: "palette"; target: page.l; key: "colors" }
        TextRow {
            advanced: true
            title: I18n.tr("Terminal")
            subtitle: I18n.tr("Used for terminal apps and > commands")
            icon: "terminal"
            target: Settings.data.general
            key: "terminal"
            placeholder: I18n.tr("kitty")
            // Super+T and Super+Return open it too
            onEdited: if (Settings.data.general.terminal.trim()) Quickshell.execDetached([Paths.bin, "terminal", "set", Settings.data.general.terminal.trim(), "--no-settings"])
        }
    }

    Group {
        pane: "clipboard"
        title: I18n.tr("Clipboard history")
        SettingRow {
            title: !Clipboard.available ? I18n.tr("Needs cliphist and wl-clipboard") : Clipboard.othersWatching ? I18n.tr("Recorded by something else") : Clipboard.watching ? I18n.tr("Recording") : I18n.tr("Off")
            subtitle: !Clipboard.available ? "sudo pacman -S cliphist wl-clipboard" : Clipboard.othersWatching ? I18n.tr("A wl-paste … cliphist store started elsewhere (your compositor config) keeps it") : Clipboard.entries.length + " " + I18n.tr("items")
            icon: "content_paste"
            FButton {
                text: I18n.tr("Open")
                variant: "tonal"
                disabled: !Clipboard.available
                onClicked: {
                    Panels.settingsOpen = false;
                    Panels.open("clipboard", "");
                }
            }
        }
        SwitchRow {
            visible: !Clipboard.othersWatching
            title: I18n.tr("Keep a clipboard history")
            subtitle: I18n.tr("Record copied text and images with cliphist")
            icon: "history"
            target: Settings.data.clipboard
            key: "watch"
        }
        SwitchRow {
            title: I18n.tr("Show clipboard icon in the bar")
            subtitle: I18n.tr("Hiding the icon keeps the shortcut available.")
            icon: "content_paste"
            target: Settings.data.clipboard
            key: "showBarIcon"
        }
        SettingRow {
            id: clipboardKeys
            property string warning: ""
            title: I18n.tr("Clipboard history shortcut")
            icon: "keyboard"
            subtitle: warning || Keyboard.status || I18n.tr("Click to record a shortcut. Press Esc to cancel.")
            onVisibleChanged: if (visible) Keyboard.load()
            Component.onCompleted: if (visible) Keyboard.load()

            RowLayout {
                enabled: Keyboard.bindingsLoaded
                FKeyRecorder {
                    implicitWidth: recording ? 300 : 200
                    value: Keyboard.clipboardShortcut?.key ?? ""
                    onRecorded: combo => clipboardKeys.warning = Keyboard.setClipboardKey(combo)
                }
                FIconButton {
                    icon: "close"
                    accessibleName: I18n.tr("Clear clipboard shortcut")
                    disabled: !Keyboard.clipboardShortcut
                    onClicked: clipboardKeys.warning = Keyboard.setClipboardKey("")
                }
            }
        }
        SliderRow { title: I18n.tr("Items to keep"); icon: "format_list_numbered"; target: Settings.data.clipboard; key: "maxItems"; from: 50; to: 2000; stepSize: 50 }
        SettingRow {
            title: I18n.tr("Clear the history")
            subtitle: I18n.tr("Removes everything cliphist has kept")
            icon: "delete_sweep"
            FButton {
                id: clearBtn
                property bool sure: false
                text: sure ? I18n.tr("Clear all?") : I18n.tr("Clear")
                variant: sure ? "filled" : "tonal"
                disabled: Clipboard.entries.length === 0
                onClicked: {
                    if (sure) {
                        Clipboard.wipe();
                        sure = false;
                    } else {
                        sure = true;
                    }
                }
            }
        }
    }
}
