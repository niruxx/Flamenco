import QtQuick
import QtQuick.Layouts
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    title: I18n.tr("Application Menu")
    subtitle: I18n.tr("Edit launchers for your account. Changes also apply in other desktops that use these entries.")

    property var entries: []
    property var source: null
    property bool copying: false
    property bool confirming: false
    property string status: ""

    function selectEntry(entry) {
        source = entry;
        copying = false;
        confirming = false;
        status = "";
        appName.text = entry?.name ?? "";
        commandField.text = entry?.command ?? "";
        iconField.text = entry?.icon ?? "";
        terminal.checked = entry?.terminal ?? false;
        hidden.checked = entry?.hidden ?? false;
    }

    function run(args) {
        confirming = false;
        status = "";
        runner.command = [Paths.bin, "app-menu"].concat(args);
        runner.running = true;
    }

    // opened from the launcher's right-click menu
    function pickAsked() {
        const id = Panels.launcherToEdit.replace(/\.desktop$/, "");
        const entry = id && entries.find(e => e.id.replace(/\.desktop$/, "") === id);
        if (!entry)
            return false;
        Panels.launcherToEdit = "";
        selectEntry(entry);
        return true;
    }
    Connections {
        target: Panels
        function onLauncherToEditChanged() { page.pickAsked(); }
    }
    Component.onCompleted: run(["list"])

    Process {
        id: runner
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text);
                    if (result.error) {
                        page.status = result.error;
                        return;
                    }
                    page.entries = result.entries;
                    if (result.selected || !page.pickAsked())
                        page.selectEntry(page.entries.find(e => e.id === result.selected) ?? null);
                    if (result.selected)
                        page.status = I18n.tr("Launcher saved.");
                    else if (runner.command[2] === "remove")
                        page.status = I18n.tr("Local entry removed.");
                } catch (err) {
                    page.status = I18n.tr("Could not load application entries.");
                }
            }
        }
    }

    Group {
        enabled: !runner.running
        SettingRow {
            title: I18n.tr("Application")
            subtitle: page.source?.id ?? I18n.tr("Select a launcher or fill in the fields to create one.")
            icon: "apps"
            FDropdown {
                objectName: "launcherPicker"
                implicitWidth: 280
                searchable: true
                current: page.source?.id ?? ""
                placeholder: I18n.tr("Choose an app…")
                options: page.entries.map(e => ({ value: e.id, label: e.name + (e.hidden ? I18n.tr(" (hidden)") : "") }))
                onSelected: v => page.selectEntry(page.entries.find(e => e.id === v))
            }
        }
        RowLayout {
            Layout.margins: Theme.sp3
            FButton {
                text: I18n.tr("New")
                icon: "add"
                onClicked: page.selectEntry(null)
            }
            FButton {
                objectName: "duplicateLauncher"
                text: I18n.tr("Duplicate")
                icon: "content_copy"
                disabled: !page.source || page.copying
                onClicked: {
                    page.confirming = false;
                    page.copying = true;
                    appName.text += I18n.tr(" (copy)");
                    hidden.checked = false;
                    page.status = "";
                }
            }
            FButton {
                visible: !!page.source?.local && !page.copying
                text: page.confirming ? I18n.tr("Confirm removal") :
                    (page.source?.override ? I18n.tr("Restore original") : I18n.tr("Remove"))
                onClicked: {
                    if (page.confirming)
                        page.run(["remove", page.source.id]);
                    else
                        page.confirming = true;
                }
            }
        }
    }

    Group {
        enabled: !runner.running
        title: page.copying ? I18n.tr("New copy") : (page.source ? I18n.tr("Edit launcher") : I18n.tr("New launcher"))
        SettingRow {
            title: I18n.tr("Name")
            FTextField { id: appName; objectName: "launcherName"; implicitWidth: 300 }
        }
        SettingRow {
            title: I18n.tr("Launch command")
            subtitle: I18n.tr("Executable and arguments. Keep %U or %F to accept URLs or files.")
            FTextField { id: commandField; objectName: "launcherCommand"; implicitWidth: 300 }
        }
        SettingRow {
            title: I18n.tr("Icon name or path")
            FTextField { id: iconField; implicitWidth: 300 }
        }
        SettingRow {
            title: I18n.tr("Run in terminal")
            FSwitch { id: terminal; onToggled: v => checked = v }
        }
        SettingRow {
            title: I18n.tr("Hide from the application menu")
            FSwitch { id: hidden; objectName: "launcherHidden"; onToggled: v => checked = v }
        }
        RowLayout {
            Layout.margins: Theme.sp3
            FButton {
                objectName: "saveLauncher"
                text: page.copying ? I18n.tr("Save copy") : I18n.tr("Save")
                disabled: !appName.text.trim() || !commandField.text.trim()
                onClicked: page.run(["save", JSON.stringify({
                    id: page.source?.id ?? "", duplicate: page.copying,
                    name: appName.text, command: commandField.text, icon: iconField.text,
                    terminal: terminal.checked, hidden: hidden.checked
                })])
            }
            FButton {
                text: I18n.tr("Cancel")
                onClicked: page.selectEntry(page.source)
            }
        }
    }
    FText {
        Layout.fillWidth: true
        visible: page.status !== ""
        text: page.status
        wrapMode: Text.Wrap
    }
}
