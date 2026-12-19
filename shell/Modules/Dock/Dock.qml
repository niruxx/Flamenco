import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets
import "../Bar/Widgets"

// Pinned + running apps, macOS-style magnification, auto-hide.
// Top, bottom, left or right edge; everything is set in Settings → Dock.
//
// The Unity style is Ubuntu Unity's launcher: a strip along the whole edge, the
// Dash button first, each app on a tile lit in its icon's color, white pips on the
// edge side for its windows (up to three) and an arrow on the other side for the
// one in front.
Variants {
    // every screen, or just the chosen one (all of them if it isn't connected)
    model: {
        if (!Settings.data.dock.enabled)
            return [];
        const want = Settings.data.dock.screen;
        const match = Quickshell.screens.filter(s => s.name === want);
        return want && match.length ? match : Quickshell.screens;
    }

    PanelWindow {
        id: win

        required property ShellScreen modelData
        readonly property var cfg: Settings.data.dock
        readonly property bool unity: (cfg.style || "classic") === "unity"
        readonly property string edge: ["top", "bottom", "left", "right"].includes(cfg.position) ? cfg.position : "bottom"
        readonly property bool atTop: edge === "top"
        readonly property bool vertical: edge === "left" || edge === "right"
        readonly property int iconSize: cfg.iconSize
        readonly property real zoom: cfg.magnify && !unity ? Math.max(0, Math.min(1.5, cfg.zoom)) : 0
        readonly property int spacing: unity ? Math.max(2, Math.round(cfg.spacing * 0.6)) : cfg.spacing
        readonly property bool attached: !unity && cfg.attachToFrame
        readonly property int margin: unity || attached ? 0 : cfg.margin
        readonly property int pad: unity ? 7 : 10
        // Unity's launcher: dark glass with a touch of the palette's second color
        readonly property color unityBg: Theme.alpha(Theme.mix(Theme.shadow, Theme.accent2, 0.18), 0.82 * cfg.opacity)
        readonly property int sepSize: 9
        readonly property int thickness: iconSize + pad * 2       // the dock body, across the edge
        readonly property int reach: margin + thickness + Math.ceil(iconSize * zoom) + 8
        readonly property int labelRoom: cfg.labels ? (vertical ? 220 : 34) : 0
        // revealed while hovered, and for a moment after the pointer leaves
        readonly property bool hasItems: ids.length > 0
        readonly property int revealStrip: Math.max(2, cfg.revealSize)
        property bool launcherBusy: false
        readonly property bool withdrawn: dock.progress <= 0
        property bool restoreAfterLauncher: false
        readonly property bool wantsDock: !cfg.autoHide || hover.hovered || hideDelay.running || restoreDelay.running || menu.visible
        readonly property bool revealed: !launcherBusy && wantsDock
        function requestReveal() {
            restoreAfterLauncher = true;
        }
        onLauncherBusyChanged: {
            if (launcherBusy) {
                restoreAfterLauncher = wantsDock || dock.progress > 0;
                hideDelay.stop();
                restoreDelay.stop();
                menu.visible = false;
            } else if (restoreAfterLauncher && cfg.autoHide) {
                restoreDelay.restart();
            }
        }
        property real mouse: -1000                                // pointer along the dock (kept after it leaves)
        // 0 → 1 while the pointer is over the dock. Only this eases in and out;
        // icon sizes follow the pointer directly, since restarting an animation
        // on every pointer move (faster than frames) made the icons stutter.
        readonly property real hoverAmt: hoverAnim.v
        // animated value lives on an Item: Behaviors on the window itself crash Qt 6.12
        Item {
            id: hoverAnim
            property real v: hover.hovered && win.zoom > 0 && Theme.spatialMotion("dock") ? 1 : 0
            Behavior on v { Anim { motionRole: "shape"; area: "dock"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
        }

        // App ids only, so the list (and its delegates) stays stable while
        // windows change titles. Pinned apps that aren't installed and aren't
        // running are skipped. "|" is the separator before unpinned running apps.
        // the windows it counts: all, or (Settings → Dock) just this screen's
        readonly property var myWindows: {
            if (!cfg.thisScreen)
                return Niri.windows;
            const here = Niri.workspaces.filter(ws => ws.output === modelData.name).map(ws => ws.id);
            return Niri.windows.filter(w => here.includes(w.workspace_id));
        }
        readonly property var ids: {
            const running = [];
            for (const w of myWindows) {
                const id = w.app_id || "";
                if (id && !running.some(r => r.toLowerCase() === id.toLowerCase()))
                    running.push(id);
            }
            const pinned = cfg.pinned.filter(p => Apps.lookup(p) !== null || running.some(r => r.toLowerCase() === p.toLowerCase()));
            const extra = cfg.showRunning ? running.filter(id => !pinned.some(p => p.toLowerCase() === id.toLowerCase())) : [];
            if (unity)
                return (cfg.parts || {}).launcher === false ? pinned.concat(extra) : ["@launcher"].concat(pinned, extra);
            const apps = pinned.concat(cfg.separator && pinned.length && extra.length ? ["|"] : [], extra);
            if (!panelStyle)
                return apps;
            // the panel style: a start button and the overview first, the clock after the pinned
            // apps, the weather at the end (Settings → Dock → Style)
            const has = k => (cfg.parts || {})[k] !== false;
            return [].concat(has("launcher") ? ["@launcher"] : [], has("overview") ? ["@overview"] : [], pinned,
                has("clock") ? ["@clock"] : [], extra.length ? (cfg.separator ? ["|"] : []).concat(extra) : [],
                has("weather") && Weather.ready ? ["@weather"] : []);
        }
        readonly property bool panelStyle: (cfg.style || "classic") === "panel"
        // how long an item is along the dock (pills are wider than icons)
        function itemLen(id) {
            if (id === "|")
                return sepSize;
            if (unity)
                return iconSize;
            if (id === "@clock")
                return Math.round(iconSize * (Time.use24h ? 2 : 2.5));
            if (id === "@weather")
                return Math.round(iconSize * 2.1);
            return iconSize;
        }

        // where each item starts with nothing magnified. Magnification is measured
        // from these fixed spots: measuring from where icons are now made them push
        // each other around as they grew, and the dock wobbled under the pointer.
        readonly property var restStarts: {
            const out = [];
            let p = 0;
            for (const id of ids) {
                out.push(p);
                p += itemLen(id) + spacing;
            }
            return out;
        }
        readonly property real restLength: ids.length ? restStarts[ids.length - 1] + itemLen(ids[ids.length - 1]) : 0
        readonly property real restStart: unity && !atTop ? pad : ((vertical ? height : width) - restLength) / 2
        readonly property bool magnifying: hoverAmt > 0

        screen: modelData
        color: "transparent"
        anchors {
            bottom: !win.atTop
            top: win.edge !== "bottom"
            left: win.edge !== "right"
            right: win.edge !== "left"
        }
        implicitWidth: vertical ? reach + labelRoom : 0
        implicitHeight: vertical ? 0 : reach + labelRoom
        // Normal (not Ignore) so the dock sits beside a bar on the same edge instead of on it
        exclusionMode: ExclusionMode.Normal
        exclusiveZone: cfg.autoHide || (launcherBusy && withdrawn) ? 0 : thickness + margin * 2
        WlrLayershell.layer: WlrLayer.Top
        WlrLayershell.namespace: "flamenco-dock"

        // Input region: the dock (with room for magnified icons) while revealed,
        // otherwise a thin strip along the whole edge that brings it back. A
        // fixed size, so it doesn't change under the pointer every frame.
        mask: Region { item: hitArea }

        Item {
            id: hitArea
            readonly property real across: win.launcherBusy ? 0 : win.revealed ? win.reach : win.revealStrip
            readonly property real along: win.revealed && !win.unity ? win.restLength + win.pad * 2 + win.iconSize * 2 + 24 : (win.vertical ? win.height : win.width)
            width: win.vertical ? across : along
            height: win.vertical ? along : across
            // placed with x / y, not anchors: anchors switched by bindings (bottom → left…) can
            // briefly conflict when the dock moves to another edge, and Qt then drops one,
            // leaving things where the old edge put them
            x: win.edge === "left" ? 0 : win.edge === "right" ? parent.width - width : (parent.width - width) / 2
            y: win.atTop ? 0 : win.edge === "bottom" ? parent.height - height : (parent.height - height) / 2
        }

        HoverHandler {
            id: hover
            onPointChanged: win.mouse = win.vertical ? point.position.y : point.position.x
            // the last position stays, so the icons shrink back from where the pointer was
            onHoveredChanged: if (!hovered && !win.launcherBusy) hideDelay.restart()
        }

        // right-click menu: the same one as the bar's window title
        WindowMenu {
            id: menu
            window: win
            side: win.edge
        }

        // Give the pointer time to enter the restored dock even at zero hide delay.
        Timer {
            id: restoreDelay
            interval: Theme.motionDuration("enter", "dock") + Math.max(100, win.cfg.hideDelay)
        }

        Timer {
            id: hideDelay
            interval: Math.max(0, win.cfg.hideDelay)
        }

        Rectangle {
            id: dock

            readonly property string edge: win.edge
            readonly property bool alongTop: !win.vertical
            readonly property int fillet: Math.min(Math.round(32 * Theme.scale * win.cfg.roundness), Math.floor(win.thickness / 2))
            RevealProgress {
                id: slide
                shown: win.revealed
                area: "dock"
                enterOnCreation: true
            }
            readonly property real progress: slide.v * SessionFx.revealDock
            readonly property real shift: Theme.spatialMotion("dock") ? (1 - progress) * (win.thickness + win.margin) : 0

            // x / y rather than anchors (see the hit area)
            x: win.edge === "left" ? win.margin : win.edge === "right" ? parent.width - width - win.margin : (parent.width - width) / 2
            y: win.atTop ? win.margin : win.edge === "bottom" ? parent.height - height - win.margin : (parent.height - height) / 2
            opacity: Math.min(1, progress * 1.6)
            transform: Translate {
                x: win.edge === "left" ? -dock.shift : win.edge === "right" ? dock.shift : 0
                y: win.atTop ? -dock.shift : win.edge === "bottom" ? dock.shift : 0
            }
            visible: win.ids.length > 0 && progress > 0
            // Unity: the whole edge
            width: win.vertical ? win.thickness : win.unity ? parent.width : row.width + win.pad * 2
            height: win.vertical ? (win.unity ? parent.height : row.height + win.pad * 2) : win.thickness
            radius: win.unity ? 0 : Math.min(Theme.rXl * win.cfg.roundness, win.thickness / 2)
            topLeftRadius: win.attached && (win.atTop || edge === "left") ? 0 : radius
            topRightRadius: win.attached && (win.atTop || edge === "right") ? 0 : radius
            bottomLeftRadius: win.attached && (edge === "bottom" || edge === "left") ? 0 : radius
            bottomRightRadius: win.attached && (edge === "bottom" || edge === "right") ? 0 : radius
            readonly property color background: win.attached ? Theme.barBg : Theme.panelBg
            color: win.unity ? win.unityBg : Theme.alpha(background, background.a * win.cfg.opacity)
            border.width: win.cfg.border && !win.unity && !win.attached ? 1 : 0
            border.color: Theme.alpha(Theme.border, 0.6 * win.cfg.opacity)
            FrameFillet { host: dock; visible: win.attached && dock.fillet > 0; first: true }
            FrameFillet { host: dock; visible: win.attached && dock.fillet > 0; first: false }

            // Unity: a faint line where the launcher meets the desktop
            Rectangle {
                visible: win.unity
                x: win.edge === "left" ? parent.width - 1 : 0
                y: win.atTop ? parent.height - 1 : 0
                width: win.vertical ? 1 : parent.width
                height: win.vertical ? parent.height : 1
                color: Qt.rgba(1, 1, 1, 0.12)
            }

            // eases when apps come and go; while magnifying it follows the icons
            // directly, which already animate, so it never lags behind them
            Behavior on width { enabled: !win.vertical && !win.magnifying; Anim { area: "dock"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
            Behavior on height { enabled: win.vertical && !win.magnifying; Anim { area: "dock"; easing.bezierCurve: Theme.curves.emphasizedDecel } }

            Grid {
                id: row
                columns: win.vertical ? 1 : Math.max(1, win.ids.length)
                spacing: win.spacing
                // icons grow away from the screen edge
                verticalItemAlignment: win.atTop ? Grid.AlignTop : Grid.AlignBottom
                horizontalItemAlignment: win.edge === "right" ? Grid.AlignRight : Grid.AlignLeft
                // x / y rather than anchors (see the hit area): the icons sit on the dock's edge side
                // (Unity: from the start of the edge, not centered)
                x: win.edge === "left" ? win.pad : win.edge === "right" ? parent.width - width - win.pad : win.unity && !win.atTop ? win.pad : (parent.width - width) / 2
                y: win.atTop ? win.pad : win.edge === "bottom" ? parent.height - height - win.pad : win.unity ? win.pad : (parent.height - height) / 2

                Repeater {
                    // ScriptModel diffs by value, so unchanged ids keep their delegates
                    model: ScriptModel { values: win.ids }

                    Item {
                        id: app
                        required property string modelData
                        required property int index
                        readonly property bool sep: modelData === "|"
                        // the panel style's pills: launcher, overview, clock, weather
                        readonly property string part: modelData.startsWith("@") ? modelData.slice(1) : ""
                        readonly property var entry: sep || part ? null : Apps.lookup(modelData)
                        readonly property bool pinned: win.cfg.pinned.includes(modelData)
                        readonly property var windows: sep || part ? [] : win.myWindows.filter(w => (w.app_id || "").toLowerCase() === modelData.toLowerCase())
                        readonly property bool focused: windows.some(w => w.id === Niri.activeWindowId)
                        readonly property real center: win.restStart + (win.restStarts[index] ?? 0) + win.iconSize / 2
                        // A raised cosine flattens at the center and both ends of the zoom.
                        readonly property real mag: {
                            if (sep || part || !win.magnifying)
                                return 0;
                            const distance = Math.abs(win.mouse - center) / (win.iconSize * 2.2);
                            return distance < 1 ? (1 + Math.cos(Math.PI * distance)) / 2 : 0;
                        }
                        readonly property real size: win.iconSize * (1 + win.zoom * mag * win.hoverAmt)
                        property int cycle: 0

                        width: part ? (win.vertical ? win.iconSize : win.itemLen(modelData)) : sep ? (win.vertical ? win.iconSize : win.sepSize) : size
                        height: part ? (win.vertical ? win.itemLen(modelData) : win.iconSize) : sep ? (win.vertical ? win.sepSize : win.iconSize) : size

                        // ── Unity: the Dash button, a tile in the accent with the start icon ──
                        Rectangle {
                            visible: win.unity && app.part === "launcher"
                            anchors.fill: parent
                            radius: Math.round(width * 0.16)
                            gradient: Gradient {
                                GradientStop { position: 0; color: Qt.lighter(Theme.accent, dashArea.containsMouse ? 1.25 : 1.1) }
                                GradientStop { position: 1; color: Theme.mix(Theme.accent, Theme.accent2, 0.55) }
                            }
                            border.width: 1
                            border.color: Qt.rgba(1, 1, 1, 0.3)
                            scale: dashArea.pressed ? 0.92 : 1
                            Behavior on scale { Anim { area: "dock"; easing.bezierCurve: Theme.curves.springFast } }
                            FIcon {
                                anchors.centerIn: parent
                                icon: (Settings.data.bar.startIcon || "apps") === "flamenco" ? "local_fire_department" : "apps"
                                size: Math.round(win.iconSize * 0.58)
                                fill: 1
                                color: "#ffffff"
                            }
                            MouseArea {
                                id: dashArea
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: Panels.toggle("launcher", win.modelData.name)
                            }
                        }

                        // ── a dock button: the start button, the overview, the clock or the weather ──
                        Rectangle {
                            visible: app.part !== "" && !win.unity
                            anchors.fill: parent
                            radius: Theme.buttonRadius(width, height)
                            color: partArea.containsMouse ? Theme.alpha(Theme.text, 0.14) : app.part === "launcher" ? "transparent" : Theme.alpha(Theme.text, 0.07)
                            Behavior on color { CAnim { area: "dock" } }
                            scale: partArea.pressed && Theme.spatialMotion("dock") ? 0.97 : 1
                            Behavior on scale { Anim { area: "dock"; easing.bezierCurve: Theme.curves.springFast } }
                            FIcon {
                                visible: app.part === "launcher" || app.part === "overview"
                                anchors.centerIn: parent
                                icon: app.part === "launcher" ? ((Settings.data.bar.startIcon || "apps") === "flamenco" ? "local_fire_department" : "apps") : "overview_key"
                                size: Math.round(win.iconSize * (app.part === "launcher" ? 0.62 : 0.46))
                                fill: 1
                                color: app.part === "launcher" ? Theme.accent : Theme.text
                            }
                            FText {
                                visible: app.part === "clock"
                                anchors.centerIn: parent
                                text: Qt.formatTime(Time.now, Time.use24h ? I18n.tr("HH:mm") : "h:mm AP")
                                font.pixelSize: Math.round(win.iconSize * 0.32)
                                font.weight: Font.Medium
                            }
                            Row {
                                visible: app.part === "weather"
                                anchors.centerIn: parent
                                spacing: 4
                                FIcon { anchors.verticalCenter: parent.verticalCenter; icon: Weather.icon; size: Math.round(win.iconSize * 0.42); color: Theme.text }
                                FText { anchors.verticalCenter: parent.verticalCenter; text: Math.round(Weather.temp) + "°"; font.pixelSize: Math.round(win.iconSize * 0.32); font.weight: Font.Medium }
                            }
                            MouseArea {
                                id: partArea
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    const s = win.modelData.name;
                                    if (app.part === "launcher")
                                        Panels.toggle("launcher", s);
                                    else if (app.part === "overview")
                                        Niri.action(Niri.hyprland ? "overview" : "toggle-overview");
                                    else if (app.part === "clock")
                                        Panels.openControl("", s);
                                    else
                                        Panels.openDashboard("weather", s);
                                }
                            }
                        }
                        z: area.containsMouse ? 1 : 0
                        // no Behavior on the size: it follows the pointer every frame

                        // separator between pinned and other running apps
                        Rectangle {
                            visible: app.sep
                            anchors.centerIn: parent
                            width: win.vertical ? win.iconSize * 0.6 : 1
                            height: win.vertical ? 1 : win.iconSize * 0.6
                            color: Theme.alpha(Theme.text, 0.25)
                        }

                        // Unity: the tile behind the icon, lit in the icon's own color (dimmer when it isn't running)
                        Rectangle {
                            id: unityTile
                            visible: win.unity && !app.sep && !app.part
                            anchors.fill: parent
                            radius: Math.round(width * 0.16)
                            readonly property color lit: {
                                let best = null, score = -1;
                                for (let i = 0; i < tint.colors.length; i++) {
                                    const q = Qt.color(tint.colors[i]);
                                    const s = q.hsvSaturation * (0.35 + q.hsvValue);
                                    if (q.a > 0.5 && s > score) {
                                        score = s;
                                        best = q;
                                    }
                                }
                                return best ? Qt.hsva(best.hsvHue < 0 ? 0 : best.hsvHue, Math.min(0.8, best.hsvSaturation), 0.62, 1) : Theme.mix(Theme.surfaceHigh, Theme.accent2, 0.3);
                            }
                            gradient: Gradient {
                                GradientStop { position: 0; color: Theme.alpha(Qt.lighter(unityTile.lit, 1.25), app.windows.length ? 0.95 : 0.55) }
                                GradientStop { position: 1; color: Theme.alpha(unityTile.lit, app.windows.length ? 0.9 : 0.45) }
                            }
                            border.width: 1
                            border.color: Qt.rgba(1, 1, 1, area.containsMouse ? 0.5 : 0.22)
                            Behavior on border.color { CAnim { area: "dock" } }
                        }
                        ColorQuantizer {
                            id: tint
                            source: win.unity && !app.sep && !app.part ? appIcon.source : ""
                            depth: 2
                            rescaleSize: 16
                        }

                        AppIcon {
                            id: appIcon
                            visible: !app.sep && !app.part
                            anchors.fill: parent
                            anchors.margins: win.unity ? Math.round(app.width * 0.14) : 2
                            implicitSize: win.iconSize * (1 + win.zoom)
                            name: app.entry?.icon ?? app.modelData
                            scale: area.pressed ? 0.85 : 1
                            Behavior on scale { Anim { area: "dock"; easing.bezierCurve: Theme.curves.springFast } }
                            // tinted toward the accent (Settings → Dock → Tint icons)
                            layer.enabled: (win.cfg.tint ?? 0) > 0
                            layer.effect: MultiEffect {
                                colorization: win.cfg.tint ?? 0
                                colorizationColor: Theme.accent
                            }
                        }

                        // running indicator, on the screen-edge side
                        Rectangle {
                            readonly property bool dot: win.cfg.indicator === "dot"
                            readonly property real len: dot ? (app.windows.length > 0 ? 5 : 0) : app.focused ? 16 : app.windows.length > 0 ? 6 : 0
                            visible: !app.sep && !app.part && win.cfg.indicator !== "none" && win.cfg.indicator !== "count" && !win.unity
                            x: win.edge === "left" ? -width - 2 : win.edge === "right" ? parent.width + 2 : (parent.width - width) / 2
                            y: win.atTop ? -height - 2 : win.edge === "bottom" ? parent.height + 2 : (parent.height - height) / 2
                            width: win.vertical ? (dot ? len : 4) : len
                            height: win.vertical ? len : (dot ? len : 4)
                            radius: Math.min(width, height) / 2
                            color: app.focused ? Theme.accent : Theme.textDim
                            Behavior on width { Anim { area: "dock"; easing.bezierCurve: Theme.curves.spring } }
                            Behavior on height { Anim { area: "dock"; easing.bezierCurve: Theme.curves.spring } }
                        }

                        // count: a dot per window (up to four), on the screen-edge side
                        Grid {
                            visible: win.cfg.indicator === "count" && !win.unity && app.windows.length > 0
                            columns: win.vertical ? 1 : 4
                            spacing: 3
                            x: win.edge === "left" ? -width - 3 : win.edge === "right" ? parent.width + 3 : (parent.width - width) / 2
                            y: win.atTop ? -height - 2 : win.edge === "bottom" ? parent.height + 2 : (parent.height - height) / 2
                            Repeater {
                                model: Math.min(4, app.windows.length)
                                Rectangle {
                                    width: 5
                                    height: 5
                                    radius: 2.5
                                    color: app.focused ? Theme.accent : Theme.textDim
                                }
                            }
                        }

                        // Unity: a pip per window (up to three) on the edge side, an arrow on the other for the one in front
                        Column {
                            visible: win.unity && win.vertical && app.windows.length > 0
                            x: win.edge === "left" ? -win.pad + 1 : parent.width + win.pad - width - 1
                            y: (parent.height - height) / 2
                            spacing: -3
                            Repeater {
                                model: Math.min(3, app.windows.length)
                                Text { text: win.edge === "left" ? "▸" : "◂"; color: "#ffffff"; font.pixelSize: 9 }
                            }
                        }
                        Row {
                            visible: win.unity && !win.vertical && app.windows.length > 0
                            x: (parent.width - width) / 2
                            y: win.atTop ? -win.pad : parent.height + win.pad - height
                            spacing: 0
                            Repeater {
                                model: Math.min(3, app.windows.length)
                                Text { text: win.atTop ? "▾" : "▴"; color: "#ffffff"; font.pixelSize: 9 }
                            }
                        }
                        Text {
                            visible: win.unity && app.focused
                            text: win.edge === "left" ? "◂" : win.edge === "right" ? "▸" : win.atTop ? "▴" : "▾"
                            color: "#ffffff"
                            font.pixelSize: 12
                            x: win.edge === "left" ? parent.width + win.pad - width : win.edge === "right" ? -win.pad : (parent.width - width) / 2
                            y: win.atTop ? parent.height + win.pad - height : win.edge === "bottom" ? -win.pad : (parent.height - height) / 2
                        }

                        // the app's name, on the side away from the edge
                        Rectangle {
                            visible: win.cfg.labels && !app.sep && !app.part && area.containsMouse
                            x: win.edge === "left" ? parent.width + 8 : win.edge === "right" ? -width - 8 : (parent.width - width) / 2
                            y: win.atTop ? parent.height + 8 : win.edge === "bottom" ? -height - 8 : (parent.height - height) / 2
                            width: label.implicitWidth + 20
                            height: label.implicitHeight + 10
                            radius: Theme.rMd
                            color: Theme.panelBg
                            border.width: 1
                            border.color: Theme.alpha(Theme.border, 0.6)
                            FText {
                                id: label
                                anchors.centerIn: parent
                                text: app.entry?.name ?? app.modelData
                                font.pixelSize: Theme.fsSm
                            }
                        }

                        MouseArea {
                            id: area
                            enabled: !app.sep && !app.part
                            anchors.fill: parent
                            hoverEnabled: true
                            acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
                            cursorShape: Qt.PointingHandCursor
                            onClicked: mouse => {
                                const wins = app.windows;
                                if (mouse.button === Qt.RightButton) {
                                    // the app's focused window, else its first; none: Open / Unpin
                                    const w = wins.find(x => x.id === Niri.activeWindowId) ?? wins[0] ?? null;
                                    const p = app.mapToItem(null, 0, 0);
                                    menu.open(w, Qt.rect(p.x, p.y, app.width, app.height), app.modelData);
                                } else if (mouse.button === Qt.MiddleButton || wins.length === 0) {
                                    Apps.launch(app.entry);
                                } else {
                                    app.cycle = (app.cycle + (app.focused ? 1 : 0)) % wins.length;
                                    Niri.focusWindow(wins[app.cycle].id);
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
