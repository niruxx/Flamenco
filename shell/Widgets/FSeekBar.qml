import QtQuick
import qs.Commons

// Media seek bar: click to jump, or drag and release to seek. While dragging,
// a bubble shows the time you'll land on; the player is only told on release.
Item {
    id: root

    property real position: 0        // seconds
    property real length: 0          // seconds
    property bool seekable: true
    property bool playing: false
    property string motionArea: "panels"
    property real hitMargin: 6
    property color accent: Theme.accent
    signal seek(real fraction)

    readonly property bool dragging: area.pressed && seekable
    property real dragFrac: 0
    readonly property real frac: length > 0 ? Math.max(0, Math.min(1, position / length)) : 0
    readonly property real shown: dragging ? dragFrac : frac
    readonly property bool hot: area.containsMouse || dragging

    function fmt(sec) {
        sec = Math.max(0, Math.floor(sec));
        const h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
        return (h > 0 ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
    }

    implicitHeight: 20
    implicitWidth: 200

    readonly property real thumbX: 2 + Math.max(0, width - 4) * shown
    readonly property real stroke: height < 14 ? 2.2 : 3.5
    readonly property real period: height < 14 ? 16 : 24
    readonly property bool animateWave: visible && playing && !dragging && Theme.ambientMotion && Theme.areaSpeed(motionArea) > 0

    // Paint one extra wavelength and translate the strip. The scene graph
    // handles motion without redrawing every point on every animation frame.
    Item {
        width: Math.max(0, root.thumbX - 5)
        height: parent.height
        clip: true
        Canvas {
            id: wave
            width: root.width + root.period
            height: root.height
            property color ink: root.accent
            onInkChanged: requestPaint()
            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
            NumberAnimation on x {
                from: -root.period
                to: 0
                duration: 1150
                loops: Animation.Infinite
                running: root.animateWave && root.motionArea !== "bar"
            }
            // the bar is always on screen: under a pixel at a time, 20 times a second,
            // instead of redrawing it with every refresh of the monitor
            Timer {
                interval: 50
                repeat: true
                running: root.animateWave && root.motionArea === "bar"
                onTriggered: wave.x = (wave.x + root.period * (1 + interval / 1150)) % root.period - root.period
            }
            onPaint: {
                const ctx = getContext("2d");
                ctx.reset();
                ctx.strokeStyle = ink;
                ctx.lineWidth = root.stroke;
                ctx.lineJoin = "round";
                const amplitude = Math.max(0, Math.min(5, (height - root.stroke - 2) / 2));
                ctx.beginPath();
                for (let i = 0; i <= Math.ceil(width); ++i) {
                    const y = height / 2 + amplitude * Math.sin(i * 2 * Math.PI / root.period);
                    if (i === 0) ctx.moveTo(i, y);
                    else ctx.lineTo(i, y);
                }
                ctx.stroke();
            }
        }
    }

    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        x: root.thumbX + 5
        width: Math.max(0, root.width - x)
        height: root.stroke
        radius: height / 2
        color: Theme.alpha(root.accent, 0.32)
    }
    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        x: root.thumbX - width / 2
        width: root.dragging ? 5 : 3
        height: Math.min(root.height, root.hot ? 20 : 16)
        radius: width / 2
        color: root.accent
    }

    // time bubble while dragging
    Rectangle {
        visible: root.dragging && root.motionArea !== "bar"
        width: bubble.implicitWidth + 14
        height: 22
        radius: 11
        y: -height - 6
        x: Math.max(0, Math.min(root.width - width, root.thumbX - width / 2))
        color: Theme.surfaceHighest
        border.width: 1
        border.color: Theme.border
        FText {
            id: bubble
            anchors.centerIn: parent
            text: root.fmt(root.dragFrac * root.length)
            mono: true
            font.pixelSize: Theme.fsXs
        }
    }

    MouseArea {
        id: area
        anchors.fill: parent
        anchors.topMargin: -root.hitMargin
        anchors.bottomMargin: -root.hitMargin
        hoverEnabled: true
        preventStealing: true
        enabled: root.seekable && root.length > 0
        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor

        function fracAt(x) {
            return Math.max(0, Math.min(1, x / Math.max(1, root.width)));
        }
        onPressed: mouse => root.dragFrac = fracAt(mouse.x)
        onPositionChanged: mouse => {
            if (pressed)
                root.dragFrac = fracAt(mouse.x);
        }
        onReleased: mouse => root.seek(fracAt(mouse.x))
    }
}
