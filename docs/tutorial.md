# Local walkthrough / 本地实操

Complete the [setup](../README.md#quick-start) first. Run each example
separately from the repository root. Some return **1 on purpose**.
先按[中文快速开始](../README.zh-CN.md)生成素材。以下命令单独执行，退出码 1 是预期的审查结果。

## 1. Inspect and convert / 检查与转换

```sh
python -m designflow images build/demo/images --expect 800x800
python -m designflow images build/demo/images --format jpg --background '#FFFFFF' --out build/white
python -m designflow images build/white
```

Only cutout.png fails the dimensions check (800×600). It has transparent
pixels. Both originals have alpha channels. Both JPEG copies should be
opaque; the matte is a deliberate choice. Fitting within a box never crops,
pads or enlarges. The original extension stays in each output name so
`item.jpg` and `item.png` remain distinct. Existing files are not replaced.
Use a fresh destination. A size finding does not prevent export.

目录只读第一层非隐藏 PNG、JPG、JPEG、WebP 文件；单文件按实际编码识别。
尺寸遵循 EXIF 方向。`alpha_channel` 表示通道存在，`transparency_key` 表示透明键，
`transparent` 表示存在非完全不透明像素。只有 cutout.png 尺寸不符。
导出会重新编码并清除元数据；透明图转 JPEG 要明确指定底色。要保留透明效果请用 PNG 或 WebP。

Limit: single-frame RGB, grayscale or indexed inputs up to 32 MP, including
supported alpha variants. No CMYK, high-bit-depth processing or embedded ICC
profile export. Use a color-managed editor to prepare an untagged sRGB copy.
不适合印刷生产稿。保留原始文件，导出后复查颜色和边缘。

## 2. Check brand usage / 对照 VI 规范

```sh
python -m designflow vi examples/vi-standard.json examples/vi-usage.json
```

Expect two issues: #FF9950 falls outside the palette, and clearance is
10 px against 16 px required. In a private copy change the color to #FF9955
and clearance to 16; rerun with that copy and expect exit 0.
Use exact font family names, six-digit RGB hex (case-insensitive), logo
width and the minimum of all four clearances in final output pixels.
测量同一版标志，填入非空色板与字体列表。标志宽度和最窄净空使用成品像素。
修改实物稿后重新测量；单改表格只用于练习。缺少数据时不要猜。

## 3. Screen an image slot / 检查电商主图

```sh
python -m designflow commerce examples/slot.json build/demo/images/cutout.png
python -m designflow commerce examples/slot.json build/demo/images/tile.png
```

The first fails height and transparency. The second passes even though it
has an alpha channel. Replace the fictional rules with your own exact width
and height, allowed PNG/JPEG/WEBP list, inclusive file size in bytes and
boolean visibility policy. Do not confuse an exact slot with a minimum size.
第一张需要按实际要求重新构图，不能直接拉伸。第二张仅通过文件规则检查，商品与文案仍需核对。

## 4. Screen a deck / 审查提案

```sh
python -m designflow ppt build/demo/review.pptx --min-pt 18 --max-chars 120
```

Expect slide 2 to flag a 12 pt run. Increase it to 18 pt in a working copy
and recheck. Unknown sizes and text-free pages require manual review.
Counts exclude whitespace, include grouped text shapes and omit tables,
masters, chart labels and notes. Example limits are not universal.
检查第 2 页的小字；继承字号不会被当成合格。另看渲染结果，检查遮挡、引用和建议依据。

## 5. Use a skill / 使用 Skill

Open a [skill guide](../skills) in a compatible assistant with access to the
checkout, or follow it manually. No global installation is necessary.
For example: “Read skills/ecommerce-visual/SKILL.md. Using examples/slot.json
and build/demo/images/cutout.png, give me a shot list, measurable corrections
and missing evidence. Treat the product as fictional.”

中文调用示例：“读取 skills/business-ppt-review/SKILL.md，检查 build/demo/review.pptx。
以 18 pt、每页 120 个非空白字符作本次初筛线，给出页码、证据和复测方法。”
Use only synthetic or cleared inputs with an AI host. The CLI itself does not call any model.

## Reports

Use a new path for each report. For example, after setup:

```sh
python -m designflow commerce examples/slot.json build/demo/images/tile.png > build/tile-report.json
python -m json.tool build/tile-report.json
```

| Exit | Output contract / 输出约定 |
| --- | --- |
| 0 | JSON array on stdout; no flags under these rules. 标准输出为 JSON 数组，仅代表本次规则通过。 |
| 1 | JSON array on stdout; check `issues` or `unknown_size_runs`. 有设计偏差或待复核项。 |
| 2 | Batch file errors appear as `error` in stdout rows. Top-level data errors return a JSON object on stderr. Argument errors print usage text to stderr. 批内错误看标准输出，整次数据错误看标准错误 JSON，参数错误为用法文本。 |

Exit 2 takes priority over 1. Handle stderr separately and check the exit
code before reading a report. A report can contain private filenames.
Blank paths are rejected; pass `.` explicitly for the current directory.
重定向会由终端覆盖同名报告，切勿指向原稿。混合批次优先返回 2，成功副本仍保留。
