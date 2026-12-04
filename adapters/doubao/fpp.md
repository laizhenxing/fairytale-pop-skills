# 豆包电脑版自定义技能：童话波普单幅海报

在豆包电脑版工作任务中选择创建自定义技能，将本文件完整提供给它。保留以下技能名、触发条件、工作流程和资源内容；有参考图生图能力时生成，没有时只返回提示词。


## 文件：fairytale-pop-poster/SKILL.md

````text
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

````

## 文件：fairytale-pop-poster/references/prompt-template.md

````text
# Prompt template

Replace every bracketed slot with details from the current reference. Do not copy the example subjects into a new image.

## Main prompt

```text
以上传的参考图为内容依据，生成一张全新的3:4竖版单幅插画海报。参考图只用于提取主体、动作、服装、道具、场景和配色。最终画面全部为重新绘制的插画，不包含原始照片、原图局部、缩略图、照片拼贴、上下或左右对比。

【主体】
主体数量严格为[SUBJECT_COUNT]。
保留[SUBJECT_DESCRIPTION]，包括[IDENTIFYING_FEATURES]、[POSE_AND_DIRECTION]、[CLOTHING]和[KEY_PROPS]。
保持主体之间的数量、关系和互动。允许轻度Q版化，头部略大、四肢圆润、表情生动，但不要改变身份、动作、朝向或关键道具，不要增加无关人物或动物。

【风格】
采用日系萌系童话插画 × 复古波普艺术 × 赛璐璐动画 × 模切贴纸风格。
使用流畅且略有手绘变化的[OUTLINE_COLOR]粗轮廓线，清晰平涂色块、两层赛璐璐阴影、柔和高光和轻微复古印刷颗粒。
不要写实摄影、3D渲染、塑料质感、油画或水彩。

【配色】
以暖奶油白为海报底色，从参考图提取[SOURCE_COLORS]，转化为明亮协调的糖果配色。配色必须适应当前参考图，不要机械套用固定色板。

【构图】
将主体置于画面中央，后方设置不规则云朵形、花瓣形或有机圆角场景画框。画框内部重新绘制[ENVIRONMENT]。
允许[SUBJECT_OR_PROP]自然突破画框，形成前后层次。主体占画面主要区域，四周保留适量奶油白留白。整张画面只有这一幅插画。

【标题】
在左上方添加两行英文主标题“[TITLE]”，使用复古美式圆胖气泡字体。第一行使用[TITLE_COLOR_1]，第二行使用[TITLE_COLOR_2]，搭配[OUTLINE_COLOR]粗描边、厚实错位投影和少量白色高光。
标题拼写必须准确，不遮挡主体面部或关键动作。
附近添加手写英文副标题“[SUBTITLE]”和一条自由手绘下划线。

【装饰】
根据当前主题加入5—9个有意义的装饰：[DECORATIONS]。装饰简洁，不遮挡主体，不添加无关元素。
四角加入少量稀疏、渐变的复古半调波点。整体像一张精致、快乐、可收藏的童话贴纸海报。

只输出一张高分辨率3:4图片，不要边框，不要作者水印，不要额外说明。
```

## Negative prompt

```text
原始照片，原图局部，原图缩略图，照片拼贴，上下双联，左右对比，分割线，多个分镜，写实摄影，3D渲染，塑料质感，油画，水彩，改变主体数量，增加无关人物，重复主体，改变动作，改变服装，多余肢体，手指错误，五官扭曲，主体过小，画面过满，无关装饰，密集波点，标题遮挡面部，乱码文字，错误拼写，外框，作者水印，签名
```

## Final inspection

- Exact 3:4 canvas and one continuous newly drawn scene.
- No source photo, comparison layout, or thumbnail.
- Correct subject count, identity, action, direction, clothing, and props.
- Correctly spelled two-line bubble title and a handwritten subtitle.
- Cel shading, thick outlines, organic scene frame, related stickers, and sparse halftone dots are visible.
- No accidental watermark, distorted anatomy, or unreadable text.

````

## 文件：fairytale-pop-poster/references/batch-rules.md

````text
# 文件夹批处理规则

仅当输入路径是文件夹时应用本文件；单文件继续使用原有输出规则。

## 枚举

用以下命令列出当前目录第一层中的支持格式普通文件，不递归：

```bash
python3 -c 'import json, os, sys; root = os.path.abspath(sys.argv[1]); names = sorted((n for n in os.listdir(root) if not n.startswith(".") and os.path.isfile(os.path.join(root, n)) and os.path.splitext(n)[1].lower() in {".jpg", ".jpeg", ".png", ".webp"}), key=str.casefold); print(json.dumps([os.path.join(root, n) for n in names], ensure_ascii=False, indent=2))' "<文件夹完整路径>"
```

没有结果时停止并提示，不联网、不创建输出目录。干跑只报告文件清单和计划，不读取图片、不创建输出目录。

## 统一参数与输出

整批复用生成要求和显式标题。未指定标题时逐图选择标题；显式标题整批共用。按枚举顺序串行处理，不一次上传多张参考图。

实际生成时创建 `~/Pictures/fpp-batch-YYYYMMDD-HHMMSS/`；若已存在，依次使用 `-2`、`-3` 等后缀。每张输出命名为 `<原文件主名>-fpp.png`。同名输出依次使用 `-2`、`-3`，不得覆盖。

每张都执行读取、独立生图、保存、实际文件读回验证。某张失败时记录路径和原因，继续下一张，不伪造输出。

最终报告总数、成功数、失败数、批次目录、每个成功文件路径和失败原因；只列验证通过的成品。

````
