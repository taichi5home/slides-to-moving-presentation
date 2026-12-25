#!/usr/bin/env python3
"""Assemble a self-contained "moving presentation" HTML from hand-written scene fragments.

Usage:
  build_presentation.py --deck deck.json --scenes scenes.html [--css scene.css] --out out.html

deck.json (all optional except title):
{
 "title": "ACMEのご紹介 — Moving Presentation", "lang": "ja",
 "caption": "MOVING PRESENTATION",              # small text under intro logo
 "logo": "sample-logo.svg",                      # intro logo (path, or a file in assets/sample-images); omit for a text-only intro
 "brand": {"--or": "#3B5BFF", "--ink": "#141B3D", "--mag": "#8B3DFF"},   # CSS variable overrides
 "intro_words": ["ACME","AI","DATA","AGENT","TEAM","CLOUD","GROWTH","WORK"],   # fly-through words (or full [text,cls,x,y,z] rows)
 "close_words": ["AI","DATA","ACME","TEAM","GROWTH"],
 "depth_words": ["ACME","AI","DATA","TEAM","GROWTH"]   # giant outlined words in far background
}

scenes.html: concatenated <section class="scene grid" data-label="..." data-dur="8000"> ... </section>
  - id / left / top / data-close / pno are filled automatically. Scenes may contain {{img:path_or_asset_name}} and {{pno}}.
  - first scene = opening, last scene gets data-close (fly-through on enter) unless one already has it.
"""
import re, os, sys, json, base64, io, argparse, html
from PIL import Image

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIRS = [SKILL + '/assets/sample-images']   # fallback folder for {{img:...}} names
# camera path: relative moves between scene centres, cycled (taken from the original deck: mostly right, sometimes down)
MOVES = [(2300,0),(2300,0),(0,1400),(2300,1400),(2300,0),(0,1400),(0,1400),(2300,1300),(2300,0),(0,1400),(2300,0),(2300,1400),(2300,0),(0,1400),(2300,1400)]
SLOTS = [('s',-120,-60,-3600),('o',-560,-260,-3000),('t',620,220,-2600),('o',-700,320,-2100),('t',560,-300,-1700),('t',-420,-40,-1250),('o',520,120,-800),('t',-180,300,-350)]

_cache = {}
def find_file(name, search):
    for d in [''] + search + ASSET_DIRS:
        p = os.path.join(d, name) if d else name
        if os.path.isfile(p): return p
    raise SystemExit(f'ERROR: image not found: {name} (looked next to scenes.html / deck.json, the current folder and assets/sample-images)')

def data_uri(name, search, max_w=1600):
    if name in _cache: return _cache[name]
    p = find_file(name, search)
    if p.lower().endswith('.svg'):
        uri = 'data:image/svg+xml;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
    else:
        im = Image.open(p)
        if im.width > max_w: im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        if im.mode not in ('RGB', 'RGBA'): im = im.convert('RGBA' if 'transparency' in im.info else 'RGB')
        im.save(buf, 'WEBP', quality=82, method=6)
        uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    _cache[name] = uri
    return uri

def words(spec, defaults):
    out = []
    for i, w in enumerate(spec or defaults):
        if isinstance(w, str):
            c, x, y, z = SLOTS[i % len(SLOTS)]; out.append([w, c, x, y, z - 150 * (i // len(SLOTS))])
        else: out.append(w)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--deck', required=True); ap.add_argument('--scenes', required=True)
    ap.add_argument('--css'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    deck = json.load(open(a.deck, encoding='utf8'))
    search = [os.path.dirname(os.path.abspath(a.scenes)), os.path.dirname(os.path.abspath(a.deck)), os.getcwd()]
    tpl = open(SKILL + '/assets/template.html', encoding='utf8').read()
    raw = open(a.scenes, encoding='utf8').read()
    secs = re.findall(r'<section\b.*?</section>', raw, re.S)
    if not secs: raise SystemExit('ERROR: no <section> scenes found')
    N = len(secs); x = y = 0; pos = []; built = []
    for i, s in enumerate(secs):
        if i:
            dx, dy = MOVES[(i - 1) % len(MOVES)]; x += dx; y += dy
        pos.append((x, y))
        m = re.match(r'<section\b([^>]*)>', s); attrs = m.group(1)
        attrs = re.sub(r'\s(id|style)="[^"]*"', '', attrs)
        if 'class="' not in attrs: attrs += ' class="scene grid"'
        elif not re.search(r'class="[^"]*\bscene\b', attrs): attrs = attrs.replace('class="', 'class="scene ', 1)
        if 'data-close' in attrs: pass
        elif i == N - 1 and 'data-close' not in raw: attrs += ' data-close'
        if 'data-label' not in attrs: attrs += f' data-label="{i+1:02d}"'
        if 'data-dur' not in attrs: attrs += ' data-dur="8000"'
        body = s[m.end():]
        pno = f'{i+1:02d} / {N:02d}'
        if '{{pno}}' in body: body = body.replace('{{pno}}', pno)
        elif 'class="pno"' not in body: body = body.replace('</section>', f'<div class="pno">{pno}</div></section>')
        built.append(f'<section{attrs} id="s{i}" style="left:{x}px;top:{y}px">{body}')
    scenes = '\n'.join(built)
    scenes = re.sub(r'\{\{img:([^}]+)\}\}', lambda m: data_uri(m.group(1).strip(), search), scenes)
    # depth words
    dw = deck.get('depth_words') or ['IDEA', 'STORY', 'MOTION', 'VISION']
    spans = ''
    for j, w in enumerate(dw):
        px, py = pos[min(N - 1, round(j * N / len(dw)))]
        spans += f'<span style="left:{int(px*.85-600)}px;top:{int(py*.85-300)}px">{html.escape(w)}</span>'
    logo = deck.get('logo')
    logo_html = f'<img src="{data_uri(logo, search)}" alt="">' if logo else f'<div style="font:900 64px var(--en);letter-spacing:.02em;opacity:1;margin-bottom:10px">{html.escape(deck.get("title","")[:24])}</div>'
    brand = deck.get('brand') or {}
    brand_css = ':root{' + ';'.join(f'{k}:{v}' for k, v in brand.items()) + '}' if brand else ''
    first_label = re.search(r'data-label="([^"]*)"', built[0]).group(1)
    intro = words(deck.get('intro_words'), ['IDEA', 'STORY', 'MOTION', 'VISION'])
    close = words(deck.get('close_words'), deck.get('intro_words') or ['IDEA', 'STORY', 'VISION'])
    rep = {'{{LANG}}': deck.get('lang', 'ja'), '{{TITLE}}': html.escape(deck['title']), '{{BRAND_CSS}}': brand_css,
           '{{SCENE_CSS}}': open(a.css, encoding='utf8').read() if a.css else '', '{{DEPTH_SPANS}}': spans,
           '{{INTRO_LOGO_HTML}}': logo_html, '{{INTRO_CAPTION}}': html.escape(deck.get('caption', 'MOVING PRESENTATION')),
           '{{N}}': f'{N:02d}', '{{FIRST_LABEL}}': html.escape(first_label),
           '__INTRO_WORDS__': json.dumps(intro, ensure_ascii=False), '__CLOSE_WORDS__': json.dumps(close, ensure_ascii=False)}
    out = tpl
    for k, v in rep.items(): out = out.replace(k, v)
    out = out.replace('{{SCENES}}', scenes)   # last: scenes may contain braces
    open(a.out, 'w', encoding='utf8').write(out)
    print(f'built {a.out}: {N} scenes, {len(out)//1024} KB')

if __name__ == '__main__':
    main()
