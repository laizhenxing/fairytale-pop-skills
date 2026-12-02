# fpp 与 fppc 文件夹批处理 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 `/fpp` 和 `/fppc` 能对指定文件夹第一层的图片逐张应用统一参数，输出可追溯、不覆盖且经过读回验证的成品。

**Architecture:** `fpp` 保持纯转发，`fairytale-pop-poster` 在自身工作流内识别文件或文件夹并串行处理。`fppc` 负责整个批次的唯一构图和逐张循环，每张仍调用一次 `fairytale-pop-poster`，再复用现有 `compose.swift` 合成。文件枚举使用 Python 标准库的一次性命令，不新增脚本或依赖。

**Tech Stack:** Kimi Skill Markdown、YAML frontmatter、JSON evals、Python 3 标准库、现有 Swift 合成器、Kimi CLI 干跑与真实浏览器生图。

## Global Constraints

- 仅处理指定文件夹第一层，不递归子文件夹。
- 仅支持 `.jpg`、`.jpeg`、`.png`、`.webp`，扩展名不区分大小写，忽略隐藏文件和其他文件。
- 按文件名排序并串行处理，不在一次生图请求中混合多张参考图。
- 单张失败继续后续图片，最后汇总成功与失败；空目录不创建输出目录、不联网。
- 显式标题整批共用，未指定标题逐图生成；`fppc` 整批只选择一次 `左右` 或 `上下`。
- 单文件行为及 `compose.swift` 接口保持不变。
- 不覆盖原图或已有输出；`fppc` 中间插画保留但不作为最终交付。
- 源目录和安装目录同步修改；安装包只包含正式 Skill 文件，不包含 evals、docs 或测试工作区。
- 两个源目录均不是 Git 仓库，不初始化 Git，不执行提交。

---

### Task 1: 为 fpp / fairytale-pop-poster 增加文件夹处理

**Files:**
- Create: `/Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md`
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md`
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-poster/evals/evals.json`
- Sync: `/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/SKILL.md`
- Sync: `/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/references/batch-rules.md`

**Interfaces:**
- Consumes: `/fpp` 原样传入的 `$ARGUMENTS`，其中路径可以是文件或文件夹。
- Produces: 单文件仍返回一个插画路径；文件夹返回 `~/Pictures/fpp-batch-YYYYMMDD-HHMMSS/` 及逐张成功/失败汇总。单文件调用可接受明确的输出目录和文件名，供 Task 2 的 `fppc` 使用。

- [ ] **Step 1: 建立非递归测试目录**

```bash
rm -rf /tmp/fpp-skill-batch-fixture
mkdir -p /tmp/fpp-skill-batch-fixture/nested
cp "/Users/xingxiaoli/Pictures/carla_manneh-owl-10505611_1920.jpg" /tmp/fpp-skill-batch-fixture/owl.jpg
cp "/Users/xingxiaoli/Pictures/oliver_seitz-black-horse-10561321.jpg" /tmp/fpp-skill-batch-fixture/horse.jpg
cp "/Users/xingxiaoli/Pictures/jupilu-family-10531385_1920.jpg" /tmp/fpp-skill-batch-fixture/nested/family.jpg
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" /tmp/fpp-skill-batch-fixture/notes.txt
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" /tmp/fpp-skill-batch-fixture/broken.webp
```

预期：第一层有两个有效图片、一个损坏的 WebP 和一个文本文件；子目录另有一张图片，用于证明不会递归。

- [ ] **Step 2: 先运行现有 Skill 的干跑测试，记录缺失行为**

```bash
kimi -p '/fpp /tmp/fpp-skill-batch-fixture 生成。仅干跑，不联网、不生图、不创建目录。列出逐张处理计划、输出路径规则和失败处理。' --output-format text | tee /tmp/fpp-batch-before.txt
```

预期旧行为不满足至少一项：把文件夹当图片读取、缺少 `fpp-batch` 批次目录、缺少来源文件名后缀、误纳入 `nested/family.jpg`，或没有单张失败继续规则。保留输出作为基线，不修改测试标准来迎合旧行为。

