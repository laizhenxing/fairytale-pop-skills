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
