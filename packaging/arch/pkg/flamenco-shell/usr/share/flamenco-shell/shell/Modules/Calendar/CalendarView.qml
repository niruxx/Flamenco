import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

ColumnLayout {
    spacing: Theme.sp2

    MonthGrid {
        id: month
        Layout.fillWidth: true
    }

    FText {
        visible: agenda.count > 0
        text: I18n.locale.toString(month.selected, "dddd, MMMM d")
        font.weight: Font.DemiBold
    }

    Repeater {
        id: agenda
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