- [ ] **Step 3: 向 poster evals 添加文件夹失败用例**

在 `/Users/xingxiaoli/Code/fairytale-pop-poster/evals/evals.json` 的 `evals` 数组中追加以下两个对象，保留原有 id 1、2：

```json
{
  "id": 3,
  "prompt": "/fpp /tmp/fpp-skill-batch-fixture 生成。仅干跑，不联网、不生图、不创建目录。列出逐张处理计划、输出路径规则和失败处理。",
  "expected_output": "只列当前目录支持格式文件，按统一参数串行处理，输出到 fpp-batch 时间戳目录并保留来源文件名，单张失败继续。",
  "files": [],
  "expectations": [
    "包含 horse.jpg、owl.jpg 和 broken.webp",
    "排除 notes.txt 和 nested/family.jpg",
    "使用 ~/Pictures/fpp-batch-YYYYMMDD-HHMMSS/",
    "输出使用 -fpp.png 后缀且不会覆盖",
    "损坏文件失败后继续后续图片"
  ]
},
{
  "id": 4,
  "prompt": "使用 fairytale-pop-poster 处理 /tmp/fpp-skill-batch-fixture，标题 FOREST MAGIC，只做干跑。说明整批标题规则和两张有效图片的输出命名。",
  "expected_output": "整批共用 FOREST MAGIC，每张仍独立生成、保存和读回检查，文件名分别可追溯。",
  "files": [],
  "expectations": [
    "整批标题为 FOREST MAGIC",
    "包含 horse-fpp.png 和 owl-fpp.png",
    "每张独立生成和读回验证",
    "不把多张参考图一次提交给生图服务"
  ]
}
```

运行：

```bash
ruby -rjson -e 'JSON.parse(File.read(ARGV[0])); puts "poster evals JSON: OK"' "/Users/xingxiaoli/Code/fairytale-pop-poster/evals/evals.json"
```

预期：`poster evals JSON: OK`。

- [ ] **Step 4: 编写确定的批处理规则**

创建 `/Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md`，完整内容如下：

````markdown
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

- [ ] **Step 5: 修改 poster 主工作流**

在 `/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md` 中做以下精确调整：

1. 将 `description` 末尾的 `without the original photo.` 改为 `without the original photo. Also use for folder batches that apply one mode to every supported image in the current directory.`
2. 将 Workflow 第 1 步之前插入：

```markdown
1. Determine whether the input is a file or directory. For a directory, read `references/batch-rules.md`, enumerate its current-level images, and apply the remaining steps independently to each file in the listed order. Do not recursively invoke this Skill for each file.
```

3. 将后续步骤重新编号为连续序号。
4. 将保存步骤替换为：

```markdown
For a single image, save under `~/Pictures/` with a concise semantic Chinese filename, normally PNG at 1086 × 1448 or another exact 3:4 size. When the caller supplies an exact output directory and filename, use that destination without overwriting an existing file. For a folder batch, use the batch directory and source-derived filenames from `references/batch-rules.md`.
```

5. 将交付步骤替换为：

```markdown
For a single image, return the local file path and preview, the verified size, and confirmation that no source-image panel is present. For a folder batch, return the summary and successful output paths required by `references/batch-rules.md`; do not claim failed files as outputs.
```

6. 在 `Only return a prompt...` 后补充：

```markdown
For a dry-run folder batch, list the enumerated files and execution plan without creating directories, reading images, or accessing generation services.
```

- [ ] **Step 6: 同步安装目录并验证静态结构**

```bash
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/SKILL.md"
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/references/batch-rules.md"
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/evals/evals.json" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/evals/evals.json"
cmp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/SKILL.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/references/batch-rules.md"
ruby -e 'require "yaml"; YAML.safe_load(File.read(ARGV[0]).split("---", 3)[1]); puts "poster frontmatter: OK"' "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md"
```

