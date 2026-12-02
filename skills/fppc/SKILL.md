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
