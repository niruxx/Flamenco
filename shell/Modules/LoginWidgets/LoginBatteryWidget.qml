import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Battery level and whether it's charging.
LoginWidgetCard {
    id: root

    required property var widget
    property bool editing: false

    ColumnLayout {
        width: 200
        spacing: Theme.sp2

        RowLayout {
            spacing: Theme.sp2
            FIcon {
                icon: Power.hasBattery ? Power.icon : "battery_unknown"
                size: 32
                fill: 1
                rotation: 90
                color: Power.hasBattery && Power.percent <= 15 && !Power.charging ? Theme.error : Theme.accent
            }
            FText {
                text: Power.hasBattery ? Power.percent + "%" : I18n.tr("No battery")
                font.pixelSize: Power.hasBattery ? Theme.fsXxl : Theme.fsLg
                font.weight: Font.Bold
            }
        }

        Rectangle {
            visible: Power.hasBattery
            Layout.fillWidth: true
            implicitHeight: 8
            radius: 4
            color: Theme.alpha(Theme.surfaceHighest, 0.9)
            Rectangle {
                width: parent.width * Power.percent / 100
                height: parent.height
                radius: 4
                color: Power.percent <= 15 && !Power.charging ? Theme.error : Theme.accent
                Behavior on width { Anim {} }
            }
        }

        FText {
            visible: Power.hasBattery
            text: Power.charging ? I18n.tr("Charging") : I18n.tr("On battery")
            dim: true
        }
    }
}
