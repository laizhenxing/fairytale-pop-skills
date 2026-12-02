---
name: fppc
description: Manual /fppc command that reuses fairytale-pop-poster and composes the complete original and new illustration side by side or vertically into one final PNG, for a single image or every supported image in a folder
type: prompt
disableModelInvocation: false
---

# Fairytale Pop Composite

把原图和新生成的童话波普插画合成一张交付图。此 Skill 由 `/fppc` 手动调用；`fairytale-pop-poster` 负责逐张生成新插画，本 Skill 负责单文件或文件夹批次的统一构图与合成。

## 解析输入

1. 从 `$ARGUMENTS` 中识别完整原图或文件夹路径、构图、标题以及生成或干跑要求。带空格的路径是一个整体。
2. 若输入是文件夹，先读取 `${KIMI_SKILL_DIR}/references/batch-rules.md`，列出当前层图片并记录总数。文件夹为空或没有支持图片时停止。干跑只列清单与计划；实际处理时按清单逐张执行后续生成、合成和验证，不递归子目录。
3. 单文件用 `ReadMediaFile` 检查原图；文件夹模式在逐张实际处理时检查当前原图，干跑不读取图片。原图不存在或不可读时停止该张并报告，不生图。
4. 构图只接受 `左右` 或 `上下`。未指定时，在生图前调用 `AskUserQuestion`，提供两个选项：
   - `左右：原图在左，新图在右`
   - `上下：原图在上，新图在下`
   不自行默认，不重复询问已经明确给出的构图。单文件和整个文件夹批次均只询问一次，文件夹内不得逐张询问。
5. 用户要求 `只给提示词` 或 `干跑` 时，不联网、不生图、不合成、不创建批次目录；只说明参数、调用步骤和检查项。其他生成请求必须实际生图并合成。

## 生成中间插画

使用 Skill 工具调用 `fairytale-pop-poster`。将原图路径、标题和生成要求传给它，移除仅用于本 Skill 的 `左右` 或 `上下` 构图词，保留其他参数。要求它按原流程生成、保存并读回检查一张不含原图的 3:4 单幅新插画。

取得新插画的实际保存路径并确认文件存在。此时不要向用户交付中间图；生图失败则停止，不制作只有原图的拼图。

文件夹模式下，每次只向 poster 传当前图片路径，并指定本批 `illustrations/` 目录及 `<原文件主名>-fpp.png` 输出名。每张取得并验证独立中间图后再合成；不要把整个文件夹一次性交给 poster。

## 合成

阅读 `${KIMI_SKILL_DIR}/references/layout-rules.md`。将 `左右` 映射为 `horizontal`，将 `上下` 映射为 `vertical`。单文件用当前时间生成输出文件名，文件夹使用批处理规则中的来源文件名，然后运行：

```bash
swiftc "${KIMI_SKILL_DIR}/scripts/compose.swift" -o "${TMPDIR:-/tmp}/fppc-compose"
"${TMPDIR:-/tmp}/fppc-compose" \
  --original "<原图完整路径>" \
  --generated "<新插画实际路径>" \
  --layout "<horizontal 或 vertical>" \
  --output "$HOME/Pictures/fairytale-pop-composite-<horizontal 或 vertical>-<YYYYMMDD-HHMMSS>.png"
```

文件夹模式按 `${KIMI_SKILL_DIR}/references/batch-rules.md` 创建批次目录，并使用 `-fppc-horizontal.png` 或 `-fppc-vertical.png` 文件名；现有 Swift 命令及参数保持不变。同名输出追加序号，不覆盖已有文件。

不得通过复制、覆盖或重命名中间插画来伪造合成结果。合成失败时保留中间图，报告失败步骤，不交付半成品。

## 验证与交付

用 `ReadMediaFile` 读回输出 PNG，对照版式参考检查原图完整性、两张图的位置和画面质量。检查不通过时先修正并重新验证。

最终只交付合成 PNG 的路径或预览，不额外交付单幅中间插画。中间插画仍保留在 `~/Pictures/`，不要删除。

文件夹模式下每张失败都记录原因并继续。最终报告总数、成功数、失败数、批次目录和合成图路径；只交付验证通过的合成图，不额外交付中间插画。
