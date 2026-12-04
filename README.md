# Fairytale Pop Skills

两个遵循 Agent Skills 开放标准的童话波普插画工作流程：

- **fairytale-pop-poster**：按照参考图重新绘制 3:4 单幅插画海报，交付图不包含原照片。
- **fppc**：将完整原图与新插画合成为左右或上下构图的一张 PNG。

支持单张图片和当前层文件夹批处理。批处理支持 JPG、JPEG、PNG、WebP，不递归子目录，串行处理，单张失败继续，不覆盖已有文件。

## 能力边界

本仓库只提供通用工作流程，不捆绑生图 API。宿主具备接受参考图的生图工具时会实际生成、保存并读回检查；没有时返回完整提示词，并明确标注“未生成”。Claude Code、Codex 等宿主是否实际出图取决于当前配置的工具。

`fppc` 依赖 `fairytale-pop-poster`，请始终同时安装两个技能。

## 安装

需要 Python 3.10+。安装器本身只使用标准库，不会安装依赖或覆盖已有技能。

```bash
python3 scripts/install.py --target claude     # ~/.claude/skills/
python3 scripts/install.py --target codex      # ~/.agents/skills/
python3 scripts/install.py --target kimi       # ~/.agents/skills/ + fpp.md
python3 scripts/install.py --target deepseek   # ~/.dsh/skills/
python3 scripts/install.py --target codebuddy  # ~/.codebuddy/skills/
```

Windows 可使用 `py scripts/install.py ...`。重复安装默认停止；确认要替换这两个技能时追加 `--force`。自定义目录使用 `--dest /完整路径`。

### WorkBuddy Desktop

打开“技能 → 添加技能 → 上传技能”，先导入 `dist/fairytale-pop-poster.zip`，再导入 `dist/fppc.zip`。官方文档：https://www.workbuddy.ai/docs/zh/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills

### 豆包电脑版

在工作任务中创建两个自定义技能，分别使用：

- `adapters/doubao/fpp.md`
- `adapters/doubao/fppc.md`

这些文件包含当前完整技能正文和资源。豆包采用自定义技能创建方式，不使用未公开的文件目录安装协议。

### 合成器依赖

只有实际运行 `fppc` 合成时需要 Pillow 10+。请明确执行：

```bash
python3 -m pip install -r skills/fppc/requirements.txt
```

macOS 也可编译 `skills/fppc/scripts/compose.swift` 作为备用。Python 合成器用于 macOS、Linux、Windows。

## 调用

| 宿主 | 调用方式 |
|---|---|
| Kimi Code | `/fpp 图片路径 生成`、`/fppc 图片路径 生成` |
| Claude Code | `/fairytale-pop-poster 图片路径 生成`、`/fppc 图片路径 生成` |
| Codex | `$fairytale-pop-poster 图片路径 生成`、`$fppc 图片路径 生成` |
| DeepSeek Harness | 选择技能或使用自然语言提供图片路径和“生成” |
| WorkBuddy | 在技能列表选择技能，提供图片和“生成” |
| 豆包电脑版 | 选择对应自定义技能，提供图片和“生成” |

将“图片路径”替换为单张图片或文件夹的完整路径。`fppc` 会在生图前询问一次左右或上下构图。

## 验证

```bash
python3 -m unittest tests.test_skill_contract tests.test_install tests.test_packages -v
uv run --with 'Pillow>=10' python -m unittest skills.fppc.tests.test_compose -v
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-test
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-test
python3 scripts/build_packages.py
```

Swift 测试仅在 macOS 运行。仓库测试不表示所有宿主均已完成真实生图验收；各宿主和操作系统以实际运行结果为准。

## 仓库结构

```text
skills/            两个开放标准技能及测试
scripts/install.py 多宿主安装器
scripts/build_packages.py ZIP、.skill 和豆包适配器构建
adapters/doubao/   豆包自定义技能创建文档
commands/fpp.md    Kimi /fpp 纯转发器
dist/              可安装 ZIP 与 .skill 包
tests/             安装、格式和打包测试
```

## 许可证

当前未选择开源许可证。复制、修改或再发布前请先联系仓库所有者。
