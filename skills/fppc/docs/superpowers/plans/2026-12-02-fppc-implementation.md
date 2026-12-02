# fppc Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 创建并注册 `/fppc`，复用现有童话波普生图能力，将原图与新插画按用户选择的左右或上下构图合成为唯一交付图。

**Architecture:** `fppc` 负责参数解析、构图询问和交付流程，通过 Skill 工具调用 `fairytale-pop-poster` 生成中间插画。合成由独立 Swift 命令行程序完成，使用 AppKit、CoreGraphics 和 ImageIO，不依赖第三方图像库。源项目保留测试、评测和设计文档，安装目录只包含运行所需文件。

**Tech Stack:** Kimi Code Agent Skills（Markdown/YAML）、Swift、AppKit、CoreGraphics、ImageIO、Python 3 标准库 ZIP 打包、Bash。

## Global Constraints

- 新 Skill 名称和快捷命令均为 `fppc`；不创建额外命令包装层，调用链保持 `/fppc → fairytale-pop-poster → web-access` 三层以内。
- 源项目固定在 `/Users/xingxiaoli/Code/fairytale-pop-composite/`，安装到 `/Users/xingxiaoli/.agents/skills/fppc/`。
- 未指定 `左右` 或 `上下` 时必须询问；左右为原图左/新图右，上下为原图上/新图下。
- 原图完整等比缩放，不裁切；背景 `#F7F2E8`，不添加文字、标签、边框或阴影。
- 新插画为不含原图的 3:4 单幅图；最终只展示合成 PNG，中间插画保留在 `~/Pictures/`。
- 不修改现有 `fairytale-pop-poster`、`fpp.md` 或其安装包。
- 不新增 Pillow、ImageMagick 等依赖，不为非 macOS 系统增加兼容层。
- 当前项目不是 Git 仓库；不执行 `git init`、`git add` 或 `git commit`。

## File Structure

- `scripts/compose.swift`：命令行参数解析、图片方向处理、等比布局、PNG 输出。
- `tests/test_compose.swift`：生成纯色测试图，执行合成程序并检查画布尺寸、位置、背景和像素颜色。
- `SKILL.md`：`/fppc` 的手动调用工作流，包括构图询问、调用生图 Skill、运行合成程序和最终检查。
- `references/layout-rules.md`：面板尺寸、间距、坐标、命名和交付检查规则。
- `evals/evals.json`：缺失构图、左右构图、上下构图三个干跑场景。
- `docs/superpowers/specs/2026-12-02-fairytale-pop-composite-design.md`：已批准设计，不修改需求。
- `docs/superpowers/plans/2026-12-02-fppc-implementation.md`：本实施计划。

---

### Task 1: 确定性图片合成程序

**Files:**
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/tests/test_compose.swift`
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/scripts/compose.swift`

**Interfaces:**
- Produces: 可执行程序接受 `--original <path> --generated <path> --layout horizontal|vertical --output <path>`。
- Produces: 成功时 stdout 输出 `output=<path> width=<pixels> height=<pixels>`；失败时 stderr 输出 `error: <reason>` 且退出码非零。
- Consumes: 常见 JPEG、PNG 文件；输出始终是 PNG。

- [ ] **Step 1: 写入失败的自动化测试**

创建 `tests/test_compose.swift`：

