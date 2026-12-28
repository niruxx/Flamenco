"""Load the real workspaces widget with stub workspaces and measure its labels."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")
NAMES = ["workspace-1", "workspace-12", "web", "A", "", "a very long name"]


@unittest.skipUnless(QS, "Quickshell is needed for the workspaces widget test")
class WorkspaceLabelTests(unittest.TestCase):
    def test_numbers_fit_their_squares_with_named_workspaces(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        for part in ("Commons", "Widgets"):
            shutil.copytree(ROOT / "shell" / part, root / part)
        (root / "Bar").mkdir()
        shutil.copy(ROOT / "shell/Modules/Bar/Widgets/Workspaces.qml", root / "Bar/Workspaces.qml")
        (root / "Services").mkdir()
        spaces = [{"id": str(i), "idx": i, "name": n, "is_active": i == 1} for i, n in enumerate(NAMES, 1)]
        (root / "Services/Niri.qml").write_text(f"""pragma Singleton
import Quickshell

Singleton {{
    function workspacesOn(screen) {{ return {json.dumps(spaces)}; }}
    function windowsOn(id) {{ return []; }}
}}
""")
        (root / "Services/Apps.qml").write_text("""pragma Singleton
import Quickshell

Singleton {
    function iconFor(id) { return ""; }
}
""")
        (root / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Bar

ShellRoot {
    Workspaces { id: bar }
    function labels(item) {
        let out = [];
        for (const c of item.children) {
            if (c.text !== undefined && c.visible && c.parent.info)
                out.push([String(c.text), c.implicitWidth, c.parent.main]);
            out = out.concat(labels(c));
        }
        return out;
    }
    Timer {
        running: Settings.ready
        interval: 300
        onTriggered: {
            Settings.data.bar.workspaceStyle = "numbers";
            console.log("LABELS", JSON.stringify(labels(bar)));
            Qt.quit();
        }
    }
}
""")
        env = dict(os.environ, XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"),
                   QT_QPA_PLATFORM="offscreen")
        result = subprocess.run([QS, "-p", str(root / "shell.qml")], env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, timeout=10)
        self.assertIn("LABELS ", result.stdout)
        labels = json.JSONDecoder().raw_decode(result.stdout.split("LABELS ", 1)[1])[0]
        self.assertEqual([text for text, _, _ in labels], ["1", "12", "3", "A", "5", "6"])
        for text, width, square in labels:
            self.assertLessEqual(width, square, text)


if __name__ == "__main__":
    unittest.main()
