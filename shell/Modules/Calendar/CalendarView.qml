import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

ColumnLayout {
    spacing: Theme.sp4

    Rectangle {
        Layout.fillWidth: true
        implicitHeight: Math.max(Math.round(76 * Theme.scale), heading.implicitHeight + Theme.sp5)
        radius: Theme.rXxl
        bottomLeftRadius: Theme.rLg
        color: Theme.accentContainer
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: Theme.sp4
            anchors.rightMargin: Theme.sp4
            spacing: Theme.sp3
            Rectangle {
                implicitWidth: Theme.controlHeight
                implicitHeight: implicitWidth
                radius: width / 2
                color: Theme.accent
                FIcon { anchors.centerIn: parent; icon: "calendar_today"; color: Theme.onAccent }
            }
            FText {
                id: heading
                Layout.fillWidth: true
                text: I18n.locale.toString(month.selected, "ddd, MMM d")
                color: Theme.onAccentContainer
                font.pixelSize: Theme.fsXxl
                font.weight: Font.DemiBold
                elide: Text.ElideRight
            }
        }
    }

    MonthGrid {
        id: month
        Layout.fillWidth: true
    }

    Repeater {
        model: Events.on(month.selected)
        delegate: RowLayout {
            required property var modelData
            Layout.fillWidth: true
            Rectangle {
                implicitWidth: 4
                implicitHeight: Theme.fsMd
                radius: 2
                color: parent.modelData.color || Theme.accent
            }
            FText { text: Events.timeOf(parent.modelData); dim: true }
            FText {
                Layout.fillWidth: true
                text: parent.modelData.title
                wrapMode: Text.Wrap
            }
        }
    }
}
