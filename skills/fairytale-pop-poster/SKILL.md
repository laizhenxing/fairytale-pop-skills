---
name: fairytale-pop-poster
description: Use when the user provides a reference image and asks to generate, redraw, or transform it into a cute fairytale retro pop-art poster, including “生成”, “图生图”, “童话波普”, “萌系插画”, “赛璐璐贴纸海报”, or requests for a 3:4 single illustration without the original photo. Also use for folder batches that apply one mode to every supported image in the current directory.
---

# Fairytale Pop Poster

## Overview

Create one new 3:4 illustration from each reference image, whether the input is a single file or a current-level folder batch. Each reference guides the subject, action, clothing, scene, and palette; its pixels never appear in the delivered artwork.

## Workflow

1. Determine whether the input is a file or directory. For a directory, read `references/batch-rules.md`, enumerate its current-level images, and apply the remaining steps independently to each file in the listed order. Do not recursively invoke this Skill for each file.
2. Read the reference with `ReadMediaFile`. Record the exact subject count, identifying features, pose, direction, key objects, and environment. If it is a phone screenshot, crop only the derivative to remove interface elements; never modify the user's original.
3. Choose a 2–4 word English title, a short handwritten subtitle, 4–6 source-derived candy colors, and 5–9 topic-related decorations. Respect any title or content the user explicitly supplies.
4. Read `references/prompt-template.md` and replace every slot with observations from the current image. Keep the style consistent without forcing a fixed palette or scene.
5. When the user asks to generate, produce the actual image rather than stopping at a prompt. Use an available image-generation tool that accepts reference images. For browser-based generation, invoke `web-access` first, reuse an authenticated service when available, and ask the user to log in only when access is genuinely blocked.
6. For a single image, save under `~/Pictures/` with a concise semantic Chinese filename, normally PNG at 1086 × 1448 or another exact 3:4 size. When the caller supplies an exact output directory and filename, use that destination without overwriting an existing file. For a folder batch, use the batch directory and source-derived filenames from `references/batch-rules.md`.
7. Open the saved file with `ReadMediaFile`. Check the output contract below and correct any failure before delivery.
8. For a single image, return the local file path and preview, the verified size, and confirmation that no source-image panel is present. For a folder batch, return the summary and successful output paths required by `references/batch-rules.md`; do not claim failed files as outputs.

Only return a prompt without generating when the user explicitly requests a prompt, a dry run, or planning.

For a dry-run folder batch, list the enumerated files and execution plan without creating directories, reading images, or accessing generation services.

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
| Decoration | Source-related stickers and sparse corner halftone dots, without covering the subject |
| Verification | The saved image itself has been opened and inspected |

## Common mistakes

- Returning only a prompt after the user says “生成”: generate and deliver the file.
- Keeping a 2:3 or landscape source canvas: redesign the composition as 3:4.
- Removing all text for a “clean” image: retain the title and subtitle unless the user asks otherwise.
- Adding people or animals beyond the requested subject count: use the reference and prompt to constrain them.
- Declaring success from a download alone: inspect the actual saved image first.
- Accepting misspelled titles, wrong poses, or source-photo remnants: revise and regenerate.

## Red flags

Stop and correct the result if it contains the source photo, lacks the bubble title, changes the subject count, uses the wrong ratio, or has not been read back from disk.

## Example

Input: `/Users/xingxiaoli/Pictures/horse.jpg 生成`

Action: inspect the horse and snowy scene, choose a title such as “SNOW RUN”, generate a new 3:4 fairytale pop illustration, save it to `~/Pictures/雪地奔马童话波普插画.png`, inspect the saved file, then return its path and preview.
