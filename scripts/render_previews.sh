#!/usr/bin/env bash
set -euo pipefail
HTML_PATH="$1"
OUT_DIR="$2"
shift 2
mkdir -p "$OUT_DIR"
CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
BASE_NAME="$(basename "$HTML_PATH" .html)"
for i in "$@"; do
  PAGE_HTML="$OUT_DIR/${BASE_NAME}_slide${i}.html"
  python3 - "$HTML_PATH" "$PAGE_HTML" "$i" <<'PY'
from pathlib import Path
import re, sys
src = Path(sys.argv[1]).read_text(encoding='utf-8')
out = Path(sys.argv[2])
idx = sys.argv[3]
section = re.findall(r"(<section id='slide-%s' class='slide .*?</section>)" % re.escape(idx), src, flags=re.S)
if not section:
    raise SystemExit(f'slide {idx} not found')
style = re.search(r'<style>(.*?)</style>', src, flags=re.S)
if not style:
    raise SystemExit('style block not found')
head_scripts = re.findall(r"<script[^>]*src='[^']+'[^>]*></script>", src, flags=re.S)
json_scripts = re.findall(r"<script[^>]*type='application/json'[^>]*id='vega-spec-%s'[^>]*>.*?</script>" % re.escape(idx), src, flags=re.S)
boot_script = re.search(r"(<script>\s*function cssVar.*?</script>)", src, flags=re.S)
extra = '\n'.join(head_scripts + json_scripts + ([boot_script.group(1)] if boot_script else []))
out.write_text(f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><style>{style.group(1)}</style>{''.join(head_scripts)}</head><body><div class='deck'>{section[0]}</div>{''.join(json_scripts)}{boot_script.group(1) if boot_script else ''}</body></html>", encoding='utf-8')
PY
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1600,900 --virtual-time-budget=12000 --screenshot="$OUT_DIR/slide${i}.png" "file://$PAGE_HTML" >/dev/null 2>&1 || true
  echo "$OUT_DIR/slide${i}.png"
done
