import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// The settings that make things easier to see, read and follow, in one place.
Page {
    id: page
    compactSettings: true
    title: I18n.tr("Accessibility")
    subtitle: I18n.tr("Bigger text, stronger contrast and calmer animations.")
    readonly property var a: Settings.data.appearance

    Group {
        title: I18n.tr("Seeing")
        ChoiceRow {
            title: I18n.tr("Text size")
            subtitle: I18n.tr("Flamenco's text, and GTK apps' too")
            icon: "format_size"
            target: page.a
            key: "textScale"
            segWidth: 72
            options: [{ value: 1, label: "100%" }, { value: 1.1, label: "110%" }, { value: 1.2, label: "120%" }, { value: 1.3, label: "130%" }]
            onEdited: Quickshell.execDetached(["gsettings", "set", "org.gnome.desktop.interface", "text-scaling-factor", String(page.a.textScale)])
        }
        SettingRow {
            title: I18n.tr("Everything bigger")
            subtitle: I18n.tr("Buttons, icons and spacing as well as text")
            icon: "zoom_in"
            FButton { text: I18n.tr("Interface scale"); variant: "tonal"; onClicked: Panels.findSetting("appearance", "Scale") }
        }
        SwitchRow { title: I18n.tr("High contrast"); subtitle: I18n.tr("White or black text, visible outlines and no see-through panels"); icon: "contrast"; target: page.a; key: "highContrast" }
        SliderRow { visible: Settings.data.apps.cursorTheme !== ""; title: I18n.tr("Pointer size"); icon: "arrow_selector_tool"; target: Settings.data.apps; key: "cursorSize"; from: 16; to: 64; stepSize: 4; suffix: "px" }
        SettingRow {
            title: I18n.tr("Warmer colors at night")
            icon: "nightlight"
            FButton { text: I18n.tr("Night light"); variant: "tonal"; onClicked: Panels.settingsPage = "night" }
        }
    }

    Group {
        title: I18n.tr("Movement")
        SettingRow {
            title: I18n.tr("Motion")
            subtitle: motion.current === "off" ? I18n.tr("Everything changes at once") : motion.current === "reduced" ? I18n.tr("Things fade instead of moving") : I18n.tr("Panels and buttons move and spring")
            icon: "animation"
            PanePicker {
                id: motion
                implicitWidth: Math.round(300 * Theme.scale)
                options: [{ value: "full", label: I18n.tr("Full") }, { value: "reduced", label: I18n.tr("Reduced") }, { value: "off", label: I18n.tr("Off") }]
                current: page.a.animSpeed <= 0 ? "off" : page.a.motionStyle === "minimal" ? "reduced" : "full"
                onSelected: v => {
                    if (v === "off") {
                        page.a.animSpeed = 0;
                        return;
                    }
                    if (page.a.animSpeed <= 0)
                        page.a.animSpeed = 1;
                    if (v === "reduced")
                        page.a.motionStyle = "minimal";
                    else if (page.a.motionStyle === "minimal")
                        page.a.motionStyle = "expressive";
                }
            }
        }
    }

    Group {
        title: I18n.tr("Typing and pointing")
        SettingRow {
            title: I18n.tr("Key repeat")
            subtitle: I18n.tr("How long a key is held before it repeats, and how fast")
            icon: "keyboard"
            FButton { text: I18n.tr("Keyboard"); variant: "tonal"; onClicked: Panels.settingsPage = "keyboard" }
        }
        SettingRow {
            title: I18n.tr("Pointer speed")
            subtitle: I18n.tr("Speed, acceleration, left-handed buttons and tap to click")
            icon: "mouse"
            FButton { text: I18n.tr("Mouse & Touchpad"); variant: "tonal"; onClicked: Panels.settingsPage = "pointer" }
        }
    }
}
