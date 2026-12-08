#!/usr/bin/env python3
"""
R1 - "Discipline Creates Excellence" (Brand Anthem)
Motion-graphics render engine.

Canvas   : 1080x1920 (9:16), 24 fps, 18.0s = 432 frames
Pipeline  : this script -> PNG frames -> ffmpeg encode -> MP4
Outputs   : production/r1/frames/*.png
            production/r1/contact_sheet.png  (inspection aid)

Facts guard: no results, testimonials, fees, or credentials are shown.
Logo is a clearly-marked placeholder until the real brand file is provided.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ---------------------------------------------------------------- paths / consts
ROOT = os.path.dirname(os.path.abspath(__file__))
FRAME_DIR = os.path.join(ROOT, 'frames')
os.makedirs(FRAME_DIR, exist_ok=True)

W, H = 1080, 1920
FPS = 24
DUR = 18.0
NF = int(round(DUR * FPS))          # 432
CX, CY = W / 2.0, H / 2.0

# palette
CREAM   = (232, 220, 198)           # #E8DCC6 warm cream
BURG    = (114, 47, 55)             # #722F37
BLACK   = (33, 28, 29)              # #211C1D
TAUPE   = (183, 168, 154)           # #B7A89A
LCREAM  = (250, 247, 242)           # #FAF7F2

# fonts
SERIF   = '/System/Library/Fonts/Palatino.ttc'
SERIF_B = 2
SANS    = '/System/Library/Fonts/HelveticaNeue.ttc'

# ---------------------------------------------------------------- easing
def clamp01(x):
    return max(0.0, min(1.0, x))

def ease_out_cubic(t):
    t = clamp01(t); return 1 - (1 - t) ** 3

def ease_in_out_cubic(t):
    t = clamp01(t)
    return 4*t*t*t if t < 0.5 else 1 - ((-2*t + 2)**3) / 2

def ease_out_back(t, s=1.25):
    t = clamp01(t)
    c1 = s + 1; c3 = c1 * s + s * 3
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 4

# ---------------------------------------------------------------- fit font helper
_FONT_CACHE = {}
def font(face, size, index=0):
    key = (face, int(size), index)
    if key not in _FONT_CACHE:
        try:
            _FONT_CACHE[key] = ImageFont.truetype(face, size, index=index)
        except Exception:
            _FONT_CACHE[key] = ImageFont.truetype(face, size, index=0)
    return _FONT_CACHE[key]

def measure(text, f):
    bbox = f.getbbox(text) or (0, 0, 0, 0)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def fit_font(text, max_w, face, index=0, start=220, min_=40):
    """Return largest font whose rendered width fits max_w."""
    s = start
    while s > min_:
        f = font(face, s, index)
        w, _ = measure(text, f)
        if w <= max_w:
            return f, w
        s -= 4
    f = font(face, min_, index)
    return f, measure(text, f)[0]

# ---------------------------------------------------------------- text layer helpers
def text_layer(text, f, fill, multiline_gap=0):
    """Return RGBA layer (W x H) with text drawn centred."""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if isinstance(text, list):
        lines = text
    else:
        lines = text.split('\n')
    asc = f.getmetrics()[0]
    lh = asc + f.getmetrics()[1]
    total = lh * len(lines) + multiline_gap * (len(lines) - 1)
    y = (H - total) / 2
    for ln in lines:
        w, _ = measure(ln, f)
        d.text(((W - w) / 2, y), ln, font=f, fill=fill)
        y += lh + multiline_gap
    return layer

def paste_rgba(base, layer, mask=None, offset=(0, 0)):
    """Composite `layer` onto `base`, gated by `mask` (if given), at `offset`."""
    if mask is None:
        base.alpha_composite(layer, offset)
        return base
    blank = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    masked = Image.composite(layer, blank, mask)
    base.alpha_composite(masked, offset)
    return base

# ---------------------------------------------------------------- film grain
def make_grain(seed=7):
    rng = np.random.default_rng(seed)
    g = rng.uniform(-28, 28, (H, W, 1)).astype(np.float32)
    return g

def apply_grain(rgb, grain):
    f = rgb.astype(np.float32) + grain * 0.35
    return np.clip(f, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- scatter marks
class Marks:
    """12 scattered taupe dashes that later align to the centre line."""
    def __init__(self, seed=11, n=12):
        rng = random.Random(seed)
        self.n = n
        self.base = []   # (x,y,angle,length)
        self.phase = []
        for i in range(n):
            x = CX + rng.uniform(-430, 430)
            y = 420 + rng.uniform(0, 1080)
            ang = rng.uniform(-0.5, 0.5)
            ln = rng.uniform(16, 40)
            self.base.append((x, y, ang, ln))
            self.phase.append(rng.uniform(0, math.tau))
        # snap targets: same y, x -> CX
        self.target = [(CX, y, 0.0, ln) for (_, y, _, ln) in self.base]

    def drift(self, i, t):
        """position for scene 1 (free float)."""
        x, y, ang, ln = self.base[i]
        sway = 3.0 * math.sin(math.tau * t / 4.0 + self.phase[i])
        return x + sway, y + math.sin(math.tau * t / 5.0 + self.phase[i]) * 2.0, ang, ln

def draw_dash(img, cx, cy, ang, ln, color, width=5):
    d = ImageDraw.Draw(img, 'RGBA')
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = (ln / 2) * ca, (ln / 2) * sa
    d.line([(cx - hx, cy - hy), (cx + hx, cy + hy)], fill=color, width=width)


# ---------------------------------------------------------------- pre-rendered text layers
def build_layers():
    L = {}
    # hero word serif bold fit within ~92% width
    hero_w = int(W * 0.92)
    fw, _ = fit_font('DISCIPLINE', hero_w, SERIF, SERIF_B, start=240)
    L['DISC_cream'] = text_layer('DISCIPLINE', fw, BLACK)
    L['DISC_black'] = text_layer('DISCIPLINE', fw, CREAM)

    # scene 4 sub-line
    fsub = font(SANS, 44, 0)
    L['moreneq'] = text_layer('MORE ≠ DIRECTION', fsub, TAUPE)

    # tagline
    ftag = font(SERIF, 74, SERIF_B)
    L['tagline'] = text_layer(['DISCIPLINE CREATES', 'EXCELLENCE'], ftag, BLACK, multiline_gap=18)

    # body sans for CTA
    L['cta_text'] = text_layer('Explore the method  →  officiumsupremum.in',
                                font(SANS, 40, 4), CREAM)

    # logo placeholder: thin ring + OS monogram, plus caption
    L['logo'] = build_logo_placeholder()
    return L

def build_logo_placeholder():
    """Clean placeholder logo: thin burgundy ring + serif 'OS' monogram.
    Clearly not the official mark; replaced when the real asset arrives."""
    s = 460
    layer = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ring = 8
    d.ellipse([ring, ring, s - ring, s - ring], outline=BURG + (255,), width=6)
    f = font(SERIF, 190, SERIF_B)
    txt = 'OS'
    w, _ = measure(txt, f)
    d.text(((s - w) / 2, (s - 214) / 2), txt, font=f, fill=BURG + (255,))
    return layer

# ---------------------------------------------------------------- scene 1: hook
def scene1(t, marks):
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    # aligner line draws 0.1 -> 0.7s
    y0, y1 = 240, 1680
    p = clamp01((t - 0.10) / 0.60)
    pe = ease_out_cubic(p)
    y_end = y0 + (y1 - y0) * pe
    d = ImageDraw.Draw(img, 'RGBA')
    if pe > 0.001:
        d.line([(CX, y0), (CX, y_end)], fill=BLACK + (230,), width=3)
    # drifting marks
    for i in range(marks.n):
        x, y, ang, ln = marks.drift(i, t)
        draw_dash(img, x, y, ang, ln, TAUPE + (200,))
    return img

# ---------------------------------------------------------------- scene 2: the align
def scene2(t, marks):
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    d = ImageDraw.Draw(img, 'RGBA')
    # camera push
    push = 1 + 0.07 * ease_in_out_cubic(t / 3.0)
    def P(x, y):
        return CX + (x - CX) * push, CY + (y - CY) * push
    x0, y0 = P(CX, 240); x1, y1 = P(CX, 1680)
    d.line([(x0, y0), (x1, y1)], fill=BLACK + (230,), width=3)

    t_first, interval, dur = 0.35, 0.15, 0.55
    for i in range(marks.n):
        bx, by, bang, bln = marks.drift(i, t)
        sx, sy = P(bx, by)
        tx, ty, _, tln = marks.target[i]
        tx, ty = P(tx, ty)
        tl = (t - (t_first + i * interval)) / dur
        if tl <= 0:
            draw_dash(img, sx, sy, bang, bln, TAUPE + (200,))
            continue
        if tl >= 1:
            draw_dash(img, tx, ty, 0.0, tln, BLACK + (240,))
            continue
        # in flight: cubic eased + perpendicular bow + settle bounce
        q = ease_out_cubic(tl)
        side = 1 if bx < CX else -1
        bow = side * 70.0 * math.sin(math.pi * q)
        # settle bounce near end
        if q > 0.82:
            z = (q - 0.82) / 0.18
            bounce = -26.0 * math.sin(z * math.pi * 2.2) * (1 - z)
            bow += bounce
        mx = sx + (tx - sx) * q + bow * (1 - q)
        my = sy + (ty - sy) * q
        # alpha taupe -> black
        a = int(200 + 40 * q)
        col = tuple(int(TAUPE[c] + (BLACK[c] - TAUPE[c]) * q) for c in range(3)) + (a,)
        ln = bln + (tln - bln) * q
        draw_dash(img, mx, my, 0.0, ln, col)
    return img

# ---------------------------------------------------------------- scene 3: the word
def scene3(t, L):
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    # vertical wipe bottom->top, 1.2s
    p = clamp01(t / 1.20)
    pe = ease_out_cubic(p)
    layer = L['DISC_cream']
    alpha = np.array(layer.getchannel('A'))
    Hh = H
    boundary = int(Hh * (1 - pe))
    mask = np.zeros((Hh, W), dtype=np.uint8)
    r = 3
    for y in range(boundary, Hh):
        mask[max(0, y - r):min(Hh, y + r), :] = 255
    mask_img = Image.fromarray(mask, 'L')
    paste_rgba(img, layer, mask_img)
    return img

# ---------------------------------------------------------------- scene 4: inversion
def scene4(t, L):
    img = Image.new('RGBA', (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img, 'RGBA')
    # burgundy rule left third
    x = int(W * 0.27)
    d.line([(x, 260), (x, 1660)], fill=BURG + (255,), width=5)
    img.alpha_composite(L['DISC_black'], (0, 0))
    img.alpha_composite(L['moreneq'], (0, 0))
    return img

# ---------------------------------------------------------------- scene 5: logo + CTA
def scene5(t, L):
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    # logo scale-in 100->104% over 1s
    lp = ease_out_cubic(clamp01(t / 1.0))
    scale = 1.0 + 0.04 * lp
    lg = L['logo']
    s = int(460 * scale)
    lg_r = lg.resize((s, s), Image.LANCZOS)
    lg_x, lg_y = (W - s) // 2, int(430 - (s - 460) // 2)
    img.alpha_composite(lg_r, (lg_x, lg_y))

    # tagline fade/rise
    tp = ease_out_cubic(clamp01((t - 0.6) / 0.9))
    tl = L['tagline']
    if tp > 0:
        base = np.array(tl.getchannel('A'), dtype=np.float32) * tp
        mask = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'L')
        paste_rgba(img, tl, mask, offset=(0, int(40 * (1 - tp))))

    # CTA pill wipe in
    cta_go = 1.1
    cp = ease_out_cubic(clamp01((t - cta_go) / 0.9))
    if cp > 0:
        pill_h = 108
        pill_y = 1560
        # width grows from centre
        full_w = int(W * 0.86)
        w = int(full_w * cp)
        px0 = (W - w) // 2
        pill = Image.new('RGBA', (w, pill_h), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([0, 0, w, pill_h], radius=pill_h // 2, fill=BURG + (255,))
        # cta text drawn onto pill
        tlayer = L['cta_text'].crop((0, 0, W, H))
        mask_text = np.array(tlayer.getchannel('A'), dtype=np.float32) * cp
        mtext = Image.fromarray(np.clip(mask_text, 0, 255).astype(np.uint8), 'L')
        img.alpha_composite(pill, (px0, pill_y))
        paste_rgba(img, tlayer, mtext, offset=(0, pill_y + (pill_h - H) // 2))
    return img

# ---------------------------------------------------------------- dispatch
def render_frame(t, marks, L):
    if t < 3.0:
        img = scene1(t, marks)
    elif t < 6.0:
        img = scene2(t - 3.0, marks)
    elif t < 9.5:
        img = scene3(t - 6.0, L)
    elif t < 12.0:
        img = scene4(t - 9.5, L)
    else:
        img = scene5(t - 12.0, L)
    return img.convert('RGB')
 # ---------------------------------------------------------------- inspection helpers
def analyze_frame(img):
    a = np.asarray(img, dtype=np.float32)
    return {
        'mean': float(a.mean()),
        'min': float(a.min()),
        'max': float(a.max()),
        'std': float(a.std()),
    }

# ---------------------------------------------------------------- main
def main():
    marks = Marks()
    L = build_layers()
    grain = make_grain()
    rows = []

    print(f'Rendering {NF} frames at {W}x{H} @ {FPS}fps ...')
    for i in range(NF):
        t = i / FPS
        rgb = render_frame(t, marks, L)
        # apply grain
        final = apply_grain(np.asarray(rgb), grain)
        im = Image.fromarray(final, 'RGB')
        im.save(os.path.join(FRAME_DIR, f'frame_{i:04d}.png'))
        st = analyze_frame(im)
        rows.append((i, t, st['mean'], st['min'], st['max'], st['std']))
        if i % 30 == 0:
            print(f'  frame {i}/{NF}  t={t:.2f}s  mean={st["mean"]:.1f}')

    # inspection CSV
    csv_path = os.path.join(ROOT, 'inspection.csv')
    with open(csv_path, 'w') as f:
        f.write('index,sec,mean,min,max,std\n')
        for r in rows:
            f.write(f'{r[0]},{r[1]:.3f},{r[2]:.2f},{r[3]:.1f},{r[4]:.1f},{r[5]:.2f}\n')
    print('inspection.csv written')

    # contact sheet montage (sample every 9th frame -> 48 tiles)
    import math
    step = 9
    samples = list(range(0, NF, step))
    if samples[-1] != NF - 1:
        samples.append(NF - 1)
    cols = 8
    rows_n = math.ceil(len(samples) / cols)
    cell = 135
    thumb_w, thumb_h = cell, int(cell * H / W)
    sheet = Image.new('RGB', (cols * cell, rows_n * thumb_h), (18, 16, 16))
    for idx, fi in enumerate(samples):
        im = Image.open(os.path.join(FRAME_DIR, f'frame_{fi:04d}.png')).resize((cell, thumb_h), Image.LANCZOS)
        x = (idx % cols) * cell
        y = (idx // cols) * thumb_h
        sheet.paste(im, (x, y))
    sheet_path = os.path.join(ROOT, 'contact_sheet.png')
    sheet.save(sheet_path)
    print('contact_sheet.png written')

    # a frame + cover candidate
    cover = Image.open(os.path.join(FRAME_DIR, 'frame_0431.png'))
    cover_path = os.path.join(ROOT, 'cover_candidate.jpg')
    cover.convert('RGB').save(cover_path, 'JPEG', quality=95)
    print('cover_candidate.jpg written')
    print('DONE')

if __name__ == '__main__':
    main()
