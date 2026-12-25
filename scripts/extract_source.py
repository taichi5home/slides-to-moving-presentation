#!/usr/bin/env python3
"""Extract a slide source (PDF / PPTX / PPT / KEY / ODP) into assets for storyboarding.

Usage: extract_source.py <input> <outdir> [--width 1920]

Output (outdir):
  pages/p01.png ...      full-slide renders (look at these to see the original design)
  images/p01_i1.png ...  embedded raster images >=120px (candidates for re-use as screenshots/photos/logos)
  outline.json           [{page, text, blocks:[{bbox:[x0,y0,x1,y1] in 0..1 fractions, text}], images:[{file,bbox}], notes}]
"""
import sys, os, json, subprocess, shutil, argparse, tempfile

def to_pdf(path, tmp):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.pdf':
        return path
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    return os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + '.pdf')

def pptx_notes(path):
    try:
        from pptx import Presentation
        prs = Presentation(path)
        return [(s.notes_slide.notes_text_frame.text if s.has_notes_slide else '') for s in prs.slides]
    except Exception:
        return []

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input'); ap.add_argument('outdir')
    ap.add_argument('--width', type=int, default=1920)
    a = ap.parse_args()
    import pymupdf as fitz
    os.makedirs(a.outdir + '/pages', exist_ok=True); os.makedirs(a.outdir + '/images', exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        pdf = to_pdf(a.input, tmp)
        notes = pptx_notes(a.input) if a.input.lower().endswith('.pptx') else []
        doc = fitz.open(pdf); out = []
        for i, page in enumerate(doc, 1):
            W, H = page.rect.width, page.rect.height
            pix = page.get_pixmap(matrix=fitz.Matrix(a.width / W, a.width / W))
            pix.save(f'{a.outdir}/pages/p{i:02d}.png')
            blocks = []
            for b in page.get_text('blocks'):
                txt = b[4].strip()
                if b[6] == 0 and txt:
                    blocks.append({'bbox': [round(b[0]/W,3), round(b[1]/H,3), round(b[2]/W,3), round(b[3]/H,3)], 'text': txt})
            imgs = []
            for k, im in enumerate(page.get_images(full=True), 1):
                try:
                    info = doc.extract_image(im[0])
                    if min(info['width'], info['height']) < 120: continue
                    fn = f'images/p{i:02d}_i{k}.{info["ext"]}'
                    open(f'{a.outdir}/{fn}', 'wb').write(info['image'])
                    r = page.get_image_rects(im[0])
                    bb = [round(r[0].x0/W,3), round(r[0].y0/H,3), round(r[0].x1/W,3), round(r[0].y1/H,3)] if r else None
                    imgs.append({'file': fn, 'bbox': bb, 'size': [info['width'], info['height']]})
                except Exception as e:
                    print('skip image', i, k, e)
            out.append({'page': i, 'text': page.get_text().strip(), 'blocks': blocks, 'images': imgs,
                        'notes': notes[i-1] if i-1 < len(notes) else ''})
        json.dump(out, open(a.outdir + '/outline.json', 'w'), ensure_ascii=False, indent=1)
        print(f'{len(out)} pages -> {a.outdir}')
        for o in out:
            first = (o['text'].splitlines() or [''])[0][:50]
            print(f"p{o['page']:02d} text={len(o['text']):4d}ch images={len(o['images'])} | {first}")

if __name__ == '__main__':
    main()