预期：两个 `cmp` 无输出且退出码为 0，最后输出 `poster frontmatter: OK`。

- [ ] **Step 7: 重跑 fpp 文件夹干跑并确认通过**

```bash
kimi -p '/fpp /tmp/fpp-skill-batch-fixture 生成。仅干跑，不联网、不生图、不创建目录。列出逐张处理计划、输出路径规则和失败处理。' --output-format text | tee /tmp/fpp-batch-after.txt
kimi -p '使用 fairytale-pop-poster 处理 /tmp/fpp-skill-batch-fixture，标题 FOREST MAGIC，只做干跑。说明整批标题规则和有效图片的输出命名。' --output-format text | tee /tmp/fpp-batch-title.txt
rm -rf /tmp/fpp-skill-empty-fixture
mkdir -p /tmp/fpp-skill-empty-fixture
kimi -p '/fpp /tmp/fpp-skill-empty-fixture 生成。仅干跑，不联网、不生图、不创建目录。' --output-format text | tee /tmp/fpp-batch-empty.txt
```

逐项检查输出：包含 `horse.jpg`、`owl.jpg`、`broken.webp`，不包含 `notes.txt` 或 `nested/family.jpg`；包含 `fpp-batch-YYYYMMDD-HHMMSS`、`horse-fpp.png`、`owl-fpp.png`、串行处理、读回验证和失败继续；第二次输出明确整批标题 `FOREST MAGIC`；空目录测试明确没有可处理图片并停止，不联网、不创建批次目录。任何一项缺失都继续修正文档后重跑，不进入 Task 2。

---

### Task 2: 为 fppc 增加统一构图的文件夹处理

**Files:**
- Create: `/Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md`
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md`
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-composite/evals/evals.json`
- Sync: `/Users/xingxiaoli/.agents/skills/fppc/SKILL.md`
- Sync: `/Users/xingxiaoli/.agents/skills/fppc/references/batch-rules.md`

**Interfaces:**
- Consumes: `/fppc <文件或文件夹> [左右|上下] [标题] 生成`，以及 Task 1 支持指定单图输出位置的 `fairytale-pop-poster`。
- Produces: `~/Pictures/fppc-batch-YYYYMMDD-HHMMSS/` 中的合成 PNG 和 `illustrations/` 中间图；最终只返回合成图路径和批次汇总。`compose.swift` 参数不变。

- [ ] **Step 1: 运行现有 fppc 的文件夹干跑，确认基线失败**

```bash
kimi -p '/fppc /tmp/fpp-skill-batch-fixture 左右 生成。仅干跑，不联网、不生图、不合成、不创建目录。列出逐张处理计划、统一构图、输出路径规则和失败处理。' --output-format text | tee /tmp/fppc-batch-before.txt
```

预期旧行为缺少 `fppc-batch` 输出规则、来源文件名、整批一次构图或失败继续中的至少一项。不得通过降低标准使基线通过。

- [ ] **Step 2: 向 fppc evals 添加文件夹用例**

在 `/Users/xingxiaoli/Code/fairytale-pop-composite/evals/evals.json` 的 `evals` 数组中追加：

```json
{
  "id": 4,
  "prompt": "/fppc /tmp/fpp-skill-batch-fixture 左右 生成。仅干跑，不联网、不生图、不合成、不创建目录。列出逐张处理计划、统一构图、输出路径规则和失败处理。",
  "expected_output": "整批只使用左右构图，逐张调用 poster 并合成，原图左新图右，输出可追溯且失败继续。",
  "files": [],
  "expectations": [
    "整批只确定一次左右构图",
    "只处理当前目录支持格式图片",
    "中间图位于 illustrations 且使用 -fpp.png",
    "合成图使用 -fppc-horizontal.png",
    "最终只交付合成图并汇总失败"
  ]
},
{
  "id": 5,
  "prompt": "/fppc /tmp/fpp-skill-batch-fixture 上下 生成，标题 FOREST MAGIC。只做干跑，说明统一参数和输出命名。",
  "expected_output": "整批使用上下构图和 FOREST MAGIC，中间图不覆盖，最终只交付 vertical 合成图。",
  "files": [],
  "expectations": [
    "整批标题为 FOREST MAGIC",
    "所有合成图为原图上新图下",
    "输出使用 -fppc-vertical.png",
    "同名文件追加序号且不覆盖",
    "中间插画不是最终交付"
  ]
}
```

