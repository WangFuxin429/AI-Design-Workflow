---
name: business-ppt-review
description: Audit a business PPTX for decision clarity, evidence, text density and explicit font sizes. Use for 商业PPT审查, proposal reviews or management briefings.
---

# Review a decision deck

Use the AI-Design-Workflow checkout and its Python environment. Respond in the user's language. Review trusted local copies only.

1. State the audience, decision, viewing context and supplied readability thresholds. Where thresholds are missing, label any proposed values as screening assumptions. Keep speaker slides and reading appendices separate.
2. Run `python -m designflow ppt DECK.pptx --min-pt 18 --max-chars 120` with the agreed values. This example screens non-whitespace characters and explicit run sizes in text shapes, including groups. Exit 1 means review; 2 means input error. Inherited sizes are unknown. Check tables, diagrams, charts, images, notes and masters separately.
3. Trace each recommendation to the page that supports it. Verify axes, units, period, denominator, data source and comparison baseline before repeating numbers. Label missing evidence. Check that the final ask names an owner, timing and next decision; do not invent them.
4. Inspect rendered pages at presentation size when available. Compare reading order, clipping and focal contrast. Without renders state that visual layout is unverified. A low text count alone is not approval.
5. Return a decision summary, then page, object ID if known, observation, business consequence, suggested edit and acceptance check. Prioritize unsupported conclusions over polish. Rerun after edits and inspect affected pages.

Demo after fixture generation: `python -m designflow ppt build/demo/review.pptx --min-pt 18 --max-chars 120`. On page 2 enlarge the 12 pt instruction and check that it still fits.
