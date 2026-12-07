"""Draws the level scenery (original pixel art, made with code).

Makes, inside assets/scenery/, for three themes (meadow, swamp, sky):
  <theme>-bg.png      640 x 360 backdrop
  <theme>-float.png   16 x 14 tile for floating platforms (repeats sideways)
  <theme>-ground.png  16 x 30 tile for the thick ground (repeats sideways)
  <theme>-decor.png   4 small decorations, each 24 x 24, in a row
Run it with:  python3 tools/make_scenery.py   (needs the Pillow library)
"""
import math, os, random
from PIL import Image, ImageDraw

OUT = 'assets/scenery'
os.makedirs(OUT, exist_ok=True)

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)

THEMES = {
  'meadow': dict(sky=('#8fd0ff', '#dff3ff'), far='#a9d8b8', near='#7cc08a', cloud='#ffffff',
                 top='#5fbf4a', top_dark='#3f9a3a', top_lt='#8be06a', soil='#8a5a34', soil_dark='#6b4326', soil_lt='#a97245', stone='#8d8d94',
                 deco=('bush', 'flower_r', 'flower_y', 'rock')),
  'swamp':  dict(sky=('#2a1f4d', '#7a4f8f'), far='#4a3566', near='#35264f', cloud='#8f6bb0',
                 top='#4fae8a', top_dark='#2f7f6a', top_lt='#7fe0b0', soil='#4b3a5e', soil_dark='#33283f', soil_lt='#66527c', stone='#6f6385',
                 deco=('mushroom', 'reed', 'rock', 'flower_p')),
  'sky':    dict(sky=('#ff9966', '#ffe3a8'), far='#e8a0a0', near='#c77f9a', cloud='#fff4e0',
                 top='#f3e2a0', top_dark='#cfae5a', top_lt='#fff6c8', soil='#b9a4c8', soil_dark='#8f7aa8', soil_lt='#d6c6e2', stone='#a898b8',
                 deco=('crystal', 'post', 'tuft', 'star')),
}

def gradient(w, h, c1, c2):
    img = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(img)
    a, b = hexc(c1), hexc(c2)
    for y in range(h):
        t = y / (h - 1)
        d.line([0, y, w, y], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4)))
    return img

def hills(d, w, h, base, amp, color, seed, steps=2):
    rnd = random.Random(seed)
    p = [rnd.uniform(0, 6.28) for _ in range(3)]
    for x in range(w):
        y = base + amp * (0.5 * math.sin(x / 38 + p[0]) + 0.3 * math.sin(x / 17 + p[1]) + 0.2 * math.sin(x / 70 + p[2]))
        d.line([x, int(y), x, h], fill=color)

def cloud(d, x, y, c, s=1):
    for dx, dy, r in [(0, 0, 8), (9, -4, 10), (20, 0, 8), (10, 3, 8)]:
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=c)
    d.rectangle([x - 6 * s, y, x + 26 * s, y + 8 * s], fill=c)

def background(name, t):
    W, H = 320, 180     # drawn small, then doubled so it looks chunky like the sprites
    img = gradient(W, H, *t['sky'])
    d = ImageDraw.Draw(img)
    rnd = random.Random(name)
    if name == 'swamp':
        for _ in range(40):                       # stars
            d.point((rnd.randrange(W), rnd.randrange(0, 90)), fill=(255, 240, 255, 255))
        d.ellipse([250, 22, 280, 52], fill=(255, 245, 210, 255))           # moon
        d.ellipse([260, 18, 288, 46], fill=hexc('#3a2a62'))                # crescent bite
    if name == 'sky':
        d.ellipse([120, 60, 200, 140], fill=(255, 250, 215, 255))          # low sun
    for i in range(4):
        cloud(d, rnd.randrange(10, W - 20), rnd.randrange(14, 80), hexc(t['cloud']) if name != 'swamp' else hexc(t['cloud'])[:3] + (110,), 1)
    hills(d, W, H, 118, 16, hexc(t['far']), name + 'a')
    hills(d, W, H, 142, 14, hexc(t['near']), name + 'b')
    if name == 'sky':                                      # a few floating islands in the distance
        for x, y in [(30, 70), (240, 100)]:
            d.rectangle([x, y, x + 40, y + 5], fill=hexc(t['top']))
            d.polygon([(x, y + 5), (x + 40, y + 5), (x + 20, y + 20)], fill=hexc(t['soil']))
    img.resize((W * 2, H * 2), Image.NEAREST).save(f'{OUT}/{name}-bg.png')

def float_tile(t):
    img = Image.new('RGBA', (16, 14)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 13], fill=hexc(t['soil']))
    for x, y in [(3, 8), (10, 10), (7, 12), (13, 7)]:
        d.point((x, y), fill=hexc(t['soil_dark']))
    d.point((5, 10), fill=hexc(t['soil_lt']))
    d.rectangle([0, 0, 15, 4], fill=hexc(t['top']))
    d.rectangle([0, 0, 15, 0], fill=hexc(t['top_lt']))
    for x in (1, 5, 9, 13):                                   # grass fringe
        d.rectangle([x, 5, x + 1, 6], fill=hexc(t['top']))
    d.rectangle([0, 4, 15, 4], fill=hexc(t['top_dark']))
    return img

