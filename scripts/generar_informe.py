"""Genera HTML desde el informe Markdown sin dependencias externas."""
from pathlib import Path
import html
import re
import sys

root = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root / 'docs/informe_fase3.md'
target = source.with_suffix('.html')
old = (root / 'docs/informe_fase3_avance.html').read_text()
style = re.search(r'<style>(.*?)</style>', old, re.S).group(1)
style += '.placeholder{border:2px dashed #9baab2;min-height:320px;padding:35px 20px;margin:20px 0;text-align:center;color:#52636d;page-break-inside:avoid;} .script{overflow-wrap:anywhere;} img{max-height:20cm;object-fit:contain;}'

def inline(value):
    value = html.escape(value)
    value = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img alt="\1" src="\2">', value)
    value = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', value)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', value)

out = []
lines = source.read_text().splitlines()
i = 0
while i < len(lines):
    line = lines[i]
    if line.startswith('```'):
        code = []
        i += 1
        while i < len(lines) and not lines[i].startswith('```'):
            code.append(lines[i])
            i += 1
        # Paragraph with explicit breaks survives LibreOffice HTML import.
        content = '<br/>'.join(html.escape(x).replace(' ', '&nbsp;') or '&nbsp;' for x in code)
        out.append('<p class="script">' + content + '</p>')
    elif line.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].startswith('|'):
            cells = [x.strip() for x in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?', x) for x in cells):
                tag = 'th' if not rows else 'td'
                rows.append('<tr>' + ''.join(f'<{tag}>{inline(x)}</{tag}>' for x in cells) + '</tr>')
            i += 1
        out.append('<table>' + ''.join(rows) + '</table>')
        continue
    elif line.startswith('#'):
        level = len(line) - len(line.lstrip('#'))
        extra = ' style="page-break-before:auto"' if line.startswith('## Fase 3') else ''
        out.append(f'<h{level}{extra}>' + inline(line[level:].strip()) + f'</h{level}>')
    elif line.startswith('<div class="placeholder">'):
        out.append(line)
    elif line.startswith('!['):
        caption = re.match(r'!\[([^\]]*)\]', line).group(1)
        out.append('<div class="figure">' + inline(line) + '<p class="caption">' + inline(caption) + '</p></div>')
    elif line.strip():
        value = '• ' + line[2:] if line.startswith('- ') else line
        out.append('<p>' + inline(value) + '</p>')
    i += 1

target.write_text('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Fase 3 — Triggers y bitácoras</title><style>' + style + '</style></head><body>' + '\n'.join(out) + '</body></html>')
for match in re.finditer(r'!\[[^\]]*\]\(([^)]+)\)', source.read_text()):
    assert (source.parent / match.group(1)).exists(), match.group(1)
print('HTML generado; todas las imágenes referenciadas existen.')
