#!/usr/bin/env python3
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path


def parse_csv_rows(text: str):
    lines = [x.strip() for x in (text or '').splitlines() if x.strip()]
    if len(lines) < 2:
        return []
    headers = [h.strip() for h in lines[0].split(',')]
    rows = []
    for line in lines[1:]:
        vals = [v.strip() for v in line.split(',')]
        row = {}
        for i, h in enumerate(headers):
            v = vals[i] if i < len(vals) else ''
            if re.fullmatch(r'-?\d+', v):
                row[h] = int(v)
            elif re.fullmatch(r'-?(?:\d+\.\d+|\d*\.\d+)', v):
                row[h] = float(v)
            else:
                row[h] = v
        rows.append(row)
    return rows


def unique_values(rows, field):
    vals = []
    for row in rows:
        v = row.get(field)
        if v not in vals:
            vals.append(v)
    return vals


def chart_spec_from_preset(preset: str, title: str, data_text: str, x: str, y: str, color: str):
    rows = parse_csv_rows(data_text)
    if not rows:
        return None
    keys = list(rows[0].keys())
    def field(name, fallback_idx=0, exclude=None):
        exclude = exclude or set()
        if name:
            return name
        for i, k in enumerate(keys):
            if i >= fallback_idx and k not in exclude:
                return k
        return keys[0]
    if preset == 'benchmark-bar':
        c = field(color, 0)
        xf = field(x, 1, {c})
        yf = field(y, 2, {c, xf})
        color_vals = unique_values(rows, c)
        enc = {
            "x": {"field": xf, "type": "nominal", "axis": {"title": None, "labelAngle": 0, "labelLimit": 160}},
            "y": {"field": yf, "type": "quantitative", "axis": {"title": None}},
        }
        if len(color_vals) > 1:
            enc["color"] = {"field": c, "type": "nominal", "legend": {"orient": "bottom", "title": None}}
            enc["xOffset"] = {"field": c}
        else:
            enc["color"] = {"value": "#5b5bd6"}
        return {
            "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
            "width": 620,
            "height": 430,
            "data": {"values": rows},
            "mark": {"type": "bar", "cornerRadiusTopLeft": 8, "cornerRadiusTopRight": 8},
            "encoding": enc,
            "autosize": {"type": "fit", "contains": "padding"}
        }
    if preset == 'trend-line':
        xf = field(x, 0)
        cf = field(color, 1, {xf}) if len(keys) > 2 else ''
        yf = field(y, 1, {xf, cf})
        enc = {
            "x": {"field": xf, "type": "quantitative", "axis": {"title": xf}},
            "y": {"field": yf, "type": "quantitative", "axis": {"title": None}},
        }
        if cf:
            vals = unique_values(rows, cf)
            if len(vals) > 1:
                enc["color"] = {"field": cf, "type": "nominal", "legend": {"orient": "bottom", "title": None}}
            else:
                enc["color"] = {"value": "#5b5bd6"}
        return {
            "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
            "width": 760,
            "height": 420,
            "data": {"values": rows},
            "mark": {"type": "line", "point": True},
            "encoding": enc,
            "autosize": {"type": "fit", "contains": "padding"}
        }
    return None


