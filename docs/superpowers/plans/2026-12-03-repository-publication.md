# Fairytale Pop Skills Repository Publication Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish both existing fairytale-pop skills, their shortcut, tests, and installable packages as a verified public GitHub repository.

**Architecture:** Assemble a monorepo under `skills/`, `commands/`, and `dist/` without modifying either source project. Validate the exact copied files locally, create an empty public GitHub repository through the authenticated browser, push `main` over SSH, and verify a fresh remote clone.

**Tech Stack:** Git, GitHub, SSH, macOS `rsync`, Swift, Ruby YAML, Python 3 standard library, web-access CDP.

## Global Constraints

- Local repository: `/Users/xingxiaoli/Code/fairytale-pop-skills/`.
- Remote repository: `git@github.com:laizhenxing/fairytale-pop-skills.git`, public, default branch `main`.
- Keep `/Users/xingxiaoli/Code/fairytale-pop-poster/`, `/Users/xingxiaoli/Code/fairytale-pop-composite/`, and all installed skills unchanged.
- Exclude `fppc-workspace/`, `.DS_Store`, temporary output, and local caches.
- Do not add a license, install GitHub CLI, force-push, overwrite an existing remote repository, or disable verification.
- Use the `web-access` skill for GitHub browser operations and close only tabs created by this task.

---

### Task 1: Assemble the Repository

**Files:**
- Create: `README.md`
- Create: `.gitignore`
- Create: `commands/fpp.md`
- Create: `dist/fairytale-pop-poster.skill`
- Create: `dist/fppc.skill`
- Create: `skills/fairytale-pop-poster/**`
- Create: `skills/fppc/**`
- Existing: `docs/superpowers/specs/2026-12-03-repository-publication-design.md`
- Existing: `docs/superpowers/plans/2026-12-03-repository-publication.md`

**Interfaces:**
- Consumes: the two existing source directories and `/Users/xingxiaoli/.agents/skills/fpp.md`.
- Produces: the complete local repository layout used by validation and publication.

- [ ] **Step 1: Commit this implementation plan**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
git add docs/superpowers/plans/2026-12-03-repository-publication.md
git commit -m "docs: add repository publication plan"
```

Expected: one new commit containing only the implementation plan.

- [ ] **Step 2: Run the assembly preflight and confirm it fails before files exist**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
test -f README.md && test -f commands/fpp.md && test -f skills/fairytale-pop-poster/SKILL.md && test -f skills/fppc/SKILL.md && test -f dist/fairytale-pop-poster.skill && test -f dist/fppc.skill
```

Expected: nonzero exit because the repository content has not been assembled.