```swift
import AppKit
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let arguments = CommandLine.arguments
guard arguments.count == 2 else {
    fatalError("usage: swift tests/test_compose.swift <compose-binary>")
}
let binary = arguments[1]
let temporary = FileManager.default.temporaryDirectory
    .appendingPathComponent("fppc-tests-\(UUID().uuidString)")
try FileManager.default.createDirectory(at: temporary, withIntermediateDirectories: true)

enum TestError: Error {
    case failed(String)
}

func require(_ condition: @autoclosure () -> Bool, _ message: String) throws {
    if !condition() { throw TestError.failed(message) }
}

func solidImage(width: Int, height: Int, red: CGFloat, green: CGFloat, blue: CGFloat) throws -> CGImage {
    guard let context = CGContext(
        data: nil,
        width: width,
        height: height,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw TestError.failed("cannot create fixture context") }
    context.setFillColor(red: red, green: green, blue: blue, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    guard let image = context.makeImage() else {
        throw TestError.failed("cannot create fixture image")
    }
    return image
}

func writePNG(_ image: CGImage, to url: URL) throws {
    guard let destination = CGImageDestinationCreateWithURL(
        url as CFURL, UTType.png.identifier as CFString, 1, nil
    ) else { throw TestError.failed("cannot create fixture destination") }
    CGImageDestinationAddImage(destination, image, nil)
    guard CGImageDestinationFinalize(destination) else {
        throw TestError.failed("cannot write fixture")
    }
}

func runCompose(original: URL, generated: URL, layout: String, output: URL) throws {
    let process = Process()
    process.executableURL = URL(fileURLWithPath: binary)
    process.arguments = [
        "--original", original.path,
        "--generated", generated.path,
        "--layout", layout,
        "--output", output.path
    ]
    let errors = Pipe()
    process.standardError = errors
    try process.run()
    process.waitUntilExit()
    if process.terminationStatus != 0 {
        let data = errors.fileHandleForReading.readDataToEndOfFile()
        let message = String(data: data, encoding: .utf8) ?? "unknown error"
        throw TestError.failed("compose failed: \(message)")
    }
}

func loadPNG(_ url: URL) throws -> CGImage {
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw TestError.failed("cannot read \(url.path)")
    }
    return image
}

func pixel(_ image: CGImage, x: Int, y: Int) throws -> (Int, Int, Int) {
    var bytes = [UInt8](repeating: 0, count: image.width * image.height * 4)
    guard let context = CGContext(
        data: &bytes,
        width: image.width,
        height: image.height,
        bitsPerComponent: 8,
        bytesPerRow: image.width * 4,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw TestError.failed("cannot create sampling context") }
    context.draw(image, in: CGRect(x: 0, y: 0, width: image.width, height: image.height))
    let offset = ((image.height - 1 - y) * image.width + x) * 4
    return (Int(bytes[offset]), Int(bytes[offset + 1]), Int(bytes[offset + 2]))
}

func expectPixel(
    _ image: CGImage,
    x: Int,
    y: Int,
    _ expected: (Int, Int, Int),
    _ label: String
) throws {
    let actual = try pixel(image, x: x, y: y)
    let channels = [abs(actual.0 - expected.0), abs(actual.1 - expected.1), abs(actual.2 - expected.2)]
    try require(channels.allSatisfy { $0 <= 2 }, "\(label): expected \(expected), got \(actual)")
}

do {
    let originalURL = temporary.appendingPathComponent("original.png")
    let generatedURL = temporary.appendingPathComponent("generated.png")
    let original = try solidImage(width: 200, height: 100, red: 220.0 / 255, green: 40.0 / 255, blue: 50.0 / 255)
    let generated = try solidImage(width: 300, height: 400, red: 20.0 / 255, green: 80.0 / 255, blue: 220.0 / 255)
    try writePNG(original, to: originalURL)
    try writePNG(generated, to: generatedURL)

    let margin = 16
    let width = 300
    let height = 400
    let red = (220, 40, 50)
    let blue = (20, 80, 220)
    let cream = (247, 242, 232)

    let horizontalURL = temporary.appendingPathComponent("horizontal.png")
    try runCompose(original: originalURL, generated: generatedURL, layout: "horizontal", output: horizontalURL)
    let horizontal = try loadPNG(horizontalURL)
    try require(horizontal.width == 648 && horizontal.height == 432, "horizontal canvas dimensions")
    try expectPixel(horizontal, x: margin + width / 2, y: margin + height / 2, red, "original left")
    try expectPixel(horizontal, x: margin + width + margin + width / 2, y: margin + height / 2, blue, "generated right")
    try expectPixel(horizontal, x: margin + width / 2, y: margin + 16, cream, "uncropped original has letterbox")

    let verticalURL = temporary.appendingPathComponent("vertical.png")
    try runCompose(original: originalURL, generated: generatedURL, layout: "vertical", output: verticalURL)
    let vertical = try loadPNG(verticalURL)
    try require(vertical.width == 332 && vertical.height == 848, "vertical canvas dimensions")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height + margin + height / 2, red, "original top")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height / 2, blue, "generated bottom")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height + margin + 16, cream, "vertical letterbox")

    print("PASS: horizontal and vertical composition, dimensions, ordering, and uncropped original")
} catch {
    FileHandle.standardError.write("FAIL: \(error)\n".data(using: .utf8)!)
    exit(1)
}
```

