---
name: slides-to-moving-presentation
description: Convert an uploaded proposal, sales or pitch deck (PDF, PowerPoint .pptx, or a Google Slides export) into a self-contained "Moving Presentation" HTML - a single-file dynamic slide deck with camera-fly transitions between scenes, staggered reveal animations, count-up numbers, typed prompts, drawn SVG lines, fly-through intro/outro, autoplay and keyboard/wheel/touch navigation. Use when the user asks to turn slides, a PDF, a PPT or Google Slides into 動的スライド / ムービングプレゼン / animated, cinematic or dynamic slides.
---

# Slides → Moving Presentation

Turns a static deck into one HTML file where a camera flies from scene to scene. The engine (camera travel, intro/outro, controls, autoplay) is **fixed and reused verbatim** from `assets/template.html`; the work is re-authoring each source slide as an animated 1920×1080 scene.

Reply to the user in the language they use. Keep the original deck's wording; do not invent figures, claims, or customer names.

## Requirements

- Python 3 with `Pillow` and `PyMuPDF` (`pip install pillow pymupdf`); `python-pptx` is optional (speaker notes).
- LibreOffice (`soffice`) to convert PPTX/PPT/KEY/ODP to PDF. Not needed for PDF input.
- Node.js for the JS syntax check in `check_presentation.py`.
- Optional: a headless browser (e.g. Playwright/Chromium) for screenshot checks.

## Workflow

1. **Get the source file.** Use the uploaded PDF/PPTX. For a Google Slides link, ask the user to export it as PDF or PPTX (File → Download). If you can only get the text, say that layout and images are unavailable - do not fake them.
2. **Extract.** `python3 scripts/extract_source.py <input> <workdir>/src` → `pages/pNN.png` (full renders), `images/` (embedded rasters), `outline.json` (text with bbox, notes). Look at several `pages/*.png` to understand each slide's design and message.
3. **Storyboard** (write it down before coding): per source slide → scene type (see `references/scene-recipes.md`), kicker, one-line headline, the elements that animate, duration. Merge or split slides when a slide is too dense (one idea per scene, ≤ ~60 words visible). Keep slide order; first = opening, last = Thank you / Next Step.
4. **Author** `<workdir>/scenes.html` (one `<section class="scene grid" data-label="…" data-dur="…">` per scene), `<workdir>/scene.css` (CSS keyed by `#s0 … #sN`, matching scene order) and `<workdir>/deck.json`. Start from the closest scene in `references/reference-scenes.html` + `references/reference-scene.css` (grep by `id="sN"`); copy and adapt rather than writing from scratch. Rebuild charts/diagrams/tables natively in HTML/SVG; use `scripts/crop_region.py` only for true screenshots/photos/logos, referenced as `{{img:path}}`.
5. **Build.** `python3 scripts/build_presentation.py --deck <workdir>/deck.json --scenes <workdir>/scenes.html --css <workdir>/scene.css --out <output-dir>/<name>-moving-presentation.html`
6. **Check.** `python3 scripts/check_presentation.py <out.html>` (tokens, JS syntax, scene attrs, density). Fix FAIL; consider WARN. If a headless browser is available, screenshot scenes via `#N` hash (`file.html#5` opens scene 5 without intro; `?nointro=1`, `?autoplay=1` also work) and look for overflow/overlap. If none is available, say plainly that the layout was not visually verified.
7. **Deliver.** Hand over the single HTML file. Tell the user: scene count, controls (←/→/Space, P autoplay, F fullscreen, wheel/swipe, dot menu), and which slides were merged or simplified.

To see the engine and every recipe in action, build the bundled sample (a fictional company, ACME):

```bash
python3 scripts/build_presentation.py --deck references/reference-deck.json \
  --scenes references/reference-scenes.html --css references/reference-scene.css \
  --out sample-moving-presentation.html
```

## Scene authoring rules

