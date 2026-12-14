# AI-Design-Workflow

[English](README.md) · [操作教程](docs/tutorial.md) · [v0.1.0 发布说明](docs/releases/v0.1.0.md)

给视觉设计师、电商美工和创意团队的本地交付检查工具。命令行不需要 AI 账号或密钥。三个 Skill 提供审查步骤，帮助把检测结果转成可执行的修改建议。

| 任务 | 程序实际检查 | 仍需设计师判断 |
| --- | --- | --- |
| 图片批处理 | 像素尺寸、编码格式、Alpha 通道、实际透明像素；转换和等比缩小 | 裁切、色彩和最终视觉 |
| [VI 规范](skills/vi-preflight/SKILL.md) | 对照 JSON 规范核对色值、字体、标志宽度与安全距离 | 从原稿获取测量值，检查标志变形 |
| [电商视觉](skills/ecommerce-visual/SKILL.md) | 对照坑位要求检查图片尺寸、格式、字节数和透明度 | 商品真实性、组图顺序、平台现行规则 |
| [商业 PPT](skills/business-ppt-review/SKILL.md) | 读取 PPTX 文本形状的显式字号和非空白字符数 | 继承字号、图表、遮挡、商业论证 |

## 快速开始

在 macOS 终端进入项目根目录，使用 CPython 3.12。若解释器叫 `python3`，先用
`python3 --version` 核实版本再替换首行命令。请使用新的虚拟环境。
首次安装[固定版本依赖](requirements.txt)需要网络和兼容的二进制包，后续命令可离线运行。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python examples/make_demo.py build/demo
python -m designflow images build/demo/images --fit 240x240 --format webp --out build/thumbs
python -m designflow commerce examples/slot.json build/demo/images/tile.png
python -m unittest discover -s tests -v
```

预期得到 240×180 和 240×240 两张 WebP，方图的 `issues` 为空。示例还会生成一份两页的模拟提案。为防止覆盖，重复操作请换新的示例和导出目录。

退出码：**0** 表示本次自动检查未发现问题，**1** 表示有待复核项，**2** 表示参数、文件或处理错误。批处理局部失败时，成功导出的文件会保留。参阅[教程](docs/tutorial.md)了解反例、输入限制和免安装使用 Skill 的方法。

这是按规则进行的初筛，不提供美学评分或生产批准。仅处理可信文件，详见[JSON 和错误处理](docs/tutorial.md#reports)。

[参与贡献](CONTRIBUTING.md) · [更新记录](CHANGELOG.md) · [安全反馈](SECURITY.md)

[MIT](LICENSE) 只覆盖贡献者有权授权的原创部分。客户资料、第三方依赖、商标、字体、模板及其内容各自保留原有权利，见[授权范围](NOTICE.md)。
