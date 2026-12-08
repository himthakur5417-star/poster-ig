#!/usr/bin/env python3
"""Extract cover/thumbnail candidates from final frames (1:1 & 9:16 crops)."""
import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    '..', 'r1', 'film')
F = os.path.join(ROOT, 'frames')
OUT = ROOT

# (label, frame_idx, caption_band) — frame idx picks the composition
CANDIDATES = [
    ('reveal', 330),    # DISCIPLINE reveal
    ('brand', 450),     # logo lockup
    ('closing', 570),   # closing statement + pill
]

def make_cover(src, base):
    im = Image.open(src).convert('RGB')
    # 9:16 full-bleed (already 1080x1920)
    im.save(os.path.join(OUT, f'cover_{base}_916.jpg'), quality=92)
    # 1:1 center square crop
    side = min(im.size)
    x = (im.width - side) // 2
    y = (im.height - side) // 2
    sq = im.crop((x, y, x + side, y + side))
    sq.save(os.path.join(OUT, f'cover_{base}_square.jpg'), quality=92)

for label, idx in CANDIDATES:
    src = os.path.join(F, f'frame_{idx:04d}.png')
    make_cover(src, label)
    print('cover', label, 'from frame', idx)
print('done', OUT)
