import QtQuick
import qs.Commons

// Keep page position and opacity on the same clock, including rapid navigation.
Anim {
    id: root
    property real progress: 1
    readonly property real contentOpacity: progress * (2 - progress)
    readonly property real remaining: Theme.pageSlide ? 1 - progress : 0
    area: "panels"
    target: root
    property: "progress"
    to: 1
    duration: Theme.pageDuration(area)
    easing.bezierCurve: Theme.curves.emphasizedDecel

    function play() {
        const startAt = running ? Math.min(progress, 0.5) : 0;
        stop();
        progress = duration > 0 ? startAt : 1;
        if (progress < 1)
            start();
    }
}
