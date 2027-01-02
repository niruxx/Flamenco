<a id="top"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
  <img alt="Flamenco Shell: a desktop shell for Umbriel, niri and Hyprland, built with Quickshell" src="docs/assets/banner-dark.svg" width="100%">
</picture>

<p align="center">
  <a href="#getting-started">Install</a> ·
  <a href="#gallery">Gallery</a> ·
  <a href="#palettes">Palettes</a> ·
  <a href="docs/guide.md">User guide</a> ·
  <a href="docs/guide.md#troubleshooting">Troubleshooting</a>
</p>

**Flamenco Shell** brings a bar, launcher, control center, notifications and lock screen to Wayland compositors. [Umbriel](docs/guide.md#umbriel-sway-mango) is the primary one. [niri](https://github.com/YaLTeR/niri) and [Hyprland](https://hyprland.org) are supported too, and there is new, not yet widely tested support for [Sway, Scroll, Mango and labwc](docs/guide.md#umbriel-sway-mango). It runs on [Quickshell](https://quickshell.org) and includes a Settings app for both the shell and your compositor.

The default layout puts the launcher, a wallpaper button and numbered workspaces on the left, the clock in the middle, and media, system controls and power on the right. Open Settings to move the bar to another edge or change its widgets.

Contributions made with AI and LLMs are welcome. Read the [AI usage policy](docs/ai-usage.md) and [pre-merge regression checklist](docs/regression-tests.md).

Flamenco releases monthly. The January 2027 release is **1.1.2027**. Arch and Fedora packages use epoch 3 so upgrades from 12.2026 and 12.1.2027 sort correctly.

## Getting started

Install Quickshell, Python 3 and your compositor. Flamenco bundles its fonts and icons. See the [dependency list](docs/guide.md#getting-started) for optional features such as Wi-Fi controls, clipboard history and live wallpapers.

**Fedora 45:** The default repositories ship a Quickshell 0.2.1 snapshot that crashes when Flamenco loads its settings. The Flamenco RPM requires Quickshell 0.3 or newer. Follow the [installation guide](docs/guide.md#getting-started) to enable the `errornointernet/quickshell` COPR before installing.

From the repository root, install to `~/.local` and check your setup. Make sure `~/.local/bin` is on your `PATH`.

```sh
make install
flamenco doctor
```

On Arch Linux, you can build the package instead with `(cd packaging/arch && makepkg -si)`.

**Preview your compositor configuration before applying it.** The install commands back up and replace your existing configuration. Biri uses a separate profile. If you maintain your own config, use the preview to choose which bindings and startup commands to add.

| Compositor | Preview | Install configuration |
| --- | --- | --- |
| [Umbriel](docs/guide.md#umbriel-sway-mango) (recommended) | `flamenco umbriel-config --print` | `flamenco umbriel-config` |
| [Biri](docs/guide.md#biri) | `flamenco biri status` | Choose **Flamenco (Biri)** in Flamenco Greeter |
| [niri](docs/guide.md#getting-started) | `flamenco niri-config --print` | `flamenco niri-config` |
| [Hyprland](docs/guide.md#hyprland) | `flamenco hyprland-config --print` | `flamenco hyprland-config` |
| [Sway](docs/guide.md#umbriel-sway-mango) | `flamenco sway-config --print` | `flamenco sway-config` |
| [Scroll](docs/guide.md#umbriel-sway-mango) | `flamenco scroll-config --print` | `flamenco scroll-config` |
| [Mango](docs/guide.md#umbriel-sway-mango) | `flamenco mango-config --print` | `flamenco mango-config` |
| [labwc](docs/guide.md#umbriel-sway-mango) | `flamenco labwc-config --print` | `flamenco labwc-config` |

Log out and start your compositor session. The generated configuration starts Flamenco automatically. Run `flamenco setup` to reopen the setup wizard.

## Using the shell

With the supplied bindings, press **Mod + Space** to launch an app or **Mod + Comma** to open Settings.

| Shortcut | What you can do |
| --- | --- |
| `Mod+A` | Open the control center to change networks, audio and brightness. |
| `Mod+N` | Review notifications and clear old ones. |
| `Mod+W` | Pick a wallpaper and preview it on your desktop. |
| `Mod+Shift+/` | Search the shortcuts in your compositor configuration. |

[All shortcuts](docs/guide.md#using-the-shell) · [System settings](docs/guide.md#system-settings) · [Input and displays](docs/guide.md#input-and-displays) · [Desktop and apps](docs/guide.md#desktop-and-apps)

## Palettes

Choose from **19 built-in palettes** in **Settings → Appearance**. Each has a dark and a light variant. Pick a custom accent or install `matugen` and select **From wallpaper** to update the colors whenever your background changes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/palettes-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/palettes-light.svg">
  <img alt="Built-in Flamenco palettes with surface and accent colors" src="docs/assets/palettes-dark.svg" width="100%">
</picture>

[Dark previews](docs/assets/palettes-dark.svg) · [Light previews](docs/assets/palettes-light.svg) · [Wallpaper and app theming](docs/guide.md#wallpapers-and-themes)

## Gallery

Captured on niri at 1600 × 900 with the default layout and a custom wallpaper.

<p align="center">
  <img src="docs/screenshots/desktop.png" alt="The Flamenco desktop" width="100%">
</p>

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/screenshots/launcher.png" alt="Launcher"><br><b>Launcher</b></td>
    <td width="50%" align="center"><img src="docs/screenshots/control-center.png" alt="Control center"><br><b>Control center</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/notification-center.png" alt="Notification center"><br><b>Notification center</b></td>
    <td align="center"><img src="docs/screenshots/notification-popups.png" alt="Notification popups"><br><b>Notification popups</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/calendar.png" alt="Dashboard with clock and calendar"><br><b>Dashboard</b></td>
    <td align="center"><img src="docs/screenshots/wallpaper-picker.png" alt="Wallpaper picker"><br><b>Wallpaper picker</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/power-menu.png" alt="Power menu"><br><b>Power menu</b></td>
    <td align="center"><img src="docs/screenshots/control-center-light.png" alt="Control center in light mode"><br><b>Light mode</b></td>
  </tr>
</table>

<details>
<summary>Explore 12 Settings pages</summary>

<table>
  <tr>
    <td width="33%" align="center"><img src="docs/screenshots/settings-appearance.png" alt="Settings: Appearance"><br><b>Appearance</b></td>
    <td width="33%" align="center"><img src="docs/screenshots/settings-app-theming.png" alt="Settings: App theming"><br><b>App theming</b></td>
    <td width="33%" align="center"><img src="docs/screenshots/settings-bar.png" alt="Settings: Bar"><br><b>Bar</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/settings-windows.png" alt="Settings: Windows & layout"><br><b>Windows & layout</b></td>
    <td align="center"><img src="docs/screenshots/settings-workspaces.png" alt="Settings: Workspaces"><br><b>Workspaces</b></td>
    <td align="center"><img src="docs/screenshots/settings-edges.png" alt="Settings: Screen edges"><br><b>Screen edges</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/settings-keyboard.png" alt="Settings: Keyboard"><br><b>Keyboard</b></td>
    <td align="center"><img src="docs/screenshots/settings-displays.png" alt="Settings: Displays"><br><b>Displays</b></td>
    <td align="center"><img src="docs/screenshots/settings-screenshots.png" alt="Settings: Screenshots"><br><b>Screenshots</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/settings-defaults.png" alt="Settings: Default apps"><br><b>Default apps</b></td>
    <td align="center"><img src="docs/screenshots/settings-autostart.png" alt="Settings: Auto-start"><br><b>Auto-start</b></td>
    <td align="center"><img src="docs/screenshots/settings-flatpak.png" alt="Settings: Flatpak permissions"><br><b>Flatpak permissions</b></td>
  </tr>
</table>

</details>

## Documentation

- [User guide](docs/guide.md) covers installation, shell controls and settings.
- [Command reference](docs/guide.md#reference) lists CLI commands and configuration paths.
- [Login screen](docs/greeter.md) explains how to set up the optional greeter.
- [Development](docs/guide.md#development) and [translation guide](docs/translating.md) cover working from source.
