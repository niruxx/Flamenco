import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Widgets

// Keep the grab on the viewport so scrolling can recycle the original delegate.
MouseArea {
    id: dragArea
    required property Flickable view
    required property var entries
    required property bool grid
    signal launch(var app)
    signal organize(var app)
    signal dropped(var app, var onto)
    width: view.width
    height: view.height
    acceptedButtons: Qt.LeftButton
    preventStealing: true
    cursorShape: moving ? Qt.ClosedHandCursor : Qt.PointingHandCursor

    property var sourceApp: null
    property point start
    property bool moving: false
    property bool held: false
    property int candidate: -1
    readonly property var destination: entries[candidate] ?? null
    readonly property bool ready: !!destination && (destination.isFolder || !dwell.running)

    function indexAt(x, y) {
        if (x < 0 || y < 0 || x >= width || y >= height) return -1;
        return view.indexAt(x + view.contentX, y + view.contentY);
    }

    function aim(x, y) {
        const index = indexAt(x, y);
        const next = entries[index]?.id === sourceApp?.id ? -1 : index;
        if (candidate === next) return;
        candidate = next;
        if (destination && !destination.isFolder) {
            dwell.restart();
            frame.begin();
        }
        else dwell.stop();
    }

    function cancel() {
        sourceApp = null;
        moving = held = false;
        candidate = -1;
        dwell.stop();
    }

    onEnabledChanged: if (!enabled) cancel()
    onEntriesChanged: if (sourceApp) cancel()
    onCanceled: cancel()
    onPressed: mouse => {
        const entry = entries[indexAt(mouse.x, mouse.y)];
        // Let folders, the scrollbar and desktop actions handle their own clicks.
        if (!entry || entry.isFolder || (grid && mouse.x >= width - Theme.sp2)
                || (!grid && entry.actions.length && mouse.x >= width - Math.round(48 * Theme.scale))) {
            mouse.accepted = false;
            return;
        }
        landing.stop();
        view.cancelFlick();
        sourceApp = entry;
        start = Qt.point(mouse.x, mouse.y);
    }
    onPressAndHold: held = true
    onPositionChanged: mouse => {
        if (!sourceApp) return;
        if (!moving && Math.hypot(mouse.x - start.x, mouse.y - start.y) < Qt.styleHints.startDragDistance) return;
        moving = true;
        aim(mouse.x, mouse.y);
    }
    onReleased: mouse => {
        const app = sourceApp;
        if (!app) return;
        aim(mouse.x, mouse.y);
        const onto = ready ? destination : null;
        const dragged = moving;
        const longPress = held;
        if (dragged && onto) {
            // Capture the target before regrouping replaces the model.
            receipt.x = frame.x + (frame.width - receipt.width) / 2;
            receipt.y = frame.y + (frame.height - receipt.height) / 2;
            const pos = previewIcon.mapToItem(dragArea, 0, 0);
            flying.name = app.icon || "";
            flying.x = pos.x;
            flying.y = pos.y;
            landing.restart();
        }
        cancel();
        if (dragged) {
            if (onto) dropped(app, onto);
        } else if (indexAt(mouse.x, mouse.y) === entries.indexOf(app)) {
            if (longPress) organize(app);
            else launch(app);
        }
    }

    Timer { id: dwell; interval: 350 }
    Timer {
        interval: 32
        repeat: true
        running: dragArea.moving
        onTriggered: {
            const v = dragArea.view;
            const y = dragArea.mouseY;
            const edge = Math.min(24 * Theme.scale, v.height / 4);
            if (dragArea.mouseX < 0 || dragArea.mouseX >= v.width || y < 0 || y >= v.height) return;
            const direction = y < edge ? -1 : y > v.height - edge ? 1 : 0;
            if (direction)
                v.contentY = Math.max(v.originY, Math.min(v.originY + v.contentHeight - v.height,
                    v.contentY + direction * 10 * Theme.scale));
            dragArea.aim(dragArea.mouseX, y);
        }
    }

    Item {
        anchors.fill: parent
        clip: true
        DropFrame {
            id: frame
            readonly property var tile: dragArea.candidate >= 0 ? dragArea.view.itemAtIndex(dragArea.candidate) : null
            visible: !!tile
            x: (tile?.x ?? 0) - dragArea.view.contentX
            y: (tile?.y ?? 0) - dragArea.view.contentY
            width: tile?.width ?? 0
            height: tile?.height ?? 0
            ready: dragArea.ready
            delay: dwell.interval
        }
    }

    Rectangle {
        id: lifted
        visible: dragArea.moving && dragArea.containsMouse
        radius: Theme.rLg
        color: dragArea.ready ? Theme.accentContainer : Theme.surface
        border.color: dragArea.ready ? Theme.accent : Theme.border
        Behavior on color { CAnim { area: "launcher" } }
        scale: visible || !Theme.spatialMotion("launcher") ? 1 : 0.88
        Behavior on scale { Anim { area: "launcher"; motionRole: "shape" } }
        width: Math.min(dragArea.width, 238 * Theme.scale)
        height: preview.implicitHeight + Theme.sp3
        x: Math.max(0, Math.min(dragArea.width - width, dragArea.mouseX - width / 2))
        // Keep all four corners in view, including on the first row.
        readonly property real topEdge: frame.visible ? frame.y : dragArea.mouseY
        readonly property real bottomEdge: frame.visible ? frame.y + frame.height : dragArea.mouseY
        y: topEdge >= height + Theme.sp1 ? topEdge - height - Theme.sp1 : bottomEdge + Theme.sp1
        RowLayout {
            id: preview
            anchors.centerIn: parent
            width: parent.width - Theme.sp4
            spacing: Theme.sp2
            AppIcon {
                id: previewIcon
                name: dragArea.sourceApp?.icon || ""
                implicitSize: Math.round(34 * Theme.scale)
                scale: dragArea.ready && Theme.spatialMotion("launcher") ? 0.85 : 1
                Behavior on scale { Anim { area: "launcher"; motionRole: "shape" } }
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                FText {
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    text: dragArea.destination?.name ?? dragArea.sourceApp?.name ?? ""
                    font.weight: Font.DemiBold
                    color: dragArea.ready ? Theme.onAccentContainer : Theme.text
                }
                FText {
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    font.pixelSize: Theme.fsSm
                    color: dragArea.ready ? Theme.onAccentContainer : Theme.textDim
                    text: !dragArea.destination ? I18n.tr("Drag onto an app or folder")
                        : dragArea.destination.isFolder ? I18n.tr("Release to add")
                        : dragArea.ready ? I18n.tr("Create folder") : I18n.tr("Hold to group")
                }
            }
            FIcon {
                icon: !dragArea.ready ? "drag_indicator" : dragArea.destination?.isFolder ? "add" : "create_new_folder"
                color: dragArea.ready ? Theme.onAccentContainer : Theme.textDim
            }
        }
    }

    AppIcon {
        id: flying
        visible: landing.running && landing.inFlight
        implicitSize: receipt.width
    }

    Rectangle {
        id: receipt
        visible: landing.running && !landing.inFlight
        width: Math.round(36 * Theme.scale)
        height: width
        radius: width / 2
        color: Theme.accent
        FIcon { anchors.centerIn: parent; icon: "check"; color: Theme.onAccent }
        SequentialAnimation {
            id: landing
            property bool inFlight: false
            ScriptAction { script: landing.inFlight = true }
            ParallelAnimation {
                id: flight
                property int time: Theme.spatialMotion("launcher") ? Theme.motionDuration("feedback", "launcher") : 0
                Anim { target: flying; property: "x"; duration: flight.time; to: receipt.x }
                Anim { target: flying; property: "y"; duration: flight.time; to: receipt.y }
                Anim { target: flying; property: "scale"; duration: flight.time; from: 1; to: 0.5 }
            }
            ScriptAction { script: landing.inFlight = false }
            ParallelAnimation {
                Anim { target: receipt; property: "scale"; area: "launcher"; motionRole: "shape"; from: Theme.spatialMotion("launcher") ? 0.5 : 1; to: 1 }
                Anim { target: receipt; property: "opacity"; area: "launcher"; motionRole: "feedback"; from: 0; to: 1 }
            }
            PauseAnimation { duration: 380 }
            Anim { target: receipt; property: "opacity"; area: "launcher"; motionRole: "fade"; to: 0 }
        }
    }
}
