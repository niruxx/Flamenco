import QtQuick
import qs.Commons
import qs.Widgets

// Keep the displayed wallpaper opaque until the next full-size still is ready.
Item {
    id: root
    required property string path
    property bool initialized: false
    property var current: first
    property var incoming: second
    property real blend: 0
    property real confirmation: 0
    readonly property int duration: Theme.durA("panels", Settings.data.wallpaper.duration ?? 600)
    readonly property bool motion: Theme.spatialMotion("panels")

    function load() {
        if (!initialized) return;
        // If browsing outruns the fade, keep the more visible of the two.
        if (fade.running) {
            fade.stop();
            if (blend >= 0.5) swap();
        }
        blend = 0;
        incoming.path = "";
        if (path && path !== String(current.path))
            incoming.path = path;
    }
    function swap() {
        const old = current;
        current = incoming;
        incoming = old;
        blend = 0;
        incoming.path = "";
    }
    function confirm() {
        // The centered card may already be fully previewed when Space is pressed.
        if (duration > 0) settle.restart();
    }
    Component.onCompleted: {
        initialized = true;
        load();
    }
    onPathChanged: load()

    function startFade() { fade.restart(); }
    component Layer: SafeImage {
        required property Item backdrop
        id: layer
        anchors.fill: parent
        fillMode: Image.PreserveAspectCrop
        sourceSize: Qt.size(backdrop.width, backdrop.height)
        z: backdrop.incoming === layer ? 1 : 0
        opacity: backdrop.incoming === layer ? backdrop.blend : 1
        scale: backdrop.motion ? 1 + 0.045 * backdrop.confirmation : 1
        onStatusChanged: {
            if (status !== Image.Ready || backdrop.incoming !== layer) return;
            if (!backdrop.duration || backdrop.current.status !== Image.Ready) backdrop.swap();
            else backdrop.startFade();
        }
    }
    Layer { id: first; backdrop: root }
    Layer { id: second; backdrop: root }
    Rectangle {
        z: 2
        anchors.fill: parent
        color: Theme.shadow
        opacity: 0.22 * root.confirmation
    }
    NumberAnimation {
        id: fade
        target: root
        property: "blend"
        from: 0
        to: 1
        duration: root.duration
        easing.type: Easing.InOutCubic
        onFinished: root.swap()
    }
    SequentialAnimation {
        id: settle
        NumberAnimation {
            target: root
            property: "confirmation"
            to: 1
            duration: Math.round(root.duration * 0.25)
            easing.type: Easing.OutQuad
        }
        NumberAnimation {
            target: root
            property: "confirmation"
            to: 0
            duration: Math.round(root.duration * 0.75)
            easing.type: Easing.OutCubic
        }
    }
}
