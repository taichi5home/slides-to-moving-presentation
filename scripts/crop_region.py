#!/usr/bin/env python3
"""Crop a region from a slide render (pages/pNN.png) to reuse as a screenshot/photo inside a scene.

Usage: crop_region.py <page.png> <x0> <y0> <x1> <y1> <out.webp> [--max-width 1000]
Coordinates: fractions 0..1 (preferred, same as outline.json bbox) or pixels.
"""
import sys
from PIL import Image
args = sys.argv[1:]
mw = 1000
if '--max-width' in args:
    k = args.index('--max-width'); mw = int(args[k+1]); del args[k:k+2]
src, x0, y0, x1, y1, out = args[0], *map(float, args[1:5]), args[5]
im = Image.open(src).convert('RGB'); W, H = im.size
if max(x0, y0, x1, y1) <= 1.0:
    x0, x1, y0, y1 = x0*W, x1*W, y0*H, y1*H
im = im.crop((int(x0), int(y0), int(x1), int(y1)))
if im.width > mw:
    im = im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)
im.save(out, quality=82)
print(out, im.size)
