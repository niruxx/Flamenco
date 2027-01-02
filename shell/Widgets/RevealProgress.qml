import QtQuick
import qs.Commons

// Keep the animation on an Item, since Behaviors on windows crash Qt 6.12.
// Pick the direction before starting so a reversal never uses the previous
// transition's duration or easing. Stop preserves the current position.
Item {
    id: root
    required property bool shown
    required property string area
    property bool animate: true
    property bool enterOnCreation: false
    property real v: 0
    property bool ready: false
    readonly property int fullDuration: Theme.motionDuration(shown ? "enter" : "exit", area)

    function updateProgress() {
        if (!ready)
            return;
        enter.stop();
        leave.stop();
        const target = shown ? 1 : 0;
        const distance = Math.abs(target - v);
        if (!animate || fullDuration === 0 || distance < 0.001) {
            v = target;
            return;
        }
        const animation = shown ? enter : leave;
        // Shorten interrupted moves without replaying an entire easing tail.
        animation.duration = Math.round(fullDuration * Math.sqrt(distance));
        animation.start();
    }

    Component.onCompleted: {
        ready = true;
        if (enterOnCreation)
            updateProgress();
        else
            v = shown ? 1 : 0;
    }
    onShownChanged: updateProgress()
    onAnimateChanged: if (!animate) updateProgress()
    onFullDurationChanged: if (fullDuration === 0 && ready) updateProgress()

    Anim { id: enter; target: root; property: "v"; to: 1; motionRole: "enter" }
    Anim { id: leave; target: root; property: "v"; to: 0; motionRole: "exit" }
}