def parse_outline(text: str):
    deck = {'title': 'Untitled Deck', 'theme': 'light', 'slides': []}
    blocks = [b.strip() for b in text.split('===') if b.strip()]
    for block in blocks:
        slide = {
            'bullets': [], 'left': [], 'right': [], 'steps': [], 'points': [], 'events': [],
            'notes': [], 'facts': [], 'tags': [], 'quotes': [], 'visual_lines': [], 'chart_data_lines': []
        }
        mode = None
        in_visual = False
        in_chart = False
        for raw in block.splitlines():
            stripped = raw.strip()
            if not stripped:
                continue
            if in_visual:
                if stripped == 'END_VISUAL':
                    in_visual = False
                else:
                    slide['visual_lines'].append(raw.rstrip())
                continue
            if in_chart:
                if stripped == 'END_CHART_DATA':
                    in_chart = False
                else:
                    slide['chart_data_lines'].append(raw.rstrip())
                continue
            if stripped.startswith('TITLE:') and 'type' not in slide:
                deck['title'] = stripped.split(':', 1)[1].strip()
                continue
            if stripped.startswith('THEME:'):
                deck['theme'] = stripped.split(':', 1)[1].strip()
                continue
            if stripped.startswith('SLIDE:'):
                slide['slide'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('TYPE:'):
                slide['type'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('TITLE:'):
                slide['title'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('SUBTITLE:'):
                slide['subtitle'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('NOTE:'):
                slide['note'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('TAKEAWAY:'):
                slide['takeaway'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('LEFT_TITLE:'):
                slide['left_title'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('RIGHT_TITLE:'):
                slide['right_title'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('IMG:'):
                slide['img'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('CAPTION:'):
                slide['caption'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('SOURCE_LABEL:'):
                slide['source_label'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('SOURCE:'):
                slide['source'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('IMG_FIT:'):
                slide['img_fit'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('IMG_BG:'):
                slide['img_bg'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('VISUAL:'):
                slide['visual'] = stripped.split(':', 1)[1].strip(); continue
            if stripped == 'VISUAL_DATA:':
                in_visual = True; continue
            if stripped.startswith('CHART_PRESET:'):
                slide['chart_preset'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('CHART_TITLE:'):
                slide['chart_title'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('CHART_X:'):
                slide['chart_x'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('CHART_Y:'):
                slide['chart_y'] = stripped.split(':', 1)[1].strip(); continue
            if stripped.startswith('CHART_COLOR:'):
                slide['chart_color'] = stripped.split(':', 1)[1].strip(); continue
            if stripped == 'CHART_DATA:':
                in_chart = True; continue
            if stripped == 'BODY:':
                mode = 'bullets'; continue
            if stripped == 'LEFT:':
                mode = 'left'; continue
            if stripped == 'RIGHT:':
                mode = 'right'; continue
            if stripped == 'STEPS:':
                mode = 'steps'; continue
            if stripped == 'POINTS:':
                mode = 'points'; continue
            if stripped == 'EVENTS:':
                mode = 'events'; continue
            if stripped == 'NOTES:':
                mode = 'notes'; continue
            if stripped == 'FACTS:':
                mode = 'facts'; continue
            if stripped == 'TAGS:':
                mode = 'tags'; continue
            if stripped == 'QUOTES:':
                mode = 'quotes'; continue
            if stripped.startswith('- '):
                slide.setdefault(mode or 'bullets', []).append(stripped[2:].strip())
        if slide.get('chart_preset') and slide.get('chart_data_lines'):
            slide['vega_spec'] = chart_spec_from_preset(
                slide.get('chart_preset', ''),
                slide.get('chart_title') or slide.get('title', ''),
                '\n'.join(slide.get('chart_data_lines', [])),
                slide.get('chart_x', ''),
                slide.get('chart_y', ''),
                slide.get('chart_color', ''),
            )
        if slide.get('type'):
            deck['slides'].append(enrich_slide(slide))
    return deck


def sentence_chunks(text: str):
    bits = [x.strip(' ，。；; ') for x in text.replace('：', '，').split('，') if x.strip(' ，。；; ')]
    return bits


def expand_text_lines(lines, target=4):
    out = []
    for line in lines:
        parts = sentence_chunks(line)
        if len(parts) >= 2 and len(out) < target:
            out.append(parts[0])
            if len(out) < target:
                out.append('，'.join(parts[1:]))
        else:
            out.append(line)
    return out[:max(target, len(out))]


def ensure_semantic_fill(slide: dict) -> None:
    t = slide.get('type')
    if t == 'explain':
        if len(slide['bullets']) < 4 and slide.get('takeaway'):
            chunks = sentence_chunks(slide['takeaway'])
            while len(slide['bullets']) < 4 and chunks:
                slide['bullets'].append(chunks.pop(0))
        if len(slide['points']) < 3:
            seeds = slide.get('notes') or slide.get('facts') or []
            seeds = seeds + [f'关键点：{x}' for x in slide['bullets'][:3]]
            seen = []
            for x in seeds:
                if x not in seen:
                    seen.append(x)
            slide['points'] = (slide['points'] + seen)[:4]
    elif t == 'evidence':
        if len(slide['points']) < 4:
            slide['points'] = expand_text_lines(slide['points'] or slide['bullets'], target=4)
        if len(slide['facts']) < 3:
            slide['facts'] = (slide['facts'] + ['what is measured', 'what can fail', 'why the metric matters'])[:4]
    elif t == 'synthesis':
        if len(slide['points']) < 4:
            seeds = slide['points'] or slide['bullets']
            slide['points'] = expand_text_lines(seeds, target=4)
    elif t == 'process':
        if len(slide['steps']) == 4:
            slide['notes'] = slide.get('notes', [])[:0] + ['input', 'transition', 'feedback', 'update']
    elif t == 'timeline':
        if len(slide['events']) < 5 and slide.get('takeaway'):
            extras = sentence_chunks(slide['takeaway'])
            while len(slide['events']) < 5 and extras:
                slide['events'].append(extras.pop(0))
    elif t == 'compare':
        if len(slide['left']) < 4:
            slide['left'] = expand_text_lines(slide['left'], target=4)
        if len(slide['right']) < 4:
            slide['right'] = expand_text_lines(slide['right'], target=4)


def enrich_slide(slide: dict) -> dict:
    ensure_semantic_fill(slide)
    text_bits = []
    for key in ['title', 'subtitle', 'takeaway', 'note', 'caption']:
        if slide.get(key):
            text_bits.append(slide[key])
    for key in ['bullets', 'left', 'right', 'steps', 'points', 'events', 'notes', 'facts', 'tags', 'quotes']:
        text_bits.extend(slide.get(key, []))
    total_chars = sum(len(x) for x in text_bits)
    item_count = sum(len(slide.get(k, [])) for k in ['bullets', 'left', 'right', 'steps', 'points', 'events', 'notes', 'facts', 'tags', 'quotes'])
    long_lines = sum(1 for x in text_bits if len(x) >= 24)
    slide['profile'] = {
        'total_chars': total_chars,
        'item_count': item_count,
        'long_lines': long_lines,
        'density': 'dense' if total_chars > 320 or item_count >= 10 or long_lines >= 7 else 'medium' if total_chars > 190 or item_count >= 6 else 'light'
    }
    slide['variant'] = resolve_variant(slide)
    return slide


def resolve_variant(slide: dict) -> str:
    t = slide.get('type')
    p = slide['profile']
    if t == 'cover':
        return 'hero-slab'
    if t == 'explain':
        if slide.get('img'):
            return 'image-annotated'
        if slide.get('visual'):
            return 'visual-explain'
        return 'editorial-explain' if p['density'] == 'dense' else 'split-insight'
    if t == 'compare':
        return 'contrast-columns'
    if t == 'process':
        return 'visual-process' if slide.get('visual') else 'process-river'
    if t == 'evidence':
        return 'chart-evidence' if slide.get('vega_spec') else ('image-evidence' if slide.get('img') else 'evidence-board')
    if t == 'timeline':
        return 'timeline-river'
    if t == 'synthesis':
        return 'decision-matrix'
    return 'default'


def esc(x: str) -> str:
    return html.escape(x or '')


def chips(items, cls='chip'):
    return ''.join(f"<div class='{cls}'>{esc(x)}</div>" for x in items if x)


def source_footer(slide):
    parts = []
    if slide.get('caption'):
        parts.append(f"<div class='figure-caption'>{esc(slide['caption'])}</div>")
    if slide.get('source'):
        label = esc(slide.get('source_label') or 'Source')
        parts.append(f"<div class='figure-source'><span>{label}</span><a href='{esc(slide['source'])}' target='_blank' rel='noopener noreferrer'>{esc(slide['source'])}</a></div>")
    return ''.join(parts)


def render_image(slide):
    if not slide.get('img'):
        return ''
    fit = slide.get('img_fit', 'cover')
    bg = slide.get('img_bg', '')
    cls = 'figure-card'
    if fit == 'contain':
        cls += ' fit-contain'
    if bg == 'light':
        cls += ' bg-light'
    return f"<figure class='{cls}'><div class='figure-media'><img src='{esc(slide['img'])}' alt='{esc(slide.get('title',''))}' /></div>{source_footer(slide)}</figure>"


def parse_visual_data(lines):
    items = []
    for line in lines or []:
        if '->' in line:
            a, b = [x.strip() for x in line.split('->', 1)]
            items.append((a, b))
        else:
            items.append(line.strip())
    return items


def render_visual(slide):
    kind = (slide.get('visual') or '').strip().lower()
    card_fill = 'var(--diagram-surface)'
    card_stroke = 'var(--diagram-line)'
    text_fill = 'var(--diagram-text)'
    accent = 'var(--accent)'
    accent2 = 'var(--accent2)'
    if kind == 'flow':
        pairs = [x for x in parse_visual_data(slide.get('visual_lines', [])) if isinstance(x, tuple)]
        if not pairs:
            nodes = slide.get('steps') or slide.get('points') or slide.get('bullets')[:4]
            pairs = [(nodes[i], nodes[i+1]) for i in range(len(nodes)-1)]
        ordered = []
        for a, b in pairs:
            if a not in ordered:
                ordered.append(a)
            if b not in ordered:
                ordered.append(b)
        if not ordered:
            ordered = ['input', 'policy', 'feedback', 'update']
        if slide.get('type') == 'synthesis':
            items = []
            for i, label in enumerate(ordered[:5]):
                items.append(
                    f"<div class='narrow-flow-step'><div class='narrow-flow-index'>0{i+1}</div><div class='narrow-flow-text'>{esc(label)}</div></div>"
                )
            return f"<div class='narrow-flow-card'><div class='narrow-flow-head'>使用闭环</div>{''.join(items)}{source_footer(slide)}</div>"
        w, h = 620, 320
        gap = w / max(1, len(ordered))
        nodes_svg, edge_svg, centers = [], [], []
        for i, label in enumerate(ordered):
            x = 70 + i * gap
            y = 110 if i % 2 == 0 else 180
            centers.append((x, y, label))
            nodes_svg.append(f"<g><rect x='{x-80}' y='{y-32}' rx='22' ry='22' width='160' height='64' fill='{card_fill}' stroke='{card_stroke}' /><text x='{x}' y='{y+7}' text-anchor='middle' font-size='17' fill='{text_fill}' font-weight='600'>{esc(label)}</text></g>")
        pos = {label: (x, y) for x, y, label in centers}
        for a, b in pairs:
            x1, y1 = pos[a]
            x2, y2 = pos[b]
            edge_svg.append(f"<path d='M{x1+82},{y1} C{x1+120},{y1} {x2-120},{y2} {x2-82},{y2}' fill='none' stroke='{accent}' stroke-opacity='0.72' stroke-width='4' stroke-linecap='round'/><circle cx='{x2-82}' cy='{y2}' r='5' fill='{accent2}'/>")
        return f"<svg viewBox='0 0 {w} {h}' class='native-svg'><rect x='10' y='10' width='{w-20}' height='{h-20}' rx='28' fill='var(--diagram-shell)' stroke='var(--diagram-line)'/>{''.join(edge_svg)}{''.join(nodes_svg)}</svg>"
    if kind == 'direction-tree':
        items = slide.get('points')[:4] or slide.get('bullets')[:4] or ['environment scaling', 'benchmark interface', 'async training', 'verifier quality']
        roots = [f"<g><rect x='220' y='120' width='180' height='72' rx='24' fill='var(--accent-soft)' stroke='var(--diagram-line)'/><text x='310' y='164' text-anchor='middle' font-size='22' fill='{text_fill}' font-weight='700'>2026 Agentic RL</text></g>"]
        leaves, edges = [], []
        coords = [(70,40),(430,40),(70,230),(430,230)]
        for (x,y), label in zip(coords, items[:4]):
            leaves.append(f"<g><rect x='{x}' y='{y}' width='150' height='62' rx='20' fill='{card_fill}' stroke='{card_stroke}'/><text x='{x+75}' y='{y+36}' text-anchor='middle' font-size='16' fill='{text_fill}'>{esc(label)}</text></g>")
            cx = x+75; cy = y+31
            edges.append(f"<path d='M310,156 C310,156 {(310+cx)/2},{(156+cy)/2} {cx},{cy}' fill='none' stroke='{accent}' stroke-opacity='0.6' stroke-width='3.5' />")
        return f"<svg viewBox='0 0 620 320' class='native-svg'><rect x='10' y='10' width='600' height='300' rx='28' fill='var(--diagram-shell)' stroke='var(--diagram-line)'/>{''.join(edges)}{''.join(roots)}{''.join(leaves)}</svg>"
    if kind == 'causal-chain':
        items = slide.get('points')[:4] or slide.get('bullets')[:4]
        if len(items) < 4:
            items = (items + ['verifier noise', 'wrong reward', 'bad update', 'policy drift'])[:4]
        boxes, arrows = [], []
        xs = [30, 170, 310, 450]
        fills = ['var(--warn-soft)','var(--amber-soft)','var(--blue-soft)','var(--green-soft)']
        for i, (x, label) in enumerate(zip(xs, items)):
            boxes.append(f"<g><rect x='{x}' y='110' width='130' height='90' rx='22' fill='{fills[i]}' stroke='{card_stroke}'/><text x='{x+65}' y='155' text-anchor='middle' font-size='18' fill='{text_fill}' font-weight='600'>{esc(label)}</text></g>")
            if i < len(xs)-1:
                arrows.append(f"<path d='M{x+130},155 C{x+146},155 {xs[i+1]-16},155 {xs[i+1]},155' fill='none' stroke='{accent}' stroke-opacity='0.72' stroke-width='4'/><circle cx='{xs[i+1]}' cy='155' r='5' fill='{accent2}'/>")
        return f"<svg viewBox='0 0 620 320' class='native-svg'><rect x='10' y='10' width='600' height='300' rx='28' fill='var(--diagram-shell)' stroke='var(--diagram-line)'/>{''.join(arrows)}{''.join(boxes)}</svg>"
    return ''


def render_vega_panel(slide, idx):
    spec = slide.get('vega_spec') or {}
    spec_json = json.dumps(spec, ensure_ascii=False).replace('</script>', '<\\/script>')
    return f"<div class='chart-panel'><div class='chart-kicker'>chart</div><div id='vega-{idx}' class='vega-mount'></div><script type='application/json' id='vega-spec-{idx}'>{spec_json}</script><div class='chart-error' id='vega-error-{idx}'></div></div>"


def render_cover(slide):
    side = slide.get('points') or ['2026 only', 'research directions', 'environment / training / diagnostics']
    return f"<section class='slide cover variant-hero-slab'><div class='hero-slab'><div class='hero-main'><div class='eyebrow'>2026 research scan</div><h1>{esc(slide.get('title',''))}</h1><p class='subtitle'>{esc(slide.get('subtitle',''))}</p><div class='cover-note'>{esc(slide.get('note',''))}</div></div><div class='hero-stack'>{chips(side[:4], 'hero-card')}</div></div></section>"


def render_explain(slide):
    bullets = ''.join(f"<li>{esc(x)}</li>" for x in slide.get('bullets', [])[:5])
    points = ''.join(f"<div class='insight-card'><div class='insight-kicker'>point</div><div>{esc(x)}</div></div>" for x in slide.get('points', [])[:4])
    facts = chips(slide.get('facts', [])[:4], 'micro-pill')
    figure = render_image(slide) or (f"<div class='visual-card'>{render_visual(slide)}</div>" if slide.get('visual') else '')
    if figure:
        return f"<section class='slide explain variant-visual-explain'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='visual-explain-wrap'><div class='editorial-main card'><ul>{bullets}</ul><div class='micro-pills'>{facts}</div></div><aside class='figure-side'>{figure}</aside></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"
    return f"<section class='slide explain variant-editorial-explain'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='editorial-wrap'><div class='editorial-main card'><ul>{bullets}</ul><div class='micro-pills'>{facts}</div></div><aside class='editorial-side'>{points}</aside></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_compare(slide):
    left = ''.join(f"<div class='compare-row'><span></span><div>{esc(x)}</div></div>" for x in slide.get('left', [])[:4])
    right = ''.join(f"<div class='compare-row'><span></span><div>{esc(x)}</div></div>" for x in slide.get('right', [])[:4])
    return f"<section class='slide compare variant-contrast-columns'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='contrast-columns'><div class='contrast-panel old'><div class='panel-head'>{esc(slide.get('left_title','Left'))}</div><div class='compare-list'>{left}</div></div><div class='contrast-spine'>shift</div><div class='contrast-panel new'><div class='panel-head'>{esc(slide.get('right_title','Right'))}</div><div class='compare-list'>{right}</div></div></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_process(slide):
    steps = slide.get('steps', [])[:5]
    notes = slide.get('notes', [])
    items = []
    for i, step in enumerate(steps):
        note = notes[i] if i < len(notes) else f'stage {i+1}'
        items.append(f"<div class='river-step'><div class='river-num'>{i+1}</div><div class='river-body'><div class='river-note'>{esc(note)}</div><div class='river-text'>{esc(step)}</div></div></div>")
    figure = f"<div class='visual-card'>{render_visual(slide)}</div>" if slide.get('visual') else ''
    if figure:
        return f"<section class='slide process variant-visual-process'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='visual-explain-wrap'><div class='process-river'>{''.join(items)}</div><aside class='figure-side'>{figure}</aside></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"
    return f"<section class='slide process variant-process-river'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='process-river'>{''.join(items)}</div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_evidence(slide, idx):
    if slide.get('vega_spec'):
        bullets = ''.join(f"<li>{esc(x)}</li>" for x in slide.get('bullets', [])[:4])
        footer = source_footer(slide)
        return f"<section class='slide evidence variant-chart-evidence'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='chart-evidence-wrap'><div class='chart-text-panel'><div class='takeaway-inline'>{esc(slide.get('takeaway',''))}</div><ul class='bullet-list compact'>{bullets}</ul><div class='figure-meta'>{footer}</div></div>{render_vega_panel(slide, idx)}</div></section>"
    if slide.get('img'):
        points = ''.join(f"<div class='evidence-card'><div class='evidence-top'>signal</div><div class='evidence-text'>{esc(x)}</div></div>" for x in slide.get('points', [])[:4])
        return f"<section class='slide evidence variant-image-evidence'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='image-evidence-wrap'><div class='evidence-masonry'>{points}</div><aside class='figure-side'>{render_image(slide)}</aside></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"
    rows = ''.join(f"<div class='evidence-card'><div class='evidence-top'>signal</div><div class='evidence-text'>{esc(x)}</div></div>" for x in slide.get('points', [])[:4])
    rail = ''.join(f"<div class='rail-metric'><div class='rail-k'>{esc(x)}</div></div>" for x in slide.get('facts', [])[:4])
    return f"<section class='slide evidence variant-evidence-board'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='evidence-board'><div class='evidence-masonry'>{rows}</div><aside class='evidence-rail'><div class='rail-head'>what to inspect</div>{rail}</aside></div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_timeline(slide):
    events = slide.get('events', [])[:6]
    cards = ''.join(f"<div class='timeline-node'><div class='timeline-dot'></div><div class='timeline-card'><div>{esc(x)}</div></div></div>" for x in events)
    return f"<section class='slide timeline variant-timeline-river'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='timeline-river'>{cards}</div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_synthesis(slide):
    pts = slide.get('points', [])[:4]
    blocks = []
    for i, x in enumerate(pts):
        blocks.append(f"<div class='decision-card'><div class='decision-index'>0{i+1}</div><div class='decision-text'>{esc(x)}</div></div>")
    visual = f"<div class='visual-card synthesis-visual'>{render_visual(slide)}</div>" if slide.get('visual') else ''
    return f"<section class='slide synthesis variant-decision-matrix'><header><h2>{esc(slide.get('title',''))}</h2><p>{esc(slide.get('subtitle',''))}</p></header><div class='synthesis-wrap'><div class='decision-matrix'>{''.join(blocks)}</div>{visual}</div><div class='takeaway'>{esc(slide.get('takeaway',''))}</div></section>"


def render_slide(slide, idx: int):
    t = slide.get('type')
    if t == 'evidence':
        html_out = render_evidence(slide, idx)
    else:
        fn = {'cover': render_cover, 'explain': render_explain, 'compare': render_compare, 'process': render_process, 'timeline': render_timeline, 'synthesis': render_synthesis}.get(t, render_explain)
        html_out = fn(slide)
    return html_out.replace("<section class='slide ", f"<section id='slide-{idx}' class='slide ", 1)


def render_deck(deck):
    light = deck.get('theme', 'light') == 'light'
    bg = '#f5f7fb' if light else '#0b1020'
    fg = '#0f172a' if light else '#edf2ff'
    card = '#ffffff' if light else '#121a30'
    soft = '#667085' if light else '#9fb0d0'
    line = 'rgba(120,130,160,.18)' if light else 'rgba(150,170,210,.18)'
    accent = '#5b5bd6' if light else '#7c9cff'
    accent2 = '#0ea5a4' if light else '#58d0d0'
    accent_soft = 'rgba(91,91,214,.08)' if light else 'rgba(124,156,255,.12)'
    slide_surface = 'linear-gradient(180deg,rgba(255,255,255,.76),rgba(255,255,255,.96))' if light else 'linear-gradient(180deg,rgba(16,22,40,.96),rgba(10,14,28,.98))'
    slide_shadow = '0 18px 42px rgba(20,30,60,.08)' if light else '0 22px 56px rgba(0,0,0,.42)'
    card_shadow = '0 14px 40px rgba(20,30,60,.06)' if light else '0 16px 34px rgba(0,0,0,.26)'
    visual_shadow = '0 14px 36px rgba(20,30,60,.06)' if light else '0 14px 34px rgba(0,0,0,.24)'
    panel_bg = '#ffffff' if light else '#0f172a'
    figure_bg = '#eaf1fb' if light else '#0f1728'
    figure_bg_light = '#eef4fb' if light else '#172036'
    diagram_shell = 'rgba(255,255,255,.55)' if light else 'rgba(16,22,38,.92)'
    diagram_surface = 'rgba(255,255,255,.82)' if light else 'rgba(21,30,52,.96)'
    diagram_line = 'rgba(98,183,216,.16)' if light else 'rgba(124,156,255,.26)'
    diagram_text = '#17324d' if light else '#edf2ff'
    warn_soft = '#fde7e7' if light else 'rgba(127,29,29,.36)'
    amber_soft = '#fff1d9' if light else 'rgba(120,53,15,.34)'
    blue_soft = '#e7f2ff' if light else 'rgba(30,64,175,.30)'
    green_soft = '#e8f8f1' if light else 'rgba(6,95,70,.30)'
    micro_bg = 'rgba(14,165,164,.08)' if light else 'rgba(88,208,208,.14)'
    micro_border = 'rgba(14,165,164,.16)' if light else 'rgba(88,208,208,.20)'
    micro_text = '#0f766e' if light else '#9ce7e6'
    compare_bg = 'rgba(91,91,214,.04)' if light else 'rgba(124,156,255,.10)'
    rail_bg = 'linear-gradient(180deg,rgba(91,91,214,.06),rgba(14,165,164,.05))' if light else 'linear-gradient(180deg,rgba(124,156,255,.12),rgba(88,208,208,.08))'
    slides_html = '\n'.join(render_slide(s, i) for i, s in enumerate(deck['slides']))
    profiles = [{'title': s.get('title',''), 'type': s.get('type',''), 'variant': s.get('variant',''), 'profile': s.get('profile',{}), 'has_img': bool(s.get('img')), 'has_visual': bool(s.get('visual')), 'has_chart': bool(s.get('vega_spec'))} for s in deck['slides']]
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>{esc(deck['title'])}</title><style>
:root{{--bg:{bg};--fg:{fg};--card:{card};--soft:{soft};--line:{line};--accent:{accent};--accent2:{accent2};--accent-soft:{accent_soft};--panel-bg:{panel_bg};--figure-bg:{figure_bg};--figure-bg-light:{figure_bg_light};--diagram-shell:{diagram_shell};--diagram-surface:{diagram_surface};--diagram-line:{diagram_line};--diagram-text:{diagram_text};--warn-soft:{warn_soft};--amber-soft:{amber_soft};--blue-soft:{blue_soft};--green-soft:{green_soft};}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}} .deck{{display:flex;flex-direction:column;gap:28px;padding:28px}} .slide{{position:relative;width:1600px;height:900px;background:{slide_surface};border-radius:34px;padding:48px 56px 108px;overflow:hidden;border:1px solid var(--line);box-shadow:{slide_shadow}}}
header{{display:flex;flex-direction:column;gap:12px;max-width:1320px;margin-bottom:18px}} header h2,h1{{margin:0;line-height:1.02;letter-spacing:-.035em}} header h2{{font-size:54px}} header p,.subtitle{{margin:0;font-size:25px;line-height:1.42;color:var(--soft);max-width:1240px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:28px;box-shadow:{card_shadow}}} .eyebrow{{display:inline-block;padding:8px 12px;border-radius:999px;background:var(--accent-soft);color:var(--accent);font-size:16px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:18px;font-weight:700}}
.hero-slab{{height:100%;display:grid;grid-template-columns:1.18fr .82fr;gap:30px;align-items:stretch}} .hero-main{{display:flex;flex-direction:column;justify-content:center;padding-right:12px}} .cover h1{{font-size:80px;max-width:980px}} .cover-note{{margin-top:28px;color:var(--soft);font-size:23px;max-width:980px}} .hero-stack{{display:grid;grid-template-rows:repeat(4,1fr);gap:16px;padding:24px 0}} .hero-card{{display:flex;align-items:flex-end;padding:24px;border-radius:28px;background:linear-gradient(145deg,var(--accent-soft),rgba(14,165,164,.08));border:1px solid var(--line);font-size:26px;line-height:1.3;font-weight:600;box-shadow:{card_shadow}}}
.editorial-wrap{{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(360px,.88fr);gap:24px;height:calc(100% - 188px)}} .visual-explain-wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(430px,.95fr);gap:22px;height:calc(100% - 188px)}} .editorial-main{{padding:28px 30px;display:flex;flex-direction:column;justify-content:space-between}} .editorial-main ul{{margin:0;padding-left:28px;font-size:28px;line-height:1.56}} .editorial-side{{display:grid;grid-template-rows:repeat(4,1fr);gap:14px}} .insight-card{{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:18px 18px 16px;display:flex;flex-direction:column;justify-content:flex-start;box-shadow:{card_shadow};font-size:22px;line-height:1.42}} .insight-kicker{{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:800;margin-bottom:10px}} .micro-pills{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}} .micro-pill{{padding:10px 14px;border-radius:999px;background:{micro_bg};border:1px solid {micro_border};font-size:17px;color:{micro_text}}}
.figure-side{{display:flex;align-items:stretch;min-height:0}} .figure-card,.visual-card{{background:var(--card);border:1px solid var(--line);border-radius:28px;overflow:hidden;box-shadow:{visual_shadow};display:flex;flex-direction:column;min-height:100%}} .figure-media{{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;padding:18px;background:var(--figure-bg)}} .figure-card.bg-light .figure-media{{background:var(--figure-bg-light)}} .figure-card img{{display:block;max-width:100%;height:auto;max-height:100%}} .figure-card.fit-contain img{{width:auto;height:auto;max-width:100%;max-height:100%;object-fit:contain;padding:0}} .figure-card:not(.fit-contain) .figure-media{{padding:0}} .figure-card:not(.fit-contain) img{{width:100%;height:100%;object-fit:cover;max-width:none;max-height:none}} .figure-caption{{padding:12px 16px 6px;font-size:15px;line-height:1.45;color:var(--fg)}} .figure-source{{padding:0 16px 16px;font-size:12px;line-height:1.45;color:var(--soft);word-break:break-word}} .figure-source span{{display:inline-block;margin-right:8px;font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;font-size:11px}} .figure-source a{{color:var(--soft);text-decoration:none}}
.native-svg{{width:100%;height:100%;display:block}} .contrast-columns{{display:grid;grid-template-columns:1fr 110px 1fr;gap:18px;height:calc(100% - 188px)}} .contrast-panel{{background:var(--card);border:1px solid var(--line);border-radius:28px;padding:22px 24px;display:flex;flex-direction:column;box-shadow:{card_shadow}}} .panel-head{{font-size:20px;font-weight:800;color:var(--accent);margin-bottom:14px;letter-spacing:.04em;text-transform:uppercase}} .compare-list{{display:grid;grid-template-rows:repeat(4,1fr);gap:12px;flex:1}} .compare-row{{display:grid;grid-template-columns:16px 1fr;gap:12px;align-items:start;padding:14px 10px;border-radius:18px;background:{compare_bg};font-size:24px;line-height:1.42}} .compare-row span{{width:10px;height:10px;border-radius:999px;background:var(--accent);margin-top:10px}} .contrast-spine{{display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;color:var(--accent);letter-spacing:.12em;text-transform:uppercase}}
.process-river{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;height:calc(100% - 188px)}} .river-step{{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:20px 18px;display:flex;flex-direction:column;gap:18px;box-shadow:{card_shadow}}} .river-num{{width:48px;height:48px;border-radius:999px;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:22px}} .river-note{{font-size:14px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent2);font-weight:800;margin-bottom:8px}} .river-text{{font-size:24px;line-height:1.45}}
.evidence-board{{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(300px,.6fr);gap:20px;height:calc(100% - 188px)}} .image-evidence-wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(430px,.95fr);gap:22px;height:calc(100% - 188px)}} .chart-evidence-wrap{{display:grid;grid-template-columns:minmax(430px,.88fr) minmax(0,1.12fr);gap:18px;align-items:stretch;height:calc(100% - 148px)}} .evidence-masonry{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} .evidence-card{{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:20px 20px 18px;display:flex;flex-direction:column;gap:12px;box-shadow:{card_shadow}}} .evidence-top{{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:800}} .evidence-text{{font-size:24px;line-height:1.45}} .evidence-rail{{display:grid;grid-template-rows:auto repeat(4,1fr);gap:12px}} .rail-head{{font-size:18px;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);padding:8px 4px}} .rail-metric{{background:{rail_bg};border:1px solid var(--line);border-radius:22px;padding:16px 18px;display:flex;align-items:flex-end;box-shadow:{card_shadow}}} .rail-k{{font-size:22px;line-height:1.3;font-weight:600}}
.timeline-river{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;height:calc(100% - 188px)}} .timeline-node{{display:flex;flex-direction:column;gap:14px}} .timeline-dot{{width:16px;height:16px;border-radius:999px;background:var(--accent);margin-left:10px}} .timeline-card{{flex:1;background:var(--card);border:1px solid var(--line);border-radius:24px;padding:18px 18px;box-shadow:{card_shadow};font-size:22px;line-height:1.45}}
.synthesis-wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(420px,.88fr);gap:20px;height:calc(100% - 188px)}} .decision-matrix{{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:18px;height:100%}} .decision-card{{background:var(--card);border:1px solid var(--line);border-radius:28px;padding:22px 22px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:{card_shadow}}} .decision-index{{font-size:18px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:800}} .decision-text{{font-size:27px;line-height:1.46}} .synthesis-visual{{min-height:100%}} .narrow-flow-card{{height:100%;display:flex;flex-direction:column;gap:14px;padding:22px 20px;border-radius:28px;background:var(--card);border:1px solid var(--line);box-shadow:{card_shadow}}} .narrow-flow-head{{font-size:18px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:800;margin-bottom:4px}} .narrow-flow-step{{position:relative;padding:16px 18px 16px 62px;border-radius:18px;background:{compare_bg};border:1px solid var(--line);min-height:88px;display:flex;align-items:center}} .narrow-flow-step::after{{content:'';position:absolute;left:31px;bottom:-14px;width:2px;height:14px;background:var(--accent)}} .narrow-flow-step:last-of-type::after{{display:none}} .narrow-flow-index{{position:absolute;left:16px;top:16px;font-size:13px;letter-spacing:.1em;color:var(--accent2);font-weight:800}} .narrow-flow-text{{font-size:22px;line-height:1.42;color:var(--fg)}} .narrow-flow-card .figure-caption{{padding:8px 2px 0;font-size:14px;line-height:1.5;color:var(--soft)}}
.chart-panel{{display:grid;grid-template-rows:auto 1fr auto;min-height:100%;padding:16px 18px 12px;border-radius:28px;border:1px solid var(--line);background:var(--card);box-shadow:{visual_shadow};overflow:hidden}} .chart-kicker{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:800;padding:2px 4px 10px}} .vega-mount{{width:100%;height:100%;min-height:0;display:flex;align-items:stretch;justify-content:center}} .vega-mount > div{{width:100%;height:100%}} .vega-mount svg{{width:100%;height:100%;display:block}} .vega-mount .vega-actions,.vega-mount .vega-embed summary{{display:none}} .chart-error{{margin-top:8px;color:var(--soft);font-size:13px}} .chart-text-panel{{display:flex;flex-direction:column;gap:18px;background:var(--card);border:1px solid var(--line);border-radius:28px;padding:20px 22px;box-shadow:{visual_shadow}}} .takeaway-inline{{padding:16px 18px;border-radius:18px;background:var(--accent-soft);font-size:24px;line-height:1.42;color:var(--fg);font-weight:650}} .bullet-list{{margin:4px 0 0;padding-left:1.1em;font-size:23px;line-height:1.45}} .bullet-list.compact{{font-size:22px;line-height:1.48}} .figure-meta{{margin-top:auto}}
.takeaway{{position:absolute;left:56px;right:56px;bottom:32px;padding:16px 20px;border-radius:18px;background:var(--accent-soft);font-size:22px;line-height:1.42;color:var(--fg)}}
</style><script src='https://cdn.jsdelivr.net/npm/vega@6'></script><script src='https://cdn.jsdelivr.net/npm/vega-lite@6'></script><script src='https://cdn.jsdelivr.net/npm/vega-embed@7'></script></head><body><script id='deck-profiles' type='application/json'>{html.escape(json.dumps(profiles, ensure_ascii=False))}</script><div class='deck'>{slides_html}</div><script>
function cssVar(name, fallback){{const value=getComputedStyle(document.documentElement).getPropertyValue(name).trim();return value||fallback;}}
function themedVegaSpec(spec){{const text=cssVar('--fg','#17324d');const muted=cssVar('--soft','#6f879c');const accent=cssVar('--accent','#5b5bd6');const accent2=cssVar('--accent2','#0ea5a4');const line=cssVar('--line','rgba(120,130,160,.18)');const panel=cssVar('--panel-bg','#ffffff');const merged=Object.assign({{}},spec);merged.config=Object.assign({{view:{{stroke:'transparent'}},background:panel,padding:{{left:44,right:18,top:8,bottom:34}},title:{{anchor:'start',color:text,fontSize:18,fontWeight:700,offset:10}},axis:{{domain:false,tickColor:line,gridColor:line,labelColor:muted,title:null,labelFontSize:12,titleFontSize:13}},axisX:{{grid:false,labelLimit:160,labelPadding:10}},axisY:{{grid:true,labelPadding:8}},legend:{{labelColor:muted,title:null,orient:'bottom',direction:'horizontal',offset:8,symbolType:'square'}},range:{{category:[accent,accent2,'#8c7bff','#ffb86b','#5da8ff','#82cdb6']}},mark:{{color:accent,tooltip:true}},bar:{{cornerRadiusTopLeft:8,cornerRadiusTopRight:8}},line:{{stroke:accent,strokeWidth:3,point:{{filled:true,fill:accent,size:70,stroke:panel,strokeWidth:1.5}}}},point:{{filled:true,size:90,stroke:panel,strokeWidth:1.5}},text:{{color:text}}}}, merged.config||{{}});return merged;}}
async function renderVegaCharts(){{const mounts=Array.from(document.querySelectorAll('.vega-mount'));for(const el of mounts){{const index=el.id.replace('vega-','');const specEl=document.getElementById(`vega-spec-${{index}}`);const raw=specEl?specEl.textContent:'{{}}';const errEl=document.getElementById(`vega-error-${{index}}`);try{{const spec=themedVegaSpec(JSON.parse(raw||'{{}}'));await vegaEmbed(`#${{el.id}}`, spec, {{actions:false,renderer:'svg'}});}}catch(err){{if(errEl)errEl.textContent=`Vega-Lite render fallback: ${{err&&err.message?err.message:err}}`;}}}}}}
renderVegaCharts();
</script></body></html>"""


def main():
    if len(sys.argv) not in (3, 4):
        print('Usage: freeform_slides.py input_outline.txt output.html [profiles.json]')
        raise SystemExit(1)
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    deck = parse_outline(src.read_text(encoding='utf-8'))
    out.write_text(render_deck(deck), encoding='utf-8')
    if len(sys.argv) == 4:
        Path(sys.argv[3]).write_text(json.dumps([{'title': s.get('title',''), 'type': s.get('type',''), 'variant': s.get('variant',''), 'profile': s.get('profile',{}), 'has_img': bool(s.get('img')), 'has_visual': bool(s.get('visual')), 'has_chart': bool(s.get('vega_spec'))} for s in deck['slides']], ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Wrote {out}')


if __name__ == '__main__':
    main()
