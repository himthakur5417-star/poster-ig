#!/usr/bin/env python3
"""
R1 - Concept keyframe renderer.

Produces 3 distinctly-different visual directions, each with 4 representative
keyframes (1080x1920 stills) covering the full arc:
    [1] HOOK/CONTEXT  [2] TRANSITION/ORGANIZING
    [3] MAIN REVEAL   [4] BRAND + CTA

Directions
  A  The Study / Monastic Desk   (cinematic still-life, chiaroscuro)
  B  Monumental Architecture     (architectural columns, carved word)
  C  The Line / The Path         (kinetic parallax, settling chaos)

Palette, philosophy, and safety guardrails are the same across all three.
No claims, results, testimonials, fees, or credentials are shown.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------------------------------------------------------------- paths
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT   = os.path.join(ROOT, 'keyframes')
os.makedirs(OUT, exist_ok=True)
MANIFEST = os.path.join(ROOT, 'keyframes_manifest.txt')

W, H = 1080, 1920
CX, CY = W / 2.0, H / 2.0

# palette
CREAM  = (232, 220, 198)
BURG   = (114, 47, 55)
BLACK  = (33, 28, 29)
TAUPE  = (183, 168, 154)
LCREAM = (250, 247, 242)

# fonts
SERIF = '/System/Library/Fonts/Palatino.ttc'
SERIF_B = 2
SANS  = '/System/Library/Fonts/HelveticaNeue.ttc'

def font(face, size, index=0):
    try:
        return ImageFont.truetype(face, size, index=index)
    except Exception:
        return ImageFont.truetype(face, size, index=0)

def measure(text, f):
    b = f.getbbox(text) or (0, 0, 0, 0)
    return b[2] - b[0], b[3] - b[1]

def new_rgb(fill=(0, 0, 0)):
    return Image.new('RGB', (W, H), fill)

def new_rgba():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))

# ---------------------------------------------------------------- gradients / light
def grad_v(fill_top, fill_bottom, alpha=255):
    """Vertical gradient layer (RGBA)."""
    g = np.zeros((H, W, 4), np.float32)
    top = np.array(fill_top if len(fill_top) == 4 else fill_top + (alpha,), np.float32)
    bot = np.array(fill_bottom if len(fill_bottom) == 4 else fill_bottom + (alpha,), np.float32)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    g[...] = top[None, None, :] * (1 - t) + bot[None, None, :] * t
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA')

def radial_glow(cx, cy, rx, ry, color, a_max=200, soft=1.0):
    """Radial soft glow. color specified as rgb tuple."""
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    steps = 120
    for i in range(steps, 0, -1):
        t = i / steps
        r = t
        a = int(a_max * (1 - t) ** (2.2 * soft))
        if a <= 0:
            continue
        rr = (int(cx - rx * r), int(cy - ry * r),
              int(cx + rx * r), int(cy + ry * r))
        d.ellipse(rr, fill=color + (a,))
    return layer

def light_shaft(pts, color, a0, blur=60):
    """Fill a polygon with a soft alpha gradient (fades along its length)."""
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    n = len(pts) - 1
    for i in range(n):
        p0, p1 = pts[i], pts[i + 1]
        t = i / max(n - 1, 1)
        a = int(a0 * (1 - t))
        d.line([p0, p1], fill=color + (a,), width=28)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return layer

# ---------------------------------------------------------------- finishing
def add_grain(img, amount=10, seed=3):
    arr = np.asarray(img, np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (H, W, 3)).astype(np.float32)
    out = np.clip(arr + n, 0, 255)
    return Image.fromarray(out.astype(np.uint8))

def add_vignette(img, strength=120, radius=1.15):
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    d.ellipse([-W * 0.25, -H * 0.2, W * 1.25, H * 1.2],
               fill=(0, 0, 0, 0))
    steps = 90
    for i in range(steps):
        t = (i + 1) / steps
        a = int(strength * t ** 2.2)
        shrink = t * radius
        x0 = -W * 0.25 * shrink; y0 = -H * 0.2 * shrink
        x1 = W * 1.25 * (2 - shrink); y1 = H * 1.2 * (2 - shrink)
        d.ellipse([x0, y0, x1, y1], outline=(0, 0, 0, a), width=6)
    img = img.convert('RGBA')
    img.alpha_composite(layer)
    return img.convert('RGB')

def composite(base, layer, ox=0, oy=0):
    """base: RGB, layer: RGBA"""
    b = base.convert('RGBA')
    b.alpha_composite(layer, (int(ox), int(oy)))
    return b.convert('RGB')

def place(base, layer, ox=0, oy=0):
    return composite(base, layer, ox, oy)

# ---------------------------------------------------------------- text
TRACKING = 0.06

def draw_tracked(d, xy, text, f, fill, tracking=0.0, anchor_center=False):
    """Draw text with letter tracking. If anchor_center, xy is the center."""
    x, y = xy
    total = 0.0
    widths = []
    for ch in text:
        w, _ = measure(ch, f)
        widths.append(w)
        total += w
    if tracking:
        total += tracking * f.size * (len(text) - 1)
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += w + tracking * f.size

def tracked_layer(text, f, fill, tracking=0.0, multiline_gap=0):
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    lines = text.split('\n') if isinstance(text, str) else text
    asc, desc = f.getmetrics()
    lh = asc + desc
    total = lh * len(lines) + multiline_gap * (len(lines) - 1)
    y = (H - total) / 2
    for ln in lines:
        w, _ = measure(ln, f)
        if tracking:
            w = w + tracking * f.size * (len(ln) - 1)
        draw_tracked(d, ((W - w) / 2, y), ln, f, fill, tracking)
        y += lh + multiline_gap
    return layer

def soft_shadow(text_layer, blur=14, dx=0, dy=6, alpha=140):
    """Return a shadow layer derived from text alpha, offset + blurred."""
    a = text_layer.split()[3]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (0, 0), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = new_rgba()
    out.alpha_composite(sh, (int(dx), int(dy)))
    return out

# ================================================================
# DIRECTION A — The Study / Monastic Desk
# Cinematic still-life. Warm chiaroscuro lamp-light, layered depth,
# scattered papers that quietly organise themselves.
# ================================================================
def paper(d, cx, cy, w, h, ang, fill, edge=None):
    """Draw a paper sheet (rounded quad) rotated by ang degrees."""
    import math as m
    a = m.radians(ang)
    ca, sa = m.cos(a), m.sin(a)
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2),
           (w / 2, h / 2), (-w / 2, h / 2)]
    rp = []
    for (px, py) in pts:
        rx = px * ca - py * sa
        ry = px * sa + py * ca
        rp.append((cx + rx, cy + ry))
    # bottom shadow offset
    d.polygon([(x + 4, y + 6) for (x, y) in rp], fill=(0, 0, 0, 40))
    d.polygon(rp, fill=fill)
    if edge:
        d.line(rp + [rp[0]], fill=edge, width=2)

def draw_desk(d, pool_cx, pool_cy, pool_rx, pool_ry):
    """Warm light pool on a desk, with a dark pen."""
    # pool glow
    for t, a in ((1.0, 40), (0.72, 60), (0.45, 80), (0.22, 100)):
        rx = pool_rx * t; ry = pool_ry * t
        d.ellipse([pool_cx - rx, pool_cy - ry, pool_cx + rx, pool_cy + ry],
                  fill=(226, 178, 120, a))
    # pen
    d.line([pool_cx - 150, pool_cy + 180, pool_cx + 130, pool_cy - 120],
           fill=(15, 12, 12, 220), width=9)
    d.ellipse([pool_cx + 118, pool_cy - 138, pool_cx + 142, pool_cy - 112],
              fill=(15, 12, 12, 220))

def sceneA_1():
    """HOOK — a personal, unlit study in the evening. Scattered chaos."""
    img = new_rgb()
    # wall + warm gradient
    wall = grad_v((34, 29, 28), (18, 15, 15))
    img = composite(img, wall)
    # desk band (bottom third)
    desk = grad_v((58, 48, 42), (30, 25, 23))
    d0 = ImageDraw.Draw(desk)
    # shadowed mid-ground, faint stack
    for (wx, wy, ww, wh) in ((90, 1280, 150, 34), (150, 1300, 120, 30),
                              (820, 1300, 170, 32)):
        d0.rounded_rectangle([wx, wy, wx + ww, wy + wh], 6,
                             fill=(40, 34, 31, 255))
    img = composite(img, desk, 0, 980)
    d = ImageDraw.Draw(img)
    # scattered papers
    paper(d, 360, 1420, 190, 250, 14, (205, 194, 178, 255), (150, 140, 128))
    paper(d, 560, 1500, 200, 260, -18, (214, 204, 188, 255), (150, 140, 128))
    paper(d, 720, 1420, 170, 230, 6, (196, 185, 168, 255), (150, 140, 128))
    paper(d, 470, 1560, 180, 240, -6, (210, 199, 182, 255), (150, 140, 128))
    paper(d, 260, 1520, 160, 220, 22, (200, 189, 172, 255), (150, 140, 128))
    # a stack of books
    for i, (bx, by, bw, bh, col) in enumerate([
            (760, 1330, 210, 46, (92, 46, 48)),
            (770, 1372, 200, 42, (40, 34, 31)),
            (755, 1410, 220, 48, (150, 130, 118))]):
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 5, fill=col)
    # soft lamp glow from upper left
    glow = radial_glow(200, 760, 520, 760, (226, 190, 130), 70, 1.2)
    img = composite(img, glow)
    # a faint shaft of window light high-left
    shaft = light_shaft([(120, 120), (430, 260), (340, 760), (60, 620)],
                        (226, 200, 160), 26, 90)
    img = composite(img, shaft)
    img = add_vignette(img, 150)
    img = add_grain(img, 9)
    return img

def sceneA_2():
    """TRANSITION — the desk begins to resolve: papers align into a clean row."""
    img = sceneA_1()
    # overlay an organising, more orderly mid-row of aligned papers
    d = ImageDraw.Draw(img)
    # an alignment line hint
    d.line([120, 1470, 960, 1470], fill=(232, 220, 198, 60), width=3)
    for i in range(5):
        x = 190 + i * 150
        paper(d, x, 1470, 120, 150, 0, (216, 206, 190, 255),
              (160, 150, 138))
    # the messy ones fade out (covered by a dark veil)
    veil = grad_v((0, 0, 0, 0), (0, 0, 0, 90))
    img = composite(img, veil, 0, 1180)
    return img

def sceneA_3():
    """MAIN REVEAL — the word carved into the quiet of the room."""
    img = sceneA_2()
    d = ImageDraw.Draw(img)
    # dim slightly for type emphasis
    dim = new_rgba()
    ImageDraw.Draw(dim).rectangle([0, 0, W, H], fill=(0, 0, 0, 110))
    img = composite(img, dim)
    f = font(SERIF, 150, SERIF_B)
    w, _ = measure('DISCIPLINE', f)
    f = font(SERIF, int(140 * 1000 / w), SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    # warm glow behind the word
    glow = radial_glow(CX, 900, w * 0.62, hgt * 2.6, (230, 200, 160), 60, 1.4)
    img = composite(img, glow)
    tl = tracked_layer('DISCIPLINE', f, (240, 230, 214), tracking=0.02)
    img = composite(img, soft_shadow(tl, 22, 0, 10, 160))
    img = composite(img, tl)
    d = ImageDraw.Draw(img)
    # underline rule + small sans sub
    d.rectangle([CX - w * 0.36, 1180, CX + w * 0.36, 1184],
                fill=(114, 47, 55, 255))
    fs = font(SANS, 34)
    st = tracked_layer('THE ROOM WHERE ORDER BEGINS', fs,
                       (170, 158, 145), tracking=0.14)
    img = composite(img, st, 0, 1230)
    img = add_vignette(img, 110)
    img = add_grain(img, 9)
    return img

def sceneA_4():
    """BRAND + CTA — calm, premium lockup on the study's quiet."""
    img = sceneA_1()
    d = ImageDraw.Draw(img)
    # deepen + clear centre
    dim = new_rgba()
    ImageDraw.Draw(dim).rectangle([0, 0, W, H], fill=(0, 0, 0, 120))
    img = composite(img, dim)
    # brand wordmark placeholder (monogram ring)
    ring = radial_glow(CX, 780, 230, 230, (226, 200, 160), 50, 1.6)
    img = composite(img, ring)
    d.ellipse([CX - 150, 630, CX + 150, 930], outline=(232, 220, 198, 230),
              width=4)
    fm = font(SERIF, 120, SERIF_B)
    d.text((CX, 780), 'OS', font=fm, fill=(232, 220, 198, 255),
           anchor='mm')
    # name + tagline
    fn = font(SERIF, 64, SERIF_B)
    nl = tracked_layer('Officium Supremum', fn, (238, 228, 212), tracking=0.04)
    img = composite(img, nl, 0, 980)
    ft = font(SANS, 36)
    tl0 = tracked_layer('DISCIPLINE CREATES EXCELLENCE', ft,
                        (180, 168, 154), tracking=0.2)
    img = composite(img, tl0, 0, 1100)
    # CTA pill
    d.rounded_rectangle([CX - 330, 1460, CX + 330, 1570], 44,
                        fill=BURG + (255,))
    fc = font(SANS, 40)
    d.text((CX, 1515), 'Explore the method', font=fc,
           fill=(240, 231, 216, 255), anchor='mm')
    fu = font(SANS, 30)
    d.text((CX, 1640), 'officiumsupremum.in', font=fu,
           fill=(200, 190, 176, 255), anchor='mm')
    img = add_vignette(img, 120)
    img = add_grain(img, 9)
    return img

