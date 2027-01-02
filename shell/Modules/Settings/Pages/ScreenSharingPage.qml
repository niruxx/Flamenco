import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// Screen sharing and the file picker, written to
// the active compositor's portal config. Apply restarts the portals, so
// the choice works right away: no logging out.
CompactPage {
    id: page
    panes: [
        { value: "screen-sharing", label: I18n.tr("Screen sharing") },
        { value: "file-picker", label: I18n.tr("File picker") }
    ]
    title: I18n.tr("Screen sharing & files")
    subtitle: I18n.tr("Apps share your screen and open file pickers through xdg-desktop-portal. Pick how screens are shared and which file picker apps get.")

    property var st: ({ installed: [], current: {}, packages: {} })
    property bool loaded: false
    property string status: ""

    // draft
    property string screenCast: ""             // the compositor's own backend; GNOME on niri
    property string fileChooser: ""
    property bool gtkUsePortal: false

    readonly property var sharers: Niri.compositor === "umbriel" ? [
        { value: "umbriel", label: "Umbriel", pkg: "xdg-desktop-portal-umbriel", icon: "select_window",
          note: I18n.tr("Umbriel's own portal; shares screens and windows.") }
    ] : Niri.bridged ? [
        { value: "wlr", label: "wlroots", pkg: "xdg-desktop-portal-wlr", icon: "select_window",
          note: I18n.tr("The portal for wlroots compositors; shares screens.") }
    ] : Niri.hyprland ? [
        { value: "hyprland", label: I18n.tr("Hyprland"), pkg: "xdg-desktop-portal-hyprland", icon: "select_window",
          note: I18n.tr("Hyprland's own portal; shares screens and windows.") }
    ] : [
        { value: "gnome", label: I18n.tr("GNOME"), pkg: "xdg-desktop-portal-gnome", icon: "select_window",
          note: I18n.tr("Whole screens and single windows, with GNOME's own picker. Pulls in some GNOME libraries.") }
    ]
    // Umbriel's portal has no file picker of its own, so GTK's is a choice there.
    // KDE's isn't offered on niri. Any other installed FileChooser portal is included too.
    readonly property var pickers: {
        const known = (Niri.compositor === "umbriel" ? [
            { value: "gtk", label: "GTK", pkg: "xdg-desktop-portal-gtk", note: I18n.tr("GTK's dialog, the default on Umbriel.") }
        ] : []).concat([
            { value: "gnome", label: I18n.tr("GNOME"), pkg: "xdg-desktop-portal-gnome", note: I18n.tr("GNOME's dialog (pulls in GNOME libraries).") }
        ], Niri.isNiri ? [] : [
            { value: "kde", label: I18n.tr("KDE"), pkg: "xdg-desktop-portal-kde", note: I18n.tr("KDE's Qt dialog with Dolphin-style places.") }
        ]);
        const seen = known.map(p => p.value);
        const extras = (st.installed ?? []).filter(p =>
            p.interfaces && p.interfaces.includes("FileChooser") &&
            !seen.includes(p.name) && !(p.name === "kde" && Niri.isNiri)
        ).map(p => ({
            value: p.name,
            label: p.name,
            pkg: (st.packages && st.packages[p.name]) || ("xdg-desktop-portal-" + p.name),
            note: p.note || I18n.tr("XDG portal file chooser backend.")
        }));
        return known.concat(extras);
    }

    readonly property var names: st.installed.map(p => p.name)
    readonly property var picker: pickers.find(p => p.value === fileChooser) ?? null
    readonly property bool pickerMissing: !!picker && !names.includes(picker.value)
    readonly property string requiredSharer: sharers[0].value
    readonly property bool ready: screenCast === requiredSharer && names.includes(requiredSharer) && (!fileChooser || names.includes(fileChooser))

    property var savedApps: []
    property string shareStatus: ""
    property bool sharesLoaded: false

    function load() {
        if (!shares.running && !revoker.running) {
            shareStatus = "";
            shares.running = true;
        }
        if (!getter.running)
            getter.running = true;
    }

    function apply() {
        if (!loaded || !ready || applier.running)
            return;
        const fallback = names.includes("gtk") ? "gtk" : (fileChooser || "gtk");
        const spec = {
            default: fallback, ScreenCast: screenCast, Screenshot: screenCast, FileChooser: fileChooser,
            gtkUsePortal: gtkUsePortal
        };
        status = I18n.tr("Applying and restarting the portals…");
        applier.command = [Paths.bin, "portals", "apply", "--json", JSON.stringify(spec)];
        applier.running = true;
    }

    function install(pkgs) {
        installer.command = Paths.termHold("sudo pacman -S --needed " + pkgs.join(" "));
        installer.running = true;
    }

    Component.onCompleted: load()

    Process {
        id: getter
        command: [Paths.bin, "portals", "get"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const d = JSON.parse(text);
                    page.st = d;
                    const cast = d.current.ScreenCast ?? "";
                    page.screenCast = cast === page.requiredSharer ? cast : "";
                    const chooser = d.current.FileChooser ?? "";
                    page.fileChooser = chooser === "kde" && Niri.isNiri ? "" : chooser;
                    page.gtkUsePortal = d.gtkUsePortal ?? false;
                    page.loaded = true;
                } catch (e) {
                    page.status = I18n.tr("Couldn't read the portal setup");
                }
            }
        }
    }

    Process {
        id: applier
        stdout: StdioCollector {
            onStreamFinished: {
                const t = text.trim().split("\n").pop() || "";
                page.status = t.indexOf("ready now") >= 0 ? I18n.tr("Done: you can share your screen now. Apps that were already open pick it up the next time they ask.") : t.replace(/^portals: /, "");
            }
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) page.status = text.trim().split("\n").pop().replace(/^flamenco: /, "")
        }
        onExited: page.load()
    }

    // the terminal for installing: look again once it's closed
    Process {
        id: installer
        onExited: page.load()
    }

    // ── screen sharing ──
    Group {
        pane: "screen-sharing"
        title: I18n.tr("Screen sharing")

        Repeater {
            model: page.sharers
            SettingRow {
                id: sh
                required property var modelData
                readonly property bool installed: page.names.includes(modelData.value)
                readonly property bool chosen: page.screenCast === modelData.value
                readonly property bool inUse: (page.st.current.ScreenCast ?? "") === modelData.value
                title: modelData.label + (inUse ? I18n.tr("  ✓ in use") : "")
                subtitle: modelData.note + (installed ? "" : I18n.tr(" Not installed (") + modelData.pkg + ").")
                icon: chosen ? "radio_button_checked" : "radio_button_unchecked"
                Row {
                    spacing: 6
                    FButton {
                        visible: !sh.installed
                        text: I18n.tr("Install")
                        variant: "tonal"
                        disabled: installer.running
                        onClicked: page.install([sh.modelData.pkg])
                    }
                    FButton {
                        visible: sh.installed
                        text: sh.chosen ? I18n.tr("Selected") : I18n.tr("Select")
                        variant: sh.chosen ? "outlined" : "tonal"
                        disabled: sh.chosen
                        onClicked: page.screenCast = sh.modelData.value
                    }
                }
            }
        }
    }

    Process {
        id: shares
        command: [Paths.bin, "portals", "shares"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.savedApps = JSON.parse(text);
                    page.sharesLoaded = true;
                } catch (e) {
                    page.savedApps = [];
                    page.sharesLoaded = false;
                    page.shareStatus = I18n.tr("Couldn’t load saved screen choices. Try refreshing.");
                }
            }
        }
    }

    Process {
        id: revoker
        onExited: code => {
            page.shareStatus = code === 0 ? I18n.tr("Saved choices cleared. Quit and reopen the app before sharing again.")
                                         : I18n.tr("Couldn’t clear all saved choices. Try again.");
            shares.running = true;
        }
    }

    Group {
        pane: "screen-sharing"
        title: I18n.tr("Saved screen choices")
        SettingRow {
            title: I18n.tr("Ask again when sharing")
            subtitle: I18n.tr("Revoke an app’s saved screens and windows so the portal asks again next time. Active shares continue.")
            icon: "screen_share"
            FIconButton {
                icon: "refresh"
                disabled: shares.running || revoker.running
                onClicked: {
                    page.shareStatus = "";
                    shares.running = true;
                }
            }
        }
        Repeater {
            model: page.savedApps
            SettingRow {
                id: appRow
                required property string modelData
                title: modelData || I18n.tr("Unidentified apps")
                subtitle: modelData ? "" : I18n.tr("Revoking clears choices for all apps without an ID.")
                FButton {
                    text: I18n.tr("Revoke")
                    variant: "outlined"
                    disabled: shares.running || revoker.running
                    onClicked: {
                        revoker.command = [Paths.bin, "portals", "revoke-share", appRow.modelData];
                        revoker.running = true;
                    }
                }
            }
        }
        FText {
            Layout.fillWidth: true
            text: page.shareStatus || (page.sharesLoaded && !page.savedApps.length ? I18n.tr("No saved screen choices.") : "")
            visible: text !== ""
            dim: true
            wrapMode: Text.Wrap
        }
    }

    // ── file picker ──
    Group {
        pane: "file-picker"
        title: I18n.tr("File picker")

        SettingRow {
            id: pickerRow
            title: I18n.tr("File picker")
            subtitle: page.picker ? page.picker.note + (page.names.includes(page.picker.value) ? "" : I18n.tr(" Not installed (") + page.picker.pkg + ").")
                : I18n.tr("Open / save dialogs in Flatpaks, browsers and other portal-aware apps")
            icon: "folder_open"
            Flow {
                width: Math.min(pickerRow.controlWidth, pickerDropdown.implicitWidth + (page.pickerMissing ? installPicker.implicitWidth + spacing : 0))
                spacing: Theme.sp2
                FDropdown {
                    id: pickerDropdown
                    implicitWidth: 240
                    width: Math.min(implicitWidth, parent.width)
                    options: page.pickers.map(p => ({ value: p.value, label: p.label + (page.names.includes(p.value) ? "" : I18n.tr(" (not installed)")) }))
                    current: page.fileChooser
                    placeholder: Niri.compositor === "umbriel" ? I18n.tr("System default") : I18n.tr("Same as screen sharing")
                    onSelected: v => page.fileChooser = v
                }
                FButton {
                    id: installPicker
                    width: Math.min(implicitWidth, parent.width)
                    visible: page.pickerMissing
                    text: I18n.tr("Install")
                    variant: "tonal"
                    disabled: installer.running
                    onClicked: page.install([page.picker.pkg])
                }
            }
        }

        SettingRow {
            title: I18n.tr("Use it in every GTK app")
            subtitle: I18n.tr("Route regular GTK apps through the selected file picker. Click Apply, then sign in again. Qt apps keep their own file dialogs.")
            icon: "select_all"
            FSwitch {
                checked: page.gtkUsePortal
                onToggled: c => page.gtkUsePortal = c
            }
        }
    }

    Flow {
        id: actions
        Layout.fillWidth: true
        spacing: Theme.sp2
        FButton {
            width: Math.min(implicitWidth, actions.width)
            text: I18n.tr("Apply")
            icon: "check"
            disabled: applier.running || !page.loaded || !page.ready
            onClicked: page.apply()
        }
        FIconButton {
            icon: "refresh"
            onClicked: page.load()
        }
        // what's actually serving screen sharing, and the portals' logs (for a frozen or failing share)
        FButton {
            width: Math.min(implicitWidth, actions.width)
            text: I18n.tr("Diagnose")
            icon: "troubleshoot"
            variant: "text"
            onClicked: Paths.start(Paths.termHold(Paths.shellQuote(Paths.bin) + " portals diagnose"))
        }
    }
    FText {
        Layout.fillWidth: true
        visible: text !== ""
        text: page.status
        dim: true
        wrapMode: Text.Wrap
    }
}
