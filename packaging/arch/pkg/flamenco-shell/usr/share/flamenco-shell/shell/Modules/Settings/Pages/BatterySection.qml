import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Settings → Bar → Battery: the indicator's theme, picked from live previews,
// and how it's colored. The previews show your battery as it is (or a sample
// on a computer without one); "Preview" tries other levels and charging.
Group {
    id: root
    title: I18n.tr("Battery")
    readonly property var b: Settings.data.bar
    readonly property var themes: [
        { value: "battery", label: I18n.tr("Battery") }, { value: "pill", label: I18n.tr("Capsule") }, { value: "outline", label: I18n.tr("Outline") },
        { value: "cells", label: I18n.tr("Cells") }, { value: "vertical", label: I18n.tr("Upright") }, { value: "ring", label: I18n.tr("Ring") },
        { value: "icon", label: I18n.tr("Symbol") }, { value: "dot", label: I18n.tr("Dot") }, { value: "line", label: I18n.tr("Line") }, { value: "text", label: I18n.tr("Text") }
    ]
    // what the previews show
    property string sample: "live"             // live | low | half | charging
    readonly property real demoPct: sample === "low" ? 9 : sample === "half" ? 52 : sample === "charging" ? 71 : Power.hasBattery ? Power.percent : 76
    readonly property bool demoCharging: sample === "charging" || sample === "live" && Power.charging

    SettingRow {
        title: I18n.tr("Preview")
        subtitle: Power.hasBattery ? I18n.tr("The previews show your battery now, or try a level") : I18n.tr("No battery here: the previews show a sample")
        icon: "preview"
        FSegmented {
            implicitWidth: 360
            options: [{ value: "live", label: Power.hasBattery ? I18n.tr("Now") : I18n.tr("Sample") }, { value: "half", label: I18n.tr("Half") }, { value: "low", label: I18n.tr("Low") }, { value: "charging", label: I18n.tr("Charging") }]
            current: root.sample
            onSelected: v => root.sample = v
        }
    }

    PreviewGrid {
        choices: root.themes
        percent: root.demoPct
        charging: root.demoCharging
        animate: root.b.batteryChargeAnim && (root.sample === "charging" || Power.activelyCharging)
    }

    component PreviewGrid: Item {
        id: grid
        required property var choices
        required property real percent
        required property bool charging
        required property bool animate
        property bool effects: false
        readonly property var b: Settings.data.bar
        readonly property string key: effects ? "batteryChargeEffect" : "batteryStyle"
        Layout.fillWidth: true
        Layout.leftMargin: Theme.sp4
        Layout.rightMargin: Theme.sp4
        Layout.bottomMargin: Theme.sp3
        implicitHeight: tiles.implicitHeight

        Flow {
            id: tiles
            width: parent.width
            spacing: Theme.sp2
            readonly property int cols: Math.max(2, Math.floor((width + spacing) / (128 + spacing)))
            readonly property real tileW: (width - spacing * (cols - 1)) / cols

            Repeater {
                model: grid.choices
                Rectangle {
                    id: tile
                    required property var modelData
                    readonly property bool on: grid.b[grid.key] === modelData.value
                    width: tiles.tileW
                    height: 92
                    radius: Theme.rLg
                    color: on ? Theme.alpha(Theme.accent, 0.16) : Theme.alpha(Theme.text, 0.04)
                    border.width: on ? 2 : 1
                    border.color: on ? Theme.accent : Theme.alpha(Theme.text, 0.08)
                    Behavior on color { CAnim {} }

                    // a strip of bar behind the preview
                    Rectangle {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: 12
                        width: parent.width - 24
                        height: Theme.barItem
                        radius: height / 2
                        color: Theme.alpha(Theme.bg, 0.7)
                        BatteryGlyph {
                            anchors.centerIn: parent
                            percent: grid.percent
                            charging: grid.charging
                            theme: grid.effects ? grid.b.batteryStyle : tile.modelData.value
                            chargeEffect: grid.effects ? tile.modelData.value : grid.b.batteryChargeEffect
                            colors: grid.b.batteryColors || "theme"
                            showPercent: grid.b.batteryPercent ?? true
                            low: grid.b.batteryLow || 15
                            animate: grid.animate
                        }
                    }
                    Row {
                        anchors.horizontalCenter: parent.horizontalCenter
                        anchors.bottom: parent.bottom
                        anchors.bottomMargin: 12
                        spacing: 4
                        FIcon {
                            visible: tile.on
                            anchors.verticalCenter: parent.verticalCenter
                            icon: "check_circle"
                            size: 15
                            fill: 1
                            color: Theme.accent
                        }
                        FText {
                            anchors.verticalCenter: parent.verticalCenter
                            text: tile.modelData.label
                            font.pixelSize: Theme.fsSm
                            font.weight: tile.on ? Font.Bold : Font.Normal
                            color: tile.on ? Theme.accent : Theme.text
                        }
                    }
                    StateLayer {
                        radius: parent.radius
                        onClicked: grid.b[grid.key] = tile.modelData.value
                    }
                }
            }
        }
    }

    ChoiceRow {
        title: I18n.tr("Colors")
        subtitle: root.b.batteryColors === "level" ? I18n.tr("Green when full, amber halfway, red when low") : root.b.batteryColors === "mono" ? I18n.tr("The bar's text color; red only when low") : I18n.tr("Your accent color; red when low, green while charging")
        icon: "palette"
        target: root.b
        key: "batteryColors"
        segWidth: 110
        options: [{ value: "theme", label: I18n.tr("Accent") }, { value: "level", label: I18n.tr("By level") }, { value: "mono", label: I18n.tr("Plain") }]
    }
    SwitchRow { title: I18n.tr("Show the percent"); icon: "percent"; target: root.b; key: "batteryPercent" }
    SliderRow { title: I18n.tr("Low battery"); subtitle: I18n.tr("Turns red at this level"); icon: "battery_alert"; target: root.b; key: "batteryLow"; from: 5; to: 40; stepSize: 1; suffix: "%" }
    SwitchRow { title: I18n.tr("Blink when nearly empty"); subtitle: I18n.tr("Five points below low, while not charging"); icon: "emergency_home"; target: root.b; key: "batteryBlink" }

    Group {
        title: I18n.tr("Charging Animation")
        SwitchRow {
            title: I18n.tr("Animate while charging")
            subtitle: I18n.tr("Preview each effect at 71% charge")
            icon: "bolt"
            target: root.b
            key: "batteryChargeAnim"
        }
        PreviewGrid {
            effects: true
            percent: 71
            charging: true
            animate: root.b.batteryChargeAnim
            choices: [
                { value: "classic", label: I18n.tr("Classic") },
                { value: "line", label: I18n.tr("Line") },
                { value: "pulse", label: I18n.tr("Pulse") },
                { value: "dots", label: I18n.tr("Dots") }
            ]
        }
    }
}
