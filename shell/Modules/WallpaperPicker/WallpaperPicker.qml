import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

Variants {
    model: Panels.screensFor("wallpaper")

    OverlayPanel {
        id: panel
        // the grid switcher; the carousel one is WallpaperCarousel (Settings → Wallpaper → Switcher)
        name: Settings.data.wallpaper.picker === "grid" ? "wallpaper" : "wallpaper-grid"
        placement: Settings.data.control.wallpaperPlacement || "bar"
        bottomDrawer: placement === "bottom"
        cardWidth: Math.min(980, modelData.width - 80)
        onOpened: Wallpapers.rescan()
        property string source: "folder"        // folder | wallhaven | kde | live

        ColumnLayout {
            width: parent.width
            spacing: Theme.sp3

            RowLayout {
                Layout.fillWidth: true
                FText {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    text: I18n.tr("Wallpapers") + (panel.source === "folder" ? " (" + Wallpapers.files.length + ")" : "")
                    font.pixelSize: Theme.fsXl
                    font.weight: Font.Bold
                    elide: Text.ElideRight
                }
                FIconButton { icon: "shuffle"; accessibleName: I18n.tr("Random wallpaper"); onClicked: Wallpapers.random(panel.modelData.name) }
                FIconButton { icon: "refresh"; accessibleName: I18n.tr("Refresh"); onClicked: Wallpapers.rescan() }
                FIconButton { icon: "tune"; accessibleName: I18n.tr("Wallpaper settings"); onClicked: Panels.openSettings("wallpaper") }
            }

            GridLayout {
                Layout.fillWidth: true
                columns: width >= 720 * Theme.scale ? 2 : 1
                columnSpacing: Theme.sp3
                rowSpacing: Theme.sp2
                FSegmented {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    Layout.preferredWidth: 400 * Theme.scale
                    implicitHeight: Math.round(34 * Theme.scale)
                    options: [{ value: "folder", label: I18n.tr("Your folder") }, { value: "wallhaven", label: I18n.tr("Wallhaven") }, { value: "kde", label: I18n.tr("KDE Store") }, { value: "live", label: I18n.tr("Live") }]
                    current: panel.source
                    onSelected: v => panel.source = v
                }
                FSegmented {
                    visible: Quickshell.screens.length > 1
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    Layout.preferredWidth: 320 * Theme.scale
                    implicitHeight: Math.round(34 * Theme.scale)
                    options: [{ value: false, label: I18n.tr("All screens") }, { value: true, label: I18n.tr("This screen (") + panel.modelData.name + ")" }]
                    current: Settings.data.wallpaper.perScreen
                    onSelected: v => Settings.data.wallpaper.perScreen = v
                }
            }

            WallpaperGrid {
                visible: panel.source === "folder"
                Layout.fillWidth: true
                implicitHeight: 460
                screenName: panel.modelData.name
                onWallpaperApplied: if (panel.shouldShow) Panels.close()
            }
            Loader {
                Layout.fillWidth: true
                active: panel.source === "wallhaven"
                visible: active
                sourceComponent: WallhavenGrid {
                    screenName: panel.modelData.name
                    onWallpaperApplied: if (panel.shouldShow) Panels.close()
                    minSize: Qt.size(panel.modelData.width, panel.modelData.height)
                }
            }
            Loader {
                Layout.fillWidth: true
                active: panel.source === "kde"
                visible: active
                sourceComponent: KdeStoreGrid {
                    screenName: panel.modelData.name
                    onWallpaperApplied: if (panel.shouldShow) Panels.close()
                }
            }
            Loader {
                Layout.fillWidth: true
                Layout.preferredHeight: 560
                active: panel.source === "live"
                visible: active
                sourceComponent: LiveGrid {
                    screenName: panel.modelData.name
                    onWallpaperApplied: if (panel.shouldShow) Panels.close()
                }
            }
        }
    }
}
