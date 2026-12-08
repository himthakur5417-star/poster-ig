#!/usr/bin/env python3
"""Numeric QA for R1 render: continuity, cuts, colour/content checks."""
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
FDIR = os.path.join(ROOT, '..', 'r1', 'frames')
NF = 432
W, H = 1080, 1920

def load(i):
    return np.asarray(Image.open(os.path.join(FDIR, f'frame_{i:04d}.png')).convert('RGB'), dtype=np.float32)

results = []
def check(name, ok, detail=''):
    results.append((name, ok, detail))
    print(('PASS' if ok else 'FAIL'), '-', name, detail)

# 1. count + dims
check('frame count', len(os.listdir(FDIR)) >= NF, f'files={len(os.listdir(FDIR))}')
im0 = load(0)
check('dimensions', im0.shape == (H, W, 3), str(im0.shape))

# 2. per-scene mean + std (blank-frame guard)
scenes = {'S1': (0, 71), 'S2': (72, 143), 'S3': (144, 227),
          'S4': (228, 287), 'S5': (288, 431)}
means = {}
for name, (a, b) in scenes.items():
    vals = []
    for i in range(a, b + 1, 6):
        vals.append(load(i).mean())
    means[name] = np.mean(vals)
    check(f'{name} mean-luma', 20 < np.mean(vals) < 250, f'mean={np.mean(vals):.1f}')

# 3. motion continuity: frame-to-frame abs diff per scene
def diff(i, j):
    return np.abs(load(i) - load(j)).mean()

# S1 should show gentle drift (marks), not frozen
d1 = diff(0, 60)
check('S1 gentle motion', 0.05 < d1 < 6.0, f'avgdiff={d1:.2f}')
# S2 should be the most active (snap) except at the hold
d2 = diff(80, 120)   # during snaps
check('S2 snap motion', d2 > 0.5, f'avgdiff={d2:.2f}')
d2hold = diff(140, 143)  # near end -> stillness
check('S2 settles still', d2hold < 3.0, f'avgdiff={d2hold:.2f}')
# S4 should be near-static (only grain)
d4 = diff(240, 280)
check('S4 static', d4 < 4.0, f'avgdiff={d4:.2f}')

# 4. hard cuts at scene boundaries
cut1 = diff(71, 72)   # S1->S2 should be continuous (same scene bit)
check('S1->S2 continuous', cut1 < 4.0, f'diff={cut1:.2f}')
cut3 = diff(227, 228)  # S3->S4 = the hard inversion cut
check('S3->S4 hard cut', cut3 > 8.0, f'diff={cut3:.2f}')
cut4 = diff(287, 288)  # S4->S5 cream returns
check('S4->S5 hard cut', cut4 > 8.0, f'diff={cut4:.2f}')

# 5. content checks
BURG = np.array([114, 47, 55])
CREAM = np.array([232, 220, 198])

def near(c, col, tol=40):
    return np.all(np.abs(c - col) <= tol, axis=-1)

# S1: centre aligner line present (vertical black strip at x=540)
f = load(20)
col = f[:, 540, :]
black_line = np.sum(np.all(col < 70, axis=-1))
check('S1 aligner line drawn', black_line > 500, f'black px in centre col={black_line}')

# S3: letters present (near-black cluster in upper-centre)
f = load(210)
region = f[200:1000, 200:880, :]
blackish = np.sum(np.all(region < 70, axis=-1))
check('S3 letters rendered', blackish > 20000, f'black px={blackish}')

# S4: dark bg + cream text visible
f = load(260)
dark_frac = np.mean(np.all(f < 45, axis=-1))
check('S4 dark bg', dark_frac > 0.7, f'dark frac={dark_frac:.2f}')
cream_frac = np.mean(near(f, CREAM, 60))
check('S4 cream text present', cream_frac > 0.005, f'cream frac={cream_frac:.4f}')

# S5: logo ring + CTA pill burgundy present
f = load(400)
ring_region = f[380:860, 380:700, :]
ring_burg = np.sum(near(ring_region, BURG, 45))
check('S5 logo ring burgundy', ring_burg > 300, f'burg px in ring={ring_burg}')
pill_region = f[1560:1670, 120:960, :]
pill_burg = np.sum(near(pill_region, BURG, 45))
check('S5 CTA pill burgundy', pill_burg > 20000, f'burg px in pill={pill_burg}')

print('\nSUMMARY:', sum(1 for _, ok, _ in results if ok), '/', len(results), 'checks passed')
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
