import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

Group {
    id: page
    readonly property var o: Settings.data.overview
    title: I18n.tr("Super key")
    SettingRow {
        title: I18n.tr("Tap Super to open")
        subtitle: I18n.tr("Tap Meta (Super) alone. Other Meta shortcuts still work.")
        icon: "keyboard_command_key"
        FSegmented {
            implicitWidth: 330
            options: [
                { value: "launcher", label: I18n.tr("App launcher") },
                { value: "overview", label: I18n.tr("Flamenco overview") },
                { value: "off", label: I18n.tr("Off") }
            ]
            current: page.o.superKeyAction
            onSelected: v => {
                page.o.superKeyAction = v;
                if (v === "overview")
                    page.o.enabled = true;
            }
        }
    }
    SliderRow {
        visible: page.o.superKeyAction !== "off" && !SuperKey.nativeBinding
        title: I18n.tr("Longest tap")
        subtitle: I18n.tr("Holding Super longer than this doesn't open it")
        icon: "timer"
        target: page.o
        key: "superHold"
        from: 0.2
        to: 1.5
        stepSize: 0.1
        suffix: " s"
    }
    SettingRow {
        visible: page.o.superKeyAction !== "off"
        title: SuperKey.status === "ready" ? I18n.tr("Working") : SuperKey.status === "permission" ? I18n.tr("Needs keyboard access") : SuperKey.status === "no-keyboard" ? I18n.tr("No keyboard found") : SuperKey.status === "failed" ? I18n.tr("Stopped, restarting…") : I18n.tr("Starting…")
        subtitle: SuperKey.status === "permission"
            ? "This compositor lacks native Meta tap support. Flamenco reads the keyboard itself for this, which needs the input group. Note that being in it lets any program you run read the keyboard."
            : SuperKey.status === "ready" ? "Tap Super to try it" : SuperKey.status === "no-keyboard" ? "Plug one in; it's picked up within a few seconds" : ""
        icon: SuperKey.status === "ready" ? "check_circle" : SuperKey.status === "permission" ? "lock" : "info"
        FButton {
            visible: SuperKey.status === "permission"
            text: I18n.tr("Join the input group")
            variant: "tonal"
            icon: "terminal"
            onClicked: Quickshell.execDetached(Paths.termHold('sudo usermod -aG input "$USER" && echo && echo "Done. Log out and back in for it to take effect."'))
        }
    }
}
