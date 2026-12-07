"""Draws the boss-fight art (original pixel art made with code):
  assets/boss/slime-king.png  10 frames of 96 x 96: the red slime scaled up 3x with a golden crown
                              (6 walk frames, then 4 squash frames - same order as the small slimes)
  assets/boss/princess.png    4 frames of 32 x 40: an original princess (idle bob and blink)
  assets/boss/cage.png        48 x 56: a cage that holds her
Run it with:  python3 tools/make_boss.py   (needs the Pillow library; run tools/make_slime.py first)
"""
import os
from PIL import Image, ImageDraw

os.makedirs('assets/boss', exist_ok=True)

# ---------- Slime King ----------
src = Image.open('assets/enemies/slime-red.png').convert('RGBA')
S = 3
sheet = Image.new('RGBA', (96 * 10, 96))
GOLD, GOLD_D, GEM = (255, 213, 74, 255), (176, 132, 30, 255), (230, 40, 80, 255)
for f in range(10):
    frame = src.crop((f * 32, 0, f * 32 + 32, 32)).resize((96, 96), Image.NEAREST)
    bbox = frame.getbbox()                       # where the slime's body is in this frame
    top = bbox[1]
    cx = (bbox[0] + bbox[2]) // 2
    d = ImageDraw.Draw(frame)
    y = top - 3                                  # the crown sits on the head
    d.rectangle([cx - 18, y - 6, cx + 18, y], fill=GOLD)
    for px in (-18, -9, 0, 9, 18):               # five points
        d.polygon([(cx + px - 4, y - 6), (cx + px + 4, y - 6), (cx + px, y - 18)], fill=GOLD)
    d.rectangle([cx - 18, y - 2, cx + 18, y], fill=GOLD_D)
    d.rectangle([cx - 2, y - 5, cx + 2, y - 2], fill=GEM)
    sheet.paste(frame, (f * 96, 0), frame)
sheet.save('assets/boss/slime-king.png')

# ---------- Princess ----------
OUT = (45, 30, 40, 255)
HAIR, HAIR_D = (92, 54, 40, 255), (62, 36, 28, 255)
SKIN = (255, 218, 185, 255)
DRESS, DRESS_D, DRESS_L = (46, 170, 110, 255), (30, 120, 80, 255), (110, 215, 160, 255)
CROWN = (255, 213, 74, 255)
GEM2 = (255, 90, 120, 255)

def princess(bob, blink):
    img = Image.new('RGBA', (32, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    o = bob                                       # whole body moves down 1 pixel on bob frames
    d.ellipse([11, 1 + o, 21, 9 + o], fill=HAIR)                    # hair bun
    d.rectangle([9, 7 + o, 22, 20 + o], fill=HAIR)                  # hair behind head
    d.rectangle([11, 9 + o, 20, 18 + o], fill=SKIN)                 # face
    d.rectangle([10, 8 + o, 21, 10 + o], fill=HAIR)                 # fringe
    if blink:
        d.line([12, 14 + o, 13, 14 + o], fill=OUT); d.line([18, 14 + o, 19, 14 + o], fill=OUT)
    else:
        d.rectangle([12, 13 + o, 13, 15 + o], fill=OUT); d.rectangle([18, 13 + o, 19, 15 + o], fill=OUT)
    d.point((15, 17 + o), fill=(200, 90, 90, 255)); d.point((16, 17 + o), fill=(200, 90, 90, 255))
    d.rectangle([10, 5 + o, 21, 7 + o], fill=CROWN)                 # crown
    for x in (10, 14, 18, 21): d.rectangle([x, 3 + o, x + 1, 5 + o], fill=CROWN)
    d.rectangle([15, 6 + o, 16, 7 + o], fill=GEM2)
    d.rectangle([12, 20 + o, 19, 24 + o], fill=DRESS)               # bodice
    d.rectangle([9, 21 + o, 11, 25 + o], fill=SKIN); d.rectangle([20, 21 + o, 22, 25 + o], fill=SKIN)   # arms
    d.polygon([(10, 24 + o), (21, 24 + o), (27, 39), (4, 39)], fill=DRESS)    # big skirt
    d.polygon([(10, 24 + o), (15, 24 + o), (13, 39), (4, 39)], fill=DRESS_D)
    d.line([12, 25 + o, 11, 38], fill=DRESS_L); d.line([19, 25 + o, 21, 38], fill=DRESS_L)
    d.rectangle([12, 23 + o, 19, 24 + o], fill=CROWN)               # golden belt
    return img

ps = Image.new('RGBA', (32 * 4, 40))
for i, (bob, blink) in enumerate([(0, False), (1, False), (0, False), (1, True)]):
    ps.paste(princess(bob, blink), (i * 32, 0))
ps.save('assets/boss/princess.png')

# ---------- Cage ----------
cage = Image.new('RGBA', (48, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(cage)
BAR, BAR_L = (74, 74, 90, 255), (140, 140, 160, 255)
d.rectangle([2, 52, 45, 55], fill=BAR)                  # base
d.rectangle([2, 0, 45, 3], fill=BAR)                    # top
d.rectangle([21, -0, 26, 0], fill=BAR_L)
for x in range(4, 46, 8):
    d.rectangle([x, 4, x + 1, 51], fill=BAR); d.point((x, 6), fill=BAR_L)
cage.save('assets/boss/cage.png')
print('saved assets/boss/')
