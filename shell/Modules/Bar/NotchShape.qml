import QtQuick
import QtQuick.Shapes
import qs.Commons

// The tab and its concave shoulders share one outline. Separate antialiased
// edges can expose a hairline of wallpaper at fractional display scales.
Item {
    id: notch

    property real from: 0
    property real to: 0
    property bool atStart: false
    property bool atEnd: false
    property bool open: false
    property int band: 0
    property color color: Theme.barBg

    readonly property string edge: Theme.barPos
    readonly property bool alongTop: !Theme.barVertical
    readonly property real span: Math.max(0, to - from)
    readonly property real depth: Theme.barHeight
    readonly property bool reversed: edge === "bottom" || edge === "left"
    readonly property real radius: Math.min(Theme.notchRadius, span / 2, Math.max(0, (depth - band) / 2))
    readonly property real start: (reversed ? atEnd : atStart) ? 0 : radius
    readonly property real end: (reversed ? atStart : atEnd) ? 0 : radius
    readonly property real innerStart: open ? 0 : start
    readonly property real innerEnd: open ? 0 : end

    x: alongTop ? from : 0
    y: alongTop ? 0 : from
    width: alongTop ? span : depth
    height: alongTop ? depth : span

    // Draw the top edge once and rotate it for the other three edges.
    Shape {
        anchors.centerIn: parent
        anchors.alignWhenCentered: false
        width: notch.span
        height: notch.depth
        rotation: notch.edge === "right" ? 90 : notch.edge === "bottom" ? 180 : notch.edge === "left" ? -90 : 0
        preferredRendererType: Shape.CurveRenderer
        visible: notch.span > 0

        ShapePath {
            strokeWidth: -1
            fillColor: notch.color
            startX: -notch.start
            startY: 0
            PathLine { x: -notch.start; y: notch.band }
            PathArc {
                x: 0; y: notch.band + notch.start
                radiusX: notch.start; radiusY: notch.start
                direction: PathArc.Clockwise
            }
            PathLine { x: 0; y: notch.depth - notch.innerStart }
            PathArc {
                x: notch.innerStart; y: notch.depth
                radiusX: notch.innerStart; radiusY: notch.innerStart
                direction: PathArc.Counterclockwise
            }
            PathLine { x: notch.span - notch.innerEnd; y: notch.depth }
            PathArc {
                x: notch.span; y: notch.depth - notch.innerEnd
                radiusX: notch.innerEnd; radiusY: notch.innerEnd
                direction: PathArc.Counterclockwise
            }
            PathLine { x: notch.span; y: notch.band + notch.end }
            PathArc {
                x: notch.span + notch.end; y: notch.band
                radiusX: notch.end; radiusY: notch.end
                direction: PathArc.Clockwise
            }
            PathLine { x: notch.span + notch.end; y: 0 }
            PathLine { x: -notch.start; y: 0 }
        }
    }
}
