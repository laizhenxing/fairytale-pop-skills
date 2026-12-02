# Universal Agent Skills Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make both fairytale-pop skills portable across mainstream Agent Skills hosts, with cross-platform composition, safe installation, standard packages, and honest host-specific verification.

**Architecture:** Keep two open-standard skills and a Kimi-only shortcut, replace host-specific instructions with capability-based workflows, and install both skills together. Add a Pillow compositor with the same geometry as the Swift implementation, a standard-library installer and package builder, then validate local and remote deliverables.

**Tech Stack:** Agent Skills `SKILL.md`, Python 3.10+, Pillow 10+, Python `unittest`, Swift/AppKit, GitHub, `uv` for isolated test dependencies.

## Global Constraints

- Work in `/Users/xingxiaoli/Code/fairytale-pop-skills/` on `main`; do not modify the original source projects.
- Only port workflows: no image-generation API backend and no claim that a prompt is a generated image.
- Both runtime `SKILL.md` files use only `name` and `description` frontmatter and contain no `KIMI_SKILL_DIR`, `ReadMediaFile`, `AskUserQuestion`, or `web-access` dependency.
- Install both skills together; default to no overwrite and replace only explicit target paths with `--force`.
- Python compositor requires Python 3.10+ and Pillow 10+; never install runtime dependencies silently.
- Keep the existing Swift implementation and Kimi `/fpp` behavior.
- WorkBuddy Desktop receives ZIP imports; Doubao receives custom-skill creation documents, not an invented directory installer.
- Mark unexecuted hosts and operating systems as unverified.
- Commit each completed task; push only after all local checks pass, never force-push.

---

### Task 1: Make Both Skill Definitions Host-Neutral

**Files:**
- Modify: `skills/fairytale-pop-poster/SKILL.md`
- Modify: `skills/fppc/SKILL.md`
- Modify: `skills/fppc/references/batch-rules.md`
- Create: `tests/test_skill_contract.py`

**Interfaces:**
- Consumes: existing style, output, and batch contracts.
- Produces: portable `fairytale-pop-poster` and `fppc` workflows; `fppc` consumes the sibling `fairytale-pop-poster` directory.

- [ ] **Step 1: Write the failing portability contract test**

Create `tests/test_skill_contract.py`:

```python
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
```

- [ ] **Step 2: Run the test and confirm the current skills fail**

Run: `python3 -m unittest tests.test_skill_contract -v`

Expected: FAIL on host-specific frontmatter or `ReadMediaFile` and on the missing Python compositor reference.

- [ ] **Step 3: Replace poster `SKILL.md` with this portable workflow**

