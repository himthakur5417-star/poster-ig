#!/usr/bin/env python3
"""
R1 - Brand Anthem, FINAL FILM (Direction A + C blend).
1080x1920 @ 30 fps, ~20 s.

Narrative arc
  S1 0.0-4.5   Study opening (cinematic desk, lamp light, slow push-in).
  S2 4.5-9.5   Order emerges: scattered shards glide into one clear line.
  S3 9.5-13.5  DISCIPLINE reveal (kinetic serif, carved, glint, impact).
  S4 13.5-16.5 Brand lockup (real logo on near-black panel) + name + tagline.
  S5 16.5-20.0 Closing: philosophy lines + website + CTA pill.

Real logo (logo/web-logo.png, light mark) is composited as-is on a near-black
panel; it is NOT recoloured or modified.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'frames')
os.makedirs(OUT, exist_ok=True)
ASSETS = os.path.join(ROOT, '..', '..', '..', 'logo', 'web-logo.png')

W, H = 1080, 1920
CX, CY = W / 2.0, H / 2.0

CREAM = (232, 220, 198)
BURG = (114, 47, 55)
BLACK = (33, 28, 29)
TAUPE = (183, 168, 154)
LCREAM = (250, 247, 242)

SERIF = '/System/Library/Fonts/Palatino.ttc'
SERIF_B = 2
SANS = '/System/Library/Fonts/HelveticaNeue.ttc'

FPS = 30
DUR = 20.0
N_FRAMES = int(DUR * FPS)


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


# ------------------------------------------------------------- easing
def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.7):
    t -= 1
    return 1 + (t * t * ((s + 1) * t + s))


def clamp01(t):
    return max(0.0, min(1.0, t))


def seg(t, a, b):
    """0..1 progress over window [a,b]."""
    return clamp01((t - a) / (b - a))


def smoothstep(t, a, b):
    return ease_in_out(seg(t, a, b))


# ------------------------------------------------------------- gradients / light
def grad_v(fill_top, fill_bottom, alpha=255):
    g = np.zeros((H, W, 4), np.float32)
    top = np.array(fill_top if len(fill_top) == 4 else fill_top + (alpha,), np.float32)
    bot = np.array(fill_bottom if len(fill_bottom) == 4 else fill_bottom + (alpha,), np.float32)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    g[...] = top[None, None, :] * (1 - t) + bot[None, None, :] * t
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA')


def radial_glow(cx, cy, rx, ry, color, a_max=200, soft=1.0):
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    steps = 120
    for i in range(steps, 0, -1):
        t = i / steps
        a = int(a_max * (1 - t) ** (2.2 * soft))
        if a <= 0:
            continue
        rr = (int(cx - rx * t), int(cy - ry * t),
              int(cx + rx * t), int(cy + ry * t))
        d.ellipse(rr, fill=color + (a,))
    return layer


def light_shaft(pts, color, a0, blur=60):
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


def apply_parallax(img, cam, depth):
    """Subtle zoom-based parallax: shift layer by cam*scale*(depth-1)."""
    sx, sy = cam['s'], cam['s']
    ox = cam['ox'] * (depth - 1) * 60
    oy = cam['oy'] * (depth - 1) * 60
    return img


# ------------------------------------------------------------- finishing
def add_grain(img, amount=9, seed=3):
    arr = np.asarray(img, np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (H, W, 3)).astype(np.float32)
    out = np.clip(arr + n, 0, 255)
    return Image.fromarray(out.astype(np.uint8))


def add_vignette(img, strength=120, radius=1.15):
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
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
    b = base.convert('RGBA')
    b.alpha_composite(layer, (int(ox), int(oy)))
    return b.convert('RGB')


def shrink_alpha(layer, scale):
    """Scale a full-frame RGBA layer down/up about center (for pushes)."""
    if abs(scale - 1.0) < 1e-4:
        return layer
    nw, nh = max(1, int(W * scale)), max(1, int(H * scale))
    small = layer.resize((nw, nh), Image.LANCZOS)
    out = new_rgba()
    out.alpha_composite(small, ((W - nw) // 2, (H - nh) // 2))
    return out


# ------------------------------------------------------------- text
def draw_tracked(d, xy, text, f, fill, tracking=0.0, anchor_center=False):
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


def tracked_layer(text, f, fill, tracking=0.0, center=None, gap=0):
    layer = new_rgba()
    d = ImageDraw.Draw(layer)
    lines = text.split('\n') if isinstance(text, str) else text
    asc, desc = f.getmetrics()
    lh = asc + desc
    total = lh * len(lines) + gap * (len(lines) - 1)
    cy = (H - total) / 2 if center is None else center[1]
    y = cy - total / 2
    for ln in lines:
        w, _ = measure(ln, f)
        if tracking:
            w = w + tracking * f.size * (len(ln) - 1)
        x = (W - w) / 2 if center is None else center[0] - w / 2
        draw_tracked(d, (x, y), ln, f, fill, tracking)
        y += lh + gap
    return layer


def soft_shadow(text_layer, blur=14, dx=0, dy=6, alpha=140):
    a = text_layer.split()[3]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (0, 0), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = new_rgba()
    out.alpha_composite(sh, (int(dx), int(dy)))
    return out


def wipe_mask(progress, kind='h', edge=220):
    """RGBA mask: 1 where revealed. kind h/v/diag."""
    m = np.zeros((H, W), np.float32)
    if kind == 'h':
        x = edge + progress * (W - 2 * edge)
        m[:, int(x):] = 1.0
    elif kind == 'v':
        y = edge + progress * (H - 2 * edge)
        m[int(y):, :] = 1.0
    elif kind == 'center':
        r = progress * max(W, H) * 0.7
        yy, xx = np.mgrid[0:H, 0:W]
        m = ((xx - CX) ** 2 + (yy - CY) ** 2 < r ** 2).astype(np.float32)
    a = (m * 255).astype(np.uint8)
    return Image.fromarray(a, 'L')


# ================================================================
# OBJECT HELPERS (shared across scenes)
# ================================================================
def paper(d, cx, cy, w, h, ang, fill, edge=None):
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
    d.polygon([(x + 4, y + 6) for (x, y) in rp], fill=(0, 0, 0, 40))
    d.polygon(rp, fill=fill)
    if edge:
        d.line(rp + [rp[0]], fill=edge, width=2)


def figure(d, cx, cy, s, col):
    d.ellipse([cx - 0.10 * s, cy - 0.46 * s, cx + 0.10 * s, cy - 0.26 * s],
              fill=col)
    d.pieslice([cx - 0.20 * s, cy - 0.30 * s, cx + 0.20 * s, cy + 0.05 * s],
               180, 360, fill=col)
    d.rectangle([cx - 0.10 * s, cy - 0.05 * s, cx + 0.10 * s, cy + 0.28 * s],
                fill=col)
    d.line([cx - 0.08 * s, cy + 0.28 * s, cx - 0.18 * s, cy + 0.55 * s],
           fill=col, width=int(0.09 * s))
    d.line([cx + 0.08 * s, cy + 0.28 * s, cx + 0.18 * s, cy + 0.55 * s],
           fill=col, width=int(0.09 * s))


def shard(d, x, y, a, col, s=1.0):
    import math as m
    a = m.radians(a)
    ca, sa = m.cos(a), m.sin(a)
    pts = [(-14 * s, -10 * s), (14 * s, -7 * s),
           (12 * s, 10 * s), (-12 * s, 8 * s)]
    rp = []
    for (px, py) in pts:
        rp.append((x + px * ca - py * sa, y + px * sa + py * ca))
    d.polygon(rp, fill=col)


_logo_cache = None
def get_logo(size=None):
    global _logo_cache
    if _logo_cache is None:
        _logo_cache = Image.open(ASSETS).convert('RGBA')
    if size is None:
        return _logo_cache
    w, h = _logo_cache.size
    sc = size / w
    return _logo_cache.resize((int(w * sc), int(h * sc)), Image.LANCZOS)


def place_logo(base, cy_target, width=520, shadow=True):
    logo = get_logo(width)
    lw, lh = logo.size
    x = (W - lw) // 2
    y = int(cy_target - lh / 2)
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 130), (x, y + 8), logo.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        base = composite(base, sh)
    base = composite(base, logo, x, y)
    return base, x, y, lw, lh


# ================================================================
# SCENE 1 - The Study (cinematic opening, push-in, warm lamp)
# ================================================================
def desk_base():
    """Reusable study set: wall, desk, warm pool, scattered papers."""
    img = new_rgb()
    wall = grad_v((36, 30, 28), (20, 17, 16))
    img = composite(img, wall)
    desk = grad_v((62, 51, 44), (32, 26, 24))
    d0 = ImageDraw.Draw(desk)
    for (wx, wy, ww, wh) in ((90, 1280, 150, 34), (150, 1300, 120, 30),
                              (820, 1300, 170, 32)):
        d0.rounded_rectangle([wx, wy, wx + ww, wy + wh], 6,
                             fill=(42, 35, 31, 255))
    img = composite(img, desk, 0, 980)
    d = ImageDraw.Draw(img)
    paper(d, 360, 1430, 190, 250, 14, (205, 194, 178, 255), (150, 140, 128))
    paper(d, 560, 1500, 200, 260, -18, (214, 204, 188, 255), (150, 140, 128))
    paper(d, 720, 1420, 170, 230, 6, (196, 185, 168, 255), (150, 140, 128))
    paper(d, 470, 1560, 180, 240, -6, (210, 199, 182, 255), (150, 140, 128))
    paper(d, 260, 1520, 160, 220, 22, (200, 189, 172, 255), (150, 140, 128))
    for i, (bx, by, bw, bh, col) in enumerate([
            (760, 1330, 210, 46, (92, 46, 48)),
            (770, 1372, 200, 42, (40, 34, 31)),
            (755, 1410, 220, 48, (150, 130, 118))]):
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 5, fill=col)
    # seated student silhouette at edge (left, back to camera)
    figure(d, 210, 1210, 340, (12, 11, 11))
    return img


def scene_study(t):
    img = desk_base()
    # lamp glow breathes slightly
    breath = 1.0 + 0.05 * math.sin(t * 2.2)
    glow = radial_glow(220, 780, 540, 780, (226, 190, 130), int(70 * breath), 1.2)
    img = composite(img, glow)
    shaft = light_shaft([(120, 120), (430, 260), (340, 760), (60, 620)],
                        (226, 200, 160), 26, 90)
    img = composite(img, shaft)
    # moving dust motes (parallax drift)
    rng = random.Random(5)
    for _ in range(60):
        x = (rng.uniform(0, W) + 30 * t) % W
        y = rng.uniform(200, 1700)
        r = rng.uniform(1, 2.6)
        a = rng.uniform(8, 40)
        ImageDraw.Draw(img).ellipse([x - r, y - r, x + r, y + r],
                                    fill=(226, 210, 180, int(a)))
    return img


# ================================================================
# SCENE 2 - Order emerges: shards glide into one clear line
# ================================================================
def scene_order(t):
    p = seg(t, 4.6, 9.3)          # global organizing progress
    img = new_rgb()
    bg = grad_v((26, 23, 21), (13, 11, 11))
    img = composite(img, bg)
    horizon = radial_glow(CX, 1250, 680, 440, (226, 190, 150), 42, 1.6)
    img = composite(img, horizon)
    d = ImageDraw.Draw(img)

    # shards: start scattered, glide to the line as p grows.
    # define per-shard start and target positions
    rng = random.Random(23)
    target_y = 980
    targets = []
    for i in range(16):
        tx = 120 + i * 54
        targets.append((tx, target_y))
    for i in range(16):
        sx = rng.uniform(60, W - 60)
        sy = rng.uniform(260, 1500)
        sa = rng.uniform(-42, 42)
        x = sx + (targets[i][0] - sx) * ease_in_out(p)
        y = sy + (targets[i][1] - sy) * ease_in_out(p)
        ang = sa * (1 - p)
        col = (120 + rng.randint(0, 40), 108 + rng.randint(0, 30),
               96 + rng.randint(0, 24), int(150 + 90 * p))
        # slight scale-up as they land
        sc = 0.8 + 0.4 * p
        shard(d, x, y, ang, col, sc)

    # the emerging line
    line_p = ease_in_out(seg(p, 0.15, 0.85))
    x0 = 90
    x1 = x0 + line_p * (W - 180)
    d.line([x0, target_y, x1, target_y], fill=(240, 225, 200, 120), width=14)
    d.line([x0, target_y, x1, target_y], fill=(240, 225, 200, 210), width=5)
    # a single small figure standing at the end of the path
    figure(d, int(x1), 1130, 300, (10, 9, 9))
    # ground
    d.line([0, 1380, W, 1380], fill=(40, 36, 33, 255), width=3)

    img = add_vignette(img, 125)
    return img


# ================================================================
# SCENE 3 - DISCIPLINE reveal (kinetic serif, carved, glint)
# ================================================================
def word_layer(word, f, fill, tracking, glow_center):
    tl = tracked_layer(word, f, fill, tracking=tracking)
    glow = radial_glow(CX, glow_center, 640, 300, (236, 208, 172), 60, 1.4)
    return tl, glow


def scene_reveal(t):
    p = seg(t, 9.5, 13.0)         # 0..1 across the reveal window
    img = new_rgb()
    bg = grad_v((22, 20, 19), (12, 11, 11))
    img = composite(img, bg)
    horizon = radial_glow(CX, 1100, 700, 420, (226, 190, 150), 40, 1.6)
    img = composite(img, horizon)
    d = ImageDraw.Draw(img)
    # carry the discipline line from scene 2
    d.line([90, 1500, 990, 1500], fill=(240, 225, 200, 120), width=13)
    d.line([90, 1500, 990, 1500], fill=(240, 225, 200, 210), width=5)

    # type setup
    f = font(SERIF, 150, SERIF_B)
    w, _ = measure('DISCIPLINE', f)
    f = font(SERIF, int(142 * 1000 / w), SERIF_B)
    w, hgt = measure('DISCIPLINE', f)
    main = (240, 230, 214)
    tl = tracked_layer('DISCIPLINE', f, main, tracking=0.03)
    shadow = soft_shadow(tl, 18, 0, 9, 170)
    glow = radial_glow(CX, 900, w * 0.7, hgt * 2.4, (236, 208, 172), 70, 1.4)

    # reveal: word scales from 1.5 -> 1.0 with a settle
    sc = 1.5 - 0.5 * ease_out_back(clamp01(seg(p, 0.05, 0.5)))
    # apply mask wipe (center expanding)
    wipe = wipe_mask(clamp01(seg(p, 0.1, 0.7)), 'center', edge=0)

    # build the type composite in full alpha, then mask
    type_img = new_rgba()
    type_img.alpha_composite(glow)
    type_img.alpha_composite(shadow)
    type_img.alpha_composite(tl)
    # glint sweep
    g = seg(p, 0.35, 0.6)
    glint_x = int(-300 + g * (W + 600))
    gm = new_rgba()
    ImageDraw.Draw(gm).rectangle(
        [glint_x, 600, glint_x + 420, 1200], fill=(255, 250, 240, 70))
    gm = gm.filter(ImageFilter.GaussianBlur(60))
    type_img.alpha_composite(gm)
    # apply scale + wipe
    type_img = shrink_alpha(type_img, sc)
    type_img.putalpha(Image.composite(
        type_img.split()[3], Image.new('L', (W, H), 0), wipe))
    img = composite(img, type_img)

    # sub-line
    sp = ease_in_out(seg(p, 0.5, 0.85))
    if sp > 0:
        fs = font(SANS, 32)
        st = tracked_layer('ONE LINE. ONE DIRECTION.', fs,
                           (202, 190, 176), tracking=0.18)
        sta = int(255 * sp)
        st.putalpha(st.split()[3].point(lambda v: min(255, int(v * sp))))
        img = composite(img, st, 0, 1240)
    img = add_vignette(img, 120)
    return img


# ================================================================
# SCENE 4 - Brand lockup (real logo on a near-black panel)
# ================================================================
def scene_brand(t):
    p = seg(t, 13.5, 16.2)
    img = new_rgb()
    bg = grad_v((26, 22, 22), (14, 12, 12))
    img = composite(img, bg)
    # soft radial behind the lockup
    glow = radial_glow(CX, 780, 520, 620, (150, 120, 100), 36, 1.5)
    img = composite(img, glow)

    # logo: scale up + fade in
    lp = ease_out_back(clamp01(seg(p, 0.05, 0.45)))
    logo = get_logo(520)
    lw, lh = logo.size
    ls = 0.4 + 0.6 * lp
    lw2, lh2 = int(lw * ls), int(lh * ls)
    logo = logo.resize((lw2, lh2), Image.LANCZOS)
    la = int(255 * clamp01(seg(p, 0.0, 0.3)))
    logo.putalpha(logo.split()[3].point(lambda v: int(v * la / 255)))
    x = (W - lw2) // 2
    y = int(780 - lh2 / 2)
    img = composite(img, logo, x, y)

    # name
    np_ = ease_in_out(seg(p, 0.35, 0.7))
    if np_ > 0:
        fn = font(SERIF, 58, SERIF_B)
        nl = tracked_layer('Officium Supremum', fn, (238, 228, 212),
                           tracking=0.05, center=(CX, 1110))
        nl.putalpha(nl.split()[3].point(lambda v: int(v * np_)))
        img = composite(img, nl)

    # tagline
    tp = ease_in_out(seg(p, 0.55, 0.9))
    if tp > 0:
        ft = font(SANS, 33)
        tl = tracked_layer('DISCIPLINE CREATES EXCELLENCE', ft,
                           (185, 173, 158), tracking=0.2, center=(CX, 1210))
        tl.putalpha(tl.split()[3].point(lambda v: int(v * tp)))
        img = composite(img, tl)
    img = add_vignette(img, 125)
    return img


# ================================================================
# SCENE 5 - Closing: philosophy + website + CTA
# ================================================================
def scene_closing(t):
    p = seg(t, 16.5, 19.7)
    img = new_rgb()
    bg = grad_v((26, 22, 22), (14, 12, 12))
    img = composite(img, bg)
    glow = radial_glow(CX, 900, 640, 800, (150, 120, 100), 34, 1.5)
    img = composite(img, glow)

    f1 = font(SERIF, 66, SERIF_B)
    l1 = tracked_layer('GUIDANCE GIVES DIRECTION.', f1, (238, 228, 212),
                       tracking=0.03, center=(CX, 760))
    p1 = ease_in_out(seg(p, 0.05, 0.4))
    if p1 > 0:
        l1.putalpha(l1.split()[3].point(lambda v: int(v * p1)))
        img = composite(img, l1)

    f2 = font(SERIF, 66, SERIF_B)
    l2 = tracked_layer(
        '\n'.join(['DISCIPLINE CREATES', 'INDEPENDENCE.']), f2,
        (238, 228, 212), tracking=0.03, center=(CX, 960), gap=6)
    p2 = ease_in_out(seg(p, 0.3, 0.65))
    if p2 > 0:
        l2.putalpha(l2.split()[3].point(lambda v: int(v * p2)))
        img = composite(img, l2)

    # website
    wp = ease_in_out(seg(p, 0.5, 0.8))
    if wp > 0:
        fu = font(SANS, 40)
        url = tracked_layer('officiumsupremum.in', fu, (200, 190, 176),
                            tracking=0.06, center=(CX, 1380))
        url.putalpha(url.split()[3].point(lambda v: int(v * wp)))
        # underline
        uw = int(560 * wp)
        d = ImageDraw.Draw(img)
        d.rectangle([CX - uw // 2, 1420, CX + uw // 2, 1424],
                    fill=(114, 47, 55, 255))
        img = composite(img, url)

    # CTA pill
    cp = ease_out_back(clamp01(seg(p, 0.6, 0.95)))
    if cp > 0:
        d = ImageDraw.Draw(img)
        w0 = int(680 * (0.5 + 0.5 * cp))
        h0 = 112
        d.rounded_rectangle([CX - w0 // 2, 1560, CX + w0 // 2, 1560 + h0],
                            56, fill=BURG + (255,))
        fc = font(SANS, 40)
        d.text((CX, 1560 + h0 // 2), 'Explore the method', font=fc,
               fill=(240, 231, 216, 255), anchor='mm')
    img = add_vignette(img, 120)
    return img


# ================================================================
# RENDER DRIVER
# ================================================================
def apply_push(img, t):
    """Cinematic push-in: scale the whole frame up slightly over the film."""
    scale = 1.0 + 0.055 * ease_in_out(seg(t, 0.0, 18.0))
    if abs(scale - 1) < 1e-4:
        return img
    nw, nh = int(W * scale), int(H * scale)
    im = img.resize((nw, nh), Image.LANCZOS)
    out = new_rgb()
    out.paste(im, ((W - nw) // 2, (H - nh) // 2))
    return out


def scene_for(t):
    if t < 4.6:
        return scene_study(t)
    if t < 9.5:
        return scene_order(t)
    if t < 13.5:
        return scene_reveal(t)
    if t < 16.5:
        return scene_brand(t)
    return scene_closing(t)


def main():
    for i in range(N_FRAMES):
        t = i / FPS
        img = scene_for(t)
        img = apply_push(img, t)
        img = add_grain(img, 8, seed=i % 11)
        img.save(os.path.join(OUT, f'frame_{i:04d}.png'))
        if i % 60 == 0:
            print(f'frame {i}/{N_FRAMES}')
    print('done', N_FRAMES)


if __name__ == '__main__':
    main()



