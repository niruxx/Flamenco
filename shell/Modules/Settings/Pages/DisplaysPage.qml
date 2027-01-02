import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs as Dialogs
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    FButton { visible: Biri.profile; text: I18n.tr("Biri scrolling and isolation"); variant: "tonal"; onClicked: Biri.open("devices") }
    panes: [
        { value: "displays", label: I18n.tr("Displays") },
        { value: "brightness", label: I18n.tr("Brightness") },
        { value: "virtual-displays", label: I18n.tr("Virtual displays") }
    ]
    title: I18n.tr("Display & Theme")
    subtitle: I18n.tr("Arrange monitors, adjust scaling and customize your theme.")

    property var draft: []
    property string selected: ""
    readonly property var ordered: Settings.data.displays.primaryFirst
        ? draft.slice().sort((a, b) => Number(b.name === Displays.primary) - Number(a.name === Displays.primary))
        : draft
    property string virtualStatus: ""
    property bool virtualSupported: Niri.hyprland
    property bool virtualSupportChecked: Niri.hyprland
    readonly property var sel: draft.find(o => o.name === selected) ?? null
    readonly property var selInfo: Displays.outputs.find(o => o.name === selected) ?? null
    readonly property bool dirty: JSON.stringify(draft) !== JSON.stringify(Displays.specFrom(Displays.outputs))
    readonly property var virtualOutputs: Displays.outputs.filter(o => Niri.hyprland
        ? o.name.startsWith("HEADLESS-")
        : o.name.startsWith("HEADLESS-FLAMENCO-"))

    function createVirtual() {
        if (virtualProcess.running)
            return;
        virtualStatus = I18n.tr("Creating virtual display…");
        virtualProcess.command = [Paths.bin, "display", "virtual-create", "--json", JSON.stringify({
            name: virtualName.text.trim(),
            width: parseInt(virtualWidth.text, 10),
            height: parseInt(virtualHeight.text, 10),
            refresh: Number(virtualRefresh.text)
        })];
        virtualProcess.running = true;
    }

    function removeVirtual(name) {
        if (virtualProcess.running)
            return;
        virtualStatus = I18n.tr("Removing virtual display…");
        virtualProcess.command = [Paths.bin, "display", "virtual-remove", name];
        virtualProcess.running = true;
    }

    function reset() {
        draft = Displays.specFrom(Displays.outputs);
        if (!draft.some(o => o.name === selected))
            selected = ordered.find(o => o.enabled)?.name ?? ordered[0]?.name ?? "";
    }

    function update(name, patch) {
        draft = draft.map(o => {
            if (o.name !== name)
                return o;
            const n = Object.assign({}, o, patch);
            // on Hyprland the scale has to suit the resolution: a new mode re-snaps it
            if (Niri.hyprland && n.mode)
                n.scale = cleanScale(n.mode.w, n.mode.h, n.scale ?? 1);
            return n;
        });
    }

    // the scale nearest `want` Hyprland accepts for a w × h mode: a multiple of 1/120
    // that divides both evenly (the scaled size has to be whole pixels)
    function cleanScale(w, h, want) {
        if (!w || !h)
            return want;
        const k0 = Math.max(1, Math.round(want * 120));
        for (let d = 0; d <= 120; d++)
            for (const k of [k0 - d, k0 + d])
                if (k > 0 && (w * 120) % k === 0 && (h * 120) % k === 0)
                    return k / 120;
        return want;
    }

    // logical (scaled, rotated) size in niri's layout coordinates
    function logicalSize(o) {
        if (!o || !o.mode)
            return { w: 0, h: 0 };
        const rot = ["90", "270", "flipped-90", "flipped-270"].includes(o.transform);
        return { w: Math.round((rot ? o.mode.h : o.mode.w) / o.scale), h: Math.round((rot ? o.mode.w : o.mode.h) / o.scale) };
    }

    // Drop a display at (nx, ny), snapping its edges to neighbours.
    function drop(name, nx, ny) {
        const me = draft.find(o => o.name === name);
        const s = logicalSize(me);
        const snap = 80;
        let bx = nx, by = ny, bdx = snap, bdy = snap;
        for (const o of draft) {
            if (o.name === name || !o.enabled || !o.mode)
                continue;
            const t = logicalSize(o);
            for (const cx of [o.x + t.w, o.x - s.w, o.x, o.x + t.w - s.w])
                if (Math.abs(cx - nx) < bdx) { bdx = Math.abs(cx - nx); bx = cx; }
            for (const cy of [o.y + t.h, o.y - s.h, o.y, o.y + t.h - s.h])
                if (Math.abs(cy - ny) < bdy) { bdy = Math.abs(cy - ny); by = cy; }
        }
        update(name, { x: Math.round(bx), y: Math.round(by) });
        // keep the layout anchored at 0,0
        const on = draft.filter(o => o.enabled && o.mode);
        const mx = Math.min(...on.map(o => o.x)), my = Math.min(...on.map(o => o.y));
        if (mx !== 0 || my !== 0)
            draft = draft.map(o => Object.assign({}, o, { x: o.x - mx, y: o.y - my }));
    }

    Component.onCompleted: {
        reset();
        Displays.refresh();
        if (!Niri.hyprland)
            virtualSupportProcess.running = true;
    }

    Process {
        id: virtualSupportProcess
        command: [Paths.bin, "display", "virtual-support", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const support = JSON.parse(text);
                    page.virtualSupported = !!support.supported;
                    page.virtualSupportChecked = true;
                    if (!support.supported && Niri.isNiri)
                        page.virtualStatus = I18n.tr("Virtual outputs require a niri build with virtual-output IPC support.");
                } catch (error) {
                    page.virtualSupported = Niri.hyprland;
                    page.virtualSupportChecked = true;
                }
            }
        }
    }

    Process {
        id: virtualProcess
        stdout: StdioCollector {
            onStreamFinished: if (text.trim()) page.virtualStatus = text.trim().split("\n").pop();
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) page.virtualStatus = text.trim().split("\n").pop().replace(/^flamenco: /, "");
        }
        onExited: exitCode => {
            if (exitCode !== 0 && page.virtualStatus === I18n.tr("Creating virtual display…"))
                page.virtualStatus = I18n.tr("Virtual display operation failed.");
            Displays.refresh();
        }
    }

    Connections {
        target: Displays
        function onOutputsChanged() {
            if (!Displays.confirming)
                page.reset();
        }
    }

    // ── arrangement ──
    Group {
        pane: "displays"
        title: I18n.tr("Display")

        Item {
            id: canvas
            Layout.fillWidth: true
            Layout.leftMargin: Theme.sp3
            Layout.rightMargin: Theme.sp3
            implicitHeight: canvas.shown.length ? Math.round(116 * Theme.scale) : Theme.controlHeight

            readonly property var shown: page.draft.filter(o => o.enabled && o.mode)
            readonly property var bbox: {
                if (shown.length === 0)
                    return { x: 0, y: 0, w: 1, h: 1 };
                let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
                for (const o of shown) {
                    const s = page.logicalSize(o);
                    x0 = Math.min(x0, o.x); y0 = Math.min(y0, o.y);
                    x1 = Math.max(x1, o.x + s.w); y1 = Math.max(y1, o.y + s.h);
                }
                return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
            }
            readonly property real k: Math.min(Math.max(1, width - 32) / bbox.w, Math.max(1, height - 12) / bbox.h)
            readonly property real ox: (width - bbox.w * k) / 2 - bbox.x * k
            readonly property real oy: (height - bbox.h * k) / 2 - bbox.y * k

            FText {
                anchors.centerIn: parent
                visible: canvas.shown.length === 0
                text: Displays.loading ? I18n.tr("Reading displays from niri…") : I18n.tr("No displays reported by niri")
                dim: true
            }

            Repeater {
                model: canvas.shown

                Rectangle {
                    id: mon
                    required property var modelData
                    readonly property var size: page.logicalSize(modelData)
                    readonly property bool isSel: modelData.name === page.selected
                    property real dx: 0
                    property real dy: 0

                    x: canvas.ox + modelData.x * canvas.k + dx
                    y: canvas.oy + modelData.y * canvas.k + dy
                    width: size.w * canvas.k
                    height: size.h * canvas.k
                    radius: Theme.rSm
                    color: isSel ? Theme.mix(Theme.surface, Theme.accent, 0.13) : Theme.surface
                    border.width: isSel ? 2 : 1
                    border.color: isSel ? Theme.accent : Theme.alpha(Theme.text, 0.24)
                    z: drag.active ? 2 : isSel ? 1 : 0
                    scale: drag.active ? 1.03 : 1

                    Behavior on color { CAnim {} }
                    Behavior on scale { Anim { duration: Theme.durShort } }

                    clip: true
                    Column {
                        anchors.centerIn: parent
                        spacing: 2
                        FText {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: (mon.modelData.name === Displays.primary ? "★ " : "") + mon.modelData.name
                            font.weight: Font.Bold
                            color: mon.isSel ? Theme.accent : Theme.text
                        }
                        FText {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: mon.modelData.mode.w + "×" + mon.modelData.mode.h + " · " + Math.round(mon.modelData.mode.r / 1000) + " Hz"
                            dim: true
                            font.pixelSize: Theme.fsXs
                        }
                    }

                    DragHandler {
                        id: drag
                        target: null
                        cursorShape: Qt.ClosedHandCursor
                        onActiveTranslationChanged: {
                            mon.dx = activeTranslation.x;
                            mon.dy = activeTranslation.y;
                        }
                        onActiveChanged: {
                            if (active) {
                                page.selected = mon.modelData.name;
                                return;
                            }
                            const nx = mon.modelData.x + mon.dx / canvas.k;
                            const ny = mon.modelData.y + mon.dy / canvas.k;
                            mon.dx = 0;
                            mon.dy = 0;
                            page.drop(mon.modelData.name, nx, ny);
                        }
                    }
                    TapHandler {
                        onTapped: page.selected = mon.modelData.name
                    }
                    HoverHandler { cursorShape: Qt.OpenHandCursor }
                }
            }
        }

        GridLayout {
            visible: !!page.sel?.enabled
            Layout.fillWidth: true
            columns: width >= 600 * Theme.scale ? 3 : 1
            uniformCellWidths: true
            columnSpacing: 0
            rowSpacing: 0
            readonly property bool groupedRows: true
            readonly property bool separateColumns: columns > 1

            SettingRow {
                id: resolutionField
                title: I18n.tr("Resolution")
                FDropdown {
                    width: resolutionField.controlWidth
                    readonly property var sizes: {
                        const seen = {}, out = [];
                        for (const m of page.selInfo?.modes ?? []) {
                            const key = m.w + "x" + m.h;
                            if (seen[key])
                                continue;
                            seen[key] = true;
                            out.push({ value: key, label: m.w + " × " + m.h + (m.preferred ? I18n.tr("  (native)") : ""), area: m.w * m.h });
                        }
                        return out.sort((a, b) => b.area - a.area);
                    }
                    options: sizes
                    current: page.sel?.mode ? page.sel.mode.w + "x" + page.sel.mode.h : ""
                    onSelected: v => {
                        // keep the closest refresh rate at the new resolution
                        const [w, h] = v.split("x").map(Number);
                        const cands = page.selInfo.modes.filter(m => m.w === w && m.h === h);
                        const r = page.sel.mode?.r ?? 60000;
                        cands.sort((a, b) => Math.abs(a.r - r) - Math.abs(b.r - r));
                        page.update(page.selected, { mode: cands[0] });
                    }
                }
            }

            SettingRow {
                id: refreshField
                title: I18n.tr("Refresh rate")
                FDropdown {
                    width: refreshField.controlWidth
                    options: (page.selInfo?.modes ?? []).filter(m => page.sel?.mode && m.w === page.sel.mode.w && m.h === page.sel.mode.h).sort((a, b) => b.r - a.r).map(m => ({ value: m.r, label: (m.r / 1000).toFixed(2) + " Hz" + (m.preferred ? I18n.tr("  (preferred)") : "") }))
                    current: page.sel?.mode?.r ?? 0
                    onSelected: v => {
                        const m = page.selInfo.modes.find(x => x.w === page.sel.mode.w && x.h === page.sel.mode.h && x.r === v);
                        if (m)
                            page.update(page.selected, { mode: m });
                    }
                }
            }

            SettingRow {
                id: scaleField
                title: I18n.tr("Scale")
                FDropdown {
                    width: scaleField.controlWidth
                    // Hyprland only takes scales that divide the mode evenly: offer the nearest of those
                    options: {
                        const wanted = [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 3];
                        const m = page.sel?.mode;
                        const list = Niri.hyprland && m ? wanted.map(v => page.cleanScale(m.w, m.h, v)) : wanted;
                        return [...new Set(list)].map(v => ({ value: v, label: Math.round(v * 100) + "%" }));
                    }
                    current: page.sel?.scale ?? 1
                    onSelected: v => page.update(page.selected, { scale: v })
                }
            }
        }
        FText {
            visible: !!page.sel?.enabled
            Layout.fillWidth: true
            Layout.leftMargin: Theme.sp3
            Layout.rightMargin: Theme.sp3
            Layout.bottomMargin: Theme.sp3
            dim: true
            font.pixelSize: Theme.fsSm
            wrapMode: Text.Wrap
            text: page.sel ? I18n.tr("Looks like ") + page.logicalSize(page.sel).w + " × " + page.logicalSize(page.sel).h + "  ·  " + I18n.tr("Drag screens to arrange them.") : ""
        }
    }

    GridLayout {
        visible: page.dirty || Displays.confirming
        Layout.fillWidth: true
        columns: width < 490 * Theme.scale ? 2 : 4
        rowSpacing: Theme.sp2
        columnSpacing: Theme.sp2

        FButton {
            text: I18n.tr("Apply")
            icon: "check"
            disabled: !page.dirty || Displays.busy || Displays.confirming
            onClicked: Displays.tryApply(page.draft)
        }
        FButton {
            text: I18n.tr("Reset")
            icon: "undo"
            variant: "outlined"
            disabled: !page.dirty
            onClicked: page.reset()
        }
        FText {
            Layout.fillWidth: true
            Layout.columnSpan: 2
            text: I18n.tr("Changes revert after 15 seconds unless you keep them.")
            dim: true
            wrapMode: Text.Wrap
            font.pixelSize: Theme.fsSm
        }
    }

    Group {
        pane: "displays"
        title: I18n.tr("Appearance")
        DarkModeRow { title: I18n.tr("Dark theme") }
        AccentRow { title: I18n.tr("Accent color") }
    }

    Group {
        pane: "displays"
        SettingRow {
            title: I18n.tr("Night light")
            subtitle: Toggles.nightLight ? Toggles.status : ""
            FSwitch {
                accessibleName: I18n.tr("Night light")
                checked: Toggles.nightLight
                onToggled: on => Toggles.setNightLight(on)
            }
        }
        SliderRow {
            title: I18n.tr("Warmth")
            target: Settings.data.night
            key: "temperature"
            from: 2000
            to: 6000
            stepSize: 100
            suffix: " K"
            accent: "#f4bd91"
        }
        ChoiceRow {
            title: I18n.tr("Schedule")
            target: Settings.data.night
            key: "schedule"
            segWidth: 140
            options: [{ value: "off", label: I18n.tr("Manually") }, { value: "sun", label: I18n.tr("Sunset to sunrise") }, { value: "custom", label: I18n.tr("Set times") }]
        }
        TextRow { visible: Settings.data.night.schedule === "custom"; title: I18n.tr("From"); target: Settings.data.night; key: "from"; placeholder: "21:00" }
        TextRow { visible: Settings.data.night.schedule === "custom"; title: I18n.tr("To"); target: Settings.data.night; key: "to"; placeholder: "07:00" }
    }

    Group {
        pane: "displays"
        title: I18n.tr("Arrangement")
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: Theme.sp3
            Layout.rightMargin: Theme.sp3
            FButton {
                text: I18n.tr("Identify")
                icon: "badge"
                variant: "tonal"
                onClicked: Displays.identify()
            }
            FIconButton {
                icon: "refresh"
                onClicked: Displays.refresh()
            }
            FText {
                Layout.fillWidth: true
                text: Displays.status
                dim: true
                elide: Text.ElideRight
            }
        }
        SwitchRow {
            title: I18n.tr("Sort primary display first")
            subtitle: I18n.tr("Changes the list order only. Screen positions stay the same.")
            icon: "sort"
            target: Settings.data.displays
            key: "primaryFirst"
        }

        // The ordered picker also includes disabled outputs.
        Flow {
            Layout.fillWidth: true
            Layout.leftMargin: 12
            Layout.bottomMargin: 8
            spacing: 6
            Repeater {
                model: page.ordered
                FButton {
                    required property var modelData
                    text: modelData.name + (modelData.drmLease ? " · VR" : !modelData.enabled ? I18n.tr(" (off)") : modelData.name === Displays.primary ? " · " + I18n.tr("Primary") : "")
                    icon: !modelData.enabled ? "desktop_access_disabled" : modelData.name === Displays.primary ? "star" : "monitor"
                    variant: page.selected === modelData.name ? "filled" : "tonal"
                    implicitHeight: 30
                    onClicked: page.selected = modelData.name
                }
            }
        }
    }

    // ── selected display ──
    Group {
        pane: "displays"
        eligible: page.sel !== null
        title: page.sel ? page.sel.name + (page.selInfo && (page.selInfo.make + page.selInfo.model) ? " · " + (page.selInfo.make + " " + page.selInfo.model).trim() : "") : ""

        SettingRow {
            id: leaseRow
            visible: page.selInfo?.drmLease !== undefined
            readonly property bool lastScreen: !!page.sel?.enabled && page.draft.filter(o => o.enabled).length <= 1
            title: I18n.tr("VR headset (DRM lease)")
            subtitle: lastScreen ? I18n.tr("Enable another display before reserving this one for VR.")
                : I18n.tr("Reserve this output for VR apps. It leaves the desktop immediately.")
            icon: "view_in_ar"
            FSwitch {
                accessibleName: I18n.tr("VR headset (DRM lease)")
                checked: !!page.selInfo?.drmLease
                enabled: !leaseRow.lastScreen && !page.dirty && !Displays.busy && !Displays.confirming
                onToggled: on => Displays.setLease(page.selected, on)
            }
        }

        SettingRow {
            visible: !page.selInfo?.drmLease
            title: I18n.tr("Enabled")
            subtitle: page.draft.filter(o => o.enabled).length <= 1 && page.sel?.enabled ? I18n.tr("The last enabled display can't be turned off") : ""
            icon: "power_settings_new"
            FSwitch {
                checked: page.sel?.enabled ?? false
                onToggled: c => {
                    if (!c && page.draft.filter(o => o.enabled).length <= 1)
                        return;
                    page.update(page.selected, { enabled: c });
                }
            }
        }

        SettingRow {
            visible: page.sel?.enabled ?? false
            title: I18n.tr("Primary display")
            subtitle: Displays.xwaylandMismatch && page.selected === Displays.preferredScreen
                ? I18n.tr("Saved as primary in Flamenco. XWayland still does not list this display as primary.")
                : Niri.bridged ? I18n.tr("Sets the preferred Flamenco screen now and the focused screen at the next login.")
                : Niri.hyprland ? I18n.tr("Sets the preferred Flamenco and XWayland screen immediately.")
                : I18n.tr("Sets the XWayland primary now and the focused screen at the next Niri login.")
            icon: "star"
            FButton {
                text: page.selected === Settings.data.displays.primary ? I18n.tr("Primary") : I18n.tr("Set primary")
                disabled: page.selected === Settings.data.displays.primary || page.dirty || Displays.busy || Displays.confirming
                onClicked: Displays.setPrimary(page.selected)
            }
        }

        SettingRow {
            visible: Niri.isNiri && (page.sel?.enabled ?? false)
            title: I18n.tr("Open new apps on")
            subtitle: I18n.tr("Choose a display for new windows or let Niri decide. App-specific rules take priority.")
            icon: "open_in_new"
            FDropdown {
                implicitWidth: 260
                enabled: !page.dirty && !Displays.busy && !Displays.confirming
                current: Settings.data.displays.appOutput
                options: {
                    const choices = [{ value: "", label: I18n.tr("Niri default") }];
                    for (const output of Displays.outputs) {
                        if (output.enabled)
                            choices.push({ value: output.name, label: output.name });
                    }
                    return choices;
                }
                placeholder: current + " " + I18n.tr("(unavailable)")
                onSelected: v => Displays.setAppOutput(v)
            }
        }

        SettingRow {
            id: orient
            visible: page.sel?.enabled ?? false
            title: I18n.tr("Orientation")
            icon: "screen_rotation"
            readonly property string tf: page.sel?.transform ?? "normal"
            readonly property bool flipped: tf.startsWith("flipped")
            readonly property string rot: tf === "normal" || tf === "flipped" ? "0" : tf.replace("flipped-", "")

            function setTf(rot, flipped) {
                const t = flipped ? (rot === "0" ? "flipped" : "flipped-" + rot) : (rot === "0" ? "normal" : rot);
                page.update(page.selected, { transform: t });
            }

            Row {
                spacing: 10
                FSegmented {
                    implicitWidth: 300
                    options: [{ value: "0", label: I18n.tr("Normal") }, { value: "90", label: "90°" }, { value: "180", label: "180°" }, { value: "270", label: "270°" }]
                    current: orient.rot
                    onSelected: v => orient.setTf(v, orient.flipped)
                }
                FIconButton {
                    anchors.verticalCenter: parent.verticalCenter
                    icon: "flip"
                    flat: false
                    active: orient.flipped
                    onClicked: orient.setTf(orient.rot, !orient.flipped)
                }
            }
        }

        SettingRow {
            visible: !!page.sel?.enabled && page.sel?.maxBpc != null
            title: I18n.tr("Maximum bits per channel")
            subtitle: I18n.tr("Driver default removes the limit when you keep the settings. Increasing the limit does not enable HDR.")
            icon: "palette"
            FDropdown {
                implicitWidth: 150
                current: page.sel?.maxBpc ?? 0
                options: [{value: 0, label: I18n.tr("Driver default")}].concat([6, 8, 10, 12, 14, 16].map(b => ({value: b, label: b + " bpc"})))
                onSelected: v => page.update(page.selected, {maxBpc: v})
            }
        }

        SettingRow {
            visible: (page.sel?.enabled ?? false) && (page.selInfo?.vrrSupported ?? false)
            title: I18n.tr("Variable refresh rate")
            subtitle: I18n.tr("Adaptive sync (FreeSync / G-Sync compatible)")
            icon: "motion_blur"
            FSwitch {
                checked: page.sel?.vrr ?? false
                onToggled: c => page.update(page.selected, { vrr: c })
            }
        }

        SettingRow {
            visible: page.sel?.enabled ?? false
            title: I18n.tr("Position")
            subtitle: I18n.tr("Drag the display above, or it snaps to its neighbours")
            icon: "open_with"
            FText {
                text: page.sel ? page.sel.x + ", " + page.sel.y : ""
                mono: true
                dim: true
            }
        }
    }

    Group {
        pane: "displays"
        eligible: !!page.sel?.enabled
        title: I18n.tr("Color profiles")
        SettingRow {
            readonly property bool umbriel: Niri.compositor === "umbriel"
            visible: !!page.selInfo && (Niri.hyprland || !!page.selInfo.physical)
                && !(umbriel && page.selInfo.iccProfile !== undefined)
                && (page.selInfo.iccProfile === undefined || page.selInfo.iccIntent === undefined || page.selInfo.hdrIccProfile === undefined)
            icon: "warning"
            title: I18n.tr("Limited ICC support")
            subtitle: I18n.tr("Unavailable with this compositor or configuration") + " · " + [
                page.selInfo?.iccProfile === undefined ? I18n.tr("SDR ICC profile") : "",
                page.selInfo?.iccIntent === undefined ? I18n.tr("Rendering intent") : "",
                page.selInfo?.hdrIccProfile === undefined ? I18n.tr("HDR ICC profile") : ""
            ].filter(Boolean).join(", ")
        }
        SettingRow {
            id: iccRow
            readonly property string profile: page.selInfo?.iccProfile ?? "off"
            readonly property string presetDir: decodeURIComponent(Qt.resolvedUrl("../../../assets/icc/").toString().slice(7))
            readonly property var presets: [
                {value: presetDir + "neutral.icc", label: I18n.tr("sRGB Neutral")},
                {value: presetDir + "warm.icc", label: I18n.tr("sRGB Warm")},
                {value: presetDir + "night.icc", label: I18n.tr("sRGB Night")},
                {value: presetDir + "cool.icc", label: I18n.tr("sRGB Cool")},
                {value: presetDir + "ice.icc", label: I18n.tr("sRGB Ice")}
            ]
            readonly property bool isPreset: presets.some(p => p.value === profile)
            readonly property bool umbriel: Niri.compositor === "umbriel"
            readonly property string automatic: umbriel ? "edid" : "auto"
            visible: page.selInfo?.iccProfile !== undefined
            enabled: !page.dirty && !Displays.busy && !Displays.confirming
            title: I18n.tr("ICC profile")
            icon: "palette"
            subtitle: (profile === "edid" ? I18n.tr("Uses the color data the display reports about itself.")
                : profile === "auto" ? I18n.tr("Biri matches this display by monitor or connector name in the user ICC folder.")
                : isPreset ? I18n.tr("Generic sRGB preset. For accurate color, use a profile measured for this display.")
                : profile === "off" ? I18n.tr("Choose an RGB profile for this display.") : profile)
                + " " + I18n.tr("Changes save immediately. HDR bypasses SDR calibration.")
                + (umbriel && page.selInfo?.hdrMode === "on"
                    ? " " + I18n.tr("HDR is always on for this display, so a profile has no effect.") : "")
            FDropdown {
                implicitWidth: 180
                current: iccRow.isPreset || ["off", iccRow.automatic].includes(iccRow.profile) ? iccRow.profile : "file"
                options: [{value: "off", label: I18n.tr("Off")},
                    {value: iccRow.automatic, label: iccRow.umbriel ? I18n.tr("From display (EDID)") : I18n.tr("Automatic")},
                    ...iccRow.presets,
                    {value: "file", label: I18n.tr("Choose file…")}]
                onSelected: v => {
                    if (v === "file") {
                        iccDialog.option = "icc";
                        iccDialog.outputName = page.selected;
                        iccDialog.open();
                    } else {
                        Displays.setIcc(page.selected, v);
                    }
                }
            }
            Dialogs.FileDialog {
                id: iccDialog
                property string outputName
                property string option
                title: (option === "hdr-icc" ? I18n.tr("Choose an HDR ICC profile") : I18n.tr("Choose an ICC profile")) + " · " + outputName
                nameFilters: ["ICC (*.icc *.icm *.ICC *.ICM)"]
                onAccepted: {
                    const url = selectedFile.toString();
                    if (url.startsWith("file:///"))
                        Displays.setIcc(outputName, decodeURIComponent(url.slice(7)), option);
                }
            }
        }
        SettingRow {
            visible: page.selInfo?.iccIntent !== undefined
            enabled: !page.dirty && !Displays.busy && !Displays.confirming
            title: I18n.tr("Rendering intent")
            icon: "palette"
            subtitle: I18n.tr("Applies to both SDR and HDR ICC profiles. Results depend on the profile’s color tables.")
            FDropdown {
                implicitWidth: 225
                current: page.selInfo?.iccIntent ?? "relative-colorimetric"
                options: [
                    {value: "relative-colorimetric", label: I18n.tr("Relative colorimetric")},
                    {value: "absolute-colorimetric", label: I18n.tr("Absolute colorimetric")},
                    {value: "perceptual", label: I18n.tr("Perceptual")},
                    {value: "saturation", label: I18n.tr("Saturation")}
                ]
                onSelected: v => Displays.setIcc(page.selected, v, "icc-intent")
            }
        }
        SettingRow {
            id: hdrIccRow
            readonly property string profile: page.selInfo?.hdrIccProfile ?? "off"
            visible: page.selInfo?.hdrIccProfile !== undefined
            title: I18n.tr("HDR ICC profile")
            icon: page.selInfo?.hdrSupported ? "palette" : "warning"
            subtitle: !page.selInfo?.hdrSupported ? I18n.tr("The compositor reports no HDR support for this display.")
                : !page.selInfo?.hdrConfigured ? (Biri.profile ? I18n.tr("Enable HDR under Biri → Devices first.") : I18n.tr("Set HDR to Auto or Always on first."))
                : (profile === "off" ? "" : profile + " · ") + I18n.tr("Choose a full-range RGB PQ display profile with a cICP tag. Turning HDR off removes this setting.")
            FDropdown {
                enabled: !!page.selInfo?.hdrSupported && !!page.selInfo?.hdrConfigured && !page.dirty && !Displays.busy && !Displays.confirming
                implicitWidth: 180
                current: hdrIccRow.profile === "off" ? "off" : "file"
                options: [{value: "off", label: I18n.tr("Off")}, {value: "file", label: I18n.tr("Choose file…")}]
                onSelected: v => {
                    if (v === "file") {
                        iccDialog.option = "hdr-icc";
                        iccDialog.outputName = page.selected;
                        iccDialog.open();
                    } else {
                        Displays.setIcc(page.selected, v, "hdr-icc");
                    }
                }
            }
        }
        SettingRow {
            visible: page.sel?.enabled ?? false
            title: Niri.hyprland ? I18n.tr("Color profile") : I18n.tr("High dynamic range (HDR)")
            subtitle: page.selInfo?.hdrSupported
                ? (Niri.bridged ? I18n.tr("HDR10 (PQ) supported. Changes save immediately.") : page.selInfo.hdrMode ? I18n.tr("HDR10 (PQ) supported. Changes save immediately. Restart Biri after first enabling HDR.")
                    : I18n.tr("HDR10 (PQ) supported. Configure it under Biri → Devices."))
                : (page.selInfo?.hdrPq === true ? I18n.tr("Display advertises HDR10 (PQ).")
                : page.selInfo?.hdrPq === false ? I18n.tr("Display does not advertise HDR10 (PQ).")
                : I18n.tr("Display HDR capability unknown."))
                + (Niri.hyprland ? "" : " " + I18n.tr("The compositor does not report HDR support for this output."))
            icon: "hdr_on"
            FDropdown {
                visible: !!page.selInfo?.hdrMode
                enabled: !page.dirty && !Displays.busy && !Displays.confirming
                implicitWidth: 180
                current: page.selInfo?.hdrMode ?? "off"
                options: [{value:"off", label:I18n.tr("Off")}, {value:"auto", label:I18n.tr("Auto")}, {value:"on", label:I18n.tr("Always on")}]
                onSelected: v => Displays.setHdr(page.selected, v)
            }
            FDropdown {
                visible: Niri.hyprland
                implicitWidth: 180
                current: page.sel?.colorMode ?? "auto"
                options: [{value: "auto", label: I18n.tr("Automatic")}, {value: "srgb", label: "SDR (sRGB)"},
                    {value:"wide", label:"BT.2020"}, {value:"edid", label:"EDID"}, {value:"dcip3", label:"DCI-P3"},
                    {value:"dp3", label:"Display P3"}, {value:"adobe", label:"Adobe RGB"}]
                    .concat(page.selInfo?.hdrPq === false ? [] : [{value: "hdr", label: "HDR"}, {value: "hdredid", label: "HDR (EDID)"}])
                onSelected: v => page.update(page.selected, {colorMode: v, bitDepth: v.startsWith("hdr") ? 10 : 8})
            }
        }

        SliderRow {
            readonly property bool hypr: Niri.hyprland
            visible: hypr ? ["hdr", "hdredid"].includes(page.sel?.colorMode)
                          : ["auto", "on"].includes(page.selInfo?.hdrMode)
            enabled: !Displays.busy && !Displays.confirming && (hypr || !page.dirty)
            title: I18n.tr("SDR brightness in HDR")
            subtitle: I18n.tr("Adjust the desktop white level without changing HDR highlights.")
            icon: "brightness_6"
            id: hdrSlider
            property real v
            Binding {
                target: hdrSlider
                property: "v"
                value: hdrSlider.hypr ? (page.sel?.sdrBrightness ?? 1) : (page.selInfo?.referenceLuminance ?? 203)
            }
            target: hdrSlider
            key: "v"
            from: hypr ? 0.1 : 80
            to: hypr ? 2 : 400
            stepSize: hypr ? 0.01 : 1
            factor: hypr ? 100 : 1
            suffix: hypr ? "%" : " nits"
            onEdited: {
                if (hypr) {
                    page.update(page.selected, {sdrBrightness: Number(target.v.toFixed(2))});
                } else {
                    whiteSave.output = page.selected;
                    whiteSave.mode = page.selInfo.hdrMode;
                    whiteSave.nits = Math.round(target.v);
                    whiteSave.restart();
                }
            }
            Timer {
                id: whiteSave
                property string output
                property string mode
                property int nits
                interval: 400
                onTriggered: {
                    if (Displays.outputs.some(o => o.name === output && o.hdrMode === mode))
                        Displays.setHdr(output, mode, nits);
                }
            }
        }
    }

    // ── actions ──
    Group {
        pane: "displays"
        title: I18n.tr("Safety")
        SwitchRow {
            title: I18n.tr("Never leave every screen off")
            subtitle: I18n.tr("If the laptop screen is switched off and no other display is connected (e.g. at login), turn it back on. It goes off again when the external display returns.")
            icon: "screenshot_monitor"
            target: Settings.data.displays
            key: "fallback"
            onEdited: if (Settings.data.displays.fallback) Displays.checkFallback()
        }
    }

    // ── Compositor virtual outputs ──
    Group {
        pane: "virtual-displays"
        eligible: true
        title: I18n.tr("Virtual displays")

        FText {
            Layout.fillWidth: true
            visible: page.virtualSupportChecked && !page.virtualSupported
            text: Niri.bridged ? I18n.tr("This compositor can't create virtual displays from here.") : I18n.tr("This niri build does not provide virtual-output commands. Install a build with virtual-output IPC support to create displays here.")
            dim: true
            wrapMode: Text.Wrap
        }

        SettingRow {
            visible: page.virtualSupported
            title: I18n.tr("Virtual display name")
            subtitle: Niri.hyprland
                ? I18n.tr("The output is named HEADLESS-<name> and lasts until Hyprland exits.")
                : Niri.bridged ? I18n.tr("The output is named HEADLESS-FLAMENCO-<name> and lasts until you log out.")
                : I18n.tr("The output is named HEADLESS-FLAMENCO-<name> and lasts until niri exits.")
            icon: "label"
            FTextField {
                id: virtualName
                implicitWidth: 220
                placeholder: I18n.tr("e.g. Studio")
            }
        }
        SettingRow {
            visible: page.virtualSupported
            title: I18n.tr("Resolution")
            icon: "aspect_ratio"
            Row {
                spacing: 8
                FTextField {
                    id: virtualWidth
                    implicitWidth: 110
                    text: "1920"
                    placeholder: I18n.tr("Width")
                    input.validator: IntValidator { bottom: 320; top: 16384 }
                    input.inputMethodHints: Qt.ImhDigitsOnly
                }
                FText { text: "×"; anchors.verticalCenter: parent.verticalCenter; dim: true }
                FTextField {
                    id: virtualHeight
                    implicitWidth: 110
                    text: "1080"
                    placeholder: I18n.tr("Height")
                    input.validator: IntValidator { bottom: 200; top: 16384 }
                    input.inputMethodHints: Qt.ImhDigitsOnly
                }
            }
        }
        SettingRow {
            visible: page.virtualSupported
            title: I18n.tr("Refresh rate")
            icon: "speed"
            FTextField {
                id: virtualRefresh
                implicitWidth: 150
                text: "60"
                placeholder: "Hz"
                input.validator: DoubleValidator {
                    bottom: 1
                    top: 1000
                    decimals: 3
                    notation: DoubleValidator.StandardNotation
                    locale: "C"
                }
                input.inputMethodHints: Qt.ImhFormattedNumbersOnly
            }
        }
        SettingRow {
            visible: page.virtualSupported
            title: I18n.tr("Create virtual display")
            icon: "add"
            FButton {
                text: I18n.tr("Create")
                variant: "tonal"
                disabled: virtualProcess.running
                    || !/^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/.test(virtualName.text.trim())
                    || !virtualWidth.input.acceptableInput || !virtualHeight.input.acceptableInput
                    || !virtualRefresh.input.acceptableInput
                onClicked: page.createVirtual()
            }
        }
        Repeater {
            model: page.virtualSupported ? page.virtualOutputs : []
            SettingRow {
                required property var modelData
                title: modelData.name
                subtitle: modelData.current
                    ? modelData.current.w + " × " + modelData.current.h + " @ " + (modelData.current.r / 1000).toFixed(2) + " Hz"
                    : ""
                icon: "monitor"
                FButton {
                    text: I18n.tr("Remove")
                    variant: "text"
                    disabled: virtualProcess.running
                    onClicked: page.removeVirtual(modelData.name)
                }
            }
        }
        FText {
            Layout.fillWidth: true
            visible: page.virtualStatus !== ""
            text: page.virtualStatus
            dim: true
            wrapMode: Text.Wrap
        }
    }

    Group {
        pane: "brightness"
        title: I18n.tr("Brightness")
        SliderRow {
            title: I18n.tr("Lowest brightness")
            subtitle: I18n.tr("The brightness keys and sliders stop here, so the screen never goes black")
            icon: "brightness_low"
            target: Settings.data.brightness
            key: "minimum"
            from: 0.01
            to: 0.5
            stepSize: 0.01
            factor: 100
            suffix: "%"
        }
    }

    Group {
        pane: "brightness"
        title: I18n.tr("Brightness (external monitors)")
        SettingRow {
            title: !Brightness.ddcInstalled ? I18n.tr("ddcutil isn't installed")
                : Brightness.ddcLoading ? I18n.tr("Looking for monitors…")
                : Brightness.ddc.length ? Brightness.ddc.length + (Brightness.ddc.length === 1 ? I18n.tr(" monitor") : I18n.tr(" monitors")) + I18n.tr(" with brightness control")
                : I18n.tr("No monitor answered")
            subtitle: !Brightness.ddcInstalled ? I18n.tr("External monitors' brightness is set over the cable (DDC/CI) with ddcutil.")
                : Brightness.ddcError ? Brightness.ddcError
                : Brightness.ddc.length ? I18n.tr("Also in quick settings. On a desktop, the brightness keys change the focused monitor.")
                : I18n.tr("Turn on DDC/CI in the monitor's own menu, and check you can use /dev/i2c-* (the i2c group, module i2c-dev).")
            icon: "desktop_windows"
            Row {
                spacing: 8
                FButton {
                    visible: !Brightness.ddcInstalled
                    text: I18n.tr("Install")
                    variant: "tonal"
                    onClicked: Paths.start(Paths.termHold("sudo pacman -S --needed ddcutil && sudo usermod -aG i2c \"$USER\" && echo i2c-dev | sudo tee /etc/modules-load.d/i2c-dev.conf && sudo modprobe i2c-dev && echo 'Log out and back in for the i2c group.'"))
                }
                FIconButton {
                    icon: "refresh"
                    size: 32
                    onClicked: Brightness.refreshDdc()
                }
            }
        }
        Repeater {
            model: Brightness.ddc
            SliderRow {
                required property var modelData
                readonly property var proxy: ({ v: modelData.value / modelData.max })
                title: modelData.connector + (modelData.name ? " · " + modelData.name : "")
                icon: "brightness_6"
                target: proxy
                key: "v"
                from: 0
                to: 1
                stepSize: 0.01
                factor: 100
                suffix: "%"
                onEdited: Brightness.setDdc(modelData.bus, proxy.v)
            }
        }
    }
}
