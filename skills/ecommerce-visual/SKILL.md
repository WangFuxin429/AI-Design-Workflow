---
name: ecommerce-visual
description: Plan product listing visuals and preflight an exported hero or gallery image against a supplied slot specification. Use for 电商主图, SKU galleries and detail-page creative briefs.
---

# Plan and check a listing image

Work from the AI-Design-Workflow checkout and its Python environment. Use the requester's language.

1. Separate platform, market, slot, SKU, intended audience and buying objection. Record the supplied rule source and date. Do not treat example thresholds as platform rules. If no policy is supplied, deliver a provisional brief and list missing constraints.
2. Build a shot list with one buyer question per frame. Lead with product identity and silhouette, follow with scale or fit, then a feature demonstrated by a real detail, then box contents or exclusions. For each specify source photo, crop, focal point, allowed copy and supporting evidence. Remove unsupported offers or claims. Flag absent photos; label synthetic previews. Do not change the represented color, package count or variant.
3. Translate the actual slot spec into a private copy of `examples/slot.json`. Width and height are exact display pixels, max_bytes is inclusive, formats are decoded names, and allow_transparency covers visible transparency. Run `python -m designflow commerce SLOT.json IMAGE`. Exit 1 means revise, 2 means processing failed. If only minimum dimensions are known, inspect with `python -m designflow images IMAGE` and compare manually.
4. At the requested mobile thumbnail size, verify silhouette, variant and crop against the source. List what could not be checked. Deliver the shot list, per-file measured deviations, proposed fix and test for acceptance. A size pass says nothing about conversion rate or moderation.

Demo after fixture generation: `python -m designflow commerce examples/slot.json build/demo/images/cutout.png`. Recompose the 800×600 source on an approved opaque square canvas; avoid stretching it. Check the new file against the slot again.