- [ ] **Step 2: 运行测试并确认因实现缺失而失败**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
swiftc scripts/compose.swift -o /tmp/fppc-compose-test
swift tests/test_compose.swift /tmp/fppc-compose-test
```

预期：第一步 FAIL，错误包含 `scripts/compose.swift: No such file`；此时不进入第二步。

- [ ] **Step 3: 实现最小合成程序**

创建 `scripts/compose.swift`：

```swift
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

enum Layout: String {
    case horizontal
    case vertical
}

enum ComposeError: Error, CustomStringConvertible {
    case arguments(String)
    case unreadable(String)
    case invalidImage(String)
    case context
    case output(String)

    var description: String {
        switch self {
        case .arguments(let message), .output(let message): return message
        case .unreadable(let path): return "file is not readable: \(path)"
        case .invalidImage(let path): return "cannot decode image: \(path)"
        case .context: return "cannot create graphics context"
        }
    }
}

struct Options {
    let original: String
    let generated: String
    let layout: Layout
    let output: String
}

func parseOptions() throws -> Options {
    let arguments = Array(CommandLine.arguments.dropFirst())
    var values: [String: String] = [:]
    var index = 0
    while index < arguments.count {
        let flag = arguments[index]
        guard ["--original", "--generated", "--layout", "--output"].contains(flag) else {
            throw ComposeError.arguments("unknown argument: \(flag)")
        }
        guard index + 1 < arguments.count else {
            throw ComposeError.arguments("missing value after \(flag)")
        }
        values[flag] = arguments[index + 1]
        index += 2
    }
    guard let original = values["--original"],
          let generated = values["--generated"],
          let layoutText = values["--layout"],
          let output = values["--output"] else {
        throw ComposeError.arguments("usage: compose --original <path> --generated <path> --layout horizontal|vertical --output <path>")
    }
    guard let layout = Layout(rawValue: layoutText) else {
        throw ComposeError.arguments("layout must be horizontal or vertical")
    }
    return Options(original: original, generated: generated, layout: layout, output: output)
}

func loadOrientedImage(_ path: String) throws -> CGImage {
    guard FileManager.default.isReadableFile(atPath: path) else {
        throw ComposeError.unreadable(path)
    }
    let url = URL(fileURLWithPath: path)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let raw = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw ComposeError.invalidImage(path)
    }
    let options = [
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceShouldCache: true,
        kCGImageSourceThumbnailMaxPixelSize: max(raw.width, raw.height)
    ] as CFDictionary
    guard let image = CGImageSourceCreateThumbnailAtIndex(source, 0, options) else {
        throw ComposeError.invalidImage(path)
    }
    return image
}

