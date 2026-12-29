import QtQuick

// One path unit per card. Keep the spacing stable even with a short list.
Path {
    required property real cx
    required property real cy
    required property real cardWidth
    required property int cardCount
    required property bool stacked
    readonly property real step: cardWidth * (stacked ? 0.52 : 1.12)
    readonly property real span: step * Math.max(1, cardCount / 2)
    startX: cx - span
    startY: cy
    PathAttribute { name: "distance"; value: -span / step }
    PathLine { x: cx + span; y: cy }
    PathAttribute { name: "distance"; value: span / step }
}
