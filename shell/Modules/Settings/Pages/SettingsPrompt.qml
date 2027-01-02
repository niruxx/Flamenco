import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import qs.Commons
import qs.Widgets

// A change is applied only by the explicit action, never on popup dismissal.
QQC.Popup {
    id: prompt
    property string heading
    property string message
    property string action
    property string glyph: "warning"
    signal confirmed()

    parent: QQC.Overlay.overlay
    anchors.centerIn: parent
    modal: true
    focus: true
    closePolicy: QQC.Popup.CloseOnEscape | QQC.Popup.CloseOnPressOutside
    width: Math.min(460 * Theme.scale, Math.max(0, (parent?.width ?? 0) - Theme.sp5))
    height: Math.min(content.implicitHeight + padding * 2, Math.max(0, (parent?.height ?? 0) - Theme.sp5))
    padding: Theme.sp4
    onOpened: cancel.forceActiveFocus()
    background: Rectangle {
        color: Theme.surfaceHigh
        radius: Theme.panelRadius
        border.color: Theme.surfaceStroke
    }
    contentItem: ColumnLayout {
        id: content
        spacing: Theme.sp3
        RowLayout {
            spacing: Theme.sp2
            FIcon { icon: prompt.glyph; color: Theme.warning; size: Theme.fsXl }
            FText {
                Layout.fillWidth: true
                text: prompt.heading
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fsLg
                font.weight: Font.Bold
            }
        }
        FScroll {
            id: scroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: explanation.implicitHeight
            contentHeight: explanation.implicitHeight
            FText {
                id: explanation
                width: scroll.width - scroll.gutter
                text: prompt.message
                wrapMode: Text.Wrap
            }
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.sp2
            FButton {
                id: cancel
                Layout.fillWidth: true
                variant: "tonal"
                text: I18n.tr("Cancel")
                onClicked: prompt.close()
            }
            FButton {
                Layout.fillWidth: true
                text: prompt.action
                onClicked: {
                    prompt.close();
                    prompt.confirmed();
                }
            }
        }
    }
}
