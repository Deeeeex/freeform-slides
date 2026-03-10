# Freeform Slides — Outline Quality Guide

## Goal

Make slide outlines concrete, presentation-ready, and structurally useful for layout generation.

## Hard rules

- Avoid vague buzzwords and empty summary lines.
- Every explanatory slide should answer a specific question.
- Prefer mechanisms, contrasts, examples, evidence, failure modes, and operating tradeoffs.
- If a slide claims impact, mention what changes, compared with what baseline, and why.
- If a slide introduces a system/process, describe the actual loop, not only the slogan.
- If a slide uses an image or schematic, the visual must be clearly tied to the current page topic; generic or weakly related visuals should be rejected.
- If a visual appears on the page, explain why this specific visual belongs here; at minimum provide a meaningful `CAPTION:`.
- Visual choice must respect layout width/height. Do not plan a wide diagram for a narrow side rail.

## Good slide intents

- define: clarify what the thing is and what it is not
- compare: expose a real contrast or mistaken assumption
- mechanism: show the working loop or causal chain
- evidence: benchmark, example, or grounded observation
- failure: where it breaks and how to guard against it
- synthesis: compressed recommendations / decision rules

## Checklist by slide type

### explain
- Has a concrete question in title or subtitle
- 3-5 bullets max
- Bullets are mechanism-level or decision-level, not generic praise
- Add 2-4 semantic side points if the page would otherwise look empty
- Add a takeaway that compresses the page into one sentence

### compare
- Left/right are genuinely different
- Each side contains specific assumptions / properties / consequences
- Takeaway states the real decision boundary

### process
- 3-6 steps
- Steps are action verbs or transitions, not category labels only
- If needed, annotate where latency / reward / safety enter the loop

### evidence
- Prefer benchmark names, concrete signals, examples, constraints
- If precise numbers are unavailable, say what is measured and why it matters
- Avoid fake precision
- If using an image, ensure the image is the actual object/example being discussed, not a decorative substitute
- Caption should explain both what the image shows and why it is relevant to this page

### timeline
- Events should mark capability shifts or methodological shifts
- Avoid year-only filler without what changed

### synthesis
- Compress into rules, operating heuristics, or team guidance
- Do not end with abstract slogans
- If adding a side visual, prefer layout-fitting support structures such as compact step cards, mini decision trees, or narrow-loop diagrams
- Do not insert a large generic flowchart into a narrow side area just because the page has spare space

## Anti-patterns

- “价值闭环 / 能力升级 / 赋能业务” style copy
- A page full of nouns with no verbs
- A compare slide where both sides are just positive adjectives
- A mechanism slide with no loop, no state transition, and no decision point
- A summary page that only restates the title
- Reusing a previous deck's visual labels or diagram skeleton on a new topic page
- Showing a visual whose topic relation must be guessed from the surrounding text
- Letting diagram text clip, overlap, or disappear because the chosen visual form does not fit the page container
