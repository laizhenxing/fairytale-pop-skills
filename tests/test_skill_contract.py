from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class SkillContractTests(unittest.TestCase):
    def test_open_standard_frontmatter_and_host_neutrality(self):
        forbidden = ("KIMI_SKILL_DIR", "ReadMediaFile", "AskUserQuestion", "web-access", "disableModelInvocation")
        for name in ("fairytale-pop-poster", "fppc"):
            text = (SKILLS / name / "SKILL.md").read_text()
            match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
            self.assertIsNotNone(match, name)
            keys = [line.split(":", 1)[0] for line in match.group(1).splitlines() if line and not line.startswith(" ")]
            self.assertEqual(keys, ["name", "description"], name)
            self.assertIn(f"name: {name}\n", match.group(1) + "\n")
            for token in forbidden:
                self.assertNotIn(token, text, f"{name}: {token}")

    def test_relative_resources_and_composite_dependency(self):
        poster = (SKILLS / "fairytale-pop-poster" / "SKILL.md").read_text()
        composite = (SKILLS / "fppc" / "SKILL.md").read_text()
        self.assertIn("references/prompt-template.md", poster)
        self.assertIn("未生成", poster)
        self.assertIn("../fairytale-pop-poster", composite)
        self.assertIn("scripts/compose.py", composite)
        self.assertIn("references/layout-rules.md", composite)

    def test_batch_rules_do_not_require_swift(self):
        text = (SKILLS / "fppc" / "references" / "batch-rules.md").read_text()
        self.assertIn("compose.py", text)
        self.assertNotIn("复用现有 compose.swift", text)


if __name__ == "__main__":
    unittest.main()
