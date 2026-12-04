# 豆包电脑版自定义技能：童话波普合成图

在豆包电脑版工作任务中选择创建自定义技能，将本文件完整提供给它。先创建 fairytale-pop-poster，再创建 fppc。合成脚本需要 Python 3.10+ 与 Pillow 10+；没有生图能力时只返回提示词，不伪造合成图。


## 文件：fppc/SKILL.md

````text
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

````

## 文件：fppc/requirements.txt

````text
Pillow>=10

````

## 文件：fppc/references/layout-rules.md

````text
# 合成版式与交付检查

新插画尺寸为 `W × H`。两块面板均为 `W × H`，新插画铺满自己的面板。原图等比完整放入面板并居中，空白填 `#F7F2E8`，不得裁切。

外边距和面板间距均为 `max(16, round(H × 0.0125))`。

- `horizontal`：原图左、新图右；画布 `(2M + 2W + G) × (H + 2M)`。
- `vertical`：原图上、新图下；画布 `(W + 2M) × (2M + 2H + G)`。

只添加外边距和面板间距，不添加文字、标签、边框或阴影。输出 PNG，文件名使用 `fairytale-pop-composite-horizontal-YYYYMMDD-HHMMSS.png` 或 `fairytale-pop-composite-vertical-YYYYMMDD-HHMMSS.png`。

读回检查：原图与新图各出现一次；方向和顺序正确；原图边缘完整；新插画保持 3:4；最终回复只交付合成图，不把中间插画作为第二份交付。

````

## 文件：fppc/references/batch-rules.md

````text
# fppc 文件夹批处理规则

仅当输入路径是文件夹时应用本文件。使用 poster 的同一非递归枚举规则：当前目录第一层、非隐藏普通文件、扩展名为 `.jpg`、`.jpeg`、`.png`、`.webp`（不区分大小写），按文件名不区分大小写排序。可用以下命令：

```bash
python3 -c 'import json, os, sys; root = os.path.abspath(sys.argv[1]); names = sorted((n for n in os.listdir(root) if not n.startswith(".") and os.path.isfile(os.path.join(root, n)) and os.path.splitext(n)[1].lower() in {".jpg", ".jpeg", ".png", ".webp"}), key=str.casefold); print(json.dumps([os.path.join(root, n) for n in names], ensure_ascii=False, indent=2))' "<文件夹完整路径>"
```

没有结果时停止，不创建目录、不联网。干跑只报告清单和计划。

整批只确定一次 `左右` 或 `上下`，所有图片复用该构图及其他显式参数。按清单串行处理每张图片。

实际生成时创建 `~/Pictures/fppc-batch-YYYYMMDD-HHMMSS/`，若存在则追加 `-2`、`-3`。中间插画保存到该目录的 `illustrations/`，命名为 `<原文件主名>-fpp.png`。最终合成图保存在批次根目录，左右为 `<原文件主名>-fppc-horizontal.png`，上下为 `<原文件主名>-fppc-vertical.png`。同名输出追加序号，禁止覆盖。

对每张图片：调用 poster 生成并验证中间图；优先运行本技能的 scripts/compose.py；仅在 macOS 明确选择 Swift 备用实现；读回检查合成图。单张失败记录原因并继续，中间图保留但不作为成品交付。

最终报告总数、成功数、失败数、批次目录、合成图路径和失败原因，不额外交付中间插画。

````

## 文件：fppc/scripts/compose.py

````text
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

````
