#!/usr/bin/env python3
"""Continuity check: frame-to-frame mean-diff, to confirm motion is smooth
within scenes and the only big jumps are the designed hard cuts."""
import os
import numpy as np
from PIL import Image, ImageFilter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                  '..', 'r1', 'film', 'frames')
# blur so grain averages out; only true content motion/cuts remain
prev = None
jumps = []
for i in range(600):
    with Image.open(os.path.join(D, f'frame_{i:04d}.png')) as im:
        im = im.convert('RGB').filter(ImageFilter.GaussianBlur(6))
        a = np.asarray(im).astype(np.float32)
    if prev is not None:
        d = float(np.abs(a - prev).mean())
        if d > 2.0:
            jumps.append((i, round(d, 1)))
    prev = a
# group consecutive frames into events
print('content-motion events (blurred frame diff >2.0):')
if not jumps:
    print('  none')
else:
    events = []
    start = cur = jumps[0][0]
    peak = jumps[0][1]
    for idx, d in jumps[1:]:
        if idx == cur + 1:
            cur = idx
            peak = max(peak, d)
        else:
            events.append((start, cur, peak))
            start = cur = idx
            peak = d
    events.append((start, cur, peak))
    for s, e, p in events:
        print(f'  frames {s}-{e} (t={s / 30:.1f}-{e / 30:.1f}s) peak={p}')
print('\ndesigned hard cuts at t ~ 4.6, 9.5, 13.5, 16.5')
