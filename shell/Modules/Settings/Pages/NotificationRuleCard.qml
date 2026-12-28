import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// One notification rule (Settings → Notifications → App rules): an app (and
// optionally words in the text), and what its notifications do. Folded to a summary
// line; click to edit.
Rectangle {
    id: root
    required property var rule
    required property int index
    property bool open: false
    readonly property var r: rule
    readonly property string summary: {
        const s = [];
        if (r.popup === "never") s.push(I18n.tr("no pop-ups"));
        if (r.popup === "always") s.push(I18n.tr("pop up even in Do Not Disturb"));
        if (r.sound === false) s.push(I18n.tr("silent"));
        if (r.urgency && r.urgency !== "default") s.push(({ low: I18n.tr("low urgency"), normal: I18n.tr("normal urgency"), critical: I18n.tr("critical urgency") })[r.urgency] ?? r.urgency);
        if (r.timeout > 0) s.push(r.timeout + " s");
        if (r.timeout < 0) s.push(I18n.tr("stays until dismissed"));
        if (r.history === false) s.push(I18n.tr("not kept in history"));
        return s.length ? s.join(" · ") : I18n.tr("As usual (nothing changed yet)");
    }

    function set(k, v) {
        const all = (Settings.data.notifications.rules || []).slice();
        all[index] = Object.assign({}, all[index], { [k]: v });
        Settings.data.notifications.rules = all;
    }
    function remove() {
        Settings.data.notifications.rules = (Settings.data.notifications.rules || []).filter((x, i) => i !== index);
    }

    Layout.fillWidth: true
    implicitHeight: col.implicitHeight + Theme.sp3 * 2
    radius: Theme.rLg
    color: Theme.alpha(Theme.text, open ? 0.06 : 0.035)
    border.width: open ? 1 : 0
    border.color: Theme.alpha(Theme.accent, 0.4)

    ColumnLayout {
        id: col
        x: Theme.sp3
        y: Theme.sp3
        width: parent.width - Theme.sp3 * 2
        spacing: Theme.sp2

        RowLayout {
            Layout.fillWidth: true
            spacing: Theme.sp3
            AppIcon {
                implicitSize: 30
                name: Apps.iconFor(root.r.app || "") || "dialog-information"
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                FText {
                    Layout.fillWidth: true
                    text: (root.r.app || I18n.tr("Pick an app")) + (root.r.contains ? I18n.tr(" · text has “") + root.r.contains + "”" : "")
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                }
                FText {
                    Layout.fillWidth: true
                    text: root.summary
                    dim: true
                    font.pixelSize: Theme.fsSm
                    elide: Text.ElideRight
                }
            }
            FIconButton { icon: root.open ? "expand_less" : "edit"; size: 30; onClicked: root.open = !root.open }
            FIconButton { icon: "delete"; size: 30; iconColor: Theme.error; onClicked: root.remove() }
        }

        GridLayout {
            visible: root.open
            Layout.fillWidth: true
            Layout.topMargin: Theme.sp2
            columns: 2
            columnSpacing: Theme.sp3
            rowSpacing: Theme.sp2

            FText { text: I18n.tr("App"); dim: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: Theme.sp2
                FTextField {
                    Layout.fillWidth: true
                    implicitHeight: 36
                    text: root.r.app || ""
                    placeholder: I18n.tr("The name it sends, e.g. Discord")
                    onEditingFinished: if (text.trim() !== (root.r.app || "")) root.set("app", text.trim())
                }
                FDropdown {
                    implicitWidth: 170
                    implicitHeight: 36
                    placeholder: I18n.tr("From history")
                    options: Notifs.apps
                    onSelected: v => root.set("app", v)
                }
            }
            FText { text: I18n.tr("Text has"); dim: true }
            FTextField {
                Layout.fillWidth: true
                implicitHeight: 36
                text: root.r.contains || ""
                placeholder: I18n.tr("Optional: only notifications with these words")
                onEditingFinished: if (text.trim() !== (root.r.contains || "")) root.set("contains", text.trim())
            }
            FText { text: I18n.tr("Pop-ups"); dim: true }
            FSegmented {
                implicitWidth: 330
                implicitHeight: 34
                options: [{ value: "default", label: I18n.tr("As usual") }, { value: "never", label: I18n.tr("Never") }, { value: "always", label: I18n.tr("Even in DND") }]
                current: root.r.popup || "default"
                onSelected: v => root.set("popup", v)
            }
            FText { text: I18n.tr("Urgency"); dim: true }
            FSegmented {
                implicitWidth: 330
                implicitHeight: 34
                options: [{ value: "default", label: I18n.tr("As sent") }, { value: "low", label: I18n.tr("Low") }, { value: "normal", label: I18n.tr("Normal") }, { value: "critical", label: I18n.tr("Critical") }]
                current: root.r.urgency || "default"
                onSelected: v => root.set("urgency", v)
            }
            FText { text: I18n.tr("Stays"); dim: true }
            FDropdown {
                implicitWidth: 220
                implicitHeight: 36
                options: [{ value: 0, label: I18n.tr("As usual") }, { value: 3, label: I18n.tr("3 seconds") }, { value: 5, label: I18n.tr("5 seconds") }, { value: 10, label: I18n.tr("10 seconds") },
                    { value: 20, label: I18n.tr("20 seconds") }, { value: 60, label: I18n.tr("A minute") }, { value: -1, label: I18n.tr("Until dismissed") }]
                current: root.r.timeout || 0
                onSelected: v => root.set("timeout", v)
            }
            FText { text: I18n.tr("Also"); dim: true }
            Flow {
                Layout.fillWidth: true
                spacing: Theme.sp3
                Repeater {
                    model: [{ k: "sound", t: I18n.tr("Sound") }, { k: "history", t: I18n.tr("Keep in history") }]
                    Row {
                        required property var modelData
                        spacing: 6
                        FSwitch {
                            anchors.verticalCenter: parent.verticalCenter
                            checked: root.r[parent.modelData.k] !== false
                            onToggled: c => root.set(parent.modelData.k, c)
                        }
                        FText { anchors.verticalCenter: parent.verticalCenter; text: parent.modelData.t }
                    }
                }
            }
        }
    }
}
