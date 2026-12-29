import QtQuick
import qs.Commons
import qs.Widgets

// The notch bar style: one tab growing out of the screen frame (or the bare edge
// without one), rounded on the inside and joined to the edge by concave curves.
// `from` / `to` are along the bar. At an end of it the tab fills that corner.
Rectangle {
    id: notch

    property real from: 0
    property real to: 0
    property bool atStart: false
    property bool atEnd: false
    property bool open: false                  // goes on into a panel: no rounding on the inside
    property int band: 0                       // the frame's band at the edge, which it runs across

    // read by FrameFillet
    readonly property string edge: Theme.barPos
    readonly property bool alongTop: !Theme.barVertical
    readonly property int fillet: Theme.notchRadius

    x: alongTop ? from : 0
    y: alongTop ? 0 : from
    width: Math.max(0, alongTop ? to - from : Theme.barHeight)
    height: Math.max(0, alongTop ? Theme.barHeight : to - from)
    color: Theme.barBg

    function corner(outer, end) {
        return outer || end || open ? 0 : Theme.notchRadius;
    }
    topLeftRadius: corner(edge === "top" || edge === "left", atStart)
    topRightRadius: corner(edge === "top" || edge === "right", alongTop ? atEnd : atStart)
    bottomLeftRadius: corner(edge === "bottom" || edge === "left", alongTop ? atStart : atEnd)
    bottomRightRadius: corner(edge === "bottom" || edge === "right", atEnd)

    // the curves start where the band ends
    readonly property real inX: edge === "left" ? band : edge === "right" ? -band : 0
    readonly property real inY: edge === "top" ? band : edge === "bottom" ? -band : 0
    FrameFillet { host: notch; visible: !notch.atStart; first: true; transform: Translate { x: notch.inX; y: notch.inY } }
    FrameFillet { host: notch; visible: !notch.atEnd; first: false; transform: Translate { x: notch.inX; y: notch.inY } }
}