```markdown
---
name: fairytale-pop-poster
description: Use when the user provides a reference image or image folder and asks to generate, redraw, or transform it into a cute fairytale retro pop-art poster, including “生成”, “图生图”, “童话波普”, “萌系插画”, “赛璐璐贴纸海报”, or a 3:4 single illustration without the original photo. Also use for folder batches with shared parameters.
---

# Fairytale Pop Poster

Create one new 3:4 illustration from each reference image. The reference guides subject, action, clothing, scene, and palette; its pixels never appear in the delivered artwork.

Resolve every relative resource from this `SKILL.md` file's directory, not from the current working directory.

## Workflow

1. Determine whether the input is a file or directory. For a directory, read `references/batch-rules.md`, enumerate current-level images with the host's file or shell capability, and process them serially. Do not recurse or invoke this skill recursively.
2. Read each reference with the host's image viewing or vision capability. Record exact subject count, identifying features, pose, direction, key objects, and environment. If vision is unavailable, ask the user to provide the image in a supported way and stop before inventing observations.
3. Choose a 2–4 word English title, short handwritten subtitle, 4–6 source-derived candy colors, and 5–9 related decorations. Respect explicit user titles and content.
4. Read `references/prompt-template.md` and replace every slot with current observations. Keep the style consistent without forcing a fixed palette or scene.
5. If the user asks to generate and the host has an image-generation tool that accepts reference images, use it to produce and save an actual image. Use the host's authenticated generation capability; do not require a specific browser automation skill or API backend.
6. If no suitable generation tool exists, return the complete prompt and clearly state `未生成：当前 Agent 没有可用的参考图生图工具。` Never describe the prompt as an image or claim that a file was generated.
7. For a generated single image, save under the user's Pictures directory with a concise semantic Chinese filename, normally PNG at 1086 × 1448 or another exact 3:4 size. Honor an exact non-overwriting destination supplied by the caller. For a folder batch, use `references/batch-rules.md`.
8. Open every saved image with the host's image viewer and check the output contract. Correct failures before delivery. If the host cannot inspect images, state that visual verification was unavailable instead of claiming it passed.
9. For generated output, return paths, previews when supported, verified size, and confirmation that no source panel is present. For prompt-only output, return the prompt and limitation. For batches, report total, succeeded, failed, output directory, and per-file reasons without listing failed files as outputs.

Only return a prompt without attempting generation when the user explicitly requests a prompt, dry run, or planning, or when step 6 applies. A dry-run folder batch lists files and the execution plan without reading images, creating directories, or accessing generation services.

## Output contract

| Element | Required result |
|---|---|
| Canvas | One 3:4 vertical illustration, not the source aspect ratio |
| Source use | Reference only; no original, crop, thumbnail, comparison, or split screen |
| Subject | Same count and recognizable features, action, direction, clothing, and key props |
| Style | Cute Japanese fairytale anime, retro pop art, two-level cel shading, die-cut sticker aesthetic |
| Linework | Slightly hand-drawn dark brown or color-matched thick outlines |
| Background | Warm cream paper with an irregular cloud, petal, or organic rounded scene frame |
| Typography | Two-line rounded retro English bubble title, offset shadow, handwritten subtitle |
| Decoration | Source-related stickers and sparse corner halftone dots without covering the subject |
| Verification | Every generated file is opened and inspected when the host supports image viewing |

Stop and correct a generated result if it contains the source photo, lacks the bubble title, changes subject count, uses the wrong ratio, or is reported as visually verified without inspection. If correction is impossible, report the failure rather than delivering it as verified.

## Example

Input: `/Users/xingxiaoli/Pictures/horse.jpg 生成`

With generation capability: inspect the horse and snow, choose “SNOW RUN”, generate a 3:4 illustration, save and inspect it, then return its path and preview. Without generation capability: return the complete “SNOW RUN” prompt and the explicit `未生成` limitation.
```

- [ ] **Step 4: Replace composite `SKILL.md` with this portable workflow**

```markdown
---
name: fppc
description: Use when the user wants an original image and its newly drawn fairytale pop illustration combined into one PNG, side by side or vertically, for one image or a current-level folder batch. Requires the sibling fairytale-pop-poster skill.
---

# Fairytale Pop Composite

Combine the complete original and a new fairytale pop illustration into one delivery image. The sibling `../fairytale-pop-poster` workflow creates the illustration; this skill controls layout and composition.

Resolve resources from this `SKILL.md` file's directory. Resolve the poster skill as `../fairytale-pop-poster/SKILL.md` relative to this file. If it is missing, stop and ask the user to install both skills together.

## Parse input

1. Read the complete file or folder path, layout, title, and generation or dry-run request from the user's arguments. Paths with spaces remain one argument.
2. For a folder, read `references/batch-rules.md`, list current-level images, and process them serially without recursion. Stop when no supported images exist. Dry run lists the plan without reading images or creating outputs.
3. Inspect each original with the host's image viewer before generation. Missing or unreadable input fails that item without generation.
4. Accept only `左右` or `上下`. If neither is explicit, ask the user once using the host's question capability: `左右：原图在左，新图在右` or `上下：原图在上，新图在下`. Do not choose silently or ask once per file.
5. A prompt-only or dry-run request does not access generation services or create composites.

## Generate the intermediate illustration

Use the host's skill invocation capability to invoke `fairytale-pop-poster`, or read and follow `../fairytale-pop-poster/SKILL.md` when skill-to-skill invocation is unavailable. Pass one original path, any explicit title, the generation request, and a caller-supplied non-overwriting output destination. Remove only the composite layout word.

Require the poster workflow's actual saved and inspected illustration path before composing. If the host has no generation tool, return its complete prompt and `未生成：无法制作合成图，当前 Agent 没有可用的参考图生图工具。` Do not create an original-only panel or claim success. For folder batches, use `illustrations/<source-stem>-fpp.png` and never pass the whole folder to the poster workflow at once.

## Compose

Read `references/layout-rules.md`. Map `左右` to `horizontal` and `上下` to `vertical`.

Prefer the cross-platform compositor with Python 3.10+ and Pillow 10+:

```bash
python3 "<this-skill-directory>/scripts/compose.py" \
  --original "<original-path>" \
  --generated "<generated-path>" \
  --layout "<horizontal-or-vertical>" \
  --output "<non-overwriting-output-path>"
