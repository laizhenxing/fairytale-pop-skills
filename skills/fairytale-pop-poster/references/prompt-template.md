# Prompt template

Replace every bracketed slot with details from the current reference. Do not copy the example subjects into a new image.

## Main prompt

```text
以上传的参考图为内容依据，生成一张全新的3:4竖版单幅插画海报。参考图只用于提取主体、动作、服装、道具、场景和配色。最终画面全部为重新绘制的插画，不包含原始照片、原图局部、缩略图、照片拼贴、上下或左右对比。

【主体】
主体数量严格为[SUBJECT_COUNT]。
保留[SUBJECT_DESCRIPTION]，包括[IDENTIFYING_FEATURES]、[POSE_AND_DIRECTION]、[CLOTHING]和[KEY_PROPS]。
保持主体之间的数量、关系和互动。允许轻度Q版化，头部略大、四肢圆润、表情生动，但不要改变身份、动作、朝向或关键道具，不要增加无关人物或动物。

【风格】
采用日系萌系童话插画 × 复古波普艺术 × 赛璐璐动画 × 模切贴纸风格。
使用流畅且略有手绘变化的[OUTLINE_COLOR]粗轮廓线，清晰平涂色块、两层赛璐璐阴影、柔和高光和轻微复古印刷颗粒。
不要写实摄影、3D渲染、塑料质感、油画或水彩。

【配色】
以暖奶油白为海报底色，从参考图提取[SOURCE_COLORS]，转化为明亮协调的糖果配色。配色必须适应当前参考图，不要机械套用固定色板。

【构图】
将主体置于画面中央，后方设置不规则云朵形、花瓣形或有机圆角场景画框。画框内部重新绘制[ENVIRONMENT]。
允许[SUBJECT_OR_PROP]自然突破画框，形成前后层次。主体占画面主要区域，四周保留适量奶油白留白。整张画面只有这一幅插画。

【标题】
在左上方添加两行英文主标题“[TITLE]”，使用复古美式圆胖气泡字体。第一行使用[TITLE_COLOR_1]，第二行使用[TITLE_COLOR_2]，搭配[OUTLINE_COLOR]粗描边、厚实错位投影和少量白色高光。
标题拼写必须准确，不遮挡主体面部或关键动作。
附近添加手写英文副标题“[SUBTITLE]”和一条自由手绘下划线。

【装饰】
根据当前主题加入5—9个有意义的装饰：[DECORATIONS]。装饰简洁，不遮挡主体，不添加无关元素。
四角加入少量稀疏、渐变的复古半调波点。整体像一张精致、快乐、可收藏的童话贴纸海报。

只输出一张高分辨率3:4图片，不要边框，不要作者水印，不要额外说明。
```

## Negative prompt

```text
原始照片，原图局部，原图缩略图，照片拼贴，上下双联，左右对比，分割线，多个分镜，写实摄影，3D渲染，塑料质感，油画，水彩，改变主体数量，增加无关人物，重复主体，改变动作，改变服装，多余肢体，手指错误，五官扭曲，主体过小，画面过满，无关装饰，密集波点，标题遮挡面部，乱码文字，错误拼写，外框，作者水印，签名
```

## Final inspection

- Exact 3:4 canvas and one continuous newly drawn scene.
- No source photo, comparison layout, or thumbnail.
- Correct subject count, identity, action, direction, clothing, and props.
- Correctly spelled two-line bubble title and a handwritten subtitle.
- Cel shading, thick outlines, organic scene frame, related stickers, and sparse halftone dots are visible.
- No accidental watermark, distorted anatomy, or unreadable text.