# ================================================================
# DIRECTION B — Monumental Architecture
# Low-angle, heroic columns. Discipline as the load-bearing structure.
# Raking light, carved-word reveal, bronze/cream/black.
# ================================================================
def column_face(d, x0, y0, x1, y1, base_col, light_dir=1):
    """A single column with a subtle cylindrical shading."""
    n = 28
    for i in range(n):
        t0 = i / n; t1 = (i + 1) / n
        # lateral shading: bright near the light side
        shade = 0.82 + 0.36 * (t0 if light_dir > 0 else (1 - t0))
        col = tuple(int(c * shade) for c in base_col)
        xa = x0 + (x1 - x0) * t0
        xb = x0 + (x1 - x0) * t1
        d.polygon([(xa, y0), (xb, y0), (xb, y1), (xa, y1)], fill=col)
    # capital + base
    d.rectangle([x0 - 18, y0 - 26, x1 + 18, y0], fill=(28, 24, 22))
    d.rectangle([x0 - 18, y1, x1 + 18, y1 + 24], fill=(28, 24, 22))

def sceneB_1():
    """HOOK — a dark colonnade, low angle, light falling between columns."""
    img = new_rgb((12, 11, 11))
    # background gradient deep
    bg = grad_v((26, 23, 22), (10, 9, 9))
    img = composite(img, bg)
    d = ImageDraw.Draw(img)
    # floor
    floor = grad_v((18, 16, 15), (8, 7, 7))
    img = composite(img, floor, 0, 1560)
    d = ImageDraw.Draw(img)
    # columns: nearer = wider + lower
    cols = [(110, 140, 150, 1700), (360, 160, 360, 1690),
            (610, 140, 610, 1700), (860, 160, 860, 1690)]
    for i, (x0, y0, x1, y1) in enumerate(cols):
        col = (78, 70, 63) if i % 2 else (58, 52, 48)
        column_face(d, x0, y0, x1, y1, col, light_dir=(-1) ** i)
    # raking light shaft sweeping across (key visual)
    shaft = light_shaft([(-80, 500), (400, 300), (330, 1450), (-80, 1600)],
                        (226, 200, 160), 30, 110)
    img = composite(img, shaft)
    # dust motes
    rng = random.Random(11)
    for _ in range(140):
        x = rng.uniform(0, W); y = rng.uniform(200, 1700)
        r = rng.uniform(1, 3.6)
        a = rng.uniform(10, 55)
        ImageDraw.Draw(img).ellipse(
            [x - r, y - r, x + r, y + r], fill=(226, 210, 180, int(a)))
    img = add_vignette(img, 150)
    img = add_grain(img, 9)
    return img

