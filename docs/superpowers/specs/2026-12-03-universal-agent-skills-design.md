# 通用 Agent Skills 兼容设计

## 目标

将现有 `fairytale-pop-skills` 仓库扩展为以 Agent Skills 开放标准为核心的通用技能集合，同时保留现有 Kimi 使用方式。目标宿主包括 Claude Code、Codex、Kimi Code、DeepSeek Harness、WorkBuddy Desktop、WorkBuddy Code CLI 和豆包电脑版工作任务。

本次只移植技能工作流程，不增加图像生成 API 后端。宿主具备接受参考图的生图工具时实际生成并保存图片；没有合适工具时，交付完整提示词并明确说明未生成图片。不得把提示词伪装成生成结果。

## 非目标

- 不要求用户配置 OpenAI、火山引擎或其他图像生成 API。
- 不保证所有宿主具备图片读取、生图或文件保存能力。
- 不宣称在未实际运行的宿主或操作系统中完成端到端验收。
- 不改变原图、不覆盖用户图片，不静默安装依赖。
- 不为豆包虚构未公开的文件安装目录或安装协议。

## 总体方案

采用“开放标准核心 + 宿主安装适配”。仓库保留 `fairytale-pop-poster` 和 `fppc` 两个技能，二者共享既定风格、批处理和输出契约；`fppc` 依赖同批安装的 poster 工作流。

两个 `SKILL.md` 的 frontmatter 只使用开放标准所需的 `name` 和 `description`。删除 Kimi 专属的 `type`、`disableModelInvocation`、工具名称、`${KIMI_SKILL_DIR}` 和显式 `Skill` 调用。正文使用能力描述，例如“使用宿主图片读取能力”“向用户询问一次构图”“运行宿主可用的 shell 命令”。

所有资源路径均从当前 `SKILL.md` 所在目录解析。宿主提供技能目录变量时可以使用；未提供时，根据已加载的技能文件位置定位资源，不假定当前工作目录。

## 技能行为

### fairytale-pop-poster

1. 识别单文件或当前层文件夹输入，保留现有支持格式、非递归、串行、失败继续和不覆盖规则。
2. 使用宿主视觉能力读取参考图，提取主体、动作、关键物体、环境和配色。
3. 读取本技能 `references/prompt-template.md` 和批处理规则，生成完整提示词。
4. 宿主有合适的参考图生图工具时，实际生成、保存并读回验证；没有工具时返回提示词和“未生成”说明。
5. 用户明确要求提示词或干跑时，不调用生图服务，保持现有行为。

### fppc

1. 在生图前询问一次左右或上下构图；文件夹批次不逐张询问。
2. 使用同批安装的 `fairytale-pop-poster` 工作流生成中间插画。宿主支持技能间调用时可调用；否则读取兄弟技能目录并执行其流程。缺少 poster 时停止并提示同时安装。
3. 有中间插画后，运行跨平台合成脚本并读回验证。
4. 没有生图能力时只交付中间插画提示词和构图说明，不制作只有原图的拼图，不宣称完成合成。

Kimi 的 `commands/fpp.md` 纯转发器继续保留，`/fpp` 与 `/fppc` 用法不变。其他宿主使用自身调用语法和技能名，例如 Codex 的 `$fairytale-pop-poster`、`$fppc`，Claude Code 的 `/fairytale-pop-poster`、`/fppc`；不支持斜杠命令的宿主使用自然语言或技能选择界面。

## 跨平台合成器

在 `skills/fppc/scripts/compose.py` 新增 Python 3.10+ 合成器，命令行参数与现有 Swift 版本一致：

```text
--original <path> --generated <path> --layout <horizontal|vertical> --output <path>
```

使用 Pillow 10 或更高版本解码 JPG/JPEG/PNG/WebP，完整包含原图，不裁切；保持现有奶油背景、边距、尺寸计算、左右/上下排列和 PNG 输出规则。依赖声明放在 `skills/fppc/requirements.txt`，由用户明确安装。

