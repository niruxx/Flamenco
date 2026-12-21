"""Exercise the QML guard with small, intentionally invalid components."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "tools/qmlcheck.py"


class QmlCheckTests(unittest.TestCase):
    def test_rejects_load_and_scope_errors(self):
        cases = [
            ("Item { id: outer; component Tile: Item { width: outer.width } }", "inline component"),
            ("Item { readonly property real amount: 0; Behavior on amount { NumberAnimation {} } }", "readonly"),
            ("PanelWindow { Behavior on opacity { NumberAnimation {} } }", "non-Item"),
            ("Timer { Behavior on interval { NumberAnimation {} } }", "non-Item"),
            ("Slide { Timer {} }", "no default property"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "Slide.qml").write_text("import QtQuick\nNumberAnimation {}")
            for body, expected in cases:
                with self.subTest(expected=expected):
                    (Path(tmp) / "Example.qml").write_text("import QtQuick\n" + body)
                    result = subprocess.run([sys.executable, CHECK, tmp], text=True,
                                            capture_output=True)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn(expected, result.stdout)