def sceneB_2():
    """TRANSITION — a single clear beam resolves the chaos into a path."""
    img = sceneB_1()
    d = ImageDraw.Draw(img)
    # a strong central beam and an alignment line on the floor
    beam = light_shaft([(400, 160), (680, 160), (760, 1500), (320, 1500)],
                       (240, 214, 178), 40, 80)
    img = composite(img, beam)
    d = ImageDraw.Draw(img)
    d.line([540, 1560, 540, 1700], fill=(240, 220, 190, 200), width=4)
    d.ellipse([515, 1565, 565, 1615], outline=(240, 220, 190, 200), width=5)
    return img

def sceneB_3():
    """MAIN REVEAL — DISCIPLINE carved across the architecture."""
    img = sceneB_2()
    d = ImageDraw.Draw(img)
    f = font(SERIF, 152, SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    f = font(SERIF, int(150 * 1000 / w), SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    # carved effect: shadow layer offset, then light layer offset opposite
    tl = tracked_layer('DISCIPLINE', f, (240, 229, 211), tracking=0.035)
    img = composite(img, soft_shadow(tl, 16, 5, 7, 200))
    # highlight offset up-left for carved look
    hi = tracked_layer('DISCIPLINE', f, (255, 245, 228), tracking=0.035)
    img = composite(img, hi, 0, -4)
    img = composite(img, tl)
    d = ImageDraw.Draw(img)
    # small bravura sub under the word
    fs = font(SANS, 32)
    st = tracked_layer('BUILT TO HOLD', fs, (196, 184, 170), tracking=0.28)
    img = composite(img, st, 0, 1240)
    # floor light pool under the reveal
    glow = radial_glow(CX, 1580, 480, 120, (226, 200, 160), 60, 1.3)
    img = composite(img, glow)
    img = add_vignette(img, 130)
    img = add_grain(img, 9)
    return img

def sceneB_4():
    """BRAND + CTA — the brand stands on the architecture."""
    img = sceneB_1()
    d = ImageDraw.Draw(img)
    dim = new_rgba()
    ImageDraw.Draw(dim).rectangle([0, 0, W, H], fill=(0, 0, 0, 130))
    img = composite(img, dim)
    # monogram ring
    ring = radial_glow(CX, 750, 210, 210, (226, 200, 160), 50, 1.6)
    img = composite(img, ring)
    d.ellipse([CX - 140, 610, CX + 140, 890], outline=(232, 220, 198, 230),
              width=4)
    fm = font(SERIF, 110, SERIF_B)
    d.text((CX, 750), 'OS', font=fm, fill=(232, 220, 198, 255), anchor='mm')
    fn = font(SERIF, 62, SERIF_B)
    nl = tracked_layer('Officium Supremum', fn, (238, 228, 212), tracking=0.04)
    img = composite(img, nl, 0, 940)
    ft = font(SANS, 34)
    tl0 = tracked_layer('DISCIPLINE CREATES EXCELLENCE', ft,
                        (180, 168, 154), tracking=0.2)
    img = composite(img, tl0, 0, 1060)
    d.rounded_rectangle([CX - 330, 1450, CX + 330, 1560], 44,
                        fill=BURG + (255,))
    fc = font(SANS, 40)
    d.text((CX, 1505), 'Explore the method', font=fc,
           fill=(240, 231, 216, 255), anchor='mm')
    fu = font(SANS, 30)
    d.text((CX, 1630), 'officiumsupremum.in', font=fu,
           fill=(200, 190, 176, 255), anchor='mm')
    img = add_vignette(img, 120)
    img = add_grain(img, 9)
    return img

# ================================================================
# DIRECTION C — The Line / The Path
# Kinetic parallax: a lone figure on a dark field, chaotic shards
# that settle into a single disciplined line.
# ================================================================
def figure(d, cx, cy, s, col):
    """Simple deep-silhouette standing figure (head + body + legs)."""
    d.ellipse([cx - 0.10*s, cy - 0.46*s, cx + 0.10*s, cy - 0.26*s],
              fill=col)                                   # head
    d.pieslice([cx - 0.20*s, cy - 0.30*s, cx + 0.20*s, cy + 0.05*s],
               180, 360, fill=col)                        # shoulders
    d.rectangle([cx - 0.10*s, cy - 0.05*s, cx + 0.10*s, cy + 0.28*s],
                fill=col)                                 # torso
    d.line([cx - 0.08*s, cy + 0.28*s, cx - 0.18*s, cy + 0.55*s],
           fill=col, width=int(0.09*s))                   # left leg
    d.line([cx + 0.08*s, cy + 0.28*s, cx + 0.18*s, cy + 0.55*s],
           fill=col, width=int(0.09*s))                   # right leg

def shard(d, x, y, a, col):
    """A small floating paper shard."""
    import math as m
    a = m.radians(a)
    ca, sa = m.cos(a), m.sin(a)
    pts = [(-14, -10), (14, -7), (12, 10), (-12, 8)]
    rp = []
    for (px, py) in pts:
        rp.append((x + px * ca - py * sa, y + px * sa + py * ca))
    d.polygon(rp, fill=col)

def sceneC_1():
    """HOOK — a figure stands in a dark field of floating shards."""
    img = new_rgb((13, 12, 12))
    bg = grad_v((24, 22, 21), (11, 10, 10))
    img = composite(img, bg)
    # horizon glow
    glow = radial_glow(CX, 1250, 640, 420, (226, 190, 150), 40, 1.6)
    img = composite(img, glow)
    d = ImageDraw.Draw(img)
    # scattered floating shards
    rng = random.Random(23)
    for _ in range(26):
        x = rng.uniform(60, W - 60)
        y = rng.uniform(240, 1600)
        ang = rng.uniform(-40, 40)
        col = (96 + rng.randint(0, 40), 84 + rng.randint(0, 30),
               74 + rng.randint(0, 24), rng.randint(120, 210))
        shard(d, x, y, ang, col)
    # the figure, far, near the horizon
    figure(d, 540, 1180, 420, (10, 9, 9))
    # ground line
    d.line([0, 1380, W, 1380], fill=(40, 36, 33, 255), width=3)
    img = add_vignette(img, 130)
    img = add_grain(img, 9)
    return img

def sceneC_2():
    """TRANSITION — shards begin to snap into a single line."""
    img = sceneC_1()
    d = ImageDraw.Draw(img)
    # the emergent discipline line
    d.line([90, 900, 990, 900], fill=(240, 225, 200, 220), width=5)
    # aligned shards along it
    for i in range(13):
        x = 130 + i * 70
        shard(d, x, 900, 0, (224, 210, 190, 255))
    # faint motion trails
    d.line([90, 900, 990, 900], fill=(240, 225, 200, 40), width=12)
    return img

def sceneC_3():
    """MAIN REVEAL — the word resolves the line into meaning."""
    img = sceneC_2()
    d = ImageDraw.Draw(img)
    dim = new_rgba()
    ImageDraw.Draw(dim).rectangle([0, 0, W, H], fill=(0, 0, 0, 120))
    img = composite(img, dim)
    f = font(SERIF, 150, SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    f = font(SERIF, int(145 * 1000 / w), SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    glow = radial_glow(CX, 820, w * 0.7, hgt * 2.4, (236, 208, 172), 70, 1.4)
    img = composite(img, glow)
    tl = tracked_layer('DISCIPLINE', f, (238, 227, 209), tracking=0.03)
    img = composite(img, soft_shadow(tl, 22, 0, 10, 180))
    img = composite(img, tl)
    d = ImageDraw.Draw(img)
    fs = font(SANS, 32)
    st = tracked_layer('ONE LINE. ONE DIRECTION.', fs,
                       (202, 190, 176), tracking=0.18)
    img = composite(img, st, 0, 1240)
    # the figure is now tiny and resolvable on the line's end
    figure(d, 800, 1160, 300, (10, 9, 9))
    img = add_vignette(img, 120)
    img = add_grain(img, 9)
    return img

def sceneC_4():
    """BRAND + CTA — the line ends in the brand."""
    img = sceneC_1()
    d = ImageDraw.Draw(img)
    dim = new_rgba()
    ImageDraw.Draw(dim).rectangle([0, 0, W, H], fill=(0, 0, 0, 130))
    img = composite(img, dim)
    ring = radial_glow(CX, 760, 210, 210, (226, 200, 160), 50, 1.6)
    img = composite(img, ring)
    d.ellipse([CX - 140, 620, CX + 140, 900], outline=(232, 220, 198, 230),
              width=4)
    fm = font(SERIF, 110, SERIF_B)
    d.text((CX, 760), 'OS', font=fm, fill=(232, 220, 198, 255), anchor='mm')
    fn = font(SERIF, 62, SERIF_B)
    nl = tracked_layer('Officium Supremum', fn, (238, 228, 212), tracking=0.04)
    img = composite(img, nl, 0, 950)
    ft = font(SANS, 34)
    tl0 = tracked_layer('DISCIPLINE CREATES EXCELLENCE', ft,
                        (180, 168, 154), tracking=0.2)
    img = composite(img, tl0, 0, 1070)
    d.rounded_rectangle([CX - 330, 1460, CX + 330, 1570], 44,
                        fill=BURG + (255,))
    fc = font(SANS, 40)
    d.text((CX, 1515), 'Explore the method', font=fc,
           fill=(240, 231, 216, 255), anchor='mm')
    fu = font(SANS, 30)
    d.text((CX, 1640), 'officiumsupremum.in', font=fu,
           fill=(200, 190, 176, 255), anchor='mm')
    img = add_vignette(img, 120)
    img = add_grain(img, 9)
    return img

# ================================================================
# RENDER DRIVER
# ================================================================
CONCEPTS = [
    ("A_study", [
        ("A_1_hook", sceneA_1),
        ("A_2_transition", sceneA_2),
        ("A_3_reveal", sceneA_3),
        ("A_4_brand", sceneA_4),
    ]),
    ("B_columns", [
        ("B_1_hook", sceneB_1),
        ("B_2_transition", sceneB_2),
        ("B_3_reveal", sceneB_3),
        ("B_4_brand", sceneB_4),
    ]),
    ("C_line", [
        ("C_1_hook", sceneC_1),
        ("C_2_transition", sceneC_2),
        ("C_3_reveal", sceneC_3),
        ("C_4_brand", sceneC_4),
    ]),
]

def main():
    lines = []
    for concept, scenes in CONCEPTS:
        cdir = os.path.join(OUT, concept)
        os.makedirs(cdir, exist_ok=True)
        for name, fn in scenes:
            img = fn()
            path = os.path.join(cdir, name + '.png')
            img.save(path)
            lines.append(path)
            print('wrote', path)
    with open(MANIFEST, 'w') as fh:
        fh.write('\n'.join(lines))
        fh.write('\n')
    print('manifest:', MANIFEST)

if __name__ == '__main__':
    main()
