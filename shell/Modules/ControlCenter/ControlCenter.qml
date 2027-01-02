import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

Variants {
    model: Panels.screensFor("control")

    OverlayPanel {
        id: panel
        name: "control"
        // Qt also antialiases the straight sides of a rounded rectangle.
        // At fractional scales that leaves a translucent row around the card.
        card.antialiasing: Niri.compositor !== "umbriel"
        placement: Settings.data.control.placement || "bar"
        cardPadding: Math.round(Theme.sp5 * panel.spacingScale)
        hAlign: Settings.data.control.align === "auto" ? "right" : Settings.data.control.align
        followOrigin: Settings.data.control.align === "auto"
        readonly property bool dashboard: ["media", "weather", "wellbeing"].includes(detail)
        readonly property bool wide: Settings.data.dashboard.style === "hub" && modelData.width >= 1100 * Theme.scale
        readonly property int detailWidth: wide ? 1120 : Math.max(560, Settings.data.dashboard.width)
        cardWidth: Math.round((dashboard ? Math.max(detailWidth, qs.width) : Math.max(340, qs.width)) * Theme.scale)
        exclusiveKeyboard: dashboard
        onDetailChanged: if (shouldShow) resetScroll()
        onOpened: resetScroll()

        readonly property string detail: Panels.controlDetail
        readonly property real spacingScale: Math.max(1, Math.min(1.6, Settings.data.control.panelSpacing ?? 1))
        readonly property var qs: Settings.data.control
        // the grid: pill tiles, editable by pressing and holding (TileGrid)
        readonly property bool grid: !["pills", "cards", "classic"].includes(qs.style)
        readonly property var allTiles: ["wifi", "bluetooth", "dnd", "night", "caffeine", "power", "vpn", "dark", "record", "widgets"].concat(Power.hasBattery || (qs.tiles || []).includes("airplane") ? ["airplane"] : [])
        readonly property var tileIds: (qs.tiles?.length ? qs.tiles : allTiles).filter(t => t === "gameMode" || allTiles.includes(t))
        readonly property var tileComps: ({ wifi: tile_wifi, bluetooth: tile_bluetooth, dnd: tile_dnd, night: tile_night, caffeine: tile_caffeine, gameMode: tile_gameMode, power: tile_power, vpn: tile_vpn, dark: tile_dark, record: tile_record, widgets: tile_widgets, airplane: tile_airplane })

        ColumnLayout {
            width: parent.width
            spacing: Math.round(Theme.sp4 * panel.spacingScale)

            Loader {
                Layout.fillWidth: true
                visible: panel.dashboard
                active: panel.dashboard && panel.visible
                sourceComponent: DashboardDetail {
                    section: panel.detail
                    expanded: panel.wide
                    availableHeight: panel.modelData.height - Theme.barHeight - panel.cardPadding * 2 - 100
                }
            }

            Header { Layout.fillWidth: true; visible: !panel.dashboard && !panel.grid && panel.qs.sections.header !== false }

            // ── pager: main page ⇄ detail page ──
            Item {
                id: pager
                visible: !panel.dashboard
                Layout.fillWidth: true
                implicitHeight: panel.detail !== "" ? Math.max(main.implicitHeight, 380) : main.implicitHeight
                clip: true

                readonly property var pages: ({ background: backgroundC, wifi: wifiC, bluetooth: btC,
                    audio: audioC, mic: micC, mixer: mixerC, night: nightC, vpn: vpnC, dnd: dndC, power: powerC })
                readonly property Component currentPage: pages[panel.detail] ?? null
                property Component lastPage: null
                onCurrentPageChanged: if (currentPage) lastPage = currentPage
                property real slide: currentPage ? 1 : 0
                Behavior on slide { Anim { area: "control"; duration: Theme.pageDuration(area); easing.bezierCurve: Theme.curves.emphasizedDecel } }

                ColumnLayout {
                    id: main
                    enabled: panel.detail === ""
                    width: parent.width
                    x: Theme.pageSlide ? -pager.slide * Theme.travel(Theme.sp5, "control") : 0
                    opacity: 1 - pager.slide
                    visible: opacity > 0
                    spacing: Math.round(Theme.sp4 * panel.spacingScale)

                    DashboardSummary {
                        Layout.fillWidth: true
                        visible: panel.visible
                    }

                    TileGrid {
                        compact: panel.height < 1100 * Theme.scale
                        visible: panel.grid
                        Layout.fillWidth: true
                        screenName: panel.modelData.name
                        onOpenDetail: d => Panels.controlDetail = d
                    }

                    RowLayout {
                        visible: Biri.available
                        Layout.alignment: Qt.AlignHCenter
                        FIconButton { icon: "view_carousel"; accessibleName: I18n.tr("Overview"); onClicked: { Panels.close(); Niri.action("toggle-overview"); } }
                        FIconButton { visible: !!Biri.info.floating; icon: "picture_in_picture"; accessibleName: I18n.tr("Toggle floating windows"); onClicked: Niri.action("toggle-floating-windows") }
                        FIconButton { visible: !!Biri.info.dwt; icon: "touchpad_mouse"; accessibleName: I18n.tr("Toggle disable while typing"); onClicked: Niri.action("toggle-dwt") }
                        FIconButton { visible: Biri.profile; icon: "inventory_2"; accessibleName: I18n.tr("Scratchpads"); onClicked: Biri.open("pads") }
                        FIconButton { visible: Biri.profile; icon: "auto_awesome"; accessibleName: I18n.tr("Pause or resume Biri effects"); active: !Biri.settings.paused; onClicked: Biri.save({paused: !Biri.settings.paused}) }
                        FIconButton { visible: Biri.profile; icon: "present_to_all"; accessibleName: I18n.tr("Presentation displays"); onClicked: Biri.open("devices") }
                    }

                    SlidersCard {
                        Layout.fillWidth: true
                        visible: !panel.grid && panel.qs.sections.sliders !== false
                        onOpenDetail: d => Panels.controlDetail = d
                    }

                    GridLayout {
                        visible: !panel.grid && panel.qs.sections.tiles !== false
                        Layout.fillWidth: true
                        uniformCellWidths: true
                        columns: Math.max(1, Math.min(panel.qs.columns || 2, Math.floor((width + columnSpacing) / (166 * Theme.scale + columnSpacing))))
                        rowSpacing: Math.round(Theme.sp3 * panel.spacingScale)
                        columnSpacing: Math.round(Theme.sp3 * panel.spacingScale)

                        // tiles in the order chosen in Settings → Quick settings
                        Repeater {
                            model: panel.tileIds
                            Loader {
                                required property string modelData
                                Layout.fillWidth: true
                                Layout.minimumWidth: 0
                                Layout.preferredWidth: 1
                                sourceComponent: panel.tileComps[modelData] ?? null
                            }
                        }
                    }

                    MediaCard {
                        Layout.fillWidth: true
                        visible: panel.grid || panel.qs.sections.media !== false
                        onOpenPlayer: Panels.controlDetail = "media"
                    }

                    ListRow {
                        icon: "apps"
                        title: I18n.tr("Background apps") + " · " + background.apps.length
                        onClicked: Panels.controlDetail = "background"
                        FIcon { icon: "chevron_right" }
                    }
                }

                Loader {
                    width: parent.width
                    height: pager.height
                    x: Theme.pageSlide ? (1 - pager.slide) * Theme.travel(Theme.sp5, "control") : 0
                    opacity: pager.slide
                    visible: opacity > 0
                    enabled: panel.detail !== ""
                    // Retain the outgoing page until its last frame. Clearing
                    // sourceComponent immediately would leave a blank slide.
                    active: !panel.dashboard && (pager.currentPage !== null || pager.slide > 0)
                    sourceComponent: pager.currentPage ?? pager.lastPage
                }
            }
        }

        BackgroundApps {
            id: background
            watching: panel.shouldShow && (panel.detail === "" || panel.detail === "background")
        }

        Component {
            id: tile_wifi
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent
                        icon: Network.icon
                        title: I18n.tr("Wi-Fi")
                        subtitle: Network.label
                        active: Network.wifiEnabled
                        hasDetails: true
                        onClicked: Network.setWifi(!Network.wifiEnabled)
                        onDetailsClicked: {
                            Panels.controlDetail = "wifi";
                            Network.scan(true);
                        }
                    }
        }

        Component {
            id: tile_bluetooth
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent2
                        icon: BluetoothState.icon
                        title: I18n.tr("Bluetooth")
                        subtitle: BluetoothState.label
                        active: BluetoothState.enabled
                        hasDetails: BluetoothState.available
                        onClicked: BluetoothState.setEnabled(!BluetoothState.enabled)
                        onDetailsClicked: Panels.controlDetail = "bluetooth"
                    }
        }

        Component {
            id: tile_dnd
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent3
                        icon: "do_not_disturb_on"
                        title: I18n.tr("Do not disturb")
                        subtitle: Notifs.dndStatus
                        active: Notifs.dnd
                        hasDetails: true
                        onClicked: Notifs.setDnd(!Notifs.dnd)
                        onDetailsClicked: Panels.controlDetail = "dnd"
                    }
        }

        Component {
            id: tile_airplane
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent
                        icon: Airplane.on ? "airplanemode_active" : "airplanemode_inactive"
                        title: I18n.tr("Airplane mode")
                        subtitle: Airplane.on ? I18n.tr("On") : I18n.tr("Off")
                        active: Airplane.on
                        onClicked: Airplane.set(!Airplane.on)
                    }
        }

        Component {
            id: tile_night
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.warning
                        icon: "nightlight"
                        title: I18n.tr("Night light")
                        subtitle: Toggles.status
                        active: Toggles.nightLight
                        hasDetails: true
                        onClicked: Toggles.setNightLight(!Toggles.nightLight)
                        onDetailsClicked: Panels.controlDetail = "night"
                    }
        }

        Component {
            id: tile_gameMode
            FTile {
                Layout.fillWidth: true
                tint: Theme.accent2
                icon: "sports_esports"
                title: I18n.tr("Game Mode")
                subtitle: GameMode.status
                active: GameMode.active
                onClicked: GameMode.toggle()
            }
        }

        Component {
            id: tile_caffeine
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent2
                        icon: "coffee"
                        title: I18n.tr("Caffeine")
                        subtitle: Toggles.caffeine ? I18n.tr("Staying awake") : I18n.tr("Off")
                        active: Toggles.caffeine
                        onClicked: Toggles.caffeine = !Toggles.caffeine
                    }
        }

        Component {
            id: tile_power
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent
                        icon: Power.profileIcon
                        title: I18n.tr("Power")
                        subtitle: Power.profileName
                        active: Power.profileId !== "balanced"
                        hasDetails: true
                        onClicked: Power.cycleProfile()
                        onDetailsClicked: Panels.controlDetail = "power"
                    }
        }

        Component {
            id: tile_vpn
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent3
                        icon: Network.vpnActive ? "vpn_lock" : "vpn_key"
                        title: I18n.tr("VPN")
                        subtitle: Network.vpnActive ? Network.activeVpns.map(v => v.name).join(", ") : Network.vpns.length ? I18n.tr("Off") : I18n.tr("Not set up")
                        active: Network.vpnActive
                        hasDetails: true
                        onClicked: {
                            if (Network.vpnActive)
                                Network.activeVpns.forEach(v => Network.setVpn(v.name, false));
                            else if (Network.vpns.length === 1)
                                Network.setVpn(Network.vpns[0].name, true);
                            else
                                Panels.controlDetail = "vpn";
                        }
                        onDetailsClicked: Panels.controlDetail = "vpn"
                    }
        }

        Component {
            id: tile_dark
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent2
                        icon: Theme.dark ? "dark_mode" : "light_mode"
                        title: I18n.tr("Dark mode")
                        subtitle: Theme.dark ? I18n.tr("On") : I18n.tr("Off")
                        active: Theme.dark
                        onClicked: Settings.data.appearance.mode = Theme.dark ? "light" : "dark"
                    }
        }

        Component {
            id: tile_record
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.error
                        icon: Recorder.recording ? "stop_circle" : "screen_record"
                        title: Recorder.recording ? I18n.tr("Stop recording") : I18n.tr("Record screen")
                        subtitle: Recorder.recording ? Recorder.clock : I18n.tr("This screen · ⋯ for an area")
                        active: Recorder.recording
                        hasDetails: !Recorder.recording
                        onClicked: {
                            Panels.close();
                            Recorder.toggle("screen", panel.modelData.name);
                        }
                        onDetailsClicked: {
                            Panels.close();
                            Recorder.start("region", "");
                        }
                    }
        }

        Component {
            id: tile_widgets
                    FTile {
                        Layout.fillWidth: true
                        tint: Theme.accent3
                        icon: "widgets"
                        title: I18n.tr("Desktop widgets")
                        subtitle: Settings.data.desktop.enabled ? (Settings.data.desktop.widgets.length ? Settings.data.desktop.widgets.length + I18n.tr(" on the desktop") : I18n.tr("Add some")) : I18n.tr("Off")
                        active: Settings.data.desktop.enabled && Settings.data.desktop.widgets.length > 0
                        onClicked: {
                            Settings.data.desktop.enabled = true;
                            Panels.editWidgets(panel.modelData.name);
                        }
                    }
        }

        Component {
            id: backgroundC
            DetailPage {
                title: I18n.tr("Background apps")
                onBack: Panels.controlDetail = ""
                FText {
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                    dim: true
                    text: background.failed ? I18n.tr("Could not refresh or stop the app.")
                        : background.apps.length ? I18n.tr("Stopping an app can discard unsaved changes.")
                        : I18n.tr("No background apps found")
                }
                Repeater {
                    model: background.apps
                    ListRow {
                        id: appRow
                        required property var modelData
                        title: modelData.name
                        subtitle: modelData.app + " · PID " + modelData.pid
                        icon: "apps"
                        FIconButton {
                            icon: "close"
                            accessibleName: I18n.tr("Stop") + " " + appRow.title
                            enabled: !background.busy
                            onClicked: background.terminate(appRow.modelData)
                        }
                    }
                }
            }
        }
        Component { id: wifiC; WifiPage { onBack: Panels.controlDetail = "" } }
        Component { id: btC; BluetoothPage { onBack: Panels.controlDetail = "" } }
        Component { id: audioC; AudioDevicesPage { onBack: Panels.controlDetail = ""; input: false } }
        Component { id: vpnC; VpnPage { onBack: Panels.controlDetail = "" } }
        Component { id: powerC; PowerPage { onBack: Panels.controlDetail = "" } }
        Component { id: micC; AudioDevicesPage { onBack: Panels.controlDetail = ""; input: true } }
        Component { id: mixerC; MixerPage { onBack: Panels.controlDetail = "" } }
        Component { id: dndC; DndPage { onBack: Panels.controlDetail = "" } }
        Component { id: nightC; NightPage { onBack: Panels.controlDetail = "" } }
    }
}
