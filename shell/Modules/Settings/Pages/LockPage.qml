import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Lock

CompactPage {
    id: page
    panes: [
        { value: "lock-screen", label: I18n.tr("Lock screen") },
        { value: "session", label: I18n.tr("Session") },
        { value: "fingerprint", label: I18n.tr("Fingerprint") },
        { value: "login", label: I18n.tr("Login") }
    ]
    title: I18n.tr("Lock & Login")
    subtitle: I18n.tr("The lock screen, fingerprints and login screen. Set idle timers in Power → Sleep.")
    readonly property var l: Settings.data.lock
    readonly property bool canArrange: !LoginLayout.shared || (LoginLayout.ready && !LoginLayout.locked)
    component LayoutSwitch: SwitchRow {
        required property var owner
        enabled: owner.canArrange
        target: LoginLayout.ready ? LoginLayout : owner.l
        onEdited: if (LoginLayout.ready) LoginLayout.save()
    }
    Group {
        pane: "lock-screen"
        title: I18n.tr("Lock screen")
        ChoiceRow {
            title: I18n.tr("Lock screen")
            subtitle: I18n.tr("What locks your session (idle timeout, Super+Alt+L, power menu)")
            icon: "lock"
            target: page.l
            key: "backend"
            segWidth: 112
            options: [{ value: "flamenco", label: I18n.tr("Flamenco") }, { value: "command", label: I18n.tr("Command") }]
        }

        Loader {
            Layout.fillWidth: true
            Layout.preferredHeight: active ? width * 0.625 : 0
            active: visible
            visible: page.l.backend === "flamenco"
            sourceComponent: LockSurface {}
        }
        SettingRow {
            visible: page.l.backend === "flamenco"
            title: I18n.tr("Drag widgets in the preview to move them")
            icon: "open_with"
            FButton {
                enabled: page.canArrange
                text: I18n.tr("Reset layout")
                onClicked: {
                    if (LoginLayout.ready)
                        LoginLayout.resetPositions();
                    else
                        page.l.widgetPositions = ({});
                }
            }
        }
        LayoutSwitch { owner: page; visible: page.l.backend === "flamenco"; title: I18n.tr("Clock and date"); icon: "schedule"; key: "showClock" }
        LayoutSwitch { owner: page; visible: page.l.backend === "flamenco"; title: I18n.tr("Status indicators"); icon: "wifi"; key: "showStatus" }
        LayoutSwitch { owner: page; visible: page.l.backend === "flamenco"; title: I18n.tr("Session buttons"); icon: "power_settings_new"; key: "showActions" }

        Repeater {
            model: page.l.backend === "flamenco" ? Quickshell.screens : []
            delegate: SettingRow {
                id: scaleRow
                required property var modelData
                readonly property string output: modelData.name
                title: I18n.tr("Lock screen scale") + " · " + output
                subtitle: modelData.model || ""
                icon: "zoom_in"
                FSlider {
                    width: Math.min(scaleRow.controlWidth, 260 * Theme.scale)
                    accessibleName: I18n.tr("Lock screen scale") + " " + output
                    from: 50
                    to: 150
                    stepSize: 5
                    value: page.l.screenScales[output] ?? 100
                    showValue: true
                    valueText: Math.round(value) + "%"
                    onMoved: v => {
                        const scales = Object.assign({}, page.l.screenScales);
                        scales[output] = Math.round(v);
                        page.l.screenScales = scales;
                    }
                }
            }
        }

        TextRow {
            visible: page.l.backend === "command"
            advanced: true
            title: I18n.tr("Lock command")
            subtitle: I18n.tr("Runs instead of the built-in lock, e.g. hyprlock or swaylock -f")
            icon: "terminal"
            target: page.l
            key: "command"
            placeholder: "hyprlock"
        }

        SettingRow {
            title: I18n.tr("Preview")
            subtitle: I18n.tr("Locks the screen now with the selected lock screen")
            icon: "visibility"
            FButton {
                text: I18n.tr("Lock now")
                icon: "lock"
                variant: "tonal"
                onClicked: Quickshell.execDetached([Paths.bin, "lock"])
            }
        }
    }

    Group {
        pane: "session"
        id: sess
        readonly property var c: Settings.data.session
        title: I18n.tr("Session")

        SwitchRow {
            title: I18n.tr("Welcome screen")
            subtitle: I18n.tr("A greeting with the date as you log in, then the desktop opens up (style in Appearance → Login & logout). Off: the desktop fades in.")
            icon: "waving_hand"
            target: sess.c
            key: "welcome"
        }
        SwitchRow {
            title: I18n.tr("Goodbye screen")
            subtitle: I18n.tr("Covers the screen with \"See you soon\" before logging out, restarting or shutting down. Off: the screen fades out.")
            icon: "logout"
            target: sess.c
            key: "goodbye"
        }
        ChoiceRow {
            visible: Niri.isNiri
            title: I18n.tr("Logging out")
            subtitle: sess.c.logout === "niri" ? I18n.tr("niri asks \"Exit niri?\" itself, with no goodbye screen first") : I18n.tr("Flamenco logs out right away (after the goodbye screen and the power menu's hold)")
            icon: "exit_to_app"
            target: sess.c
            key: "logout"
            segWidth: 130
            options: [{ value: "flamenco", label: I18n.tr("Flamenco") }, { value: "niri", label: I18n.tr("niri's own") }]
        }
        SwitchRow {
            title: I18n.tr("Slide in after logging in")
            subtitle: I18n.tr("The bar, then the dock, then desktop widgets glide into place")
            icon: "animation"
            target: sess.c
            key: "slideIn"
        }
        SliderRow { advanced: true; visible: sess.c.slideIn; title: I18n.tr("Slide speed"); subtitle: I18n.tr("How long each one takes"); icon: "speed"; target: sess.c; key: "slideDuration"; from: 200; to: 2500; stepSize: 50; suffix: " ms" }
        SliderRow { advanced: true; visible: sess.c.slideIn; title: I18n.tr("Gap between them"); subtitle: I18n.tr("0 slides them all at once"); icon: "timer"; target: sess.c; key: "slideStagger"; from: 0; to: 800; stepSize: 20; suffix: " ms" }
        SettingRow {
            title: I18n.tr("Preview")
            subtitle: I18n.tr("Plays it without logging out")
            icon: "play_circle"
            Row {
                spacing: 6
                FButton {
                    text: I18n.tr("Slide in")
                    icon: "animation"
                    variant: "tonal"
                    onClicked: {
                        Panels.settingsOpen = false;
                        SessionFx.previewReveal();
                    }
                }
                FButton { text: I18n.tr("Welcome"); icon: "login"; variant: "tonal"; onClicked: SessionFx.playIntro(true) }
                FButton { text: I18n.tr("Goodbye"); icon: "logout"; variant: "tonal"; onClicked: SessionFx.playOutro(I18n.tr("Logging out…"), null, true) }
            }
        }
    }

    Group {
        pane: "lock-screen"
        title: I18n.tr("Appearance")
        LayoutSwitch { owner: page; title: I18n.tr("Media controls on lock screen"); icon: "music_note"; key: "showMedia" }
        TextRow { title: I18n.tr("Avatar image"); subtitle: I18n.tr("Or choose a picture in Users"); icon: "account_circle"; target: Settings.data.general; key: "avatar"; placeholder: I18n.tr("~/.face") }
    }

    FingerprintSection { pane: "fingerprint" }

    LoginSection { property string pane: "login"; visible: page.activePane === pane }

}
