from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SKILLS = ("fairytale-pop-poster", "fppc")
RUNTIME_FILES = {
    "fairytale-pop-poster": (
        "SKILL.md",
        "references/prompt-template.md",
        "references/batch-rules.md",
    ),
    "fppc": (
        "SKILL.md",
        "requirements.txt",
        "references/layout-rules.md",
        "references/batch-rules.md",
        "scripts/compose.py",
        "scripts/compose.swift",
    ),
}
HEADERS = {
    "fairytale-pop-poster": "# 豆包电脑版自定义技能：童话波普单幅海报\n\n在豆包电脑版工作任务中选择创建自定义技能，将本文件完整提供给它。保留以下技能名、触发条件、工作流程和资源内容；有参考图生图能力时生成，没有时只返回提示词。\n\n",
    "fppc": "# 豆包电脑版自定义技能：童话波普合成图\n\n在豆包电脑版工作任务中选择创建自定义技能，将本文件完整提供给它。先创建 fairytale-pop-poster，再创建 fppc。合成脚本需要 Python 3.10+ 与 Pillow 10+；没有生图能力时只返回提示词，不伪造合成图。\n\n",
}


def build_packages() -> None:
    DIST.mkdir(exist_ok=True)
    for skill, files in RUNTIME_FILES.items():
        for suffix in ("zip", "skill"):
            destination = DIST / f"{skill}.{suffix}"
            with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
                for relative in files:
                    archive.write(ROOT / "skills" / skill / relative, f"{skill}/{relative}")


def build_doubao_adapters() -> None:
    destination = ROOT / "adapters" / "doubao"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, skill in (("fpp.md", "fairytale-pop-poster"), ("fppc.md", "fppc")):
        sections = [HEADERS[skill]]
        for relative in RUNTIME_FILES[skill]:
            if relative.endswith((".md", ".py", ".txt")):
                content = (ROOT / "skills" / skill / relative).read_text()
                sections.append(f"\n## 文件：{skill}/{relative}\n\n````text\n{content}\n````\n")
        (destination / filename).write_text("".join(sections))


if __name__ == "__main__":
    build_packages()
    build_doubao_adapters()
    print("PASS: built ZIP, .skill, and Doubao adapter deliverables")