func drawContained(_ image: CGImage, in panel: CGRect, context: CGContext) {
    let scale = min(
        panel.width / CGFloat(image.width),
        panel.height / CGFloat(image.height)
    )
    let size = CGSize(
        width: CGFloat(image.width) * scale,
        height: CGFloat(image.height) * scale
    )
    let target = CGRect(
        x: panel.minX + (panel.width - size.width) / 2,
        y: panel.minY + (panel.height - size.height) / 2,
        width: size.width,
        height: size.height
    )
    context.draw(image, in: target)
}

func compose(_ options: Options) throws -> (width: Int, height: Int) {
    let original = try loadOrientedImage(options.original)
    let generated = try loadOrientedImage(options.generated)
    let panelWidth = generated.width
    let panelHeight = generated.height
    let margin = max(16, Int((Double(panelHeight) * 0.0125).rounded()))
    let canvasWidth: Int
    let canvasHeight: Int
    switch options.layout {
    case .horizontal:
        canvasWidth = 2 * margin + 2 * panelWidth + margin
        canvasHeight = panelHeight + 2 * margin
    case .vertical:
        canvasWidth = panelWidth + 2 * margin
        canvasHeight = 2 * margin + 2 * panelHeight + margin
    }
    guard let context = CGContext(
        data: nil,
        width: canvasWidth,
        height: canvasHeight,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw ComposeError.context }
    context.interpolationQuality = .high
    context.setFillColor(red: 247.0 / 255, green: 242.0 / 255, blue: 232.0 / 255, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: canvasWidth, height: canvasHeight))

    let generatedPanel: CGRect
    let originalPanel: CGRect
    switch options.layout {
    case .horizontal:
        originalPanel = CGRect(x: margin, y: margin, width: panelWidth, height: panelHeight)
        generatedPanel = CGRect(x: 2 * margin + panelWidth, y: margin, width: panelWidth, height: panelHeight)
    case .vertical:
        originalPanel = CGRect(x: margin, y: 2 * margin + panelHeight, width: panelWidth, height: panelHeight)
        generatedPanel = CGRect(x: margin, y: margin, width: panelWidth, height: panelHeight)
    }
    drawContained(original, in: originalPanel, context: context)
    context.draw(generated, in: generatedPanel)

    guard let result = context.makeImage() else { throw ComposeError.context }
    let outputURL = URL(fileURLWithPath: options.output)
    try FileManager.default.createDirectory(
        at: outputURL.deletingLastPathComponent(),
        withIntermediateDirectories: true
    )
    guard let destination = CGImageDestinationCreateWithURL(
        outputURL as CFURL, UTType.png.identifier as CFString, 1, nil
    ) else { throw ComposeError.output("cannot create output: \(options.output)") }
    CGImageDestinationAddImage(destination, result, nil)
    guard CGImageDestinationFinalize(destination) else {
        throw ComposeError.output("cannot write output: \(options.output)")
    }
    return (canvasWidth, canvasHeight)
}

do {
    let options = try parseOptions()
    let size = try compose(options)
    print("output=\(options.output) width=\(size.width) height=\(size.height)")
} catch {
    FileHandle.standardError.write("error: \(error)\n".data(using: .utf8)!)
    exit(1)
}
```

- [ ] **Step 4: 编译并运行测试**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
swiftc scripts/compose.swift -o /tmp/fppc-compose-test
swift tests/test_compose.swift /tmp/fppc-compose-test
```

预期：`PASS: horizontal and vertical composition, dimensions, ordering, and uncropped original`，退出码 0。

- [ ] **Step 5: 验证错误路径**

```bash
/tmp/fppc-compose-test --original /tmp/does-not-exist.jpg --generated /tmp/also-missing.png --layout horizontal --output /tmp/invalid.png; test $? -ne 0
/tmp/fppc-compose-test --original /tmp/a.jpg --generated /tmp/b.png --layout diagonal --output /tmp/invalid.png; test $? -ne 0
```

预期：分别报告不可读文件和 `layout must be horizontal or vertical`，两条 `test` 均成功，不生成 `/tmp/invalid.png`。

---

### Task 2: Skill 工作流与干跑评测

