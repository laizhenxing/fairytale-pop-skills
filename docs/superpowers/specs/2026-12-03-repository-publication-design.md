# Fairytale Pop Skills 仓库发布设计

## 目标

将 `fairytale-pop-poster` 与 `fairytale-pop-composite` 整合到一个公开 GitHub 仓库，保留可维护的源码、测试、评测、快捷命令和可安装包。现有源目录和已注册技能保持不动。

## 仓库

- 本地路径：`/Users/xingxiaoli/Code/fairytale-pop-skills/`
- GitHub 仓库名：`fairytale-pop-skills`
- 可见性：公开
- 默认分支：`main`
- 发布方式：通过已登录的 GitHub 浏览器页面创建远程仓库，再使用 Git 推送，不安装 GitHub CLI。
- 不添加开源许可证；许可证由仓库所有者后续明确选择。

## 目录结构

```text
fairytale-pop-skills/
├── README.md
├── .gitignore
├── commands/
│   └── fpp.md
├── dist/
│   ├── fairytale-pop-poster.skill
│   └── fppc.skill
├── skills/
│   ├── fairytale-pop-poster/
│   │   ├── SKILL.md
│   │   ├── evals/
│   │   ├── references/
│   │   └── docs/
│   └── fppc/
│       ├── SKILL.md
│       ├── evals/
│       ├── references/
│       ├── scripts/
│       ├── tests/
│       └── docs/
└── docs/
    └── superpowers/
        ├── specs/
        └── plans/
```

`commands/fpp.md` 保留现有纯转发行为，将参数原样传给 `fairytale-pop-poster`。`fppc` 的目录名和技能名本身提供 `/fppc` 命令，不额外增加重复转发器。

## 内容迁移

仅从以下源目录复制发布所需内容：

- `/Users/xingxiaoli/Code/fairytale-pop-poster/`
- `/Users/xingxiaoli/Code/fairytale-pop-composite/`
- `/Users/xingxiaoli/.agents/skills/fpp.md`

保留两个技能的 `SKILL.md`、参考资料、评测、测试、脚本和现有设计/实施文档。两个现有 `.skill` 文件复制到 `dist/`。排除 `fppc-workspace/`、`.DS_Store`、临时输出和本地缓存，不修改源文件。

README 使用中文，包含技能功能、单张与文件夹批处理用法、手动安装路径、`.skill` 安装方式和测试命令。`.gitignore` 覆盖 `.DS_Store`、临时评测工作区和常见生成输出，不排除应发布的 `.skill` 包。

## 提交与推送

1. 初始化 `main` 分支并提交本设计文档。
2. 设计复核后编写实施计划。
3. 复制文件、编写 README 和 `.gitignore`，完成本地验证。
4. 将完整仓库提交到 `main`。
5. 通过浏览器创建同名公开 GitHub 仓库；如果同名仓库已存在或页面未登录，停止并请求用户处理，不覆盖现有远程内容。
6. 添加远程地址并推送 `main`，随后核对远程默认分支、最新提交和文件清单。

## 验证

- 对复制后的运行时文件与源文件执行逐文件一致性检查。
- 校验两个 `.skill` 包的压缩完整性和包内关键文件。
- 解析两个技能的 YAML frontmatter 与评测 JSON。
- 运行 `skills/fppc/tests/test_compose.swift`，验证左右、上下构图、尺寸、顺序和原图不裁切。
- 从远程临时克隆仓库，确认克隆提交与本地 `HEAD` 一致，并在克隆内容上重复关键检查。
- 删除验证产生的临时文件，保留仓库和真实技能成品。

## 失败处理

GitHub 登录、仓库创建或推送失败时，保留本地仓库和提交，报告具体阻塞原因；不删除或重建远程仓库，不强制推送，不通过关闭验证来绕过失败。
