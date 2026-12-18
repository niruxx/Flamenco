import QtQuick
import Quickshell.Widgets
import qs.Commons

// Hover / press overlay with an expanding ripple, clipped to the parent's radius.
// Place it as the last child of a Rectangle-like control.
MouseArea {
    id: root

    property real radius: parent?.radius ?? 0
    property color tint: Theme.text
    property bool disabled: false

    anchors.fill: parent
    hoverEnabled: true
    enabled: !disabled
    cursorShape: disabled ? Qt.ArrowCursor : Qt.PointingHandCursor

    // Hover needs only a rounded fill. Allocate clipping and animation objects
    // on the first actual press, and hide the clip between bursts.
    Rectangle {
        anchors.fill: parent
        radius: root.radius
        color: root.tint
        opacity: root.disabled ? 0 : root.pressed ? 0.14 : root.containsMouse ? 0.08 : 0
        Behavior on opacity { Anim { motionRole: "feedback" } }
    }

    onPressed: event => {
        if (Theme.ripple) {
            burstLoader.active = true;
            burstLoader.item.burst(event.x, event.y);
        }
    }

    Loader {
        id: burstLoader
        anchors.fill: parent
        active: false
        sourceComponent: ClippingRectangle {
            radius: root.radius
            color: "transparent"
            visible: anim.running

            function burst(px, py) {
                ripple.x = px - ripple.width / 2;
                ripple.y = py - ripple.height / 2;
                anim.restart();
            }

            Rectangle {
                id: ripple
                width: Math.hypot(root.width, root.height) * 2
                height: width
                radius: width / 2
                color: root.tint
                opacity: 0
            }

            ParallelAnimation {
                id: anim
                NumberAnimation {
                    target: ripple
                    property: "scale"
                    from: 0
                    to: 1
                    duration: Theme.motionDuration("enter")
                    easing.type: Easing.BezierSpline
                    easing.bezierCurve: Theme.curves.standardDecel
                }
                SequentialAnimation {
                    NumberAnimation { target: ripple; property: "opacity"; to: 0.12; duration: Theme.motionDuration("feedback") }
                    NumberAnimation { target: ripple; property: "opacity"; to: 0; duration: Theme.motionDuration("enter"); easing.type: Easing.BezierSpline; easing.bezierCurve: Theme.curves.standardAccel }
                }
            }
        }
    }
}
