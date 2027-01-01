import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// Which Secret Service (org.freedesktop.secrets) provider apps use for passwords.
CompactPage {
    id: page
    panes: [
        { value: "keyring", label: I18n.tr("Keyring") },
        { value: "unlock-at-login", label: I18n.tr("Unlock at login") }
    ]
    title: I18n.tr("Keyring")
    subtitle: I18n.tr("Where apps (browsers, mail, Git, VS Code…) keep your passwords. Choose which keyring Flamenco tries to start when none is running.")

    property var st: ({ chosen: "", owner: {}, pam: {}, keyrings: [] })
    property bool loaded: false
    property string status: ""

    readonly property var choices: st.keyrings.filter(k => k.value === "gnome" || k.value === "kde")
    readonly property var current: st.keyrings.find(k => k.value === st.owner.kind) ?? null
    // Lock.qml authenticates against the `login` PAM service, regardless of
    // which display manager handled the original sign-in.
    readonly property var lockPam: st.pam?.login ?? []

    function load() {
        if (!getter.running)
            getter.running = true;
    }
    function use(kind) {
        user.command = [Paths.bin, "keyring", "use", kind];
        user.running = true;
    }

    Component.onCompleted: load()

    Process {
        id: getter
        command: [Paths.bin, "keyring", "get"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.st = JSON.parse(text);
                    page.loaded = true;
                } catch (e) {}
            }
        }
    }
    Process {
        id: user
        stdout: StdioCollector { onStreamFinished: if (text.trim()) page.status = text.trim().replace(/^keyring: /, "") }
        stderr: StdioCollector { onStreamFinished: if (text.trim()) page.status = text.trim().split("\n").pop().replace(/^flamenco: /, "") }
        onExited: page.load()
    }

    // ── status ──
    FCard {
        Layout.fillWidth: true
        implicitHeight: statusRow.implicitHeight + Theme.sp4 * 2
        RowLayout {
            id: statusRow
            anchors.fill: parent
            anchors.margins: Theme.sp4
            spacing: Theme.sp3
            FIcon {
                icon: page.st.owner.process ? "key" : "key_off"
                size: 32
                fill: 1
                color: page.st.owner.process ? Theme.success : Theme.textDim
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                FText {
                    text: !page.loaded ? I18n.tr("Checking…") : page.st.owner.process ? (page.current ? page.current.label : page.st.owner.process) + I18n.tr(" is answering apps") : I18n.tr("No keyring is running right now")
                    font.pixelSize: Theme.fsLg
                    font.weight: Font.Bold
                }
                FText {
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                    dim: true
                    text: page.st.legacyOverride
                        ? I18n.tr("An older Flamenco override affects all desktops. Run flamenco keyring cleanup to archive it.")
                        : page.st.chosen ? I18n.tr("Flamenco leaves running keyrings in place.")
                                         : I18n.tr("Using desktop defaults")
                }
            }
            FIconButton { icon: "refresh"; onClicked: page.load() }
        }
    }

    // ── choices ──
    Group {
        pane: "keyring"
        title: I18n.tr("Keyring")

        Repeater {
            model: page.choices
            SettingRow {
                id: kr
                required property var modelData
                readonly property bool chosen: page.st.chosen === modelData.value
                title: modelData.label + (chosen ? I18n.tr("  ✓ preferred") : "")
                subtitle: modelData.note + (modelData.installed ? "" : I18n.tr(" Not installed (") + modelData.package + ").")
                icon: chosen ? "radio_button_checked" : "radio_button_unchecked"
                Row {
                    spacing: 6
                    FButton {
                        visible: !kr.modelData.installed
                        text: I18n.tr("Install")
                        variant: "tonal"
                        onClicked: Paths.start(Paths.termHold("sudo pacman -S --needed " + kr.modelData.package + (kr.modelData.managerPackage && kr.modelData.managerPackage !== kr.modelData.package ? " " + kr.modelData.managerPackage : "")))
                    }
                    FButton {
                        visible: kr.modelData.installed && kr.modelData.managerInstalled
                        text: I18n.tr("Open")
                        variant: "outlined"
                        onClicked: Quickshell.execDetached(kr.modelData.manager)
                    }
                    FButton {
                        visible: kr.modelData.installed
                        text: kr.chosen ? I18n.tr("Preferred") : I18n.tr("Use")
                        disabled: kr.chosen || user.running
                        onClicked: page.use(kr.modelData.value)
                    }
                }
            }
        }

        SettingRow {
            visible: !!page.st.chosen
            title: I18n.tr("Leave keyring startup to the desktop")
            FButton {
                text: I18n.tr("Use default")
                disabled: user.running
                onClicked: page.use("default")
            }
        }

        SettingRow {
            visible: page.status !== ""
            title: page.status
            icon: "info"
        }
    }

    // ── unlock at screen unlock ──
    Group {
        pane: "unlock-at-login"
        title: I18n.tr("Unlock at screen unlock")

        SettingRow {
            visible: page.loaded && page.current?.value === "gnome" && page.lockPam.includes("gnome")
            title: I18n.tr("GNOME Keyring PAM auth is configured for screen unlock")
            subtitle: I18n.tr("The built-in lock uses /etc/pam.d/login. The module must run after password authentication; fingerprint unlock cannot provide your keyring password.")
            icon: "lock_open"
        }

        SettingRow {
            visible: page.loaded && page.current?.value === "kde"
            title: I18n.tr("KWallet cannot unlock at screen unlock with the built-in lock")
            subtitle: page.lockPam.includes("kde")
                ? I18n.tr("KWallet's PAM auth module is present in /etc/pam.d/login, but its integration needs a session phase. The built-in lock runs authentication only.")
                : I18n.tr("The built-in lock runs PAM authentication only. KWallet's PAM integration needs a session phase, so adding its PAM module cannot unlock it when the screen unlocks.")
            icon: "info"
        }

        SettingRow {
            visible: page.loaded && page.current?.value !== "kde" && (!page.current || !page.lockPam.includes(page.current.value))
            title: I18n.tr("Screen unlock does not have a keyring PAM module")
            subtitle: I18n.tr("Flamenco's built-in lock authenticates with /etc/pam.d/login. A module configured only for greetd, SDDM, or another login manager does not apply here.")
            icon: "password"
        }

        Rectangle {
            visible: page.loaded && page.current?.value === "gnome" && !page.lockPam.includes("gnome")
            Layout.fillWidth: true
            Layout.margins: 12
            implicitHeight: pamText.implicitHeight + 24
            radius: Theme.rMd
            color: Theme.bg
            FText {
                id: pamText
                anchors.fill: parent
                anchors.margins: 12
                mono: true
                wrapMode: Text.WrapAnywhere
                font.pixelSize: Theme.fsSm
                text: "# add after password authentication in /etc/pam.d/login\n"
                    + "auth     optional  " + (page.current?.pam ?? "")
            }
        }
    }
}