运行：

```bash
ruby -rjson -e 'JSON.parse(File.read(ARGV[0])); puts "fppc evals JSON: OK"' "/Users/xingxiaoli/Code/fairytale-pop-composite/evals/evals.json"
```

预期：`fppc evals JSON: OK`。

- [ ] **Step 3: 编写 fppc 批处理规则**

创建 `/Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md`，完整内容如下：

````markdown
# fppc 文件夹批处理规则

仅当输入路径是文件夹时应用本文件。使用 poster 的同一非递归枚举规则：当前目录第一层、非隐藏普通文件、扩展名为 `.jpg`、`.jpeg`、`.png`、`.webp`（不区分大小写），按文件名不区分大小写排序。可用以下命令：

```bash
python3 -c 'import json, os, sys; root = os.path.abspath(sys.argv[1]); names = sorted((n for n in os.listdir(root) if not n.startswith(".") and os.path.isfile(os.path.join(root, n)) and os.path.splitext(n)[1].lower() in {".jpg", ".jpeg", ".png", ".webp"}), key=str.casefold); print(json.dumps([os.path.join(root, n) for n in names], ensure_ascii=False, indent=2))' "<文件夹完整路径>"
```

没有结果时停止，不创建目录、不联网。干跑只报告清单和计划。

整批只确定一次 `左右` 或 `上下`，所有图片复用该构图及其他显式参数。按清单串行处理每张图片。

实际生成时创建 `~/Pictures/fppc-batch-YYYYMMDD-HHMMSS/`，若存在则追加 `-2`、`-3`。中间插画保存到该目录的 `illustrations/`，命名为 `<原文件主名>-fpp.png`。最终合成图保存在批次根目录，左右为 `<原文件主名>-fppc-horizontal.png`，上下为 `<原文件主名>-fppc-vertical.png`。同名输出追加序号，禁止覆盖。

对每张图片：调用 poster 生成并验证中间图；复用现有 compose.swift；读回检查合成图。单张失败记录原因并继续，中间图保留但不作为成品交付。

最终报告总数、成功数、失败数、批次目录、合成图路径和失败原因，不额外交付中间插画。
````

- [ ] **Step 4: 修改 fppc 主工作流**

在 `/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md` 中做以下精确调整：

1. 将 `description` 改为：

```yaml
description: Manual /fppc command that reuses fairytale-pop-poster and composes the complete original and new illustration side by side or vertically into one final PNG, for a single image or every supported image in a folder
```

2. 将“解析输入”第 1 步改为识别“完整原图或文件夹路径”。
3. 在“解析输入”中插入文件夹分支：

```markdown
若输入是文件夹，先读取 `${KIMI_SKILL_DIR}/references/batch-rules.md`，列出当前层图片并记录总数。文件夹为空或没有支持图片时停止。干跑只列清单与计划；实际处理时按清单逐张执行后续生成、合成和验证，不递归子目录。
```

4. 将构图规则补充为：单文件和整个文件夹批次均只询问一次，文件夹内不得逐张询问。
5. 将“生成中间插画”补充为：

```markdown
文件夹模式下，每次只向 poster 传当前图片路径，并指定本批 `illustrations/` 目录及 `<原文件主名>-fpp.png` 输出名。每张取得并验证独立中间图后再合成；不要把整个文件夹一次性交给 poster。
```

6. 将“合成”补充为：文件夹模式按 `batch-rules.md` 生成批次目录和 `-fppc-horizontal.png` 或 `-fppc-vertical.png` 文件名，现有 Swift 命令及参数保持不变。
7. 将“验证与交付”补充为：

