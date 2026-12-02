from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "install.py"
TARGETS = {
    "claude": ".claude/skills",
    "codex": ".agents/skills",
    "kimi": ".agents/skills",
    "deepseek": ".dsh/skills",
    "codebuddy": ".codebuddy/skills",
}


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name)
        self.env = os.environ.copy()
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home))

    def tearDown(self):
        self.temp.cleanup()

    def install(self, target, *extra, expect=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--target", target, *extra],
            cwd=ROOT, env=self.env, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, expect, result.stderr)
        return result

    def test_default_target_paths_and_complete_pair(self):
        for target, relative in TARGETS.items():
            with self.subTest(target=target), tempfile.TemporaryDirectory() as isolated:
                self.home = Path(isolated)
                self.env.update(HOME=str(self.home), USERPROFILE=str(self.home))
                root = self.home / relative
                self.install(target)
                for skill in ("fairytale-pop-poster", "fppc"):
                    self.assertTrue((root / skill / "SKILL.md").is_file())
                self.assertEqual((root / "fpp.md").is_file(), target == "kimi")
                for path in (self.home / ".claude", self.home / ".agents", self.home / ".dsh", self.home / ".codebuddy"):
                    if path != root.parent:
                        self.assertFalse(path.exists())

    def test_no_overwrite_and_force_replaces_only_managed_paths(self):
        root = self.home / ".agents/skills"
        self.install("codex")
        marker = root / "fairytale-pop-poster" / "marker.txt"
        marker.write_text("keep")
        self.install("codex", expect=1)
        self.assertEqual(marker.read_text(), "keep")
        self.install("codex", "--force")
        self.assertFalse(marker.exists())
        self.assertTrue((root / "fppc" / "SKILL.md").is_file())

    def test_custom_destination(self):
        destination = self.home / "custom"
        self.install("claude", "--dest", str(destination))
        self.assertTrue((destination / "fairytale-pop-poster" / "SKILL.md").is_file())
        self.assertTrue((destination / "fppc" / "scripts" / "compose.py").is_file())


if __name__ == "__main__":
    unittest.main()
