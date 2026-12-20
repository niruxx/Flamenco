import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    title: "Biri"
    subtitle: Biri.profile ? I18n.tr("Changes apply to your separate Biri profile.") : I18n.tr("Start flamenco biri session to enable profile settings. Your Niri config stays unchanged.")
    panes: [
        {value: "overview", label: I18n.tr("Overview")},
        {value: "pads", label: I18n.tr("Scratchpads"), available: Biri.profile},
        {value: "effects", label: I18n.tr("Effects"), available: Biri.profile},
        {value: "apps", label: I18n.tr("Apps"), available: Biri.profile},
        {value: "devices", label: I18n.tr("Devices"), available: Biri.profile}
    ]
    readonly property var p: Biri.settings
    readonly property var filters: [
        {value: "", label: I18n.tr("Off")}, {value: "gray", label: I18n.tr("Grayscale")},
        {value: "warm", label: I18n.tr("Warm")}, {value: "crt", label: "CRT"},
        {value: "grain", label: I18n.tr("Film grain")}, {value: "vignette", label: I18n.tr("Vignette")}
    ]
    readonly property string app: Biri.selectedApp
    readonly property var rule: p.apps?.[app] ?? ({})
    Component.onCompleted: { requestedPane = Biri.pane; Biri.refresh(); Displays.refresh(); }
    Connections {
        target: Biri
        function onPaneChanged() { page.requestedPane = Biri.pane; }
    }
    FText {
        Layout.fillWidth: true
        visible: !!Biri.error
        text: Biri.error
        wrapMode: Text.Wrap
        color: Theme.error
    }
    component Toggle: SettingRow {
        id: row
        property bool checked
        signal flipped()
        FButton {
            text: row.checked ? I18n.tr("On") : I18n.tr("Off")
            variant: row.checked ? "filled" : "tonal"
            onClicked: row.flipped()
        }
    }
    Group {
        pane: "overview"
        title: I18n.tr("Workspace overview")
        SettingRow {
            title: Biri.info.version?.split("\n")[0] ?? "Biri"
            FButton { text: I18n.tr("Cycle zoom"); onClicked: { Panels.settingsOpen = false; Niri.action("overview-zoom-cycle"); } }
        }
        Toggle { visible: Biri.profile; title: I18n.tr("3D carousel"); checked: !!page.p.carousel; onFlipped: Biri.save({carousel: !checked}) }
        SettingRow {
            visible: Biri.profile
            title: I18n.tr("Zoom animation")
            FDropdown {
                options: [{value:0, label:I18n.tr("Default spring")}, {value:150,label:"150 ms"}, {value:250,label:"250 ms"}, {value:400,label:"400 ms"}]
                current: page.p.duration ?? 0
                onSelected: v => Biri.save({duration:v})
            }
        }
        Toggle { visible: Biri.profile; title: I18n.tr("Zoom with Mod + Alt + wheel"); checked: !!page.p.wheel; onFlipped: Biri.save({wheel: !checked}) }
        SettingRow {
            visible: Biri.profile
            title: I18n.tr("Zoom presets")
            subtitle: I18n.tr("Descending fractions separated by spaces")
            FTextField { text: page.p.zoom ?? "0.5 0.35 0.22"; onEditingFinished: if (text !== (page.p.zoom ?? "0.5 0.35 0.22")) Biri.save({zoom: text}) }
        }
    }
    Group {
        pane: "pads"
        title: I18n.tr("Hidden workspaces")
        Repeater {
            model: Biri.pads
            delegate: SettingRow {
                required property string modelData
                readonly property var ws: Biri.info.spaces?.find(w => w.name === modelData)
                title: modelData
                subtitle: ws ? Niri.windowsOn(ws.id).map(w => w.app_id || w.title).join(", ") : ""
                RowLayout {
                    FButton { text: Niri.workspaces.some(w => w.name === modelData) ? I18n.tr("Hide") : I18n.tr("Summon"); onClicked: Biri.togglePad(modelData) }
                    FIconButton {
                        icon: "delete"
                        accessibleName: I18n.tr("Remove scratchpad")
                        enabled: !!ws && Niri.windowsOn(ws.id).length === 0
                        onClicked: Biri.save({pads: Biri.pads.filter(n => n !== modelData)})
                    }
                }
            }
        }
        SettingRow {
            title: I18n.tr("New scratchpad")
            subtitle: I18n.tr("Mod + Alt + S toggles the first scratchpad.")
            RowLayout {
                FTextField { id: pad; implicitWidth: 150; placeholder: I18n.tr("Name") }
                FIconButton {
                    icon: "add"
                    accessibleName: I18n.tr("Add scratchpad")
                    enabled: !!pad.text.trim() && !Biri.pads.includes(pad.text.trim())
                    onClicked: { Biri.save({pads: Biri.pads.concat([pad.text.trim()])}); pad.text = ""; }
                }
            }
        }
    }
    Group {
        pane: "effects"
        title: I18n.tr("Desktop effects")
        Toggle { title: I18n.tr("Pause effects"); checked: !!page.p.paused; onFlipped: Biri.save({paused: !checked}) }
        SettingRow {
            title: I18n.tr("Screen filter")
            subtitle: I18n.tr("Full-screen filters increase GPU use and battery drain.")
            FDropdown { options: page.filters; current: page.p.filter ?? ""; onSelected: v => Biri.save({filter: v}) }
        }
        // Small illustrative swatches. Applying a preset uses Biri's GLSL renderer.
        GridLayout {
            Layout.fillWidth: true
            columns: width > 580 ? 6 : 3
            Repeater {
                model: page.filters
                delegate: ColumnLayout {
                    id: swatch
                    required property var modelData
                    Layout.fillWidth: true
                    readonly property string effect: modelData.value
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 64
                        radius: Theme.rMd
                        color: (page.p.filter ?? "") === swatch.effect ? Theme.accent : Theme.surfaceHigh
                        Canvas {
                            id: sample
                            anchors.fill: parent
                            anchors.margins: 4
                            onPaint: {
                                const ctx = getContext("2d");
                                const gray = swatch.effect === "gray";
                                const warm = swatch.effect === "warm";
                                const sky = ctx.createLinearGradient(0, 0, 0, height);
                                sky.addColorStop(0, gray ? "#555555" : warm ? "#915678" : "#6462ba");
                                sky.addColorStop(1, gray ? "#eeeeee" : warm ? "#ff934a" : "#ffad90");
                                ctx.fillStyle = sky;
                                ctx.fillRect(0, 0, width, height);
                                ctx.fillStyle = gray ? "#ffffff" : "#fff1c4";
                                ctx.beginPath();
                                ctx.arc(width * 0.63, height * 0.5, 11, 0, 2 * Math.PI);
                                ctx.fill();
                                ctx.fillStyle = gray ? "#333333" : warm ? "#4d283a" : "#33345e";
                                ctx.beginPath();
                                ctx.moveTo(0, height * 0.7);
                                ctx.lineTo(width * 0.3, height * 0.46);
                                ctx.lineTo(width, height * 0.88);
                                ctx.lineTo(width, height);
                                ctx.lineTo(0, height);
                                ctx.fill();
                                ctx.fillStyle = "rgba(0,0,0,0.25)";
                                if (swatch.effect === "crt")
                                    for (let y = 0; y < height; y += 3) ctx.fillRect(0, y, width, 1);
                                if (swatch.effect === "grain")
                                    for (let i = 0; i < 500; ++i) ctx.fillRect(Math.random()*width, Math.random()*height, 1, 1);
                                if (swatch.effect === "vignette") {
                                    const shade = ctx.createRadialGradient(width/2, height/2, 2, width/2, height/2, width*0.62);
                                    shade.addColorStop(0, "transparent");
                                    shade.addColorStop(1, "rgba(0,0,0,0.7)");
                                    ctx.fillStyle = shade;
                                    ctx.fillRect(0, 0, width, height);
                                }
                            }
                        }
                        Accessible.role: Accessible.Button
                        Accessible.name: swatch.modelData.label
                        Accessible.onPressAction: Biri.save({filter:swatch.effect})
                        activeFocusOnTab: true
                        Keys.onReturnPressed: Biri.save({filter:swatch.effect})
                        TapHandler { onTapped: Biri.save({filter:swatch.effect}) }
                    }
                    FText { Layout.alignment: Qt.AlignHCenter; text: swatch.modelData.label; font.pixelSize: Theme.fsSm }
                }
            }
        }
        SettingRow {
            title: I18n.tr("Animated focus ring")
            FDropdown {
                options: [{value: "", label: I18n.tr("Off")}, {value: "pulse", label: I18n.tr("Theme pulse")}, {value: "rainbow", label: I18n.tr("Rainbow")}]
                current: page.p.ring ?? ""
                onSelected: v => Biri.save({ring: v, accent: Biri.accent})
            }
        }
        Repeater {
            model: [{key:"width", label:I18n.tr("Width"), values:[1,2,3,4,6,8,12,16], initial:3},
                    {key:"speed", label:I18n.tr("Speed"), values:[1,2,3,4,6,8], initial:2},
                    {key:"saturation", label:I18n.tr("Rainbow saturation"), values:[0,25,50,75,85,100], initial:85}]
            delegate: SettingRow {
                required property var modelData
                title: modelData.label
                visible: !!page.p.ring && (modelData.key !== "saturation" || page.p.ring === "rainbow")
                FDropdown {
                    options: modelData.values.map(v => ({value:v, label:String(v)}))
                    current: page.p[modelData.key] ?? modelData.initial
                    onSelected: v => Biri.save({[modelData.key]:v})
                }
            }
        }
    }
    Group {
        pane: "apps"
        title: I18n.tr("Application rules")
        SettingRow {
            title: I18n.tr("Application ID")
            FDropdown {
                options: Array.from(new Set(Object.keys(page.p.apps ?? {}).concat(Niri.windows.map(w => w.app_id).filter(Boolean))))
                current: page.app
                onSelected: v => Biri.selectedApp = v
            }
        }
        SettingRow {
            visible: !!page.app
            title: I18n.tr("Window effect")
            FDropdown { options: page.filters; current: page.rule.filter ?? ""; onSelected: v => Biri.edit("apps", page.app, {filter:v}) }
        }
        Toggle {
            visible: !!page.app
            title: I18n.tr("Keep floating windows above fullscreen")
            checked: !!page.rule.above
            onFlipped: Biri.edit("apps", page.app, {above: !checked})
        }
        SettingRow {
            visible: !!page.app
            title: I18n.tr("Open new windows on")
            FDropdown {
                options: [{value:"", label:I18n.tr("Default")}].concat(Biri.pads.map(n => ({value:n,label:n})))
                current: page.rule.pad ?? ""
                onSelected: v => Biri.edit("apps", page.app, {pad:v})
            }
        }
    }
    Group {
        pane: "devices"
        title: I18n.tr("Displays")
        Repeater {
            model: Quickshell.screens
            delegate: ColumnLayout {
                required property var modelData
                readonly property string output: modelData.name
                readonly property var spec: page.p.outputs?.[output] ?? ({})
                SettingRow {
                    title: output
                    FDropdown {
                        options: ["horizontal", "vertical", "auto"]
                        current: spec.axis ?? "horizontal"
                        onSelected: v => Biri.edit("outputs", output, {axis:v, portrait:modelData.height > modelData.width})
                    }
                }
                Toggle {
                    title: I18n.tr("Isolate compositor controls")
                    subtitle: I18n.tr("Shell panels and notifications remain visible.")
                    checked: !!spec.isolated
                    onFlipped: Biri.edit("outputs", output, {isolated: !checked})
                }
            }
        }
    }
    Group {
        pane: "devices"
        title: I18n.tr("Color profiles")
        eligible: Displays.outputs.some(o => o.hdrSupported || (page.p.outputs?.[o.name]?.hdr ?? "off") !== "off")
        Repeater {
            model: Quickshell.screens
            delegate: ColumnLayout {
                required property var modelData
                readonly property string output: modelData.name
                readonly property var spec: page.p.outputs?.[output] ?? ({})
                SettingRow {
                    visible: !!Displays.outputs.find(o => o.name === output)?.hdrSupported || (spec.hdr ?? "off") !== "off"
                    title: output + " · " + I18n.tr("HDR10 (PQ)")
                    subtitle: I18n.tr("Auto switches for fullscreen HDR content. Restart Biri after enabling HDR for the first time.")
                    FDropdown {
                        options: [{value:"off", label:I18n.tr("Off")}, {value:"auto", label:I18n.tr("Auto")}, {value:"on", label:I18n.tr("Always on")}]
                        current: spec.hdr ?? "off"
                        onSelected: v => Biri.edit("outputs", output, {hdr:v})
                    }
                }
                SliderRow {
                    visible: (spec.hdr ?? "off") !== "off"
                    title: I18n.tr("SDR brightness in HDR")
                    subtitle: I18n.tr("The standard SDR white level is 203 nits.")
                    icon: "brightness_6"
                    id: whiteSlider
                    property real v
                    Binding {
                        target: whiteSlider
                        property: "v"
                        value: spec.referenceLuminance ?? 203
                    }
                    target: whiteSlider
                    key: "v"
                    from: 80
                    to: 400
                    stepSize: 1
                    suffix: " nits"
                    onEdited: Biri.edit("outputs", output, {referenceLuminance: Math.round(target.v)})
                }
            }
        }
    }
    Group {
        pane: "devices"
        title: I18n.tr("Per-device XKB settings")
        Repeater {
            model: Object.keys(page.p.keyboards ?? {})
            delegate: SettingRow {
                required property string modelData
                title: modelData
                subtitle: Object.values(page.p.keyboards[modelData] ?? {}).filter(Boolean).join(" · ")
                FIconButton { icon: "delete"; accessibleName: I18n.tr("Remove keyboard override"); onClicked: Biri.edit("keyboards", modelData, null) }
            }
        }
        SettingRow { title: I18n.tr("Exact device name"); FTextField { id: device } }
        SettingRow { title: I18n.tr("Layout"); FTextField { id: layoutName; placeholder: "us" } }
        SettingRow { title: I18n.tr("Variant"); FTextField { id: variantName } }
        SettingRow { title: I18n.tr("Options"); FTextField { id: optionsName; placeholder: "caps:escape" } }
        FButton {
            text: I18n.tr("Save keyboard")
            enabled: !!device.text.trim() && !!layoutName.text.trim()
            onClicked: Biri.edit("keyboards", device.text.trim(), {layout:layoutName.text.trim(), variant:variantName.text.trim(), options:optionsName.text.trim()})
        }
    }
}