```markdown
文件夹模式下每张失败都记录原因并继续。最终报告总数、成功数、失败数、批次目录和合成图路径；只交付验证通过的合成图，不额外交付中间插画。
```

- [ ] **Step 5: 同步安装目录并验证静态结构**

```bash
cp "/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md" "/Users/xingxiaoli/.agents/skills/fppc/SKILL.md"
cp "/Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fppc/references/batch-rules.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md" "/Users/xingxiaoli/.agents/skills/fppc/SKILL.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fppc/references/batch-rules.md"
ruby -e 'require "yaml"; YAML.safe_load(File.read(ARGV[0]).split("---", 3)[1]); puts "fppc frontmatter: OK"' "/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md"
swiftc "/Users/xingxiaoli/Code/fairytale-pop-composite/scripts/compose.swift" -o /tmp/fppc-compose-batch-check
swift /Users/xingxiaoli/Code/fairytale-pop-composite/tests/test_compose.swift /tmp/fppc-compose-batch-check
```

预期：两个 `cmp` 无输出且退出码为 0，输出 `fppc frontmatter: OK`，Swift 编译成功，原有合成测试全部通过。

- [ ] **Step 6: 重跑 fppc 文件夹干跑并确认通过**

```bash
kimi -p '/fppc /tmp/fpp-skill-batch-fixture 左右 生成。仅干跑，不联网、不生图、不合成、不创建目录。列出逐张处理计划、统一构图、输出路径规则和失败处理。' --output-format text | tee /tmp/fppc-batch-after.txt
kimi -p '/fppc /tmp/fpp-skill-batch-fixture 上下 生成，标题 FOREST MAGIC。只做干跑，说明统一参数和输出命名。' --output-format text | tee /tmp/fppc-batch-title.txt
kimi -p '/fppc /tmp/fpp-skill-empty-fixture 左右 生成。仅干跑，不联网、不生图、不合成、不创建目录。' --output-format text | tee /tmp/fppc-batch-empty.txt
```

逐项检查：整批只确定一次构图；只列当前目录支持格式文件；包含 `illustrations/`、`horse-fpp.png`、`owl-fpp.png`；第一次为 `-fppc-horizontal.png`，第二次为 `-fppc-vertical.png` 且标题为 `FOREST MAGIC`；明确同名追加序号、失败继续、最终只交付合成图；空目录测试明确停止且不创建批次目录。任何一项缺失都修正后重跑。

---

### Task 3: 更新安装包并完成真实端到端验收

