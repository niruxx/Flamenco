import QtQuick
import qs.Commons
import qs.Widgets

CompactPage {
    title: I18n.tr("Security")
    subtitle: I18n.tr("Control theme downloads, session locking and what Flamenco saves on this device.")

    SettingsPrompt {
        id: warning
        property var applyChange
        onConfirmed: applyChange()
    }

    // Keep the switch bound to the saved value while confirmation is pending.
    component SecurityRow: SettingRow {
        id: row
        required property SettingsPrompt dialog
        required property var target
        required property string key
        required property string risk
        property bool warnWhen: true
        function apply(value) {
            target[key] = value;
            // The download helper rechecks this setting on disk at installation.
            if (target === Settings.data.security)
                Qt.callLater(Settings.flushChanges);
        }
        FSwitch {
            accessibleName: row.title
            checked: row.target[row.key]
            onToggled: value => {
                if (value !== row.warnWhen) {
                    row.apply(value);
                    return;
                }
                row.dialog.heading = row.title;
                row.dialog.message = row.risk;
                row.dialog.action = value ? I18n.tr("Enable") : I18n.tr("Disable");
                row.dialog.applyChange = () => row.apply(value);
                row.dialog.open();
            }
        }
    }

    Group {
        title: I18n.tr("Theme downloads")
        SecurityRow {
            dialog: warning
            title: I18n.tr("Allow themes with shell scripts")
            subtitle: I18n.tr("Off by default. Applies to icon, cursor and GTK themes in Get themes. Scanning and install confirmation stay on.")
            icon: "code"
            target: Settings.data.security
            key: "allowThemeScripts"
            risk: I18n.tr("A script can read private files, change your settings or install unwanted software if you run it. A clean antivirus scan cannot guarantee safety.\n\nFlamenco will copy bundled shell scripts without execute permissions and will never run them. Only allow themes from sources you trust. Turning this off later does not remove installed files.")
        }
    }
    Group {
        title: I18n.tr("Session protection")
        SecurityRow {
            dialog: warning
            title: I18n.tr("Lock automatically when idle")
            subtitle: I18n.tr("Set the timeout in Power → Sleep.")
            icon: "lock_clock"
            target: Settings.data.lock
            key: "autoLock"
            warnWhen: false
            risk: I18n.tr("If you step away without locking the screen, someone else could use your open session.")
        }
        SecurityRow {
            dialog: warning
            title: I18n.tr("Lock before sleep")
            icon: "bedtime"
            target: Settings.data.power
            key: "lockOnSleep"
            warnWhen: false
            risk: I18n.tr("Someone waking this device may be able to access your session without signing in.")
        }
        SecurityRow {
            dialog: warning
            title: I18n.tr("Show media on the lock screen")
            icon: "music_note"
            target: Settings.data.lock
            key: "showMedia"
            risk: I18n.tr("People near your device can see what is playing and use media controls while the screen is locked.")
        }
    }
    Group {
        title: I18n.tr("Local privacy")
        SecurityRow {
            dialog: warning
            title: I18n.tr("Record clipboard history")
            subtitle: I18n.tr("Controls Flamenco’s cliphist recording. Existing entries and other clipboard managers are unaffected.")
            icon: "content_paste"
            target: Settings.data.clipboard
            key: "watch"
            risk: I18n.tr("Copied text and images can remain in clipboard history, including passwords and personal information.")
        }
        SecurityRow {
            dialog: warning
            title: I18n.tr("Save screenshots to disk")
            subtitle: I18n.tr("When off, Flamenco copies new screenshots to the clipboard only.")
            icon: "screenshot_monitor"
            target: Settings.data.screenshot
            key: "saveToDisk"
            risk: I18n.tr("Screenshots can contain sensitive information. Anyone with access to your screenshot folder may see them.")
        }
    }
}
