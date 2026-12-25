import os
T = os.path.dirname(os.path.abspath(__file__)); OUTD = os.environ.get('OUT_DIR', os.path.join(T, 'out')); os.makedirs(OUTD, exist_ok=True)
import sys, json, glob
from PIL import Image, ImageDraw, ImageFont
UPD, PREV, THIS = sys.argv[1], sys.argv[2].split(','), sys.argv[3].split(',')
EXTRA = int(sys.argv[4]) if len(sys.argv) > 4 else 0
im = Image.open(os.path.join(T,'assets','hi-1.png')).convert('RGB'); d = ImageDraw.Draw(im)
K = 300 / 72
GX = [560, 868, 1394, 1953.2, 2529.2, 3095.2, 3661.2, 4242]; GR = [(1,5),(6,18),(19,33),(34,48),(49,63),(64,78),(79,93),(94,100)]
P = 28.8; R = 13
def ctr(n):
    for x0, (a, b) in zip(GX, GR):
        if a <= n <= b:
            x = x0 + (n - a) * P; return x, 1930.3 - 0.00903 * x
BLUE, RED = (0, 0, 255), (255, 0, 0)
for n in range(1, 101):
    x, y = ctr(n); bp = f'BP{n}'
    fill = BLUE if bp in PREV else RED if bp in THIS else (255, 255, 255)
    d.ellipse([x-R-1, y-R-1, x+R+1, y+R+1], fill=fill, outline=(0, 0, 0), width=2)
f = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % ('Bold' if b else 'Regular'), s)
def put(box, txt, bold=False, size=45):
    x0, y0, x1, y1 = [v*K for v in box]
    d.rectangle([x0-6, y0-6, x1+6, y1+6], fill='white')
    d.text(((x0+x1)/2, (y0+y1)/2), txt, font=f(size, bold), fill='black', anchor='mm')
prev = len(PREV); this = len(THIS) + EXTRA; acc = prev + this
put((1094.26, 739.64, 1139.57, 750.41), UPD, True)
put((600, 798.54, 630, 809.31), str(prev))
put((690, 798.54, 710, 809.31), str(this))
put((775, 798.54, 805, 809.31), str(acc))
put((866, 798.54, 896, 809.31), str(100 - acc))
put((950, 798.54, 982, 809.31), f'{acc}%')
out = os.path.join(OUTD, f"Esplanade_Progress_Pile_Wall_{UPD.replace('.', '-')}")
im.save(out + '.png'); im.save(out + '.pdf', resolution=300); print(out, prev, this, acc)