保留 `compose.swift` 作为 macOS 备用实现。通用流程优先使用 Python 合成器；Python 或 Pillow 缺失时，可在 macOS 明确选择 Swift，不在其他系统假装 Swift 可用。

## 安装与分发

新增仓库级 `scripts/install.py`，仅使用 Python 标准库。每次安装同时复制两个技能，默认不覆盖已存在目录；只有显式指定 `--force` 才替换目标技能目录。支持 `--dest` 指定测试或自定义根目录。

| 目标参数 | 宿主 | 默认安装根目录 |
|---|---|---|
| `claude` | Claude Code | `~/.claude/skills/` |
| `codex` | Codex | `~/.agents/skills/` |
| `kimi` | Kimi Code | `~/.agents/skills/`，并安装 `fpp.md` 转发器 |
| `deepseek` | DeepSeek Harness | `~/.dsh/skills/` |
| `codebuddy` | WorkBuddy Code CLI | `~/.codebuddy/skills/` |

WorkBuddy Desktop 采用官方“添加技能 → 上传技能”流程，分别导入 `dist/fairytale-pop-poster.zip` 和 `dist/fppc.zip`；先导入 poster，再导入 `fppc`。

豆包电脑版采用工作任务的自定义技能创建能力。仓库提供 `adapters/doubao/fpp.md` 和 `adapters/doubao/fppc.md`，内容包含创建技能所需的触发条件、完整流程、资源文件和依赖说明。用户分别创建两个自定义技能；这不宣称是官方文件目录安装。

现有 `.skill` 包继续生成供兼容客户端使用，同时新增标准 ZIP：

- `dist/fairytale-pop-poster.zip`
- `dist/fppc.zip`
- `dist/fairytale-pop-poster.skill`
- `dist/fppc.skill`

ZIP 内保留技能顶层目录及运行所需文件，不包含评测、内部设计文档、临时工作区或测试缓存。

## 文档

README 增加兼容矩阵、每个宿主的安装与调用方式、Python/Pillow 依赖、无生图工具时的行为和故障排查。明确区分：

- 格式兼容：符合 `SKILL.md` 结构并可被发现。
- 安装验证：文件已复制或包可导入。
- 运行验证：在指定宿主中完成真实图片流程。

只对实际完成的验证作结论。当前机器未运行的宿主标记为“未实测”，而不是“已支持全部功能”。

## 测试

新增或更新测试，覆盖：

1. 两个 `SKILL.md` 的标准 frontmatter、相对资源引用和宿主专属标记扫描。
2. 安装器在临时 HOME 下的 Claude、Codex、Kimi、DeepSeek、CodeBuddy 路径，双技能复制、Kimi 转发器、防覆盖和 `--force`。
3. Python 合成器的左右/上下尺寸、顺序、不裁切、JPEG/PNG/WebP 输入和错误处理；与现有 Swift 合成规则对照。
4. 现有 Swift 回归测试继续通过。
5. YAML、评测 JSON、ZIP 和 `.skill` 完整性，包内关键文件与源文件一致。
6. 无生图能力场景的干跑或模拟请求只交付提示词，不伪造图片。
7. 在实际可用的宿主中做安装发现或端到端测试；不可用的宿主明确记录未实测。

## 提交与发布

在当前仓库 `/Users/xingxiaoli/Code/fairytale-pop-skills/` 的 `main` 分支完成修改和验证，提交后推送 `origin/main`。保留原有历史和源技能目录，不强制推送。最后核对远程提交，并从远程临时克隆重复关键测试，清理临时文件。

## 官方依据

- Claude Code Skills：https://docs.anthropic.com/en/docs/claude-code/skills
- Codex Skills：https://developers.openai.com/codex/build-skills
- DeepSeek Harness：https://www.deepseek.com/zh/harness/
- DeepSeek Harness 技能目录讨论：https://github.com/deepseek-ai/deepseek-harness/discussions/3980
- WorkBuddy Desktop Skills：https://www.workbuddy.ai/docs/zh/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills
- WorkBuddy Code CLI Skills：https://www.workbuddy.ai/docs/zh/cli/skills