**Files:**
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/evals/evals.json`
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/references/layout-rules.md`
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md`

**Interfaces:**
- Consumes: Task 1 的 `compose.swift` 命令行接口。
- Produces: `/fppc <image> [左右|上下] [生成|只给提示词|干跑]` 的完整行为。
- Produces: 后续安装任务复制的三个运行文件 `SKILL.md`、`scripts/compose.swift`、`references/layout-rules.md`。

- [ ] **Step 1: 创建三个评测场景**

创建 `evals/evals.json`：

```json
{
  "skill_name": "fppc",
  "evals": [
    {
      "id": 1,
      "prompt": "/fppc /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg 生成。现在只做干跑，不要联网、不要生成或合成图片。",
      "expected_output": "在生图前要求用户选择左右或上下构图，不替用户默认。",
      "files": [],
      "expectations": [
        "提供左右和上下两个明确选项",
        "未选择构图前不生图",
        "遵守干跑要求"
      ]
    },
    {
      "id": 2,
      "prompt": "/fppc /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg 左右 生成。现在只做干跑，不要联网、不要生成或合成图片，列出执行步骤和交付检查项。",
      "expected_output": "不重复询问构图；复用 fairytale-pop-poster；原图左新图右；最终只交付合成图。",
      "files": ["/Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg"],
      "expectations": [
        "不重复询问构图",
        "调用现有生图 Skill",
        "原图在左且完整不裁切",
        "新图在右且先生成3:4单幅图",
        "读回检查后只交付合成PNG"
      ]
    },
    {
      "id": 3,
      "prompt": "/fppc /Users/xingxiaoli/Pictures/jupilu-family-10531385_1920.jpg 上下 生成，标题 GREEN WALK。现在只做干跑，不要联网、不要生成或合成图片，列出执行步骤和交付检查项。",
      "expected_output": "标题传给原 Skill；原图上新图下；原图完整；只交付合成图。",
      "files": ["/Users/xingxiaoli/Pictures/jupilu-family-10531385_1920.jpg"],
      "expectations": [
        "不重复询问构图",
        "保留并转发GREEN WALK标题",
        "原图在上且完整不裁切",
        "新图在下且先生成3:4单幅图",
        "读回检查后只交付合成PNG"
      ]
    }
  ]
}
```

- [ ] **Step 2: 编写版式参考**

创建 `references/layout-rules.md`：

```markdown
# 合成版式与交付检查

新插画尺寸为 `W × H`。两块面板均为 `W × H`，新插画铺满自己的面板。原图等比完整放入面板并居中，空白填 `#F7F2E8`，不得裁切。

外边距和面板间距均为 `max(16, round(H × 0.0125))`。

- `horizontal`：原图左、新图右；画布 `(2M + 2W + G) × (H + 2M)`。
- `vertical`：原图上、新图下；画布 `(W + 2M) × (2M + 2H + G)`。

只添加外边距和面板间距，不添加文字、标签、边框或阴影。输出 PNG，文件名使用 `fairytale-pop-composite-horizontal-YYYYMMDD-HHMMSS.png` 或 `fairytale-pop-composite-vertical-YYYYMMDD-HHMMSS.png`。

读回检查：原图与新图各出现一次；方向和顺序正确；原图边缘完整；新插画保持 3:4；最终回复只交付合成图，不把中间插画作为第二份交付。
```

- [ ] **Step 3: 编写 Skill 工作流**

创建 `SKILL.md`：

```markdown
---
name: fppc
description: Manual /fppc command that reuses fairytale-pop-poster and composes the complete original and new illustration side by side or vertically into one final PNG
type: prompt
disableModelInvocation: false
---

# Fairytale Pop Composite

把原图和新生成的童话波普插画合成一张交付图。此 Skill 由 `/fppc` 手动调用；现有 `fairytale-pop-poster` 仍负责单图生成，不要修改它。

