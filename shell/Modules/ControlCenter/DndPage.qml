import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Control center → Do not disturb: on / off, for a while, or at the same times every day.
DetailPage {
    id: page
    title: I18n.tr("Do not disturb")
    readonly property var n: Settings.data.notifications
    headerExtra: FIconButton {
        icon: "tune"
        size: 30
        accessibleName: I18n.tr("Settings")
        onClicked: Panels.openSettings("notifications")
    }

    Rectangle {
        Layout.fillWidth: true
        implicitHeight: Math.round(64 * Theme.scale)
        radius: Theme.rLg
        color: Notifs.dnd ? Theme.accentContainer : Theme.alpha(Theme.text, 0.05)
        Behavior on color { CAnim {} }
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: Theme.sp4
            anchors.rightMargin: Theme.sp3
            spacing: Theme.sp3
            FIcon { icon: "do_not_disturb_on"; size: 26; fill: Notifs.dnd ? 1 : 0; color: Notifs.dnd ? Theme.accent : Theme.textDim }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                FText { Layout.fillWidth: true; text: Notifs.dnd ? I18n.tr("On") : I18n.tr("Off"); font.weight: Font.Bold }
                FText { Layout.fillWidth: true; visible: text !== I18n.tr("On") && text !== I18n.tr("Off"); text: Notifs.dndStatus; dim: true; font.pixelSize: Theme.fsSm; elide: Text.ElideRight }
            }
            FSwitch {
                checked: Notifs.dnd
                onToggled: c => Notifs.setDnd(c)
            }
        }
    }

    FText { Layout.topMargin: Theme.sp2; text: I18n.tr("Turn on for"); dim: true; font.pixelSize: Theme.fsSm; font.weight: Font.Bold }
    GridLayout {
        Layout.fillWidth: true
        columns: 2
        rowSpacing: Theme.sp2
        columnSpacing: Theme.sp2
        Repeater {
            model: [
                { label: I18n.tr("30 minutes"), minutes: 30 },
                { label: I18n.tr("1 hour"), minutes: 60 },
                { label: I18n.tr("3 hours"), minutes: 180 },
                { label: I18n.tr("Until tomorrow"), minutes: 0 }
            ]
            FButton {
                required property var modelData
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                variant: "tonal"
                text: modelData.label
                onClicked: Notifs.setDnd(true, modelData.minutes || Notifs.untilMorning())
            }
        }
    }

    FText { Layout.topMargin: Theme.sp2; text: I18n.tr("Schedule"); dim: true; font.pixelSize: Theme.fsSm; font.weight: Font.Bold }
    FSegmented {
        Layout.fillWidth: true
        options: [{ value: "off", label: I18n.tr("Manual") }, { value: "custom", label: page.n.dndFrom + " → " + page.n.dndTo }]
        current: page.n.dndSchedule
        onSelected: v => page.n.dndSchedule = v
    }
}
