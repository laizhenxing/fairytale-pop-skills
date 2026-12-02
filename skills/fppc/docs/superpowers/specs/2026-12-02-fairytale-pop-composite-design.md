# fppc Skill 设计

## 背景与目标

现有 `fairytale-pop-poster` Skill 和 `/fpp` 快捷命令负责把参考照片重新绘制成 3:4 单幅童话波普插画，最终图不包含原图。本任务新增一个 Skill，在复用该生图能力的基础上，将原图与新插画合成到同一画面，并将合成图作为唯一交付图。

已确认：

- 新 Skill 名称和快捷命令均为 `fppc`，通过 `/fppc` 直接调用。
- 项目目录为 `~/Code/fairytale-pop-composite/`。
- 支持左右、上下两种构图，由用户选择。
- 原图必须完整保留，不允许为了铺满面板而裁切。
- 现有 `fairytale-pop-poster`、`/fpp` 的行为不变。

## 方案选择

采用“复用现有生图 Skill + 本地确定性合成脚本”。

不直接扩展原 Skill，避免混合单图与合成图两套交付逻辑；不复制完整生图提示词和流程，避免两份实现逐渐产生风格差异。

Kimi Code 最多允许 3 层 Skill 嵌套。新 Skill 直接命名为 `fppc`，调用链为 `/fppc → fairytale-pop-poster → web-access`，不再增加独立命令包装层。

## 文件与注册

源项目：

```text
~/Code/fairytale-pop-composite/
├── SKILL.md
├── scripts/compose.swift
├── references/layout-rules.md
├── evals/evals.json
└── docs/superpowers/specs/2026-12-02-fairytale-pop-composite-design.md
```

安装位置：

```text
~/.agents/skills/fppc/
├── SKILL.md
├── scripts/compose.swift
└── references/layout-rules.md
```

`disableModelInvocation` 设为 `false`。实际注册验证发现，设为 `true` 时 `/fppc` 虽能被扫描到，却无法加载工作流；设为 `false` 后快捷命令可正常调用。描述仍明确其为手动 `/fppc` 命令，不与现有单图 Skill 的自动触发描述竞争。最终创建 `~/Code/fairytale-pop-composite/fppc.skill` 安装包。

## 命令与交互

基本形式：

```text
/fppc /Users/xingxiaoli/Pictures/图片.jpg 生成
```

未提供构图时，使用结构化问题让用户选择：

- 左右：原图在左，新图在右。
- 上下：原图在上，新图在下。

用户选择前不开始生图。命令已包含 `左右` 或 `上下` 时，不重复询问：

```text
/fppc /Users/xingxiaoli/Pictures/图片.jpg 左右 生成
/fppc /Users/xingxiaoli/Pictures/图片.jpg 上下 生成，标题 GREEN WALK
```

缺少图片路径时，先请用户提供图片；路径包含空格时按完整路径处理。仅当用户明确要求提示词或干跑时才不实际生成图片。

## 执行流程

1. 读取并检查原图，解析构图及其他生图参数。
2. 调用 `fairytale-pop-poster`，传递原图路径、标题等信息，生成一张不含原图的 3:4 单幅新插画。
3. 按原 Skill 的要求保存并读回检查新插画；生图未成功时停止，不制作合成图。
4. 调用本地 `scripts/compose.swift`，传入原图、新插画、构图和输出路径。
5. 用 `ReadMediaFile` 读回合成图，检查两张图的位置、完整性、方向和画面质量。
6. 最终只展示合成 PNG。单幅新插画作为中间文件保留在 `~/Pictures/`，不作为额外交付图展示。

## 合成规则

使用 macOS 自带的 Swift、AppKit 与 CoreGraphics 完成合成，不新增 Pillow、ImageMagick 等第三方依赖。正确处理图片朝向，支持常见 JPEG、PNG 输入，输出 PNG。

新插画的像素尺寸记为 `W × H`，两块面板均使用该尺寸。新插画完整铺满自己的面板；原图等比缩放至面板内并居中，空白区域使用统一暖白色 `#F7F2E8`，不裁切原图。

外边距 `M` 与面板间距 `G` 相同，均为 `max(16, round(H × 0.0125))` 像素。不添加标题、标签、边框、阴影或其他装饰。

- 左右画布：宽 `2M + 2W + G`，高 `H + 2M`；原图左，新图右。
- 上下画布：宽 `W + 2M`，高 `2M + 2H + G`；原图上，新图下。

输出文件名包含构图与时间戳，避免覆盖已有文件：

```text
fairytale-pop-composite-horizontal-YYYYMMDD-HHMMSS.png
fairytale-pop-composite-vertical-YYYYMMDD-HHMMSS.png
```

## 错误处理

- 原图不存在、不可读或格式不受支持：明确指出输入问题，不生图。
- 构图缺失：询问用户，不自行默认。
- 生图失败：报告生图步骤失败，不输出仅有原图的合成图。
- 合成脚本失败：保留已生成的中间图，报告合成失败，不把中间图冒充最终交付图。
- 读回检查发现缺图、顺序错误、原图被裁切或方向错误：修正后重新验证，再交付。

## 验证与验收

1. 干跑验证未指定构图时会询问，指定左右或上下时不会重复询问。
2. 验证 `/fppc` 能直接加载新 Skill，且带空格路径、标题和构图参数能正确传递。
3. 用不同尺寸、不同方向的测试图片验证合成脚本：两张图各出现一次、位置正确、原图完整、输出尺寸符合公式。
4. 实际生成一张新插画，分别合成左右和上下两个版本，并用 `ReadMediaFile` 读回检查。
5. 验证最终回复只交付合成图，现有 `/fpp` 仍只交付单幅新插画。
6. 检查安装目录、安装包内容和快捷命令注册结果。

## 非目标

- 不改变现有 Skill 的生图风格或单图交付行为。
- 不支持用户自由交换原图与新图的位置。
- 不支持拼图模板、额外文案、边框或标签。
- 不为其他操作系统引入合成依赖或兼容层。
