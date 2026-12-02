# 合成版式与交付检查

新插画尺寸为 `W × H`。两块面板均为 `W × H`，新插画铺满自己的面板。原图等比完整放入面板并居中，空白填 `#F7F2E8`，不得裁切。

外边距和面板间距均为 `max(16, round(H × 0.0125))`。

- `horizontal`：原图左、新图右；画布 `(2M + 2W + G) × (H + 2M)`。
- `vertical`：原图上、新图下；画布 `(W + 2M) × (2M + 2H + G)`。

只添加外边距和面板间距，不添加文字、标签、边框或阴影。输出 PNG，文件名使用 `fairytale-pop-composite-horizontal-YYYYMMDD-HHMMSS.png` 或 `fairytale-pop-composite-vertical-YYYYMMDD-HHMMSS.png`。

读回检查：原图与新图各出现一次；方向和顺序正确；原图边缘完整；新插画保持 3:4；最终回复只交付合成图，不把中间插画作为第二份交付。
