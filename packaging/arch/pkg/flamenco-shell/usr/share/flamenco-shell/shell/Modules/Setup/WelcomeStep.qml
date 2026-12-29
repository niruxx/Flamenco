import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Widgets

FScroll {
    id: root
    required property var steps
    signal selectStep(int step)
    contentHeight: body.implicitHeight + Theme.sp6 * 2

    ColumnLayout {
        id: body
        width: Math.min(600, root.width - root.gutter - Theme.sp5 * 2)
        x: (root.width - root.gutter - width) / 2
        y: Math.max(Theme.sp6, (root.height - implicitHeight) / 2)
        spacing: Theme.sp4

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 166
            radius: Theme.rXl
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: Theme.surface }
                GradientStop { position: 0.5; color: Theme.accentContainer }
                GradientStop { position: 1; color: Theme.surface }
            }
            Repeater {
                model: 4
                Rectangle {
                    required property int index
                    anchors.centerIn: parent
                    width: Math.min(parent.width - 16, 136 + index * 100)
                    height: 90 + index * 20
                    radius: height / 2
                    color: "transparent"
                    border.color: Theme.alpha(Theme.accent, 0.5 - index * 0.11)
                }
            }
            Rectangle {
                anchors.centerIn: parent
                width: 82
                height: width
                radius: width / 2
                color: Theme.accent
                FIcon { anchors.centerIn: parent; icon: "local_fire_department"; size: 52; fill: 1; color: Theme.onAccent }
            }
        }

        FText {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: I18n.tr("Welcome to Flamenco")
            font.pixelSize: Theme.fsXxl
            font.weight: Font.Bold
            wrapMode: Text.Wrap
        }
        FText {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            dim: true
            text: I18n.tr("Follow the steps or jump straight to a setting. Changes apply immediately and you can adjust them later in Settings.")
        }
        FButton {
            Layout.alignment: Qt.AlignHCenter
            text: I18n.tr("Get started")
            icon: "arrow_forward"
            onClicked: root.selectStep(1)
        }
        GridLayout {
            Layout.fillWidth: true
            Layout.topMargin: Theme.sp3
            columns: body.width >= 520 * Theme.scale ? 3 : body.width >= 360 * Theme.scale ? 2 : 1
            rowSpacing: Theme.sp2
            columnSpacing: Theme.sp2
            Repeater {
                model: root.steps.slice(1, -1)
                FButton {
                    required property var modelData
                    required property int index
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    text: modelData.id === "desktop" ? I18n.tr("Desktop") : modelData.id === "sharing" ? I18n.tr("Sharing") : modelData.label
                    icon: modelData.icon
                    variant: "tonal"
                    onClicked: root.selectStep(index + 1)
                }
            }
        }
    }
}