```

On Windows, use `py` when that is the available Python launcher. If Python or Pillow is missing, tell the user to install `skills/fppc/requirements.txt` explicitly. On macOS only, `scripts/compose.swift` may be compiled and used as the fallback with identical arguments. Do not attempt Swift on Linux or Windows.

For one image, save under the user's Pictures directory using `fairytale-pop-composite-<layout>-<timestamp>.png`. For folders, follow `references/batch-rules.md`. Never overwrite an existing output. Do not copy, rename, or relabel the intermediate illustration as a composite.

## Verify and deliver

Open the saved PNG with the host's image viewer. Check that the original is complete and uncropped, each image appears once, ordering is correct, and the generated illustration remains 3:4. If visual inspection is unavailable, state that it was not visually verified.

Return only the composite path or preview, not the intermediate illustration as a second deliverable. Keep the intermediate file. For batches, record each failure and continue; report total, succeeded, failed, output directory, composite paths, and failure reasons.
```

- [ ] **Step 5: Update the composite batch rule**

Replace `复用现有 compose.swift` with `优先运行本技能的 scripts/compose.py；仅在 macOS 明确选择 Swift 备用实现` in `skills/fppc/references/batch-rules.md`.

- [ ] **Step 6: Run the portability test and commit**

Run: `python3 -m unittest tests.test_skill_contract -v`

Expected: three tests PASS.

```bash
git add skills/fairytale-pop-poster/SKILL.md skills/fppc/SKILL.md skills/fppc/references/batch-rules.md tests/test_skill_contract.py
git commit -m "feat: make skill workflows host neutral"
```

### Task 2: Add the Cross-Platform Pillow Compositor

**Files:**
- Create: `skills/fppc/scripts/compose.py`
- Create: `skills/fppc/requirements.txt`
- Create: `skills/fppc/tests/test_compose.py`

**Interfaces:**
- Consumes: generated image dimensions and the geometry in `references/layout-rules.md`.
- Produces: `compose.py --original PATH --generated PATH --layout horizontal|vertical --output PATH`, returning 0 and printing `output=... width=... height=...` on success.

- [ ] **Step 1: Write failing Python compositor tests**

Create `skills/fppc/tests/test_compose.py`:

