import QtQuick
import QtQuick.Layouts
import QtQuick.Effects
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets
import "Widgets"

Variants {
    model: Quickshell.screens

    PanelWindow {
        id: win

        required property ShellScreen modelData
        readonly property var cfg: Settings.data.bar
        readonly property bool islands: cfg.style === "islands"
        // framed: a solid bar edge to edge (like attached) with each section as a grey pill on it
        readonly property bool framed: cfg.style === "framed"
        // notch: no bar between the sections; each is a tab growing out of the screen
        // frame's band (NotchShape), and so is the top of a panel opened from one
        readonly property bool notch: Theme.barNotch
        // with a margin at the ends, one notch holds all the sections; narrow screens get a smaller margin
        readonly property int ends: Math.min(Theme.barEnds, Math.round((vertical ? modelData.height : modelData.width) * 0.1))
        readonly property bool attached: cfg.style === "attached" || framed || cfg.style === "notch"
        // the frame's band along the bar's edge: drawn here while the bar holds its space
        // (hidden or hiding, the frame has it and the bar sits inside)
        readonly property int band: notch && Panels.barHolds ? Theme.frameInset : 0
        // how much of the frame's side bands lies inside this window: the compositor may
        // have kept their space out of it already
        readonly property int sideInset: !notch ? 0
            : Math.max(0, Theme.frameInset - Math.max(0, Math.round((vertical ? modelData.height - height : modelData.width - width) / 2)))
        // capsule: one pill hugging the widgets, centered; minimal: no bar at all, a soft
        // shade behind the widgets; outline: a see-through bar drawn as an outline
        // freeroam (Settings → Bar → Position): a floating pill you drag anywhere by its grip;
        // laid out like the capsule, sized to its widgets, reserving no space
        readonly property bool free: cfg.position === "free"
        readonly property int gripW: free ? Math.round(Theme.barItem * 0.7) : 0
        readonly property real freeX: dragging ? dragX : Math.max(0, Math.min(modelData.width - width, (cfg.freePos?.x ?? 0.3) * modelData.width))
        readonly property real freeY: dragging ? dragY : Math.max(0, Math.min(modelData.height - height, (cfg.freePos?.y ?? 0.04) * modelData.height))
        property bool dragging: false
        property real dragX: 0
        property real dragY: 0
        // drawn as one rounded pill (the capsule style, freeroam)
        readonly property bool capsule: cfg.style === "capsule" || free
        // only as long as its widgets (Settings → Bar → Length, a corner, the capsule style),
        // sitting at the start, middle or end of its edge (Theme.barAlign)
        readonly property bool fit: Theme.barFit
        // the sections packed together rather than spread to the ends and middle
        readonly property bool packed: fit || Theme.barArrange !== "spread"
        readonly property bool minimal: cfg.style === "minimal"
        readonly property bool outline: cfg.style === "outline"
        // the room between the bar's ends and its first / last widget: the same as above and below them
        readonly property int edgePad: islands ? 0 : notch ? sideInset + ends + Theme.notchPad : framed ? Theme.barPillPad : Theme.barInset
        // this screen's own widgets (Settings → Bar → Layout for), else the shared layout
        readonly property var layout: (cfg.perScreen || {})[modelData.name] ?? cfg

        // Respect explicit placements, including per-screen custom layouts.
        readonly property var rightWidgets: {
            const right = (layout.right ?? cfg.right).slice();
            const placed = id => right.includes(id) || (layout.left ?? cfg.left).includes(id)
                || (layout.center ?? cfg.center).includes(id);
            const clip = Settings.data.clipboard;
            if (clip.showBarIcon && !placed("clipboard") && (clip.watch || Clipboard.othersWatching
                    || (Panels.current === "clipboard" && Panels.screen === modelData.name))) {
                const bell = right.indexOf("notifications");
                right.splice(bell < 0 ? right.length : bell, 0, "clipboard");
            }
            if (Settings.data.ai.enabled && !placed("assistant"))
                right.push("assistant");
            return right;
        }
        onRightWidgetsChanged: refit()

        screen: modelData
        color: "transparent"
        readonly property bool vertical: Theme.barVertical
        readonly property int sectionGap: notch && !packed && ends === 0 ? 2 * (Theme.notchPad + Theme.notchRadius) : Theme.sp3

        // compaction level for this screen; recomputed from 0 whenever the space or layout changes
        property int level: 0
        function refit() {
            level = 0;
            refitTimer.restart();
        }
        Timer {
            id: refitTimer
            interval: 80
            onTriggered: fitTimer.restart()
        }
        Connections {
            target: Settings.data.bar
            function onLeftChanged() { win.refit(); }
            function onCenterChanged() { win.refit(); }
            function onRightChanged() { win.refit(); }
            function onPerScreenChanged() { win.refit(); }
            function onHeightChanged() { win.refit(); }
            function onPositionChanged() { win.refit(); }
            function onLengthChanged() { win.refit(); }
            function onArrangeChanged() { win.refit(); }
            function onStyleChanged() { win.refit(); }
            function onSpacingChanged() { win.refit(); }
            function onAlignChanged() { win.refit(); }
        }
        Connections {
            target: Settings.data.appearance
            function onUiScaleChanged() { win.refit(); }
        }
        readonly property string pos: Theme.barPos
        readonly property int thickness: Theme.barHeight + Theme.barMargin

        anchors {
            top: win.free || win.pos !== "bottom"
            bottom: !win.free && win.pos !== "top"
            left: win.free || win.pos !== "right"
            right: !win.free && win.pos !== "left"
        }
        margins.left: free ? Math.round(freeX) : 0
        margins.top: free ? Math.round(freeY) : 0
        implicitHeight: free ? Theme.barHeight : vertical ? 0 : thickness
        implicitWidth: free ? Math.ceil(content.capLen + Theme.barInset * 2 + gripW) : vertical ? thickness : 0
        exclusionMode: free ? ExclusionMode.Ignore : ExclusionMode.Normal
        exclusiveZone: free ? 0 : !hides || cfg.hideKeepSpace ? thickness : 0
        WlrLayershell.layer: WlrLayer.Top
        WlrLayershell.namespace: "flamenco-bar"

        // ── hiding (Settings → Bar → Hide) ──
        // auto: out of the way until the pointer reaches the edge; windows: while the
        // screen's workspace has windows. `flamenco bar toggle` hides it by hand.
        // Brought back by the pointer at the edge (a thin strip stays there) and
        // while a panel is open on this screen.
        readonly property string hideMode: cfg.hide || "never"
        readonly property var activeWs: Niri.workspaces.find(w => w.output === modelData.name && w.is_active) ?? null
        readonly property bool hasWindows: activeWs !== null && Niri.windows.some(w => w.workspace_id === activeWs.id)
        // (a freeroam bar floats wherever you put it: hiding to an edge doesn't apply)
        readonly property bool hides: !free && (Panels.barHidden || hideMode === "auto" || hideMode === "windows" && hasWindows)
        readonly property bool panelHere: Panels.current !== "" && Panels.screen === modelData.name
        // niri's overview open: out of the way (Settings → Bar → Hide)
        readonly property bool overviewHides: !free && (cfg.hideOnOverview ?? false) && Niri.overviewOpen
        readonly property bool revealed: !overviewHides && (!hides || barHover.hovered || hideDelay.running || panelHere || peek.running)
        // an auto-hidden bar shows for a moment when switching workspaces
        onActiveWsChanged: if (hides && (cfg.showOnSwitch ?? true)) peek.restart()
        Timer {
            id: peek
            interval: 1500
        }
        RevealProgress { id: hideAnim; shown: win.revealed; area: "bar" }
        Timer {
            id: hideDelay
            interval: Math.max(0, win.cfg.hideDelay ?? 600)
        }
        HoverHandler {
            id: barHover
            onHoveredChanged: if (!hovered) hideDelay.restart()
        }
        // input: the whole bar while it's out, else the strip along the edge
        // (a fitted bar: just the bar, so the rest of the edge stays clickable)
        mask: Region { item: win.fit && !win.free && win.revealed ? bg : hitArea }
        Item {
            id: hitArea
            readonly property real across: win.revealed || hideAnim.v > 0.01 ? win.thickness : Math.max(1, win.cfg.revealSize ?? 3)
            width: win.vertical ? across : win.width
            height: win.vertical ? win.height : across
            anchors.top: win.pos === "top" || win.vertical ? parent.top : undefined
            anchors.bottom: win.pos === "bottom" ? parent.bottom : undefined
            anchors.left: win.pos === "left" || !win.vertical ? parent.left : undefined
            anchors.right: win.pos === "right" ? parent.right : undefined
        }

        // Entrance: slide in from the edge on startup, and slowly after logging in
        // (SessionFx.revealBar, Settings → Lock & Login → Session)
        readonly property real enter: Math.min(enterAnim.v, SessionFx.revealBar, hideAnim.v)

        // animated value lives on an Item: Behaviors on the window itself crash Qt 6.12
        Item {
            id: enterAnim
            property real v: 0
            Component.onCompleted: v = 1
            Behavior on v { Anim { motionRole: "enter"; area: "bar" } }
        }

        readonly property var registry: ({
                launcher: launcherC,
                workspaces: workspacesC,
                window: windowC,
                taskbar: taskbarC,
                assistant: assistantC,
                clock: clockC,
                media: mediaC,
                activities: activitiesC,
                tray: trayC,
                sysstats: statsC,
                keyboard: keyboardC,
                network: networkC,
                bluetooth: bluetoothC,
                audio: audioC,
                mic: micC,
                privacy: privacyC,
                recording: recordC,
                updates: updatesC,
                notepad: notepadC,
                visualizer: visualizerC,
                separator: separatorC,
                clipboard: clipboardC,
                wallpaper: wallpaperC,
                brightness: brightnessC,
                battery: batteryC,
                notifications: notifC,
                weather: weatherC,
                quicksettings: quickC,
                power: powerC,
                lockkeys: lockKeysC,
                netspeed: netSpeedC,
                disk: diskC,
                gpu: gpuC,
                vpn: vpnC,
                lyrics: lyricsC,
                spacer: spacerC,
                custom: customC,
                island: islandC
            })

        Component { id: launcherC; LauncherButton { screenName: win.modelData.name } }
        Component { id: workspacesC; Workspaces { screenName: win.modelData.name } }
        Component { id: windowC; WindowTitle { window: win } }
        Component { id: taskbarC; Taskbar { window: win; screenName: win.modelData.name } }
        Component { id: clockC; Clock { screenName: win.modelData.name } }
        Component { id: mediaC; MediaMini { screenName: win.modelData.name } }
        Component { id: activitiesC; FIconButton { id: activityBtn; icon: "dynamic_feed"; accessibleName: I18n.tr("Live activities"); size: Theme.barItem; iconSize: Theme.barIcon; active: Panels.current === "activities" && Panels.screen === win.modelData.name; onClicked: Panels.toggle("activities", win.modelData.name, activityBtn) } }
        Component { id: trayC; Tray { window: win } }
        Component { id: statsC; SysStats { screenName: win.modelData.name } }
        Component { id: keyboardC; KeyboardLayout {} }
        Component { id: networkC; StatusIcon { screenName: win.modelData.name; icon: Network.icon; tip: Network.label; detail: "wifi" } }
        Component { id: bluetoothC; StatusIcon { screenName: win.modelData.name; icon: BluetoothState.icon; barVisible: BluetoothState.available && barLevel < 3; detail: "bluetooth" } }
        Component { id: audioC; AudioIcon { screenName: win.modelData.name } }
        Component { id: micC; MicIndicator { screenName: win.modelData.name } }
        Component { id: separatorC; Separator {} }
        Component { id: clipboardC; ClipboardButton { screenName: win.modelData.name } }
        Component { id: wallpaperC; FIconButton { id: wallBtn; icon: "wallpaper"; accessibleName: I18n.tr("Wallpapers"); size: Theme.barItem; iconSize: Theme.barIcon; active: Panels.current === "wallpaper" && Panels.screen === win.modelData.name; onClicked: Panels.toggle("wallpaper", win.modelData.name, wallBtn) } }
        Component { id: visualizerC; Visualizer { screenName: win.modelData.name } }
        Component { id: notepadC; FIconButton { id: noteBtn; icon: "sticky_note_2"; size: Theme.barItem; iconSize: Theme.barIcon; active: Panels.current === "notepad"; onClicked: Panels.toggle("notepad", win.modelData.name, noteBtn) } }
        Component { id: updatesC; UpdatesIndicator { window: win; screenName: win.modelData.name } }
        Component { id: recordC; RecordIndicator { screenName: win.modelData.name } }
        Component { id: privacyC; PrivacyIndicator { window: win; screenName: win.modelData.name } }
        Component { id: brightnessC; BrightnessIcon { screenName: win.modelData.name } }
        Component { id: batteryC; Battery { screenName: win.modelData.name } }
        Component { id: notifC; NotifBell { screenName: win.modelData.name } }
        Component { id: weatherC; WeatherChip { screenName: win.modelData.name } }
        Component { id: quickC; FIconButton { id: qsBtn; icon: "tune"; accessibleName: I18n.tr("Quick settings"); size: Theme.barItem; iconSize: Theme.barIcon; radius: Theme.barNotch ? height / 2 : Theme.buttonRadius(width, height); active: Theme.barNotch && Theme.barEnds === 0 || Panels.current === "control" && Panels.screen === win.modelData.name && Panels.controlDetail === ""; onClicked: Panels.toggle("control", win.modelData.name, qsBtn) } }
        Component {
            id: assistantC
            FIconButton {
                id: aiBtn
                property bool barVisible: Settings.data.ai.enabled
                accessibleName: I18n.tr("AI assistant")
                icon: "auto_awesome"
                size: Theme.barItem
                iconSize: Theme.barIcon
                active: Panels.current === "assistant" && Panels.screen === win.modelData.name
                onClicked: Panels.toggle("assistant", win.modelData.name, aiBtn)
            }
        }
        Component { id: lockKeysC; LockKeysIndicator { screenName: win.modelData.name } }
        Component { id: netSpeedC; NetSpeed { screenName: win.modelData.name } }
        Component { id: diskC; DiskUsage { screenName: win.modelData.name } }
        Component { id: gpuC; GpuStats { screenName: win.modelData.name } }
        Component { id: vpnC; VpnIndicator { screenName: win.modelData.name } }
        Component { id: lyricsC; LyricLine { screenName: win.modelData.name } }
        Component { id: spacerC; Spacer {} }
        Component { id: islandC; IslandWidget { screenName: win.modelData.name; window: win } }
        Component { id: customC; CustomWidget { screenName: win.modelData.name } }
        Component { id: powerC; FIconButton { id: powerBtn; icon: "power_settings_new"; size: Theme.barItem; iconColor: Theme.error; onClicked: Panels.toggle("power", win.modelData.name, powerBtn) } }

        Item {
            id: content
            anchors.fill: parent
            // margin on the screen-edge side and both ends; none on the inner side
            anchors.topMargin: win.free || win.pos === "bottom" ? 0 : Theme.barMargin
            anchors.bottomMargin: win.free || win.pos === "top" ? 0 : Theme.barMargin
            anchors.leftMargin: win.free || win.pos === "right" ? 0 : Theme.barMargin
            anchors.rightMargin: win.free || win.pos === "left" ? 0 : Theme.barMargin
            opacity: win.enter
            transform: Translate {
                readonly property real d: (1 - win.enter) * Theme.travel(Theme.barHeight + Theme.barMargin * 2, "bar")
                x: win.pos === "left" ? -d : win.pos === "right" ? d : 0
                y: win.pos === "top" ? -d : win.pos === "bottom" ? d : 0
            }

            // packed: how long the sections are together, and where they start
            readonly property real startSpan: startSec.visible ? startSec.size + win.sectionGap : 0
            readonly property real endSpan: endSec.visible ? endSec.size + win.sectionGap : 0
            readonly property real packedLen: centerSec.visible ? startSpan + centerSec.size + endSpan
                : Math.max(0, startSpan + endSpan - win.sectionGap)
            // Reserve equal space on either side of the clock, even with an asymmetric tray.
            // At minimum widget sizes, allow the clock to shift only as far as necessary.
            readonly property bool balanceClock: !win.free && centerSec.visible && centerSec.ids.includes("clock")
                && (!win.packed || packAt === "center")
            readonly property real desiredLen: balanceClock ? 2 * Math.max(startSpan, endSpan) + centerSec.size : packedLen
            readonly property real capLen: balanceClock ? Math.max(packedLen, Math.min(desiredLen, len - 2 * packPad)) : packedLen
            readonly property real len: win.vertical ? height : width
            readonly property string packAt: win.fit ? Theme.barAlign : Theme.barArrange
            readonly property real packPad: win.fit && !win.notch ? Theme.barInset : win.edgePad
            readonly property real capStart: win.free ? win.gripW + Theme.barInset
                : packAt === "start" ? packPad : packAt === "end" ? len - capLen - packPad : (len - capLen) / 2

            // minimal: a soft shade from the screen edge, so the widgets read on any wallpaper
            Rectangle {
                visible: win.minimal
                anchors.fill: parent
                anchors.margins: -Theme.barMargin
                gradient: Gradient {
                    orientation: win.vertical ? Gradient.Horizontal : Gradient.Vertical
                    GradientStop { position: 0; color: win.pos === "top" || win.pos === "left" ? Theme.alpha(Theme.shadow, 0.38 * Theme.barOp) : "transparent" }
                    GradientStop { position: 1; color: win.pos === "top" || win.pos === "left" ? "transparent" : Theme.alpha(Theme.shadow, 0.38 * Theme.barOp) }
                }
            }

            Rectangle {
                id: bg
                visible: !win.islands && !win.minimal && !win.notch
                // the whole bar, or (capsule) just around the widgets
                x: win.free ? 0 : win.fit && !win.vertical ? content.capStart - Theme.barInset : 0
                y: win.fit && win.vertical ? content.capStart - Theme.barInset : 0
                width: win.free ? parent.width : win.fit && !win.vertical ? content.capLen + Theme.barInset * 2 : parent.width
                height: win.fit && win.vertical ? content.capLen + Theme.barInset * 2 : parent.height
                Behavior on width { enabled: win.fit && Theme.spatialMotion("bar"); Anim { area: "bar"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
                Behavior on x { enabled: win.fit && Theme.spatialMotion("bar"); Anim { area: "bar"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
                Behavior on height { enabled: win.fit && Theme.spatialMotion("bar"); Anim { area: "bar"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
                Behavior on y { enabled: win.fit && Theme.spatialMotion("bar"); Anim { area: "bar"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
                color: win.outline ? Theme.alpha(Theme.bg, Theme.barOp * 0.3) : Theme.barBg
                radius: win.attached && !win.fit ? 0 : win.capsule ? Math.floor(Theme.barHeight / 2) : Theme.barRadius
                // no outline when panels blend into the bar: it would show as a seam
                border.width: win.outline ? 1.5 : win.attached || Theme.blendPanels || !(win.cfg.border ?? true) ? 0 : 1
                border.color: win.outline ? Theme.alpha(Theme.text, 0.28) : Theme.alpha(Theme.border, 0.5)

                // freeroam: the grip to drag the bar by (where it lands is kept as a share of the screen)
                Item {
                    visible: win.free
                    width: win.gripW + Theme.barInset
                    height: parent.height
                    FIcon {
                        anchors.centerIn: parent
                        anchors.horizontalCenterOffset: Theme.barInset / 2
                        icon: "drag_indicator"
                        size: Math.round(Theme.barItem * 0.6)
                        color: grip.active ? Theme.accent : Theme.textDim
                    }
                    HoverHandler { cursorShape: grip.active ? Qt.ClosedHandCursor : Qt.OpenHandCursor }
                    DragHandler {
                        id: grip
                        target: null
                        property real sx: 0
                        property real sy: 0
                        onActiveChanged: {
                            if (active) {
                                sx = win.freeX;
                                sy = win.freeY;
                                win.dragX = sx;
                                win.dragY = sy;
                                win.dragging = true;
                            } else {
                                win.cfg.freePos = { x: win.dragX / win.modelData.width, y: win.dragY / win.modelData.height };
                                win.dragging = false;
                            }
                        }
                        onTranslationChanged: {
                            if (!active)
                                return;
                            win.dragX = Math.max(0, Math.min(win.modelData.width - win.width, sx + translation.x));
                            win.dragY = Math.max(0, Math.min(win.modelData.height - win.height, sy + translation.y));
                        }
                    }
                }

                layer.enabled: Settings.data.appearance.shadows && (win.cfg.shadow ?? true) && !win.attached && !win.outline
                layer.effect: MultiEffect {
                    shadowEnabled: true
                    shadowColor: Theme.alpha(Theme.shadow, 0.35)
                    shadowBlur: 0.6
                    shadowVerticalOffset: 2
                }
            }

            // ── notches ──
            // where each section's tab goes, along the bar
            readonly property var tabs: {
                if (!win.notch)
                    return [];
                const pad = Theme.notchPad, first = win.sideInset, last = len - win.sideInset;
                if (win.ends > 0)
                    return [{ side: "center", from: first + win.ends, to: last - win.ends, atStart: false, atEnd: false }];
                if (win.packed) {
                    if (capLen <= 0)
                        return [];
                    const atStart = packAt === "start", atEnd = packAt === "end";
                    return [{ side: packAt, from: atStart ? first : Math.floor(capStart - pad), to: atEnd ? last : Math.ceil(capStart + capLen + pad), atStart, atEnd }];
                }
                const out = [];
                if (startSec.visible)
                    out.push({ side: "start", from: first, to: Math.ceil(startSec.along + startSec.size + pad), atStart: true, atEnd: false });
                if (centerSec.visible)
                    out.push({ side: "center", from: Math.floor(centerSec.pos - pad), to: Math.ceil(centerSec.pos + centerSec.size + pad), atStart: false, atEnd: false });
                if (endSec.visible)
                    out.push({ side: "end", from: Math.floor(endSec.along - pad), to: last, atStart: false, atEnd: true });
                return out;
            }
            // the frame and the panels want them in screen pixels
            onTabsChanged: Panels.setNotches(win.modelData.name, tabs.map(n =>
                Object.assign({}, n, { from: n.from + Theme.frameInset - win.sideInset, to: n.to + Theme.frameInset - win.sideInset, shift: Theme.frameInset - win.sideInset })))

            // an open panel dims the screen up to the bar: the gaps between notches too
            Rectangle {
                visible: win.notch && opacity > 0
                anchors.fill: parent
                color: Theme.shadow
                opacity: Panels.veil?.modelData?.name === win.modelData.name ? Panels.veil.dim : 0
            }

            // Drawn solid and faded together, so a see-through bar stays even where they overlap.
            Item {
                anchors.fill: parent
                visible: win.notch
                opacity: Theme.barBg.a
                layer.enabled: visible && opacity < 1

                Rectangle {
                    color: Theme.bg
                    x: win.pos === "right" ? parent.width - width : 0
                    y: win.pos === "bottom" ? parent.height - height : 0
                    width: win.vertical ? win.band : parent.width
                    height: win.vertical ? parent.height : win.band
                }
                Repeater {
                    model: content.tabs.length
                    NotchShape {
                        required property int index
                        readonly property var span: content.tabs[index] ?? ({ from: 0, to: 0 })
                        color: Theme.bg
                        band: win.band
                        atStart: span.atStart ?? false
                        atEnd: span.atEnd ?? false
                        // under the frame's side bands too when nothing shows through
                        from: atStart && Theme.barBg.a === 1 ? 0 : span.from
                        to: atEnd && Theme.barBg.a === 1 ? content.len : span.to
                    }
                }
                // the open panel's, as wide as its card
                NotchShape {
                    readonly property var card: Panels.neckScreen === win.modelData.name ? Panels.neck : null
                    visible: !!card && card.necked && card.opacity > 0
                    opacity: card?.opacity ?? 0
                    color: Theme.bg
                    open: true
                    band: win.band
                    atStart: card?.flushStart ?? false
                    atEnd: card?.flushEnd ?? false
                    from: (card?.cardFrom ?? 0) + win.sideInset
                    to: (card?.cardTo ?? 0) + win.sideInset
                }
            }

            // ── the empty bar: scrolling and middle / right clicks (Settings → Bar → Clicks) ──
            // under the widgets, which keep their own
            MouseArea {
                anchors.fill: parent
                acceptedButtons: Qt.MiddleButton | Qt.RightButton
                function act(what, cmd) {
                    const s = win.modelData.name;
                    if (what === "overview")
                        Niri.action(Niri.hyprland ? "overview" : "toggle-overview");
                    else if (what === "launcher")
                        Panels.toggle("launcher", s);
                    else if (what === "control")
                        Panels.toggle("control", s);
                    else if (what === "settings")
                        Panels.openSettings("bar");
                    else if (what === "command" && cmd)
                        Quickshell.execDetached(["sh", "-c", cmd]);
                }
                onClicked: mouse => mouse.button === Qt.MiddleButton ? act(win.cfg.middleAction, win.cfg.middleCommand) : act(win.cfg.rightAction, win.cfg.rightCommand)
                onWheel: wheel => {
                    if ((win.cfg.wheelAction || "none") === "none") {
                        wheel.accepted = false;
                        return;
                    }
                    const n = notches.take(wheel);
                    if (n === 0)
                        return;
                    const a = win.cfg.wheelAction || "none";
                    if (a === "workspaces")
                        for (let i = 0; i < Math.min(3, Math.abs(n)); i++)
                            Niri.action(n > 0 ? "focus-workspace-up" : "focus-workspace-down");
                    else if (a === "volume")
                        Audio.step(0.05 * n);
                    else if (a === "brightness")
                        Brightness.step(0.05 * n);
                }
                WheelSteps { id: notches }
            }

            // ── fit to the space available ──
            // Sections that don't fit step the bar through compaction levels
            // (0 full · 1 no text labels · 2 low-priority widgets hidden · 3 minimal).
            readonly property real avail: win.vertical ? height : width
            readonly property real used: desiredLen + 2 * packPad
            onUsedChanged: fitTimer.restart()
            onAvailChanged: win.refit()

            Timer {
                id: fitTimer
                interval: 80
                onTriggered: {
                    if (!win.free && content.used > content.avail && win.level < 3) {
                        win.level++;
                        restart();
                    }
                }
            }

            // start (left / top)
            BarSection {
                id: startSec
                barSide: "start"
                registry: win.registry
                islands: win.islands || win.framed
                pills: win.framed
                vertical: win.vertical
                level: win.level
                ids: win.layout.left ?? win.cfg.left
                readonly property real along: win.packed ? content.capStart : win.edgePad
                x: win.vertical ? (parent.width - width) / 2 : along
                y: win.vertical ? along : (parent.height - height) / 2
            }

            // center: centered when there's room, otherwise kept between its neighbours
            BarSection {
                id: centerSec
                barSide: "center"
                registry: win.registry
                islands: win.islands || win.framed
                pills: win.framed
                vertical: win.vertical
                level: win.level
                ids: win.layout.center ?? win.cfg.center

                readonly property real lo: startSec.visible ? (win.vertical ? startSec.y + startSec.height : startSec.x + startSec.width) + win.sectionGap : 0
                readonly property real hi: (endSec.visible ? (win.vertical ? endSec.y : endSec.x) - win.sectionGap : (win.vertical ? parent.height : parent.width)) - size
                readonly property real ideal: ((win.vertical ? parent.height : parent.width) - size) / 2
                readonly property real pos: win.packed && !content.balanceClock ? content.capStart + content.startSpan : Math.max(lo, Math.min(hi, ideal))

                x: win.vertical ? (parent.width - width) / 2 : pos
                y: win.vertical ? pos : (parent.height - height) / 2
            }

            // end (right / bottom)
            BarSection {
                id: endSec
                barSide: "end"
                registry: win.registry
                islands: win.islands || win.framed
                pills: win.framed
                vertical: win.vertical
                level: win.level
                ids: win.rightWidgets
                readonly property real along: win.packed ? content.capStart + content.capLen - size
                    : (win.vertical ? parent.height : parent.width) - size - win.edgePad
                x: win.vertical ? (parent.width - width) / 2 : along
                y: win.vertical ? along : (parent.height - height) / 2
            }
        }
    }
}
