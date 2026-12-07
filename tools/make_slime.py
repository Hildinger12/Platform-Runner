"""Draws the slime enemy sprite sheets (assets/enemies/slime-purple.png, slime-green.png, slime-red.png).

Original pixel art made with code, so it has no license worries.
The sheet is one row of 32 x 32 frames:
  frames 0-5  = walking (a bouncy squash-and-stretch loop)
  frames 6-9  = squashed flat when the player stomps it

Run it with:  python3 tools/make_slime.py   (needs the Pillow library)
"""
import math
from PIL import Image

W = H = 32
WHITE = (255, 255, 255, 255)
BLACK = (20, 10, 30, 255)

# Color sets: outline, body, shade (dark bottom), light (highlight)
PALETTES = {
    'purple': ((59, 20, 80, 255),  (142, 68, 173, 255), (108, 52, 131, 255), (195, 155, 211, 255)),
    'green':  ((20, 70, 40, 255),  (76, 175, 80, 255),  (56, 142, 60, 255),  (165, 214, 167, 255)),
    'red':    ((100, 20, 20, 255), (229, 80, 60, 255),  (183, 55, 40, 255),  (255, 171, 145, 255)),
}


def slime_frame(height, half_width, eyes=True, palette='purple', angry=False, horns=False):
    """One 32 x 32 frame: a blob sitting on the bottom edge of the frame."""
    OUTLINE, BODY, SHADE, LIGHT = PALETTES[palette]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()
    cx = 16
    bottom = H - 2                      # leave room for the outline on the bottom row
    top = bottom - height + 1

    # 1. Work out which pixels belong to the body
    body = set()
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, (bottom - top))        # 0 at the top, 1 at the bottom
        if t < 0.6:                                   # rounded dome on top
            u = (0.6 - t) / 0.6
            hw = half_width * math.sqrt(max(0.0, 1 - u * u))
        else:                                         # straight sides below
            hw = half_width
        if y == bottom:                               # round off the bottom corners
            hw -= 1.5
        for x in range(W):
            if abs(x + 0.5 - cx) <= hw:
                body.add((x, y))

    # 2. Fill with colors: darker at the bottom, a little highlight on the top left
    for (x, y) in body:
        t = (y - top) / max(1, (bottom - top))
        px[x, y] = SHADE if t > 0.7 else BODY
    for (x, y) in body:
        if cx - half_width * 0.55 <= x <= cx - half_width * 0.25 and top + 2 <= y <= top + 3:
            px[x, y] = LIGHT

    # 3. Outline: every empty pixel that touches the body
    for (x, y) in list(body):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in body and 0 <= nx < W and 0 <= ny < H:
                px[nx, ny] = OUTLINE

    # 4. Eyes (white with a dark pupil, looking right)
    if eyes:
        ey = top + int(height * 0.38)
        for ex in (cx - 6, cx + 1):
            for yy in range(ey, ey + 5):
                for xx in range(ex, ex + 4):
                    px[xx, yy] = WHITE
            for yy in range(ey + 2, ey + 5):
                for xx in range(ex + 2, ex + 4):
                    px[xx, yy] = BLACK
    # 5. Optional: angry eyebrows and little horns
    if eyes and angry:
        ey = top + int(height * 0.38)
        for k in range(4):
            px[cx - 7 + k, ey - 2 + (0 if k < 2 else 1) - 0] = OUTLINE          # left brow slopes down toward the middle
            px[cx + 5 - k, ey - 2 + (0 if k < 2 else 1) - 0] = OUTLINE          # right brow slopes down toward the middle
    if horns:
        for hx in (cx - 8, cx + 6):
            for k, yy in enumerate(range(top - 3, top + 1)):
                for xx in range(hx + (k // 2), hx + 3 - (k // 2)):
                    if 0 <= yy < H:
                        px[xx, yy] = OUTLINE if k < 3 else px[xx, yy]
    return img


walk   = [(18, 13), (19, 12.5), (21, 12), (19, 12.5), (18, 13), (16, 13.8)]
squash = [(14, 14.3), (10, 15), (7, 15), (5, 15)]

def make_sheet(path, **look):
    """Save a sheet of 6 walking frames + 4 squashed frames in the given look."""
    sheet = Image.new('RGBA', (W * (len(walk) + len(squash)), H), (0, 0, 0, 0))
    frames = [slime_frame(h, hw, **look) for h, hw in walk]
    frames += [slime_frame(h, hw, eyes=(i < 2), **look) for i, (h, hw) in enumerate(squash)]
    for i, f in enumerate(frames):
        sheet.paste(f, (i * W, 0))
    sheet.save(path)
    print('saved', path, 'with', len(frames), 'frames')


if __name__ == '__main__':
    # Three looks for the game to mix together
    make_sheet('assets/enemies/slime-purple.png', palette='purple')
    make_sheet('assets/enemies/slime-green.png',  palette='green', angry=True)
    make_sheet('assets/enemies/slime-red.png',    palette='red',   angry=True, horns=True)