```python
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "compose.py"
CREAM = (247, 242, 232)


class ComposeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def image(self, name, size, color, fmt=None):
        path = self.root / name
        Image.new("RGB", size, color).save(path, format=fmt)
        return path

    def run_compose(self, original, generated, layout, output=None, expect=0):
        output = output or self.root / f"{layout}.png"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--original", str(original), "--generated", str(generated),
             "--layout", layout, "--output", str(output)],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, expect, result.stderr)
        return output, result

    def assert_pixel_close(self, image, position, expected):
        actual = image.getpixel(position)
        self.assertTrue(all(abs(a - e) <= 2 for a, e in zip(actual, expected)), (position, actual, expected))

    def test_horizontal_geometry_order_and_uncropped_original(self):
        original = self.image("original.jpg", (200, 100), (220, 40, 50))
        generated = self.image("generated.webp", (300, 400), (20, 80, 220))
        output, result = self.run_compose(original, generated, "horizontal")
        with Image.open(output) as image:
            self.assertEqual(image.size, (648, 432))
            self.assert_pixel_close(image, (166, 216), (220, 40, 50))
            self.assert_pixel_close(image, (482, 216), (20, 80, 220))
            self.assertEqual(image.getpixel((166, 32)), CREAM)
        self.assertIn("width=648 height=432", result.stdout)

    def test_vertical_geometry_order(self):
        original = self.image("original.png", (200, 100), (220, 40, 50))
        generated = self.image("generated.png", (300, 400), (20, 80, 220))
        output, _ = self.run_compose(original, generated, "vertical")
        with Image.open(output) as image:
            self.assertEqual(image.size, (332, 848))
            self.assertEqual(image.getpixel((166, 216)), (220, 40, 50))
            self.assertEqual(image.getpixel((166, 632)), (20, 80, 220))
            self.assertEqual(image.getpixel((166, 32)), CREAM)

    def test_refuses_overwrite_and_invalid_layout(self):
        original = self.image("original.png", (200, 100), (1, 2, 3))
        generated = self.image("generated.png", (300, 400), (4, 5, 6))
        output, _ = self.run_compose(original, generated, "horizontal")
        before = output.read_bytes()
        _, result = self.run_compose(original, generated, "horizontal", output, expect=1)
        self.assertIn("output exists", result.stderr)
        self.assertEqual(output.read_bytes(), before)
        _, result = self.run_compose(original, generated, "diagonal", expect=2)
        self.assertIn("invalid choice", result.stderr)

    def test_missing_input_is_a_clean_error(self):
        generated = self.image("generated.png", (300, 400), (4, 5, 6))
        _, result = self.run_compose(self.root / "missing.png", generated, "horizontal", expect=1)
        self.assertIn("cannot decode image", result.stderr)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests and confirm failure because the implementation is absent**

Run: `uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v`

Expected: all four tests FAIL with `No such file or directory` for `compose.py`.

- [ ] **Step 3: Implement `compose.py` and dependency declaration**

Create `skills/fppc/requirements.txt`:

```text
Pillow>=10
```

Create `skills/fppc/scripts/compose.py`:

```python
from __future__ import annotations

import argparse
from pathlib import Path
import sys

try:
    from PIL import Image, ImageOps
except ImportError:
    print("error: Pillow 10+ is required; install skills/fppc/requirements.txt", file=sys.stderr)
    raise SystemExit(1)

CREAM = (247, 242, 232)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Compose an uncropped original and generated illustration")
    result.add_argument("--original", required=True, type=Path)
    result.add_argument("--generated", required=True, type=Path)
    result.add_argument("--layout", required=True, choices=("horizontal", "vertical"))
    result.add_argument("--output", required=True, type=Path)
    return result


def load(path: Path) -> Image.Image:
    try:
        with Image.open(path) as source:
            return ImageOps.exif_transpose(source).convert("RGBA")
    except (OSError, ValueError) as error:
        raise RuntimeError(f"cannot decode image: {path}") from error


