#!/usr/bin/env python3
"""Static QA for a built moving-presentation HTML (no browser needed).
Usage: check_presentation.py out.html
Checks: unresolved {{tokens}}, JS syntax (node --check), scene ids/labels/durations, closing scene, animation classes, file size.
"""
import re, sys, subprocess, tempfile, os
p = sys.argv[1]; s = open(p, encoding='utf8').read(); bad = 0
def fail(m):
    global bad; bad += 1; print('FAIL', m)
def warn(m): print('WARN', m)
for t in set(re.findall(r'\{\{[^}]{1,40}\}\}|__[A-Z_]+__', re.sub(r'data:[^"\')]+', '', s))): fail(f'unresolved token {t}')
js = re.search(r'<script>(.*?)</script>', s, re.S).group(1)
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f: f.write(js)
r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True); os.unlink(f.name)
if r.returncode: fail('JS syntax: ' + r.stderr[:300])
secs = re.findall(r'<section class="([^"]*)" ([^>]*)>(.*?)</section>', s, re.S)
print(f'{len(secs)} scenes, {len(s)//1024} KB')
ids = re.findall(r'<section[^>]*\bid="(s\d+)"', s)
if len(ids) != len(set(ids)): fail('duplicate scene ids')
if not re.search(r'<section[^>]*data-close', s): warn('no data-close scene (no outro fly-through)')
anim = re.compile(r'\b(rise|pop|fade|fromL|fromR|wipe|wipeD|growX|zoom|draw|dn)\b')
for i, (c, a, b) in enumerate(secs):
    lab = re.search(r'data-label="([^"]*)"', a)
    if not lab or not lab.group(1).strip(): fail(f's{i}: missing data-label')
    if not anim.search(b): warn(f's{i}: no reveal-animation classes (scene will look static)')
    if len(re.sub(r'<[^>]+>', '', b)) > 700: warn(f's{i}: >700 chars of text — likely too dense, split or cut')
    for d in re.findall(r'--d:([\d.]+)s', b):
        if float(d) > 6: warn(f's{i}: reveal delay {d}s is very late')
if len(s) > 6_000_000: warn('file >6MB: shrink images (max-width / fewer screenshots)')
print('OK' if not bad else f'{bad} problem(s)')
sys.exit(1 if bad else 0)
