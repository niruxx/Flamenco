import QtQuick
import qs.Commons
import qs.Widgets

CompactPage {
    id: page
    title: I18n.tr("Reset")
    subtitle: I18n.tr("Restore one area at a time. Saved layouts, installed themes and security preferences are kept.")
    property string feedback

    SettingsPrompt {
        id: prompt
        property string area
        glyph: "restart_alt"
        action: I18n.tr("Reset")
        onConfirmed: {
            Settings.resetArea(area);
            page.feedback = heading + " · " + I18n.tr("Defaults restored")
        }
    }

    component ResetRow: SettingRow {
        id: row
        required property SettingsPrompt dialog
        required property string area
        FButton {
            text: I18n.tr("Reset")
            variant: "tonal"
            onClicked: {
                row.dialog.area = row.area;
                row.dialog.heading = row.title;
                row.dialog.message = row.subtitle + "\n\n" + I18n.tr("Replace the current settings for this area?");
                row.dialog.open();
            }
        }
    }
    Group {
        title: I18n.tr("Restore defaults")
        ResetRow {
            dialog: prompt
            area: "sidebar"
            title: I18n.tr("Settings sidebar")
            subtitle: I18n.tr("Show all pages and groups in their original order.")
            icon: "view_sidebar"
        }
        ResetRow {
            dialog: prompt
            area: "layout"
            title: I18n.tr("Desktop layout")
            subtitle: I18n.tr("Restore the Flamenco bar, including per-screen widget placement, dock, launcher, quick settings, dashboard and notification position. Keep desktop widgets and colors.")
            icon: "dashboard_customize"
        }
        ResetRow {
            dialog: prompt
            area: "icons"
            title: I18n.tr("Icons")
            subtitle: I18n.tr("Use Adwaita icons, the default symbol style and the distribution logo on the bar.")
            icon: "apps"
        }
        ResetRow {
            dialog: prompt
            area: "colors"
            title: I18n.tr("Color scheme")
            subtitle: I18n.tr("Restore the dark Flamenco palette, accent, text and caret colors. Turn off automatic light and dark mode switching.")
            icon: "palette"
        }
    }
    FText { visible: text !== ""; text: page.feedback; color: Theme.accent }
}
