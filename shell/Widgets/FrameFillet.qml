import QtQuick
import qs.Commons

// A square of the bar's color with a quarter circle cut out, filling the
// corner between the bar and one side of a blended card.
Canvas {
    id: f
    required property var host
    property bool first: true      // left (or top, on a side bar) of the card
    property int r: f.host.fillet
    property string edge: f.host.edge
    property bool alongTop: f.host.alongTop
    readonly property color fill: host.color
    // Cover the antialiased edge of the card on either axis. Avoid doubling
    // the tint on deliberately translucent surfaces.
    readonly property int overlap: Theme.canOverlap(fill) ? 2 : 0
    width: r + (alongTop ? overlap : 0)
    height: r + (alongTop ? 0 : overlap)
    x: alongTop ? (first ? -r : host.width - overlap) : (edge === "left" ? 0 : host.width - r)
    y: alongTop ? (edge === "top" ? 0 : host.height - r) : (first ? -r : host.height - overlap)
    // the cut-out circle's center: the corner of this square away from the bar and the card
    readonly property point hole: f.alongTop
        ? Qt.point(first ? 0 : r, edge === "top" ? r : 0)
        : Qt.point(edge === "left" ? r : 0, first ? 0 : r)
    onOverlapChanged: requestPaint()
    onFillChanged: requestPaint()
    onHoleChanged: requestPaint()
    onVisibleChanged: if (visible) requestPaint()
    onRChanged: requestPaint()
    // draw the curved shape itself (no erasing): from the square's corner next
    // to the hole, across its far corner, to the other side, and back along
    // the quarter circle around the hole
    onPaint: {
        const ctx = getContext("2d");
        ctx.reset();
        const r = f.r, h = f.hole;
        const a = Qt.point(r - h.x, h.y);          // beside the hole, along x
        const o = Qt.point(r - h.x, r - h.y);      // the far corner
        const b = Qt.point(h.x, r - h.y);          // beside the hole, along y
        const angA = Math.atan2(a.y - h.y, a.x - h.x);
        const angB = Math.atan2(b.y - h.y, b.x - h.x);
        let sweep = angA - angB;
        while (sweep > Math.PI)
            sweep -= 2 * Math.PI;
        while (sweep <= -Math.PI)
            sweep += 2 * Math.PI;
        if (!first) ctx.translate(alongTop ? overlap : 0, alongTop ? 0 : overlap);
        ctx.fillStyle = f.fill;
        ctx.beginPath();
        const extension = first ? overlap : -overlap;
        const dx = alongTop ? extension : 0, dy = alongTop ? 0 : extension;
        ctx.moveTo(a.x + dx, a.y);
        ctx.lineTo(o.x + dx, o.y + dy);
        ctx.lineTo(b.x, b.y + dy);
        ctx.arc(h.x, h.y, r, angB, angA, sweep < 0);
        ctx.closePath();
        ctx.fill();
    }
}
