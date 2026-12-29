import QtQuick
import qs.Commons
import qs.Widgets

// One frame for the viewport, independent of delegate creation and recycling.
Item {
    id: frame
    required property bool ready
    required property int delay
    property real progress: 0
    property real inset: Theme.sp1 + (ready ? 0 : Theme.travel(4, "launcher"))
    Behavior on inset { Anim { area: "launcher"; motionRole: "shape" } }

    function begin() {
        fill.stop();
        progress = 0;
        if (Theme.spatialMotion("launcher")) fill.start();
    }
    NumberAnimation { id: fill; target: frame; property: "progress"; to: 1; duration: frame.delay }

    Rectangle {
        anchors.fill: parent
        anchors.margins: Theme.sp1
        radius: Theme.rMd
        color: Theme.accent
        opacity: frame.ready ? 0.21 : 0.09
        Behavior on opacity { Anim { area: "launcher"; motionRole: "feedback" } }
    }

    Repeater {
        model: 4
        Item {
            required property int index
            readonly property real stroke: Math.max(2, Math.round(3 * Theme.scale))
            width: Math.min(frame.height / 3, 16 * Theme.scale)
            height: width
            x: index === 0 || index === 3 ? frame.inset : frame.width - width - frame.inset
            y: index < 2 ? frame.inset : frame.height - height - frame.inset
            rotation: index * 90
            opacity: frame.ready ? 1 : 0.65
            Rectangle { width: parent.width; height: parent.stroke; radius: height / 2; color: Theme.accent }
            Rectangle { width: parent.stroke; height: parent.height; radius: width / 2; color: Theme.accent }
        }
    }
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Theme.sp1
        visible: !frame.ready && Theme.spatialMotion("launcher")
        width: Math.max(0, parent.width - Theme.sp5 * 2) * frame.progress
        height: Math.max(2, 3 * Theme.scale)
        radius: height / 2
        color: Theme.accent
    }
}