- [ ] **Step 3: Copy the approved content without changing sources**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
mkdir -p commands dist skills/fairytale-pop-poster skills/fppc
rsync -a --exclude='*.skill' /Users/xingxiaoli/Code/fairytale-pop-poster/ skills/fairytale-pop-poster/
rsync -a --exclude='*.skill' --exclude='fppc-workspace/' /Users/xingxiaoli/Code/fairytale-pop-composite/ skills/fppc/
cp /Users/xingxiaoli/.agents/skills/fpp.md commands/fpp.md
cp /Users/xingxiaoli/Code/fairytale-pop-poster/fairytale-pop-poster.skill dist/fairytale-pop-poster.skill
cp /Users/xingxiaoli/Code/fairytale-pop-composite/fppc.skill dist/fppc.skill
```

Expected: source files appear under `skills/`, packages under `dist/`, and no `fppc-workspace` directory is copied.

- [ ] **Step 4: Write `.gitignore` with exactly this content**

```gitignore
.DS_Store
**/fppc-workspace/
*.crdownload
/output/
/outputs/
```

- [ ] **Step 5: Write `README.md` with exactly this content**

````markdown
# Fairytale Pop Skills

两个用于 Kimi Code 的童话波普插画技能：

- **fairytale-pop-poster / `/fpp`**：根据照片重新绘制 3:4 单幅插画海报，交付图不包含原照片。
- **fairytale-pop-composite / `/fppc`**：将原照片与新插画合成为一张交付图，可选择左右或上下构图。

两个技能均支持单张图片和文件夹批处理。批处理只处理当前目录的 JPG、JPEG、PNG、WebP，不递归子目录；逐张串行处理，单张失败继续，不覆盖已有文件。`/fppc` 整批只选择一次构图方向。

## 使用方法

```text
/fpp /绝对路径/图片.jpg 生成
/fppc /绝对路径/图片.jpg 生成
/fpp /绝对路径/图片文件夹 生成
/fppc /绝对路径/图片文件夹 生成
```

使用 `/fppc` 时，按提示选择“左右”或“上下”。文件夹中的显式标题等参数会统一应用于整批。

## 手动安装

在本仓库根目录执行：

```bash
mkdir -p ~/.agents/skills
rsync -a skills/fairytale-pop-poster/ ~/.agents/skills/fairytale-pop-poster/
rsync -a skills/fppc/ ~/.agents/skills/fppc/
cp commands/fpp.md ~/.agents/skills/fpp.md
```

重新启动或刷新 Kimi Code 的技能列表后，使用 `/fpp` 和 `/fppc`。

也可以将 `dist/fairytale-pop-poster.skill` 和 `dist/fppc.skill` 导入支持 `.skill` 安装包的客户端；没有导入入口时使用上面的手动安装方式。

## 仓库结构

```text
skills/fairytale-pop-poster/  单幅海报技能源码、评测和文档
skills/fppc/                  合成技能源码、脚本、测试、评测和文档
commands/fpp.md               /fpp 纯转发快捷命令
dist/                         两个可安装的 .skill 包
```

## 验证

```bash
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-test
unzip -t dist/fairytale-pop-poster.skill
unzip -t dist/fppc.skill
```

合成测试覆盖左右和上下构图、尺寸、排列顺序以及原图不裁切。

## 许可证

当前未选择开源许可证。复制、修改或再发布前请先联系仓库所有者。
````

- [ ] **Step 6: Verify assembly and commit it**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
test -f README.md && test -f commands/fpp.md && test -f skills/fairytale-pop-poster/SKILL.md && test -f skills/fppc/SKILL.md && test -f dist/fairytale-pop-poster.skill && test -f dist/fppc.skill
test ! -e skills/fppc/fppc-workspace
cmp commands/fpp.md /Users/xingxiaoli/.agents/skills/fpp.md
git add README.md .gitignore commands dist skills
git commit -m "feat: publish fairytale pop skill collection"
```

Expected: all checks exit 0 and the second repository commit contains the assembled collection.

### Task 2: Validate the Local Deliverable

**Files:**
- Test: `skills/fppc/tests/test_compose.swift`
- Validate: `skills/fairytale-pop-poster/SKILL.md`
- Validate: `skills/fppc/SKILL.md`
- Validate: `dist/fairytale-pop-poster.skill`
- Validate: `dist/fppc.skill`

**Interfaces:**
- Consumes: Task 1's committed repository.
- Produces: a clean, verified local `main` ready to publish.

- [ ] **Step 1: Compare copied runtime files with their sources**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
cmp skills/fairytale-pop-poster/SKILL.md /Users/xingxiaoli/Code/fairytale-pop-poster/SKILL.md
cmp skills/fairytale-pop-poster/references/batch-rules.md /Users/xingxiaoli/Code/fairytale-pop-poster/references/batch-rules.md
cmp skills/fairytale-pop-poster/references/prompt-template.md /Users/xingxiaoli/Code/fairytale-pop-poster/references/prompt-template.md
cmp skills/fppc/SKILL.md /Users/xingxiaoli/Code/fairytale-pop-composite/SKILL.md
cmp skills/fppc/references/batch-rules.md /Users/xingxiaoli/Code/fairytale-pop-composite/references/batch-rules.md
cmp skills/fppc/references/layout-rules.md /Users/xingxiaoli/Code/fairytale-pop-composite/references/layout-rules.md
cmp skills/fppc/scripts/compose.swift /Users/xingxiaoli/Code/fairytale-pop-composite/scripts/compose.swift
cmp skills/fppc/tests/test_compose.swift /Users/xingxiaoli/Code/fairytale-pop-composite/tests/test_compose.swift
```

Expected: every `cmp` exits 0 with no output.

- [ ] **Step 2: Validate packages, YAML, and JSON**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
unzip -t dist/fairytale-pop-poster.skill
unzip -t dist/fppc.skill
unzip -p dist/fairytale-pop-poster.skill fairytale-pop-poster/SKILL.md | cmp - skills/fairytale-pop-poster/SKILL.md
unzip -p dist/fppc.skill fppc/SKILL.md | cmp - skills/fppc/SKILL.md
python3 -c 'import json; [json.load(open(p)) for p in ["skills/fairytale-pop-poster/evals/evals.json", "skills/fppc/evals/evals.json"]]; print("PASS: eval JSON")'
ruby -ryaml -e 'ARGV.each { |f| m = File.read(f).match(/\A---\s*\n(.*?)\n---\s*\n/m) or abort("missing frontmatter: #{f}"); YAML.safe_load(m[1]); puts "PASS YAML: #{f}" }' skills/fairytale-pop-poster/SKILL.md skills/fppc/SKILL.md
```

