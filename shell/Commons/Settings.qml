pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io

// Persistent user settings, stored at ~/.config/flamenco/settings.json.
// Every property here is live: edit the file by hand or through the
// settings app and the shell updates instantly.
Singleton {
    id: root

    readonly property alias data: adapter
    readonly property string materialIconTheme: "Flamenco-Material"
    property bool ready: false

    FileView {
        id: file

        path: Paths.configDir + "/settings.json"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            root.migrate();
            root.ready = true;
        }
        onLoadFailed: err => {
            if (err === FileViewError.FileNotFound) {
                adapter.configVersion = root.currentVersion;
                writeAdapter();
            }
            root.ready = true;
        }
        onAdapterUpdated: saveTimer.restart()

        JsonAdapter {
            id: adapter

            // bumped when defaults change in a way existing configs should pick up
            // 0 = written before versioning existed; new files get currentVersion
            property int configVersion: 0

            property JsonObject security: JsonObject {
                property bool allowThemeScripts: false
            }

            property JsonObject general: JsonObject {
                property var hiddenSettingsPages: []
                property bool advancedSettings: false   // Settings also shows the fine-tuning
                property var settingsSidebarOrder: ({})
                property bool use24h: false
                property string language: ""        // Flamenco's own text: "" follows the system | en | es…
                property string dateStyle: "dmy"   // dmy (Wednesday, 28 October) | mdy (Wednesday, October 28) | iso (2026-10-28)
                property int firstDay: -1          // first day of the week: -1 as the language has it | 0 Sunday | 1 Monday | 6 Saturday
                property bool showSeconds: false
                property string avatar: "~/.face"
                property string terminal: "kitty"
                property bool browserPicker: false   // links ask which browser opens them
                property bool airplane: false         // every radio off; the ones that were on come back after
                property var airplaneRestore: ({})    // { wifi, bluetooth }
                property string seenVersion: ""      // the version whose "What's new" was seen
                property bool setupDone: false        // first-run setup finished (or skipped)
                property bool nativeNetworkEditor: true          // edit connections in Settings → Network
                property string networkEditor: "nm-connection-editor"  // …or with this app
            }

            property JsonObject appearance: JsonObject {
                property string palette: LayoutDefaults.defaults.appearance.palette  // see Palettes.qml, or "wallpaper"
                // a frame around the screen in the bar's color, rounding the desktop's corners
                property bool screenFrame: LayoutDefaults.defaults.appearance.screenFrame
                property int frameWidth: LayoutDefaults.defaults.appearance.frameWidth
                property int frameRadius: LayoutDefaults.defaults.appearance.frameRadius
                property string mode: LayoutDefaults.defaults.appearance.mode  // dark | light
                property real roundness: LayoutDefaults.defaults.appearance.roundness  // corner radius multiplier
                // transparency (Appearance → Transparency): each part's opacity, all scaled by uiOpacity.
                // -1 = the same as the panels (so older settings keep their look)
                property real panelOpacity: LayoutDefaults.defaults.appearance.panelOpacity
                property real uiOpacity: 1.0
                property real barOpacity: -1
                property real popupOpacity: -1          // notifications, OSD, menus, pop-ups
                property real switcherOpacity: -1       // app switcher and wallpaper switcher
                property real settingsOpacity: 1.0      // the Settings window
                property bool blur: false               // blur behind the shell's surfaces (Hyprland)
                property string finish: "flat" // Fixed Material 3 surface style.
                property real animSpeed: 1.0          // 0 disables animations
                // motion style for every animation: expressive (springy) | smooth (no overshoot) | snappy | minimal
                property string motionStyle: LayoutDefaults.defaults.appearance.motionStyle
                property var panelEffects: ({})        // panel name → effect; empty inherits panelEffect
                property var motionDurations: ({})     // role → milliseconds; unset roles use theme defaults
                property real effectDistance: 1.0
                property real springStrength: 0.65
                property string pageEffect: LayoutDefaults.defaults.appearance.pageEffect  // slide | fade | none
                property bool ambientMotion: true
                // speed per area (1 = normal, 2 = twice as fast, 0 = no animation)
                property var motionAreas: ({ panels: 1, notifications: 1, bar: 1, workspaces: 1, dock: 1, launcher: 1, lock: 1 })
                property string panelEffect: LayoutDefaults.defaults.appearance.panelEffect  // how panels open: bloom | rise | fade | slide | zoom | none
                property string notifEffect: "slide"    // how notifications arrive: slide | fade | pop
                property bool ripple: true              // ripple where you click
                property bool smoothScroll: false       // Flamenco's gliding wheel scrolling; off: standard (niri's settings)
                property bool hoverZoom: true           // things grow a little under the pointer
                property real uiScale: 1.0
                property string fontFamily: "Google Sans Flex"
                property string monoFamily: "Google Sans Code"
                property string iconStyle: "filled"     // filled | outlined
                // the shell's own icons: flamenco (Material Symbols, built in) | apps (the icon theme
                // apps use, App Theming) | any installed icon theme's name
                property string uiIcons: "flamenco"
                property bool blendPanels: LayoutDefaults.defaults.appearance.blendPanels  // panels connect to the bar, no gap (like DMS)
                // switch dark ↔ light by itself: off | sun (sunset / sunrise) | schedule
                property string autoMode: "off"
                property string darkAt: "20:00"
                property string lightAt: "07:00"
                property int iconWeight: 500            // 300 (light) … 700 (bold)
                property bool shadows: true
                property bool dimBehindPanels: true
                property real textScale: 1.0          // text alone, on top of uiScale (Accessibility)
                property bool highContrast: false     // stronger text and lines, no transparency
                property string accentOverride: LayoutDefaults.defaults.appearance.accentOverride  // "#rrggbb" replaces the palette's accent ("" = palette)
                property string textColor: ""         // "" = the palette's | "accent" | "#rrggbb"
                property bool textColorApps: true     // apps get that text color too (App Theming)
                property string caretColor: "accent"  // the text cursor: "accent" | "text" | "#rrggbb"
                property string layoutPreset: ""     // no longer used; read to upgrade older files
            }

            property JsonObject bar: JsonObject {
                property string position: LayoutDefaults.defaults.bar.position  // top | bottom | left | right | top-left | top-right | bottom-left | bottom-right | free
                property string length: LayoutDefaults.defaults.bar.length  // full (edge to edge) | fit (just around its widgets)
                property string align: LayoutDefaults.barDefaults.align  // fit: where on its edge: start | center | end
                property int endMargin: LayoutDefaults.defaults.bar.endMargin  // notch: one notch along the edge, this far from both ends (0: one per section)
                property real iconScale: LayoutDefaults.barDefaults.iconScale  // bar icons: 0.8 small … 1.4 large
                property string arrange: LayoutDefaults.defaults.bar.arrange  // full: spread (sections at the ends and middle) | start | center | end (packed together)
                // floating | attached | islands | framed (a solid bar with pill groups)
                // | notch (each section a tab growing out of the screen's edge or frame)
                // | capsule (one pill hugging the widgets) | minimal (no bar, a soft shade) | outline (see-through, outlined)
                property string style: LayoutDefaults.defaults.bar.style
                property var freePos: ({ x: 0.3, y: 0.04 }) // freeroam: where the bar is (top-left, as shares of the screen)
                property int margin: LayoutDefaults.defaults.bar.margin  // px from the screen edge (-1: the windows' gap, so they line up)
                property int islandRadius: 15
                property int radius: LayoutDefaults.defaults.bar.radius  // corner radius in px (-1: the theme's roundness)
                property real spacing: LayoutDefaults.defaults.bar.spacing  // between widgets: 0.6 compact · 1 normal · 1.5 roomy
                property bool border: LayoutDefaults.defaults.bar.border  // a thin outline (floating, islands)
                property bool shadow: true            // a drop shadow (with Appearance → Drop shadows on)
                property int height: LayoutDefaults.defaults.bar.height
                property string workspaceStyle: LayoutDefaults.defaults.bar.workspaceStyle  // pills | numbers | dots | apps (each workspace's app icons)
                property bool trayHidePassive: false  // hide tray icons whose app reports "passive"
                property bool trayNativeMenus: false  // use Qt's native menus instead of themed ones
                property int trayMaxVisible: 6        // extra icons go into an overflow drawer
                property string taskbarScope: "all"   // taskbar widget: all | screen | workspace
                property string micIndicator: "inuse" // microphone widget: inuse (while recording) | inuse-muted (also while muted) | always
                property string micStyle: "icon"      // microphone widget: icon | dot | pill | ring | text
                property var perScreen: ({})          // screens with their own widgets: { "DP-1": { left, center, right } }
                property bool taskbarTitles: false    // window titles next to the taskbar's icons
                property string clockLayout: LayoutDefaults.defaults.bar.clockLayout  // clock: inline (time • date) | stacked (time over date) | time
                property string clockAlign: LayoutDefaults.defaults.bar.clockAlign  // clock text: left | center | right
                // hiding: never | auto (until the pointer reaches the edge) | windows (while windows are open on the workspace)
                property string hide: "never"
                property int hideDelay: 600         // ms after the pointer leaves before it hides
                property bool hideOnOverview: false // out of the way while niri's overview is open
                property bool showOnSwitch: true    // an auto-hidden bar shows for a moment when switching workspaces
                // the empty bar: what scrolling and middle / right clicks do
                property string wheelAction: "none"  // none | workspaces | volume | brightness
                property string middleAction: "none" // none | overview | launcher | control | settings | command
                property string rightAction: "none"
                property string middleCommand: ""
                property string rightCommand: ""
                // widgets' options
                property bool lockKeysAlways: false // Caps / Num Lock: only while on, or always
                property string diskMount: "/"      // the disk widget's disk
                property int lyricsWidth: 320       // the lyric line's widest
                property string lastVpn: ""         // the VPN widget toggles this one
                property var customs: ({})          // custom widgets: { "custom:1": { name, exec, interval, watch, icon, onClick, onRightClick, onMiddleClick } }
                property int revealSize: 3          // px strip at the edge that brings it back
                property bool hideKeepSpace: false  // windows keep the bar's space while it's hidden
                // battery indicator theme: icon | battery (shape, percent inside) | outline | cells | vertical | ring | pill | dot | text
                property string batteryStyle: LayoutDefaults.defaults.bar.batteryStyle
                property string batteryColors: "theme"  // theme (accent) | level (red → amber → green) | mono
                property bool batteryPercent: LayoutDefaults.defaults.bar.batteryPercent  // show the percent
                property int batteryLow: 15             // percent at which it turns red
                property bool batteryBlink: true        // blink when nearly empty (10% below low) and not charging
                property bool batteryChargeAnim: true
                property string batteryChargeEffect: "classic"  // classic | line | pulse | dots
                property string statsStyle: LayoutDefaults.defaults.bar.statsStyle  // CPU / RAM widget: text | rings (circular gauges) | gauges (the rings alone)
                property bool statsTemp: LayoutDefaults.defaults.bar.statsTemp  // CPU / RAM widget: the temperature too
                // the start button (widget "launcher")
                property string startIcon: LayoutDefaults.defaults.bar.startIcon  // apps | distro | flamenco | custom
                property string startCustom: ""       // custom: a Material Symbols name, or a picture file
                property string startLabel: LayoutDefaults.defaults.bar.startLabel  // text beside the icon, e.g. "Start"
                // Widget order for the default Flamenco layout
                property var left: LayoutDefaults.defaults.bar.left.slice()
                property var center: LayoutDefaults.defaults.bar.center.slice()
                property var right: LayoutDefaults.defaults.bar.right.slice()
            }

            property JsonObject dock: JsonObject {
                property bool enabled: LayoutDefaults.defaults.dock.enabled
                // classic (app icons) | panel (also a start button, the overview, a clock and the weather, as pills)
                property string style: "classic"
                property var parts: ({ launcher: true, overview: true, clock: true, weather: true })
                property bool autoHide: true
                property bool magnify: true
                property bool showRunning: true       // also show running apps that aren't pinned
                property int revealSize: 6            // px of the dock edge that reveals an auto-hidden dock
                property int iconSize: 48
                property var pinned: ["firefox", "org.kde.dolphin", "kitty"]
                property string position: "bottom"   // top | bottom | left | right
                property string screen: ""           // output name; "" = every screen
                property real zoom: 0.5              // magnification: how much bigger the icon under the pointer gets
                property int spacing: 6              // px between icons
                property bool attachToFrame: true
                property int margin: 8               // px between the dock and the screen edge
                property int hideDelay: 450          // ms an auto-hidden dock stays after the pointer leaves
                property real opacity: 1.0           // background opacity (on top of the panel opacity)
                property real roundness: 1.0         // corner radius, as a share of the theme's
                property bool border: true
                property string indicator: "line"    // line | dot | count (a dot per window) | none
                property real tint: 0                 // icons tinted toward the accent: 0 (as drawn) … 1
                property bool thisScreen: false       // only apps with windows on the dock's own screen
                property bool separator: true        // line between pinned and other running apps
                property bool labels: true           // app name on hover
            }

            // Desktop widgets: on the desktop above the wallpaper, under windows.
            // Added and arranged from quick settings → Desktop widgets.
            property JsonObject desktop: JsonObject {
                property bool enabled: true
                property bool menu: true              // right-clicking the desktop opens its menu
                property string style: "card"         // card | glass | bare
                property real opacity: 0.8            // card background opacity
                // [{ id, type, screen, x, y, size, text }]; x / y: the top-left corner as a
                // share of the screen (0–1), size: s | m | l, text: a note's text
                property var widgets: []
            }

            // AI assistant (Settings → AI). API keys aren't kept here: they're in the
            // keyring (or ~/.config/flamenco/ai-keys.json), set through `flamenco ai key`.
            property JsonObject ai: JsonObject {
                property bool enabled: false
                property string provider: "anthropic"  // anthropic | openai | gemini | openrouter | lmstudio | ollama | custom
                property var providers: ({})           // per provider: { baseUrl, model }
                property string systemPrompt: "You are a helpful assistant built into the Flamenco desktop shell on Linux (niri or Hyprland). Answer clearly and concisely."
                property string effort: "low"          // Claude: low | medium | high
            }

            // Quick settings (the control center): where it opens and what's in it
            property JsonObject control: JsonObject {
                property string monitorDevice: "cpu"
                property string monitorMetric: "usage"
                property string placement: LayoutDefaults.defaults.control.placement  // bar | center | top/bottom and their corners
                property real panelSpacing: LayoutDefaults.defaults.control.panelSpacing
                property string activityPlacement: LayoutDefaults.defaults.control.activityPlacement  // the activity panel: bar | center-left | center-right
                // the wallpaper switcher's grid: bar | center | bottom
                property string wallpaperPlacement: LayoutDefaults.defaults.control.wallpaperPlacement
                property string align: LayoutDefaults.defaults.control.align  // auto (next to its bar button) | left | center | right
                // pills | grid (editable) | cards | classic
                property string style: LayoutDefaults.defaults.control.style
                property var grid: []                 // the grid's tiles in order: [{ id, w }] (w: 1 half, 2 whole row); [] = the default
                property int width: LayoutDefaults.defaults.control.width
                property int columns: LayoutDefaults.defaults.control.columns
                property var sections: ({ header: true, sliders: true, tiles: true, media: true })
                property var tiles: []                // shown tiles in order; [] = all, in the default order
            }

            // Clipboard history (cliphist): the bar's clipboard button and the launcher's ";"
            property JsonObject clipboard: JsonObject {
                property bool showBarIcon: true
                property bool watch: true             // Flamenco records the history (wl-paste --watch cliphist store)
                property int maxItems: 500            // entries cliphist keeps
            }

            // The app switcher (Alt+Tab)
            property JsonObject switcher: JsonObject {
                property bool previews: true         // pictures of the windows on the cards, where the compositor allows it
                property string layout: "cards"       // cardpaper | cards | compact | list
            }

            // Package updates in the bar (`flamenco updates`)
            property JsonObject updates: JsonObject {
                property bool enabled: true           // check for package updates at all
                property bool showInBar: true         // the bar's updates icon (when there are some)
                property int interval: 60             // minutes between checks
            }

            // Calendars shown in the calendar panel (`flamenco calendar events`):
            // [{ name, url, color, enabled }]; url: an ICS link, an .ics file or a vdir folder
            // sources: also { type: "caldav", account: id, url: the calendar's address } from Online Accounts
            property JsonObject calendar: JsonObject {
                property var sources: []
                // Online Accounts (CalDAV sign-ins): [{ id, kind, name, server, user }];
                // passwords are in the keyring (`flamenco accounts secret`), never here
                property var accounts: []
            }

            // Screen recording (`flamenco record`)
            property JsonObject record: JsonObject {
                property string backend: "auto"       // auto | wf-recorder | gpu-screen-recorder
                property string audio: "none"         // none | desktop | mic | both
                property int fps: 60
                property string dir: "~/Videos/Recordings"
            }

            property JsonObject launcher: JsonObject {
                property string placement: LayoutDefaults.defaults.launcher.placement
                property string superKeyAction: "launcher" // launcher | off
                property real superHold: 0.6          // s: Super held longer than this isn't a tap
                property int maxResults: LayoutDefaults.defaults.launcher.maxResults
                property int width: LayoutDefaults.defaults.launcher.width
                property bool calculator: true
                property bool clipboard: true
                property bool emoji: true             // ":" searches emoji
                property bool colors: true            // "#" color tools and the screen color picker
                property var recentEmoji: []
                // what searching also finds (Settings → Launcher → Search)
                property bool searchWindows: true     // open windows
                property bool searchSettings: true    // Flamenco's settings pages and options
                property bool searchSession: true     // lock, log out, restart…
                property bool webSearch: true         // "search the web for …" last
                property string webEngine: "duckduckgo" // duckduckgo | google | bing | brave | startpage | ecosia | a URL with %s
                property bool files: true             // "/" searches files in your home folder
                property string view: LayoutDefaults.defaults.launcher.view          // grid | list (apps as a grid with categories, until you type)
                property bool startMenu: LayoutDefaults.defaults.launcher.startMenu   // a card with search on top and the session below, and a filled start button
                property string sortOrder: "default"
                property var folders: []              // [{ id, name, apps: [desktop ids] }]
                property var pinned: []               // desktop ids, first when nothing's typed (Ctrl+P pins)
            }

            // brightness (Settings → Displays): the lowest it goes, so the screen never goes black
            property JsonObject brightness: JsonObject {
                property real minimum: 0.05           // 0.01–0.5, for the built-in screen and external monitors
            }
            // warning and critical levels for the CPU/RAM widget and the Performance panel
            // (Settings → System check → Levels): percent, or °C for temperatures
            property JsonObject monitor: JsonObject {
                property int cpuWarn: 70
                property int cpuCrit: 90
                property int memWarn: 75
                property int memCrit: 90
                property int tempWarn: 75
                property int tempCrit: 90
                property int gpuWarn: 80
                property int gpuCrit: 95
                property int diskWarn: 85
                property int diskCrit: 95
                property string warnColor: ""         // "" = the theme's warning color
                property string critColor: ""         // "" = the theme's error color
            }
            // Settings → Bluetooth
            property JsonObject bluetooth: JsonObject {
                property bool autoConnect: true       // reconnect trusted devices when Bluetooth comes on
                property bool showUnnamed: false      // list nearby devices that only have an address
                property bool signal: true            // signal strength while searching
            }
            // media players (Settings → Sound → Media players), by the name they give (Spotify, mpv, Firefox…)
            property JsonObject media: JsonObject {
                property string preferred: ""         // followed when it has something, unless another one is playing
                property var ignored: []              // never shown
                property var seen: []                 // names seen so far, for the settings list
            }
            // your own commands when something happens (Settings → Auto-start → Hooks)
            property JsonObject hooks: JsonObject {
                property string wallpaper: ""
                property string darkMode: ""
                property string lock: ""
                property string unlock: ""
                property string startup: ""
                property string colors: ""
            }
            // small pop-ups when something changes (Caps Lock, keyboard layout, power profile, Wi-Fi…)
            property JsonObject toasts: JsonObject {
                property bool enabled: true
                property string position: "bottom-center" // top-center | bottom-center | center
                property bool lockKeys: true          // Caps Lock, Num Lock
                property bool layout: true            // keyboard layout
                property bool powerProfile: true
                property bool connections: true       // Wi-Fi, Bluetooth, airplane mode
                property bool modes: true             // Do Not Disturb, night light, keep awake, dark mode
            }
            // a pop-up when a drive or an accessory is plugged in or taken out (Settings → Notifications → Devices)
            property JsonObject devices: JsonObject {
                property bool enabled: true
                property string position: "top-center" // top-left | top-center | top-right | bottom-left | bottom-center | bottom-right
                property int timeout: 5               // seconds a pop-up stays (drives with buttons: twice that)
                property bool drives: true            // USB drives and memory cards (with Open and Eject)
                property bool accessories: true       // keyboards, mice, phones, cameras, audio and other USB devices
                property bool removals: true          // also when they're taken out
                property bool sound: true             // the sound theme's device-added / device-removed
            }
            property JsonObject notifications: JsonObject {
                property bool popups: true
                property bool dnd: false
                property real dndUntil: 0             // ms since 1970 when it goes off by itself (0: when told to)
                property string dndSchedule: "off"    // off | custom (between dndFrom and dndTo)
                property string dndFrom: "22:00"
                property string dndTo: "07:00"
                property bool dndScheduled: false     // the schedule has turned it on for this stretch
                // who shows notifications: flamenco (the shell's own, with history) | mako (themed from the shell's colors)
                property string backend: "flamenco"
                property string position: LayoutDefaults.defaults.notifications.position  // top-right | top-left | top-center | bottom-right | bottom-left
                property int timeout: 6
                // per-app rules (Settings → Notifications → App rules):
                // [{ app, contains, popup: default|never|always, sound: bool, urgency: default|low|normal|critical,
                //    timeout: 0 (as usual) | seconds | -1 (stays), history: bool }]
                property var rules: []
                property string style: "panel"        // the notification center: panel (drop-down) | shade (a full-height sheet from a side)
                property string shadeSide: "auto"     // shade: auto (the bell's side of the bar) | left | right
                property bool shadeCalendar: true     // shade: the month above the notifications
            }

            // the Dynamic island at the top (Settings → Desktop widgets)
            property JsonObject island: JsonObject {
                property bool enabled: false
                property bool media: true             // the track while something plays
                property bool notifications: true     // grows for a notification
                property bool levels: true            // the volume / brightness as they change
                property bool idle: true              // a small pill when there's nothing to show
                property string place: "float"        // float (its own spot on screen) | bar (in the bar, the island widget)
                property string position: "top-center" // floating: top-left | top-center | top-right | bottom-left | bottom-center | bottom-right
                property bool lyrics: true            // the lyric line instead of the title, when there is one
            }
            property JsonObject osd: JsonObject {
                property bool enabled: true
                property string position: "bottom"    // top | bottom
            }

            property JsonObject wallpaper: JsonObject {
                property string dir: "~/Pictures/Wallpapers"
                property string current: ""
                property string transition: "ripple"  // fade | focus | circle | ripple | wipe | sweep | blinds | mosaic | random
                property int duration: 1200
                property string fillMode: "crop"      // crop | fit | stretch | center | tile
                // a plain color instead of a picture
                property bool solid: false
                property string solidColor: "#1e1f24"
                property var favorites: []            // paths; starred in the switcher
                property bool cycleFavorites: false   // shuffle and auto-change pick from favorites only
                // a wallpaper for light mode and one for dark mode (switching mode swaps them)
                property bool byMode: false
                property string light: ""
                property string dark: ""
                // per-screen wallpapers: each screen shuffles / cycles from its own folder ({ "DP-1": "~/Pictures/Portrait" })
                property var screenFolders: ({})
                property bool cycle: false
                property int cycleMinutes: 30
                // a different wallpaper on each screen: output name → image. A screen
                // without one shows `current`, which also drives "colors from wallpaper".
                property bool perScreen: false
                property var screens: ({})
                property string picker: "grid"       // grid | carousel | cards | cardpaper
                // live wallpapers: videos (mp4, webm, mkv, mov) and GIFs in the folder play on the desktop
                property bool live: true              // off: they show a still
                property bool livePauseSaver: true    // still while the power profile is Power saver (they play on battery otherwise)
                property bool livePauseWindows: true  // still while windows cover the workspace
                property real liveSpeed: 1.0
                property bool liveSound: false
                property string liveSource: "wikimedia" // online live wallpapers: wikimedia | pexels | pixabay
            }

            property JsonObject gaming: JsonObject {
                property bool autoGameMode: false
                property string extraGameIds: ""
                property bool quietNotifications: true
                property bool pauseWallpaper: true
                property bool keepAwake: false
                property bool hideOsd: false
                property bool feralGameMode: false
                property bool mangoHud: false
                property bool nativeResolution: false
                property var overrides: ({}) // desktop ID or Steam AppID → WxH or off
            }

            property var controllerProfiles: ({})

            property JsonObject lock: JsonObject {
                property var screenScales: ({}) // output name → percentage
                property var widgetPositions: ({})
                property bool showStatus: true
                property bool showActions: true
                property bool showClock: true
                property bool autoLock: true
                property int idleMinutes: 10          // plugged in (and computers without a battery)
                property int screenOffMinutes: 15
                property int idleMinutesBattery: 5    // on battery
                property int screenOffMinutesBattery: 7
                property bool showMedia: true
                property string backend: "flamenco"  // flamenco | command
                property string command: ""           // e.g. "hyprlock" or "swaylock -f"
                property bool fingerprint: true       // also unlock with an enrolled finger (fprintd)
            }

            // Flamenco Greeter (the greetd login screen). Applied with `flamenco greeter apply`,
            // which copies it to /var/cache/flamenco-greeter for the greeter to read.
            property JsonObject greeter: JsonObject {
                property string wallpaperMode: "desktop"  // desktop | custom | color
                property string wallpaper: ""             // image for "custom"
                property string color: ""                 // background for "color" ("" = the palette's)
                property real blur: 0.0                   // 0..1
                property real dim: 0.25                   // 0..1
                property string fontFamily: ""            // "" = the shell's font
                property string monoFamily: ""
                property real fontScale: 1.0
                property bool sessionPicker: true
                property string defaultSession: ""        // session file, e.g. "niri.desktop" ("" = the last one used)
                property var hiddenSessions: []
                property bool userList: true
                property bool rememberUser: true
                property bool powerButtons: true
                property bool fingerprint: false   // offer fingerprint login (needs pam_fprintd in /etc/pam.d/greetd)
            }

            property JsonObject weather: JsonObject {
                property bool enabled: true
                property string city: ""
                property bool fahrenheit: false
                property int forecastDays: 5          // 1–7
                property bool showFeelsLike: true
                property bool showWind: true
                property bool showHumidity: true
                property bool showSunTimes: true
                property bool showHourly: true        // next 12 hours in the Weather tab
            }

            // Keyboard layout + shortcuts, written into niri's config by `flamenco keyboard apply`
            property JsonObject keyboard: JsonObject {
                property bool imported: false         // true once read from the niri config
                property string layout: ""            // "us,es"
                property string variant: ""           // ",intl"
                property string options: ""           // "grp:alt_shift_toggle,caps:escape"
                property string model: ""
                property int repeatDelay: 600
                property int repeatRate: 25
                property bool numlock: true
                property string trackLayout: "global" // global | window
                property var shortcuts: []            // [{ key, type: flamenco|app|command|niri, value, title, locked }]
                property bool lockKeyAdded: false     // Super+L → lock was added once (0.20.1); removing it sticks
                property bool clipboardKeyAdded: false
                property bool switcherKeysAdded: false // Alt+Tab → app switcher was added once (0.31.0); removing it sticks
            }

            // Mouse & touchpad, written into the compositor config by `flamenco pointer apply`
            property JsonObject pointer: JsonObject {
                property bool imported: false         // true once read from the compositor config
                property real mouseSpeed: 0.0         // -1 (slow) … 1 (fast)
                property string mouseAccel: "adaptive" // adaptive | flat
                property bool mouseNatural: false
                property bool mouseLeftHanded: false
                property real mouseScroll: 1.0        // scroll speed multiplier
                property real touchSpeed: 0.0
                property string touchAccel: "adaptive"
                property bool touchNatural: true
                property bool tap: true               // tap to click
                property bool dwt: true               // disable while typing
                property real touchScroll: 1.0
                property real touchPinch: 1.0
                property bool tabletFocusedWindow: false
                property bool disableWithMouse: false // turn the touchpad off while a mouse is plugged in
            }

            // Window look & behavior, written into the compositor config by `flamenco compositor apply`
            property JsonObject windows: JsonObject {
                property bool imported: false         // true once read from the compositor config
                property int gaps: 12
                property bool floating: false         // window mode: windows float (true) or tile (false)
                property int struts: 0                // niri: px left and right where neighbour columns peek in
                property string centerColumn: "never" // niri: never | always | on-overflow
                property real defaultWidth: 0.5       // niri: new column width (0 = the app decides)
                property bool focusRing: true
                property int focusRingWidth: 2
                property bool border: false
                property int borderWidth: 2
                property bool syncColors: true        // ring / border colors follow the shell palette
                property string activeColor: "#ff5d73"
                property string inactiveColor: "#46343a"
                property string borderActiveColor: ""   // the border's own colors ("" = the focus ring's)
                property string borderInactiveColor: ""
                property bool gradient: false            // the focused window's ring / border as a gradient
                property string gradientTo: ""           // "" = the palette's second accent
                property int gradientAngle: 45
                property int cornerRadius: 12
                property bool shadows: true
                // Hyprland should focus a window as soon as the pointer enters it;
                // keep niri's existing default unless the user opts in there.
                property bool focusOutputsOnly: false
                property bool focusFollowsMouse: !!Quickshell.env("HYPRLAND_INSTANCE_SIGNATURE")
                property bool warpMouse: false        // move the pointer to newly focused windows
                property bool hideCursorTyping: false
                property int hideCursorAfter: 0       // ms idle before hiding the pointer (0 = never)
                property bool preferNoCsd: false       // ask apps not to draw their own title bars
                property bool floatingFrames: true    // floating mode: apps keep their frames (resize edges and cursors) anyway
                // per-app rules (Settings → Windows → Window rules), written as niri / Hyprland window rules:
                // [{ app, title, floating: ""|yes|no, width, height ("1200" or "50%"), maximized, fullscreen, output, workspace, opacity, noScreencast }]
                property var rules: []
                property bool hotCorners: true        // niri's own corner (before Screen edges took it over)
                property bool skipHotkeyOverlay: true // niri: don't show the shortcut cheat sheet at login
                property bool workspaceBackForth: false // switching to the current workspace goes back
            }

            property JsonObject workspaces: JsonObject {
                property var named: []                // [{ name, output }] persistent named workspaces
                property bool hideEmpty: false        // bar: only show workspaces with windows (and the active one)
                property bool scrollSwitch: true      // bar: scroll over the workspaces to switch
                property bool invertScroll: false
                property bool modScrollSwitch: true   // Hyprland: Super + wheel switches workspaces
                property bool modScrollInvert: false
                property bool showCount: false        // bar: window count on each workspace
            }

            // Screen corners: hover a corner to run an action
            property JsonObject edges: JsonObject {
                property bool enabled: false
                property string topLeft: "none"       // none | launcher | control | notifications | dashboard | overview | …
                property string topRight: "none"
                property string bottomLeft: "none"
                property string bottomRight: "none"
                property int delay: 250               // ms the pointer has to rest in the corner
                property int size: 2                  // px of the trigger area
                property bool niriImported: false     // niri's own hot corners were brought in here once
            }

            property JsonObject screenshot: JsonObject {
                property bool showPointer: false
                property bool saveToDisk: true        // false: clipboard only
                property int delay: 0                 // seconds
                property string path: "~/Pictures/Screenshots/Screenshot from %Y-%m-%d %H-%M-%S.png"
            }

            property JsonObject autostart: JsonObject {
                property bool runEntries: true        // start XDG autostart apps at login
            }

            property JsonObject displays: JsonObject {
                property string primary: ""
                property string appOutput: ""
                property bool primaryFirst: true
                property bool fallback: true          // turn the laptop screen on when no other screen is on
            }

            // Sleep: what the shell does itself (lid / power button live in logind, see Settings → Power)
            property JsonObject power: JsonObject {
                property bool allowSleep: true        // false: hold a systemd sleep inhibitor (lid, idle, menu)
                property bool lockOnSleep: true       // lock before any suspend/hibernate
                // power menu: seconds to hold each action before it runs (0 = runs on click)
                property real holdLogout: 0.5
                property real holdReboot: 0.5
                property real holdShutdown: 0.5
                property int countdown: 0              // seconds a chosen action counts down first (when it isn't held), 0 = none
                property bool menuHibernate: false     // the power menu's extra buttons
                property bool menuFirmware: false      // restart into the firmware (UEFI) setup
                property bool menuSwitchUser: true     // when the login manager can (dm-tool, gdmflexiserver)
                property var savedIdleMinutes: ({})  // last enabled timeout for each idle timer
                property int idleSuspendBattery: 15   // minutes idle before suspending on battery (0 = never)
                property int idleSuspendAC: 0         // … when plugged in
                property string idleSleep: "suspend"  // what idle sleep does: suspend | hibernate | suspend-then-hibernate
                // battery warnings (a notification), and what happens when it's nearly empty
                property bool batteryWarnings: true
                property int batteryWarnLow: 20       // percent
                property int batteryWarnCritical: 10
                property string batteryEmptyAction: "none" // at the critical level - 5: none | suspend | hibernate | poweroff
                // the password dialog apps ask for (polkit): Flamenco's own agent
                property bool polkitAgent: true
            }

            // Sounds: theme for apps (gsettings / GTK / KDE) and the shell's own event sounds
            property JsonObject sound: JsonObject {
                property string theme: "flamenco"     // bundled; falls back to it when a theme is missing
                property bool eventSounds: true       // let apps play event sounds
                property bool notifications: true     // shell: sound when a notification pops up
                property bool volumeFeedback: true    // shell: click when you change the volume
                property bool brightnessFeedback: true // shell: tick when you change the brightness
                property bool mixerBoost: false        // the app mixer goes to 150%
                property bool mixerStreams: true       // an app with several streams (browser tabs) can be expanded to set each
            }

            // Login / logout animations
            property JsonObject session: JsonObject {
                property string intro: "fade"         // bloom | curtain | blinds | zoom | fade | none
                property string outro: "fade"
                property int duration: 1400           // ms
                property bool greeting: true
                property bool welcome: false          // the welcome screen when you log in; off: a plain fade (unless intro is none)
                property bool goodbye: false          // the goodbye screen before logging out, restarting or shutting down; off: a plain fade
                property string logout: "flamenco"    // flamenco (straight out, after the goodbye) | niri (niri's own "Exit niri?" prompt)
                property bool slideIn: false          // the bar, dock and desktop widgets slide in when you log in
                property int slideDuration: 900       // ms each one takes
                property int slideStagger: 180        // ms between the bar, the dock and the widgets
            }

            // Dashboard: the clock/calendar popout
            property JsonObject dashboard: JsonObject {
                property int width: LayoutDefaults.defaults.dashboard.width  // compact calendar width
                property string placement: LayoutDefaults.defaults.dashboard.placement  // bar | center | top/bottom and their corners
                property real panelSpacing: LayoutDefaults.defaults.dashboard.panelSpacing
                property string style: LayoutDefaults.defaults.dashboard.style  // hub (wide, a rail on the left, Home first) | tabs (compact)
                property string defaultTab: LayoutDefaults.defaults.dashboard.defaultTab  // tabs layout: overview | media | wallpapers | weather
                property bool showMedia: true
            }

            // Night light (gammastep): warmer, optionally dimmer colors, by hand or on a schedule
            // The audio visualizer (cava): the bar's, the desktop widget's, the dashboard's and the big band's
            property JsonObject visualizer: JsonObject {
                property bool enabled: true
                property string style: LayoutDefaults.defaults.visualizer.style  // ribbon | bars | mirror | wave | dots | radial | peaks | orbit | spark
                property string colors: LayoutDefaults.defaults.visualizer.colors  // accent | palette | rainbow | fire | mono
                property string motion: LayoutDefaults.defaults.visualizer.motion  // smooth | snappy | bouncy | gravity
                property real gain: 1.0
                property real response: 1.0
                property real decay: 0.45
                property real intensity: 0.65
                property bool symmetric: LayoutDefaults.defaults.visualizer.symmetric
                property int bars: 24                 // how finely cava splits the sound (8–64)
                property int fps: 60                  // 30 | 60
                // the big one: a band across the desktop (under windows) while something plays
                property bool band: LayoutDefaults.defaults.visualizer.band
                property int bandHeight: LayoutDefaults.defaults.visualizer.bandHeight
                property string bandPosition: LayoutDefaults.defaults.visualizer.bandPosition  // bottom | center | top
                property real bandOpacity: LayoutDefaults.defaults.visualizer.bandOpacity
            }

            // Digital wellbeing: screen time per app (kept on this computer only), limits and breaks
            property JsonObject wellbeing: JsonObject {
                property bool enabled: true
                property var limits: ({})             // app id → minutes a day; a notification when it's reached
                property int breakEvery: 0            // minutes of use before a reminder to take a break (0 = never)
                property int idleAfter: 120           // seconds without input before time stops counting
            }

            // Date & Time (the system's own settings are in timedatectl; this is only what the shell does)
            property JsonObject datetime: JsonObject {
                property bool autoTimezone: false     // follow where you are (checked at start and every few hours)
            }

            property JsonObject night: JsonObject {
                property bool enabled: false          // on by hand (with no schedule)
                property int temperature: 4000        // K at full strength (6500 = neutral)
                property real brightness: 1.0         // also dim the screen a little (0.5–1)
                property string schedule: "off"       // off | sun (sunset → sunrise) | custom
                property string from: "21:00"         // custom: on at
                property string to: "07:00"           // custom: off at
                property int fade: 30                 // minutes it takes to warm up / cool down on a schedule
            }

            // Theming of regular applications, applied by `flamenco apps-theme`.
            property JsonObject apps: JsonObject {
                property bool autoApply: true         // re-apply whenever the palette changes
                // apps' look: flamenco (the shell's palette) | gnome (GNOME's defaults: Adwaita) | kde (KDE's: Breeze).
                // gnome / kde put back what Flamenco changed, e.g. for using that desktop instead
                property string scheme: "flamenco"
                property bool flatpak: true           // mirror app themes into isolated Flatpak configs
                property bool syncFonts: true         // push shell fonts to Qt + GTK
                property string iconTheme: root.materialIconTheme  // shared default for GTK and Qt apps
                property string cursorTheme: ""
                property string gtkTheme: "Adwaita"   // "" = adw-gtk3 when installed, else untouched
                property int cursorSize: 24
                // the mouse pointer recolored: "" = as the theme draws it | "accent" | "#rrggbb"
                // (Flamenco writes a tinted copy of the cursor theme, "flamenco-cursor")
                property string cursorTint: ""

                // Shared stylesheet options (used by both the QSS and GTK CSS generators)
                property bool matchRoundness: true    // follow shell roundness
                property int radius: 8                // used when matchRoundness is off
                property string scrollbars: "thin"    // thin | overlay | classic
                property string buttons: "soft"       // soft | flat | outlined
                property bool accentSelection: true   // use accent for selections / focus rings
                property real contrast: 0.0           // -1..1 tweak of surface separation

                // Qt
                property bool qt: true
                property string qtStyle: "Breeze"     // any installed style, see `flamenco list-themes`
                property string kvantumTheme: ""      // used when qtStyle is "kvantum"
                property bool qss: true               // ship a generated stylesheet via qt5ct/qt6ct
                property bool kdeColors: true         // also write ~/.local/share/color-schemes + kdeglobals
                property string customQss: ""

                // GTK
                property bool gtk: true
                property bool gtk3: true
                property bool gtk4: true              // libadwaita apps
                property bool gtkExtras: true         // extra styling beyond color overrides
                property string customGtkCss: ""
                property var extraApps: ({})          // other apps themed from the palette: { kitty: true, … }
            }
        }
    }

    // Coalesce explicit saves from the same event before the file watcher reloads.
    function flushChanges() {
        saveTimer.stop();
        file.writeAdapter();
    }

    function resetArea(area) {
        const preset = LayoutDefaults.defaults;
        const a = adapter.appearance;
        if (area === "sidebar") {
            adapter.general.hiddenSettingsPages = [];
            adapter.general.settingsSidebarOrder = {};
        } else if (area === "layout") {
            const bar = Object.assign({}, LayoutDefaults.barDefaults, preset.bar, {
                hide: "never", hideOnOverview: false, perScreen: {}
            });
            // The start icon belongs to the independent icon reset.
            delete bar.startIcon;
            delete bar.iconScale;
            LayoutDefaults.clearPlaced(adapter);
            LayoutDefaults.applySections(adapter, {
                bar, dock: { enabled: false, style: "classic", position: "bottom" },
                control: Object.assign({}, preset.control, { grid: [], tiles: [], sections: { header: true, sliders: true, tiles: true, media: true } }),
                launcher: preset.launcher, dashboard: preset.dashboard, visualizer: preset.visualizer, notifications: preset.notifications
            });
            a.screenFrame = preset.appearance.screenFrame;
            a.frameWidth = preset.appearance.frameWidth;
            a.frameRadius = preset.appearance.frameRadius;
            a.blendPanels = preset.appearance.blendPanels;
        } else if (area === "icons") {
            a.uiIcons = "flamenco";
            a.iconStyle = "filled";
            a.iconWeight = 500;
            adapter.apps.iconTheme = root.materialIconTheme;
            adapter.bar.iconScale = LayoutDefaults.barDefaults.iconScale;
            adapter.bar.startIcon = preset.bar.startIcon;
            adapter.bar.startCustom = "";
        } else if (area === "colors") {
            a.autoMode = "off";
            a.palette = preset.appearance.palette;
            a.mode = preset.appearance.mode;
            a.accentOverride = preset.appearance.accentOverride;
            a.textColor = "";
            a.caretColor = "accent";
        }
        Qt.callLater(root.flushChanges);
    }

    // Debounce writes so dragging a slider doesn't hammer the disk.
    Timer {
        id: saveTimer
        interval: 400
        onTriggered: file.writeAdapter()
    }

    readonly property var switcherLayouts: ["cardpaper", "cards", "compact", "list"]
    readonly property int currentVersion: 36

    // One-time upgrades for settings files written by older versions.
    function migrate() {
        const v = adapter.configVersion || 1;
        if (v >= currentVersion)
            return;
        if (v < 2) {
            // 0.3: quick-settings button next to power
            const b = adapter.bar;
            const used = (b.left || []).concat(b.center || [], b.right || []);
            if (!used.includes("quicksettings")) {
                const r = (b.right || []).slice();
                const i = r.indexOf("power");
                r.splice(i >= 0 ? i : r.length, 0, "quicksettings");
                b.right = r;
            }
        }
        if (v < 3) {
            // 0.17: Google Sans replaces the old default fonts (a font you picked stays)
            const a = adapter.appearance;
            if (a.fontFamily === "Inter")
                a.fontFamily = "Google Sans Flex";
            if (a.monoFamily === "JetBrains Mono")
                a.monoFamily = "Google Sans Code";
        }
        if (v < 4) {
            // 0.20.3: the microphone widget (shows only while recording or muted), after the volume
            const b = adapter.bar;
            const used = (b.left || []).concat(b.center || [], b.right || []);
            if (!used.includes("mic")) {
                for (const side of ["right", "center", "left"]) {
                    const l = (b[side] || []).slice();
                    const i = l.indexOf("audio");
                    if (i >= 0) {
                        l.splice(i + 1, 0, "mic");
                        b[side] = l;
                        break;
                    }
                }
            }
        }
        if (v < 5) {
            // 0.21.1: the privacy indicator (camera, screen sharing), at the start of the
            // section with the system icons; it only shows while something is in use
            const b = adapter.bar;
            const used = (b.left || []).concat(b.center || [], b.right || []);
            if (!used.includes("privacy")) {
                const side = ["right", "center", "left"].find(k => (b[k] || []).some(x => ["tray", "audio", "network", "mic"].includes(x))) ?? "right";
                b[side] = ["privacy"].concat(b[side] || []);
            }
        }
        if (v < 6) {
            // 0.21.2: the recording indicator (only while recording), next to the privacy one
            const b = adapter.bar;
            const used = (b.left || []).concat(b.center || [], b.right || []);
            if (!used.includes("recording")) {
                const side = ["right", "center", "left"].find(k => (b[k] || []).includes("privacy")) ?? "right";
                const l = (b[side] || []).slice();
                const i = l.indexOf("privacy");
                l.splice(Math.max(0, i), 0, "recording");
                b[side] = l;
            }
        }
        if (v < 7) {
            // 0.23.1: package updates (only shows when there are some), before the tray
            const b = adapter.bar;
            const used = (b.left || []).concat(b.center || [], b.right || []);
            if (!used.includes("updates")) {
                const side = ["right", "center", "left"].find(k => (b[k] || []).includes("tray")) ?? "right";
                const l = (b[side] || []).slice();
                const i = l.indexOf("tray");
                l.splice(Math.max(0, i), 0, "updates");
                b[side] = l;
            }
        }
        // Versions 8 and 9 only changed layout defaults. Keep existing choices.
        if (v < 10) {
            // 0.51.1: the shell's icons follow the icon theme apps use (picking a pack in App
            // Theming or Get themes shows everywhere); "flamenco" was the old default
            if ((adapter.appearance.uiIcons || "flamenco") === "flamenco")
                adapter.appearance.uiIcons = "apps";
        }
        if (v < 13) {
            // Flamenco Launcher is the only launcher and opens as a grid.
            adapter.launcher.view = "grid";
        }
        if (v < 14) {
            // Use Adwaita icons in apps by default; users can still choose
            // "Leave unchanged" from App Theming.
            if (!adapter.apps.iconTheme)
                adapter.apps.iconTheme = "Adwaita";
        }
        if (v < 15) {
            if (adapter.workspaces.modScrollSwitch === undefined)
                adapter.workspaces.modScrollSwitch = true;
            if (adapter.workspaces.modScrollInvert === undefined)
                adapter.workspaces.modScrollInvert = false;
        }
        if (v < 16) {
            // The Flamenco overview was removed; retain tap-Super-to-launcher behaviour.
            adapter.launcher.superKeyAction = adapter.overview?.superKeyAction === "off" ? "off" : "launcher";
            adapter.launcher.superHold = adapter.overview?.superHold || 0.6;
        }
        if (v < 17) {
            const a = adapter.appearance;
            if (a.layoutPreset === "flamenco") {
                a.layoutPreset = "";
                adapter.bar.style = "attached";
                adapter.bar.length = "full";
                adapter.bar.margin = 0;
                adapter.bar.radius = 0;
                adapter.control.style = "grid";
                adapter.appearance.blendPanels = true;
            } else if (a.layoutPreset === "mac") {
                // The Dock & Menu bar preset was retired; leave its current settings as-is.
                a.layoutPreset = "";
            }
        }
        if (v < 19 && adapter.lock.backend === "sddm")
            adapter.lock.backend = "flamenco";
        if (v < 20)
            adapter.appearance.finish = "flat";
        if (v < 21 && Quickshell.env("HYPRLAND_INSTANCE_SIGNATURE")) {
            adapter.windows.focusFollowsMouse = true;
            adapter.windows.imported = false;
        }
        if (v < 22 && adapter.appearance.layoutPreset === "flamenco") {
            // Upgrade the previous centered layout without moving custom edge placements.
            const l = adapter.launcher;
            const defaults = LayoutDefaults.defaults.launcher;
            if (l.placement === "center") {
                l.placement = defaults.placement;
                l.view = defaults.view;
                if (l.width === 600 || l.width === 680) l.width = defaults.width;
                if (l.maxResults === 8) l.maxResults = defaults.maxResults;
            }
        }
        // Islands used to inherit the attached bar's square corners.
        if (v < 24 && adapter.bar.style === "islands" && adapter.bar.radius !== 0)
            adapter.bar.islandRadius = adapter.bar.radius;
        // Enable live Alt+Tab on existing installations once. Later opt-outs stick.
        if (v < 25)
            adapter.switcher.previews = true;
        if (v < 26 && adapter.appearance.layoutPreset === "classic")
            adapter.launcher.startMenu = true;
        if (v < 29) {
            // Flamenco 2.0 is the only layout now. The notch layout was called Modern - Full
            // before 27, and Modern in 27's test builds; before 27, "flamenco" meant 2.0.
            // Last, as the upgrades above go by the old ids.
            const a = adapter.appearance;
            if (v < 27 ? a.layoutPreset === "modern-full" : ["flamenco", "modern"].includes(a.layoutPreset))
                LayoutDefaults.leaveNotch(adapter);
            a.layoutPreset = "";
        }
        if (v < 30) {
            // A plain fade replaces the welcome and goodbye screens, unless they were set up by hand.
            const s = adapter.session;
            if (s.intro === "bloom" && s.outro === "curtain" && s.welcome && s.goodbye && s.slideIn
                    && s.greeting && s.duration === 1400 && s.slideDuration === 900 && s.slideStagger === 180) {
                s.intro = "fade";
                s.outro = "fade";
                s.welcome = false;
                s.goodbye = false;
                s.slideIn = false;
            }
        }
        // The default bar's widgets changed. A bar whose widgets were changed by hand stays.
        if (v < 32)
            LayoutDefaults.refreshWidgets(adapter.bar);
        if (v < 33 && adapter.wallpaper.picker === "stacked")
            adapter.wallpaper.picker = "cards";
        if (v < 34 && !switcherLayouts.includes(adapter.switcher.layout))
            adapter.switcher.layout = "cards";
        // The old dark preset stored its own accent as an explicit override.
        if (v < 35 && adapter.appearance.palette === "noir" && adapter.appearance.mode === "dark"
                && adapter.appearance.accentOverride.toLowerCase() === "#897bff")
            adapter.appearance.accentOverride = "";
        // Move the previous Flamenco defaults once. Other schemes and custom packs stay put.
        if (v < 36 && adapter.apps.scheme === "flamenco" && adapter.apps.iconTheme === "Adwaita") {
            adapter.apps.iconTheme = root.materialIconTheme;
            if (adapter.appearance.uiIcons === "apps")
                adapter.appearance.uiIcons = "flamenco";
        }
        adapter.configVersion = currentVersion;
    }

    // Helpers for list-valued settings (JsonAdapter needs reassignment to notice changes).
    function listAdd(obj, key, value) {
        const l = (obj[key] || []).slice();
        if (!l.includes(value))
            l.push(value);
        obj[key] = l;
    }

    function listRemove(obj, key, value) {
        obj[key] = (obj[key] || []).filter(v => v !== value);
    }

    function listMove(obj, key, from, to) {
        const l = (obj[key] || []).slice();
        if (to < 0 || to >= l.length)
            return;
        const [item] = l.splice(from, 1);
        l.splice(to, 0, item);
        obj[key] = l;
    }
}
