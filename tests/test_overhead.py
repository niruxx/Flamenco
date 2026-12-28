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


if __name__ == "__main__":
    unittest.main()