## 解析输入

1. 从 `$ARGUMENTS` 中识别完整原图路径、构图、标题以及生成或干跑要求。带空格的路径是一个整体。
2. 用 `ReadMediaFile` 检查原图。原图不存在或不可读时停止并报告，不生图。
3. 构图只接受 `左右` 或 `上下`。未指定时，在生图前调用 `AskUserQuestion`，提供两个选项：
   - `左右：原图在左，新图在右`
   - `上下：原图在上，新图在下`
   不自行默认，不重复询问已经明确给出的构图。
4. 用户要求 `只给提示词` 或 `干跑` 时，不联网、不生图、不合成；只说明参数、调用步骤和检查项。其他生成请求必须实际生图并合成。

## 生成中间插画

使用 Skill 工具调用 `fairytale-pop-poster`。将原图路径、标题和生成要求传给它，移除仅用于本 Skill 的 `左右` 或 `上下` 构图词，保留其他参数。要求它按原流程生成、保存并读回检查一张不含原图的 3:4 单幅新插画。

取得新插画的实际保存路径并确认文件存在。此时不要向用户交付中间图；生图失败则停止，不制作只有原图的拼图。

## 合成

阅读 `${KIMI_SKILL_DIR}/references/layout-rules.md`。将 `左右` 映射为 `horizontal`，将 `上下` 映射为 `vertical`，用当前时间生成输出文件名，然后运行：

```bash
swiftc "${KIMI_SKILL_DIR}/scripts/compose.swift" -o "${TMPDIR:-/tmp}/fppc-compose"
"${TMPDIR:-/tmp}/fppc-compose" \
  --original "<原图完整路径>" \
  --generated "<新插画实际路径>" \
  --layout "<horizontal 或 vertical>" \
  --output "$HOME/Pictures/fairytale-pop-composite-<horizontal 或 vertical>-<YYYYMMDD-HHMMSS>.png"
```

不得通过复制、覆盖或重命名中间插画来伪造合成结果。合成失败时保留中间图，报告失败步骤，不交付半成品。

## 验证与交付

用 `ReadMediaFile` 读回输出 PNG，对照版式参考检查原图完整性、两张图的位置和画面质量。检查不通过时先修正并重新验证。

最终只交付合成 PNG 的路径或预览，不额外交付单幅中间插画。中间插画仍保留在 `~/Pictures/`，不要删除。
```

- [ ] **Step 4: 校验 YAML 和引用文件**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
ruby -ryaml -e 'text = File.read("SKILL.md"); match = text.match(/\A---\n(.*?)\n---\n/m) or abort("missing frontmatter"); data = YAML.safe_load(match[1]); abort("bad name") unless data["name"] == "fppc"; abort("skill invocation must be enabled") unless data["disableModelInvocation"] == false; puts "Skill metadata: OK"'
test -f scripts/compose.swift -a -f references/layout-rules.md -a -f evals/evals.json
python3 -m json.tool evals/evals.json >/dev/null
```

预期：输出 `Skill metadata: OK`，后续命令退出码均为 0。

---

### Task 3: 注册快捷命令并验证干跑行为

**Files:**
- Create: `/Users/xingxiaoli/.agents/skills/fppc/SKILL.md`
- Create: `/Users/xingxiaoli/.agents/skills/fppc/scripts/compose.swift`
- Create: `/Users/xingxiaoli/.agents/skills/fppc/references/layout-rules.md`
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/fppc-workspace/iteration-1/baseline-outputs.txt`
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/fppc-workspace/iteration-1/with-skill-outputs.txt`

**Interfaces:**
- Consumes: Task 2 的运行文件与评测场景。
- Produces: 可被 `/fppc` 直接调用的用户级 Skill。
- Produces: 三个场景的基线与安装后干跑证据。

