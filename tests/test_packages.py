from pathlib import Path
import subprocess
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_packages.py")], cwd=ROOT, check=True)

    def test_runtime_packages(self):
        for name in ("fairytale-pop-poster", "fppc"):
            for suffix in ("zip", "skill"):
                path = ROOT / "dist" / f"{name}.{suffix}"
                self.assertTrue(path.is_file())
                with zipfile.ZipFile(path) as archive:
                    self.assertIsNone(archive.testzip())
                    names = set(archive.namelist())
                    self.assertIn(f"{name}/SKILL.md", names)
                    self.assertFalse(any("/tests/" in item or "/evals/" in item or "/docs/" in item for item in names))
                    source = (ROOT / "skills" / name / "SKILL.md").read_bytes()
                    self.assertEqual(archive.read(f"{name}/SKILL.md"), source)
        with zipfile.ZipFile(ROOT / "dist" / "fppc.zip") as archive:
            self.assertIn("fppc/scripts/compose.py", archive.namelist())
            self.assertIn("fppc/requirements.txt", archive.namelist())

    def test_doubao_adapters_embed_current_workflows(self):
        for filename, skill in (("fpp.md", "fairytale-pop-poster"), ("fppc.md", "fppc")):
            adapter = (ROOT / "adapters" / "doubao" / filename).read_text()
            source = (ROOT / "skills" / skill / "SKILL.md").read_text()
            self.assertIn("豆包电脑版", adapter)
            self.assertIn(source, adapter)
        self.assertIn("compose.py", (ROOT / "adapters" / "doubao" / "fppc.md").read_text())


if __name__ == "__main__":
    unittest.main()