- Canvas is fixed 1920×1080 per scene (`position:absolute` layout in px); the engine scales to the window. Scenes are placed automatically on a 2D "world"; never set `id`/`left`/`top`/`data-close` yourself.
- Standard header on content scenes: `<div class="wm">WORD</div>` (outlined watermark), optional `<img class="corner" src="{{img:...}}">` (brand mark), `<div class="hd"><div class="kicker">…</div><h2 class="title">…</h2></div>`, and `{{pno}}` is auto-added. Opening/closing scenes omit `grid` and may use a full-bleed gradient background in scene.css.
- Reveal classes (add `style="--d:.4s"` for delay; stagger siblings by ~0.08-0.15 s, nothing later than ~3 s): `rise pop fade fromL fromR wipe wipeD growX zoom draw dn`. Count-up: `<span class="cnt" data-to="306446" data-sep="1">`; `data-fmt="cho"` for 兆 formatting; `data-plain="1"` for years. Typing: `<span class="typed" data-text="…">`. SVG line draw: `class="draw" pathLength="1"`. Looping ambience: `pulse`, `floaty`, `spin`, `flow` keyframes.
- Icons: reuse `<svg class="ic"><use href="#i-spark"/></svg>` symbols already defined in the template (user, spark, wand, mail, phone, cal, video, memo, chat, web, meet, db, shield, badge, idc, book, sync, chip, play, bolt, star, heart, trend, arrow, diamond, csv, kbd, hands, robot, grow, list, person).
- `data-dur` (ms the autoplay stays on a scene) 6500-11000; scale with content density. `data-label` is shown in the pill and dot tooltips: short (≤ 12 chars).
- Visual language: colours come from CSS variables (`--or` accent, `--ink` dark text/panels, `--mag` second accent, `--teal`, `--cream`, `--sage`). The defaults are a neutral blue/violet palette; set `deck.json` → `brand` from the source deck's theme colours. Some reference scenes also use fixed tints of the defaults (e.g. `#C9D4FF`); adjust those in scene.css when you change the palette.
- Images are optional. Without a logo, the intro shows the deck title as text, and scenes can drop the `.corner` image. The reference scenes use CSS placeholders (`.av` avatar, `.lgt` label chip, `.mock` chat screen, `.mockdoc` chart card) where a real deck would have photos, logos or screenshots; replace them with `<img src="{{img:...}}">` when the source has real images.
- Emphasise the one number/claim per scene (big `.n`, accent colour, badge/pop). Convert bullet lists into cards/rows/flows; comparisons into before/after scenes; processes into chevrons; org/architecture into layered boxes.
- Keep text on one line where the reference does (`white-space:nowrap`) only if width is verified; Japanese text is ~1em per char - budget widths accordingly.
- Embedded raster images are re-encoded to WebP ≤1600px by the build; keep total file < ~3 MB.

## Deck config (`deck.json`)

`title`, `lang`, `caption` (under intro logo), `logo` (intro logo image; omit for text intro), `brand` (CSS var overrides), `intro_words` / `close_words` (strings for the 3D fly-through; 5-8 short keywords from the deck), `depth_words` (giant background words). See `references/reference-deck.json`.

`{{img:name}}` is looked up next to scenes.html, next to deck.json, in the current folder, then in `assets/sample-images/`.

## Files

- `references/scene-recipes.md` - which reference scene (s0-s15) to copy for which kind of slide. Read in step 3.
- `references/reference-scenes.html` / `reference-scene.css` / `reference-deck.json` - a complete 16-scene sample deck for a fictional company. All names and figures in it are made up. Large; grep by scene id instead of reading whole.
- `assets/template.html` - engine + shared CSS + controls (do not edit per deck; change the engine only when the user asks for a new behaviour).
- `assets/sample-images/` - fictional sample logos (`sample-logo.svg`, `sample-logo-white.svg`, `sample-mark.svg`) used by the sample deck.
- `scripts/extract_source.py`, `build_presentation.py`, `check_presentation.py`, `crop_region.py` - see each file's docstring.
