"""Exports the coloring pictures (PNG line art) and stories (JSON) for the kids app."""
import json, subprocess, os, sys
from reportlab.pdfgen import canvas
from draw import Pen
from scenes import SCENES, W, H
from stories import STORIES
out = sys.argv[1]
os.makedirs(out + '/pics', exist_ok=True)
names = ['cover'] + [s[0] for s in STORIES]
c = canvas.Canvas('/tmp/kidspics.pdf', pagesize=(W, H))
for n in names:
    c.saveState(); p = c.beginPath(); p.rect(0, 0, W, H); c.clipPath(p, stroke=0, fill=0)
    SCENES[n](Pen(c)); c.restoreState()
    c.setLineWidth(5); c.rect(2.5, 2.5, W - 5, H - 5)   # closed border so fills stay inside
    c.showPage()
c.save()
subprocess.run(['pdftoppm', '-r', '144', '-gray', '-png', '/tmp/kidspics.pdf', '/tmp/kp'], check=True)
import glob
from PIL import Image
fs = sorted(glob.glob('/tmp/kp-*.png'))
for n, f in zip(names, fs):
    im = Image.open(f).convert('L')
    im.save(f'{out}/pics/{n}.png', optimize=True)
    os.remove(f)
data = [{"key": k, "title": t, "ref": r, "text": p, "question": q} for (k, t, r, p, q) in STORIES]
json.dump(data, open(out + '/stories.json', 'w'), ensure_ascii=False, indent=1)
print(len(fs), 'pictures')
