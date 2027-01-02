"""What the shell only does while something needs it."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHELL = ROOT / "shell"


class OverheadTests(unittest.TestCase):
    def test_who_shows_a_temperature_asks_for_it(self):
        for path in SHELL.rglob("*.qml"):
            text = path.read_text()
            if path.name == "SystemStats.qml" or not re.search(r"SystemStats\.(temp|memTemp|tempHistory)\b", text):
                continue
            with self.subTest(file=str(path.relative_to(SHELL))):
                self.assertRegex(text, r"tempUsers|SystemStats\.hold\(")

    def test_endless_animations_can_stop(self):
        for path in SHELL.rglob("*.qml"):
            lines = path.read_text().split("\n")
            for i, line in enumerate(lines):
                if "Animation.Infinite" not in line:
                    continue
                near = "\n".join(lines[max(0, i - 6):i + 6])
                if path.name == "DoneStep.qml":     # made only with ambient motion on
                    continue
                with self.subTest(place=f"{path.relative_to(SHELL)}:{i + 1}"):
                    self.assertRegex(near, r"running: (?!true)")

    def test_allocator_setting_is_the_same_on_both_sides(self):
        cli = re.search(r'^SHELL_MALLOC = "(.+)"', (ROOT / "bin/flamenco").read_text(), re.M).group(1)
        self.assertIn(f'Quickshell.env("MALLOC_CONF") === "{cli}"', (SHELL / "Commons/Paths.qml").read_text())


class SettingsIndexTests(unittest.TestCase):
    def test_nested_and_computed_settings(self):
        import runpy
        cli = runpy.run_path(str(ROOT / "bin/flamenco"))
        source = '''
        Group {
            // SettingRow { title: "Ignored" }
            SettingRow {
                subtitle: "Braces } {"
                title: I18n.tr("First")
                Button { title: "Child" }
            }
            SettingRow { title: "Computed " + value }
            title: "Parent"
        }
        '''
        rows = list(cli["qml_settings"](source, cli["qml_mask"](source)))
        self.assertEqual(rows, [
            dict(kind="row", title="First", subtitle="Braces } {", group="Parent"),
            dict(kind="group", title="Parent", subtitle="", group=""),
        ])

    def test_index_is_shared(self):
        import os
        import shutil
        import subprocess
        import tempfile
        qs = shutil.which("qs") or shutil.which("quickshell")
        if not qs:
            self.skipTest("requires Quickshell")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(SHELL / "Commons", root / "Commons")
            (root / "Services").mkdir()
            shutil.copy(SHELL / "Services/SettingsIndex.qml", root / "Services")
            helper = root / "reader"
            helper.write_text('#!/bin/sh\necho call >> "$HOME/calls"\necho \'[{"title":"Clock"}]\'\n')
            helper.chmod(0o755)
            (root / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Services
ShellRoot {
    Component.onCompleted: {
        SettingsIndex.ensureLoaded();
        SettingsIndex.ensureLoaded();
    }
    Timer {
        running: SettingsIndex.entries.length > 0
        interval: 100
        onTriggered: {
            SettingsIndex.ensureLoaded();
            console.log("Loaded", SettingsIndex.entries[0].title);
            Qt.quit();
        }
    }
}
""")
            env = dict(os.environ, HOME=tmp, XDG_CACHE_HOME=tmp, XDG_CONFIG_HOME=tmp,
                       QT_QPA_PLATFORM="offscreen", FLAMENCO_BIN=str(helper))
            result = subprocess.run([qs, "-p", str(root / "shell.qml")], env=env,
                                    capture_output=True, text=True, timeout=8)
            self.assertIn("Loaded Clock", result.stdout + result.stderr)
            self.assertEqual((root / "calls").read_text().splitlines(), ["call"])


if __name__ == "__main__":
    unittest.main()
