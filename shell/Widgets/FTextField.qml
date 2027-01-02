import QtQuick
import QtQuick.Layouts
import qs.Commons

Rectangle {
    id: root

    property alias text: input.text
    property alias input: input
    property string placeholder: ""
    property string icon: ""
    property bool password: false
    property bool compact: false
    property int fontSize: Theme.fsMd

    signal accepted
    signal edited(string text)
    signal keyPressed(var event)
    signal editingFinished

    implicitHeight: Theme.fieldHeight
    implicitWidth: 240
    radius: Theme.rXl
    color: Theme.surfaceHigh
    border.width: input.activeFocus ? 2 : 1
    border.color: input.activeFocus ? Theme.accent : Theme.border

    Behavior on border.color { CAnim {} }

    function focusInput() {
        input.forceActiveFocus();
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: root.compact ? Theme.sp4 : Theme.sp3
        anchors.rightMargin: Theme.sp3
        spacing: Theme.sp2

        FIcon {
            visible: root.icon !== ""
            icon: root.icon
            size: root.compact ? Math.round(16 * Theme.scale) : Theme.iconSize
            color: root.compact ? Theme.alpha(Theme.textDim, 0.65) : input.activeFocus ? Theme.accent : Theme.textDim
        }

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            TextInput {
                cursorDelegate: Component { Caret {} }
                id: input
                activeFocusOnTab: true
                Accessible.name: root.placeholder
                anchors.fill: parent
                verticalAlignment: TextInput.AlignVCenter
                color: Theme.text
                selectionColor: Theme.accent
                selectedTextColor: Theme.onAccent
                font.family: Theme.fontFamily
                font.pixelSize: root.fontSize
                echoMode: root.password ? TextInput.Password : TextInput.Normal
                clip: true
                onAccepted: root.accepted()
                onTextEdited: root.edited(text)
                Keys.onPressed: event => root.keyPressed(event)
                onEditingFinished: root.editingFinished()
            }

            FText {
                anchors.fill: parent
                text: root.placeholder
                font.pixelSize: root.compact ? root.fontSize : Theme.fsMd
                dim: true
                elide: Text.ElideRight
                visible: input.text === ""
                opacity: input.activeFocus && !Theme.a.highContrast ? 0.85 : 1
            }
        }
    }
}
