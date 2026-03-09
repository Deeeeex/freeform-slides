#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

BANNED = [
    '赋能业务增长', '打造闭环能力', '提升核心竞争力', '实现范式升级', '推动智能化转型',
    '能力升级', '价值闭环', '释放潜力', '全面提升', '系统赋能', '总结', '展望'
]


def parse_blocks(text: str):
    return [b.strip() for b in text.split('===') if b.strip()]


def get_field(block: str, prefix: str) -> str:
    for line in block.splitlines():
        if line.startswith(prefix):
            return line.split(':', 1)[1].strip()
    return ''


def get_list(block: str, section: str):
    lines = block.splitlines()
    out, mode = [], False
    for line in lines:
        if line.strip() == f'{section}:':
            mode = True
            continue
        if mode and re.match(r'^[A-Z_]+:', line.strip()):
            break
        if mode and line.strip().startswith('- '):
            out.append(line.strip()[2:].strip())
    return out


def lint_block(idx: int, block: str):
    warns = []
    title = get_field(block, 'TITLE:')
    subtitle = get_field(block, 'SUBTITLE:')
    slide_type = get_field(block, 'TYPE:')
    takeaway = get_field(block, 'TAKEAWAY:')
    all_text = ' '.join(block.splitlines())
    for bad in BANNED:
        if bad in all_text:
            warns.append(f'slide {idx}: contains banned/vague phrase: {bad}')
    if len(title) <= 2:
        warns.append(f'slide {idx}: title too short / placeholder-like: {title}')
    if slide_type == 'explain':
        bullets = get_list(block, 'BODY')
        points = get_list(block, 'POINTS')
        if not bullets:
            warns.append(f'slide {idx}: explain slide missing BODY bullets')
        if len(bullets) > 5:
            warns.append(f'slide {idx}: explain slide too many bullets ({len(bullets)})')
        if not takeaway:
            warns.append(f'slide {idx}: explain slide missing TAKEAWAY')
        if len(bullets) <= 2 and len(points) == 0:
            warns.append(f'slide {idx}: explain slide may underfill without POINTS')
    if slide_type == 'compare':
        left = get_list(block, 'LEFT')
        right = get_list(block, 'RIGHT')
        if not left or not right:
            warns.append(f'slide {idx}: compare slide missing LEFT or RIGHT bullets')
        if not takeaway:
            warns.append(f'slide {idx}: compare slide missing TAKEAWAY')
    if slide_type == 'process':
        steps = get_list(block, 'STEPS')
        if len(steps) < 3:
            warns.append(f'slide {idx}: process slide should have at least 3 steps')
    if slide_type == 'timeline':
        events = get_list(block, 'EVENTS')
        years = sum(bool(re.search(r'20\d{2}|19\d{2}', e)) for e in events)
        if events and years == 0:
            warns.append(f'slide {idx}: timeline has no explicit year markers')
    if slide_type == 'evidence':
        points = get_list(block, 'POINTS') or get_list(block, 'BODY')
        if len(points) < 2:
            warns.append(f'slide {idx}: evidence slide is too thin')
    if slide_type == 'synthesis' and not takeaway:
        warns.append(f'slide {idx}: synthesis slide missing TAKEAWAY')
    if len(subtitle) > 80:
        warns.append(f'slide {idx}: subtitle may be too long ({len(subtitle)} chars)')
    return warns


def main():
    if len(sys.argv) != 2:
        print('Usage: outline_lint.py outline.txt')
        raise SystemExit(1)
    text = Path(sys.argv[1]).read_text(encoding='utf-8')
    blocks = parse_blocks(text)
    warns = []
    for i, block in enumerate(blocks):
        if 'TYPE:' in block:
            warns.extend(lint_block(i, block))
    if warns:
        print('\n'.join(warns))
    else:
        print('OK: no obvious outline issues found')


if __name__ == '__main__':
    main()
