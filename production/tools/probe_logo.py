#!/usr/bin/env python3
"""Probe brand assets: dimensions + dominant colors (so we build on the real
logo rather than the placeholder ring)."""
import os
from PIL import Image
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
assets = {
    'web-logo': os.path.join(ROOT, 'logo', 'web-logo.png'),
    'logo-jpg': os.path.join(ROOT, 'logo', 'OS - LOGO.jpg'),
    'favicon': os.path.join(ROOT, 'logo', 'favicon.svg'),
    'founder': os.path.join(ROOT, 'founder picture', 'founder-portrait.jpeg'),
}

for name, p in assets.items():
    if not os.path.exists(p):
        print(f'{name}: MISSING {p}')
        continue
    try:
        im = Image.open(p)
        im.load()
        arr = np.asarray(im.convert('RGB')).astype(np.float32)
        h, w, _ = arr.shape
        # dominant colors: quantize to 32 buckets per axis
        q = (arr // 64).astype(int) * 64
        flat = (q[:, :, 0] << 16) | (q[:, :, 1] << 8) | q[:, :, 2]
        vals, counts = np.unique(flat, return_counts=True)
        order = np.argsort(-counts)[:6]
        top = []
        for i in order:
            v = int(vals[i])
            top.append((v >> 16 & 255, v >> 8 & 255, v & 255, int(counts[i])))
        print(f'{name}: {w}x{h} mode={im.mode} mean={arr.mean(axis=(0,1)).round(0).tolist()}')
        print(f'  top colors (r,g,b,px): {top}')
    except Exception as e:
        print(f'{name}: ERROR {e}')
