import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// Settings → Region & Language: the system's language and the formats apps use
// (localectl; apps follow after logging in again), adding a language, and how the
// shell writes dates and which day starts its weeks.
CompactPage {
    id: page
    panes: [
        { value: "system", label: I18n.tr("System") },
        { value: "flamenco", label: I18n.tr("Flamenco") }
    ]
    title: I18n.tr("Region & Language")
    subtitle: I18n.tr("The language and formats your apps use, and how Flamenco writes dates. Flamenco's own text follows the language you pick below.")
    readonly property var g: Settings.data.general
    property var state: ({ lang: "", formats: "", available: [], installable: [] })
    property string status: ""

    function refresh() {
        if (!reader.running)
            reader.running = true;
    }
    Component.onCompleted: refresh()
    function label(loc) {
        if (!loc)
            return "";
        const l = Qt.locale(loc.replace(/\..*$/, ""));
        const name = l.nativeLanguageName ? l.nativeLanguageName + (l.nativeTerritoryName ? " (" + l.nativeTerritoryName + ")" : "") : loc;
        return name + " · " + loc;
    }
    function run(args, done) {
        status = I18n.tr("Asking for your password…");
        runner.createObject(page, { command: [Paths.bin, "region"].concat(args), done: done }).running = true;
    }

    Process {
        id: reader
        command: [Paths.bin, "region"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.state = JSON.parse(text);
                } catch (e) {}
            }
        }
    }
    Component {
        id: runner
        Process {
            id: rp
            property string done
            stderr: StdioCollector { id: rerr }
            onExited: code => {
                page.status = code === 0 ? rp.done : (rerr.text.trim().split("\n").pop() || I18n.tr("It didn't work")).replace(/^flamenco: /, "");
                page.refresh();
                rp.destroy();
            }
        }
    }

    Group {
        pane: "system"
        title: I18n.tr("Language")
        DropdownRow {
            title: I18n.tr("Language")
            subtitle: page.state.lang ? I18n.tr("Now: ") + page.label(page.state.lang) + I18n.tr(". Apps change after you log in again") : I18n.tr("Reading the system's language…")
            icon: "language"
            options: page.state.available.map(l => ({ value: l, label: page.label(l) }))
            target: page.state
            key: "lang"
            onEdited: page.run(["set", page.state.lang, page.state.formats || ""], I18n.tr("Language set: log out and in again for apps to follow"))
        }
        DropdownRow {
            title: I18n.tr("Formats")
            subtitle: I18n.tr("Dates, numbers, measurements, paper and money, from another region if you like (e.g. English text with German formats)")
            icon: "public"
            options: [{ value: "", label: I18n.tr("Same as the language") }].concat(page.state.available.map(l => ({ value: l, label: page.label(l) })))
            target: page.state
            key: "formats"
            onEdited: page.run(["set", page.state.lang || "en_US.UTF-8", page.state.formats || ""], I18n.tr("Formats set: log out and in again for apps to follow"))
        }
        SettingRow {
            title: I18n.tr("Add a language")
            subtitle: page.state.installable.length ? I18n.tr("Languages not set up yet: pick one to generate it (it asks for your password)") : I18n.tr("Every language this system knows is set up")
            icon: "add"
            FDropdown {
                visible: page.state.installable.length > 0
                implicitWidth: 260
                placeholder: I18n.tr("Choose…")
                options: page.state.installable.map(l => ({ value: l, label: page.label(l) }))
                onSelected: v => page.run(["enable", v], page.label(v) + I18n.tr(" is set up: choose it above"))
            }
        }
        FText {
            Layout.fillWidth: true
            Layout.margins: Theme.sp3
            visible: page.status !== ""
            text: page.status
            dim: true
            font.pixelSize: Theme.fsSm
            wrapMode: Text.Wrap
        }
    }

    Group {
        pane: "flamenco"
        title: I18n.tr("In Flamenco")
        DropdownRow {
            title: I18n.tr("Flamenco's language")
            subtitle: I18n.tr("The shell's own text: the bar, panels, launcher and Settings. Anything not translated yet stays in English")
            icon: "translate"
            target: page.g
            key: "language"
            options: [{ value: "", label: I18n.tr("Same as the system") }].concat(I18n.languages)
        }
        ChoiceRow {
            title: I18n.tr("Dates")
            subtitle: I18n.tr("In the bar, the lock screen and panels")
            icon: "calendar_month"
            target: page.g
            key: "dateStyle"
            segWidth: 150
            options: [{ value: "dmy", label: I18n.tr("28 October") }, { value: "mdy", label: I18n.tr("October 28") }, { value: "iso", label: "2026-10-28" }]
        }
        ChoiceRow {
            title: I18n.tr("Weeks start on")
            subtitle: I18n.tr("In the calendars")
            icon: "date_range"
            target: page.g
            key: "firstDay"
            segWidth: 110
            options: [{ value: -1, label: I18n.tr("Language's") }, { value: 1, label: I18n.tr("Monday") }, { value: 0, label: I18n.tr("Sunday") }, { value: 6, label: I18n.tr("Saturday") }]
        }
        SwitchRow { title: I18n.tr("24-hour time"); icon: "schedule"; target: page.g; key: "use24h" }
        SwitchRow { title: I18n.tr("Fahrenheit"); subtitle: I18n.tr("For the weather"); icon: "thermostat"; target: Settings.data.weather; key: "fahrenheit" }
    }
}