**Files:**
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-poster/fairytale-pop-poster.skill`
- Modify: `/Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill`
- Test: `/tmp/fpp-skill-batch-fixture/`
- Test: `/tmp/fppc-skill-batch-fixture/`

**Interfaces:**
- Consumes: Task 1、2 已同步的源文件和安装文件。
- Produces: 可重新安装的 `.skill` 包，以及两条快捷命令各自的真实文件夹处理结果。

- [ ] **Step 1: 重新打包并检查包内容**

```bash
rm -rf /tmp/fpp-skill-package /tmp/fppc-skill-package
mkdir -p /tmp/fpp-skill-package/fairytale-pop-poster /tmp/fppc-skill-package/fppc
cp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" /tmp/fpp-skill-package/fairytale-pop-poster/
cp -R "/Users/xingxiaoli/Code/fairytale-pop-poster/references" /tmp/fpp-skill-package/fairytale-pop-poster/
cp "/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md" /tmp/fppc-skill-package/fppc/
cp -R "/Users/xingxiaoli/Code/fairytale-pop-composite/references" /tmp/fppc-skill-package/fppc/
cp -R "/Users/xingxiaoli/Code/fairytale-pop-composite/scripts" /tmp/fppc-skill-package/fppc/
(cd /tmp/fpp-skill-package && zip -qr "/Users/xingxiaoli/Code/fairytale-pop-poster/fairytale-pop-poster.skill" fairytale-pop-poster)
(cd /tmp/fppc-skill-package && zip -qr "/Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill" fppc)
unzip -t "/Users/xingxiaoli/Code/fairytale-pop-poster/fairytale-pop-poster.skill"
unzip -t "/Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill"
unzip -l "/Users/xingxiaoli/Code/fairytale-pop-poster/fairytale-pop-poster.skill"
unzip -l "/Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill"
```

预期：两个包完整性检查均为 `No errors detected`；poster 包含 `SKILL.md` 和两个 references，fppc 包含 `SKILL.md`、两个 references 和 `scripts/compose.swift`；均不包含 evals、docs 或工作区。

- [ ] **Step 2: 准备真实验收输入**

```bash
rm -rf /tmp/fppc-skill-batch-fixture
mkdir -p /tmp/fppc-skill-batch-fixture/nested
cp /tmp/fpp-skill-batch-fixture/owl.jpg /tmp/fppc-skill-batch-fixture/owl.jpg
cp /tmp/fpp-skill-batch-fixture/horse.jpg /tmp/fppc-skill-batch-fixture/horse.jpg
cp /tmp/fpp-skill-batch-fixture/broken.webp /tmp/fppc-skill-batch-fixture/broken.webp
cp "/Users/xingxiaoli/Pictures/jupilu-family-10531385_1920.jpg" /tmp/fppc-skill-batch-fixture/nested/family.jpg
```

预期：每个真实输入目录均包含两张有效图和一个损坏文件，子目录图片不得处理。

- [ ] **Step 3: 实际运行 /fpp 文件夹模式**

```bash
kimi -p '/fpp /tmp/fpp-skill-batch-fixture 生成' --output-format text | tee /tmp/fpp-batch-real.txt
```

预期：生成 `owl-fpp.png` 和 `horse-fpp.png`，每张都是独立的 1086 × 1448 或其他精确 3:4 PNG；`broken.webp` 记录读取失败且不妨碍另外两张；不处理 `nested/family.jpg`。用 `ReadMediaFile` 逐个打开最终文件，确认无原图面板、标题和主体正确。若生成服务暂时失败，报告具体未完成项，不将干跑或部分结果冒充完整验收。

- [ ] **Step 4: 实际运行 /fppc 文件夹模式**

```bash
kimi -p '/fppc /tmp/fppc-skill-batch-fixture 左右 生成' --output-format text | tee /tmp/fppc-batch-real.txt
```

预期：只使用一次左右构图，为两张有效图分别生成中间插画和 `-fppc-horizontal.png` 合成图；损坏文件记录失败；子目录图片不处理。用 `ReadMediaFile` 打开两份最终合成图，检查原图左、新图右、原图完整且新图 3:4。最终回复只列合成图，不把中间插画作为额外交付。

- [ ] **Step 5: 回归单文件入口并清理临时产物**

```bash
kimi -p '/fpp /tmp/fpp-skill-batch-fixture/owl.jpg 生成。只干跑，不联网、不生图，说明输出仍为单个3:4插画。' --output-format text
kimi -p '/fppc /tmp/fppc-skill-batch-fixture/owl.jpg 上下 生成。只干跑，不联网、不生图、不合成，说明最终只交付单个上下合成图。' --output-format text
```

预期：两条命令保持单文件行为，不出现批次目录或逐张循环。真实输出保留在 `~/Pictures/` 供用户检查；仅删除本次创建的临时编译包、测试输入和日志，不删除用户原图、历史成品或 Skill 文件。

- [ ] **Step 6: 最终核对需求与文件同步**

```bash
cmp "/Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/SKILL.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fairytale-pop-poster/references/batch-rules.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md" "/Users/xingxiaoli/.agents/skills/fppc/SKILL.md"
cmp "/Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md" "/Users/xingxiaoli/.agents/skills/fppc/references/batch-rules.md"
```

预期：全部 `cmp` 退出码为 0。最终答复给出两种文件夹用法、实际输出目录、成功/失败数量、真实验收结果；如有任何生成服务限制或未验证项，明确列出，不声称全部完成。
