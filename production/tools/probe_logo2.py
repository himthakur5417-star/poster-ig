#!/usr/bin/env python3
import os
from PIL import Image
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
p = os.path.join(ROOT, 'logo', 'web-logo.png')
im = Image.open(p)
arr = np.asarray(im)  # RGBA
a = arr[:, :, 3]
ys, xs = np.where(a > 40)
print('size', im.size)
print('alpha bbox', xs.min(), ys.min(), xs.max(), ys.max())
print('alpha coverage px', int((a > 40).sum()))
# corner pixels of alpha to understand if it's light-on-dark or dark-on-light
# sample nonzero color at center-top
cx, cy = int(im.size[0]/2), int(im.size[1]/2)
print('center pixel', arr[cy, cx].tolist())
# fraction of dark vs light ink
ink = arr[:, :, :3][a > 40]
lum = ink.mean(axis=1)
print('ink mean lum', lum.mean().round(0), 'dark frac', (lum < 128).mean().round(2))
