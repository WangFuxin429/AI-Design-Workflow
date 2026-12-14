---
name: vi-preflight
description: Check a digital brand application against supplied VI rules for palette, typefaces, logo width and clear space. Use for 品牌视觉规范检查, not logo generation.
---

# Review one digital brand application

Use the AI-Design-Workflow checkout as the working directory with its Python environment. Reply in the requester's language.

1. Identify the approved guideline version and the exact logo variant, placement and output scale. Keep print, reversed and digital variants separate. If only a screenshot is supplied, flag provisional measurements; never recover official colors from a compressed preview.
2. Model the rules after `examples/vi-standard.json` and each placement after `examples/vi-usage.json`. Work in a private folder. Use RGB hex values from fills and styles (exclude antialiasing), exact font family names, visible mark width in output pixels and the **smallest** distance from its protected edges to adjacent content or trim. If clear space is defined as a multiple of a unit, record the unit measurement and calculation. Do not invent missing values. For unequal required margins check each edge separately outside the scalar check.
3. Run `python -m designflow vi STANDARD.json USAGE.json` per complete placement. Keys and units are strict. Exit 1 means review, 2 means invalid input; never mark missing evidence as a pass. This compares measurements, not AI/PDF artwork.
4. Return location, rule source, expected vs measured, smallest correction and retest. Check the original mark for distortion and incorrect lockup visually when supplied. Keep observations separate from mandatory corrections. Do not redraw or replace brand assets.

Example: `python -m designflow vi examples/vi-standard.json examples/vi-usage.json`. The clearance is short by 6 px; restore the approved orange after verifying the intended swatch. Recheck all four edges after moving adjacent content.