def contain(image: Image.Image, width: int, height: int) -> Image.Image:
    resized = ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)
    panel = Image.new("RGBA", (width, height), CREAM + (255,))
    position = ((width - resized.width) // 2, (height - resized.height) // 2)
    panel.alpha_composite(resized, position)
    return panel


def compose(original_path: Path, generated_path: Path, layout: str, output: Path) -> tuple[int, int]:
    if output.exists():
        raise RuntimeError(f"output exists: {output}")
    original = load(original_path)
    generated = load(generated_path)
    width, height = generated.size
    if width < 1 or height < 1:
        raise RuntimeError(f"cannot decode image: {generated_path}")
    margin = max(16, int(height * 0.0125 + 0.5))
    if layout == "horizontal":
        size = (3 * margin + 2 * width, height + 2 * margin)
        original_position = (margin, margin)
        generated_position = (2 * margin + width, margin)
    else:
        size = (width + 2 * margin, 3 * margin + 2 * height)
        original_position = (margin, margin)
        generated_position = (margin, 2 * margin + height)
    canvas = Image.new("RGBA", size, CREAM + (255,))
    canvas.alpha_composite(contain(original, width, height), original_position)
    canvas.alpha_composite(generated, generated_position)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        canvas.convert("RGB").save(output, format="PNG")
    except OSError as error:
        raise RuntimeError(f"cannot write output: {output}") from error
    return size


def main() -> int:
    args = parser().parse_args()
    try:
        width, height = compose(args.original, args.generated, args.layout, args.output)
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"output={args.output} width={width} height={height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run Python and Swift tests**

```bash
uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-swift-check
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-swift-check
```

Expected: four Python tests PASS and Swift prints `PASS: horizontal and vertical composition, dimensions, ordering, and uncropped original`.

- [ ] **Step 5: Commit**

```bash
git add skills/fppc/scripts/compose.py skills/fppc/requirements.txt skills/fppc/tests/test_compose.py
git commit -m "feat: add cross platform Pillow compositor"
```

### Task 3: Add the Safe Multi-Host Installer

**Files:**
- Create: `scripts/install.py`
- Create: `tests/test_install.py`

**Interfaces:**
- Consumes: repository `skills/`, `commands/fpp.md`, and target name `claude|codex|kimi|deepseek|codebuddy`.
- Produces: both skills under the selected root, plus `fpp.md` for Kimi; `--dest PATH` overrides the root and `--force` replaces only managed destinations.

- [ ] **Step 1: Write failing installer tests**

Create `tests/test_install.py`:

```python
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
```

- [ ] **Step 2: Run tests and confirm failure because installer is absent**

Run: `python3 -m unittest tests.test_install -v`

Expected: three tests FAIL with `No such file or directory` for `scripts/install.py`.

- [ ] **Step 3: Implement `scripts/install.py`**

```python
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
```

- [ ] **Step 4: Run tests and commit**

Run: `python3 -m unittest tests.test_install -v`

Expected: three tests PASS.

```bash
git add scripts/install.py tests/test_install.py
git commit -m "feat: add safe multi host installer"
```

### Task 4: Build Doubao Adapters, Packages, and User Documentation

**Files:**
- Create: `scripts/build_packages.py`
- Create: `adapters/doubao/fpp.md`
- Create: `adapters/doubao/fppc.md`
- Create: `tests/test_packages.py`
- Create: `dist/fairytale-pop-poster.zip`
- Create: `dist/fppc.zip`
- Modify: `dist/fairytale-pop-poster.skill`
- Modify: `dist/fppc.skill`
- Modify: `README.md`

**Interfaces:**
- Consumes: portable skills and runtime resources from Tasks 1–3.
- Produces: reproducible ZIP/`.skill` packages and self-contained Doubao custom-creation documents.

- [ ] **Step 1: Write failing package tests**

Create `tests/test_packages.py`:

```python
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
```

- [ ] **Step 2: Run package tests and confirm failure**

Run: `python3 -m unittest tests.test_packages -v`

Expected: FAIL because `scripts/build_packages.py` is absent.

- [ ] **Step 3: Implement the deterministic package builder**

Create `scripts/build_packages.py`:

```python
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
```

- [ ] **Step 4: Replace README with complete installation and compatibility instructions**

Use this content:

````markdown
# Fairytale Pop Skills

两个遵循 Agent Skills 开放标准的童话波普插画工作流程：

- **fairytale-pop-poster**：按照参考图重新绘制 3:4 单幅插画海报，交付图不包含原照片。
- **fppc**：将完整原图与新插画合成为左右或上下构图的一张 PNG。

支持单张图片和当前层文件夹批处理。批处理支持 JPG、JPEG、PNG、WebP，不递归子目录，串行处理，单张失败继续，不覆盖已有文件。

## 能力边界

本仓库只提供通用工作流程，不捆绑生图 API。宿主具备接受参考图的生图工具时会实际生成、保存并读回检查；没有时返回完整提示词，并明确标注“未生成”。Claude Code、Codex 等宿主是否实际出图取决于当前配置的工具。

`fppc` 依赖 `fairytale-pop-poster`，请始终同时安装两个技能。

## 安装

需要 Python 3.10+。安装器本身只使用标准库，不会安装依赖或覆盖已有技能。

```bash
python3 scripts/install.py --target claude     # ~/.claude/skills/
python3 scripts/install.py --target codex      # ~/.agents/skills/
python3 scripts/install.py --target kimi       # ~/.agents/skills/ + fpp.md
python3 scripts/install.py --target deepseek   # ~/.dsh/skills/
python3 scripts/install.py --target codebuddy  # ~/.codebuddy/skills/
```

Windows 可使用 `py scripts/install.py ...`。重复安装默认停止；确认要替换这两个技能时追加 `--force`。自定义目录使用 `--dest /完整路径`。

### WorkBuddy Desktop

打开“技能 → 添加技能 → 上传技能”，先导入 `dist/fairytale-pop-poster.zip`，再导入 `dist/fppc.zip`。官方文档：https://www.workbuddy.ai/docs/zh/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills

### 豆包电脑版

在工作任务中创建两个自定义技能，分别使用：

- `adapters/doubao/fpp.md`
- `adapters/doubao/fppc.md`

这些文件包含当前完整技能正文和资源。豆包采用自定义技能创建方式，不使用未公开的文件目录安装协议。

### 合成器依赖

只有实际运行 `fppc` 合成时需要 Pillow 10+。请明确执行：

```bash
python3 -m pip install -r skills/fppc/requirements.txt
```

macOS 也可编译 `skills/fppc/scripts/compose.swift` 作为备用。Python 合成器用于 macOS、Linux、Windows。

## 调用

| 宿主 | 调用方式 |
|---|---|
| Kimi Code | `/fpp 图片路径 生成`、`/fppc 图片路径 生成` |
| Claude Code | `/fairytale-pop-poster 图片路径 生成`、`/fppc 图片路径 生成` |
| Codex | `$fairytale-pop-poster 图片路径 生成`、`$fppc 图片路径 生成` |
| DeepSeek Harness | 选择技能或使用自然语言提供图片路径和“生成” |
| WorkBuddy | 在技能列表选择技能，提供图片和“生成” |
| 豆包电脑版 | 选择对应自定义技能，提供图片和“生成” |

将“图片路径”替换为单张图片或文件夹的完整路径。`fppc` 会在生图前询问一次左右或上下构图。

## 验证

```bash
python3 -m unittest tests.test_skill_contract tests.test_install tests.test_packages -v
uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-test
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-test
python3 scripts/build_packages.py
```

Swift 测试仅在 macOS 运行。仓库测试不表示所有宿主均已完成真实生图验收；各宿主和操作系统以实际运行结果为准。

## 仓库结构

```text
skills/            两个开放标准技能及测试
scripts/install.py 多宿主安装器
scripts/build_packages.py ZIP、.skill 和豆包适配器构建
adapters/doubao/   豆包自定义技能创建文档
commands/fpp.md    Kimi /fpp 纯转发器
dist/              可安装 ZIP 与 .skill 包
tests/             安装、格式和打包测试
```

## 许可证

当前未选择开源许可证。复制、修改或再发布前请先联系仓库所有者。
````

- [ ] **Step 5: Build and run package tests**

```bash
python3 scripts/build_packages.py
python3 -m unittest tests.test_packages -v
```

Expected: two tests PASS; ZIP and `.skill` files contain runtime files only, and Doubao adapters embed the current skill definitions.

- [ ] **Step 6: Commit**

```bash
git add README.md scripts/build_packages.py adapters dist tests/test_packages.py
git commit -m "feat: add universal packages and host documentation"
```

### Task 5: Run Full Verification and Publish

**Files:**
- Verify: all repository runtime and test files.
- Publish: `origin/main` at `git@github.com:laizhenxing/fairytale-pop-skills.git`.

**Interfaces:**
- Consumes: all preceding commits.
- Produces: verified public remote `main` and a fresh-clone verification record in the final response.

- [ ] **Step 1: Run every automated check**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
python3 -m unittest discover -s tests -v
uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-universal-check
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-universal-check
python3 scripts/build_packages.py
unzip -t dist/fairytale-pop-poster.zip
unzip -t dist/fppc.zip
unzip -t dist/fairytale-pop-poster.skill
unzip -t dist/fppc.skill
ruby -ryaml -e 'ARGV.each { |f| m = File.read(f).match(/\A---\s*\n(.*?)\n---\s*\n/m) or abort("missing frontmatter"); YAML.safe_load(m[1]); puts "PASS YAML: #{f}" }' skills/fairytale-pop-poster/SKILL.md skills/fppc/SKILL.md
git diff --check
```

Expected: all unit tests pass, both compositors pass, all archives report no errors, YAML parses, and `git diff --check` has no output.

- [ ] **Step 2: Check available host CLIs without claiming unrun hosts**

```bash
claude --version
codex --version
```

Expected: installed CLI versions print successfully. DeepSeek Harness, CodeBuddy, and WorkBuddy commands were not found during planning, so their live runtime checks remain `未实测`; Doubao Desktop also remains `未实测`. Do not mark them runtime-verified based only on copied files.

- [ ] **Step 3: Test temporary project-scoped discovery where supported**

Create two temporary projects outside the repository. Install with `--dest <temp-claude>/.claude/skills` and `--dest <temp-codex>/.agents/skills`. Run a prompt-only dry run with each available CLI from its corresponding project, requesting `/fairytale-pop-poster 干跑` for Claude and `$fairytale-pop-poster 干跑` for Codex. Use each CLI's documented noninteractive mode and no-write/no-tool settings where available. The expected result is recognition of the installed skill and a dry-run plan without generated files. If authentication or CLI policy blocks this check, preserve the successful filesystem installation tests and report the host as `安装测试通过，真实模型调用未验证`; do not weaken tests or claim discovery.

- [ ] **Step 4: Commit verification-only corrections and confirm a clean tree**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
git status --short
git diff --check
```

If verification required documentation or implementation corrections, review and commit only those changes with `git commit -m "fix: close universal skill verification gaps"`. Otherwise no commit is required. Finish with `test -z "$(git status --porcelain)"`.

- [ ] **Step 5: Push and verify the remote commit**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
git push origin main
test "$(git ls-remote origin refs/heads/main | awk '{print $1}')" = "$(git rev-parse HEAD)"
```

Expected: remote `main` equals local `HEAD`; no force flag.

- [ ] **Step 6: Verify a fresh remote clone and clean temporary files**

```bash
test ! -e /tmp/fairytale-pop-skills-universal-check
git clone git@github.com:laizhenxing/fairytale-pop-skills.git /tmp/fairytale-pop-skills-universal-check
cd /tmp/fairytale-pop-skills-universal-check
python3 -m unittest discover -s tests -v
uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v
python3 scripts/build_packages.py
test "$(git rev-parse HEAD)" = "$(git -C /Users/xingxiaoli/Code/fairytale-pop-skills rev-parse HEAD)"
cd /Users/xingxiaoli/Code/fairytale-pop-skills
rm -rf /tmp/fairytale-pop-skills-universal-check /tmp/fppc-compose-universal-check /tmp/fppc-compose-swift-check
```

Expected: fresh-clone tests pass, commits match, and temporary artifacts are removed. Final response lists supported installation targets, actual test evidence, and every host not runtime-tested.