def ground_tile(t):
    img = Image.new('RGBA', (16, 30)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 29], fill=hexc(t['soil']))
    for x, y in [(2, 10), (9, 13), (5, 19), (13, 17), (8, 25), (1, 27), (14, 23)]:
        d.point((x, y), fill=hexc(t['soil_dark']))
    for x, y in [(6, 11), (12, 20), (3, 23)]:
        d.point((x, y), fill=hexc(t['soil_lt']))
    d.rectangle([9, 15, 11, 16], fill=hexc(t['stone']))      # a pebble
    d.rectangle([0, 0, 15, 5], fill=hexc(t['top']))
    d.rectangle([0, 0, 15, 0], fill=hexc(t['top_lt']))
    for x in (1, 5, 9, 13):
        d.rectangle([x, 6, x + 1, 8], fill=hexc(t['top']))
    d.rectangle([0, 5, 15, 5], fill=hexc(t['top_dark']))
    return img

def decor(kind, t):
    img = Image.new('RGBA', (24, 24)); d = ImageDraw.Draw(img)
    g, gd = hexc(t['top']), hexc(t['top_dark'])
    if kind == 'bush':
        for cx in (7, 12, 17):
            d.ellipse([cx - 6, 11, cx + 6, 23], fill=g)
        d.rectangle([1, 20, 22, 23], fill=g); d.rectangle([1, 22, 22, 23], fill=gd)
        for x, y in [(8, 15), (14, 14), (17, 18)]: d.point((x, y), fill=hexc(t['top_lt']))
    elif kind in ('flower_r', 'flower_y', 'flower_p'):
        c = {'flower_r': '#e8434f', 'flower_y': '#ffd54a', 'flower_p': '#c78bff'}[kind]
        d.line([12, 23, 12, 14], fill=gd); d.line([12, 20, 15, 18], fill=gd)
        for dx, dy in [(0, -3), (3, 0), (0, 3), (-3, 0)]:
            d.ellipse([12 + dx - 2, 12 + dy - 2, 12 + dx + 2, 12 + dy + 2], fill=hexc(c))
        d.rectangle([11, 11, 13, 13], fill=hexc('#fff3b0'))
    elif kind == 'rock':
        d.ellipse([3, 12, 21, 28], fill=hexc(t['stone']))
        d.ellipse([6, 13, 14, 18], fill=hexc(t['soil_lt'])[:3] + (255,))
        d.rectangle([0, 22, 23, 23], fill=(0, 0, 0, 0))
    elif kind == 'mushroom':
        d.rectangle([10, 15, 14, 23], fill=hexc('#e9e0f0'))
        d.pieslice([3, 6, 21, 24], 180, 360, fill=hexc('#b04cd6'))
        for x, y in [(8, 11), (14, 9), (17, 13)]: d.rectangle([x, y, x + 1, y + 1], fill=hexc('#f6d8ff'))
    elif kind == 'reed':
        for x, h in [(6, 17), (11, 21), (16, 14)]:
            d.line([x, 23, x, 23 - h], fill=gd, width=1)
            d.rectangle([x - 1, 23 - h, x + 1, 23 - h + 4], fill=hexc('#7a4a2a'))
    elif kind == 'crystal':
        d.polygon([(12, 2), (18, 12), (15, 23), (9, 23), (6, 12)], fill=hexc('#8ee6ff'))
        d.polygon([(12, 2), (15, 23), (12, 23)], fill=hexc('#5bbcd6'))
        d.line([9, 9, 11, 5], fill=(255, 255, 255, 255))
    elif kind == 'post':
        d.rectangle([11, 8, 13, 23], fill=hexc(t['soil_dark']))
        d.rectangle([5, 4, 19, 10], fill=hexc(t['soil']))
        d.rectangle([5, 4, 19, 4], fill=hexc(t['soil_lt']))
        d.polygon([(19, 5), (23, 7), (19, 9)], fill=hexc(t['soil']))
    elif kind == 'tuft':
        for x, h in [(5, 8), (9, 13), (13, 16), (17, 11)]:
            d.line([x, 23, x + (x - 12) // 4, 23 - h], fill=hexc(t['top_dark']), width=2)
    elif kind == 'star':
        d.polygon([(12, 6), (14, 12), (20, 12), (15, 16), (17, 22), (12, 18), (7, 22), (9, 16), (4, 12), (10, 12)], fill=hexc('#ffe27a'))
    return img

for name, t in THEMES.items():
    background(name, t)
    float_tile(t).save(f'{OUT}/{name}-float.png')
    ground_tile(t).save(f'{OUT}/{name}-ground.png')
    sheet = Image.new('RGBA', (24 * 4, 24))
    for i, k in enumerate(t['deco']):
        sheet.paste(decor(k, t), (i * 24, 0))
    sheet.save(f'{OUT}/{name}-decor.png')
print('saved scenery for', ', '.join(THEMES))