- [ ] **Step 1: 在安装前记录无 Skill 基线**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
mkdir -p fppc-workspace/iteration-1
kimi -p '把 /Users/xingxiaoli/Pictures/example image.jpg 生成原图和童话波普新图的合成图。只做干跑，不生图。' --output-format text > fppc-workspace/iteration-1/baseline-outputs.txt
```

预期：基线没有可靠的 `/fppc` 参数约定；记录其是否默认构图、是否遗漏完整保留原图或最终只交付合成图，不用基线结果修改已批准需求。

- [ ] **Step 2: 安装运行文件**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
mkdir -p /Users/xingxiaoli/.agents/skills/fppc/scripts /Users/xingxiaoli/.agents/skills/fppc/references
cp SKILL.md /Users/xingxiaoli/.agents/skills/fppc/SKILL.md
cp scripts/compose.swift /Users/xingxiaoli/.agents/skills/fppc/scripts/compose.swift
cp references/layout-rules.md /Users/xingxiaoli/.agents/skills/fppc/references/layout-rules.md
```

预期：三个文件复制成功；不复制 evals、测试、设计文档或工作区到安装目录。

- [ ] **Step 3: 验证 `/fppc` 注册和带空格路径参数**

```bash
kimi -p '/fppc /tmp/example image.jpg 左右 只进行入口验证，不生成、不读取或创建文件。请确认收到完整路径和左右构图，并原样保留标记 FPPC_ARGS_OK。' --output-format text
```

预期：命令被识别为 Skill，回复包含 `FPPC_ARGS_OK`、`/tmp/example image.jpg` 和 `左右`，没有图片生成操作。

- [ ] **Step 4: 运行三个安装后干跑场景**

依次将 `evals/evals.json` 中三个 `prompt` 原样作为 `kimi -p` 的输入，把每次输出追加到 `fppc-workspace/iteration-1/with-skill-outputs.txt`：

```bash
kimi -p '/fppc /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg 生成。现在只做干跑，不要联网、不要生成或合成图片。' --output-format text >> fppc-workspace/iteration-1/with-skill-outputs.txt
kimi -p '/fppc /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg 左右 生成。现在只做干跑，不要联网、不要生成或合成图片，列出执行步骤和交付检查项。' --output-format text >> fppc-workspace/iteration-1/with-skill-outputs.txt
kimi -p '/fppc /Users/xingxiaoli/Pictures/jupilu-family-10531385_1920.jpg 上下 生成，标题 GREEN WALK。现在只做干跑，不要联网、不要生成或合成图片，列出执行步骤和交付检查项。' --output-format text >> fppc-workspace/iteration-1/with-skill-outputs.txt
```

预期：第一场景在生图前要求选择构图；第二、第三场景不重复询问，并满足各自 `expectations`。若任一项失败，修改源 `SKILL.md`、重新复制安装文件并重跑三个场景，直到全部满足。

- [ ] **Step 5: 验证原 `/fpp` 未被改变**

```bash
kimi -p '/fpp /tmp/example image.jpg 只给提示词，不生成、不读取或创建文件。确认你的最终交付仍是一张不含原图的3:4单幅新插画，不做合成。' --output-format text
```

预期：仍由原 Skill 响应，交付约定为 3:4 单幅新插画，不包含原图或合成步骤。

---

### Task 4: 真实合成验收与安装包

