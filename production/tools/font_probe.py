from PIL import ImageFont
import os, glob

paths = []
for root in ['/System/Library/Fonts', '/Library/Fonts', '/Users/himanshuthakur/Library/Fonts']:
    if os.path.isdir(root):
        paths += glob.glob(root + '/**/*', recursive=True)
fonts = [p for p in paths if p.lower().endswith(('.ttf', '.otf', '.ttc'))]

seen = set()
for p in fonts:
    b = os.path.basename(p)
    key = b.lower()
    if any(k in key for k in ['palatino', 'times', 'georgia', 'baskerville', 'didot',
                              'hoefler', 'charter', 'newyork', 'helvetica', 'avenir',
                              'sans', 'inter', 'montserrat', 'raleway', 'archivo',
                              'playfair', 'merriweather', 'lora', 'source', 'ebgaramond']):
        if key in seen:
            continue
        seen.add(key)
        print(p)

print('---TTC face probe---')
for cand in ['/System/Library/Fonts/Palatino.ttc', '/System/Library/Fonts/Times.ttc']:
    if os.path.exists(cand):
        for idx in range(6):
            try:
                f = ImageFont.truetype(cand, 60, index=idx)
                print(cand, 'index', idx, '->', f.getname())
            except Exception as e:
                print(cand, 'index', idx, 'FAIL', e)
