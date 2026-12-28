import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// CPU and memory (and the temperature, Settings → Bar): as icons and numbers,
// or as small ring gauges, with or without the numbers.
BarChip {
    id: root
    property string screenName
    property int barLevel: 0
    property bool barVisible: barLevel < 2
    readonly property var b: Settings.data.bar
    readonly property bool rings: b.statsStyle === "rings" || b.statsStyle === "gauges"
    readonly property bool numbers: b.statsStyle !== "gauges"
    highlighted: Panels.current === "performance"
    onClicked: Panels.toggle("performance", screenName, root)
    onMiddleClicked: Paths.start(Paths.term(["btop"]))
    readonly property StatsUse temps: StatsUse { what: "tempUsers"; active: root.b.statsTemp }

    component Stat: BarFlow {
        property string icon
        property real value
        property string label
        property string kind: "cpu"
        // percent, or °C for the temperature
        readonly property real amount: kind === "temp" ? SystemStats.temp : value * 100
        readonly property color tone: SystemStats.colorFor(kind, amount, Theme.accent2)
        property bool ring: false
        property bool numbers: true
        spacing: Theme.barVertical ? 0 : 4

        Item {
            implicitWidth: parent.ring ? Theme.barItem - 6 : 16
            implicitHeight: implicitWidth

            Canvas {
                id: arc
                anchors.fill: parent
                visible: parent.parent.ring
                readonly property real v: Math.max(0, Math.min(1, parent.parent.value))
                readonly property color track: Theme.alpha(Theme.text, 0.15)
                readonly property color fillColor: parent.parent.tone
                onVChanged: requestPaint()
                onTrackChanged: requestPaint()
                onFillColorChanged: requestPaint()
                onPaint: {
                    const ctx = getContext("2d");
                    ctx.reset();
                    const r = width / 2 - 1.5, c = width / 2;
                    ctx.lineWidth = 2.5;
                    ctx.lineCap = "round";
                    ctx.strokeStyle = track;
                    ctx.beginPath();
                    ctx.arc(c, c, r, 0, Math.PI * 2);
                    ctx.stroke();
                    if (v > 0) {
                        ctx.strokeStyle = fillColor;
                        ctx.beginPath();
                        ctx.arc(c, c, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * v);
                        ctx.stroke();
                    }
                }
            }
            FIcon {
                anchors.centerIn: parent
                icon: parent.parent.icon
                // icon themes draw CPU and memory alike, and here no number tells them apart
                builtin: !parent.parent.numbers
                size: parent.parent.ring ? Math.round(parent.width * 0.5) : 16
                color: parent.parent.tone
            }
        }
        FText {
            visible: parent.numbers
            text: parent.label
            mono: true
            font.pixelSize: Theme.barVertical ? Theme.fsXs : Theme.fsSm
        }
    }

    BarFlow {
        spacing: Theme.barVertical ? 6 : root.rings && root.numbers ? 12 : root.rings ? 6 : 10
        Stat { icon: "memory"; value: SystemStats.cpu; ring: root.rings; numbers: root.numbers; label: Math.round(SystemStats.cpu * 100) + (Theme.barVertical ? "" : "%") }
        Stat { icon: "developer_board"; kind: "mem"; value: SystemStats.mem; ring: root.rings; numbers: root.numbers; visible: root.barLevel < 1; label: Math.round(SystemStats.mem * 100) + (Theme.barVertical ? "" : "%") }
        Stat { icon: "thermostat"; kind: "temp"; value: SystemStats.temp / 100; ring: root.rings; numbers: root.numbers; visible: root.b.statsTemp && root.barLevel < 1 && SystemStats.temp > 0; label: Math.round(SystemStats.temp) + "°" }
    }
}
