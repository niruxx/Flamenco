import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services

// Base for every popout (control center, launcher, calendar, …).
// One instance per screen; it shows when Panels.current === name on its screen.
// Handles: click-outside-to-close, Esc, keyboard focus, dimming, and the
// open/close motion (rise + scale + fade on an emphasized curve).
PanelWindow {
    id: root

    required property ShellScreen modelData
    property string name
    property string hAlign: "center"     // left | center | right
    property bool centered: false        // vertically centered instead of hugging the bar
    // Explicit screen placement, overriding centered/hAlign:
    // center | center-left | center-right | top | bottom | top-left | top-right | bottom-left | bottom-right | bar
    property string placement: ""
    readonly property string place: placement !== "" ? placement : centered ? "center" : "bar"
    // Start menus must stay outside the bar, including when it reserves no space.
    property bool avoidBar: false
    // The bottom drawer meets the reserved edge of the screen frame.
    property bool bottomDrawer: false
    property bool topLeftDrawer: false
    property color drawerColor: Theme.panelBg
    readonly property int barClearance: avoidBar && place === "bar" ? Theme.barHeight + Theme.barMargin : 0
    property bool exclusiveKeyboard: false
    // how it opens (Settings → Appearance → Motion): rise | fade | slide | zoom | none
    readonly property string chosenEffect: (Settings.data.appearance.panelEffects || {})[name] || Settings.data.appearance.panelEffect || "rise"
    readonly property string effect: !Theme.spatialMotion(motionArea) && chosenEffect !== "none" ? "fade" : chosenEffect
    property string motionArea: ["control", "calendar", "launcher"].includes(name) ? name : "panels"
    // open on the side of the bar widget that opened it (false: always at hAlign)
    property bool followOrigin: true
    property int cardWidth: 420
    property int minPanelHeight: 0
    property int cardPadding: Theme.sp4
    property alias card: card
    default property alias content: inner.data

    readonly property bool shouldShow: Panels.current === name && Panels.screen === modelData.name
    property bool entranceReady: true
    readonly property real progress: progressAnim.v
    readonly property real dim: Settings.data.appearance.dimBehindPanels ? 0.18 * progress : 0

    function resetScroll() { scroller.contentY = scroller.originY; }

    signal opened

    screen: modelData
    visible: shouldShow || progress > 0.001
    color: "transparent"
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Normal
    exclusiveZone: 0
    WlrLayershell.layer: WlrLayer.Top
    // Umbriel blurs partially covered edge pixels even on a solid card.
    // Only use its normal blur namespace when the backdrop should show through.
    readonly property bool skipEdgeBlur: Niri.compositor === "umbriel"
        && (name === "control" || name === "launcher") && Theme.canOverlap(card.color)
    WlrLayershell.namespace: "flamenco-" + name + (skipEdgeBlur ? "-solid" : "")

    RevealProgress {
        id: progressAnim
        shown: root.shouldShow && root.entranceReady
        area: root.motionArea
        animate: root.effect !== "none"
    }
    WlrLayershell.keyboardFocus: shouldShow ? (exclusiveKeyboard ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.OnDemand) : WlrKeyboardFocus.None

    // where it was opened from (see Panels.noteOrigin), kept while it closes
    property string openedFrom: ""
    property real openedAt: -1

    // the bar joins this card to the notch it hangs from (Modules/Bar)
    function claimNeck() {
        if (!shouldShow || !card.necked)
            return;
        Panels.neck = card;
        Panels.neckScreen = modelData.name;
    }

    function noteOrigin() {
        openedFrom = Panels.side;
        openedAt = Panels.anchor;
    }
    Connections {
        target: Panels
        function onPlaced() { if (root.shouldShow) root.noteOrigin(); }
    }

    onShouldShowChanged: if (shouldShow) {
        noteOrigin();
        claimNeck();
        Panels.veil = root;
        keys.forceActiveFocus();
        opened();
    }

    // Dim + click-outside catcher
    Rectangle {
        anchors.fill: parent
        color: Theme.shadow
        opacity: root.dim

        MouseArea {
            anchors.fill: parent
            onClicked: Panels.close()
        }
    }

    Item {
        id: keys
        focus: true
        Keys.onEscapePressed: Panels.close()
    }

    Rectangle {
        id: card
        enabled: root.shouldShow

        // which edge the card grows from: the bar's edge, or none when centered
        readonly property string edge: root.place === "bar" ? Theme.barPos : root.place === "center" ? "" : root.place.startsWith("center-") ? root.place.endsWith("right") ? "right" : "left" : root.place.startsWith("bottom") ? "bottom" : "top"
        readonly property real travel: (edge === "top" || edge === "left" ? -1 : 1) * (root.effect === "slide" ? Theme.travel(48, root.motionArea) : root.effect === "rise" || root.effect === "bloom" ? Theme.travel(18, root.motionArea) : 0)
        // opened from a bar widget: on that widget's side of the bar (Panels.side)
        readonly property string from: root.place === "bar" && root.followOrigin ? root.openedFrom : ""
        readonly property string fromAlign: from === "start" ? "left" : from === "end" ? "right" : from === "center" ? "anchor" : ""
        readonly property string hPos: root.place === "bar" ? (edge === "left" || edge === "right" ? edge : fromAlign || root.hAlign) : root.place.endsWith("left") ? "left" : root.place.endsWith("right") ? "right" : "center"
        // distance kept from the screen's sides
        readonly property real side: blend ? inset : Theme.edge
        function clampTo(v, size, room) {
            return Math.max(side, Math.min(room - size - side, v));
        }

        // Blend (Settings → Appearance): the card grows out of the bar as one
        // surface, flush against it in the bar's color, joined by concave corners
        readonly property bool blend: root.bottomDrawer || necked || sideJoined || (Theme.blendPanels && !Theme.barNotch && root.place === "bar" && !root.avoidBar)
        readonly property int fillet: root.bottomDrawer ? Math.round(32 * Theme.scale) : grown ? Theme.panelCurve : Math.min(Theme.rXl, 24)

        // The notch bar style: panels grow out of the notch they were opened from, or
        // (placed center-left / center-right) out of the middle of the screen's side.
        readonly property bool sideJoined: Theme.barNotch && Theme.blendPanels && root.place.startsWith("center-")
        // only while this window lines up with the bar: a dock keeping space at one end shifts it
        readonly property bool aligned: Theme.barVertical ? Math.abs(root.height - root.modelData.height + 2 * Theme.frameInset) < 2
            : Math.abs(root.width - root.modelData.width + 2 * Theme.frameInset) < 2
        readonly property bool necked: Theme.barNotch && Theme.blendPanels && root.place === "bar" && !root.avoidBar && !root.bottomDrawer && aligned
        onNeckedChanged: root.claimNeck()
        readonly property bool grown: necked || sideJoined
        readonly property var spans: necked ? Panels.notches[root.modelData.name] ?? [] : []
        readonly property string wanted: from || (root.hAlign === "left" ? "start" : root.hAlign === "right" ? "end" : "center")
        readonly property var notch: spans.find(n => n.side === wanted) ?? (spans.length === 1 ? spans[0] : null)
        readonly property string slot: notch?.side ?? wanted
        readonly property real notchFrom: notch ? notch.from - Theme.frameInset : 0
        readonly property real notchTo: notch ? notch.to - Theme.frameInset : 0
        // in a corner of the screen the card fills it, like the notch above it
        readonly property bool flushStart: necked && cardFrom <= 0
        readonly property bool flushEnd: necked && cardTo >= (Theme.barVertical ? parent.height : parent.width)
        readonly property string flushEdge: flushStart ? (Theme.barVertical ? "top" : "left") : flushEnd ? (Theme.barVertical ? "bottom" : "right") : ""
        readonly property real cardFrom: Theme.barVertical ? y : x
        readonly property real cardTo: cardFrom + (Theme.barVertical ? height : width)
        // Under the widget it was opened from; from a shortcut, at its usual
        // end of the notch or under the middle. Close to an end of the notch it lines up with that end instead,
        // as there's no room left for a curve beside it.
        function seat(size, room) {
            const first = notch ? notch.atStart : slot === "start", last = notch ? notch.atEnd : slot === "end";
            const under = from !== "" && root.openedAt >= 0;
            if (!under && (first || last))
                return first ? 0 : room - size;
            const at = under ? root.openedAt + (notch?.shift ?? 0) - Theme.frameInset : !notch ? room / 2
                : wanted === "start" ? notchFrom + size / 2 : wanted === "end" ? notchTo - size / 2 : (notchFrom + notchTo) / 2;
            const lo = first ? 0 : fillet, hi = last ? room - size : room - size - fillet;
            let v = at - size / 2;
            if (notch) {
                // a: level with the notch's first end, b: with its last (b < a: a card longer than it)
                const snap = fillet + Theme.notchRadius;
                const a = first ? 0 : notchFrom, b = (last ? room : notchTo) - size;
                if (v < a + snap && (v > a || first || b >= a))
                    v = a;
                else if (v > b - snap && (v < b || last || b >= a))
                    v = b;
            }
            return Math.round(Math.max(lo, Math.min(hi, v)));
        }
        // a notch a little longer than the card would leave a stub beside it: match it instead
        readonly property real fullWidth: {
            const over = notch && !Theme.barVertical ? notchTo - notchFrom - root.cardWidth : 0;
            return over > 0 && over < fillet + Theme.notchRadius ? root.cardWidth + over : root.cardWidth;
        }
        // where the notch goes on past the card, the curve between them
        function stub(past) {
            return necked && notch ? Math.max(0, Math.min(fillet, Math.floor(past - Theme.notchRadius))) : 0;
        }
        function squared(a, b) {
            return blend && [edge, flushEdge].some(e => e === a || e === b);
        }
        // keep clear of the bar's ends (margin + rounded corner) so the joins sit on its straight part
        readonly property int inset: blend ? Theme.barMargin + (Theme.barFlush ? 0 : Theme.barRadius) + fillet : Theme.edge
        readonly property bool alongTop: edge === "top" || edge === "bottom"

        width: Math.max(0, Math.min(fullWidth, parent.width - Theme.edge * 2 - (Theme.barVertical ? root.barClearance : 0)))
        // never taller than the screen (minus a gap); the content scrolls instead
        height: Math.max(0, Math.min(Math.max(inner.implicitHeight + root.cardPadding * 2, root.minPanelHeight), parent.height - (grown ? fillet : Theme.edge) * 2 - (root.place === "bar" && !Theme.barVertical ? root.barClearance : 0)))
        x: root.topLeftDrawer ? 0 : necked && alongTop ? seat(width, parent.width) : blend && edge === "left" ? 0 : blend && edge === "right" ? parent.width - width
            : edge === "left" ? Theme.edge + root.barClearance : edge === "right" ? parent.width - width - Theme.edge - root.barClearance
            : hPos === "left" ? side : hPos === "right" ? parent.width - width - side
            : hPos === "anchor" && root.openedAt >= 0 ? clampTo(root.openedAt - width / 2, width, parent.width)
            : (parent.width - width) / 2
        // on a side bar, along its length: top, bottom, or level with the widget
        readonly property real alongY: from === "end" ? parent.height - height - side
            : from === "center" && root.openedAt >= 0 ? clampTo(root.openedAt - height / 2, height, parent.height)
            : side
        y: root.topLeftDrawer ? 0 : root.place === "center" || root.place.startsWith("center-") ? Math.round((parent.height - height) / 2)
            : necked && !alongTop ? seat(height, parent.height)
            : blend && edge === "top" ? 0 : blend && edge === "bottom" ? parent.height - height
            : edge === "left" || edge === "right" ? alongY
            : edge === "bottom" ? parent.height - height - Theme.edge - root.barClearance : Theme.edge + root.barClearance

        radius: grown ? fillet : Theme.rXl
        // square where it meets the bar
        topLeftRadius: root.topLeftDrawer || squared("top", "left") ? 0 : card.radius
        topRightRadius: root.topLeftDrawer || squared("top", "right") ? 0 : card.radius
        bottomLeftRadius: root.topLeftDrawer || squared("bottom", "left") ? 0 : card.radius
        bottomRightRadius: squared("bottom", "right") ? 0 : card.radius
        color: root.topLeftDrawer ? root.drawerColor : blend ? Theme.barBg : Theme.panelBg
        border.width: blend || root.topLeftDrawer ? 0 : 1
        border.color: Theme.surfaceStroke

        // Bring the surface in first. Derive content timing from the same
        // progress so reversing a partially opened panel stays continuous.
        readonly property bool staged: root.effect !== "none" && root.effect !== "fade"
        opacity: staged ? Math.min(1, root.progress * 1.45) : root.progress
        // blended cards slide out from under the bar instead of zooming
        scale: card.blend || root.topLeftDrawer ? 1 : root.effect === "zoom" ? 0.9 + 0.1 * root.progress : root.effect === "rise" || root.effect === "bloom" ? 0.94 + 0.06 * root.progress : 1
        transformOrigin: card.edge === "top" ? Item.Top : card.edge === "bottom" ? Item.Bottom : card.edge === "left" ? Item.TopLeft : card.edge === "right" ? Item.TopRight : Item.Center
        transform: Translate {
            readonly property bool sideways: root.topLeftDrawer || card.edge === "left" || card.edge === "right"
            // Keep attached panels close to their origin, regardless of content height.
            readonly property real dist: (root.bottomDrawer || root.topLeftDrawer || card.grown) && root.effect !== "fade" && root.effect !== "none"
                ? (sideways ? card.width : card.height) : card.blend && root.effect === "zoom"
                ? Theme.travel(18, root.motionArea) : Math.abs(card.travel)
            readonly property real sign: card.edge === "top" || card.edge === "left" ? -1 : 1
            x: sideways ? (1 - root.progress) * dist * sign : 0
            y: sideways ? 0 : card.edge === "" ? (root.effect === "bloom" || root.effect === "rise" ? (1 - root.progress) * Theme.travel(16, root.motionArea) : 0) : (1 - root.progress) * dist * sign
        }

        // the concave joins on either side of a blended card
        FrameFillet { host: card; visible: card.blend && r > 0; first: true; r: card.necked ? card.stub(card.cardFrom - card.notchFrom) : card.fillet }
        FrameFillet { host: card; visible: card.blend && r > 0; first: false; r: card.necked ? card.stub(card.notchTo - card.cardTo) : card.fillet }
        // in a corner: the join with the screen's side, past the card
        FrameFillet {
            host: card
            visible: card.flushEdge !== ""
            edge: card.flushEdge
            alongTop: Theme.barVertical
            first: card.edge === "bottom" || card.edge === "right"
        }

        layer.enabled: Settings.data.appearance.shadows && !card.blend
        layer.effect: MultiEffect {
            shadowEnabled: true
            shadowColor: Theme.alpha(Theme.shadow, 0.45)
            shadowBlur: 1.0
            shadowVerticalOffset: 6
            blurMax: 32
        }

        Behavior on height {
            enabled: root.progress === 1 && root.shouldShow && root.effect !== "none" && Theme.spatialMotion(root.motionArea)
            Anim { area: root.motionArea; easing.bezierCurve: Theme.curves.standardDecel }
        }

        // swallow clicks so they don't reach the close catcher
        MouseArea { anchors.fill: parent }

        FScroll {
            id: scroller
            anchors.fill: parent
            anchors.margins: root.cardPadding
            contentHeight: Math.max(inner.implicitHeight, root.minPanelHeight > 0 ? root.minPanelHeight - root.cardPadding * 2 : 0)
            // only grab drags when there's something to scroll, so sliders and swipes inside work normally
            interactive: contentHeight > height + 1

            Item {
                id: inner
                opacity: card.staged ? Math.max(0, (root.progress - 0.12) / 0.88) : 1
                width: Math.max(0, scroller.width - scroller.gutter)
                height: Math.max(implicitHeight, root.minPanelHeight > 0 ? root.minPanelHeight - root.cardPadding * 2 : 0)
                implicitHeight: children.length > 0 ? children[0].implicitHeight : 0
            }
        }
    }
}
