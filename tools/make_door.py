"""Draws the door sprite sheet (assets/door/door.png): original pixel art made with code.

One row of four 32 x 48 frames:
  frame 0 = locked (closed, with a golden padlock)
  frames 1-3 = the door swinging open
Run it with:  python3 tools/make_door.py   (needs the Pillow library)
"""
from PIL import Image, ImageDraw

W, H = 32, 48
OUTLINE   = (45, 36, 40, 255)
STONE     = (122, 112, 118, 255)
STONE_LT  = (160, 150, 156, 255)
WOOD      = (139, 90, 43, 255)
WOOD_DARK = (101, 62, 28, 255)
WOOD_LT   = (178, 128, 72, 255)
IRON      = (70, 74, 84, 255)
GOLD      = (244, 205, 70, 255)
GOLD_DARK = (176, 132, 30, 255)
DARK      = (24, 18, 34, 255)
GLOW      = (58, 46, 84, 255)

IX0, IX1, IY0, IY1 = 5, 26, 7, 47     # the opening inside the stone frame (inclusive)


def stone_frame(d):
    """Stone arch around the opening."""
    d.rectangle([2, 3, 29, 47], fill=OUTLINE)
    d.rectangle([3, 4, 28, 47], fill=STONE)
    # round off the top corners
    for (x, y) in [(2, 3), (3, 3), (2, 4), (29, 3), (28, 3), (29, 4)]:
        d.point((x, y), fill=(0, 0, 0, 0))
    d.rectangle([4, 5, 27, 5], fill=STONE_LT)
    d.rectangle([3, 6, 4, 46], fill=STONE_LT)
    # the opening, with an outline
    d.rectangle([IX0 - 1, IY0 - 1, IX1 + 1, IY1], fill=OUTLINE)


def planks(d, x0, x1, y0, y1):
    """Wooden planks filling the box."""
    d.rectangle([x0, y0, x1, y1], fill=WOOD)
    x = x0
    k = 0
    while x <= x1:
        d.line([x, y0, x, y1], fill=WOOD_DARK if k % 2 == 0 else WOOD_LT)
        x += 5
        k += 1
    # iron bands
    for by in (y0 + 8, y1 - 9):
        d.rectangle([x0, by, x1, by + 2], fill=IRON)


def frame(open_amount):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    stone_frame(d)
    if open_amount == 0:
        planks(d, IX0, IX1, IY0, IY1)
        # golden padlock with a keyhole
        d.rectangle([13, 24, 18, 30], fill=GOLD)
        d.rectangle([13, 29, 18, 30], fill=GOLD_DARK)
        d.rectangle([14, 20, 17, 23], outline=GOLD_DARK)       # the loop on top
        d.point((15, 26), fill=DARK)
        d.point((15, 27), fill=DARK)
    else:
        # dark room behind the door
        d.rectangle([IX0, IY0, IX1, IY1], fill=DARK)
        d.rectangle([IX0 + 3, IY0 + 3, IX1 - 3, IY1], fill=GLOW)
        leaf = {1: 14, 2: 8, 3: 4}[open_amount]
        planks(d, IX0, IX0 + leaf - 1, IY0, IY1)
        d.line([IX0 + leaf, IY0, IX0 + leaf, IY1], fill=OUTLINE)
    return img


sheet = Image.new('RGBA', (W * 4, H), (0, 0, 0, 0))
for i in range(4):
    sheet.paste(frame(i), (i * W, 0))
import os
os.makedirs('assets/door', exist_ok=True)
sheet.save('assets/door/door.png')
print('saved assets/door/door.png')
