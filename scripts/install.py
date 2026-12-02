from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("fairytale-pop-poster", "fppc")
TARGETS = {
    "claude": ".claude/skills",
    "codex": ".agents/skills",
    "kimi": ".agents/skills",
    "deepseek": ".dsh/skills",
    "codebuddy": ".codebuddy/skills",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install both fairytale-pop skills without dependencies")
    parser.add_argument("--target", required=True, choices=tuple(TARGETS))
    parser.add_argument("--dest", type=Path, help="Override the skill root, primarily for custom setups and tests")
    parser.add_argument("--force", action="store_true", help="Replace only the two managed skill folders and Kimi shortcut")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.dest.expanduser() if args.dest else Path.home() / TARGETS[args.target]
    managed = [root / name for name in SKILLS]
    if args.target == "kimi":
        managed.append(root / "fpp.md")
    conflicts = [path for path in managed if path.exists() or path.is_symlink()]
    if conflicts and not args.force:
        print("error: managed destinations exist; use --force to replace them:", file=sys.stderr)
        for path in conflicts:
            print(f"  {path}", file=sys.stderr)
        return 1
    root.mkdir(parents=True, exist_ok=True)
    for path in conflicts:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()
    for name in SKILLS:
        shutil.copytree(ROOT / "skills" / name, root / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        print(f"installed: {root / name}")
    if args.target == "kimi":
        shutil.copy2(ROOT / "commands" / "fpp.md", root / "fpp.md")
        print(f"installed: {root / 'fpp.md'}")
    print(f"target={args.target} root={root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
