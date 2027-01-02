pragma Singleton

import QtQuick
import Quickshell

// Design tokens: colors, shape, type, motion. Everything visual reads from here.
Singleton {
    id: root

    readonly property var a: Settings.data.appearance
    readonly property bool dark: a.mode !== "light"
    readonly property string paletteName: a.palette
    readonly property var basePalette: (paletteName === "wallpaper" && ColorGen.available) ? (dark ? ColorGen.dark : ColorGen.light) : Palettes.get(paletteName, dark)
    readonly property var palette: withContrast(withText(withAccent(basePalette, a.accentOverride), a.textColor))
    // what apps get (App Theming): the same, or without the shell's own text color
    readonly property var appPalette: (a.textColorApps ?? true) ? palette : withContrast(withAccent(basePalette, a.accentOverride))

    // Appearance → Accent color: swap the palette's accent (and pick readable text on it)
    function withAccent(p, c) {
        if (!/^#[0-9a-fA-F]{6}$/.test(c || ""))
            return p;
        const o = Object.assign({}, p);
        const q = Qt.color(c);
        o.accent = c;
        o.onAccent = String(onColor(q));
        return o;
    }

    // Appearance → Text color: the palette's text (and its dimmer one, mixed toward the background)
    function withText(p, c) {
        const col = c === "accent" ? p.accent : c;
        if (!/^#[0-9a-fA-F]{6}$/.test(col || ""))
            return p;
        const o = Object.assign({}, p);
        o.text = col;
        o.textDim = String(mix(Qt.color(col), Qt.color(p.bg), 0.38));
        return o;
    }
    // Accessibility → High contrast: text all the way to white or black, and lines you can see
    function withContrast(p) {
        if (!a.highContrast)
            return p;
        const o = Object.assign({}, p), ink = dark ? "#ffffff" : "#000000";
        o.text = ink;
        o.textDim = String(mix(Qt.color(ink), Qt.color(p.bg), 0.18));
        o.border = String(mix(Qt.color(ink), Qt.color(p.bg), 0.45));
        return o;
    }
    // how far apart two colors' lightness is (WCAG contrast, 1–21)
    function contrast(x, y) {
        const lum = c => {
            const f = v => v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
            const q = Qt.color(c);
            return 0.2126 * f(q.r) + 0.7152 * f(q.g) + 0.0722 * f(q.b);
        };
        const a1 = lum(x), b1 = lum(y);
        return (Math.max(a1, b1) + 0.05) / (Math.min(a1, b1) + 0.05);
    }

    // ── Colors ──
    // Palette switches cross-fade: `t` runs 0 → 1 from the previous palette to
    // the new one. (A Behavior per color would be simpler, but Behaviors on a
    // non-Item object crash Qt 6.12 during deferred creation.)
    readonly property var roles: ["bg", "surface", "surfaceHigh", "surfaceHighest", "border", "text", "textDim", "accent", "onAccent", "accent2", "accent3", "error", "warning", "success"]
    property var from: palette
    property real t: 1

    onPaletteChanged: {
        const snap = {};
        for (const r of roles)
            snap[r] = String(root[r]);
        from = snap;
        t = 0;
        fade.restart();
    }

    NumberAnimation {
        id: fade
        target: root
        property: "t"
        from: 0
        to: 1
        duration: root.durXl
        easing.type: Easing.BezierSpline
        easing.bezierCurve: root.curves.standard
    }

    function role(r) {
        return t >= 1 ? Qt.color(palette[r]) : mix(Qt.color(from[r]), Qt.color(palette[r]), t);
    }

    readonly property color bg: role("bg")
    readonly property color surface: role("surface")
    readonly property color surfaceHigh: role("surfaceHigh")
    readonly property color surfaceHighest: role("surfaceHighest")
    readonly property color border: role("border")
    readonly property color text: role("text")
    readonly property color textDim: role("textDim")
    readonly property color accent: role("accent")
    // Qt can interpret a binding named onX as a signal handler. Keep the
    // public names as aliases so foreground colors follow palette changes.
    readonly property color accentText: role("onAccent")
    readonly property alias onAccent: root.accentText
    readonly property color accent2: role("accent2")
    readonly property color accent3: role("accent3")
    readonly property color error: role("error")
    readonly property color warning: role("warning")
    readonly property color success: role("success")
    readonly property color shadow: "#000000"
    // the text cursor (Appearance → Text cursor)
    readonly property color caret: a.caretColor === "text" ? text : /^#[0-9a-fA-F]{6}$/.test(a.caretColor || "") ? a.caretColor : accent

    // Tonal containers keep selected controls quieter than primary actions.
    readonly property bool charcoal: dark && paletteName === "noir" && !a.highContrast
    readonly property color accentContainer: charcoal ? mix(surface, accent, 0.16) : mix(surfaceHigh, accent, dark ? 0.24 : 0.16)
    readonly property color containerText: contrast(text, accentContainer) >= 4.5 ? text : onColor(accentContainer)
    readonly property alias onAccentContainer: root.containerText

    // Choose the foreground against the actual fill, including custom tile tints.
    function onColor(fill) {
        const light = Qt.color("#ffffff");
        const ink = Qt.color("#000000");
        return contrast(light, fill) >= contrast(ink, fill) ? light : ink;
    }

    // Material 3 surface roles. Surface finishes are flat throughout the shell.
    readonly property color surfaceStroke: a.highContrast ? border : alpha(border, 0.7)
    readonly property color cardSurface: surfaceHigh
    readonly property color controlSurface: dark ? surfaceHigh : mix(surfaceHigh, text, 0.045)

    // ── transparency (Appearance → Transparency) ──
    // each part's opacity (-1: the panels'), all scaled by the whole-UI slider
    function opacityOf(v) {
        if (a.highContrast)
            return 1;
        const own = v === undefined || v < 0 ? a.panelOpacity : v;
        return Math.max(0, Math.min(1, own * (a.uiOpacity ?? 1)));
    }
    readonly property real panelOp: opacityOf(a.panelOpacity)
    readonly property real barOp: opacityOf(a.barOpacity)
    readonly property real popupOp: opacityOf(a.popupOpacity)
    readonly property real switcherOp: opacityOf(a.switcherOpacity)
    readonly property real settingsOp: opacityOf(a.settingsOpacity ?? 1)
    readonly property color unitySurface: mix(dark ? shadow : surface, accent2, 0.18)
    readonly property color panelBg: alpha(surface, panelOp)
    readonly property color barBg: alpha(bg, barOp)
    readonly property color popupBg: alpha(surface, popupOp)
    readonly property color switcherBg: alpha(surface, switcherOp)
    // panels grow out of the bar as one surface (not with the islands bar style)
    readonly property bool blendPanels: a.blendPanels && !["islands", "capsule", "minimal"].includes(Settings.data.bar.style) && Settings.data.bar.position !== "free" && !barFit

    // At the default 98% opacity or higher, a small overlap hides
    // fractional-scale seams. Compare in 8-bit alpha to allow for rounding.
    function canOverlap(c: color): bool {
        return Math.round(c.a * 255) >= 250;
    }

    function alpha(c, value) {
        return Qt.rgba(c.r, c.g, c.b, value);
    }

    function mix(c1, c2, t) {
        // colors given as text ("#ffffff") too: read as colors, or the result is no color at all
        if (typeof c1 === "string")
            c1 = Qt.color(c1);
        if (typeof c2 === "string")
            c2 = Qt.color(c2);
        return Qt.rgba(c1.r * (1 - t) + c2.r * t, c1.g * (1 - t) + c2.g * t, c1.b * (1 - t) + c2.b * t, c1.a * (1 - t) + c2.a * t);
    }

    // ── Shape ──
    // radii and spacing grow with the UI scale, like the text, so a bigger UI
    // keeps its proportions instead of crowding (they used to stay fixed)
    readonly property real round: Math.max(0, a.roundness)
    readonly property int rXs: Math.round(2 * round * scale)
    readonly property int rSm: Math.round(4 * round * scale)
    readonly property int rMd: Math.round(6 * round * scale)
    readonly property int rLg: Math.round(8 * round * scale)
    readonly property int rXl: Math.round(12 * round * scale)

    readonly property int rXxl: Math.round(24 * round * scale)
    readonly property int cardRadius: Math.round(16 * round * scale)
    readonly property int panelRadius: Math.round(28 * round * scale)

    // Fully round small actions at normal roundness, including vertical bar chips.
    function buttonRadius(w, h) {
        return Math.max(0, Math.min(w, h)) * 0.5 * Math.min(1, round);
    }

    readonly property int searchHeight: Math.max(Math.round(56 * scale), fsMd + sp5)
    readonly property int controlHeight: Math.round(40 * scale)
    readonly property int fieldHeight: Math.round(44 * scale)
    readonly property int pageMaxWidth: Math.round(820 * scale)

    readonly property int gap: Math.round(8 * scale)
    readonly property int sp1: Math.round(4 * scale)
    readonly property int sp2: Math.round(8 * scale)
    readonly property int sp3: Math.round(12 * scale)
    readonly property int sp4: Math.round(16 * scale)
    readonly property int sp5: Math.round(24 * scale)
    readonly property int sp6: Math.round(32 * scale)

    // ── Rhythm ──
    // One distance between the screen's edge, the bar, panels, pop-ups and windows:
    // the windows' gap (Settings → Windows & Layout), so a floating bar, a panel and
    // a window all line up along the same edge.
    readonly property int edge: Math.max(4, Math.min(24, Settings.data.windows.gaps ?? 12))

    // ── Type ──
    readonly property real scale: a.uiScale > 0 ? a.uiScale : 1
    readonly property real textScale: scale * Math.max(1, Math.min(1.3, a.textScale || 1))
    readonly property string fontFamily: a.fontFamily
    readonly property string monoFamily: a.monoFamily
    // Icons come from the bundled Material Symbols font (assets/fonts), so no
    // system install is needed. Falls back to an installed copy by family name.
    readonly property string iconFont: iconLoader.status === FontLoader.Ready ? iconLoader.name : "Material Symbols Rounded"

    FontLoader {
        id: iconLoader
        source: "file://" + Quickshell.shellDir + "/assets/fonts/MaterialSymbolsRounded.ttf"
    }

    // Google Sans Flex / Code, the default text fonts, also bundled (the package
    // also links them into /usr/share/fonts for other apps and the greeter).
    // Loading them registers the families for the whole shell.
    FontLoader { source: "file://" + Quickshell.shellDir + "/assets/fonts/GoogleSansFlex.ttf" }
    FontLoader { source: "file://" + Quickshell.shellDir + "/assets/fonts/GoogleSansCode.ttf" }
    FontLoader { source: "file://" + Quickshell.shellDir + "/assets/fonts/GoogleSansCode-Italic.ttf" }

    // icon look (Settings → Appearance): filled and a little heavier by default,
    // like Material 3 Expressive
    readonly property real iconFill: a.iconStyle === "outlined" ? 0 : 1
    readonly property int iconWeight: a.iconWeight > 0 ? a.iconWeight : 500
    readonly property int fsXs: Math.round(11 * textScale)
    readonly property int fsSm: Math.round(12 * textScale)
    readonly property int fsMd: Math.round(14 * textScale)
    readonly property int fsLg: Math.round(16 * textScale)
    readonly property int fsXl: Math.round(20 * textScale)
    readonly property int fsXxl: Math.round(28 * textScale)
    readonly property int iconSize: Math.round(20 * scale)

    // ── Bar ──
    readonly property var barCfg: Settings.data.bar
    // the edge it's on: a corner (top-left…) is on the top or bottom edge
    readonly property string barPos: ["top", "bottom", "left", "right"].includes(barCfg.position) ? barCfg.position
        : String(barCfg.position).startsWith("bottom-") ? "bottom" : "top"
    // in a corner: which end of the edge ("" when not)
    readonly property string barCorner: /^(top|bottom)-(left|right)$/.test(barCfg.position) ? barCfg.position.split("-")[1] : ""
    // the bar's length: the whole edge, or (fit) just around its widgets, at the start / center / end of the edge
    readonly property bool barFit: barCorner !== "" || barCfg.position === "free" || barCfg.style === "capsule" || barCfg.length === "fit"
    readonly property string barAlign: barCorner === "left" ? "start" : barCorner === "right" ? "end" : barCfg.style === "capsule" && barCfg.length !== "fit" ? "center" : (barCfg.align || "center")
    // how the widgets sit on a full-length bar: spread (left / center / right sections at
    // the ends and the middle) or packed together at the start, center or end
    readonly property string barArrange: barFit ? "packed" : (barCfg.arrange || "spread")
    readonly property bool barVertical: barPos === "left" || barPos === "right"
    // panels hang from the top unless the bar is at the bottom
    readonly property bool barTop: barPos !== "bottom"
    // bar thickness (height when horizontal, width when vertical)
    readonly property int barHeight: Math.round(barCfg.height * scale)
    readonly property string barStyle: barCfg.style || "islands"
    // styles that sit flush on the screen's edge
    readonly property bool barFlush: barStyle === "attached" || barStyle === "framed" || barNotch
    // notch: each section is a tab growing out of the screen frame (or the bare edge)
    readonly property bool barNotch: barStyle === "notch" && barCfg.position !== "free"
    // one notch along the whole edge, this far from the screen's corners (0: a notch per section)
    readonly property int barEnds: barNotch && !barFit ? Math.max(0, Math.round((barCfg.endMargin ?? 0) * scale)) : 0
    // the screen frame's band, 0 without it (Modules/Frame)
    readonly property int frameInset: a.screenFrame ? Math.max(0, Math.min(24, a.frameWidth ?? 6)) : 0
    readonly property int notchRadius: Math.max(0, Math.min(barRadiusSetting >= 0 ? Math.round(barRadiusSetting * scale) : rLg, Math.floor((barHeight - frameInset) / 2)))
    readonly property int notchPad: barInset + sp1       // from a notch's side to its first / last widget
    // panels growing out of a notch or the frame curve like the desktop's own corners
    readonly property int panelCurve: Math.max(rXl, a.screenFrame ? Math.min(48, a.frameRadius ?? 18) : 0)
    // the bar's distance from the screen edge: its own setting, else the windows' gap
    readonly property int barMargin: barFlush ? 0 : (barCfg.margin ?? -1) >= 0 ? Math.round(barCfg.margin * scale) : edge

    // Bar metrics: every style is built from these, so items sit the same distance
    // from the bar's (or their group's) edges on all four sides, and rounded
    // shapes nest (an item's radius plus its inset is its container's radius).
    //  - barInset: space around items inside the bar (or an island)
    //  - barGroup: height of a section's pill (framed / capsule pills inside a bar)
    //  - barItem:  height of a bar item (icon buttons, chips)
    readonly property bool barPills: barStyle === "framed"
    readonly property int barInset: Math.max(3, Math.round(barHeight * 0.125))
    readonly property int barPillPad: Math.max(2, Math.round(barInset * 0.66))
    readonly property int barGroup: barPills ? barHeight - 2 * barPillPad : barHeight
    readonly property int barItem: barPills ? barGroup - 2 * barPillPad : barHeight - 2 * barInset
    // space between items in a section
    // bar icons (Settings → Bar → Icon size), never bigger than the item they sit in
    readonly property int barIcon: Math.min(barItem, Math.round(18 * (barCfg.iconScale ?? 1)))
    readonly property int barIconSm: Math.min(barItem, Math.round(16 * (barCfg.iconScale ?? 1)))
    readonly property int barSpacing: Math.round(Math.max(2, barInset * 0.8) * (barCfg.spacing > 0 ? barCfg.spacing : LayoutDefaults.defaults.bar.spacing))
    // the bar's own corner radius: its setting (px), else the theme's, never more than a full round end
    readonly property int barRadiusSetting: barStyle === "islands" ? (barCfg.islandRadius ?? 15) : (barCfg.radius ?? -1)
    readonly property int barRadius: Math.min(barRadiusSetting >= 0 ? Math.round(barRadiusSetting * scale) : rLg, Math.floor(barHeight / 2))

    // ── Motion ──
    readonly property real speed: a.animSpeed
    readonly property string motion: ["expressive", "smooth", "snappy", "minimal"].includes(a.motionStyle) ? a.motionStyle : "expressive"
    // snappy and minimal also shorten everything a bit
    readonly property real styleFactor: motion === "snappy" ? 0.7 : motion === "minimal" ? 0.85 : 1
    function dur(ms) {
        return !Number.isFinite(speed) || speed <= 0 ? 0 : Math.max(0, Math.round(ms * styleFactor / speed));
    }
    // Area overrides apply once, after the global speed and motion style.
    function areaSpeed(area) {
        const areas = a.motionAreas || {};
        const value = Number(areas[area] ?? (["control", "calendar"].includes(area) ? areas.panels : undefined) ?? 1);
        return Number.isFinite(value) ? Math.max(0, value) : 1;
    }
    function durA(area, ms) {
        const m = areaSpeed(area);
        return m <= 0 ? 0 : Math.round(dur(ms) / m);
    }
    readonly property var motionDefaults: ({ feedback: 120, color: 170, fade: 160, shape: 210, move: 260, enter: 320, exit: 210, palette: 650 })
    readonly property var motionTiming: {
        const out = Object.assign({}, motionDefaults);
        for (const key in motionDefaults) {
            const value = Number((a.motionDurations || {})[key] ?? motionDefaults[key]);
            if (Number.isFinite(value))
                out[key] = Math.max(0, Math.min(3000, value));
        }
        return out;
    }
    readonly property real springStrength: Math.max(0, Math.min(1, a.springStrength ?? 0.65))
    readonly property bool ambientMotion: a.ambientMotion !== false && spatialMotion()
    function travel(distance, area = "") {
        return spatialMotion(area) ? distance * Math.max(0, Math.min(2, a.effectDistance ?? 1)) : 0;
    }
    function revealScale(progress, amount, area = "panels") {
        return 1 - (1 - progress) * travel(amount, area);
    }
    readonly property bool pageSlide: a.pageEffect !== "fade" && a.pageEffect !== "none" && spatialMotion("panels")
    function pageDuration(area = "panels") {
        return a.pageEffect === "none" ? 0 : motionDuration("move", area);
    }
    function motionDuration(role, area = "") {
        return durA(area, motionTiming[role] ?? motionTiming.move);
    }
    function spatialMotion(area = "") {
        return motion !== "minimal" && speed > 0 && areaSpeed(area) > 0;
    }
    readonly property bool hoverZoom: a.hoverZoom !== false && spatialMotion()
    readonly property bool ripple: a.ripple !== false && spatialMotion()
    readonly property int durShort: motionDuration("fade")
    readonly property int durMed: motionDuration("move")
    readonly property int durLong: motionDuration("enter")
    readonly property int durXl: motionDuration("palette")

    // Bezier splines, from the Material 3 expressive motion spec.
    // The motion style swaps these, so every animation follows it: expressive keeps the
    // springs' overshoot, smooth and minimal drop it, snappy uses quick decelerations.
    readonly property QtObject curves: QtObject {
        readonly property string m: root.motion
        readonly property list<real> standard: m === "snappy" ? [0.2, 0, 0, 1, 1, 1] : [0.25, 0.05, 0.25, 1, 1, 1]
        readonly property list<real> standardAccel: [0.3, 0, 1, 1, 1, 1]
        readonly property list<real> standardDecel: [0.2, 0.1, 0.25, 1, 1, 1]
        readonly property list<real> emphasized: m === "snappy" || m === "minimal" ? [0.2, 0, 0, 1, 1, 1] : [0.05, 0, 2 / 15, 0.06, 1 / 6, 0.4, 5 / 24, 0.82, 0.25, 1, 1, 1]
        readonly property list<real> emphasizedAccel: m === "snappy" ? [0.3, 0, 0.8, 0.15, 1, 1] : [0.32, 0, 0.58, 0.92, 1, 1]
        readonly property list<real> emphasizedDecel: m === "snappy" ? [0.12, 0.45, 0.18, 1, 1, 1] : [0.2, 0.2, 0.22, 1, 1, 1]
        readonly property list<real> spring: m === "expressive" ? [0.24, 0.16, 0.26, 1 + 0.16 * root.springStrength, 1, 1] : m === "snappy" ? [0.1, 0.6, 0.2, 1, 1, 1] : emphasizedDecel
        readonly property list<real> springFast: m === "expressive" ? [0.2, 0.26, 0.24, 1 + 0.22 * root.springStrength, 1, 1] : m === "snappy" ? [0.1, 0.6, 0.2, 1, 1, 1] : emphasizedDecel
    }
}
