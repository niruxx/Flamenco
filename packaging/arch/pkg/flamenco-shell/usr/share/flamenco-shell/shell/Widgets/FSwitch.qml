import QtQuick
import qs.Commons

Rectangle {
    id: root

    property string accessibleName: ""
    activeFocusOnTab: true
    Accessible.role: Accessible.CheckBox
    Accessible.name: accessibleName
    Accessible.checkable: true
    Accessible.checked: checked
    Accessible.onToggleAction: if (enabled) toggled(!checked)
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            if (!event.isAutoRepeat)
                root.toggled(!checked);
            event.accepted = true;
        }
    }

    FocusRing {}

    property bool checked: false
    signal toggled(bool checked)

    implicitWidth: Math.round(52 * Theme.scale)
    implicitHeight: Math.round(32 * Theme.scale)
    radius: height / 2
    color: checked ? Theme.accent : Theme.surfaceHighest
    border.width: checked ? 0 : 2
    border.color: Theme.border

    Behavior on color { CAnim {} }

    Rectangle {
        anchors.centerIn: knob
        width: parent.height
        height: width
        radius: width / 2
        color: root.checked ? Theme.onAccent : Theme.text
        opacity: mouse.pressed ? 0.18 : mouse.containsMouse ? 0.10 : 0
        Behavior on opacity { Anim { motionRole: "feedback" } }
    }

    Rectangle {
        id: knob

        property real d: Math.round((mouse.pressed && Theme.spatialMotion() ? 26 : root.checked ? 24 : 16) * Theme.scale)
        width: d
        height: d
        radius: d / 2
        anchors.verticalCenter: parent.verticalCenter
        property real center: root.checked ? root.width - root.height / 2 : root.height / 2
        x: center - width / 2
        color: root.checked ? Theme.onAccent : Theme.textDim

        Behavior on center { enabled: Theme.spatialMotion(); Anim { motionRole: "shape" } }
        Behavior on d { enabled: Theme.spatialMotion(); PressAnim { down: mouse.pressed } }
        Behavior on color { CAnim {} }

        FIcon {
            anchors.centerIn: parent
            icon: "check"
            size: Math.round(15 * Theme.scale)
            weight: 700
            color: Theme.accent
            opacity: root.checked ? 1 : 0
            scale: root.checked || !Theme.spatialMotion() ? 1 : 0.4

            Behavior on opacity { Anim {} }
            Behavior on scale { Anim { easing.bezierCurve: Theme.curves.spring } }
        }
    }

    MouseArea {
        id: mouse
        hoverEnabled: true
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: root.toggled(!root.checked)
    }
}
