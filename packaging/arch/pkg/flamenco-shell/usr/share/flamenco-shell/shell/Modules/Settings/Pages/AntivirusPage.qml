import QtQuick
import QtQuick.Controls as QQC
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

CompactPage {
    id: page
    panes: [
        { value: "protection", label: I18n.tr("Protection") },
        { value: "services", label: I18n.tr("Services") }
    ]
    title: I18n.tr("Antivirus")
    subtitle: I18n.tr("Downloads are checked with ClamAV in an isolated, network-disabled sandbox before you can confirm installation.")

    property var st: ({})
    property string updateStatus: ""
    property string updateOutput: ""

    function refresh() {
        if (!getter.running)
            getter.running = true;
    }

    function ageText() {
        if (st.databaseAgeSeconds === null || st.databaseAgeSeconds === undefined)
            return I18n.tr("Virus definitions are missing");
        const hours = Math.floor(st.databaseAgeSeconds / 3600);
        return I18n.tr("Definitions updated ") + (hours < 24 ? hours + I18n.tr(" hours ago") : Math.floor(hours / 24) + I18n.tr(" days ago"));
    }

    Component.onCompleted: refresh()

    Process {
        id: getter
        command: [Paths.bin, "antivirus", "status", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.st = JSON.parse(text);
                } catch (e) {
                    page.st = { ready: false, error: I18n.tr("Couldn't read antivirus status") };
                }
            }
        }
    }

    Process {
        id: updater
        stdout: StdioCollector {
            onStreamFinished: page.updateOutput = text.trim()
        }
        stderr: StdioCollector {
            onStreamFinished: if (text.trim()) page.updateOutput = text.trim()
        }
        onExited: exitCode => {
            const lastLine = page.updateOutput.split("\n").filter(line => line.trim()).pop() || "";
            page.updateStatus = exitCode === 0
                ? I18n.tr("Virus definitions updated.")
                : lastLine || I18n.tr("Definition update failed.");
            page.refresh();
        }
    }

    Group {
        pane: "protection"
        title: I18n.tr("Download protection")
        SettingRow {
            title: page.st.ready ? I18n.tr("ClamAV is ready") : I18n.tr("Download scanning is unavailable")
            subtitle: [page.st.version || I18n.tr("ClamAV engine not found"),
                       page.st.sandbox ? I18n.tr("Bubblewrap isolation ready") : I18n.tr("Bubblewrap sandbox not found"),
                       page.st.databaseCurrent ? page.ageText() : page.st.databaseCount ? I18n.tr("Virus definitions are out of date") : I18n.tr("Virus definitions are missing")].join(" · ")
            icon: page.st.ready ? "verified_user" : "gpp_bad"
        }
        SettingRow {
            title: I18n.tr("Update virus definitions")
            subtitle: I18n.tr("Downloads stay blocked until ClamAV, Bubblewrap, and current definitions are available.")
            icon: "system_update"
            FButton {
                text: updater.running ? I18n.tr("Updating…") : I18n.tr("Update definitions")
                icon: "refresh"
                disabled: updater.running || !page.st.updater
                onClicked: {
                    page.updateStatus = "";
                    page.updateOutput = "";
                    updater.command = [Paths.bin, "antivirus", "update"];
                    updater.running = true;
                }
            }
        }
        SettingRow {
            visible: updater.running
            title: I18n.tr("Updating virus definitions…")
            icon: "sync"
            QQC.ProgressBar {
                implicitWidth: 220
                indeterminate: true
            }
        }
        SettingRow {
            visible: page.updateStatus !== ""
            title: page.updateStatus
            icon: "info"
        }
    }

    Group {
        pane: "services"
        title: I18n.tr("Services")
        SettingRow {
            title: I18n.tr("On-demand download scanning")
            subtitle: I18n.tr("ClamAV checks each downloaded asset before installation; unsafe downloads are blocked.")
            icon: page.st.ready ? "shield" : "warning"
        }
        SettingRow {
            title: I18n.tr("ClamAV background scanner")
            subtitle: page.st.daemon?.active ? I18n.tr("clamav-daemon.service is running") : I18n.tr("clamav-daemon.service is not running. Flamenco uses isolated on-demand scans.")
            icon: page.st.daemon?.active ? "check_circle" : "info"
        }
        SettingRow {
            title: I18n.tr("Automatic definition updates")
            subtitle: page.st.updaterService?.active ? I18n.tr("clamav-freshclam.service is running") : I18n.tr("clamav-freshclam.service is not running; use Update definitions when needed.")
            icon: page.st.updaterService?.active ? "check_circle" : "info"
        }
        RowLayout {
            Layout.fillWidth: true
            FIconButton { icon: "refresh"; onClicked: page.refresh() }
            FText { text: getter.running ? I18n.tr("Checking antivirus…") : ""; dim: true }
        }
    }
}
