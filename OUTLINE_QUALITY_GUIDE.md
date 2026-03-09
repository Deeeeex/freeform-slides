# Freeform Slides — Outline Quality Guide

## Goal

Make slide outlines concrete, presentation-ready, and structurally useful for layout generation.

## Hard rules

- Avoid vague buzzwords and empty summary lines.
- Every explanatory slide should answer a specific question.
- Prefer mechanisms, contrasts, examples, evidence, failure modes, and operating tradeoffs.
- If a slide claims impact, mention what changes, compared with what baseline, and why.
- If a slide introduces a system/process, describe the actual loop, not only the slogan.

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

### timeline
- Events should mark capability shifts or methodological shifts
- Avoid year-only filler without what changed

### synthesis
- Compress into rules, operating heuristics, or team guidance
- Do not end with abstract slogans

## Anti-patterns

- “价值闭环 / 能力升级 / 赋能业务” style copy
- A page full of nouns with no verbs
- A compare slide where both sides are just positive adjectives
- A mechanism slide with no loop, no state transition, and no decision point
- A summary page that only restates the title