Expected: both archives report no errors, package comparisons exit 0, and JSON/YAML checks print PASS.

- [ ] **Step 3: Run the real composition test**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-repository-check
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-repository-check
```

Expected: `PASS: horizontal and vertical composition, dimensions, ordering, and uncropped original`.

- [ ] **Step 4: Confirm a clean repository with no excluded artifacts**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
test -z "$(git status --porcelain)"
test -z "$(find . \( -name .DS_Store -o -name fppc-workspace -o -name '*.crdownload' \) -print)"
```

Expected: both checks exit 0. Do not commit generated test output.

### Task 3: Publish and Verify the Remote Repository

**Files:**
- Publish: the entire local `/Users/xingxiaoli/Code/fairytale-pop-skills/` repository.
- Verify: temporary clone at `/tmp/fairytale-pop-skills-remote-check/`.

**Interfaces:**
- Consumes: verified local `main` and authenticated GitHub account `laizhenxing`.
- Produces: public `https://github.com/laizhenxing/fairytale-pop-skills` with `origin/main` equal to local `HEAD`.

- [ ] **Step 1: Create an empty public repository through the authenticated browser**

Run the `web-access` preflight, display its required automation warning, and open `https://github.com/new` in a new background tab. Confirm the page shows owner `laizhenxing`; if it shows a login page, stop and ask the user to log in.

Set exactly:
- Repository name: `fairytale-pop-skills`
- Description: `Kimi Code skills for fairytale pop posters and original-plus-illustration composites`
- Visibility: `Public`
- Add README: off
- Add `.gitignore`: off
- Add license: off

Submit the form once. Wait until the repository page or its empty-repository setup page is available at `https://github.com/laizhenxing/fairytale-pop-skills`. If GitHub reports that the name already exists, stop without modifying that repository.

- [ ] **Step 2: Push local `main` over SSH**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
git remote add origin git@github.com:laizhenxing/fairytale-pop-skills.git
git push -u origin main
```

Expected: GitHub accepts the new branch and sets `origin/main` as upstream. Do not use `--force`.

- [ ] **Step 3: Verify the remote commit and public page**

```bash
cd /Users/xingxiaoli/Code/fairytale-pop-skills
test "$(git ls-remote origin refs/heads/main | awk '{print $1}')" = "$(git rev-parse HEAD)"
test "$(curl -s -o /dev/null -w '%{http_code}' https://github.com/laizhenxing/fairytale-pop-skills)" = "200"
```

Expected: both checks exit 0; the unauthenticated HTTP request proves the repository is publicly readable. In the browser, open the public repository URL and confirm the file list includes `README.md`, `commands/`, `dist/`, `skills/`, and `docs/`.

- [ ] **Step 4: Clone the remote and repeat key checks on the clone**

```bash
test ! -e /tmp/fairytale-pop-skills-remote-check
git clone git@github.com:laizhenxing/fairytale-pop-skills.git /tmp/fairytale-pop-skills-remote-check
cd /tmp/fairytale-pop-skills-remote-check
test "$(git rev-parse HEAD)" = "$(git -C /Users/xingxiaoli/Code/fairytale-pop-skills rev-parse HEAD)"
cmp commands/fpp.md /Users/xingxiaoli/.agents/skills/fpp.md
unzip -t dist/fairytale-pop-poster.skill
unzip -t dist/fppc.skill
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-remote-check
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-remote-check
```

Expected: clone commit matches local `HEAD`, command comparison and package checks exit 0, and Swift prints the same PASS line as Task 2.

- [ ] **Step 5: Clean up only task-owned temporary artifacts**

```bash
rm -rf /tmp/fairytale-pop-skills-remote-check /tmp/fppc-compose-repository-check /tmp/fppc-compose-remote-check
cd /Users/xingxiaoli/Code/fairytale-pop-skills
test -z "$(git status --porcelain)"
test -n "$(git remote get-url origin)"
```

Expected: temporary clone and test output are removed, the local repository remains clean, and `origin` is configured. Close the GitHub tabs created by this task without closing pre-existing user tabs.
