---
name: freeform-slides
description: Generate slide decks as custom HTML pages without relying on a fixed template family. Use when the user wants presentation output but dislikes template-driven results, repetitive layouts, rigid page structures, or obvious reusable slide shells. Supports page-by-page HTML generation, content-aware layout selection, semantic fill, SVG schematics, external images, charts, and iterative screenshot-based refinement.
---

# Freeform Slides

Build each slide as a custom-composed HTML scene instead of filling a fixed template.

## Workflow

1. Start from topic, audience, tone, and target length.
2. Convert material into a slide plan with per-slide intent.
3. Expand thin content into semantically fuller page material instead of leaving large empty areas.
4. Generate page-specific HTML composition rather than forcing one template family.
5. Use richer content forms when useful: SVG schematic, image figure, chart.
6. Render to a single HTML deck.
7. Export screenshots for review and iterate on weak pages.

## Design rules

- Do not reuse one rigid right-rail / card-stack shell across many pages.
- Let structure follow content density and rhetorical purpose.
- Prefer asymmetry when it improves emphasis.
- Fill space semantically: notes, mini-frameworks, evidence callouts, annotations, metric rails, decision cards.
- If a page is too thin, expand it with semantic sub-points rather than decorative placeholders.
- Rewrite page HTML when a page does not fit; do not only swap a template token.
- Prefer informative visuals over decorative visuals.
- Any external image must closely match the page/topic theme; do not use weakly related or generic filler imagery.
- Any image figure must include at least a `CAPTION:` explaining what the image shows and why it is relevant.
- Visuals must obey the current layout/container. Do not draw a default large diagram first and then squeeze it into a narrow rail or side column.
- Do not reuse old-topic visual skeletons or labels across decks. Visual content must be regenerated from the current page topic.
- If a visual is present, it should answer: why this visual on this page, instead of any other generic AI/RL picture?
- If the visual cannot be made both on-topic and layout-appropriate, prefer no visual over a misleading or broken visual.

## Rich content forms

### 1. External image figure

Image usage rules:
- Only use an image when it is semantically tied to the page topic.
- Do not add images just to fill space.
- Always include at least `CAPTION:`; `SOURCE_LABEL:` and `SOURCE:` are strongly recommended for research decks.


```text
IMG: https://...
CAPTION: what the image shows
SOURCE_LABEL: paper / blog / project
SOURCE: https://...
IMG_FIT: contain
IMG_BG: light
```

### 2. Native SVG schematic

Schematic rules:
- The schematic must be specific to the current page topic; do not reuse an older topic's center label, node names, or conceptual frame.
- The schematic form must match the available layout space. Wide canvases can use horizontal flows; narrow side rails should use stacked mini-steps or compact vertical structures.
- Node text must fit the target container; shorten labels or change the visual form instead of allowing clipping.
- Every schematic should still be explainable in-page; if needed, add `CAPTION:` to state what the visual is showing and why this structure helps the page.

```text
VISUAL: flow
VISUAL_DATA:
policy -> tool call
tool call -> environment
environment -> verifier
verifier -> update
END_VISUAL
```

Supported `VISUAL` values currently include:
- `flow`
- `direction-tree`
- `causal-chain`

### 3. Chart preset

```text
CHART_PRESET: benchmark-bar
CHART_TITLE: benchmark comparison
CHART_DATA:
method,benchmark,score
A,TB,41
B,TB,37
A,ET,48
B,ET,42
END_CHART_DATA
```

Supported chart presets currently include:
- `benchmark-bar`
- `trend-line`

## Current strengths

- Supports per-slide layout resolution across cover / explain / compare / process / evidence / timeline / synthesis.
- Applies semantic fill for under-dense slides.
- Produces richer research-style light-theme pages with stronger space usage.
- Supports screenshot export for visual QA.
- Can mix text with SVG schematics, external images, and charts in the same deck.

## Files

- Generator: `scripts/freeform_slides.py`
- Outline lint: `scripts/outline_lint.py`
- Preview exporter: `scripts/render_previews.sh`

## Minimal usage

```bash
python3 skills/freeform-slides/scripts/freeform_slides.py input_outline.txt output.html
bash skills/freeform-slides/scripts/render_previews.sh output.html output_previews 0 1 2
```
