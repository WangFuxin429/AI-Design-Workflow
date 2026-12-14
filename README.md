# AI-Design-Workflow

[简体中文](README.zh-CN.md) · [Walkthrough](docs/tutorial.md) · [Release notes](docs/releases/v0.1.0.md)

Check images, brand measurements and presentation text before handing off
designs. Run the Python commands locally without an AI account, or use the
three skill guides to turn findings into a design review.

| Task | What the CLI measures | What still needs review |
| --- | --- | --- |
| `images` | Display pixels, format, alpha and visible transparency; export fitted copies | Color fidelity and final crop |
| [VI](skills/vi-preflight/SKILL.md) | Supplied colors, typefaces, logo width and clearance vs JSON rules | Extracting measurements and checking the artwork |
| [Commerce](skills/ecommerce-visual/SKILL.md) | Actual dimensions, encoded format, bytes and transparency vs slot | Listing strategy, SKU accuracy and live platform rules |
| [PPT](skills/business-ppt-review/SKILL.md) | Explicit text-run sizes and character counts in PPTX shapes | Inherited sizes, charts, clipping and the business case |

## Quick start

From the repository root with CPython 3.12 on macOS (zsh/bash). If your
Python 3.12 executable is named `python3`, verify `python3 --version` first
and substitute it in the venv command. Use a fresh environment. The
[pinned packages](requirements.txt) require compatible binary wheels.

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

Expect two WebP files (240×180 and 240×240) and no issues for the square
tile. Use fresh demo and output paths on repeat runs. Processing stays local;
dependency installation requires package access. The example generator creates
synthetic fixtures, including a two-slide deck, in an ignored directory.

Exit codes: **0** no automated flags, **1** review needed, **2** input or
processing error. Batch reports can include successful exports alongside errors.
See [the tutorial](docs/tutorial.md) for intentionally failing examples,
input limits and how to use the skills without installing plugins.

This is a rule-based preflight, not an aesthetic score or a production
approval. Use trusted files only. See [JSON and error handling](docs/tutorial.md#reports).

## Project

[Contributing](CONTRIBUTING.md) · [Changes](CHANGELOG.md) · [Security](SECURITY.md)

[MIT](LICENSE) applies only to original contributions the contributors are
authorized to license. External dependencies, customer assets, marks, fonts,
templates and third-party content retain their own terms. See [scope](NOTICE.md).
