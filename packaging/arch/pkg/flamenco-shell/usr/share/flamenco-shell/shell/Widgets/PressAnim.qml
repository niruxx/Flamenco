import QtQuick
import qs.Commons

// Respond immediately on contact. Reserve spring overshoot for the return.
Anim {
    required property bool down
    motionRole: down ? "feedback" : "shape"
    easing.bezierCurve: down ? Theme.curves.standardDecel : Theme.curves.springFast
}
