"""Draws the level scenery (original pixel art, made with code).

Makes, inside assets/scenery/, for four themes (meadow, swamp, sky, castle):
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
  'sky':    dict(sky=('#ff9966', '#ffe3a8'), far='#e8a0a0', near='#c77f9a', cloud='#ffffff',
                 top='#f0b84a', top_dark='#b9781f', top_lt='#ffe08a', soil='#6b4a8a', soil_dark='#4a3066', soil_lt='#8a66aa', stone='#a898b8',
                 deco=('crystal', 'post', 'tuft', 'star')),
  'castle': dict(sky=('#1a0f1f', '#5a1f3a'), far='#3a2335', near='#271726', cloud='#7a3a55', brick=True,
                 top='#8a8294', top_dark='#4e4858', top_lt='#b8b0c4', soil='#5e5668', soil_dark='#3a3544', soil_lt='#7a7288', stone='#8a8294',
                 deco=('torch', 'banner', 'crate', 'candle')),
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
    if name == 'castle':
        d.ellipse([40, 24, 76, 60], fill=(210, 70, 70, 255))                # red moon
        for x, h, w in [(20, 70, 26), (110, 90, 30), (200, 60, 24), (270, 80, 28)]:   # distant towers
            d.rectangle([x, H - 40 - h, x + w, H], fill=hexc(t['far']))
            for k in range(0, w, 8):
                d.rectangle([x + k, H - 40 - h - 5, x + k + 4, H - 40 - h], fill=hexc(t['far']))
            d.rectangle([x + w // 2 - 1, H - 40 - h + 14, x + w // 2 + 1, H - 40 - h + 22], fill=(255, 190, 80, 255))   # lit window
    if name == 'sky':
        d.ellipse([120, 60, 200, 140], fill=(255, 250, 215, 255))          # low sun
    for i in range(4):
        cloud(d, rnd.randrange(10, W - 20), rnd.randrange(14, 80), hexc(t['cloud'])[:3] + ((110,) if name == 'swamp' else (120,) if name == 'sky' else (255,)), 1)
    if name != 'castle':
        hills(d, W, H, 118, 16, hexc(t['far']), name + 'a')
    hills(d, W, H, 142, 14, hexc(t['near']), name + 'b')
    img.resize((W * 2, H * 2), Image.NEAREST).save(f'{OUT}/{name}-bg.png')

def bricks(d, y0, y1, t):
    """Rows of stone bricks (used by the castle theme)."""
    row = 0
    for y in range(y0, y1, 5):
        d.line([0, y, 15, y], fill=hexc(t['soil_dark']))
        off = 0 if row % 2 == 0 else 4
        for x in range(off, 16 + 8, 8):
            if 0 <= x <= 15: d.line([x, y, x, min(y + 4, y1 - 1)], fill=hexc(t['soil_dark']))
        row += 1

def float_tile(t):
    img = Image.new('RGBA', (16, 14)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 15, 13], fill=hexc(t['soil']))
    for x, y in [(3, 8), (10, 10), (7, 12), (13, 7)]:
        d.point((x, y), fill=hexc(t['soil_dark']))
    d.point((5, 10), fill=hexc(t['soil_lt']))
    d.rectangle([0, 0, 15, 4], fill=hexc(t['top']))
    d.rectangle([0, 0, 15, 0], fill=hexc(t['top_lt']))
    if t.get('brick'):
        bricks(d, 5, 14, t)
        d.rectangle([0, 0, 15, 4], fill=hexc(t['top']))
        d.rectangle([0, 0, 15, 0], fill=hexc(t['top_lt']))
        d.rectangle([0, 4, 15, 4], fill=hexc(t['top_dark']))
        return img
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
    if t.get('brick'):
        d.rectangle([0, 0, 15, 29], fill=hexc(t['soil']))
        bricks(d, 6, 30, t)
        d.rectangle([0, 0, 15, 5], fill=hexc(t['top']))
        d.rectangle([0, 0, 15, 0], fill=hexc(t['top_lt']))
        d.rectangle([0, 5, 15, 5], fill=hexc(t['top_dark']))
        return img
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
    elif kind == 'torch':
        d.rectangle([11, 12, 13, 23], fill=hexc('#6b4326'))
        d.rectangle([9, 10, 15, 12], fill=hexc('#4e4858'))
        d.polygon([(12, 1), (16, 8), (14, 10), (10, 10), (8, 8)], fill=hexc('#ff8a2a'))
        d.polygon([(12, 4), (14, 8), (13, 10), (11, 10), (10, 8)], fill=hexc('#ffe27a'))
    elif kind == 'banner':
        d.rectangle([6, 2, 7, 23], fill=hexc('#6b4326'))                  # a flag on a pole
        d.polygon([(8, 3), (20, 3), (17, 8), (20, 13), (8, 13)], fill=hexc('#a8283c'))
        d.rectangle([11, 6, 14, 9], fill=hexc('#ffd54a'))
    elif kind == 'crate':
        d.rectangle([3, 9, 20, 23], fill=hexc('#8b5a2b'))
        d.rectangle([3, 9, 20, 10], fill=hexc('#b27a40'))
        d.line([3, 9, 20, 23], fill=hexc('#5a3a1a')); d.line([20, 9, 3, 23], fill=hexc('#5a3a1a'))
        d.rectangle([3, 9, 20, 23], outline=hexc('#5a3a1a'))
    elif kind == 'candle':
        d.rectangle([9, 15, 15, 23], fill=hexc('#e8e0d0'))
        d.rectangle([9, 15, 15, 16], fill=hexc('#fff8e8'))
        d.rectangle([11, 12, 12, 15], fill=hexc('#3a2a1a'))
        d.polygon([(12, 6), (14, 11), (12, 13), (10, 11)], fill=hexc('#ffb040'))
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
