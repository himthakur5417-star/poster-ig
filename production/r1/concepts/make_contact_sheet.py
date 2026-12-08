#!/usr/bin/env python3
"""Build a labelled contact sheet of all concept keyframes."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
KF = os.path.join(ROOT, 'keyframes')
OUT_PATH = os.path.join(ROOT, 'R1_concepts_contact_sheet.png')

SERIF = '/System/Library/Fonts/Palatino.ttc'
SANS = '/System/Library/Fonts/HelveticaNeue.ttc'

concepts = ['A_study', 'B_columns', 'C_line']
labels = {
    'A_study': 'A · The Study',
    'B_columns': 'B · Monumental Architecture',
    'C_line': 'C · The Line / Path',
}
step_labels = ['1 HOOK', '2 TRANSITION', '3 REVEAL', '4 BRAND/CTA']

THUMB_W = 270
THUMB_H = 480
PAD = 24
LABEL_H = 46
HEAD_H = 72

cols = len(step_labels)
rows = len(concepts)

W = PAD * 2 + cols * THUMB_W + (cols - 1) * PAD
H = HEAD_H + rows * (LABEL_H + THUMB_H) + (rows - 1) * (PAD * 2) + PAD * 2

sheet = Image.new('RGB', (W, H), (24, 22, 21))
d = ImageDraw.Draw(sheet)

def draw_label(text, y, size, fill, fname=SANS, x=PAD, track=0):
    f = ImageFont.truetype(fname, size)
    d.text((x, y), text, font=f, fill=fill)

draw_label('R1 · THREE CREATIVE DIRECTIONS', 18, 40, (238, 228, 212), SERIF)

for r, concept in enumerate(concepts):
    top = HEAD_H + r * (LABEL_H + THUMB_H + PAD * 2)
    draw_label(labels[concept], top + 6, 30, (196, 184, 170), SERIF)
    y0 = top + LABEL_H
    for c in range(cols):
        x0 = PAD + c * (THUMB_W + PAD)
        step = step_labels[c]
        # step label centered over thumb
        f = ImageFont.truetype(SANS, 20)
        sw = f.getbbox(step)[2] - f.getbbox(step)[0]
        d.text((x0 + (THUMB_W - sw) / 2, y0 - 24), step, font=f,
               fill=(150, 142, 132))
        cand = [fn for fn in os.listdir(os.path.join(KF, concept))
                if fn.startswith(f'{concept[0]}_{c+1}_')]
        path = os.path.join(KF, concept, cand[0]) if cand else None
        if path and os.path.exists(path):
            thumb = Image.open(path).resize((THUMB_W, THUMB_H), Image.LANCZOS)
            sheet.paste(thumb, (x0, y0))
        # thin border
        d.rectangle([x0, y0, x0 + THUMB_W, y0 + THUMB_H],
                    outline=(70, 64, 60), width=2)

sheet.save(OUT_PATH)
print('wrote', OUT_PATH)
