import math, os, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
GREEN = (15, 81, 50)
LIGHT = (233, 241, 236)
GOLD  = (240, 190, 100)

def star_points(cx, cy, r_out, r_in, n=8, rot=0.0):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return pts

def make(size, pad_ratio=0.0, radius_ratio=0.22, bg=GREEN):
    S = size * 4                      # supersample
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = int(S * pad_ratio)
    box = [pad, pad, S - pad - 1, S - pad - 1]
    d.rounded_rectangle(box, radius=int((S - 2 * pad) * radius_ratio), fill=bg)
    cx = cy = S / 2
    r = (S - 2 * pad) * 0.33
    d.polygon(star_points(cx, cy, r, r * 0.42, 8), fill=LIGHT)
    d.polygon(star_points(cx, cy, r * 0.62, r * 0.26, 8, rot=math.pi / 8), fill=GREEN)
    d.ellipse([cx - r * 0.17, cy - r * 0.17, cx + r * 0.17, cy + r * 0.17], fill=GOLD)
    return img.resize((size, size), Image.LANCZOS)

for n in (180, 192, 512):
    make(n).save(os.path.join(OUT, f'icon-{n}.png'))
make(512, pad_ratio=0.10, radius_ratio=0.5).save(os.path.join(OUT, 'icon-maskable-512.png'))
make(32, radius_ratio=0.18).save(os.path.join(OUT, 'favicon-32.png'))
print('icons:', sorted(os.listdir(OUT)))
