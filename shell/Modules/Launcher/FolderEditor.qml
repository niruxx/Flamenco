import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import qs.Commons
import qs.Widgets

QQC.Popup {
    id: editor
    required property var config
    property var target: null
    readonly property bool renaming: !!target?.isFolder
    readonly property var owner: config.folders.find(f => f.apps.includes(target?.id))
    property alias draft: nameField.text
    readonly property string title: draft.trim()
    readonly property bool duplicate: config.folders.some(f => (!renaming || f.id !== target.id)
        && f.name.toLowerCase() === title.toLowerCase())

    function edit(entry) {
        target = entry;
        draft = renaming ? entry.name : "";
        open();
        nameField.focusInput();
        nameField.input.selectAll();
    }

    function save() {
        if (!title || duplicate) return;
        if (renaming) {
            config.folders = config.folders.map(f => f.id === target.id ? {id: f.id, name: title, apps: f.apps} : f);
            close();
        } else {
            move("new");
        }
    }

    // An app belongs to at most one folder. Removing the last member dissolves it.
    function move(destination) {
        const folders = config.folders.map(f => {
            const ids = f.apps.filter(id => id !== target.id);
            if (f.id === destination) ids.push(target.id);
            return {id: f.id, name: f.name, apps: ids};
        }).filter(f => f.apps.length);
        if (destination === "new")
            folders.push({id: "folder-" + Date.now(), name: title, apps: [target.id]});
        config.folders = folders;
        close();
    }

    anchors.centerIn: parent
    width: Math.min(parent.width - 12, 390 * Theme.scale)
    padding: Theme.sp4
    modal: true
    focus: true
    background: Rectangle {
        radius: Theme.rLg
        color: Theme.surface
        border.color: Theme.border
    }
    contentItem: ColumnLayout {
        spacing: Theme.sp3
        RowLayout {
            Layout.fillWidth: true
            FText {
                Layout.fillWidth: true
                text: editor.renaming ? I18n.tr("Rename folder") : editor.target?.name ?? ""
                elide: Text.ElideRight
                font.bold: true
            }
            FIconButton { icon: "close"; accessibleName: I18n.tr("Cancel"); onClicked: editor.close() }
        }
        FTextField {
            id: nameField
            Layout.fillWidth: true
            placeholder: I18n.tr("New folder name")
            icon: "create_new_folder"
            input.maximumLength: 64
            onAccepted: editor.save()
        }
        FText {
            visible: editor.duplicate
            text: I18n.tr("That folder name is already in use")
            font.pixelSize: Theme.fsSm
        }
        FButton {
            Layout.fillWidth: true
            text: editor.renaming ? I18n.tr("Rename") : I18n.tr("Create folder")
            disabled: !editor.title || editor.duplicate
            onClicked: editor.save()
        }
        FDropdown {
            Layout.fillWidth: true
            visible: !editor.renaming && options.length > 0
            placeholder: I18n.tr("Move to folder…")
            options: editor.config.folders.filter(f => f.id !== editor.owner?.id)
                .map(f => ({value: f.id, label: f.name}))
            onSelected: value => editor.move(value)
        }
        FButton {
            Layout.fillWidth: true
            visible: editor.renaming || !!editor.owner
            variant: "outlined"
            text: editor.renaming ? I18n.tr("Ungroup apps") : I18n.tr("Remove from folder")
            onClicked: {
                if (!editor.renaming) {
                    editor.move("");
                    return;
                }
                editor.config.folders = editor.config.folders.filter(f => f.id !== editor.target.id);
                editor.close();
            }
        }
    }
}
