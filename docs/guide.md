<a id="top"></a>

# Flamenco Shell guide

[README](../README.md) · [Installation](#getting-started) · [Shortcuts and panels](#using-the-shell) · [System settings](#system-settings) · [Input and displays](#input-and-displays) · [Desktop and apps](#desktop-and-apps) · [Themes](#wallpapers-and-themes) · [Troubleshooting](#troubleshooting) · [Reference](#reference) · [Feature list](#features)

<a id="getting-started"></a>

## Getting started

### 1. Install dependencies

**Required:** `quickshell` (developed against 0.3.2 with Qt 6.12; 0.3 or newer is needed: Fedora 45's own 0.2.1 snapshot crashes loading the settings), a compositor ([Umbriel](#umbriel-sway-mango) is recommended; `niri`, `Hyprland`, Sway, Scroll, Mango and labwc also work), `python3`. The *Material Symbols Rounded* icon font (Apache-2.0) and the default fonts, *Google Sans Flex* and *Google Sans Code* (OFL-1.1), are bundled in `shell/assets/fonts/`, so you don't need to install them. The Arch package also installs the Google Sans fonts into `/usr/share/fonts`, so GTK apps, Flatpaks and the login screen can use them too.

**Optional** (each enables one feature):

| Package | Enables |
|---|---|
| `networkmanager` | network status and Wi-Fi control |
| `brightnessctl` | screen and keyboard brightness sliders and OSD |
| `matugen` | the "From wallpaper" palette |
| `cliphist` + `wl-clipboard` | clipboard history in the launcher, copying calculator results |
| `gammastep` | night light |
| `mako` | optional notification daemon, themed by Flamenco from Settings |
| `qt5ct`, `qt6ct` | optional palette and stylesheet integration for the corresponding Qt version |
| `adw-gtk-theme` | GTK 3 apps that look like libadwaita apps |
| `qt6-imageformats` | `.webp` wallpapers |
| `qt6-multimedia`, `qt6-multimedia-ffmpeg`, `ffmpeg` | live (video) wallpapers: playing them, and their stills for thumbnails and colors |
| `tuned` (optionally with `tuned-ppd`) or `power-profiles-daemon` | power profiles. Keep your existing provider. |
| `upower`, `bluez`, `bluez-utils` | battery and Bluetooth |
| `python-gobject` + `xdg-desktop-portal-gtk` (or `-gnome` / `-kde`) | the **Browse** folder picker (falls back to kdialog, zenity or yad) |
| `fprintd` | fingerprints: enrolling, and unlocking the lock screen |

On Arch:

```sh
paru -S quickshell umbriel xdg-desktop-portal-umbriel python-pillow \
        networkmanager brightnessctl matugen-bin cliphist wl-clipboard gammastep \
        adw-gtk-theme qt6-imageformats
```

### 2. Install Flamenco

Pick one:

```sh
# Arch package (built from this checkout)
cd packaging/arch && makepkg -si

# Fedora package (built from this checkout; uses podman if rpmbuild isn't installed)
packaging/fedora/build-local.sh
sudo dnf copr enable errornointernet/quickshell    # Quickshell 0.3; Fedora's own is too old
sudo dnf install ./dist/flamenco-shell-*.noarch.rpm

# or install to ~/.local without a package
make install            # → ~/.local/share/flamenco-shell + ~/.local/bin/flamenco

# or run straight from this checkout while developing (edits hot-reload)
make dev
```

Then check that everything is found:

```sh
flamenco doctor
```

<a id="umbriel-sway-mango"></a>

### 3. Configure your compositor

**Umbriel is Flamenco's primary compositor.** Using something else? Sway, Scroll, Mango and labwc are set up the same way, below. For the others, skip to [niri](#niri), [Biri](#biri) or [Hyprland](#hyprland).

> [!WARNING]
> Sway, Scroll, Mango and labwc support was written against their source code and tested with stand-in sockets (Sway and labwc also in headless sessions), not in everyday use. Keep another session to log in to. Umbriel support is newer than niri's and targets Umbriel 1.1.

```sh
flamenco umbriel-config --print     # or sway-config, scroll-config, mango-config, labwc-config: show it without writing
flamenco umbriel-config             # write it; your old config is kept as a .bak file
```

Then log out and start that compositor. The keys match the niri ones wherever the compositor has the same action. Run the command from inside niri or Hyprland to carry over your current display layout.

Each compositor gets two files. The first is yours. The second is rewritten whenever you change a setting, so don't edit it:

| | Your config | Written by Flamenco Settings |
|---|---|---|
| Umbriel | `~/.config/umbriel/config.toml` | `flamenco.toml` |
| Sway | `~/.config/sway/config` | `flamenco.conf` |
| Scroll | `~/.config/scroll/config` | `flamenco.conf` |
| Mango | `~/.config/mango/config.conf` | `flamenco.conf` |
| labwc | `~/.config/labwc/rc.xml` | the marked lines inside `rc.xml` |

To keep a config you already have, add the line that loads Flamenco's file, then run the command. It leaves a config that already has the line alone:

- **Umbriel:** `[include]` with `files = ["flamenco.toml"]`. Settings in your own file win.
- **Sway and Scroll:** `include flamenco.conf`. The later line wins, and a key bound twice makes them show a warning.
- **Mango:** `source=./flamenco.conf`
- **labwc** can't include a file, so Flamenco keeps its settings between two lines of `rc.xml`. Put them just before `</labwc_config>`:
  ```xml
  <!-- flamenco.xml begin: managed by Flamenco Settings, regenerated on change -->
  <!-- flamenco.xml end -->
  ```
  Marked lines are also added to `autostart` and `themerc-override`, below what you have there, and `environment.d/flamenco.env` is Flamenco's.

If the compositor's own config check rejects a change, nothing is written.

**What works on each:**

| | Umbriel | Sway | Scroll | Mango | labwc |
|---|---|---|---|---|---|
| Workspaces, windows, layout indicator, app switcher | yes | yes | yes | yes, 9 per screen | yes, without the layout indicator |
| Keyboard, pointer, cursor, gaps, borders, window rules | yes | yes | yes | yes | yes; window rules set size, screen, workspace, maximized and fullscreen |
| Displays | yes, with HDR and ICC profiles | yes | yes | yes, needs `wlr-randr` | yes, needs `wlr-randr` |
| Overview | yes | no | yes | yes | no |
| Overview hot corners | its own | no | drawn by Flamenco | drawn by Flamenco | no |
| Rounded corners, shadows, blur behind the shell | yes | no | corners and shadows | yes | corners and shadows |
| Column width and centering | yes | no | width; always or never centered | yes | no columns |
| Hiding a window from screen sharing (window rules) | yes | no | no | yes | no |
| Virtual displays | yes | no | no | no | no |
| Screen sharing | `xdg-desktop-portal-umbriel` | `xdg-desktop-portal-wlr` | `xdg-desktop-portal-wlr` | `xdg-desktop-portal-wlr` | `xdg-desktop-portal-wlr` |

- **Screenshots** use `grim` and `slurp`, and the color picker uses `hyprpicker`.
- **Remote Play for all apps**, gradients on borders and choosing a display for new apps need niri.
- **Tapping Super** to open the launcher is built in on Umbriel. The others need the `input` group (`flamenco doctor` shows how).
- **Umbriel's own key bindings** stay active on keys Flamenco doesn't use. **Disable key** in Settings → Keyboard turns one off. Flamenco turns off `Mod+Escape`, which quits the session, when you don't assign it.
- **Keyboard layouts on Mango:** Mango only reports the layout in use, so the others are listed by code.
- **Scroll** used to be treated as Sway. Run `flamenco scroll-config` to give it a config of its own, with column actions and the overview.
- **labwc** has no interface of its own for other programs, so Flamenco uses Wayland protocols (labwc 0.20 is what it was tested with):
  - Moving, resizing and tiling windows work from key bindings, not from the shell's window menu.
  - labwc doesn't say which workspace a window is on. Flamenco works it out from where the window opened and was last focused. After a shell restart, windows on other workspaces show on the current one until you focus them.
  - Its workspaces cover all screens. There are nine, and named ones come first. Changing their number or names takes a new login.
  - Keyboard layouts switch with an XKB option such as `grp:alt_shift_toggle`; the bar can't show the one in use. Screenshots of a single window aren't available.
  - Hiding an idle pointer needs a labwc newer than 0.20.

<a id="biri"></a>

### Biri

With [Biri](https://github.com/barrulus/biri) installed, choose **Flamenco (Biri)** in Flamenco Greeter. The ordinary niri entry keeps its existing configuration. Other login managers can run `flamenco biri session` as the session command. Starting another session from a desktop terminal is unnecessary.

On first login Flamenco creates `$XDG_CONFIG_HOME/biri/config.kdl` (normally `~/.config/biri/config.kdl`) from its own template and saved shortcuts. You can prepare it early with `flamenco biri init`. Existing files are never overwritten by initialization. The profile starts with the carousel and a hidden **Scratch** workspace. Set up displays and input separately if you customized those in niri. Keep manual edits outside the marked sections and leave the profile environment marker in place.

Open **Settings → Biri** or run `flamenco settings biri`.

- **Overview** controls the carousel, animation, zoom stops and optional Mod + Alt + wheel bindings.
- **Scratchpads** lists windows and toggles named workspaces. Mod + Alt + S toggles the first one. Use a window’s **Move to workspace** menu to send it to a scratchpad. Empty it before deleting it.
- **Effects** provides screen filters, an accent pulse and rainbow rings. Full-screen effects increase GPU use and are off initially. Preview tiles illustrate each effect. Use the sparkle button in Control Center to pause effects.
- **Apps** assigns effects, floating above fullscreen and startup scratchpads by exact app ID. Right-click a floating window in the bar or dock to keep it on all workspaces.
- **Devices** controls output scrolling, compositor isolation and named keyboard layouts. Automatic scrolling follows logical screen orientation. Isolation leaves shell notifications and panels visible.

On HDR-capable Biri builds, **Devices → Color profiles** shows **HDR10 (PQ)** for supported monitors. Choose **Auto** to switch for fullscreen HDR content or **Always on** for a mixed SDR and HDR desktop. Use **SDR brightness in HDR** to adjust desktop white from 80 to 400 nits. Start with **203 nits**. Restart Biri after enabling HDR for the first time so applications can discover color management. Choose **Off** to remove the profile’s HDR setting.

`flamenco biri status` checks the running compositor. Builds lacking the floating-window visibility action omit that control. Outside the dedicated profile only runtime actions are offered. Biri preferences stay in its own KDL file. General Flamenco preferences such as the wallpaper remain shared.

<a id="niri"></a>

### Configure niri

Preview the configuration first.

```sh
flamenco niri-config --print
```

To install it, run the following command.

```sh
flamenco niri-config
```

This **replaces `~/.config/niri/config.kdl` with a complete config for Flamenco**:
- **Kept from your old config:** your `input` block (keyboard layout, touchpad), your display (`output`) blocks and your cursor.
- **Added:** everything else. That's Flamenco starting with niri, the full set of standard niri keybindings plus the Flamenco ones, the Qt theming environment, rounded windows, and the wallpaper behind the overview.
- **Backup:** your previous config is saved next to it as `config.kdl.bak-<date>`.
- **Validation:** the new config is checked with `niri validate` first. If niri rejects it, nothing is changed.

> [!WARNING]
> The new config never starts another shell. If you had `dms`, `waybar`, `swaybg` or similar starting before, they're gone; two shells would fight over notifications, the bar area and the wallpaper. Use `flamenco niri-config --print` to see the config without writing it.

The config keeps working even if the shell fails to start:
- `Mod+T` opens a terminal
- the volume, brightness, keyboard backlight and media keys fall back to `wpctl`, `brightnessctl` and `playerctl`
- `Mod+Shift+E` or `Ctrl+Alt+Delete` quits niri

Log out and choose **niri** at the login screen. To start or restart the shell by hand:

```sh
flamenco run --fg       # foreground, prints errors; Ctrl+C to stop
flamenco run            # background, logs to ~/.cache/flamenco/shell.log
flamenco restart        # after an upgrade
flamenco logs           # show the background log (-f to follow)
```

### 4. First-run setup

The first time the shell starts, the **Flamenco Setup** window opens just after the login animation. Its steps:
- **Welcome**
- **Displays**
- **Look & colors** (palette, mode, fonts)
- **Icons & cursors**
- **Wallpaper**
- **Sound**
- **Bluetooth** (turn it on; it searches while its page is open; pair nearby devices, with the passkey or PIN they ask for, connect, disconnect and forget them), in quick settings and **Settings → Bluetooth**
- **Screen sharing & files**
- **Keyring**
- **All set:** "Welcome to Flamenco", with your shortcuts shown as keycaps, and **Start using Flamenco** plays the login animation.

Each step is the real Settings page, so changes apply immediately. Move between steps with Back/Next or the step list, use **Skip for now** to leave, and drag the step list's background to move the window. To run it again: **Settings → About → Open setup**, or `flamenco setup`.

<a id="hyprland"></a>

### Configure Hyprland

Flamenco also runs on Hyprland, with either config format:

```sh
flamenco hyprland-config            # picks the format you use (see below); old config backed up
flamenco hyprland-config --lua      # force hyprland.lua (newer Hyprland, `hl.*` API)
flamenco hyprland-config --conf     # force hyprland.conf (classic hyprlang)
flamenco hyprland-config --print    # show it without writing
```

**Which format:** it writes **`hyprland.lua`** when you already have one, or when there's no Hyprland config yet, since that's what newer Hyprland uses. It writes `hyprland.conf` only if that's your only config.

**Both formats include:**
- Flamenco starting with Hyprland, and Qt theming
- decoration and animations
- window and workspace keys, and media keys with fallbacks
- floating rules for the Flamenco windows

The parts Flamenco Settings manages live in separate files:

| | Lua config | Classic config |
|---|---|---|
| Shortcuts | `hypr/flamenco/binds.lua` | `hypr/flamenco-binds.conf` |
| Keyboard | `hypr/flamenco/input.lua` | `hypr/flamenco-input.conf` |
| Cursor | `hypr/flamenco/cursor.lua` | `hypr/flamenco-cursor.conf` |
| Displays | `hypr/flamenco/monitors.lua` | `hypr/flamenco-monitors.conf` |

**In the Lua config:**
- **Safe includes:** Flamenco's files are loaded with `pcall`, so an error in one is logged and the rest of your config still loads.
- **Taking over keys:** the default bindings go through a helper that skips any key a Flamenco shortcut has claimed. That's how Ctrl+Q-instead-of-Super+Q and *Disable key* work without an `unbind`.
- **Runtime actions** (workspace clicks, log out, screen off) use `flamenco hypr-dispatch`. It tries the Lua dispatchers (`hl.dsp.*`) first, then the classic ones.
- **Unverified Lua forms:** a few are best guesses: focusing a specific window and monitor rotation/disable. If one is wrong, it's logged and nothing else breaks.

**What works on Hyprland:**
- **The bar:** workspaces, the window title and the keyboard layout come from Hyprland's event socket and `hyprctl`.
- **Settings → Keyboard:** Flamenco functions, app shortcuts and commands use the same actions as on niri. App shortcuts run `flamenco launch <desktop-id>`; niri-specific actions work only when they have a Hyprland equivalent.
- **Settings → Displays and the cursor theme** write their files and reload Hyprland.
- **Screen sharing** uses `hyprland-portals.conf`.
- **`flamenco doctor`** shows Hyprland checks.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="using-the-shell"></a>

## Using the shell

### Keybindings

Change the Flamenco shortcuts in **Settings → Keyboard** (see [Keyboard & shortcuts](#keyboard--shortcuts)); niri's own bindings live in `~/.config/niri/config.kdl`. `Mod+Shift+/` shows every binding.

| Key | Action |
|---|---|
| `Mod+Space` | App launcher |
| `Mod+A` | Control center |
| `Mod+N` | Notification center |
| `Mod+W` | Wallpaper picker |
| `Mod+Comma` | Settings |
| `Mod+Escape` | Power menu |
| `Mod+L` or `Super+Alt+L` | Lock screen |
| `Mod+T` / `Mod+Return` | Terminal |
| `Mod+O` | niri overview |
| `Alt+Tab` / `Alt+Shift+Tab` | App switcher |
| `Meta+Ctrl+V` | Clipboard history |
| `Super` (tap) | App launcher by default; choose the overview or turn it off in **Settings → Overview** |
| `Mod+Q` | Close window |
| `Mod+Shift+E` | Quit niri |

Every panel closes with `Esc` or a click outside it.

**Flamenco Settings** is also a regular app. Move its window by dragging the title bar, or with Super+drag anywhere. Scroll pages with the wheel or touchpad (scrolling glides, and a fast flick keeps going a little), or grab the scrollbar on the right and drag it; clicking the track jumps there. Find it in the launcher, or any other app launcher, under that name. It starts the shell first if it isn't running.

### Bar

| Widget | Click | Other |
|---|---|---|
| Start button (apps icon, distro logo, flame or your own) | open the simple application menu, launcher, or overview | right-click opens the launcher from the simple menu; otherwise the other one |
| Workspaces | go to that workspace | scroll to switch workspaces |
| Active window | window menu: move to another workspace or monitor, float/tile, fullscreen, maximize or center the column, new window, pin to dock, switch to another open window, close, force quit (click twice) | right-click opens the same menu, middle-click closes the window |
| Taskbar | focus the app; click again to cycle through its windows | right-click opens the window menu (move to a workspace or monitor, float, fullscreen, pin, close all, force quit…), middle-click opens a new window |
| Microphone | mute or unmute the mic. It appears while an app is recording (with a pulsing red dot) or while the mic is muted (crossed out, in red) | right-click opens the microphone page in quick settings; middle-click also mutes; scroll changes the mic volume |
| Privacy | appears while the camera or screen sharing is in use (and the mic, if the Microphone widget isn't in the bar): a green camera, a red screen-share icon. Click to see which apps, and to mute the mic | camera use is read from which of your programs have `/dev/video*` open; screen sharing from the screencast stream in PipeWire |
| Package updates | appears when updates are waiting, with the count (Settings → Bar → Package updates turns the checks off, or just hides it). Click for the list (repo, AUR, Flatpak) and **Update now**, which runs `paru -Syu` / `yay -Syu` / `sudo pacman -Syu` in a terminal | checks every hour (Settings file: `updates.interval`); needs `pacman-contrib` |
| Notepad | opens the notepad | |
| Audio visualizer | little bars that move with what's playing | needs `cava`; only runs while something plays |
| Clock | the calendar with your notifications | right-click opens quick settings |
| Media and live activities | Click the hostname or current activity to open the feed | Middle-click to pause or resume the timer or music. Right-click a playing track to skip it. |
| System tray | activate the app | right-click app menu, middle-click secondary action, scroll is passed to the app, hover for tooltip |
| CPU / RAM | performance popout | middle-click opens `btop` |
| Keyboard layout | next layout | only shown with more than one layout |
| Network | control center, Wi-Fi page | |
| Bluetooth | control center, devices page | |
| Battery | control center | |
| Volume | volume popout: slider, output devices, per-app volume, microphone | scroll to change volume, middle-click to mute |
| Brightness | control center | scroll to change brightness |
| Notifications (bell) | notification center | right-click toggles Do Not Disturb |
| Weather | calendar and weather | |
| Quick settings (menu icon) | control center | |
| Power | power menu | |

**Different widgets on each screen:** in **Settings → Bar → Layout for**, pick a screen and press **Give it its own**. It starts as a copy of the shared layout, and its sections are then edited separately. **Use the shared one** switches it back. Screens without their own layout keep using the shared one.

**Fits any screen.** Each screen's bar measures itself. On narrow or heavily scaled screens, a rotated monitor for example, it compacts step by step until everything fits:
1. Text labels go: the window title and media become icons, the clock drops its date, the stats show CPU only, and the tray shows up to 3 icons.
2. Low-priority widgets hide: window title, stats and weather. Workspaces become dots, and the tray shows 1 icon.
3. Minimal: media and Bluetooth hide, and the tray collapses to its overflow arrow.

The center section stays centered when there's room and otherwise slides so it never overlaps its neighbours. The bar recomputes whenever the screen, scale or widget layout changes. Popouts never grow taller than the screen; their content scrolls instead.

Rearrange, add or remove widgets in **Settings → Bar**. The same page sets the bar's position, style and thickness, the workspace indicator style, and the tray options. Widgets with nothing to show, like battery on a desktop, hide themselves and leave no gap.

### Overview

Turn it on in **Settings → Overview**. Then the start button opens it. To use Super by itself for the overview, choose that action in **Settings → Keyboard → Super key** or **Settings → Overview → Super key**; by default, tapping Super opens the app launcher. Super with another key still works as a shortcut. Type to search apps; with nothing typed you see this screen's workspaces along the top and the windows of the one showing. Click a window to go to it, middle-click or × to close it, or drag it onto a workspace to move it there. The dash at the bottom has your dock's pinned apps and the running ones (shown when the dock is off, or always). Escape closes it.

Flamenco uses a native release binding when Niri accepts it. Tapping Meta (Super) alone toggles the selected panel. Select **Off** to disable it. On older versions including Niri 26.04, the fallback (`flamenco super-watch`) needs keyboard access and supports a configurable tap duration. Joining the input group lets any program you run read the keyboard. Super+Space works without this permission.

**Settings → Bar → Start button** sets the start button's icon (apps, your distro's logo, the Flamenco flame, or any Material Symbols icon or picture), an optional label such as "Start", and what it opens. Choose **Simple application menu** for a compact Windows 2000/XP-inspired app finder with categories, alphabetical app lists, search across all programs, and Settings and Power shortcuts. This works with any layout and independently of the launcher backend. **Classic** enables it by default, with Start and labeled running apps on the left and notification icons and the clock on the right. Reapply Classic to update an existing layout.

### Launcher

Use the tabs or press **Tab** and **Shift+Tab** in the search field. **All** keeps the usual launcher shortcuts. **Apps** limits results to applications. **Files** searches your home folder without a prefix.

With the search field empty, use the header to filter by category or pinned apps, change the sort order, or switch between list and grid. **Default** puts pins first within the app list. You can also choose **Name A–Z**, **Name Z–A** or **Most used**.

In the **All** category, drag an app over another app in the grid or list. Wait for **Create folder**, then release. Type a name or dismiss the rename dialog to keep the default. Drop more apps onto the folder to add them. Open a folder with a click or Enter and press Escape to go back. Right-click a folder to rename it or ungroup its apps. Select an app and press **F2** to move it to an existing folder or remove it. Removing the last app clears the folder. Search still finds grouped apps.

Start typing to search apps. **Settings → Launcher** sets where it opens: center, top, bottom, any corner, or next to the bar. It also sets the launcher's width. Results are ranked by match quality and how often you launch each app.

| Prefix | Mode |
|---|---|
| *(none)* | apps |
| `=` | calculator, e.g. `= 2^10 / 3`; `Enter` copies the result |
| `>` | run a shell command; the second result runs it in your terminal |
| `;` | search clipboard history; `Enter` copies the entry back |
| `:` | emoji: type a name, `Enter` copies it (recently used first) |
| `#` | colors: **Pick a color on screen** (niri's color picker, or `hyprpicker` on Hyprland) copies its hex; `#` and a hex code shows it with its RGB and HSL to copy |

Move with `↑`/`↓` (or `Ctrl+N`/`Ctrl+P`), launch with `Enter`, close with `Esc`.

**Right-click an app** (or press the Menu key) to open it, run one of its own actions such as a new private window, pin it to the launcher or the dock, move it to a folder, or edit its launcher.

### Live activities

Click the hostname in the bar or run `flamenco activities`. The feed shows the current track, apps playing audio, screen recording, microphone, camera and screen sharing. For a call, you can mute the app’s sound and the system microphone separately. Click the cover art for the full media player.

Choose **Timer or stopwatch**. Add an optional label and enter minutes or `mm:ss` for a countdown. The bar shows the time in place of the hostname. Click the pause button there or open the feed to add a minute, cancel or reset. When time runs out, click **Done** to dismiss the timer or **+1 min** to resume it. One timer or stopwatch can run at a time.

When several activities overlap, the bar shows the clock first, then recording, then music. The number beside it counts the other activities. The hostname returns when the feed is idle. To add this widget to a custom bar, choose **Media and live activities** in **Settings → Bar**.

### Switcher layouts

Under **Settings → App switcher → Layout**, choose **CardPaper**, **Cards**, **Compact**, or **List**. All four outline the selected window in your accent color. Cards is the default and replaces retired layouts on upgrade. Hold Alt and press Tab to browse windows, then release Alt to focus one.

CardPaper and Cards show live previews by default. Turn them off under **Settings → App switcher → Window previews**. On Niri, the preview helper uses Python Pillow and keeps frames in memory only while the switcher is open. On Niri 25.11 and newer, Meta+Tab uses the system accent for the selection and the error color for urgent windows.

Under **Settings → Wallpaper → Switcher → Style**, choose **Grid**, **Carousel**, **Cards**, or **CardPaper**. Cards keeps the overlapping wide previews previously called Stacked. In all four styles, click a thumbnail to apply the wallpaper and close the switcher. In Cards and CardPaper, use the arrows to browse and press **Space** to apply a wallpaper and keep browsing. In CardPaper, **Enter** applies the centered wallpaper and closes the switcher. Press **Esc** to close without applying another wallpaper.

### Control center

- **Sliders:** volume, microphone, brightness, and keyboard backlight when the keyboard has one. Click a slider's icon to mute (or switch the keyboard backlight off); click `›` to choose the output or input device.
- **Tiles:** click to toggle. Wi-Fi and Bluetooth have a `›` arrow that opens a list of networks or devices. Click a secured network to enter its password.
- **VPN tile:** connects your VPN, or disconnects it if it's already on. Its `›` arrow lists all your VPNs with on/off switches.
- **Power tile:** click to cycle power profiles. Its `›` arrow opens a page with Power saver, Balanced and Performance, plus battery details.
- **Header:** your name and uptime on the left; settings, lock and power buttons in the top-right corner.
- **Airplane mode tile:** turns Wi-Fi, mobile data and Bluetooth off, and back to how they were. It's there by default on laptops; add it elsewhere in Settings → Quick settings.
- **Media card:** appears while something is playing. Drag the seek bar to move through the track (a bubble shows where you'll land), or click it to jump. Use the swap button to switch between players.

- **Background apps** at the bottom lists recognized desktop apps and Flatpaks without an open window. The × stops that process or Flatpak instance. Unsaved work may be lost.

**Customizing it:** in **Settings → Quick settings**:
- **Where it opens:** next to its bar button (the default), or always left, center or right.
- **Size:** its width, and how many tile columns there are.
- **Sections:** show or hide the user card, the sliders, the tiles and the media card.
- **Tiles:** which ones appear, in what order. **Reset** brings back the defaults.

### Volume

Click the volume icon in the bar for the volume popout:
- **Volume:** the volume slider; click its icon to mute.
- **Output:** your output devices; click one to switch to it.
- **Apps:** a volume slider and mute button for each app that's currently playing.
- **Microphone:** level and input device.
- **Sound settings:** a link to that page.

`flamenco ipc volume panel` opens it from a keybinding.

### Dashboard

Click the bar clock for the calendar with your notifications beside it; right-click it for **Quick settings**, which also have their own button. The music icon beside the time opens Media. Use the back arrow to return to the controls or **Ctrl+Tab** to cycle through pages. **Meta+W** opens the wallpaper picker.

| Page | What you can do |
|---|---|
| **System** | Inspect CPU, memory, temperature, storage, network and process history. |
| **Weather** | View current conditions and hourly and daily forecasts. |
| **Wellbeing** | Review screen time and set daily app limits. If tracking is off, the shortcut opens its settings. |
| **Media** | The top bar and expanded player show a live Cava spectrum. Open Media to follow synced lyrics or click a line to seek when supported. The lyrics button hides or shows the lines. Lyrics lookup sends the artist, title and duration to LRCLIB. |

**Calendar events:** add calendars in **Settings → Clock & Weather → Calendars**. Any of these work:
- **An ICS link:** Google's *Secret address in iCal format* or Outlook's *Publish calendar → ICS*. Links are re-read every 15 minutes.
- **An `.ics` file.**
- **A folder of `.ics` files:** a vdir from `vdirsyncer`, which is how CalDAV calendars (Nextcloud, iCloud, Fastmail…) get to your computer, and what khal reads. Folders are read each time.

Repeating events, time zones, all-day events, cancelled events and single edited occurrences are handled. `flamenco calendar events` prints them as JSON.

In **Settings → Clock & Weather** you can choose
- the weather location and units
- forecast length
- which weather details appear

### Performance

Click the CPU/RAM widget for the performance popout:
- **CPU:** usage with a one-minute history graph, load average, cores and frequency
- **Temperatures:** the hardware sensors, colored by how hot it is
- **Memory:** RAM and swap
- **Disks:** usage for each mounted disk
- **Network:** download and upload speed with a graph

The **Processes** tab lists what's running: search it, sort by CPU, memory or name, and end or force quit a process.

The **btop** button opens a full monitor in your terminal. Disks and processes are only read while the popout is open, and temperatures while something shows them.

### Notifications

Popups appear in the corner chosen in **Settings → Notifications**.
- Hovering a popup pauses its timer.
- Drag a popup sideways to dismiss it.
- Action buttons appear when the app provides them.

Past notifications stay in the notification center (`Mod+N`). It also has buttons to toggle Do Not Disturb and to clear everything. With DND on, only critical notifications pop up.

**Do Not Disturb** can also end by itself: its `›` arrow in quick settings turns it on for 30 minutes, 1 hour, 3 hours or until tomorrow. **Settings → Notifications** has a daily schedule. `flamenco ipc notifs dndFor 60` does it from a keybinding (minutes).

When a chat app supports replies, its popup has a **Reply** button: type the answer and press Enter.

### Lock screen and power menu

- **Lock** (`Mod+L` or `Super+Alt+L`, or automatically after the idle time in **Settings → Power → Sleep**): type your password and press `Enter`. `Esc` clears what you typed. Select **Command** in Lock & Login to use another locker.
- **Power menu** (`Mod+Escape`): choose with the arrow keys or `h`/`l` and press `Enter`.
  - **Lock and Suspend** act immediately. Suspend locks the screen first.
  - **Log out, Restart and Shut down** must be **held for 0.5 seconds** by default (mouse button, or `Enter`/`Space`). The button fills up during the hold, and the action runs when it's full. Let go early to cancel.
  - **Changing the hold time:** set each one from 0 to 10 seconds in **Settings → Power → Power menu**. At 0 s the action runs on a click; **All instant** sets all three at once.

> [!NOTE]
> `Mod+L` used to be niri's "focus the column to the right" (and Hyprland's "move focus right"). Flamenco now uses it to lock the screen; `Mod+Right` still moves focus right. To change it back, remove the shortcut in **Settings → Keyboard → Shortcuts**.

### Login & logout animations

**Login:** when niri starts the shell at login, a short intro plays. It covers your screen with your wallpaper, blurred and dimmed, plus the flame badge and "Good evening, *you*" with the date, then opens to reveal the desktop. `flamenco restart` and live config reloads skip it.

**Log out, restart, shut down:** after you hold the button in the power menu, an outro covers the screen ("See you soon…", "Restarting…") before the action runs.

**Settings → Appearance → Login & logout** picks each one separately:

| Preset | |
|---|---|
| Bloom | A soft circle opens from the center (or closes in on it), with an accent ring |
| Curtain | Two panels slide apart or together, with lit edges |
| Blinds | Staggered vertical slats |
| Zoom | The cover zooms and fades |
| Fade | A simple cross-fade |
| None | Off |

The same page has a duration slider, a greeting on/off switch, and **Preview** buttons that play either animation without logging you out (also `flamenco ipc session previewIntro` / `previewOutro`).

<a id="lock-screen"></a>

### Lock screen

**Settings → Lock & Login → Lock screen** picks what locks your session. This applies everywhere: the idle timeout, `Mod+L`, `Super+Alt+L`, `flamenco lock`, and the power menu.

| Option | What it does |
|---|---|
| **Flamenco** | The built-in lock screen (the default) |
| **Command** | Runs another locker instead, e.g. `hyprlock` or `swaylock -f` |

With **Flamenco** selected, drag the clock, sign-in area, status indicators, session buttons or media player in the preview. **Reset layout** restores their positions. The preview always provides a spot for the enabled media player. On the lock screen it appears only with an active player. Each display keeps its desktop wallpaper.

Flamenco preloads each display’s wallpaper and animates the controls into view on the secure lock screen. After authentication, the controls fade out together and the wallpaper fades back to your desktop. Turning off lock animations skips both transitions.

Use **Lock now** to lock the session. Hold the eye to see the password, then release to hide it. Click the arrow or press Enter to submit. **Session** shows the account and display, with user switching where supported.

<a id="fingerprint"></a>

### Fingerprints

With `fprintd` installed and a supported reader, go to **Settings → Lock & Login → Fingerprint**:
- **Add a fingerprint:** pick a finger, click **Add**, then touch the reader until the bar fills. The page tells you when to lift your finger or move it a little.
- **Remove:** each enrolled finger has its own **Remove** button.
- **Unlock the lock screen with a fingerprint:** on by default once a finger is enrolled. The lock screen shows "Or touch the fingerprint reader" under the password field, and both work. This uses a PAM file inside the shell (`shell/assets/pam/fingerprint`), so nothing in `/etc/pam.d` changes. It works with the built-in lock, not with a lock command.
- **At the login screen:** turn on **Fingerprint login** in the Flamenco Greeter group. The check itself runs in greetd's PAM setup, which Flamenco doesn't edit. Settings shows the line to add to `/etc/pam.d/greetd` and copies it for you.

> [!NOTE]
> A fingerprint can't unlock your keyring (gnome-keyring, KWallet), which needs your password. If you log in with a finger, the keyring asks for your password the first time an app needs it. Unlocking the lock screen with a finger doesn't have this problem, because the keyring is already open.

<a id="login-screen"></a>

### Login screen (greetd)

The login screen at boot is separate from the lock screen. Flamenco uses [greetd](https://sr.ht/~kennylevinsen/greetd/) with **[Flamenco Greeter](https://github.com/niruxx/flamenco-greeter)**, a login screen that looks like the shell. Both are set up in **Settings → Lock & Login**.

**Flamenco Greeter section:**
- **Wallpaper:** your desktop wallpaper, another image (with **Browse**) or a plain color. Blur and dim apply to images.
- **Fonts:** the shell's fonts or others, plus a text size. Colors always follow the shell's palette.
- **Sessions:** turn the session picker on or off, pick the default session (or the last one used), and hide sessions you never use.
- **Users:** list users or type a name, remember the last user and session, and show or hide the power buttons.
- **Fingerprint login:** see [Fingerprints](#fingerprint).
- **Apply:** opens a terminal and asks for your password once. The greeter runs as its own user and can't read your home folder, so the settings, wallpaper and your avatar are copied to `/var/cache/flamenco-greeter`. Your clock format and palette go along too.

**greetd section:**
- **Status:** whether greetd is installed and starts at boot, and which login manager starts now.
- **Greeter:** Flamenco Greeter (inside niri or Hyprland), tuigreet or agreety when installed, or any command. Also the greeter user and the virtual terminal.
- **Auto-login:** start a session for a user at boot without the login screen. Logging out still shows the greeter.
- **Apply:** writes `/etc/greetd/config.toml` and keeps the previous version as `config.toml.bak-<date>` (the very first as `config.toml.orig`). Sections it doesn't manage are kept.
- **Enable greetd:** makes greetd the login manager from the next boot, replacing SDDM, GDM, ly or whatever ran before.

> [!WARNING]
> Settings refuses to write a greeter that isn't installed, so greetd can't be left without a login screen. If a greeter still fails at boot, switch to another TTY (`Ctrl+Alt+F2`), log in, and run `sudo cp /etc/greetd/config.toml.orig /etc/greetd/config.toml`. Or go back to your old login manager with `sudo systemctl enable --force sddm` (or gdm, ly…).

What Settings writes for the greeter is described in [docs/greeter.md](greeter.md).

### AI assistant

niri has no AI features of its own; this is Flamenco's. **Settings → AI** connects a language model, and the **Assistant** panel chats with it.

**Turning it on:** enable **Settings → AI → Assistant**. The ✨ button appears on the right unless you already placed it elsewhere. Click it to chat or see which setup step is missing. **Configure provider** opens the Provider tab. You can also open the panel from a shortcut (**Settings → Keyboard**, Flamenco function *AI assistant*), or with `flamenco assistant`.

**Providers:**

| Provider | Needs |
|---|---|
| Anthropic (Claude) | `python-anthropic` (AUR). A key saved here, or `$ANTHROPIC_API_KEY`, or an `ant auth login` profile. Defaults to Claude Opus 5.5 |
| OpenAI, Google Gemini, OpenRouter | an API key |
| LM Studio | its local server running (Developer → Start Server, port 1234) with a model loaded |
| Ollama | `ollama serve` and a pulled model (port 11434) |
| Other | any OpenAI-compatible server address |

**Setting it up:** pick a provider, then:
1. Paste its key, if it needs one.
2. Press refresh to list its models, and pick one (or type a model name).
3. Press **Test**.

**Optional:** under **Behavior**, change the instructions sent before every chat, and for Claude, how hard it thinks.

**Keys:** stored in your keyring through `secret-tool`. Without a keyring, they go in `~/.config/flamenco/ai-keys.json`, readable only by you. They're never written to `settings.json` or passed on a command line.

**Privacy:** what you type goes to the provider you picked; with LM Studio or Ollama, it stays on your computer. Conversations aren't saved.

```sh
flamenco ai providers                 # status of each provider
flamenco ai models lmstudio           # the models a provider offers
flamenco ai test anthropic            # one short test message
flamenco ai ask "what's a good tiling layout for a 4K screen?"
echo "sk-…" | flamenco ai key set openai   # the key is read from stdin
```

### Desktop widgets

Widgets sit on the desktop, above the wallpaper and under your windows.

**Adding and arranging:** open **quick settings → Desktop widgets** (or `flamenco widgets`, or **Edit desktop** in **Settings → Desktop widgets**). A sidebar opens on that screen:
- **Add:** drag a widget from the sidebar onto the desktop, or click it to drop it near the top left.
- **Move:** drag a placed widget.
- **Resize or remove:** hover a widget for **S / M / L** sizes and a remove button.
- **Style:** pick **Card**, **Glass** or **Bare** (straight on the wallpaper, with a soft shadow) at the bottom of the sidebar. Opacity is on the Settings page.
- **Done:** press **Done**, `Esc`, or click the empty desktop.

**The widgets:**

| Widget | Shows |
|---|---|
| Clock | the time, large, and the date |
| Weather | now, and the next 3 days (5 when large); needs weather on in **Settings → Clock & Weather** |
| System | processor, memory and temperature bars, and the uptime |
| Now playing | cover art, title, artist, and play / previous / next |
| Calendar | this month, with today marked |
| Note | text you type right on the desktop; saved as you type |
| Digital clock | the time with its seconds, in a small tile |
| Weather now | only the current weather |
| System graph | processor load and temperature over the last minutes |
| Compact player | what's playing, with play / previous / next, in a small tile |
| Timer | a countdown you can start, pause, reset and extend |

**Where they're kept:** in `desktop.widgets` in `~/.config/flamenco/settings.json`. Positions are stored as a share of the screen, so they survive resolution changes. Widgets saved for a screen that isn't connected show on the first screen.

**Clicks:** only the widgets take clicks; the rest of the desktop is untouched.

### Notepad

Quick notes that save as you type, in `~/.local/share/flamenco/notes.json`.

**Opening it:** the bar's Notepad button (add it in **Settings → Bar**), the Flamenco function *Notepad*, or `flamenco notepad`.

**In the panel:** keep several notes, show the Markdown preview, copy a note, or delete it.

### Download safety

Before a UI download can be installed, Flamenco scans the staged asset with ClamAV inside Bubblewrap, without network access. The scan is fail-closed: missing tools, scan errors, missing definitions, or definitions older than seven days block installation. A clean scan still requires a separate confirmation and is not a guarantee that an asset is safe. Use **Settings → Antivirus** to check engine, sandbox, and definition status or update definitions.

**Settings → Security → Allow themes with shell scripts** is off by default. Enabling it requires confirmation and only applies to icon, cursor and GTK themes. Get themes flags bundles containing scripts for review. Flamenco removes execute permissions and never runs the scripts. Running a script manually can expose personal files or change your system. Turning the option off blocks future installs of these bundles and leaves existing files alone.

The Security page also controls idle locking, locking before sleep, media on the lock screen, clipboard recording and saving screenshots to disk. The default clipboard history shortcut is **Meta+Ctrl+V**. To change it, open **Settings → Launcher → Clipboard**, click the current shortcut and press a new combination. Press **Esc** to cancel or click **×** to clear the shortcut. When recording is enabled, the clipboard icon appears in the right section of the bar. Hide it under **Settings → Launcher → Clipboard → Show clipboard icon in the bar**. Hiding the icon keeps recording and the shortcut available. Turning off recording leaves existing history and other clipboard managers alone.

### Dock

The dock is off by default. Turn it on in **Settings → Dock**. That page also has:
- **Position:** the bottom, left or right edge, and on a setup with several screens, every screen or just one.
- **Apps:** whether running apps that aren't pinned appear, and a line separating them from pinned ones.
- **Hover and indicators:** app names on hover, and the running indicator as a line, dots or nothing.
- **Hiding:** auto-hide, how close to the edge the pointer must be to reveal the dock, and how long it stays after the pointer leaves.
- **Size:** icon size, spacing, and magnification with how much it zooms.
- **Look:** distance from the screen edge, background opacity, corner roundness, and a border.
- **Pinned apps:** pin apps from a dropdown of everything installed, reorder them, or remove them.

Pinned apps that aren't installed are hidden. A dock with auto-hide off reserves its space, and sits above a bottom bar.

| Click | Action |
|---|---|
| Left | focus the app's window; click again to cycle through its windows |
| Middle | open a new instance |
| Right | a menu: move the window to another workspace or monitor, float, fullscreen, new window, pin or unpin, switch to another window, close (or close all of the app's windows), force quit. For a pinned app that isn't running: Open and Unpin |

With auto-hide on, move the pointer to the bottom edge to reveal the dock.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="system-settings"></a>

## System settings

### Customize the Settings sidebar

Hold a page or category heading to toggle its visibility, or choose **Edit sidebar**. Dimmed entries will be hidden. Select them again to bring them back. Choose **Save** to keep your changes or **Cancel** to discard them. Hidden pages remain available through Settings search.

Use **Reset** at the bottom of the sidebar to restore the sidebar, desktop layout, icons or color scheme independently. Each reset asks for confirmation and keeps installed themes.

### Advanced options

Pages show the settings most people use. **Show advanced options** at the bottom of a page reveals the rest, on every page, until you choose **Show fewer options**. Hiding them changes nothing you've set, and Settings search finds them either way.

### Accessibility

**Settings → Accessibility** has the text size (up to 130%, for GTK apps too), high contrast, the pointer size, reduced or no motion, and links to the interface scale, night light, key repeat and pointer speed.

### System tools

**Settings → System tools** gathers what you set up once: the firewall, antivirus, keyring, Flatpak permissions and the boot splash.

<a id="sound"></a>

### Sound

**Settings → Sound**
- **Sound theme:** the bundled **Flamenco** theme (the default) or any installed freedesktop sound theme (`/usr/share/sounds`, `~/.local/share/sounds`), with **Preview** buttons for common events. The theme also goes to apps: gsettings for GNOME/GTK, `settings.ini`, and `kdeglobals` for KDE.
- **Event sounds:** a sound when a notification pops up (silent in Do Not Disturb), a click on every volume key press or slider move, a tick on every brightness key press (screen or keyboard), and whether apps play event sounds.
- **Devices:** output and input device and volume.

Sounds are looked up in the chosen theme, then the themes it inherits from, then `freedesktop`, then the bundled `flamenco` theme, so the shell has sounds even with no theme installed. Events a theme lacks fall back to similar ones (for example `brightness-change` → `audio-volume-change`). Sounds are played with `pw-play`. From a terminal: `flamenco sound themes`, `flamenco sound play message-new-instant`.

### Keyring

Apps (browsers, mail clients, Git, VS Code…) save passwords through the **Secret Service** (`org.freedesktop.secrets`). Whichever keyring daemon answers it is "your keyring".

**Settings → Keyring** shows which one is answering right now and offers GNOME Keyring or KDE Wallet:

| Keyring | Package | Notes |
|---|---|---|
| GNOME Keyring | `gnome-keyring` (+ `seahorse`) | The common choice; COSMIC uses it too |
| KDE Wallet | `kwallet` (+ `kwalletmanager`) | Enable Secret Service support in KDE Wallet settings if needed |

**Use** saves a preference in `~/.config/flamenco/keyring-provider`. Flamenco tries to start that provider immediately and at shell startup if the session bus confirms no provider is running. A provider started earlier by your desktop or login manager keeps answering requests. **Use default** clears the preference. The terminal equivalents are `flamenco keyring use gnome`, `flamenco keyring use kde` and `flamenco keyring use default`. Run `flamenco keyring get` to compare the preference with the active provider.

**Upgrading from older releases** — If Settings reports a legacy override, run `flamenco keyring cleanup` to archive the recognized file at `~/.local/share/dbus-1/services/org.freedesktop.secrets.service.flamenco-backup`, then log out and back in. Cleanup leaves edited files and symlinks alone. Older versions did not record the previous systemd masks or KWallet settings. If you know Flamenco masked GNOME Keyring, you can undo those masks with `systemctl --user unmask gnome-keyring-daemon.socket gnome-keyring-daemon.service`. Review KDE Wallet's Secret Service setting separately.

> [!NOTE]
> **Unlock at login:** this is done by PAM in `/etc/pam.d`, not by Flamenco. The page shows whether your login manager unlocks the keyring. If it doesn't, the page gives the exact line to add. Flamenco won't edit PAM files itself, because a mistake there can lock you out.

### Firewall

**Settings → Firewall** finds **ufw** or **firewalld**: whichever is running, else whichever is installed. If both are running it warns you, because their rules clash. If neither is installed, it offers to install one.

| | ufw | firewalld |
|---|---|---|
| On / off | ✓ (and at boot) | ✓ (and at boot) |
| Defaults | incoming / outgoing policy, logging level | default zone, which zone each network interface is in |
| Rules | list with delete; add port or range, TCP/UDP/both, allow/deny/reject/limit, optional source address and comment | per zone: open ports and services, add or remove them |

**Applying changes:**
- Changes queue up in a **pending changes** bar at the top, and **Apply** runs them all in a terminal with a single `sudo` prompt. Inputs are validated first, so a bad port or address never reaches the firewall. The batch stops at the first command or authentication failure; check the current status before retrying, since earlier commands may already have succeeded.
- firewalld changes are made permanent and then reloaded.
- firewalld's protected configuration is loaded only when you click **Load with sudo**; normal page visits won't trigger a series of polkit prompts. Loading uses one sudo request, and the cache is cleared after changes.
- ufw only shows its rules to root, so the page reads them via **Load rules** (one `sudo`) and keeps a copy that refreshes after each change.

From a terminal: `flamenco firewall status`, `flamenco firewall apply --json '{"backend":"ufw","ops":[{"op":"add","port":"8080/tcp"}]}'`.

### Network, printers and power

**Settings → Network**
- **Wi-Fi:** on/off, your saved networks (connect, disconnect, edit), and joining a hidden network.
- **Wired:** each adapter with its cable state, address, speed and MAC, your wired connections, and adding another.
- **Editing a connection:**
  - **General:** name, connecting automatically and its priority, metered, the MAC address shown to the network (the adapter's own, random, or random per network), and MTU.
  - **Wi-Fi only:** the network name, hidden, band (2.4 or 5 GHz), and security (open, WPA/WPA2 or WPA3 Personal) with a new password. Saved passwords are never shown, only replaced.
  - **IPv4 and IPv6:** automatic, manual (addresses and gateway), link-local, shared or off, plus DNS servers, search domains, and IPv6 privacy addresses.
  - **Saving:** a connected connection applies the change right away. Every value is checked before NetworkManager sees it.
  - **Live details:** the addresses, gateway and DNS in use.
- **Administrator rights:** if NetworkManager wants them for a change, **Use sudo** runs the same change in a terminal.
- **Your own app instead:** turn off **Use Flamenco's editor** and Edit opens `nm-connection-editor` (or any app you name) as before.
- **VPNs:** your NetworkManager VPNs, with connect switches and delete buttons.
- **Import:** a WireGuard `.conf` or OpenVPN `.ovpn` file. OpenVPN needs `networkmanager-openvpn`.

**Settings → Printers** manages CUPS:
- **Not installed:** an **Install** button sets up `cups`, `cups-pdf` and `system-config-printer`, and enables the service.
- **Service:** start or stop CUPS, and enable or disable it at boot. These need your password, so they open in a terminal.
- **Printers:** the list, with a star to make one the default, and a **Test page** button. **Add printer** opens `system-config-printer`, or the CUPS web page if that isn't installed.
- **Queue:** waiting jobs, with cancel buttons.

The same actions are available as `flamenco printers …`.

**Settings → Power**
- **Power profile:** Power saver, Balanced, or Performance (if your hardware offers it), plus battery status. The control center's Power tile does the same. Flamenco uses the standard D-Bus interface provided by tuned-ppd or power-profiles-daemon. With standalone TuneD it offers the available powersave, balanced and throughput-performance profiles.
- **Sleep** (applies immediately):
  - **Allow the computer to sleep:** turning this off holds a systemd sleep inhibitor, so nothing can suspend the machine while Flamenco runs: not the lid, idle, the power menu or a sleep key.
  - **Lock before sleeping:** Flamenco watches logind's sleep signal, so closing the lid or a `systemctl suspend` from anywhere locks the screen first. `loginctl lock-session` locks it too.
  - **Display wake** works independently of automatic locking. Input after idle blanking or a resume signal from logind powers the screens back on. On Hyprland, Flamenco refreshes the workspace list after wake and unlock. If every visible workspace is empty after reconnecting, it can return to the previously focused workspace if that workspace still has windows.
  - **Auto-lock** locks the session after the selected idle time.
  - **Screen off when idle** has separate switches and timeouts for plugged-in and battery power. Turn both off to keep displays on even when idle.
  - **Automatic sleep** has separate plugged-in and battery timers. Switching a timer off preserves its last duration. Caffeine pauses idle timers.
- **Laptop lid:** what closing the lid does on battery, when plugged in, and with an external monitor: suspend, hibernate, suspend-then-hibernate, lock only, nothing, or power off.
- **Power button:** show Flamenco's power menu, suspend, hibernate, power off, or nothing.

Lid and power-button settings belong to systemd-logind. **Apply** writes `/etc/systemd/logind.conf.d/90-flamenco.conf` with `sudo` in a terminal, then has logind reload it without ending your session. **Back to system defaults** removes that file. *Show the power menu* tells logind to ignore the button and adds an `XF86PowerOff` shortcut instead.

### Opening apps and folders

If Flatpak apps stop opening links or launching other apps, finish any screen sharing and run `flamenco portals restart` in a host terminal inside Flamenco. It refreshes the session environment, restarts the active Flatpak helper and GTK portal and restarts the desktop portal. It checks that OpenURI responds and leaves your default apps unchanged. Retry the original action afterward.

New Hyprland configs let apps bring a window forward when they request activation. This also allows background apps to take focus. For an existing config, add `focus_on_activate = true,` inside the `misc` table in `~/.config/hypr/hyprland.lua` (omit the comma in the `misc` block of hyprland.conf). Run `hyprctl reload` in Hyprland.

### Screen sharing

Apps share your screen and take portal screenshots through **xdg-desktop-portal**. Flamenco selects the compositor's supported backend.

| Compositor | Screen sharing and screenshots |
|---|---|
| Umbriel | `xdg-desktop-portal-umbriel` (screens and windows) |
| niri | `xdg-desktop-portal-gnome` (screens and single windows) |
| Hyprland | `xdg-desktop-portal-hyprland` (screens and windows) |
| Sway, Scroll, Mango, labwc | `xdg-desktop-portal-wlr` |

The settings page only offers the matching screen-sharing backend for the active compositor. It can install that backend if needed. The **File picker** remains separate:
- **niri:** GNOME, or **Same as screen sharing**. KDE's picker isn't offered.
- **Umbriel:** GTK, GNOME or KDE. Umbriel's own portal shares screens but has no file picker.
- **Hyprland, Sway, Scroll, Mango and labwc:** GNOME, KDE, or **Same as screen sharing**.

- **Which apps follow it:** apps that use the portal do: Flatpaks, Firefox, Chromium and Electron apps.
- **All GTK apps:** turn on **Use it in every GTK app** to route regular GTK apps through it too. This sets `GTK_USE_PORTAL` and `GDK_DEBUG=portals` in the compositor's environment, and takes effect at your next login.
- **Qt apps** keep their own dialog, so qt6ct theming keeps working.

**Settings → Screen sharing & files** writes the matching portal choice and can configure the file picker independently. KDE screen capture is not offered on any compositor: it only works in Plasma.

**Apply** writes `~/.config/xdg-desktop-portal/niri-portals.conf`, or the file named after your compositor, keeps a one-time copy of previous files in `~/.local/state/flamenco/backup/portals/`, and restarts the portal service. Apps that were already open may need a restart. From a terminal: `flamenco portals get` / `flamenco portals apply --json '{"ScreenCast":"gnome","Screenshot":"gnome","FileChooser":"gtk"}'` (use `hyprland` for both capture features on Hyprland).

### System check

**Settings → System check** (also reachable from About) runs `flamenco doctor` and lists, by category, everything Flamenco uses:
- **Core:** Quickshell, niri, the icon font, a terminal.
- **Session:** the niri config is valid, Flamenco starts with niri, no other shell is started, the screen-sharing portal, XWayland, and the GPU. In a virtual machine, it also checks for 3D acceleration.
- **Features:** NetworkManager and VPN plugins, PipeWire, brightness, power profiles, Bluetooth, CUPS, clipboard, and so on.
- **Theming:** adw-gtk3, WebP support, matugen and Kvantum when selected.

Anything missing shows the package that provides it. The page builds one command for all of it, which you can **Install in terminal** or **Copy**. From a terminal:

```sh
flamenco doctor                    # grouped report
flamenco doctor --install-command  # just the pacman/paru command
```

The page also has buttons to view the shell log and to write the niri config.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="input-and-displays"></a>

## Input & displays

<a id="keyboard--shortcuts"></a>

### Keyboard & shortcuts

**Settings → Keyboard** edits your keyboard setup and shortcuts. Changes apply immediately: niri writes to `~/.config/niri/config.kdl`; Hyprland writes to its managed Flamenco config.

#### Layout

| Setting | |
|---|---|
| Layouts | Add from the full XKB list, give each a variant, reorder or remove them. The first is the default. With none set, niri follows the system keymap (`localectl`) |
| Switch layouts with | Alt+Shift, Ctrl+Shift, Caps Lock, both Shifts… (shown with two or more layouts). The keyboard widget in the bar switches too |
| Caps Lock | Caps Lock, Escape, Ctrl, swap with Escape or Ctrl, Backspace, or off |
| Compose key | Right Alt, Right Ctrl, Menu, Caps Lock, Right Super |
| Other XKB options | Anything else, comma-separated |
| Repeat delay / rate | With a box to try them in |
| Num Lock | On at startup or not |
| Remember layout | Everywhere, or per window |

#### Shortcuts

Each shortcut is a key combination and one of:

| Kind | Example | niri | Hyprland |
|---|---|---|---|
| **Shell function** | launcher, settings, control center, dashboard, performance, lock, power menu, volume, brightness, keyboard backlight, media, random wallpaper, dark/light, Do Not Disturb, caffeine, night light, restart the shell | `spawn "flamenco" …` | `exec, flamenco …` |
| **Open app** | any installed app | `spawn "flamenco" "launch" "<app id>"` | `exec, flamenco launch "<app id>"` |
| **Run command** | `grim -g "$(slurp)" - \| wl-copy` | `spawn-sh "…"` | `exec, …` |
| **niri action** | `toggle-overview`, `focus-workspace 3`, `screenshot` | `{ toggle-overview; }` | translated when Hyprland has an equivalent |

- **Close windows with:** Super+Q (niri's default), Ctrl+Q, Alt+F4 or Super+Shift+Q. Any choice other than Super+Q *replaces* it, using a **Disable key** entry that comments out niri's `Mod+Q` line. Ctrl+Q is how many apps quit, and they won't receive it while it closes windows.
- **Disable key:** any shortcut can be of type **Disable key**, which switches off a compositor binding you don't want (the original comes back if you delete the entry).
- **Launcher key:** the **Open the launcher with** row switches between Super+Space, Ctrl+Space, Alt+Space and Super+D in one click. On niri, Ctrl+Space works with either Ctrl key and apps no longer receive it.
- **Choosing keys:** click **Click to record** and press the combination, or type it (`Mod+Shift+S`, `Ctrl+Alt+T`, `XF86AudioPlay`). `Mod` is the Super key. If the compositor catches a combination before it reaches Settings, type it instead.
- **Options:** name a shortcut and let shell functions, apps and commands work on the lock screen.
- **Conflicts:** duplicates within Flamenco's shortcuts are blocked. If a shortcut takes a key already bound in the compositor, the row says what it replaces when that binding can be read.
- **Defaults:** **Reset all to defaults** (click twice) restores the default set. The ↺ button on a row restores just that key's default action.

**What happens in the config:**
- Flamenco keeps its shortcuts in a marked section at the top of the `binds { }` block. Only that section is rewritten; everything else in `binds` is yours.
- When a Flamenco shortcut takes a key you'd bound yourself, your line is commented out with `// flamenco: replaced by a Flamenco shortcut:`, not deleted. Remove the Flamenco shortcut and your binding comes back.
- On niri, every change is checked with `niri validate` first; if niri rejects it, the config isn't touched and the page shows the error.
- On niri, a copy of your config from before the first keyboard change is kept at `~/.local/state/flamenco/backup/niri-config.before-keyboard.kdl`.

From a terminal:

```sh
flamenco keyboard get              # current layout settings + shortcuts (JSON)
flamenco keyboard defaults         # the default shortcuts
flamenco keyboard apply --json '{"shortcuts":[{"key":"Mod+B","type":"app","value":"firefox"}]}'
flamenco launch firefox            # the same command app shortcuts run on both compositors
```

**Cheat sheet:** **Settings → Keyboard → Cheat sheet → Show**, `flamenco keys show`, or the Flamenco function *Keyboard shortcuts cheat sheet* (bind it to a key) shows every binding in your compositor config, grouped and searchable.
- **Names:** each binding is named from niri's `hotkey-overlay-title`, or from its action ("Focus column left", "Run kitty", "Volume up"). Bindings marked `hotkey-overlay-title=null` stay hidden.
- **Hyprland:** the list comes from `hyprctl binds`.
- **Plain list:** `flamenco keys` prints it in a terminal.

### Mouse & touchpad

**Settings → Mouse & Touchpad** sets, separately for mice and touchpads:
- **Pointer speed** (−100% to +100%; 0% is the default)
- **Acceleration:** adaptive, or flat (the same distance however fast you move)
- **Scroll speed** and **natural scrolling**
- **Mouse:** left-handed (swapped buttons)
- **Touchpad:** tap to click, disable while typing, and off while a mouse is plugged in

On supported Niri builds, adjust **Touchpad → Pinch sensitivity** from 0.1× to 5×. The default is 1×. Under **Mouse → Drawing tablet**, turn on **Map tablet to the focused window** to use the full tablet area for that window. Niri keeps your output mapping as a fallback.

For monitor-only focus, open **Settings → Windows & Layout → Focus**, enable **Focus follows the mouse**, then turn on **Only between monitors**.

The first time you open the page, it reads what your config already has. Changes are written into `input { mouse { … } touchpad { … } }` in `~/.config/niri/config.kdl`, or into `flamenco-input.conf` / `flamenco/input.lua` on Hyprland, and apply right away. Hyprland has one pointer speed for every device, so the mouse speed is used for touchpads too.

```sh
flamenco pointer get
flamenco pointer apply --json '{"mouseSpeed":-0.3,"mouseAccel":"flat","tap":true}'
```

### Displays

**Settings → Displays** (or `flamenco settings displays`) configures your monitors through the compositor.

1. **Arrange:** drag screens on the canvas to position them. They snap to each other's edges. Click a screen to select it. The list below the canvas includes disabled outputs. **Sort primary display first** changes the list order without moving any screens.
2. **Configure the selected display:**
   - turn it on or off
   - On Niri, **Open new apps on** sets the default screen for new windows independently of the primary display. Choose **Niri default** to restore normal placement. App-specific display rules take priority.
   - resolution (the native one is marked)
   - refresh rate, from the rates available at that resolution
   - scale, with the effective size shown
   - orientation (normal, 90°, 180°, 270°) and the flip button
   - variable refresh rate, on displays that support it
   - **Maximum bits per channel** limits the selected output to 6, 8, 10, 12, 14 or 16 bits. Choose **Driver default** and keep the change to remove the limit.
   - **VR headset (DRM lease)** immediately reserves the connector for VR apps on supported Niri builds. Keep another display enabled. Select the output marked **VR** and turn the switch off to release it.
   - **Color profiles → ICC profile** on ICC-capable Biri builds. Select a physical display and choose **Off**, **Automatic**, **sRGB Neutral**, **sRGB Warm**, **sRGB Night**, **sRGB Cool**, **sRGB Ice**, or **Choose file…** for an RGB `.icc` or `.icm` file. Neutral assumes an sRGB display. Warm reduces blue, and Night gives a stronger amber tint. Cool reduces red, and Ice gives a stronger blue tint. All four tinted presets also reduce green and can dim whites. For accurate color, use a profile measured for your display. Changes save immediately. Keep the file in place. Automatic searches `$XDG_DATA_HOME/icc` (normally `~/.local/share/icc`) for `Make Model Serial.icc`, then a connector name such as `DP-1.icc`, trying `.icm` after each `.icc`. If you add a file, switch Off and back to Automatic to refresh the match. HDR bypasses the SDR profile until SDR resumes.
   - On Umbriel, **ICC profile** offers **Off**, **From display (EDID)**, the same presets and **Choose file…**. It also maps ordinary apps to the display's colors (`sdr_gamut = "srgb"`). Umbriel applies profiles in SDR only and has no rendering intent or HDR profile setting. Direct scanout is off for that display while a profile is in use. If Umbriel can't use the file, your previous choice is kept.
   - **Rendering intent** applies to both ICC profiles. Biri defaults to **Relative colorimetric**. You can also choose **Absolute colorimetric**, **Perceptual**, or **Saturation**. The effect depends on the profile’s color tables.
   - **HDR ICC profile** uses a separate RGB display profile measured in HDR mode. Enable HDR with **Auto** or **Always on** first, then choose a full-range PQ profile with a `cICP` tag. The bundled sRGB presets are for SDR only. Set the HDR profile to **Off** to remove calibration while keeping HDR enabled. Turning HDR off also removes the HDR profile setting. **Limited ICC support** lists controls unavailable with the current compositor or configuration.
   - HDR capability from the display’s CTA metadata. Under **Color profiles**, Hyprland offers automatic, SDR and wide-gamut presets, HDR and HDR with EDID primaries. In either HDR mode, adjust **SDR brightness in HDR** from 10% to 200% and click **Apply**. In a regular niri session running an HDR-capable Biri build, select Off, Auto or Always on here. Auto and Always on expose the SDR brightness slider in nits. Changes save immediately. Restart Biri after first enabling HDR. In the dedicated Flamenco Biri session, use **Biri → Devices** instead. Niri exposes a maximum bits-per-channel limit on supported versions. Raising that limit alone cannot enable HDR.
3. **Apply:** changes take effect immediately. A **Keep these display settings?** prompt appears on every screen. Press **Keep changes** (or `Enter`) to save them, or **Revert** (or `Esc`). If you do nothing for 15 seconds, the previous settings come back on their own, so a mode your monitor can't show won't strand you.

**Set primary** saves the selected enabled display immediately. It becomes the fallback screen for Flamenco panels and the preferred XWayland output where supported. Niri also focuses it at the next login. Finish any pending layout edits before setting the primary.

**Identify** shows each display's name on its screen.

**Hyprland virtual displays:** create a named headless output with a chosen resolution and refresh rate. It lasts for the current Hyprland session and can be removed from the same page.

**Brightness of external monitors:** monitors that support DDC/CI get a brightness slider in quick settings and under **Settings → Displays → Brightness (external monitors)**. On a desktop with no built-in screen, the brightness keys change the focused monitor.

**Setting it up** (the page's **Install** button does all of this):
1. Install `ddcutil`.
2. Join the `i2c` group.
3. Load the `i2c-dev` module.
4. Log out and back in.

Some monitors also need DDC/CI switched on in their own menu.


**Where it's saved:** keeping changes writes `output "NAME" { mode …; scale …; transform …; position …; }` blocks into `~/.config/niri/config.kdl`.
- Existing `output` blocks are edited in place. Only those lines change; your other lines and comments are kept.
- A display that's switched off gets just `off`, so its other settings survive for next time.
- niri validates the file first.
- A copy of your config from before the first change is kept at `~/.local/state/flamenco/backup/niri-config.before-displays.kdl`.

**Never leave every screen off** (on by default, in the **Safety** group): if you switch the laptop screen off and later log in without the external display, you'd get a black screen. Instead, when no screen is on (at login, or when you unplug a display), Flamenco switches the laptop screen on for that session. When another display is connected again, it switches the laptop screen back off, so your saved layout is left as it was. Run it by hand with `flamenco display fallback`.

The same operations are available from the command line:

```sh
flamenco display list          # current state of every display
flamenco display list --json
flamenco display apply --json '[{"name":"DP-1","mode":{"w":2560,"h":1440,"r":143998},"scale":1,"transform":"normal","x":0,"y":0}]'
flamenco display save  --json '…'    # same format; writes niri's config
flamenco display fallback      # turn a screen on if none is on
```

#### Game Mode

Open **Settings → Gaming → Game Mode** to turn it on for this session. You can also add the **Game Mode** tile by holding down Quick Settings and editing the grid. For other layouts, go to **Settings → Quick settings → Tiles**. A keyboard shortcut can run `flamenco ipc toggles gameMode`.

- **Detect games automatically** follows the focused window. Flamenco recognizes Steam game IDs such as `steam_app_730`, individual Gamescope sessions and windows matched to game desktop entries. For other games, enter window app IDs in **Additional game IDs**, separated by commas. Switching away ends automatic activation. Turning it off with the tile dismisses it until you switch away and return.
- **Silence notifications** and **Pause live wallpapers** start enabled within Game Mode. Critical alerts and Flamenco’s always-show rules still apply. Notification history follows your normal rules.
- **Keep awake** pauses Flamenco’s automatic lock, display timeout and idle sleep. Manual locking still works. **Hide on-screen indicators** suppresses the volume, microphone and brightness popups. Both are optional. Your separate Caffeine and Do Not Disturb settings stay intact.
- Manual activation lasts until you turn it off or restart the shell. Automatic detection starts disabled.

**Game launch options** apply independently of the desktop toggle. Install `gamemode` to request Feral GameMode optimizations or `mangohud` for a performance overlay, then enable each option you want. Restart the game through Flamenco. For native Steam, set the game's launch options to `flamenco game -- %command%`. These helpers run inside any per-game Gamescope wrapper. Flamenco skips missing tools, Flatpak launches and shared Remote Play sessions.

#### Remote Play for all apps

On Niri, install Gamescope, fully exit Steam, enable **Settings → Gaming → Remote Play for all apps**, then reopen Steam from the launcher. Start streaming in Steam as usual. This session-only switch starts one fullscreen Gamescope at the physical resolution of the display selected under **Displays → Open new apps on**, falling back to the focused monitor. Restart Remote Play after changing displays or resolution. Per-game resolution overrides pause and you can leave existing Flamenco launch options in place.

**Viewers may see terminals, dialogs and desktop tools.** New launches through Flamenco, Niri and user services share the nested displays. Flamenco temporarily adds an optional environment include to Niri and updates systemd user and D-Bus activation environments. Already running processes, including terminals and background instances, can keep launching apps on their original display.

Turn the switch off or run `flamenco remote-play off` to restore normal launches. Existing windows stay on their current display. Quit and reopen Steam to return it to the desktop. Use `flamenco remote-play status` to check routing or `flamenco remote-play on` to enable it.

#### Gaming on scaled displays

Install `gamescope` and enable **Settings → Gaming → Preserve native game resolution**. Flamenco launches Game-category desktop entries in fullscreen Gamescope using the display’s current physical pixel dimensions at launch. On Niri, **Displays → Open new apps on** takes priority over the focused monitor when the selected display is enabled. Desktop scaling stays unchanged. If Gamescope or the display information is unavailable, the game launches normally.

For Steam, paste `flamenco game -- %command%` into each game's **Properties → General → Launch Options**. Steam starts the game in its own process, even when you use a desktop shortcut. Select the game or enter its numeric Steam AppID in Gaming to override the render resolution or bypass Gamescope. Restart the game after changes.

For a standalone command, use `flamenco game --id mygame -- /path/to/game` and enter `mygame` as the custom ID.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="desktop-and-apps"></a>

## Desktop & apps

### Windows, workspaces & screen edges

**Settings → Windows & Layout** controls how windows look and behave:
- **Window mode:** tiling (windows side by side, never overlapping) or floating (windows open on top of each other, like a classic desktop). Switching moves the windows already open too; the "Switch tiling / floating windows" shortcut function and `flamenco ipc windows toggleMode` flip it. On Niri, compatible apps keep their frames by default. Hover over an edge or corner and drag to resize. If you change the title bar setting, reopen the app. Without edges, or on a touchpad: **Resize…** in a window's menu (or the "Resize the window" shortcut function) opens a panel with ⅓ / ½ / ⅔ / full presets, sliders, steps, the arrow keys, and moving and centering a floating window. Super + right-drag resizes too.
- On Niri 25.11 and later, Flamenco blocks initial edge-to-edge maximize requests so restored windows respect gaps. Super+F fills the column with gaps. Super+Shift+F enters true fullscreen. Apps can still request maximization after opening.
- **Layout:** gaps, an extra margin along the left and right edges, the width of new columns, when to center the focused column, and asking apps not to draw their own title bars.
- **Look:** corner radius, focus ring and border (on/off and width), shadows.
  - **Colors:** the ring and border follow your palette's accent, or turn that off and pick your own: click a palette swatch or type a hex color.
  - **Border:** can have colors of its own, separate from the focus ring.
  - **Gradient:** the focused window can blend into a second color at an angle you choose. That's niri's `active-gradient`, or Hyprland's gradient border.
- **Focus & pointer:** focus follows the mouse, move the pointer to a window focused from the keyboard, hide the pointer while typing or after some idle seconds, and skipping niri's shortcut cheat sheet at login.

On supported Niri builds, adjust **Touchpad → Pinch sensitivity** from 0.1× to 5×. The default is 1×. Under **Mouse → Drawing tablet**, turn on **Map tablet to the focused window** to use the full tablet area for that window. Niri keeps your output mapping as a fallback.

For monitor-only focus, open **Settings → Windows & Layout → Focus**, enable **Focus follows the mouse**, then turn on **Only between monitors**.

The first time you open the page, it reads what your config already has. On niri, changes are written into `layout { … }`, `cursor`, `input`, `gestures` and `hotkey-overlay` in `~/.config/niri/config.kdl`. Window corners and named workspaces go into a marked block at the end of the file. On Hyprland they go into `flamenco-layout.conf` (or `flamenco/layout.lua`), which the config sources. Run `niri validate` if you've edited the config by hand too.

**Settings → Workspaces:**
- **Named workspaces** always exist, keep their place, and can be pinned to a screen (niri `workspace "web" { open-on-output "DP-1"; }`). Add, rename, re-pin or delete them on the page.
- **Switch back and forth:** choosing the workspace you're on goes back to the previous one.
- **Bar switcher:** style (pills, dots, numbers), hide empty workspaces, scroll on the bar to switch (and reverse the direction), and show how many windows are on the current workspace.

**Settings → Screen edges** turns on hot corners. Each corner of every screen can run an action when the pointer rests there: the overview (niri), the app launcher, control center, notifications, calendar & dashboard, power menu, wallpapers, settings, a screenshot, the previous or next workspace, or locking the screen. You can set how long the pointer has to rest and how big the corner is.

On niri, this page also controls niri's own hot corners:
- **Overview corners:** a corner set to **Overview** becomes niri's own hot corner, so it works while you drag a window too. It reacts at once, so the delay and size don't apply.
- **Other corners:** niri's corner is turned off on every corner that isn't Overview, so it can't take the corner from the action you picked.
- **Older niri:** before niri 25.11, niri only has a top-left corner, so Overview on any other corner is done by Flamenco.
- **Your existing setup:** the first time this version starts, it reads the corners already in your niri config and shows them here as Overview.

```sh
flamenco compositor get
flamenco compositor apply --json '{"gaps":16,"cornerRadius":10,"workspaces":[{"name":"web","output":""}]}'
```

### Recording the screen

**Ways to start:**
- **Quick settings → Record screen** records the screen it's on. Its ⋯ button records an area you select with `slurp`.
- **Settings → Screenshots → Screen recording** has **Screen** and **Area** buttons.
- **Keyboard:** the Flamenco functions *Record the screen* and *Record an area* (press again to stop).
- **Command line:** `flamenco record toggle [screen|region]`.

**While recording:** the bar shows a red timer; click it to stop.

**The file:** saved to `~/Videos/Recordings`, and a notification says where.

**Settings:**
- **Recorder:** `wf-recorder`, which works on niri and Hyprland without prompts, or `gpu-screen-recorder`.
- **Sound:** none, desktop, mic, or both. Both needs gpu-screen-recorder.
- **Frame rate** and **folder**.

```sh
flamenco record start region
flamenco record status
flamenco record stop
```

### Taking screenshots

Screenshots use niri's built-in tools (on Hyprland: `grim`, `slurp` and `wl-copy`). They're always copied to the clipboard.

| Key | Takes |
|---|---|
| `Print` | an area you select |
| `Ctrl+Print` | the whole screen |
| `Alt+Print` | the focused window |

**Settings → Screenshots** takes a screenshot from buttons (Settings gets out of the way first) and sets:
- whether the pointer is included
- whether to save a file or use the clipboard only
- a delay before capturing the screen or a window
- where the file is saved (niri's `screenshot-path`; strftime codes like `%Y-%m-%d` work)

**Copy text from the screen:** select an area and the words in it go to the clipboard, from pictures, videos or anything else you can't select. Use the button in Settings → Screenshots, search the launcher for "copy text", or run `flamenco screenshot text`. It needs `grim`, `slurp` and `tesseract` with your language's data (`tesseract-data-eng` for English).

You can rebind the keys under **Settings → Keyboard → Shortcuts**, where the three are listed as Flamenco functions. From a terminal or script:

```sh
flamenco screenshot             # select an area
flamenco screenshot screen --delay 3
flamenco screenshot window --no-save
```

### Apps: defaults, auto-start & Flatpak

**Settings → Default apps** picks the app for web links, files, email, text, images, video, music, PDFs and archives. The choice is written to `[Default Applications]` in `~/.config/mimeapps.list` for every file type in that group, so every app that opens files honors it. The terminal is saved to `~/.config/xdg-terminals.list` and is also the terminal the shell opens.

Changing the terminal, here or in **Settings → Launcher**, also points `Mod+T` and `Mod+Return` at it in your compositor's config. `flamenco terminal set vesper` does the same from the command line. Vesper takes its colors from Flamenco by itself, so it isn't listed under **App Theming → Other apps**.

**Settings → Auto-start** lists the apps that start at login from `~/.config/autostart` and `/etc/xdg/autostart`:
- Turn entries on or off. A system entry is switched off with a `Hidden=true` copy in your own folder, and your copy is removed again when you switch it back on.
- Add an installed app, or a plain command with a name.
- Flamenco starts these entries a few seconds after the shell starts, once per login. It skips any app that's already running, and it skips everything when systemd's `xdg-desktop-autostart.target` is already handling them. You can turn this off at the top of the page.

**Settings → Flatpak permissions** picks an installed Flatpak app and shows each permission with what the app asks for and what it actually gets. Set each one to:
- **Default:** what the app asks for
- **Allow**
- **Read** (folders only): read-only access
- **Deny**

Changes are saved as your own overrides in `~/.local/share/flatpak/overrides/APP`, the same file `flatpak override --user` writes, and apply the next time the app starts. **Reset** removes them.

```sh
flamenco defaults get
flamenco defaults set browser firefox
flamenco autostart list
flamenco autostart add-command "Sync notes" "rclone sync ~/notes remote:notes"
flamenco flatpak info org.mozilla.firefox
flamenco flatpak set org.mozilla.firefox --json '{"filesystems":{"home":"deny","xdg-download":"rw"}}'
flamenco flatpak reset org.mozilla.firefox
```

**Settings → About** shows the system details (OS, computer, processor, graphics, memory, disk, kernel, compositor, Quickshell, packages, uptime) and copies them for bug reports. Also `flamenco about`.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="wallpapers-and-themes"></a>

## Wallpapers & themes

### Wallpapers

> [!TIP]
> Flamenco draws the wallpaper itself, so **you don't need `swaybg`, `swww` or any other wallpaper program**. Remove those from your niri config, or they'll cover the shell's wallpaper.

**Where images come from:** the folder `~/Pictures/Wallpapers` by default, including its subfolders (up to 4 levels deep).
- **Changing it:** type a path in the folder field (it applies a moment after you stop typing), or click **Browse** to pick one. Browse opens the portal's file chooser (the one picked on the Screen sharing page), or kdialog, zenity or yad when there's no portal; the button says **No file chooser** if none of them is installed. `~`, `$HOME` and paths relative to your home folder all work.
- **Feedback:** the field shows whether the folder was found and how many images it has. Supported formats are `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`, `.webp`, `.avif` and `.jxl`; the last three need `qt6-imageformats` (and `kimageformats` for AVIF/JPEG XL). File names with spaces or symbols like `#` and `%` are fine. Hidden files and folders are skipped, including the `._name.jpg` metadata files macOS leaves on USB drives and shares. On first start the first image found is used. With no images you get a plain background in the palette's color.

**Setting a wallpaper**, any of these:

- **Picker:** `Mod+W` (or `flamenco wallpapers`). Click a thumbnail; the shuffle button picks a random one.
- **Settings → Wallpaper:**
  - change the folder
  - choose where the grid switcher opens under **Switcher → Placement**: by the bar, in the screen center or from the bottom center
  - choose the transition and its duration, and preview it with **Try it**:
    - *Mosaic*: tiles bloom out from the center
    - *Ripple*: a circle led by rings
    - *Sweep*: a diagonal band with a glowing edge
    - *Blinds*: staggered slats
    - *Circle*, *Wipe*, *Focus* (sharpens out of a blur), *Fade*
    - *Mix*: a random one each time
  - set the fill mode (*Crop*, *Fit*, *Stretch*)
  - turn on cycling every N minutes
- **Command line:**
  ```sh
  flamenco wallpaper set ~/Pictures/Wallpapers/sunset.jpg
  flamenco wallpaper random
  flamenco wallpaper next
  flamenco wallpaper              # print the current wallpaper
  ```
- **Settings file:** `wallpaper.current` in `~/.config/flamenco/settings.json`.

**A different wallpaper on each screen:** turn on **Settings → Wallpaper → Screens → A different wallpaper on each screen**.
- **Picking:** the picker (`Mod+W`) then sets the wallpaper of the screen it's open on, and its **All screens / This screen** switch flips the mode.
- **Settings page:** shows each screen's wallpaper, with **Pick below** to choose one from the library and **Use main** to go back to the shared one.
- **Shuffle and cycling** give every screen a different image.
- **Colors from your wallpaper** follow the first screen's.
- **Command line:** `flamenco wallpaper set PATH --screen DP-1`.

Each wallpaper is drawn twice: once on your workspaces, and once blurred and dimmed in niri's *backdrop*, which you see behind the workspaces in the overview and between them while switching. The niri config's `layer-rule` puts that second copy in the backdrop. It also appears blurred on the lock screen.

**Wallhaven:** the picker's **Wallhaven** tab browses [wallhaven.cc](https://wallhaven.cc).
- **Searching:** search and sort by top, latest, random or relevant. Results are safe-for-work only, and at least as large as the screen.
- **Picking:** click an image to download it into `wallhaven/` in your wallpaper folder and set it.

**Colors from your wallpaper:** pick *From wallpaper* in **Settings → Appearance → Palette**. This needs `matugen`. The palette is regenerated whenever the wallpaper changes, and it flows through to your Qt and GTK apps too.

### Themes

Theming has two layers: the **shell palette**, which colors the shell itself, and **app theming**, which pushes that palette to your Qt and GTK applications.

#### Shell palette

In **Settings → Appearance**:

- **Color mode:** dark or light. **Switch automatically** changes it at sunset and sunrise (needs weather on, which knows your location) or on a schedule. Flipping it by hand lasts until the next switch.
- **Palette:** Flamenco, Material Design, Nocturne, Liquid Glass, Y2K, Frutiger Aero, Unity, Breeze, Catppuccin, Rosé Pine, Nord, Tokyo Night, Gruvbox, Everforest, Dracula, Kanagawa, Solarized, One Dark, Monochrome, or *From wallpaper*.
- **Accent:** keep the palette's accent, pick a swatch, or type any hex color. It recolors the whole shell, the window focus ring and your themed apps.
- **Layout:** Flamenco has one layout, an attached top bar with the launcher, a wallpaper button and numbered workspaces on the left, the clock in the center, media, the tray, system controls and power on the right, and a two-column control center, in a thin screen frame. Change each part on its own page (Bar, Dock, Launcher, Quick settings). **Settings → Reset → Desktop layout** brings the defaults back. Settings that used the earlier notch layout move to this one on upgrade; anything you changed by hand stays.
  - The start menu is a setting of its own: search on top, your apps, then your account, files, settings, lock and power. Turn it on in **Settings → Launcher → Start menu**.
- **Scrolling:** lists and pages scroll the standard way, with niri's scroll speed and direction; **Smooth scrolling** turns on Flamenco's gliding scroll with momentum. Things that move in steps (workspaces, volume, brightness, months) take one step per wheel notch, and a touchpad swipe adds up to one. Icons missing from your icon theme show a question mark.
- **Text:** a text color for the shell (the palette's, the accent, or any color; dimmer text is mixed from it), optionally for apps too, and the text cursor's color (accent, text or any color) in the shell's text fields, GTK apps and terminals.
- **UI icons** defaults to Google Material Symbols Rounded throughout the shell. Choose Filled or Outlined and adjust Icon weight under Advanced. Pick **Same as apps** to follow the theme in App Theming, or select another installed theme. Missing shell icons use the built-in symbols.
- **App Theming → Icon theme** defaults to **Google Material Design (Flamenco)**. This bundled GTK and Qt theme works without another icon pack. Apps can supply their own icons through hicolor. Choose any installed pack here. If you remove it, Flamenco uses Material until the pack is available again. **System & About → Reset → Icons** restores both icon defaults.
- **Transparency:** a **Whole UI** slider that scales everything at once, and one for each part: panels, the bar (and screen frame), notifications and pop-ups, switchers and the overview, the dock, desktop widgets and the Settings window. The bar, pop-ups and switchers follow the panels until you set them yourself. **Blur behind** (Hyprland) blurs what shows through.
- **Shape and surfaces:** flat Material 3 surfaces throughout the shell, plus corner roundness, shadows, dimming behind panels, and **Connect panels to the bar**. With that last one, quick settings, the calendar and the other panels grow out of the bar as one surface, with curved joins and no gap showing the wallpaper. It doesn't apply to the Islands bar style. Panels opened from the bar open on the same side as the widget you clicked: a clock in the right section opens the calendar on the right, and one in the center opens it under the clock.
- **Motion:**
  - **Speed:** for everything; 0% turns animations off.
  - **Style:** *Expressive* (springy, the default), *Smooth* (nothing overshoots), *Snappy* (quick and crisp) or *Minimal*. It changes every animation's easing at once.
  - **How panels open:** rise, fade, slide, zoom or none.
  - **How notifications arrive:** slide, fade or pop.
  - **Small effects:** the ripple where you click, and things growing under the pointer.
  - **Separate speeds** (including off) for panels, notifications, the bar, the workspace indicator, the dock, launcher results and the lock screen.
- **Typography:** interface and monospace fonts (Google Sans Flex and Google Sans Code by default), picked from dropdowns of installed fonts (system and `~/.local/share/fonts`) and shown in their own typeface, plus UI scale and a live preview.
- **Icons:** filled (the Material 3 Expressive look, the default) or outlined, and how heavy the strokes are.

From the command line, or bound to keys in niri:

```sh
flamenco theme list             # available palettes
flamenco theme catppuccin       # switch palette
flamenco theme dark             # or: light, toggle
```

Dark mode can also be toggled from a control-center tile, or at the top of **Settings → App Theming**. It's one setting wherever you change it, and GTK and Qt apps follow it:

- **GTK 4 / libadwaita, browsers and Flatpaks** can follow the system’s light or dark preference through the desktop portal.
- **Qt apps** using `qt6ct` or `qt5ct` reload their colors about three seconds later. KDE apps on Plasma's own platform theme are told to reload too.
- **Icon, GTK and Kvantum themes** switch to their dark or light variant when it's installed (`breeze` ↔ `breeze-dark`). Your choice in Settings stays the same.
- **Open GTK apps** can keep some of the old palette colors until you restart them: GTK reads `gtk.css` only when an app starts.

#### Qt and GTK apps

With app theming on, which is the default, the shell re-themes your apps every time the palette or an app-theming option changes. One-time setup:

1. For optional qtct integration, install `qt6ct` for Qt 6 or `qt5ct` for Qt 5. Skip these steps if your apps already use Breeze and you want to keep their current appearance. Flamenco defaults to Breeze for Qt and Adwaita for GTK/GNOME. The optional Automatic GTK setting uses `adw-gtk-theme` when installed.
2. Make sure `QT_QPA_PLATFORMTHEME=qt6ct` is set. The niri snippet does this, but it only takes effect after you log in again.
3. Open **Settings → App Theming** and press **Apply now** once.

**Flatpak apps** is on by default under **App Theming → General**. Apply the theme and restart open Flatpaks. Flamenco writes generated GTK 3 and GTK 4 styles to each installed app’s own configuration directory under `~/.var/app/APP_ID/config`. It uses the Qt 5/6 theme plugin available inside the sandbox, using qtct, KDE’s platform theme with **KDE color scheme** enabled, or Qt’s GTK 3 plugin with GTK 3 theming enabled. It selects that plugin through a per-app `QT_QPA_PLATFORMTHEME` override where no explicit choice exists. No sandbox filesystem permissions are added.

Apps with their own styling, an existing custom configuration or no compatible theme plugin may only follow the desktop light/dark preference. Host-only styles and files referenced by custom CSS or QSS must also be available in the runtime. To stop syncing, turn off **Flatpak apps** and apply the change. This removes Flamenco’s unchanged theme files and plugin selections while keeping custom files, edited files and other overrides. **Restore originals** and switching to GNOME or KDE defaults also remove the integration.

Options on that page:

| Group | Options |
|---|---|
| General | apply automatically, sync fonts, **icon theme**, **cursor theme** and cursor size (see below) |
| Stylesheet (Qt + GTK) | corner radius (match the shell or set your own), button style (soft / flat / outlined), scrollbars (thin / overlay / classic), accent selections and focus rings, surface contrast |
| Qt | on/off, **widget style**, **Kvantum theme** (when the style is Kvantum), generated stylesheet, KDE color scheme, custom QSS |
| GTK | on/off, **base GTK theme**, GTK 3, GTK 4 / libadwaita, extra styling, custom CSS |

**Other apps:** turn any of these on in **App Theming → Other apps**:

| App | What Flamenco writes | In the app's own config |
|---|---|---|
| kitty | `~/.config/kitty/flamenco-theme.conf` | `include flamenco-theme.conf`; open windows reload |
| Ghostty | `~/.config/ghostty/themes/flamenco` | `theme = flamenco` (your previous theme line is kept as a comment); open windows reload |
| Alacritty | `~/.config/alacritty/flamenco.toml` | added to `[general] import`; reloads by itself |
| foot | `~/.config/foot/flamenco.ini` | `include=…` at the top; new windows |
| Firefox | `~/.cache/wal/colors.json`, then `pywalfox update` | needs the pywalfox add-on and package |
| Discord | `flamenco.theme.css` in Vesktop's / Vencord's themes folder | turn it on in Vencord → Themes |
| Spotify | a `Flamenco` spicetify theme | `spicetify config` + `spicetify apply` |
| VS Code / VSCodium | a small `Flamenco` color theme extension | pick it once under Color Theme |

Terminals get a 16-color palette built from yours: red, green and yellow are the palette's error, success and warning colors; blue, magenta and cyan lean towards your accent. Each app's config is backed up before its first change, and **Restore originals** removes the line and the files again.

The bold options are dropdowns listing what's installed on your system. Press the refresh button on that page after installing new themes, or check from a terminal:

```sh
flamenco list-themes
```

**Cursor theme:** on niri, the pointer over your desktop and most windows is drawn by **niri itself**, from the `cursor { }` block in `~/.config/niri/config.kdl`. When you pick a cursor theme, Flamenco updates that block too:
- If there's no `cursor` block, it adds a marked one at the end of the file. If there is one, it changes only `xcursor-theme` and `xcursor-size`.
- It runs `niri validate` first and leaves the file alone if niri rejects the change.
- niri reloads the cursor immediately.
- It also sets the default cursor for X11 and XWayland apps.

Apps that were already open may keep the old cursor until you restart them. **Restore originals** puts back your previous cursor lines, or removes the block Flamenco added. It never touches the rest of your niri config.

The **Custom QSS** and **Custom GTK CSS** boxes are added after the generated stylesheet, so your rules win. They save when you click away or press `Ctrl+S`.

**When changes show up:**
- **GTK 4 / libadwaita apps** reload immediately.
- **GTK 3 and Qt apps** pick up changes when you restart them.

**Undo everything:** press **Restore originals**, or run `flamenco apps-theme --restore`. The first time Flamenco changes one of your own files, it saves a copy in `~/.local/state/flamenco/backup/`. It also records your previous gsettings values. Restore puts all of these back.

Files written:

| Toolkit | Files |
|---|---|
| Qt 5 / Qt 6 | `~/.config/qt{5,6}ct/colors/flamenco.conf` (full QPalette for active, inactive and disabled states)<br>`~/.config/qt{5,6}ct/qss/flamenco.qss` (generated stylesheet)<br>`qt{5,6}ct.conf` (palette, stylesheet, widget style, fonts, icons)<br>`~/.config/Kvantum/kvantum.kvconfig` (only when using Kvantum) |
| KDE apps | `~/.local/share/color-schemes/Flamenco.colors` and the color groups in `~/.config/kdeglobals` |
| Cursor | the `cursor { }` block in `~/.config/niri/config.kdl`, and `~/.local/share/icons/default/index.theme` |
| GTK 3 / 4 | `~/.config/gtk-{3,4}.0/gtk.css` (libadwaita and classic named colors, plus optional styling)<br>`settings.ini`<br>gsettings: `color-scheme`, `accent-color`, `gtk-theme`, fonts, icon and cursor themes |

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="troubleshooting"></a>

## Troubleshooting

> [!TIP]
> Start with `flamenco doctor` (or **Settings → System check**): it lists anything missing and gives the exact install command.

| Symptom | Fix |
|---|---|
| Icons show as words ("apps", "settings") | The icon font didn't load. Make sure `shell/assets/fonts/MaterialSymbolsRounded.ttf` exists in the installed shell (`flamenco doctor` checks for it) and restart the shell |
| Flatpak app shows missing glyphs or squares | Restart the app after updating Flamenco's fonts. For extra fonts installed in `~/.local/share/fonts`, open **Settings → Flatpak permissions**, select the app, and set **User fonts** to **Read** |
| Plain colored background, no wallpaper | `~/Pictures/Wallpapers` is missing or empty. Add images, or point **Settings → Wallpaper → Folder** at another folder (type a path, or use **Browse**). The icon next to the field shows whether the folder was found |
| Dark background on workspaces, wallpaper only visible while switching | A `layer-rule` with `place-within-backdrop` matches the desktop wallpaper. Only `flamenco-wallpaper` (the blurred backdrop copy) should be in the backdrop; don't add a rule for `flamenco-desktop` |
| Wallpaper hidden or flickering | Another wallpaper program or shell is running (`swaybg`, `swww`, DMS). Remove it from your niri config |
| niri says `duplicate node binds` | Move the Flamenco key lines into your existing `binds { }` block |
| Qt apps ignore the theme | `QT_QPA_PLATFORMTHEME` isn't `qt6ct`. Set it (the niri snippet does), log in again, and restart the app |
| SDL games have barely moving mouse input on Wayland | Flamenco sets `SDL_VIDEO_DRIVER=wayland` (SDL 3) and `SDL_VIDEODRIVER=wayland` (SDL 2) in the niri or Hyprland session config. Restart the compositor and Steam; already-running games are unaffected |
| Cursor theme doesn't change | Press **Apply now** in **Settings → App Theming** and check `~/.config/niri/config.kdl` for the `cursor { }` block. Restart apps that were already open |
| Bar widgets overlap or disappear on one screen | That screen's bar is compacting to fit. Remove widgets you don't need in **Settings → Bar** (or give that screen its own, shorter layout), lower **Thickness**/**Scale**, or move the bar to a longer edge |
| Dock never appears | Check **Show dock** in **Settings → Dock**. With auto-hide on, push the pointer against the bottom edge, or raise **Reveal edge**; on some VM displays the pointer can't reach the last few pixels |
| Display change left a blank screen | Wait 15 seconds; it reverts on its own. If you already kept it, restore `~/.local/state/flamenco/backup/niri-config.before-displays.kdl` |
| Screen sharing shows nothing to pick, or fails | Open **Settings → Screen sharing** and apply the compositor's portal: GNOME on niri, Hyprland on Hyprland. Restart apps that were already open |
| A shortcut does nothing | Check it in **Settings → Keyboard** and look at the status line for niri's error. `Mod+Shift+/` in niri shows what each key does. App shortcuts need the app's desktop file; try `flamenco launch <id>` in a terminal |
| Tray menu misplaced or not opening | Turn on **Settings → Bar → Native Qt menus** |
| **Black screen after logging in to niri** | Switch to a text console (`Ctrl+Alt+F3`), log in, and run `flamenco doctor`.<br>**In a virtual machine** this is almost always missing 3D acceleration: niri has no software renderer, so without it nothing is drawn. Turn on 3D in the VM settings (virt-manager: Video *VirtIO* with *3D acceleration*, and *OpenGL* on the Spice display; VirtualBox: *VMSVGA* with *3D acceleration*). The check *VM 3D acceleration* shows whether it's on.<br>**Otherwise:** if niri runs (`Mod+T` opens a terminal) but there's no bar or wallpaper, the shell didn't start. Check `flamenco logs` or run `flamenco run --fg` |
| The shell crashes on start | Run `flamenco run --fg` and read the error. The crash report is under `~/.cache/quickshell/crashes/` |

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="reference"></a>

## Reference

### The `flamenco` command

<details>
<summary>Show every command</summary>


```
flamenco run [--fg]             start (daemonized unless --fg)
flamenco kill | restart
flamenco launcher | control | notifications | calendar | wallpapers | power
flamenco settings [page]        appearance, apps, bar, dock, windows, workspaces, edges, displays, screenshots,
                                defaults, autostart, flatpak, wallpaper, notifications, launcher, lock, clock, about
flamenco lock
flamenco volume up|down|mute|mic-mute|set N
flamenco brightness up|down|set N
flamenco brightness kbd up|down|set N|toggle   # keyboard backlight; no argument prints it
flamenco media toggle|next|previous
flamenco wallpaper [set PATH | random | next] [--screen NAME]
flamenco theme PALETTE | dark | light | toggle | list | apply-apps
flamenco apps-theme --json SPEC | --restore
flamenco pick folder|image [START]   # choose a folder or an image with the portal file chooser
flamenco greeter status | sessions | apply --json SPEC | greetd --json SPEC | enable   # login screen
flamenco fingerprint status [--json] | enroll FINGER | delete FINGER|all   # fprintd fingerprints
flamenco widgets [edit|done|toggle]   # arrange desktop widgets
flamenco assistant                    # the AI assistant
flamenco record start|toggle [screen|region] | stop | status   # screen recording
flamenco ddc list | set BUS PERCENT   # external monitor brightness
flamenco keys [show | --json]         # every key binding; show: the cheat sheet
flamenco pick-color                   # pick a color on screen, copied as #rrggbb
flamenco updates [--json]             # waiting package updates
flamenco notepad                      # the notepad
flamenco calendar events [--refresh]  # calendar events as JSON
flamenco ai providers | models P | test P | ask TEXT… | key set|delete P   # AI connections
flamenco net list | get UUID | set UUID --json SPEC | up|down|delete UUID | add-ethernet | add-wifi --json SPEC   # Wi-Fi and wired connections
flamenco portals get | restart | apply --json SPEC
flamenco fonts [--json]
flamenco sound themes | play EVENT | find EVENT
flamenco firewall status [--json] | apply --json SPEC | load | load-firewalld
flamenco keyring get | use gnome|kde|default | start | cleanup
flamenco power logind get | apply --json SPEC | reset
flamenco keyboard get | defaults | functions | layouts | apply --json SPEC
flamenco pointer get | apply --json SPEC
flamenco launch APP_ID
flamenco display list | apply --json SPEC | save --json SPEC | fallback
flamenco compositor get | apply --json SPEC   gaps, focus ring, corners, cursor, named workspaces
flamenco screenshot [region|screen|window] [--delay N] [--no-save] [--pointer|--no-pointer]
flamenco defaults get | set CATEGORY APP_ID
flamenco autostart list | set ID on|off | add APP_ID | add-command NAME CMD | remove ID | run
flamenco flatpak list | info APP | set APP --json CHANGES | reset APP
flamenco about [--json]
flamenco list-themes [--json]   installed icon / cursor / GTK / Qt-style / Kvantum themes
flamenco ipc TARGET FUNCTION [ARGS...]
flamenco doctor [--json]
flamenco niri-config
```

</details>

### Settings file

All settings live in `~/.config/flamenco/settings.json`. The shell watches the file, so edits made by hand apply immediately. Deleting the file resets everything to defaults on the next start.

### Repository layout

```
bin/flamenco                 CLI: launcher, IPC client, Qt/GTK theme generator
shell/shell.qml              root: modules + IPC handlers
shell/Commons/               Theme (tokens + motion curves), Settings (JSON), Palettes, ColorGen, Paths
shell/Services/              Niri, Audio, Brightness, Network, BluetoothState, Power, Media, Notifs,
                             Wallpapers, Weather, Apps, SystemStats, Time, Toggles, Panels, AppTheming,
                             Compositor, Edges
shell/Widgets/               F* component library (buttons, switch, slider, dropdown, tiles, ripple, OverlayPanel…)
shell/Modules/               Bar, Background, ControlCenter, Launcher, Notifications, OSD, Lock,
                             Session, Calendar, WallpaperPicker, Dock, Edges (hot corners), Settings
data/                        desktop entry and icon for Flamenco Settings
packaging/arch/              PKGBUILD and a makepkg-free build script
packaging/fedora/            RPM spec and its build script
tools/qmlcheck.py            static QML checks
tools/screenshots.sh         regenerates docs/screenshots/
tools/readme-assets.py       draws the README artwork in docs/assets/
tools/gen-sounds.py          synthesizes the bundled sound theme in data/sounds/flamenco
```

<a id="development"></a>

### Development

`tools/qmlcheck.py` runs static checks over the QML without needing Qt (unknown types, unbalanced braces, and the `Behavior` patterns that crash Qt 6.12). Run it before building a package.

`tools/screenshots.sh` regenerates the README screenshots in `docs/screenshots/`. Run it inside a niri session with the shell running; it needs `grim`, and `notify-send` for the notification shots. It opens each panel in turn, captures it, and puts your palette and color mode back when it's done.

`tools/readme-assets.py` draws the README banner and palette cards (`docs/assets/*.svg`, dark and light) from `shell/Commons/Palettes.qml`. Re-run it after changing a palette.

<p align="right"><a href="#top">⬆️ Back to top</a></p>

<a id="features"></a>

## Features

#### On the desktop

| | |
|---|---|
| **📊 Bar** | On any screen edge, tucked into any of the **four corners** (just around its widgets), or **freeroam**: a floating bar you drag anywhere by its grip. Its **length** (edge to edge, or just around its widgets at the start, middle or end of the edge), how the **widgets** sit (spread to the ends and middle, or packed together at the start, center or end) and the **icon size** are all in Settings → Bar. Eight styles, picked from previews: islands, floating, attached, framed (a solid bar with each group as a pill), notches (each group a tab growing out of the screen frame, and the panels out of the tabs), capsule (one pill hugging the widgets, centered), minimal (no bar, a soft shade behind the widgets) and outline (see-through, outlined); with its thickness, distance from the edge, corner radius, widget spacing, outline and shadow. **Placement** moves the app indicators (system tray), start button, active window and clock (or, with **Show all**, any widget) left, center or right in one click. Bar items share one set of measurements, so they sit the same distance from the bar's edges on every side in every style, on any screen edge (left/right give a vertical bar). It can **hide**: auto-hide until the pointer reaches the edge, hide while windows are open on the workspace, or by hand with a shortcut or `flamenco bar toggle`. Widget styles: workspaces as numbers (the default; **Settings → Bar → Workspace numbers** turns them off), pills, dots or each workspace's app icons; CPU/RAM/temperature as numbers, ring gauges or rings alone; the battery in ten themes (battery shape, capsule, outline, cells, upright, ring, symbol, dot, line or text) with accent, by-level or plain colors, a low-battery level, blinking and a charging animation, picked from live previews in **Settings → Bar → Battery**; the clock inline, stacked (time over date) or time only, aligned and placed where you like; separators between groups. The default is the attached style. Widgets are reorderable: launcher, niri workspaces (compact gliding indicator), active window (click for a window menu), a taskbar of running apps (right-click for the same menu), clock, media (spinning cover art), system tray, CPU/RAM, keyboard layout, network, Bluetooth, volume, a microphone indicator (shows while an app records, also while muted or always if you like; as an icon, a privacy dot, a pill with the app's name, a ring or text; click to mute), brightness, battery, notifications, weather, a clipboard history button (search, copy again, delete entries or clear it all; Flamenco records text and images with cliphist), power |
| **🔔 App indicators** | StatusNotifierItem / libappindicator tray with themed menus (submenus, check/radio items), tooltips, attention pulse, optional hiding of passive icons, overflow drawer. Native Qt menus available as a setting |
| **🎛️ Control center** | The default **Pills** style has compact toggles and separate slider values. **Grid** offers editable tiles in two columns (you, settings/lock/power, volume and brightness sliders, Wi-Fi, Bluetooth, sound output and microphone, VPN, disk usage, color picker, keep awake, quick capture, do not disturb, power profile, night light, dark mode, recording, desktop widgets, the app mixer, screen time). **Press and hold** to arrange it: remove a tile, make it half or full width, drag it elsewhere, add widgets, ✓ to keep. Or the **Cards** / **Classic** styles: Volume, mic, screen, external-monitor and keyboard brightness sliders, and an **app mixer**: each app's volume and mute, which speaker or headset it plays on, a browser's tabs one by one, apps recording, optionally up to 150% (also in the volume panel and Settings → Sound). Tiles for Wi-Fi, Bluetooth, DND, night light, caffeine, power profile, VPN, dark mode, screen recording and desktop widgets: pick, reorder and lay them out in **Settings → Quick settings**, which also sets where the panel opens and its width. Wi-Fi, Bluetooth, audio-device and **night light** pages slide in. **Night light** (also its own Settings page): warmth, dimming, and a schedule (sunset to sunrise, or set times) that fades in and out over the minutes you choose; turning it on or off by hand holds until the next scheduled change. A compact media player spans the bottom row. Choose Pills, Grid, Cards or Classic in Settings → Quick settings |
| **🔔 Notification center** | Shown by Flamenco, or by **mako** (Settings → Notifications), which Flamenco runs with a config made from your theme (colors, font, corners, position, timeout) and keeps in step with Do Not Disturb. |
| **🔔 Flamenco's notifications** | A drop-down under the bar, or a **shade**: a full-height sheet from the left or right (or whichever side the bell is on) with the date and time, the month, and notifications grouped by app, with Do not disturb and Clear. Move the bell to the left, center or right of the bar in **Settings → Notifications** |
| **🔀 App switcher** | Choose CardPaper, Cards, Compact, or List in Settings → App switcher. Hold Alt and press Tab to move forward or Shift+Tab to move back. Release Alt to switch. Arrows, Enter, Esc and clicks work too. Use `flamenco switcher next\|prev` from scripts. |
| **🔭 Overview** | Optional GNOME-style overview (**Settings → Overview**): search apps, this screen's workspaces along the top (drop a window on one to move it), its windows in a grid, and a dash. Opens from the start button, a hot corner, a shortcut, or by tapping Super on its own |
| **🔍 Launcher** | Flamenco Launcher opens from the bottom edge with an app-drawer rise animation. Connect panels to the bar and Frame the screen are on by default. With the frame on (6 px wide with a 15 px corner radius), the launcher curves into its bottom edge. Browse apps alphabetically or type in the bottom search field to find apps, open windows, settings and session actions. `=` calculator, `>` run command, `;` clipboard history (cliphist) |
| **💬 Notifications** | Built-in daemon: popups with timeout bar, swipe to dismiss, actions, DND. History persists across restarts |
| **🔎 Launcher search** | Typing finds apps, **open windows** (Enter switches), **Flamenco's settings** (Enter opens the option), **session actions** (lock, suspend, hibernate; log out, restart and shut down via the power menu) and offers a **web search** (DuckDuckGo, Google, Bing, Brave, Startpage or Ecosia). **/** searches files and folders in your home folder (plocate, fd, or a quick walk). **Pinned apps** (Alt+P or right-click) come first; a **grid view** shows apps by category until you type (Settings → Launcher → Search) |
| **🧩 More bar widgets** | Caps Lock / Num Lock, network speed, disk usage, graphics card (usage, temperature), VPN (click to toggle), the line of the song being sung (synced lyrics from lrclib.net), spacers, and **custom widgets** from your own commands (plain text or waybar-style JSON, with click commands). What scrolling and middle / right clicks on the empty bar do; hide it during the overview; an auto-hidden bar shows for a moment on a workspace switch |
| **🏝️ Desktop extras** | A right-click menu on the desktop; a **Dynamic island** (what's playing, the lyric line, notifications, volume and brightness; floating in any of six spots or in the bar; hover it for a bigger pill with the cover, a seek bar and controls); a **task manager** (search, sort, end or kill processes); session menu countdown, hibernate, firmware setup, switch user and number keys; **hooks** (your commands on wallpaper, mode, color, lock, unlock and startup changes); **What's new** after an update; **Ask which browser** for links; Wi-Fi as a **QR code** (and `qr text` in the launcher); tmux / zellij sessions in the launcher (**@**) |
| **🌍 Region & Language** | **Flamenco in Spanish** (or English; more languages are a catalog away, see docs/translating.md), with day and month names in the language. The system's language, and formats from another region (dates, numbers, measurements, paper, money) with localectl; turning on a language that isn't set up yet; the shell's date style (28 October, October 28 or 2026-10-28) and the first day of the week in its calendars |
| **🎨 Palettes** | Get themes → Palettes: the 47 color themes of DMS's theme registry (Catppuccin, Nord, AMOLED Noir…), each turned into a Flamenco palette for dark and light, next to the built-in ones in Appearance |
| **📏 Rules** | **Window rules** (Settings → Windows): per app and title, open floating or tiled, at a size (px or %), maximized or fullscreen, on a screen or named workspace, see-through, hidden from screen sharing; written as niri (or Hyprland) window rules. **Notification rules** (Settings → Notifications → App rules): per app and words, never pop up or pop up even in Do Not Disturb, silent, change the urgency, how long it stays (or until dismissed), keep out of history |
| **🔐 Password dialog** | Flamenco's own polkit agent: when an app (or Flamenco) needs your password to change the system, a dialog in the shell's look, over a dimmed desktop, with the app's message, a wrong-password shake, and fingerprint when polkit is set up for it. Settings → Power → Password dialog (it says if another agent is running instead) |
| **💬 Toasts** | A small pop-up for a moment when Caps Lock or Num Lock, the keyboard layout, the power profile, Wi-Fi, Bluetooth, Do Not Disturb, night light, keep awake or dark mode change; at the top, middle or bottom, each kind on or off (Settings → Notifications → Toasts) |
| **🪫 Battery warnings** | A notification at the low level (20%) and a critical one (10%, through Do Not Disturb), with the time left; optionally suspend, hibernate or shut down when it's nearly empty, after a minute's warning that plugging in cancels (Settings → Power) |
| **🔌 Devices** | GNOME-style pop-ups when a drive or an accessory is plugged in or taken out (USB sticks, external disks and SD cards; keyboards, mice, phones, cameras, headsets…), at their own spot on the screen. Drives show their label and get **Open** (mounted and shown in the file manager) and **Eject** (safe to pull out); hubs and the computer's own devices stay quiet, even after sleep. On or off, where, which kinds, removals, sound and timeout in **Settings → Notifications → Devices**; `flamenco devices watch` prints the events |
| **📢 OSD** | Volume, screen brightness, keyboard backlight and mic popups |
| **☁️ Online Accounts** | Settings → Online Accounts: sign in to iCloud, Nextcloud, Fastmail or any CalDAV server with an app password and pick calendars (passwords stay in the keyring), or add Google and Outlook calendars from their private ICS addresses, with step-by-step help. Events show in the dashboard, the desktop calendar and the up-next widget |
| **🧘 Digital wellbeing** | Screen time per app, counted while you're active and kept only on this computer: the week as bars (and earlier weeks), the most used apps for the day, week or month, a daily **limit** per app (a notification when it's reached) and break reminders. In the dashboard's Wellbeing page, Settings → Digital wellbeing and a quick settings tile |
| **🗓️ Dashboard** | Quick settings includes System, Weather, Wellbeing and Media. Choose Compact or Hub under Clock & Weather. The bar clock opens the calendar and notifications; right-click it for Quick settings. |
| **📈 Performance** | Opens from the CPU/RAM widget: CPU history, load and frequency, temperatures from every sensor, memory and swap, disks, network speed, top processes |
| **📌 Dock** | Optional. **Classic** (your apps), **Panel** style (also a start button, the overview, a clock and the weather as pills, with dots under running apps) or **Unity** (Ubuntu Unity's launcher: along the whole edge, the Dash button first, apps on tiles lit in their icons' colors, white pips for open windows and an arrow for the one in front). Bottom, left or right edge; pinned and running apps, magnification, auto-hide, app names on hover, running indicators, and its size, spacing, background and corners |
| **🧩 Desktop widgets** | Clock, weather, system stats, now playing, calendar (with your events), notes, **up next** (coming events), **greeting**, **photo frame** (a picture or a wallpaper slideshow), **battery**, **network**, **app shortcuts** an audio **visualizer**, and compact clock, weather, system graph, player and **timer** tiles on the desktop, under your windows. Drag them in from a sidebar opened from quick settings; move, resize or remove them; card, glass or bare style |
| **✨ AI assistant** | A chat panel for Claude, OpenAI, Gemini, OpenRouter, or a local model in LM Studio or Ollama. Set up in **Settings → AI**; keys stay in your keyring |
| **🛡️ Download safety** | Settings → Antivirus reports ClamAV, Bubblewrap and virus-definition health, and lets you update definitions. UI downloads are scanned offline in an isolated sandbox; missing or stale scanners block installs, clean results require explicit confirmation, and theme scripts are blocked by default. Third-party plugins are disabled and are not loaded |
| **🖼️ Wallpaper** | A cover-flow switcher (3D carousel over the blurred picture, with its colors, search, shuffle and Wallhaven; or the classic grid). Animated transitions (Mosaic, Ripple, Sweep, Blinds, Circle, Wipe, Focus, Fade, or Mix) with soft edges and an accent glow, a blurred copy behind niri's overview, picker grid, auto-cycle, colors from wallpaper (matugen). **Live wallpapers**: videos (mp4, webm, mkv, mov) and GIFs in your folder play on the desktop, pausing in the Power saver profile or behind windows if you like; the **KDE Store** tab browses the store's Plasma wallpapers (the biggest picture, without a logo when there's a choice, saved to `kde-store/`); the switcher's **Live** tab finds more on Wikimedia Commons (no key), Pexels or Pixabay (free API keys), or downloads any link (`flamenco live`) |
| **🔒 Lock screen** | The built-in Flamenco lock with PAM password or **fingerprint** (enroll fingers in Settings), blurred wallpaper that clears as you unlock, media controls, auto-lock on idle and a screen-off timer (each with its own time on battery and plugged in), and idle sleep that suspends, hibernates or both. It can also hand off to a command such as `hyprlock` |
| **👋 Session** | The desktop fades in as you log in and fades out before logging out, restarting or shutting down. A welcome screen and a goodbye screen are off by default; turn each one on here. Log out Flamenco's way or with niri's own "Exit niri?" prompt. The bar, dock and desktop widgets can also slide in one after another after logging in, at the speed you set (**Settings → Lock & Login → Session**) |
| **🚪 Login screen** | Set up **Flamenco Greeter** (greetd) from Settings: wallpaper, blur and dim, fonts, the session picker, user list and power buttons, in the shell's palette. Edits greetd itself too: greeter, VT and auto-login |
| **⚡ Power menu** | Lock, suspend, log out, restart, shut down. Keyboard navigation; log out, restart and shut down must be held for 0.5 seconds |
| **✨ Login & logout animations** | For the welcome and goodbye screens: Fade (the default), Bloom, Curtain, Blinds or Zoom over your blurred wallpaper with a greeting; separate choices for login and logout, with previews |

#### Windows, input & displays

| | |
|---|---|
| **🪟 Windows & Layout** | Gaps, edge margins, new-window width, column centering, corner radius, focus ring and border (colors follow the theme or your own), shadows, focus follows mouse, pointer warping, cursor hiding; written to the niri or Hyprland config |
| **🗂️ Workspaces** | Named workspaces pinned to a screen, switch back and forth, and bar switcher options: hide empty, scroll to switch (or reversed), window count |
| **↖️ Screen edges** | Hot corners on every screen: overview, launcher, control center, notifications, dashboard, power menu, settings, screenshot, workspace up/down or lock, with an adjustable delay and size |
| **📷 Screenshots** | niri's own area / screen / window screenshots (grim + slurp on Hyprland) from Settings, the keyboard or `flamenco screenshot`: pointer on/off, save to disk or clipboard only, delay, file name |
| **⌨️ Keyboard** | Layouts, variants, layout switching, Caps Lock / Compose, key repeat, and shortcuts that open apps, run commands, call Flamenco functions or niri actions. Keys are recorded or typed, and per-shortcut or full resets to the defaults are available. Written to niri's config |
| **🖱️ Mouse & Touchpad** | Pointer speed, flat or adaptive acceleration, scroll speed, natural scrolling, left-handed, tap to click, disable while typing; written to the niri or Hyprland config |
| **🖥️ Displays** | Per-display resolution, refresh rate, scale, orientation (rotate and flip) and VRR; drag-to-arrange layout; live apply with 15-second auto-revert; saved to niri's or Hyprland's config. On Hyprland, create named headless displays with a chosen resolution and refresh rate. Turns the laptop screen back on if every screen would otherwise be off |

#### System

| | |
|---|---|
| **🌐 Network & VPN** | Wi-Fi and wired connections edited right in Settings (addresses, DNS, security, MAC, metered…), or in your own network app if you prefer, plus NetworkManager VPNs (WireGuard, OpenVPN) |
| **🔊 Sound** | **Audio visualizer** (cava), one look for the bar, the desktop widget and the dashboard: six styles (bars, mirror, wave, LED dots, radial, peaks with falling caps), five color themes (accent, palette, rainbow, fire, plain), four animations (smooth, snappy, bouncy, gravity), detail and frame rate, with a live preview; and **big on the desktop**: a band across the screen under your windows (bottom, middle or top, its height and opacity) while something plays. Pick an installed sound theme (shared with GTK, GNOME and KDE apps), notification, volume and brightness sounds, output/input devices |
| **🔑 Keyring** | Choose a preferred keyring for Flamenco startup. Shows what's running and whether it unlocks at login |
| **🛡️ Firewall** | Detects ufw or firewalld: turn it on/off, default policies or zones, add/remove ports, services and rules (applied with one sudo prompt) |
| **🖥️ Screen sharing** | Uses GNOME screen sharing on niri, and Hyprland's and Umbriel's own portals there. Pick the file picker separately: GNOME, or KDE everywhere but niri |
| **🖨️ Printers** | CUPS: start and enable the service, set the default printer, print test pages, manage the queue |
| **🕒 Date & Time** | Time zone (search, or **automatic**: follows where you are), keeping the clock synced (systemd-timesyncd) with your distribution's time servers or your own (host names or IPs), setting the time by hand, 24-hour time. System changes ask for your password in a terminal; automatic time zone sets up a polkit rule once so administrators can change just the time zone without one |
| **🔋 Power** | Power profiles, sleep on/off, idle suspend (battery / plugged in), lock before sleep, lid actions (battery / plugged in / docked) and the power button |
| **🩺 System check** | Runs `flamenco doctor` in Settings, shows what's missing and gives the exact `pacman` command |
| **ℹ️ About** | OS, hardware, memory, disk, kernel, compositor, Quickshell and package counts, with a copy button for bug reports |

#### Look & apps

| | |
|---|---|
| **⚙️ Settings app** | Its own window (`flamenco settings`), a search pill with your avatar (opens **Users**: your picture, full name and password, and the other accounts: add one (name, user name, administrator or not, login shell, extra groups), remove, make administrator, set their password; anything needing root or a password opens a terminal), then the pages as grouped cards, each with a pastel icon and a line on what it's for; the page on a rounded panel with a large title, accent section names and segmented rows; back / forward (`Alt+←/→`) and maximize in the title bar, and a search box (`Ctrl+F`) that finds any setting, opens its page and points it out. A narrow window shows the list and the page in turn. Every change applies live |
| **🎨 App theming** | **Color scheme:** Flamenco (your palette), or **GNOME defaults** / **KDE defaults**, which take Flamenco's colors back out of GTK, GNOME and KDE settings (your own files come back) for when you use that desktop; `flamenco apps-theme --reset gnome` does the same from a terminal in GNOME or Plasma. Qt 5/6 (qt5ct/qt6ct palette and generated QSS stylesheet, KDE color scheme) and GTK 3/4 (libadwaita color overrides plus optional styling), with stylesheet options and custom QSS/CSS in Settings. **Cursor color:** a recolored copy of your cursor theme in the accent or any color (`flamenco-cursor-RRGGBB` in ~/.local/share/icons; the fill is tinted, the outline kept readable) |
| **⬇️ Get themes** | Like KDE's "Get New…", in one place (**Settings → Get themes**): search the [KDE Store](https://store.kde.org) for icon themes, cursors, GTK themes, color schemes and wallpapers, and [Fontsource](https://fontsource.org) for fonts; install with one click, then **Use** it. Downloads are https only and checked against the store's checksum, unpacked in a private folder first (no files or links outside it), and installed into your home folder only; **Remove** takes away exactly what was installed. From a terminal: `flamenco get search icons papirus`, `flamenco get install icons ID`, `flamenco get list` |
| **📦 Default apps** | Browser, file manager, email, text editor, images, video, music, PDF, archives and terminal, written to `mimeapps.list` |
| **🚀 Auto-start** | XDG autostart entries: turn them on or off, add apps or plain commands; Flamenco runs them at login unless systemd already does |
| **🔐 Flatpak permissions** | Per-app overrides for files and folders, network, display, sound, devices and features: app default, allow, read-only or deny |
