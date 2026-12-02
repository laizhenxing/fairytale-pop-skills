# fppc 文件夹批处理规则

仅当输入路径是文件夹时应用本文件。使用 poster 的同一非递归枚举规则：当前目录第一层、非隐藏普通文件、扩展名为 `.jpg`、`.jpeg`、`.png`、`.webp`（不区分大小写），按文件名不区分大小写排序。可用以下命令：

```bash
python3 -c 'import json, os, sys; root = os.path.abspath(sys.argv[1]); names = sorted((n for n in os.listdir(root) if not n.startswith(".") and os.path.isfile(os.path.join(root, n)) and os.path.splitext(n)[1].lower() in {".jpg", ".jpeg", ".png", ".webp"}), key=str.casefold); print(json.dumps([os.path.join(root, n) for n in names], ensure_ascii=False, indent=2))' "<文件夹完整路径>"
```

没有结果时停止，不创建目录、不联网。干跑只报告清单和计划。

整批只确定一次 `左右` 或 `上下`，所有图片复用该构图及其他显式参数。按清单串行处理每张图片。

实际生成时创建 `~/Pictures/fppc-batch-YYYYMMDD-HHMMSS/`，若存在则追加 `-2`、`-3`。中间插画保存到该目录的 `illustrations/`，命名为 `<原文件主名>-fpp.png`。最终合成图保存在批次根目录，左右为 `<原文件主名>-fppc-horizontal.png`，上下为 `<原文件主名>-fppc-vertical.png`。同名输出追加序号，禁止覆盖。

对每张图片：调用 poster 生成并验证中间图；优先运行本技能的 scripts/compose.py；仅在 macOS 明确选择 Swift 备用实现；读回检查合成图。单张失败记录原因并继续，中间图保留但不作为成品交付。

最终报告总数、成功数、失败数、批次目录、合成图路径和失败原因，不额外交付中间插画。
