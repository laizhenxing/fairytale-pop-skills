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
