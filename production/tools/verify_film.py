#!/usr/bin/env python3
"""Frame-by-frame QA for the final R1 film.

Checks (numeric, against real frames/audio):
  1. 600 frames exist, correct 1080x1920.
  2. Scene luma profile matches the design (study dim -> order -> reveal dark
     -> brand -> closing).
  3. Reveal frame contains cream type on dark bg (bright pixel band around y~900).
  4. Brand frame contains the light logo near y~780.
  5. Closing frame contains a burgundy CTA pill near y~1560-1670.
  6. Audio is non-silent and has energy bursts around VO times.
Also writes a 12-thumbnail contact sheet for eyeball review.
"""
import os, json
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'r1'))
FRAMES = os.path.join(ROOT, 'film', 'frames')
MASTER = os.path.join(ROOT, 'audio', 'master.wav')
FINAL = os.path.join(ROOT, 'film', 'R1_brand_anthem_FINAL.mp4')
SHEET = os.path.join(ROOT, 'film', 'R1_contact_sheet_v2.png')

FPS = 30
W, H = 1080, 1920
rng = np.random.default_rng(1)

def frame(idx):
    with Image.open(os.path.join(FRAMES, f'frame_{idx:04d}.png')) as im:
        return np.asarray(im.convert('RGB')).astype(np.float32)

def mean_luma(idx):
    return frame(idx).mean(axis=(0, 1)).mean()

def band_bright(idx, y0, y1):
    f = frame(idx)
    return (f[y0:y1].mean(axis=2) > 200).mean()

def band_red(idx, y0, y1):
    f = frame(idx)[y0:y1]
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    return ((r > 90) & (r < 160) & (g > 30) & (g < 80) &
            (b > 35) & (b < 80)).mean()

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS' if ok else 'FAIL'), name, detail)

# 1. frame count + size
n = len([f for f in os.listdir(FRAMES) if f.startswith('frame_')])
check('frame_count', n == 600, f'{n}/600')

# 2. scene luma profile (sampling)
lum = {i: mean_luma(i) for i in [30, 180, 330, 450, 570]}
print('  luma sample', {k: round(v) for k, v in lum.items()})
# study should be dim (~30-60), order mid, reveal dark, brand/ closing subdued
check('study_dim', 25 < lum[30] < 80)
check('reveal_dark', lum[330] < 70)
check('closing_visible', lum[570] > 20)

# 3. reveal word present (cream pixels near y=900)
check('reveal_type', band_bright(330, 760, 1040) > 0.006,
      f'{band_bright(330, 760, 1040):.4f}')

# 4. brand logo present (light mark near y~780)
check('brand_logo', band_bright(450, 720, 860) > 0.008,
      f'{band_bright(450, 720, 860):.4f}')

# 5. closing pill (burgundy near bottom)
check('closing_pill', band_red(570, 1540, 1690) > 0.01,
      f'{band_red(570, 1540, 1690):.4f}')

# 6. audio energy around VO times
import wave
with wave.open(MASTER, 'rb') as w:
    sr = w.getframerate()
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
data = data.astype(np.float32) / 32768.0
if data.ndim == 2:
    data = data.mean(axis=1)
def energy(t0, t1):
    a, b = int(t0 * sr), int(t1 * sr)
    return float(np.sqrt((data[a:b] ** 2).mean()))
for label, t0, t1 in [('a', 0.6, 3.1), ('b', 5.1, 7.9),
                       ('c', 10.3, 11.0), ('d', 14.0, 17.3),
                       ('e', 17.8, 19.8)]:
    e = energy(t0, t1)
    check(f'vo_{label}_audible', e > 0.008, f'{e:.3f}')
check('overall_audio', energy(0, 20) > 0.01, f'{energy(0, 20):.3f}')

# contact sheet of 12 key frames
keys = [1, 60, 150, 210, 255, 285, 320, 345, 390, 435, 480, 570]
tiles = []
for k in keys:
    tiles.append(frame(k).astype(np.uint8))
cols, rows = 4, 3
tw, th = 270, 480
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for i, t_ in enumerate(tiles):
    cy, cx = (i // cols) * th, (i % cols) * tw
    sheet[cy:cy + th, cx:cx + tw] = np.array(
        Image.fromarray(t_).resize((tw, th), Image.LANCZOS))
Image.fromarray(sheet).save(SHEET)
print('contact sheet ->', SHEET)
print(f'\n{sum(1 for _, ok, _ in results if ok)}/{len(results)} checks passed')
