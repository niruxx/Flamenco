#!/usr/bin/env python3
"""Regenerate the checked-in XDG theme from the bundled font (requires fontTools)."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/icons/Flamenco-Material"
FONT = ROOT / "shell/assets/fonts/MaterialSymbolsRounded.ttf"

# Freedesktop names, including common GTK and Qt aliases.
ICONS = {
    "Actions": {
        "document-new": "note_add", "document-open": "folder_open",
        "document-open-recent": "history", "document-save": "save", "document-save-as": "save_as",
        "document-print": "print", "document-properties": "article", "document-revert": "restore",
        "document-send": "send", "document-edit": "edit_document", "document-export": "ios_share",
        "edit-copy": "content_copy", "edit-paste": "content_paste", "edit-cut": "content_cut",
        "edit-delete": "delete", "edit-clear": "backspace", "edit-select-all": "select_all",
        "edit-find": "search", "edit-find-replace": "find_replace", "edit-undo": "undo",
        "edit-redo": "redo", "edit-rename": "edit", "edit-add": "add", "edit-remove": "remove",
        "list-add": "add", "list-remove": "remove", "folder-new": "create_new_folder",
        "go-next": "arrow_forward", "go-previous": "arrow_back", "go-up": "arrow_upward",
        "go-down": "arrow_downward", "go-home": "home", "go-first": "first_page",
        "go-last": "last_page", "go-jump": "subdirectory_arrow_right",
        "pan-down": "expand_more", "pan-up": "expand_less", "pan-start": "chevron_left",
        "pan-end": "chevron_right", "open-menu": "menu", "view-more": "more_vert",
        "view-more-horizontal": "more_horiz", "view-refresh": "refresh", "view-restore": "fullscreen_exit",
        "view-fullscreen": "fullscreen", "view-grid": "grid_view", "view-list": "view_list",
        "view-sort-ascending": "arrow_upward", "view-sort-descending": "arrow_downward",
        "view-filter": "filter_list", "view-reveal": "visibility", "view-conceal": "visibility_off",
        "view-sidebar": "side_navigation", "view-dual": "vertical_split", "view-paged": "auto_stories",
        "window-new": "new_window", "window-close": "close", "window-minimize": "remove",
        "window-maximize": "crop_square", "window-restore": "filter_none", "tab-new": "tab_new_right",
        "application-exit": "exit_to_app", "process-stop": "close", "system-search": "search",
        "system-lock-screen": "lock", "system-log-out": "logout", "system-shutdown": "power_settings_new",
        "system-reboot": "restart_alt", "system-suspend": "bedtime", "system-run": "terminal",
        "system-switch-user": "switch_account", "help-about": "info", "help-contents": "help",
        "emblem-ok": "check_circle", "object-select": "check", "bookmark-new": "bookmark_add",
        "bookmark": "bookmark", "starred": "star", "non-starred": "star_outline",
        "zoom-in": "zoom_in", "zoom-out": "zoom_out", "zoom-fit-best": "fit_screen",
        "zoom-original": "center_focus_strong", "tools-check-spelling": "spellcheck",
        "format-text-bold": "format_bold", "format-text-italic": "format_italic",
        "format-text-underline": "format_underlined", "format-text-strikethrough": "format_strikethrough",
        "media-playback-start": "play_arrow", "media-playback-pause": "pause",
        "media-playback-stop": "stop", "media-skip-forward": "skip_next", "media-skip-backward": "skip_previous",
        "media-seek-backward": "fast_rewind", "media-seek-forward": "fast_forward",
        "media-record": "fiber_manual_record", "media-eject": "eject",
        "media-playlist-shuffle": "shuffle", "media-playlist-repeat": "repeat",
        "mail-send": "send", "mail-reply-sender": "reply", "mail-forward": "forward",
        "insert-link": "link", "insert-image": "add_photo_alternate", "insert-text": "text_fields",
    },
    "Places": {
        "folder": "folder", "folder-open": "folder_open", "folder-documents": "description",
        "folder-download": "download", "folder-music": "music_note", "folder-pictures": "image",
        "folder-videos": "movie", "folder-publicshare": "group", "folder-templates": "dashboard",
        "folder-remote": "cloud", "folder-saved-search": "search", "user-home": "home",
        "user-desktop": "desktop_windows", "user-bookmarks": "bookmarks", "user-trash": "delete",
        "user-trash-full": "delete_forever", "network-server": "dns", "network-workgroup": "lan",
        "start-here": "apps", "applications-other": "widgets",
    },
    "Devices": {
        "computer": "computer", "video-display": "desktop_windows", "camera-photo": "photo_camera",
        "camera-web": "videocam", "audio-headphones": "headphones", "audio-headset": "headset_mic",
        "audio-speakers": "speaker", "audio-input-microphone": "mic", "input-keyboard": "keyboard",
        "input-mouse": "mouse", "input-touchpad": "touchpad_mouse", "input-gaming": "sports_esports",
        "drive-harddisk": "hard_drive", "drive-removable-media": "usb", "drive-optical": "album",
        "media-flash": "sd_card", "phone": "smartphone", "printer": "print",
        "network-wireless": "wifi", "network-wired": "settings_ethernet", "bluetooth": "bluetooth",
    },
    "Status": {
        "audio-volume-high": "volume_up", "audio-volume-medium": "volume_down",
        "audio-volume-low": "volume_mute", "audio-volume-muted": "volume_off",
        "microphone-sensitivity-muted": "mic_off", "microphone-sensitivity-high": "mic",
        "network-wireless-signal-excellent": "wifi", "network-wireless-signal-good": "wifi_2_bar",
        "network-wireless-signal-ok": "wifi_1_bar", "network-wireless-offline": "wifi_off",
        "network-offline": "cloud_off", "network-vpn": "vpn_key", "airplane-mode": "flight",
        "bluetooth-active": "bluetooth_connected", "bluetooth-disabled": "bluetooth_disabled",
        "display-brightness": "brightness_6", "weather-clear": "sunny", "weather-clear-night": "dark_mode",
        "battery-full": "battery_full", "battery-good": "battery_5_bar", "battery-low": "battery_2_bar",
        "battery-caution": "battery_alert", "battery-empty": "battery_0_bar",
        "dialog-information": "info", "dialog-warning": "warning", "dialog-error": "error",
        "dialog-question": "help", "dialog-password": "key", "changes-prevent": "lock",
        "image-missing": "broken_image", "image-loading": "hourglass_empty",
        "changes-allow": "lock_open", "appointment-soon": "alarm", "mail-unread": "mark_email_unread",
        "user-available": "account_circle", "avatar-default": "account_circle",
        "preferences-system-notifications": "notifications", "notification-disabled": "notifications_off",
    },
    "Applications": {
        "preferences-system": "settings", "preferences-desktop": "tune", "preferences-desktop-theme": "palette",
        "preferences-desktop-wallpaper": "wallpaper", "preferences-desktop-display": "desktop_windows",
        "preferences-desktop-keyboard": "keyboard", "preferences-desktop-sound": "volume_up",
        "preferences-system-network": "lan", "preferences-system-privacy": "shield",
        "preferences-system-bluetooth": "bluetooth", "system-file-manager": "folder",
        "system-software-install": "deployed_code", "system-software-update": "system_update_alt",
        "utilities-terminal": "terminal", "utilities-system-monitor": "monitor_heart",
        "utilities-text-editor": "edit_note", "accessories-text-editor": "edit_note",
        "accessories-calculator": "calculate", "accessories-dictionary": "dictionary",
        "web-browser": "language", "internet-mail": "mail", "x-office-calendar": "calendar_month",
        "multimedia-volume-control": "graphic_eq", "multimedia-player": "play_circle",
    },
    "MimeTypes": {
        "text-x-generic": "description", "text-x-script": "code", "text-html": "html",
        "image-x-generic": "image", "video-x-generic": "movie", "audio-x-generic": "music_note",
        "application-x-executable": "terminal", "application-x-generic": "draft",
        "application-pdf": "picture_as_pdf", "application-zip": "folder_zip",
        "application-x-archive": "inventory_2", "x-office-document": "article",
        "x-office-spreadsheet": "table_chart", "x-office-presentation": "slideshow",
        "font-x-generic": "font_download", "unknown": "draft",
    },
}

# Dark ink on pastel tiles for generic apps. Keep toolbar icons and file types unframed.
TONES = {
    "blue": ("#4169be", "#d9e3ff", "#163e82"),
    "green": ("#168572", "#9af2db", "#005144"),
    "purple": ("#8060b5", "#ecdcff", "#533582"),
    "coral": ("#c14e60", "#ffd9de", "#842637"),
    "amber": ("#ac6610", "#ffdfac", "#633b00"),
}
ACCENTS = {
    "green": "download table_chart lan phone smartphone shield check_circle graphic_eq terminal monitor_heart",
    "purple": "music_note photo_camera palette image wallpaper dashboard tune widgets edit_note",
    "coral": "movie play_circle error picture_as_pdf delete_forever fiber_manual_record favorite battery_alert",
    "amber": "warning inventory_2 folder_zip deployed_code sunny star brightness_6 bookmarks",
}


def symbol_paths():
    font = TTFont(FONT)
    chars = {glyph: chr(code) for code, glyph in font.getBestCmap().items() if code < 128}
    # The font encodes names as ligatures. Resolve aliases to the actual glyphs.
    names = {}
    for lookup in font["GSUB"].table.LookupList.Lookup:
        for table in lookup.SubTable:
            table = getattr(table, "ExtSubTable", table)
            for first, ligatures in getattr(table, "ligatures", {}).items():
                for lig in ligatures:
                    name = "".join(chars.get(g, "?") for g in [first, *lig.Component])
                    names[name] = lig.LigGlyph
    assert font["head"].unitsPerEm == 960
    paths = {}
    symbols = {symbol for mapping in ICONS.values() for symbol in mapping.values()}
    for filled in (False, True):
        glyphs = font.getGlyphSet(location={"FILL": int(filled), "opsz": 24, "wght": 500})
        for symbol in sorted(symbols):
            glyph = names[symbol]
            if filled and glyph + ".fill" in glyphs:
                glyph += ".fill"
            pen = SVGPathPen(glyphs, ntos=lambda n: str(round(n)))
            glyphs[glyph].draw(pen)
            paths[symbol, filled] = pen.getCommands()
    return paths


def svg(paths, context, name, symbol, symbolic):
    tone = next((k for k, values in ACCENTS.items() if symbol in values.split()), "blue")
    color, background, ink = TONES[tone]
    filled = name != "non-starred" and (not symbolic or context == "Status" or name == "starred")
    transform = "translate(0 960) scale(1 -1)"
    base = ""
    if symbolic:
        color = "#2e3436"
    elif context == "Applications":
        base = f'<rect x="24" y="24" width="912" height="912" rx="320" fill="{background}"/>'
        transform = "translate(168 792) scale(.65 -.65)"
        color = ink
    elif context == "Places" and name.startswith("folder-") and name != "folder-open":
        base = f'<path fill="{color}" transform="{transform}" d="{paths["folder", True]}"/>'
        transform = "translate(259 749) scale(.46 -.46)"
        color = "#ffffff"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 960 960">
<!-- Google Material Symbols Rounded, Copyright 2026 Google LLC. Apache-2.0. Converted and styled by Flamenco. -->
{base}<path fill="{color}" transform="{transform}" d="{paths[symbol, filled]}"/>
</svg>
'''


def main():
    paths = symbol_paths()
    directories = []
    sections = []
    for context, mapping in ICONS.items():
        directory = "scalable/" + ("apps" if context == "Applications" else context.lower())
        directories.append(directory)
        sections.append(f"[{directory}]\nSize=24\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={context}\n")
        dest = OUTPUT / directory
        dest.mkdir(parents=True, exist_ok=True)
        for name, symbol in mapping.items():
            for suffix in ("", "-symbolic"):
                (dest / f"{name}{suffix}.svg").write_text(svg(paths, context, name, symbol, bool(suffix)))
    (OUTPUT / "index.theme").write_text(
        "[Icon Theme]\nName=Google Material Design (Flamenco)\n"
        "Comment=Material Symbols Rounded for GTK and Qt applications\n"
        "Inherits=hicolor\nDirectories=" + ",".join(directories) + "\n\n" + "\n".join(sections)
    )


if __name__ == "__main__":
    main()
