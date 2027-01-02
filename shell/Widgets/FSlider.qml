import QtQuick
import qs.Commons

// The thumb, icon and readout each have their own space. Bind `value`, react to `moved(value)`.
Item {
    id: root

    property string accessibleName: icon.replace(/_/g, " ")
    activeFocusOnTab: true
    Accessible.role: Accessible.Slider
    Accessible.name: accessibleName
    Accessible.description: valueText
    Accessible.onIncreaseAction: adjust(1)
    Accessible.onDecreaseAction: adjust(-1)

    function adjust(direction) {
        const step = stepSize > 0 ? stepSize : (to - from) / 20;
        moved(Math.max(from, Math.min(to, value + direction * step)));
    }
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Right || event.key === Qt.Key_Up)
            adjust(1);
        else if (event.key === Qt.Key_Left || event.key === Qt.Key_Down)
            adjust(-1);
        else if (event.key === Qt.Key_Home)
            moved(from);
        else if (event.key === Qt.Key_End)
            moved(to);
        else
            return;
        event.accepted = true;
    }
    FocusRing {}

    property real value: 0
    property real from: 0
    property real to: 1
    property real stepSize: 0
    property string icon: ""
    property bool showValue: false
    property string valueText: Math.round(frac * 100) + "%"
    property color accent: Theme.accent

    property color endAccent: accent
    property bool muted: false

    signal moved(real value)
    signal iconClicked

    readonly property real frac: Math.max(0, Math.min(1, to === from ? 0 : (value - from) / (to - from)))
    property real shown: frac

    implicitWidth: 220
    implicitHeight: Math.round(34 * Theme.scale)

    Binding {
        target: root
        property: "shown"
        value: root.frac
        when: !sliderMouse.pressed
    }

    Behavior on shown {
        enabled: !sliderMouse.pressed && Theme.spatialMotion()
        Anim { easing.bezierCurve: Theme.curves.emphasizedDecel }
    }

    function setFromX(x) {
        const f = Math.max(0, Math.min(1, (x - thumb.width / 2) / Math.max(1, track.width - thumb.width)));
        let v = from + f * (to - from);
        if (stepSize > 0 && f < 1)
            v = from + Math.round((v - from) / stepSize) * stepSize;
        v = Math.max(from, Math.min(to, v));
        shown = to === from ? 0 : (v - from) / (to - from);
        moved(v);
    }

    FIconButton {
        id: leading
        visible: root.icon !== ""
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        size: Math.min(root.height, Math.round(32 * Theme.scale))
        icon: root.icon
        iconColor: root.muted ? Theme.textDim : Theme.text
        onClicked: root.iconClicked()
    }

    FText {
        id: readout
        visible: root.showValue
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        width: Math.min(root.width * 0.46, Math.max(Math.round(46 * Theme.scale), implicitWidth))
        horizontalAlignment: Text.AlignRight
        elide: Text.ElideRight
        text: root.valueText
        font.pixelSize: Theme.fsSm
        font.weight: Font.DemiBold
        mono: true
    }

    Rectangle {
        id: track
        x: leading.visible ? leading.width + Theme.sp1 : 0
        width: Math.max(0, root.width - x - (readout.visible ? readout.width + Theme.sp2 : 0))
        anchors.verticalCenter: parent.verticalCenter
        height: Math.round(10 * Theme.scale)
        radius: height / 2
        color: Theme.surfaceHighest
        opacity: root.muted ? 0.55 : 1

        Rectangle {
            height: parent.height
            width: thumb.x + thumb.width / 2
            radius: parent.radius
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: root.accent }
                GradientStop { position: 1; color: root.endAccent }
            }
        }
        Rectangle {
            id: thumb
            anchors.verticalCenter: parent.verticalCenter
            width: Math.min(track.width, Math.round(8 * Theme.scale))
            height: Math.min(root.height, Math.round(26 * Theme.scale))
            x: (track.width - width) * root.shown
            radius: Math.min(Theme.rSm, width / 2)
            color: root.endAccent
            border.color: Theme.surfaceHigh
            border.width: 1
            scale: sliderMouse.pressed && Theme.spatialMotion() ? 1.08 : sliderMouse.containsMouse && Theme.hoverZoom ? 1.1 : 1
            Behavior on scale { PressAnim { down: sliderMouse.pressed } }
        }
    }

    MouseArea {
        id: sliderMouse
        x: track.x
        width: track.width
        height: root.height
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        preventStealing: true
        onPressed: mouse => root.setFromX(mouse.x)
        onPositionChanged: mouse => {
            if (pressed)
                root.setFromX(mouse.x);
        }
        onWheel: wheel => {
            const n = notches.take(wheel);
            if (n === 0)
                return;
            const step = root.stepSize > 0 ? root.stepSize : (root.to - root.from) / 20;
            const v = Math.max(root.from, Math.min(root.to, root.value + n * step));
            root.moved(v);
        }
        WheelSteps { id: notches }
    }
}
