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
swiftc skills/fppc/scripts/compose.swift -o /tmp/fppc-compose-test
swift skills/fppc/tests/test_compose.swift /tmp/fppc-compose-test
unzip -t dist/fairytale-pop-poster.skill
unzip -t dist/fppc.skill
```

合成测试覆盖左右和上下构图、尺寸、排列顺序以及原图不裁切。

## 许可证

当前未选择开源许可证。复制、修改或再发布前请先联系仓库所有者。
