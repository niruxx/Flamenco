import QtQuick
import qs.Commons

Rectangle {
    id: root

    property string accessibleName: icon.replace(/_/g, " ")
    activeFocusOnTab: true
    enabled: !disabled
    Accessible.role: Accessible.Button
    Accessible.name: accessibleName
    Accessible.onPressAction: if (enabled) clicked()
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            if (!event.isAutoRepeat)
                root.clicked();
            event.accepted = true;
        }
    }

    FocusRing {}

    property string icon
    property int size: Math.round(34 * Theme.scale)
    property int iconSize: Math.round(size * 0.56)
    property bool active: false
    property bool flat: true
    property bool disabled: false
    property color activeColor: Theme.accent
    property color iconColor: active ? Theme.onColor(activeColor) : Theme.text
    readonly property bool hovered: sl.containsMouse

    signal clicked
    signal rightClicked
    signal middleClicked
    signal wheel(var event)

    implicitWidth: size
    implicitHeight: size
    radius: sl.pressed && Theme.spatialMotion() ? Math.min(Theme.rXl, height / 3) : Theme.buttonRadius(width, height)
    Behavior on radius { enabled: Theme.spatialMotion(); Anim { motionRole: "feedback" } }
    color: active ? activeColor : flat ? "transparent" : Theme.controlSurface
    opacity: disabled ? 0.4 : 1
    scale: sl.pressed && Theme.spatialMotion() ? 0.96 : sl.containsMouse && Theme.hoverZoom && enabled ? 1.06 : 1

    Behavior on color { CAnim {} }
    Behavior on scale { PressAnim { down: sl.pressed } }
    Behavior on opacity { Anim { motionRole: "fade" } }

    FIcon {
        anchors.centerIn: parent
        icon: root.icon
        size: root.iconSize
        color: root.iconColor
        fill: root.active || root.hovered ? 1 : 0
    }

    StateLayer {
        id: sl
        disabled: root.disabled
        tint: root.iconColor
        acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
        onClicked: mouse => {
            if (mouse.button === Qt.RightButton)
                root.rightClicked();
            else if (mouse.button === Qt.MiddleButton)
                root.middleClicked();
            else
                root.clicked();
        }
        onWheel: event => root.wheel(event)
    }
}