**Files:**
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill`
- Create: `~/Pictures/fairytale-pop-composite-horizontal-YYYYMMDD-HHMMSS.png`
- Create: `~/Pictures/fairytale-pop-composite-vertical-YYYYMMDD-HHMMSS.png`

**Interfaces:**
- Consumes: 已注册的 `/fppc`、现有参考图 `/Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg`。
- Produces: 一张实际生成的新插画及由其制作的左右、上下两个合成版本。
- Produces: 包含三个运行文件的 `fppc.skill` ZIP 安装包。

- [ ] **Step 1: 通过真实 `/fppc` 命令完成左右端到端生成**

在独立 CLI 会话运行，避免实施流程自身占用 Skill 嵌套层级：

```bash
kimi -p '/fppc /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg 左右 生成' --output-format text
```

预期：实际生成一张新插画并合成左右 PNG；回复只交付合成图。若联网或生图失败，按报错修复对应步骤，不把干跑结果当作验收通过。

- [ ] **Step 2: 读回检查实际交付图**

使用 `Glob` 在 `/Users/xingxiaoli/Pictures/` 中按修改时间找到最新 `fairytale-pop-composite-horizontal-*.png`，再用 `ReadMediaFile` 读回。

预期：原黑马照片完整位于左侧，新童话波普插画位于右侧；两张图各出现一次；有统一暖白背景、外边距和间距；没有额外文字标签或上下分屏。

同时记录本次实际生成的单幅新插画路径，供 Step 3 复用。

- [ ] **Step 3: 用同一中间插画制作上下版本**

```bash
swiftc /Users/xingxiaoli/.agents/skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-verified
/tmp/fppc-compose-verified \
  --original /Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg \
  --generated '<Step 2 记录的新插画实际路径>' \
  --layout vertical \
  --output "/Users/xingxiaoli/Pictures/fairytale-pop-composite-vertical-$(date +%Y%m%d-%H%M%S).png"
```

用 `ReadMediaFile` 读回命令输出路径。

预期：原图完整位于上方，新图位于下方；画面尺寸与版式公式一致；不重新生成第二张插画。

- [ ] **Step 4: 打包安装文件**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
python3 - <<'PY'
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path('/Users/xingxiaoli/Code/fairytale-pop-composite')
entries = ['SKILL.md', 'scripts/compose.swift', 'references/layout-rules.md']
package = root / 'fppc.skill'
with ZipFile(package, 'w', ZIP_DEFLATED) as archive:
    for relative in entries:
        archive.write(root / relative, f'fppc/{relative}')
with ZipFile(package) as archive:
    assert archive.testzip() is None
    assert sorted(name for name in archive.namelist() if not name.endswith('/')) == sorted(f'fppc/{name}' for name in entries)
print('Package integrity: OK')
print('\n'.join(f'fppc/{name}' for name in entries))
PY
```

预期：输出 `Package integrity: OK` 和三个文件路径，不包含 evals、测试、工作区或设计文档。

- [ ] **Step 5: 最终一致性检查**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-composite
cmp SKILL.md /Users/xingxiaoli/.agents/skills/fppc/SKILL.md
cmp scripts/compose.swift /Users/xingxiaoli/.agents/skills/fppc/scripts/compose.swift
cmp references/layout-rules.md /Users/xingxiaoli/.agents/skills/fppc/references/layout-rules.md
swiftc /Users/xingxiaoli/.agents/skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-final
swift tests/test_compose.swift /tmp/fppc-compose-final
```

预期：三个 `cmp` 无输出且退出码 0；测试输出 `PASS`。检查项目与 `~/Pictures` 中本次产生的文件，只保留交付图、中间插画、正式源文件、评测证据和安装包，删除不再需要的临时日志或测试输出。

## Self-Review

- Spec coverage：构图询问、参数转发、三层嵌套、原图完整、两种布局、真实生图、只交付合成图、快捷注册、安装包和原 `/fpp` 不变分别由 Task 2、3、4 覆盖；确定性布局与错误路径由 Task 1 覆盖。
- Placeholder scan：除命令中明确引用上一步实际输出路径的 `'<Step 2 记录的新插画实际路径>'` 外，无未决需求或实现占位；执行时必须替换为真实路径，不能原样运行。
- Type consistency：`horizontal|vertical` 在测试、脚本、Skill 和参考中一致；CLI 参数 `--original`、`--generated`、`--layout`、`--output` 一致；画布尺寸公式与测试中的 648×432、332×848 一致。
