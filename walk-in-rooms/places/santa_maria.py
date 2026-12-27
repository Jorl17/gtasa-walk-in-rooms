"""Surf & Squeeze on the pier of Santa Maria Beach: a juice and snack bar that also hires out surfboards.

The building is pier03b_law2. Its painted front shows red double doors, a menu of burgers, tacos, donuts, fruit juice, soda and
smoothies, and a shutter that is down. It never had a room. We make the painted doors real and build one room behind them,
7.65 x 5.75 m. The rest of the building stays closed: main.scm (mission script SCRASH2) puts CJ at 383.4, -1930.4, and the south
wall of the room is 30 m from that point. So the painted shutter, which is further south, stays shut.

Everything in this file is in the frame of the building model, which has no turn: x runs east, away from the front, y north."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import assets
import cut
import flat
import moving
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('SurfSnacksSantaMaria', 'pier03b_law2', (387.9, -1900.4), 19240)

DECK = -2.555
F = -2.49  # our floor
CZ = F + 3.0  # the ceiling
OUT, IN = 0.50, 0.65  # the front face of the building, and the inner face of our front wall
X1, Y0, Y1 = 6.40, -0.20, 7.45
DOOR_X = 0.60
HOLE = (1.89, 4.48)  # the painted double doors: y from, y to. Their head:
HEAD = F + 2.23
LEAVES = (2.265, 4.105)  # the opening of our two leaves
SIDES = ((HOLE[0], 2.205), (4.165, HOLE[1]))  # the fixed panes beside them
DOOR_Y = sum(LEAVES) / 2


def local(x, y, z):
    return p.world((x, y, z))[0]


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# ---------------------------------------------------------------------------------------------------------------- textures
def paper(size, colour, seed, grain=5):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def font(size, name='impact'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, width, y, text, size, colour, name='impact', left=0):
    while d.textlength(text, font=font(size, name)) > width * 0.88:
        size -= 1
    d.text((left + (width - d.textlength(text, font=font(size, name))) / 2, y), text, font=font(size, name), fill=colour)


def counter_front():
    img = Image.new('RGB', (256, 128))
    for i, colour in enumerate(((236, 98, 74), (246, 200, 52), (36, 168, 172), (244, 240, 226)) * 2):
        img.paste(paper((32, 128), colour, 70 + i, 4), (32 * i, 0))
        ImageDraw.Draw(img).line((32 * i, 0, 32 * i, 127), fill=(90, 70, 50), width=2)
    p.texture('sq_front', img, plain=True)


def boards_wall(name, top, bottom, seed):
    """Painted upright boards, with a lower part in another colour and a coral rail between them. One repeat is the whole height."""
    img = paper((256, 512), top, seed, 4)
    img.paste(paper((256, 170), bottom, seed + 1, 4), (0, 342))
    d = ImageDraw.Draw(img)
    for x in range(0, 256, 32):
        d.line((x, 0, x, 511), fill=(150, 165, 165), width=2)
        d.line((x + 2, 0, x + 2, 511), fill=(250, 250, 245), width=1)
    d.rectangle((0, 330, 255, 346), fill=(232, 96, 72))
    d.rectangle((0, 494, 255, 511), fill=(70, 100, 120))
    p.texture(name, img, plain=True)


counter_front()
boards_wall('sq_wall', (146, 214, 208), (244, 240, 226), 1)
p.texture('sq_ceil', paper((128, 128), (238, 236, 226), 3, 3), plain=True)
floor = txd.image('rybath', 'mp_diner_woodwall', 256)
floor = Image.fromarray(np.asarray(floor)[..., :3].astype(np.uint8))
floor = ImageEnhance.Color(ImageEnhance.Brightness(floor).enhance(1.55)).enhance(0.65)
p.texture('sq_floor', floor, plain=True)
# Sand: grains of the beach of the game, thick in the middle of a patch and single ones at its edge.
grain = Image.fromarray(np.asarray(txd.image('santamonicalaw2', 'sandnew_law', 128))[..., :3].astype(np.uint8)).resize((256, 256), Image.NEAREST)
grain = np.asarray(ImageEnhance.Brightness(grain).enhance(1.25))
away = np.hypot(*np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)))
kept = np.random.default_rng(3).random((256, 256)) < np.clip(1.15 - away * 1.2, 0, 0.85)
p.texture('sq_sand', Image.fromarray(np.dstack([grain, np.where(kept, 255, 0).astype(np.uint8)]), 'RGBA'), plain=True)
p.texture('chipboard_256128', like=('templae2land', 'chipboard_256128'))

# All plain colours of our models are swatches of one texture, so that they cost one draw call.
SWATCHES = {'red': (158, 44, 44), 'coral': (236, 98, 74), 'yellow': (246, 200, 52), 'teal': (36, 168, 172), 'pink': (232, 62, 140),
            'lime': (140, 200, 60), 'black': (30, 32, 38), 'navy': (30, 52, 104), 'white': (238, 236, 228), 'wood': (168, 122, 76),
            'dark': (100, 70, 46), 'steel': (168, 172, 178), 'orange': (244, 142, 36), 'cream': (246, 232, 190), 'brown': (120, 84, 40),
            'green': (60, 130, 70)}
pal = Image.new('RGB', (64, 64))
for i, colour in enumerate(SWATCHES.values()):
    pal.paste(paper((16, 16), colour, 20 + i, 3), (16 * (i % 4), 16 * (i // 4)))
p.texture('sq_pal', pal, plain=True)


def swatch(name):
    i = list(SWATCHES).index(name)
    at = np.array([(i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4])
    return lambda pts: np.tile(at, (len(pts), 1))


# Three surfboards side by side on one texture.
art = Image.new('RGB', (384, 512))
for k, (ground, stripe, thin) in enumerate((((246, 205, 50), (232, 62, 140), (40, 50, 100)), ((36, 168, 172), (240, 240, 232), (236, 98, 74)),
                                            ((140, 205, 60), (244, 142, 36), (40, 40, 50)))):
    one = paper((128, 512), ground, 40 + k, 3)
    d = ImageDraw.Draw(one)
    if k == 0:
        d.polygon([(0, 150), (127, 250), (127, 320), (0, 220)], fill=stripe)
        d.polygon([(0, 235), (127, 335), (127, 355), (0, 255)], fill=thin)
    elif k == 1:
        d.rectangle((44, 0, 84, 511), fill=stripe)
        d.rectangle((92, 0, 100, 511), fill=thin)
        d.rectangle((28, 0, 36, 511), fill=thin)
    else:
        for y in (90, 130, 170):
            d.polygon([(0, y + 40), (64, y), (127, y + 40), (127, y + 62), (64, y + 22), (0, y + 62)], fill=stripe)
        d.rectangle((0, 380, 127, 394), fill=thin)
    art.paste(one, (128 * k, 0))
p.texture('sq_boards', art.resize((512, 512), Image.LANCZOS))

# The menu behind the counter. It sells what the board outside says.
menu = paper((1024, 384), (28, 52, 96), 4, 4)
d = ImageDraw.Draw(menu)
d.rectangle((10, 10, 1013, 373), outline=(246, 200, 52), width=8)
centred(d, 1024, 22, 'SURF & SQUEEZE', 100, (246, 200, 52))
for side, rows in enumerate(((('SMOOTHIE', '$3'), ('FRUIT JUICE', '$2'), ('SODA', '$1')), (('BURGER', '$4'), ('TWO TACOS', '$3'), ('DONUT', '$1')))):
    x = 60 + 500 * side
    for i, (what, price) in enumerate(rows):
        d.text((x, 160 + 68 * i), what, font=font(50), fill=(244, 240, 226))
        d.text((x + 400 - d.textlength(price, font=font(50)), 160 + 68 * i), price, font=font(50), fill=(236, 120, 96))
p.texture('sq_menu', menu.resize((1024, 512), Image.LANCZOS))
hire = paper((512, 64), (244, 240, 226), 5)
centred(ImageDraw.Draw(hire), 512, 5, 'BOARDS FOR HIRE   $5 AN HOUR', 46, (200, 60, 50))
p.texture('sq_hire', hire)

# The notice board: cork, with notes that people wrote by hand.
cork = Image.fromarray(np.asarray(txd.image('templae2land', 'chipboard_256128', 256))[..., :3].astype(np.uint8)).resize((1024, 640))


def note(at, size, colour, lines, tilt, ink=(30, 40, 100), big=60):
    at, size = (2 * at[0], 2 * at[1]), (2 * size[0], 2 * size[1])
    img = paper(size, colour, 50 + at[0], 3)
    d = ImageDraw.Draw(img)
    for i, text in enumerate(lines):
        centred(d, size[0], 40 + i * (big + 16), text, big if i == 0 else big - 8, ink, 'segoeprb')
    d.ellipse((size[0] / 2 - 14, 10, size[0] / 2 + 14, 38), fill=(190, 40, 40))
    img = img.convert('RGBA').rotate(tilt, expand=True, resample=Image.BICUBIC)
    cork.paste(img, at, img)


note((14, 14), (230, 140), (244, 238, 200), ('LOST DOG', '"Biscuit". Small, brown.', 'Likes fries too much.'), 3)
note((270, 10), (220, 128), (226, 240, 244), ('FOUND: KEYS', 'On a red float.', 'Ask at the counter.'), -4)
note((24, 170), (200, 130), (244, 214, 220), ('FOR SALE', "7' board, one owner", '$60 or a good offer'), -3)
note((262, 158), (224, 140), (238, 236, 226), ('SURF REPORT', 'Mon: flat.  Tue: flat.', 'Wed: WAVES!!'), 4, (30, 100, 90))
p.texture('sq_notes', cork.resize((1024, 512), Image.LANCZOS))
# Labels for the sun cream and the wax.
labels = Image.new('RGB', (256, 128))
for i, (ground, top, bottom, ink) in enumerate((((244, 142, 36), 'SUN', 'CREAM', (255, 250, 235)), ((240, 236, 225), 'SURF', 'WAX', (36, 120, 160)))):
    one = paper((128, 128), ground, 60 + i, 3)
    d = ImageDraw.Draw(one)
    centred(d, 128, 16, top, 46, ink)
    centred(d, 128, 68, bottom, 44, ink)
    labels.paste(one, (128 * i, 0))
p.texture('sq_labels', labels)

# ---------------------------------------------------------------------------------------------------------------- the room
shell = flat.Model(p)
shell.rect(2, F, (IN, Y0), (X1, Y1), 1, 'sq_floor', 0.45, solid=True)
shell.rect(2, CZ, (IN, Y0), (X1, Y1), -1, 'sq_ceil', 0.5, light=(188, 140), solid=True)
for axis, at, span, facing, holes in ((0, IN, (Y0, Y1), 1, [(*HOLE, F, HEAD)]), (0, X1, (Y0, Y1), -1, []),
                                      (1, Y0, (IN, X1), 1, []), (1, Y1, (IN, X1), -1, [])):
    shell.wall(axis, at, span, CZ, facing, 'sq_wall', holes, uv=0.6, v=(F, CZ), base=F)
# The door frame, red as on the painted front.
paint = swatch('red')
for s, f in ((HOLE[0], 1), (HOLE[1], -1)):
    shell.face([(OUT, s, DECK), (IN, s, DECK), (IN, s, HEAD), (OUT, s, HEAD)], (0, f, 0), 'sq_pal', paint, solid=True)
shell.face([(OUT, HOLE[0], HEAD), (IN, HOLE[0], HEAD), (IN, HOLE[1], HEAD), (OUT, HOLE[1], HEAD)], (0, 0, -1), 'sq_pal', paint)
shell.face([(OUT, HOLE[0], F), (IN, HOLE[0], F), (IN, HOLE[1], F), (OUT, HOLE[1], F)], (0, 0, 1), 'sq_pal', swatch('steel'), solid=True)
shell.face([(OUT, HOLE[0], DECK), (OUT, HOLE[1], DECK), (OUT, HOLE[1], F), (OUT, HOLE[0], F)], (-1, 0, 0), 'sq_pal', swatch('steel'), solid=True)


def block(model, low, high, colour, solid=False):
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side in ((low[axis], -1), (high[axis], 1)):
            c = np.full((4, 3), value, float)
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = side
            light = (188, 130) if axis == 2 and side > 0 else (170, 118) if axis == 0 else (150, 106)
            model.face(c, n, 'sq_pal', swatch(colour), light, solid)


for y0, y1 in ((SIDES[0][1], LEAVES[0]), (LEAVES[1], SIDES[1][0])):
    block(shell, (0.56, y0, F), (IN, y1, F + 2.07), 'red', True)
block(shell, (0.56, HOLE[0], F + 2.07), (IN, HOLE[1], F + 2.11), 'red', True)
for y0, y1 in SIDES:
    block(shell, (0.56, y0, F), (IN, y1, F + 0.25), 'red', True)
# Sand that people bring in on their feet, thickest at the door.
for x, y, rx, ry, z in ((1.3, 3.1, 0.75, 0.95, 0.008), (2.4, 3.7, 0.6, 0.5, 0.010), (3.3, 2.1, 0.5, 0.45, 0.009), (1.3, 1.5, 0.4, 0.6, 0.011),
                        (3.3, 4.9, 0.4, 0.7, 0.012), (3.6, 0.6, 0.5, 0.4, 0.013)):
    shell.rect(2, F + z, (x - rx, y - ry), (x + rx, y + ry), 1, 'sq_sand', fit=True)
shell.make('ar_sq_room')

# ---------------------------------------------------------------------------------------------------------------- our furniture
m = flat.Model(p)


def round_(x, y, rings, colour, sides=8):
    """A round thing that stands: rings of (height, radius) from the bottom to the top."""
    at = lambda z, r, k: (x + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), z)
    for k in range(sides):
        middle = 2 * math.pi * (k + 0.5) / sides
        light = int(160 + 26 * math.cos(middle - 2.6))
        for (z0, r0), (z1, r1) in zip(rings, rings[1:]):
            m.face([at(z0, r0, k), at(z0, r0, k + 1), at(z1, r1, k + 1), at(z1, r1, k)], (math.cos(middle), math.sin(middle), (r0 - r1) * 4),
                   'sq_pal', swatch(colour), (light, light * 7 // 10))
    z, r = rings[-1]
    m.face([at(z, r, k) for k in range(sides)], (0, 0, 1), 'sq_pal', swatch(colour), (188, 130))


def ball(x, y, z, r, colour):
    round_(x, y, [(z + r - r * math.cos(a), max(r * math.sin(a), r * 0.3)) for a in np.linspace(0.3, math.pi - 0.3, 5)], colour, 7)


def prism(points, x0, x1, colour):
    """A flat convex shape in (y, z) that hangs on the back wall, from x0 (its front) to x1."""
    front = [(x0, y, z) for y, z in points]
    m.face(front, (-1, 0, 0), 'sq_pal', swatch(colour), (170, 118))
    middle = np.mean(points, 0)
    for i in range(len(points)):
        a, b = np.array(points[i]), np.array(points[(i + 1) % len(points)])
        n = np.array([b[1] - a[1], a[0] - b[0]])
        if n @ ((a + b) / 2 - middle) < 0:
            n = -n
        m.face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], (0, *n), 'sq_pal', swatch(colour), (130, 92))


# Three wetsuits on hangers, on a rail along the back wall.
block(m, (6.31, 0.0, F + 1.98), (6.34, 1.95, F + 2.01), 'steel')
for y, stripe in ((0.33, 'pink'), (0.99, 'teal'), (1.65, 'yellow')):
    z = F
    block(m, (6.31, y - 0.01, z + 1.86), (6.33, y + 0.01, z + 1.99), 'steel')
    block(m, (6.30, y - 0.17, z + 1.82), (6.34, y + 0.17, z + 1.85), 'wood')
    prism([(y - 0.13, z + 1.16), (y + 0.13, z + 1.16), (y + 0.18, z + 1.52), (y - 0.18, z + 1.52)], 6.28, 6.36, 'black')  # waist
    prism([(y - 0.18, z + 1.52), (y + 0.18, z + 1.52), (y + 0.21, z + 1.70), (y - 0.21, z + 1.70)], 6.27, 6.36, 'black')  # chest
    prism([(y - 0.21, z + 1.70), (y + 0.21, z + 1.70), (y + 0.08, z + 1.82), (y - 0.08, z + 1.82)], 6.27, 6.36, stripe)  # shoulders
    prism([(y - 0.17, z + 0.94), (y + 0.17, z + 0.94), (y + 0.13, z + 1.16), (y - 0.13, z + 1.16)], 6.28, 6.36, 'black')  # hips
    prism([(y - 0.065, z + 1.82), (y + 0.065, z + 1.82), (y + 0.055, z + 1.88), (y - 0.055, z + 1.88)], 6.27, 6.35, 'black')  # collar
    prism([(y - 0.006, z + 1.35), (y + 0.006, z + 1.35), (y + 0.006, z + 1.81), (y - 0.006, z + 1.81)], 6.262, 6.27, 'steel')  # zip
    for s in (-1, 1):
        prism([(y + s * 0.03, z + 0.95), (y + s * 0.17, z + 0.95), (y + s * 0.12, z + 0.28), (y + s * 0.055, z + 0.28)], 6.29, 6.36, 'black')
        prism([(y + s * 0.13, z + 0.94), (y + s * 0.17, z + 0.95), (y + s * 0.12, z + 0.45), (y + s * 0.10, z + 0.45)], 6.284, 6.29, stripe)
        prism([(y + s * 0.19, z + 1.72), (y + s * 0.12, z + 1.79), (y + s * 0.20, z + 1.40), (y + s * 0.27, z + 1.39)], 6.29, 6.35, stripe)
        prism([(y + s * 0.27, z + 1.39), (y + s * 0.20, z + 1.40), (y + s * 0.23, z + 1.06), (y + s * 0.28, z + 1.07)], 6.29, 6.35, 'black')
    prism([(y - 0.13, z + 1.24), (y - 0.13, z + 1.17), (y + 0.18, z + 1.50), (y + 0.18, z + 1.58)], 6.265, 6.28, stripe)  # the band
m.collide([(6.26, -0.05, F), (6.26, 1.98, F), (6.26, 1.98, F + 2.0), (6.26, -0.05, F + 2.0)], both=True)

# A board above the street door, so that the outside says what is sold here.
name = paper((512, 64), (28, 52, 96), 2, 2)
centred(ImageDraw.Draw(name), 512, 8, 'SURF BOARDS  WAX  WETSUITS', 42, (246, 200, 52))
p.texture('sq_outside', name)
front = flat.Model(p)
front.rect(0, OUT - 0.02, (HOLE[0], F + 2.33), (HOLE[1], F + 2.66), -1, 'sq_outside', solid=False, fit=True)
front.make('ar_sq_front').outside = True

# The rack with our three boards. The two other boards are those of the game.
for x in (1.78, 5.02):
    block(m, (x, Y0, F), (x + 0.07, 0.10, F + 1.25), 'dark')
for z in (0.02, 1.15):
    block(m, (1.85, Y0, F + z), (5.02, Y0 + 0.05, F + z + 0.08), 'wood')
block(m, (1.85, Y0, F), (5.02, 0.10, F + 0.05), 'dark')
HALF = ((0.0, 0.05), (0.08, 0.17), (0.25, 0.235), (0.8, 0.27), (1.35, 0.26), (1.8, 0.20), (2.05, 0.12), (2.22, 0.01))
for k, x in enumerate((3.40, 4.05, 4.68)):
    top = HALF[-1][0]
    for (z0, w0), (z1, w1) in zip(HALF, HALF[1:]):
        q = [(x - w0, -0.06, F + 0.05 + z0), (x + w0, -0.06, F + 0.05 + z0), (x + w1, -0.06, F + 0.05 + z1), (x - w1, -0.06, F + 0.05 + z1)]
        # A viewer looks to -y, so their left is +x.
        m.face(q, (0, 1, 0), 'sq_boards', lambda pts, x=x, k=k: np.stack([(k + 0.5 - (pts[:, 0] - x) / 0.56) / 3,
                                                                        1 - (pts[:, 2] - F - 0.05) / top], 1), (178, 122))
        for s in (-1, 1):
            m.face([(x + s * w0, -0.06, F + 0.05 + z0), (x + s * w1, -0.06, F + 0.05 + z1), (x + s * w1, -0.12, F + 0.05 + z1),
                    (x + s * w0, -0.12, F + 0.05 + z0)], (s, 0, 0), 'sq_pal', swatch('white'), (150, 104))
m.collide([(1.78, 0.11, F), (5.09, 0.11, F), (5.09, 0.11, F + 1.6), (1.78, 0.11, F + 1.6)], both=True)
for x in (1.78, 5.09):
    m.collide([(x, Y0, F), (x, 0.11, F), (x, 0.11, F + 1.6), (x, Y0, F + 1.6)], both=True)
m.rect(1, Y0 + 0.006, (1.9, F + 2.62), (4.9, F + 2.92), 1, 'sq_hire', fit=True)

# The bench where boards get their wax: two trestles. The board on it is one of the game.
for x in (2.75, 4.15):
    block(m, (x - 0.04, 1.02, F + 0.74), (x + 0.04, 1.50, F + 0.80), 'dark')
    for y in (1.04, 1.43):
        block(m, (x - 0.035, y, F), (x + 0.035, y + 0.05, F + 0.74), 'wood')
    block(m, (x - 0.02, 1.08, F + 0.25), (x + 0.02, 1.43, F + 0.29), 'wood')
m.collide([(2.2, 1.0, F), (4.7, 1.0, F), (4.7, 1.0, F + 0.9), (2.2, 1.0, F + 0.9)], both=True)
m.collide([(2.2, 1.52, F), (4.7, 1.52, F), (4.7, 1.52, F + 0.9), (2.2, 1.52, F + 0.9)], both=True)
for x in (2.2, 4.7):
    m.collide([(x, 1.0, F), (x, 1.52, F), (x, 1.52, F + 0.9), (x, 1.0, F + 0.9)], both=True)
block(m, (3.15, 1.13, F + 0.90), (3.27, 1.22, F + 0.95), 'white')  # a block of wax
block(m, (3.45, 1.28, F + 0.90), (3.62, 1.40, F + 0.94), 'yellow')  # a comb for the wax

# Boards in loud colours on the customers' side of the counter.
m.rect(0, 4.38 - 0.004, (3.50, F + 0.07), (6.30, F + 0.96), -1, 'sq_front', fit=True)

# The low cupboard behind the counter, with the grill, the blender and fruit.
block(m, (5.97, 3.55, F), (X1, 6.30, F + 0.86), 'teal', True)
block(m, (5.93, 3.52, F + 0.86), (X1, 6.33, F + 0.91), 'cream', True)
for y in (4.22, 4.91, 5.60):
    block(m, (5.955, y, F + 0.08), (5.97, y + 0.015, F + 0.82), 'white')
for y in (3.89, 4.57, 5.26, 5.95):
    block(m, (5.935, y - 0.09, F + 0.66), (5.955, y + 0.09, F + 0.69), 'steel')
TOP = F + 0.91
block(m, (6.00, 3.65, TOP), (6.36, 4.35, TOP + 0.09), 'steel')  # the grill
block(m, (6.03, 3.69, TOP + 0.09), (6.33, 4.31, TOP + 0.105), 'black')
for x, y in ((6.18, 3.84), (6.14, 4.03), (6.20, 4.20)):
    round_(x, y, [(TOP + 0.105, 0.065), (TOP + 0.135, 0.06)], 'brown')  # patties on the grill
round_(6.18, 4.70, [(TOP, 0.10), (TOP + 0.12, 0.075)], 'coral')  # the blender
round_(6.18, 4.70, [(TOP + 0.12, 0.055), (TOP + 0.36, 0.085)], 'pink')
round_(6.18, 4.70, [(TOP + 0.36, 0.09), (TOP + 0.40, 0.05)], 'black')
round_(6.14, 5.10, [(TOP, 0.09), (TOP + 0.08, 0.19)], 'wood', 10)  # a bowl of fruit
for x, y, z, colour in ((6.08, 5.03, 0.05, 'orange'), (6.20, 5.04, 0.05, 'lime'), (6.15, 5.17, 0.05, 'orange'), (6.05, 5.15, 0.05, 'yellow'),
                        (6.12, 5.09, 0.12, 'orange')):
    ball(x, y, TOP + z, 0.06, colour)
for k, (y, colour) in enumerate(((5.36, 'white'), (5.45, 'yellow'), (5.54, 'white'))):
    round_(5.99, y, [(TOP, 0.03), (TOP + 0.13, 0.042)], colour)  # cups

round_(3.05, 3.55, [(CZ - 0.48, 0.001), (CZ - 0.48, 0.12), (CZ - 0.44, 0.18), (CZ - 0.26, 0.16), (CZ - 0.20, 0.06)], 'black', 10)  # the motor of the fan
round_(3.05, 3.55, [(CZ - 0.20, 0.02), (CZ, 0.02)], 'black', 6)

# The shelf with sun cream and wax, at the front north of the door.
for z in (0.95, 1.38, 1.81):
    block(m, (IN, 4.75, F + z), (IN + 0.20, 6.05, F + z + 0.03), 'wood')
for y in (4.75, 6.02):
    block(m, (IN, y, F + 0.95), (IN + 0.20, y + 0.03, F + 1.84), 'dark')


def labelled(low, high, k, side):
    block(m, low, high, side)
    m.face([(high[0] + 0.002, low[1], low[2]), (high[0] + 0.002, high[1], low[2]), (high[0] + 0.002, high[1], high[2]),
            (high[0] + 0.002, low[1], high[2])], (1, 0, 0), 'sq_labels',
           lambda pts: np.stack([(k + (pts[:, 1] - low[1]) / (high[1] - low[1])) / 2, (high[2] - pts[:, 2]) / (high[2] - low[2])], 1))


for i, y in enumerate((4.83, 5.00, 5.17, 5.38, 5.62, 5.80)):
    labelled((IN + 0.05, y, F + 1.41), (IN + 0.12, y + 0.11, F + 1.66), 0, 'orange')
for y in (4.84, 5.06, 5.28, 5.60, 5.82):
    labelled((IN + 0.05, y, F + 0.98), (IN + 0.14, y + 0.15, F + 1.12), 1, 'white')
for y, colours in ((4.90, ('teal', 'white', 'teal')), (5.30, ('pink', 'yellow', 'pink')), (5.70, ('yellow', 'coral', 'white'))):  # folded T-shirts
    for k, colour in enumerate(colours):
        block(m, (IN + 0.02 + 0.004 * k, y - 0.02 + 0.008 * k, F + 1.84 + 0.032 * k), (IN + 0.19, y + 0.24 - 0.008 * k, F + 1.868 + 0.032 * k), colour)

# The notice board, and the keys that somebody found, on a nail under their note.
block(m, (IN, -0.06, F + 1.02), (IN + 0.025, 1.74, F + 2.12), 'dark')
m.rect(0, IN + 0.031, (-0.01, F + 1.07), (1.69, F + 2.07), 1, 'sq_notes', fit=True)
# The keys on their float, which the note speaks of: a cork ball, a ring and two keys with round bows and a toothed end.
ball(4.57, 4.55, F + 1.04, 0.035, 'red')
for dx, dy, w, h in ((0.04, -0.022, 0.044, 0.006), (0.04, 0.016, 0.044, 0.006), (0.04, -0.022, 0.006, 0.044),
                     (0.078, -0.022, 0.006, 0.044)):  # the ring
    block(m, (4.57 + dx, 4.55 + dy, F + 1.04), (4.57 + dx + w, 4.55 + dy + h, F + 1.047), 'steel')
for dy in (-0.022, 0.014):
    round_(4.665, 4.55 + dy, [(F + 1.04, 0.015), (F + 1.048, 0.015)], 'steel')  # the bow of a key
    block(m, (4.675, 4.546 + dy, F + 1.04), (4.735, 4.554 + dy, F + 1.046), 'steel')
    for x in (4.712, 4.727):
        block(m, (x, 4.554 + dy, F + 1.04), (x + 0.008, 4.564 + dy, F + 1.046), 'steel')

# The menu on the back wall, above the cupboard.
block(m, (X1 - 0.03, 3.60, F + 1.52), (X1, 6.24, F + 2.54), 'dark')
m.rect(0, X1 - 0.036, (3.66, F + 1.57), (6.18, F + 2.49), -1, 'sq_menu', fit=True)
# A photo of the pier from the sea, taken in the game, on the north wall above the table.
PHOTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'pier.png')
if not os.path.exists(PHOTO):
    os.makedirs(os.path.dirname(PHOTO), exist_ok=True)
    pictures.photo((300.0, -2110.0, 35.0), (385.0, -1985.0, 14.0), (512, 320), radius=420, lod=True).save(PHOTO)
p.texture('sq_pier', Image.open(PHOTO).convert('RGB').resize((512, 256), Image.LANCZOS))
block(m, (1.15, Y1 - 0.03, F + 1.32), (2.45, Y1, F + 2.18), 'coral')
block(m, (1.19, Y1 - 0.035, F + 1.36), (2.41, Y1 - 0.03, F + 2.14), 'white')
m.rect(1, Y1 - 0.038, (1.24, F + 1.41), (2.36, F + 2.09), -1, 'sq_pier', fit=True)

# A round life ring on the north wall.
for i in range(12):
    a, b = math.radians(30 * i), math.radians(30 * (i + 1))
    ring = [(4.05 + r * math.cos(t), F + 1.75 + r * math.sin(t)) for r, t in ((0.22, a), (0.36, a), (0.36, b), (0.22, b))]
    m.face([(x, Y1 - 0.07, z) for x, z in ring], (0, -1, 0), 'sq_pal', swatch('coral' if i % 4 < 2 else 'white'), (178, 122))
    for r, out in ((0.36, 1), (0.22, -1)):
        u, v = (4.05 + r * math.cos(a), F + 1.75 + r * math.sin(a)), (4.05 + r * math.cos(b), F + 1.75 + r * math.sin(b))
        m.face([(u[0], Y1 - 0.07, u[1]), (v[0], Y1 - 0.07, v[1]), (v[0], Y1, v[1]), (u[0], Y1, u[1])],
               (out * math.cos((a + b) / 2), 0, out * math.sin((a + b) / 2)), 'sq_pal', swatch('red'), (130, 92))
m.make('ar_sq_things')


# ---------------------------------------------------------------------------------------------------- things of the game
def game(number, x, y, z, spin=0, name=None):
    """A model of the game with the middle of its plan at (x, y) and its lowest point at z, turned counter-clockwise by spin."""
    model, archive = assets.models()[number][:2]
    thing = scene.Thing(model, archive, (0, 0, 0), sets.turn(spin) @ p.building.rows, number=number)
    v = np.vstack([p.building.local(thing.world(q.v) + p.building.position) for q in thing.parts])
    low, high = v.min(0), v.max(0)
    thing.position = local(x - (low[0] + high[0]) / 2, y - (low[1] + high[1]) / 2, z - low[2])
    p.room.append(thing)
    return thing


# The backs of these chairs are at +y of the model, so they look to -y (270 degrees).
TABLE = (1.80, 6.75)
game(2644, *TABLE, F)
game(2121, TABLE[0] - 0.75, TABLE[1], F, spin=90)  # looks east, at the table
game(2121, TABLE[0] + 0.75, TABLE[1], F, spin=-90)  # looks west, at the table
game(2601, TABLE[0] - 0.22, TABLE[1] + 0.05, F + 0.84)
game(2601, TABLE[0] + 0.25, TABLE[1] - 0.15, F + 0.84)
game(2405, 2.15, -0.09, F + 0.05, spin=180)
game(2406, 2.78, -0.09, F + 0.05, spin=180)
game(2410, 3.45, 1.26, F + 0.80)
game(1989, 5.88, 6.90, F, spin=-90)  # the drinks cooler, its glass door to the west
game(2425, 6.09, 5.72, TOP, spin=-90)  # the juice machine, its front to the clerk
radio = game(2226, 4.70, 5.30, F + 1.04, spin=-90)
fan = p.model(game(1661, 3.05, 3.55, CZ - 0.49))
moving.turn(p, fan, 'z', 200, hours=(9, 21))

sets.counter(p, (5.00, 4.90, F), 180, width=2.8, front='cj_wood1', front_colour=(225, 200, 170), style='plain', items=('jar',), seed=11)
sets.stools(p, (4.38, 4.80, F), 180, count=3, spacing=0.72, seed=12)
sets.ceiling_lamps(p, (3.1, 3.6, F), 90, ceiling=3.0, columns=2, rows=2, spacing=(3.6, 3.6), style='shade', colour=(255, 230, 190), seed=13)
# ---------------------------------------------------------------------------------------------------- the building
parts = [cut.part(q, (0.3, HOLE[0], DECK - 0.1), (0.8, HOLE[1], HEAD)) for q in p.building.parts]
solid = cut.collision(p.building.collision, (0.3, HOLE[0], DECK - 0.1), (0.8, HOLE[1], HEAD))
solid = cut.collision(solid, (0.52, Y0 - 0.04, DECK - 0.1), (X1 + 0.04, Y1 + 0.04, CZ + 0.05))
p.change_building(parts, solid)

for y, turned in ((LEAVES[0] - 0.03, 90), (LEAVES[1] + 0.03, 270)):
    p.door('shop_narrow', (DOOR_X, y, F), turned)
panes = flat.Model(p)
for y0, y1, z0, z1 in [(a, b, F + 0.25, F + 2.07) for a, b in SIDES] + [(*HOLE, F + 2.11, HEAD)]:
    panes.rect(0, DOOR_X - 0.004, (y0, z0), (y1, z1), -1, flat.GLASS)
    panes.rect(0, DOOR_X + 0.004, (y0, z0), (y1, z1), 1, flat.GLASS)
    panes.collide(np.array([(DOOR_X, y0, z0), (DOOR_X, y1, z0), (DOOR_X, y1, z1), (DOOR_X, y0, z1)]), both=True)
panes.make('ar_sq_panes')

p.opening((OUT, LEAVES[0], DECK - 0.02), (IN, LEAVES[1], F + 2.07), axis=0)
for y0, y1 in SIDES:  # their red lower panels reach down to the deck
    p.opening((OUT, y0, DECK - 0.02), (IN, y1, F + 2.07), axis=0)
p.opening((OUT, HOLE[0], F + 2.11), (IN, HOLE[1], HEAD), axis=0)

# ---------------------------------------------------------------------------------------------------- people and music
music.add(p, 'radio', (4.55, 5.30, F + 1.2), 'Bounce FM', hours=(9, 21), volume=0.45, reach=14)

CLERK, PAY = (5.48, 4.90), (3.45, 4.90)
NODES = [(-3.0, DOOR_Y), (1.7, DOOR_Y), (3.45, 3.3), PAY, (3.45, 2.0), (5.35, 2.1)]
LINKS = '1-2,2-3,3-4,3-5,2-5,5-6,3-6'
EXITS = [(-0.8, -16.0), (-0.8, 20.0)]
SPOTS = [(4, heading(1, 0)), (5, heading(0, -1)), (6, heading(1, -0.4))]


def node(q):
    return '%.2f,%.2f,%.2f' % tuple(local(q[0], q[1], F + 1.0))


low, high = local(IN - 0.15, Y0, F - 0.5), local(X1, Y1, CZ + 0.3)
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*low, *high)
p.zone_numbers = 'Rotation=0'
p.ini = '''[Indoor.SurfSnacksSantaMaria]
Box=%s
Rotation=0
Name=X7_11D
Sky=4
Windows=1

[Shop.SurfSnacksSantaMaria]
Center=%s
PickRadius=30
Max=2
Interval=15,40
Clerk=97, %.2f,%.2f,%.2f, %d
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %d
''' % (box, node((3.0, 3.6)), *local(*CLERK, F + 1.0), heading(-1, 0), node(EXITS[0]), node(EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, h) for i, (n, h) in enumerate(SPOTS)), heading(1, 0))
# Inside already: a woman with her drink at the table, and a man who cannot choose a board. PED, SEAT_idle holds the body half
# a metre behind the point of the person.
CROWD = [(138, (TABLE[0] - 0.75 + 0.5, TABLE[1]), heading(1, 0), 'PED, SEAT_idle'),
         (18, (3.3, 0.55), heading(0, -1), 'COP_AMBIENT, Coplook_think')]
p.ini += '\n[Crowd.SurfSnacksSantaMaria]\nCenter=%s\n' % node((3.0, 3.6)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), h, i + 1, anim)
    for i, (model, at, h, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- what must work
p.explain('sq_sand is see-through', 'these are loose grains of sand that lie on the solid floor')
p.explain('man_clnfn_blde is see-through', 'these are the blades of the ceiling fan, far above the floor')
p.street = local(-3.5, DOOR_Y, DECK + 0.4)
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'inside the door': (1.4, DOOR_Y), 'in front of the seller': PAY, 'behind the counter': CLERK, 'table': (1.8, 5.7),
    'boards': (3.45, 2.0), 'between rack and bench': (3.3, 0.55), 'wetsuits': (5.6, 1.0), 'notice board': (1.4, 0.8),
    'sun cream': (1.4, 5.3)}.items()}
EYES = [local(x, y, F + 1.7) for x, y in ((1.3, DOOR_Y), (3.2, DOOR_Y), (3.2, 6.6), (3.3, 0.55), (5.6, 1.4), (5.5, 4.9), (1.4, 0.7),
                                            (1.5, 5.2), (5.0, 7.0))]


def look(eye, target, size=(1600, 1000), fov=75, things=None, **kw):
    return scene.picture(things or p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    """The street front, the room from above and from inside."""
    out = Image.new('RGB', (1600, 900))
    out.paste(look((-10.0, 6.5, -0.2), (0.6, 3.6, -1.2), (800, 450), 60), (0, 0))
    out.paste(look((3.5, 3.6, 7.5), (3.5, 3.61, F), (800, 450), 72, cut=p.building.position[2] + CZ - 0.45), (800, 0))
    out.paste(look((0.9, 2.2, F + 1.9), (6.0, 4.8, F + 0.8), (800, 450), 90), (0, 450))
    out.paste(look((1.0, 4.4, F + 1.9), (5.5, 0.4, F + 0.8), (800, 450), 90), (800, 450))
    path = os.path.join(p.save(), 'progress.png')
    out.save(path + '.new.png')
    os.replace(path + '.new.png', path)


VIEWS = {'front': ((-9.0, 3.2, -0.6), (0.6, 3.2, -1.3), 60), 'door': ((-2.2, 2.0, F + 1.7), (3.0, 4.0, F + 1.0), 75),
         'counter': ((1.2, 3.0, F + 1.7), (5.8, 5.2, F + 1.0), 80), 'clerk': ((5.7, 3.2, F + 2.3), (4.4, 5.5, F + 0.8), 85),
         'table': ((3.6, 4.6, F + 1.8), (1.2, 7.0, F + 0.7), 75), 'table_side': ((1.8, 4.6, F + 1.2), (1.8, 6.8, F + 0.7), 70),
         'boards': ((1.6, 3.2, F + 1.7), (4.0, -0.2, F + 0.9), 80), 'wetsuits': ((3.8, 2.9, F + 1.7), (6.4, 0.7, F + 1.1), 70),
         'notices': ((2.4, 1.0, F + 1.6), (0.6, 0.8, F + 1.5), 70), 'shelf': ((2.4, 5.0, F + 1.6), (0.6, 5.4, F + 1.3), 70),
         'out': ((4.6, 3.0, F + 1.7), (0.6, 3.2, F + 1.0), 75), 'back_bar': ((3.6, 4.9, F + 2.0), (6.4, 4.9, F + 1.3), 75)}


def sheet():
    folder = os.path.join(p.save(), 'views')
    os.makedirs(folder, exist_ok=True)
    for name, (eye, target, fov) in VIEWS.items():
        look(eye, target, fov=fov).save(os.path.join(folder, name + '.png'))
    look((3.5, 3.6, 9.0), (3.5, 3.61, F), fov=60, cut=p.building.position[2] + CZ - 0.45).save(os.path.join(folder, 'above.png'))
    look((3.5, 3.6, 9.0), (3.5, 3.61, F), fov=60, cut=p.building.position[2] + F + 1.2, collision=True).save(os.path.join(folder, 'collision.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print(p.save())
    progress()
    sheet()
