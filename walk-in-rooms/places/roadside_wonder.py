"""The Wonder: a roadside attraction in the empty barn above the highway of Tierra Robada.

Painted boards by the road promise a lot for 50 cents. Dell Pruitt sells the tickets. A corridor shows four small wonders, and
behind a curtain stands the great one: a ball of string that has been growing since 1947. The way out leads through the gift shop.
In the back is Dell's kitchen, where every shelf holds sorted string. The first line of the logbook, a letter on the kitchen wall and
an old X-ray film tell what the ball was wound around.

The barn was open at both gable ends, so people could walk through it. Both openings are boarded up now, each with a real door,
so the way through stays: the front door, the gift shop, the kitchen and the back door."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import dff
import film
import music
import pictures
import scene
import sets
import textures
import txd
from flat import GLASS, Model
from place import Place

p = Place('RoadsideWonder', 'des_weebarn1_', (-1508.6, 1975.4), 100360)
B = p.building
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'RoadsideWonder')
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)

# The frame of the building is the frame of the world. The ground is at z 0, the front is the gable at -y.
F = 0.06                                  # floor
H = 3.3                                   # top of the partitions, under the eaves of 3.45 m
X0, X1, Y0, Y1 = -5.68, 5.68, -4.3, 4.305   # inner faces of the outer walls
FRONT_OUT, BACK_OUT = -4.49, 4.508
GAP = (-0.617, 3.797, 3.258, 3.289)       # the old openings of the barn: from x, to x, top at the left and at the right
FRONT_DOOR = (1.62, 2.51)                 # x
BACK_DOOR = (1.62, 2.51)
TOP = F + 2.07
P1 = 0.9                                  # the wall between the show and the east rooms, x 0.9 to 1.0
P2 = -2.4                                 # the wall between the corridor and the room of the Wonder, y -2.4 to -2.3
P3 = 0.3                                  # the wall between gift shop and kitchen, y 0.3 to 0.4
TURNSTILE = (-4.25, -3.05)                # y, the way into the corridor through P1
EXIT = (-1.75, -0.6)                      # y, the way out of the room of the Wonder through P1
CURTAIN = (-5.55, -4.05)                  # x, the way into the room of the Wonder through P2
KITCHEN_DOOR = (3.95, 4.84)               # x, in P3
IN0, IN1, INX0, INX1 = -4.27, 4.27, -5.58, 5.58    # the faces of our lining, on the barn's own walls
BALL = np.array((-2.5, 1.35, F))
R = 1.2                                   # the ball is 2.4 m high and more
ROPE = 1.75


def at(x, y, z):
    return p.world((x, y, z))[0]


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('des_woodslats2', B.archive), ('des_ghotwood1', B.archive), ('floorboard256128', 'pirateship01'),
                      ('cj_wood5', 'cj_office'), ('cj_wood1', 'contachou1_lae2')):
    p.texture(name, like=(archive, name))

COLOURS = dict(black=(34, 30, 28), steel=(168, 172, 178), dark_steel=(98, 102, 108), gold=(190, 152, 62), red=(122, 28, 30),
               deepred=(80, 16, 22), potato=(176, 140, 90), spot=(112, 82, 52), brass=(170, 134, 74), white=(222, 218, 206),
               cream=(226, 212, 172), green=(70, 92, 62), paper=(214, 200, 166), rope=(132, 30, 36), wood=(104, 70, 44), glow=(255, 244, 204))
NAMES = list(COLOURS)
pal = Image.new('RGB', (128, 128))
for i, name in enumerate(NAMES):
    pal.paste(COLOURS[name], (32 * (i % 4), 32 * (i // 4), 32 * (i % 4) + 32, 32 * (i // 4) + 32))
p.texture('rw_pal', pal, plain=True)


def swatch(name):
    i = NAMES.index(name)
    u, v = (i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4
    return lambda pts: np.tile((u, v), (len(pts), 1))


BROWNS = ((196, 160, 112), (170, 130, 84), (140, 102, 64), (112, 80, 50), (208, 180, 136), (154, 112, 70), (125, 96, 68), (184, 142, 92))


def cord(d, points, colour, width, size):
    """One piece of string along some points: a shadow, the round body with its light side, and the marks of the twist. It is drawn
    again beside each border, so that the picture repeats without a seam."""
    shade = lambda k: tuple(min(255, int(c * k)) for c in colour)
    low, high = points.min(0) - width - 4, points.max(0) + width + 4
    for shift in ((dx, dy) for dx in (-size, 0, size) for dy in (-size, 0, size)):
        if ((low + shift) > size).any() or ((high + shift) < 0).any():
            continue
        line = [tuple(q) for q in points + shift]
        d.line(line, fill=shade(0.34), width=width + 4, joint='curve')
        d.line(line, fill=shade(0.80), width=width, joint='curve')
        d.line(line, fill=shade(1.06), width=max(2, width * 2 // 3), joint='curve')
        d.line(line, fill=shade(1.24), width=max(1, width // 4), joint='curve')
        for q0, q1 in zip(points + shift, points[1:] + shift):
            along = (q1 - q0) / max(np.linalg.norm(q1 - q0), 1e-6)
            slant = (along + (-along[1], along[0])) * width * 0.34
            for u in np.arange(0, np.linalg.norm(q1 - q0), width * 0.95):
                m = q0 + along * u
                d.line((*(m - slant), *(m + slant)), fill=shade(0.62), width=2)


def string_picture(size=1024, seed=5):
    """A ball of string from close by: piece over piece, in every direction, each one bent around the ball."""
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (size, size), (84, 58, 36))
    d = ImageDraw.Draw(im)
    for k in range(520):
        angle = rng.uniform(0, math.pi)
        along = np.array((math.cos(angle), math.sin(angle)))
        across = np.array((-along[1], along[0]))
        middle = rng.uniform(0, size, 2)
        half = rng.uniform(130, 340)
        bend = rng.uniform(-75, 75)
        base = np.array(BROWNS[rng.integers(len(BROWNS))])
        width = int(rng.integers(8, 13))
        for j in range(1 + int(rng.integers(0, 3))):
            points = np.array([middle + across * (j * (width + 3.0) + bend * (1 - q * q)) + along * half * q for q in np.linspace(-1, 1, 13)])
            cord(d, points, base, width, size)
    return im


p.texture('rw_string', string_picture(), plain=True)

# Twine of four kinds side by side, for loose ends and for the sorted string: brown, white, red, blue.
KINDS = ((172, 130, 84), (226, 218, 196), (158, 42, 38), (60, 92, 140))


def twine_picture():
    im = Image.new('RGB', (256, 256))
    d = ImageDraw.Draw(im)
    for k, colour in enumerate(KINDS):
        x = 64 * k
        d.rectangle((x, 0, x + 63, 255), fill=tuple(int(c * 0.55) for c in colour))
        for y in range(-64, 256, 9):
            d.line((x, y + 22, x + 63, y), fill=colour, width=6)
            d.line((x, y + 21, x + 63, y - 1), fill=tuple(min(255, int(c * 1.18)) for c in colour), width=2)
    return im


p.texture('rw_twine', twine_picture(), plain=True)


def twine(kind, repeat_along=1.0, points=None, axis=2):
    """uv inside one of the four strips."""
    def mapping(pts):
        u = (kind + 0.5) / 4 + ((pts[:, 0] + pts[:, 1]) * 2.2 % 0.2 - 0.1) / 4
        return np.stack([u, pts[:, axis] * repeat_along], 1)
    return mapping


INK, PAPER, DARKRED, CREAM, GOLD = (38, 32, 28), (232, 226, 206), (146, 34, 24), (236, 222, 180), (232, 188, 80)


def text(d, xy, words, size, colour, face, width, anchor='mm'):
    while d.textlength(words, font=font(size, face)) > width:
        size -= 1
    d.text(xy, words, font=font(size, face), fill=colour, anchor=anchor)


def board(w, h, ground, lines, edge=None, face='arialbd'):
    """lines: (y as a share, words, letter height as a share, colour)."""
    im = Image.new('RGB', (w, h), ground)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((6, 6, w - 7, h - 7), outline=edge, width=max(3, h // 40))
    for y, words, tall, colour in lines:
        text(d, (w / 2, y * h), words, int(tall * h), colour, face, w * 0.88)
    return im


WOOD = txd.decode(txd.find(B.archive, 'des_woodslats2')).convert('RGB').resize((512, 512))


def painted(w, h, ground, lines, seed=1):
    """Letters painted on old boards. The paint has come off here and there."""
    wood = WOOD.resize((w, w)).crop((0, 0, w, h))
    im = Image.blend(wood, Image.new('RGB', (w, h), ground), 0.78)
    d = ImageDraw.Draw(im)
    for y, words, tall, colour in lines:
        text(d, (w / 2 + 3, y * h + 3), words, int(tall * h), (36, 22, 16), 'impact', w * 0.9)
        text(d, (w / 2, y * h), words, int(tall * h), colour, 'impact', w * 0.9)
    rng = np.random.default_rng(seed)
    worn = np.asarray(wood.resize((w, h)))
    mask = np.zeros((h, w), bool)
    for _ in range(w * h // 900):
        x, y = rng.integers(0, w - 14), rng.integers(0, h - 4)
        mask[y:y + rng.integers(1, 4), x:x + rng.integers(3, 14)] = True
    a = np.asarray(im).copy()
    a[mask] = worn[mask]
    return Image.fromarray(a)


# The signs and papers inside are parts of one picture.
ATLAS = Image.new('RGB', (1024, 1024), (120, 100, 80))
CELLS = {}


def cell(name, box, picture):
    x, y, w, h = box
    ATLAS.paste(picture.convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
    CELLS[name] = ((x + 0.5) / 1024, (y + 0.5) / 1024, (x + w - 0.5) / 1024, (y + h - 0.5) / 1024)


RED_GROUND, BLUE_GROUND = (132, 36, 28), (36, 58, 92)
cell('tickets', (0, 0, 320, 80), painted(320, 80, RED_GROUND, [(0.5, 'TICKETS  50\xa2', .62, CREAM)]))
cell('rules', (320, 0, 192, 224), board(192, 224, PAPER, [(0.16, 'ADMISSION', .13, DARKRED), (0.36, 'Adults 50\xa2', .11, INK),
                                                          (0.52, 'Children 50\xa2', .11, INK), (0.68, 'Dogs free', .11, INK), (0.86, 'No refunds.', .11, DARKRED)], DARKRED))
cell('wonder', (512, 0, 512, 128), board(512, 128, (84, 16, 22), [(0.5, 'THE  WONDER', .66, GOLD)], GOLD, 'impact'))
cell('exit', (0, 80, 320, 112), board(320, 112, (232, 226, 206), [(0.32, 'EXIT', .42, DARKRED), (0.74, 'through the Gift Shop', .24, INK)], DARKRED, 'impact'))


def label(lines, w=256, h=150):
    return board(w, h, (238, 230, 204), [(y, words, tall, DARKRED if i == 0 else INK) for i, (y, words, tall) in enumerate(lines)], INK, 'georgiab')


cell('potato', (0, 224, 256, 150), label([(0.20, 'THE GOVERNOR POTATO', .15), (0.48, 'Dug up 1986.', .12), (0.66, 'Likeness confirmed', .12), (0.83, 'by two neighbors.', .12)]))
cell('spoon', (256, 224, 256, 150), label([(0.20, 'SPOON', .17), (0.48, 'Second largest', .13), (0.66, 'in the county.', .13), (0.85, 'The largest would not come.', .10)]))
cell('air', (512, 224, 256, 150), label([(0.20, 'AIR OF 1928', .17), (0.48, 'Sealed by E. Pruitt,', .12), (0.66, 'June 1928.', .12), (0.85, 'Do not open.', .12)]))
cell('coin', (768, 224, 256, 150), label([(0.20, 'TWO-HEADED COIN', .15), (0.48, 'One head is shown.', .13), (0.68, 'The other one', .13), (0.85, 'is underneath.', .13)]))
cell('jar', (512, 128, 96, 96), board(96, 96, (222, 208, 168), [(0.28, 'AIR', .28, INK), (0.66, '1928', .34, DARKRED)], INK, 'georgiab'))
cell('pull', (608, 128, 96, 96), board(96, 96, PAPER, [(0.22, 'PLEASE', .18, INK), (0.50, 'DO NOT', .18, DARKRED), (0.78, 'PULL', .24, DARKRED)], DARKRED))
cell('knot', (0, 374, 384, 200), board(384, 200, (238, 230, 204), [(0.24, 'ADD YOUR PIECE', .24, DARKRED), (0.56, 'Make it grow.', .17, INK),
                                                                  (0.80, 'Square knots only.', .15, INK)], DARKRED, 'georgiab'))
cell('small', (384, 374, 256, 80), painted(256, 80, BLUE_GROUND, [(0.5, 'LITTLE WONDERS  $1', .56, CREAM)], 4))
cell('cards', (640, 374, 192, 80), painted(192, 80, BLUE_GROUND, [(0.5, 'CARDS  10\xa2', .58, CREAM)], 6))
cell('private', (832, 374, 192, 64), board(192, 64, INK, [(0.5, 'PRIVATE', .62, CREAM)], CREAM))


def pennant():
    im = Image.new('RGB', (256, 96), (84, 16, 22))
    d = ImageDraw.Draw(im)
    text(d, (68, 37), 'I SAW THE', 22, CREAM, 'impact', 112)       # both lines stay inside the slanted edges
    text(d, (68, 61), 'WONDER', 26, GOLD, 'impact', 112)
    return im


cell('pennant', (640, 456, 256, 96), pennant())


def logbook():
    """Two pages with a line for each year since 1947. Dell weighs on the first Sunday of June."""
    im = Image.new('RGB', (640, 448), (232, 222, 192))
    d = ImageDraw.Draw(im)
    d.line((320, 0, 320, 448), fill=(150, 130, 100), width=5)
    years = list(range(1947, 1993))
    pounds = [round(6412 * ((k + 0.02) / 45.02) ** 1.55) for k in range(len(years))]
    for side, x in ((0, 8), (1, 330)):
        text(d, (x + 150, 18), 'YEAR      WEIGHT        LENGTH', 19, DARKRED, 'arialbd', 290)
        for row, i in enumerate(range(side * 23, side * 23 + 23)):
            y = 42 + row * 17.4
            weight, length = '%d lb' % pounds[i], '{:,} ft'.format(pounds[i] * 496)
            if i == 0:
                weight, length = '2 oz', '40 ft'
            d.line((x, y + 9, x + 300, y + 9), fill=(170, 184, 200), width=1)
            for dx, words in ((4, str(years[i])), (84, weight), (190, length)):
                d.text((x + dx, y), words, font=font(17, 'Inkfree'), fill=(30, 40, 90), anchor='lm')
    d.rectangle((88, 42 - 9, 318, 42 + 9), fill=(232, 222, 192))
    text(d, (200, 42), 'began 3 June, round hers', 17, (30, 40, 90), 'Inkfree', 228)
    return im


cell('log', (0, 576, 640, 448), logbook())


def letter():
    im = board(256, 320, (226, 216, 186), [], None)
    d = ImageDraw.Draw(im)
    lines = ['June 2, 1947', '', 'Dell,', 'I cannot.', 'Here is your ring', 'back. I am on the', 'morning bus to', 'San Fierro.', 'Please do not', 'keep this.',
             '', '          June']
    for i, words in enumerate(lines):
        d.text((24, 30 + 23 * i), words, font=font(21, 'Inkfree'), fill=(34, 40, 80), anchor='lm')
    d.line((0, 108, 256, 112), fill=(196, 184, 152), width=2)
    d.line((0, 216, 256, 212), fill=(196, 184, 152), width=2)
    return im


cell('letter', (640, 576, 192, 240), letter())


def xray():
    """A film of the ball against the light: a great many faint lines, and one small ring in the middle."""
    rng = np.random.default_rng(11)
    base = Image.new('L', (384, 384), 14)
    for radius in range(168, 8, -8):
        layer = Image.new('L', (384, 384), 0)
        d = ImageDraw.Draw(layer)
        d.ellipse((192 - radius, 192 - radius, 192 + radius, 192 + radius), fill=5)
        base = Image.fromarray(np.clip(np.asarray(base, int) + np.asarray(layer, int), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(base)
    for _ in range(700):
        a = rng.uniform(0, 6.3)
        r = 166 * math.sqrt(rng.uniform(0, 1))
        x, y = 192 + r * math.cos(a), 192 + r * math.sin(a)
        b = rng.uniform(0, 3.14)
        half = min(rng.uniform(12, 46), 168 - r + 8)
        d.line((x - half * math.cos(b), y - half * math.sin(b), x + half * math.cos(b), y + half * math.sin(b)), fill=int(rng.uniform(80, 135)), width=1)
    d.ellipse((176, 180, 208, 212), outline=252, width=6)
    d.ellipse((187, 173, 197, 184), fill=255)
    im = base.convert('RGB')
    d = ImageDraw.Draw(im)
    d.text((14, 16), 'TIERRA ROBADA ANIMAL HOSPITAL', font=font(17), fill=(206, 216, 220), anchor='lm')
    d.text((14, 368), '1979   PRUITT, ball   36 views', font=font(17), fill=(206, 216, 220), anchor='lm')
    return im


cell('xray', (832, 576, 192, 192), xray())


def card_note(words, w=192, h=72, colour=(236, 226, 190)):
    return board(w, h, colour, [(0.5, words, .46, INK)], None, 'Inkfree')


for i, words in enumerate(('UNDER 1 FOOT', '1 TO 5 FEET', 'GOOD PIECES', 'TOO SHORT TO USE', 'STILL KNOTTED', 'FROM PARCELS')):
    cell('bin%d' % i, (640 + 192 * (i % 2), 816 + 69 * (i // 2), 192, 69), card_note(words, 192, 69))
cell('note', (704, 128, 134, 96), board(192, 138, (236, 226, 190), [(0.22, 'Dr. Hale did it', .17, INK), (0.44, 'for two postcards.', .16, INK),
                                                                      (0.70, 'It is still', .17, INK), (0.88, 'in there.', .17, INK)], None, 'Inkfree'))

# The boards by the road and the signs on the barn.
BOARDS = Image.new('RGB', (1024, 1024), (90, 70, 50))
SIGN_CELLS = {}


def sign_cell(name, box, picture):
    x, y, w, h = box
    BOARDS.paste(picture, (x, y))
    SIGN_CELLS[name] = ((x + 0.5) / 1024, (y + 0.5) / 1024, (x + w - 0.5) / 1024, (y + h - 0.5) / 1024)


sign_cell('one', (0, 0, 512, 320), painted(512, 320, RED_GROUND, [(0.24, 'SEE THE WONDER', .27, CREAM), (0.55, '50 CENTS', .31, GOLD),
                                                                  (0.82, 'UP THE HILL', .17, CREAM)], 2))
sign_cell('two', (512, 0, 512, 320), painted(512, 320, BLUE_GROUND, [(0.23, 'SCIENTISTS CANNOT', .21, CREAM), (0.48, 'EXPLAIN IT', .27, GOLD),
                                                                     (0.80, '(Nobody has come to try.)', .13, CREAM)], 3))
sign_cell('three', (0, 320, 512, 320), painted(512, 320, (46, 82, 50), [(0.22, 'IT IS STILL', .24, CREAM), (0.50, 'GROWING!', .34, GOLD),
                                                                       (0.82, '100 YARDS', .17, CREAM)], 8))
sign_cell('wall', (0, 640, 1024, 256), painted(1024, 256, RED_GROUND, [(0.34, 'SEE THE WONDER', .52, CREAM), (0.76, 'NOTHING LIKE IT IN THE COUNTY', .22, GOLD)], 9))
sign_cell('door', (512, 320, 512, 170), painted(512, 170, RED_GROUND, [(0.34, 'THE WONDER', .52, GOLD), (0.77, 'OPEN  \xb7  50\xa2', .28, CREAM)], 12))
p.texture('rw_boards', BOARDS)


# ---------------------------------------------------------------------------------------------------- shapes
def box(m, low, high, colour, light=(176, 130), solid=False, sides='-x +x -y +y +z -z'):
    """A block of one flat colour. The sides that nobody sees can be left out."""
    for side in sides.split():
        axis, way = 'xyz'.index(side[1]), 1 if side[0] == '+' else -1
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), (high if way > 0 else low)[axis], float)
        c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
        f = np.zeros(3)
        f[axis] = way
        shade = {2: 1.0 if way > 0 else 0.62, 0: 0.84, 1: 0.94}[axis]
        m.face(c, f, 'rw_pal', swatch(colour), (light[0] * shade, light[1] * shade))
    if solid:
        solid_box(m, low, high)


def solid_box(m, low, high):
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for way, value in ((-1, low[axis]), (1, high[axis])):
            c = np.full((4, 3), value, float)
            c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
            n = np.cross(c[1] - c[0], c[2] - c[0])
            m.collide(c if n[axis] * way > 0 else c[::-1])


def paper(m, axis, value, centre, z, width, height, facing, name, light=(196, 150), texture='rw_atlas', cells=None):
    """A sign or a paper flat on a wall, readable from the side that it faces."""
    u0, v0, u1, v1 = (cells or CELLS)[name]
    side = 1 - axis
    right = facing if axis == 0 else -facing        # the way to the right for someone who looks at it
    c = np.full((4, 3), value, float)
    c[:, side] = [centre - right * width / 2, centre + right * width / 2, centre + right * width / 2, centre - right * width / 2]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    table = {tuple(q.round(4)): t for q, t in zip(c, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))}
    f = np.zeros(3)
    f[axis] = facing
    m.face(c, f, texture, lambda pts: np.array([table[tuple(q.round(4))] for q in pts]), light)


def flat_card(m, corners, name, light=(200, 150), facing=(0, 0, 1)):
    """A paper on a slope or a table. corners: bottom left, bottom right, top right, top left, as the reader sees them."""
    u0, v0, u1, v1 = CELLS[name]
    c = np.asarray(corners, float)
    table = {tuple(q.round(4)): t for q, t in zip(c, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))}
    m.face(c, facing, 'rw_atlas', lambda pts: np.array([table[tuple(q.round(4))] for q in pts]), light)


def lathe(m, centre, profile, colour, sides=10, light=(180, 132), squash=(1.0, 1.0), texture='rw_pal', uv=None, turn=0.0):
    """A round thing from rings (radius, height) around an upright axis, from bottom to top."""
    cx, cy, cz = centre
    ring = lambda r, h: [np.array((cx + r * squash[0] * math.cos(a), cy + r * squash[1] * math.sin(a), cz + h))
                         for a in (np.arange(sides) + 0.5) * 2 * math.pi / sides + turn]
    for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
        a, b = ring(r0, h0), ring(r1, h1)
        for k in range(sides):
            j = (k + 1) % sides
            points = [a[k], a[j], b[j], b[k]]
            if r0 < 1e-4:
                points = [a[k], b[j], b[k]]
            elif r1 < 1e-4:
                points = [a[k], a[j], b[k]]
            mid = sum(points) / len(points)
            out = mid - (cx, cy, mid[2])
            out[2] = (r0 - r1) / max(h1 - h0, 1e-3) * np.linalg.norm(out[:2]) if h1 != h0 else (1 if r1 < r0 else -1)
            if np.linalg.norm(out) < 1e-6:
                out = np.array((0, 0, 1.0 if r1 < r0 else -1.0))
            shade = 0.8 + 0.2 * max(0.0, out[2] / np.linalg.norm(out) + abs(math.cos(k * 2 * math.pi / sides)) * 0.5)
            m.face(points, out, texture, uv or swatch(colour), (light[0] * shade, light[1] * shade))


def rod(m, a, b, radius, texture, uv, light=(170, 126), sides=3):
    """A thin stick or thread from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    for k in range(sides):
        d0, d1 = [(u * math.cos(q) + v * math.sin(q)) * radius for q in (2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides)]
        out = d0 + d1
        shade = 0.82 + 0.18 * max(0, out[2] / np.linalg.norm(out))
        m.face([a + d0, a + d1, b + d1, b + d0], out, texture, uv, (light[0] * shade, light[1] * shade))


def string_ball(m, centre, radius, kind, sides=8):
    """A small ball of one kind of twine."""
    profile = [(radius * math.sin(a), radius - radius * math.cos(a)) for a in np.linspace(0, math.pi, 5)]
    cx, cy, cz = centre
    lathe(m, (cx, cy, cz), profile, 'white', sides, texture='rw_twine', uv=lambda pts, k=kind: np.stack(
        [(k + 0.5) / 4 + ((pts[:, 0] - cx) + (pts[:, 1] - cy)) * 0.6 % 0.2 - 0.1, (pts[:, 2] - cz) * 7 + (pts[:, 0] - cx) * 3], 1), light=(196, 146))


def hank(m, x, y, z, length, radius, kind, axis=1):
    """A wound skein that lies on a shelf."""
    a, b = np.array((x, y, z + radius), float), np.array((x, y, z + radius), float)
    a[axis] -= length / 2
    b[axis] += length / 2
    rod(m, a, b, radius, 'rw_twine', twine(kind, 9, axis=axis), (190, 140), 6)
    for end, way in ((a, -1), (b, 1)):
        u = 1 - axis
        ring = [end + np.eye(3)[u] * radius * math.cos(q) + np.eye(3)[2] * radius * math.sin(q) for q in np.arange(6) * math.pi / 3]
        m.face(ring, np.eye(3)[axis] * way, 'rw_twine', twine(kind, 9), (150, 110))


# ---------------------------------------------------------------------------------------------------- the barn: the old openings
def boarded(y_out, y_in, door):
    """Close an old opening of the barn with boards like its own, around a door."""
    out_way = 1 if y_out > 0 else -1
    part = B.parts[0]
    local = part.v
    new_parts = []
    for texture, y, way in (('des_greyslats', y_out, out_way), ('des_woodslats2', y_in, -out_way)):
        index = next(i for i, mat in enumerate(part.materials) if mat['texture'] == texture)
        tri = np.unique(part.t[part.mat == index])
        normal = part.normal[tri] if part.normal is not None else None
        flat = tri[abs(local[tri, 1] - y) < 0.05]
        A = np.c_[local[flat][:, [0, 2]], np.ones(len(flat))]
        mapping = np.linalg.lstsq(A, part.uv[flat], rcond=None)[0]
        day = None if part.day is None else np.median(part.day[flat], 0).astype(np.uint8)
        night = None if part.night is None else np.median(part.night[flat], 0).astype(np.uint8)
        v, t = [], []
        for x0, x1, z0, z1 in ((GAP[0], door[0], 0.0, None), (door[1], GAP[1], 0.0, None), (door[0], door[1], TOP, None)):
            base = len(v)
            top = lambda x: float(np.interp(x, GAP[:2], GAP[2:])) if z1 is None else z1
            v += [(x0, y, z0), (x1, y, z0), (x1, y, top(x1)), (x0, y, top(x0))]
            quad = [(base, base + 1, base + 2), (base, base + 2, base + 3)]
            t += [q[::-1] for q in quad] if way > 0 else quad
        v = np.array(v, float)
        new_parts.append(dff.Part(v, t, np.zeros(len(t), int), [part.materials[index]],
                                  np.c_[v[:, [0, 2]], np.ones(len(v))] @ mapping, np.tile((0.0, way, 0.0), (len(v), 1)),
                                  None if day is None else np.tile(day, (len(v), 1)), None if night is None else np.tile(night, (len(v), 1)), flags=part.flags))
    return new_parts


new = boarded(FRONT_OUT, Y0, FRONT_DOOR) + boarded(BACK_OUT, Y1, BACK_DOOR)
solid = B.collision
walls_solid = Model(p)
for y_out, y_in, door in ((FRONT_OUT, Y0, FRONT_DOOR), (BACK_OUT, Y1, BACK_DOOR)):
    wide = (door[0] - 0.08, door[1] + 0.08, 0.0, TOP + 0.05)
    for y, way in ((y_out, 1 if y_out > 0 else -1), (y_in, -1 if y_out > 0 else 1)):
        walls_solid.wall(1, y, (GAP[0], GAP[1]), GAP[3], way, 'des_woodslats2', [wide])
solid.add_faces(walls_solid.solid.v, walls_solid.solid.t, walls_solid.solid.mat)
merged = dff.merge(list(B.parts) + new)
p.change_building([merged], solid)

# ---------------------------------------------------------------------------------------------------- the partitions and the floor
shell = Model(p)
DIM, LIT = (104, 86), (160, 122)


def inner_wall(axis, value, span, facing, holes=(), light=LIT, texture='des_woodslats2'):
    shell.wall(axis, value, span, H, facing, texture, holes, uv=0.4, base=F, solid=False, light=light)


def wall_solid(axis, value, span, holes=()):
    tmp = Model(p)
    tmp.wall(axis, value, span, H, 1, 'des_woodslats2', holes, base=F)
    shell.solid.add(tmp.solid.v, tmp.solid.t, tmp.solid.mat)


exit_holes = [(*TURNSTILE, F, F + 2.25), (*EXIT, F, F + 2.2)]
inner_wall(0, P1, (Y0, Y1), -1, exit_holes, DIM)
inner_wall(0, P1 + 0.1, (Y0, Y1), 1, exit_holes)
wall_solid(0, P1 + 0.05, (Y0, Y1), exit_holes)
curtain_hole = [(*CURTAIN, F, F + 2.4)]
inner_wall(1, P2, (X0, P1), -1, curtain_hole)
inner_wall(1, P2 + 0.1, (X0, P1), 1, curtain_hole, DIM)
wall_solid(1, P2 + 0.05, (X0, P1), curtain_hole)
kitchen_hole = [(*KITCHEN_DOOR, F, TOP)]
inner_wall(1, P3, (P1 + 0.1, X1), -1, kitchen_hole)
inner_wall(1, P3 + 0.1, (P1 + 0.1, X1), 1, kitchen_hole)
wall_solid(1, P3 + 0.05, (P1 + 0.1, X1), [(KITCHEN_DOOR[0] - 0.08, KITCHEN_DOOR[1] + 0.08, F, TOP + 0.05)])
# The sides and tops of the ways through the walls, and the top edges of the walls.
for axis, hole, a, b in ((0, exit_holes[0], P1, P1 + 0.1), (0, exit_holes[1], P1, P1 + 0.1), (1, curtain_hole[0], P2, P2 + 0.1),
                         (1, kitchen_hole[0], P3, P3 + 0.1)):
    shell.reveal(axis, hole, a, b, 'cj_wood5', solid=False)
for low, high in (((P1, Y0), (P1 + 0.1, Y1)), ((X0, P2), (P1, P2 + 0.1)), ((P1 + 0.1, P3), (X1, P3 + 0.1))):
    shell.rect(2, H, low, high, 1, 'cj_wood5', 1.0, LIT)
# The barn's own walls get a lining of boards. In the room of the Wonder it is dark, so that the eye goes to the ball.
door_hole = lambda door: [(*door, F, TOP)]
shell.wall(0, INX0, (IN0, P2), H, 1, 'des_woodslats2', uv=0.4, base=F, solid=True, light=LIT)
shell.wall(0, INX0, (P2 + 0.1, IN1), H, 1, 'des_woodslats2', uv=0.4, base=F, solid=True, light=DIM)
shell.wall(1, IN1, (INX0, P1), H, -1, 'des_woodslats2', uv=0.4, base=F, solid=False, light=DIM)
shell.wall(1, IN1, (P1 + 0.1, INX1), H, -1, 'des_woodslats2', door_hole(BACK_DOOR), uv=0.4, base=F, solid=False, light=LIT)
shell.wall(1, IN0, (INX0, INX1), H, 1, 'des_woodslats2', door_hole(FRONT_DOOR), uv=0.4, base=F, solid=False, light=LIT)
shell.wall(0, INX1, (IN0, IN1), H, -1, 'des_woodslats2', uv=0.4, base=F, solid=True, light=LIT)
# Floor. In the room of the Wonder it is a grid, with a pool of light under the lamp.
step = 0.55
xs = np.linspace(-5.8, P1, int((P1 + 5.8) / step) + 1)
ys = np.linspace(P2 + 0.1, Y1, int((Y1 - P2 - 0.1) / step) + 1)
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in zip(ys, ys[1:]):
        away = math.hypot((x0 + x1) / 2 - BALL[0], (y0 + y1) / 2 - BALL[1])
        light = float(np.interp(away, (1.2, 2.0, 2.7), (205, 150, 88)))
        shell.rect(2, F, (x0, y0), (x1, y1), 1, 'floorboard256128', 0.55, (light, light * 0.82), True)
shell.rect(2, F, (-5.8, Y0), (P1, P2 + 0.1), 1, 'floorboard256128', 0.55, (150, 112), True)
shell.rect(2, F, (P1, Y0), (5.8, Y1), 1, 'floorboard256128', 0.55, (170, 126), True)
# The hatch of the loft was open. A shutter closes it.
shell.rect(1, -4.38, (0.8, 4.2), (2.05, 5.66), 1, 'des_woodslats2', 0.6, (120, 90))
shell.rect(1, -4.385, (0.8, 4.2), (2.05, 5.66), -1, 'des_woodslats2', 0.6, (150, 100))
# The sides of the two doorways, through the boards.
for y_in, y_out, door in ((Y0, FRONT_OUT, FRONT_DOOR), (Y1, BACK_OUT, BACK_DOOR)):
    shell.reveal(1, (*door, F, TOP), IN0 if y_out < 0 else IN1, y_out, 'cj_wood5', floor='cj_wood5', solid=False)
# Beams from wall to wall, under the roof.
for y in (-1.0, 1.35, 3.2):
    shell.box((X0, y - 0.07, H + 0.02), (X1, y + 0.07, H + 0.16), 'des_ghotwood1', 0.6, (120, 90), False)
shell.make('ar_rw_shell')

# ---------------------------------------------------------------------------------------------------- the Wonder
rng = np.random.default_rng(1947)


def lumps(d):
    """How far the ball bulges in a direction d (n,3)."""
    out = np.zeros(len(d))
    for k, (axis, size) in enumerate((((1, 2, 0.5), 0.022), ((-2, 0.7, 1), 0.018), ((0.3, -1, 2), 0.014), ((2, 2, -1), 0.012))):
        out += size * np.sin(d @ np.array(axis, float) * 2.1 + k * 1.7)
    return out


CENTRE = BALL + (0, 0, R + 0.02)


def surface(d, lift=0.0):
    d = np.atleast_2d(d)
    d = d / np.linalg.norm(d, axis=1)[:, None]
    r = R * (1 + lumps(d)) + lift
    points = CENTRE + d * r[:, None]
    points[:, 2] = np.maximum(points[:, 2], BALL[2] + 0.03)     # it sags a little on the floor
    return points


LAMP = np.array((0.25, -0.35, 0.9)) / np.linalg.norm((0.25, -0.35, 0.9))


def shades(normals):
    lit = 92 + 148 * np.clip(normals @ LAMP * 0.85 + 0.15, 0, 1)
    day = np.stack([lit, lit * 0.98, lit * 0.93, np.full(len(lit), 255)], 1).clip(0, 255).astype(np.uint8)
    night = np.stack([lit * 0.85, lit * 0.8, lit * 0.72, np.full(len(lit), 255)], 1).clip(0, 255).astype(np.uint8)
    return day, night


def ball_parts():
    """Six patches of a cube, blown up to a ball. Each has the picture of the string in another turn, so no bands meet in one point."""
    n = 10
    v, uv, t = [], [], []
    angles = np.linspace(-math.pi / 4, math.pi / 4, n + 1)
    for face, (axis, a, b) in enumerate((((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
                                         ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, -1, 0)))):
        base = len(v)
        turn = face * math.pi / 2.6
        for i, s in enumerate(angles):
            for j, q in enumerate(angles):
                v.append(np.array(axis) + np.array(a) * math.tan(s) + np.array(b) * math.tan(q))
                x, y = i / n - 0.5, j / n - 0.5
                uv.append(((x * math.cos(turn) - y * math.sin(turn)) * 0.95 + face * 0.37,
                           (x * math.sin(turn) + y * math.cos(turn)) * 0.95 + face * 0.61))
        for i in range(n):
            for j in range(n):
                k = base + i * (n + 1) + j
                t += [(k, k + n + 1, k + n + 2), (k, k + n + 2, k + 1)]
    d = np.array(v, float)
    d /= np.linalg.norm(d, axis=1)[:, None]
    points = surface(d)
    normals = points - CENTRE
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    tri = points[np.array(t)]
    outward = np.einsum('ij,ij->i', np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), tri.mean(1) - CENTRE)
    t = [q if o > 0 else q[::-1] for q, o in zip(t, outward)]
    day, night = shades(normals)
    return dff.Part(points, t, np.zeros(len(t), int), [dff.material('rw_string')], uv, normals, day, night)


def wraps(m):
    """Threads that stand out from the ball, along great circles. They break the round outline."""
    for k in range(16):
        u = rng.normal(size=3)
        u /= np.linalg.norm(u)
        w = np.cross(u, rng.normal(size=3))
        w /= np.linalg.norm(w)
        start, sweep = rng.uniform(0, 6.3), rng.uniform(2.2, 4.6)
        kind = 0
        angles = start + np.linspace(0, sweep, int(sweep * 5) + 1)
        directions = np.cos(angles)[:, None] * u + np.sin(angles)[:, None] * w
        lift = 0.012 + 0.008 * (k % 3)
        line = surface(directions, lift)
        line[0], line[-1] = surface(directions[0], -0.01)[0], surface(directions[-1], -0.01)[0]
        side = np.cross(u, w)
        side /= np.linalg.norm(side)
        for i in range(len(line) - 1):
            out = (line[i] + line[i + 1]) / 2 - CENTRE
            quad = [line[i] - side * 0.009, line[i + 1] - side * 0.009, line[i + 1] + side * 0.009, line[i] + side * 0.009]
            lit = float(shades(out[None] / np.linalg.norm(out))[0][0, 0])
            m.face(quad, out, 'rw_twine', twine(kind, 6), (lit, lit * 0.82))


def loose_ends(m):
    """Ends that nobody has tied down. They come out of the ball, fall, and some lie on the floor."""
    for k in range(26):
        angle = 2 * math.pi * k / 26 + rng.uniform(-0.1, 0.1)
        height = rng.uniform(-0.55, 0.7)
        d = np.array((math.cos(angle) * math.sqrt(1 - height ** 2), math.sin(angle) * math.sqrt(1 - height ** 2), height))
        start = surface(d, -0.005)[0]
        out = np.array((d[0], d[1], 0.0)) / np.linalg.norm(d[:2])
        side = np.array((-out[1], out[0], 0.0))
        long = rng.uniform(0.18, 1.0)
        kind = (0, 0, 0, 0, 1, 0, 2, 0)[k % 8]
        points = [start]
        for i in range(1, 6):
            s = i / 5
            q = start + out * (0.11 * math.sin(s * 2.2)) + side * (0.05 * math.sin(s * 5 + k)) - (0, 0, long * s ** 1.3)
            # A thread cannot go into the ball.
            from_centre = q - CENTRE
            need = R * (1 + lumps(from_centre[None] / np.linalg.norm(from_centre))[0]) + 0.015
            if np.linalg.norm(from_centre) < need:
                q = CENTRE + from_centre / np.linalg.norm(from_centre) * need
            q[2] = max(q[2], F + 0.012)
            points.append(q)
        if points[-1][2] < F + 0.02:
            points += [points[-1] + out * 0.18 + side * 0.1, points[-1] + out * 0.27 - side * 0.02]
        for a, b in zip(points, points[1:]):
            if np.linalg.norm(b - a) > 0.01:
                rod(m, a, b, 0.012, 'rw_twine', twine(kind, 8), (205, 150))


ball = Model(p)
wraps(ball)
loose_ends(ball)
collision = col.Collision('new', 0)
collision.spheres.append((tuple(CENTRE), R, 4, 0, 0, 0))
ball_solid = Model(p)
ring = lambda z, r: [(BALL[0] + r * math.cos(a), BALL[1] + r * math.sin(a), z) for a in np.arange(10) * math.pi / 5]
levels = [ring(F, 0.55), ring(F + 0.45, 1.02), ring(F + 1.22, 1.22), ring(F + 2.0, 1.02), ring(F + 2.44, 0.4)]
for a, b in zip(levels, levels[1:]):
    for k in range(10):
        ball_solid.collide([a[k], a[(k + 1) % 10], b[(k + 1) % 10], b[k]])
ball_solid.collide(levels[-1])
p.make([dff.merge(ball.parts() + [ball_parts()])], (0, 0, 0), ball_solid.solid, name='ar_rw_ball')

# ---------------------------------------------------------------------------------------------------- around the Wonder
show = Model(p)
# A rope on brass posts around it.
posts = [np.array((BALL[0] + ROPE * math.cos(a), BALL[1] + ROPE * math.sin(a), F)) for a in (np.arange(9) + 0.5) * 2 * math.pi / 9]
for i, q in enumerate(posts):
    lathe(show, tuple(q), [(0.11, 0.0), (0.11, 0.025), (0.022, 0.05), (0.022, 0.88), (0.04, 0.91), (0.04, 0.95), (0.0, 0.98)], 'brass', 8)
    j = posts[(i + 1) % len(posts)]
    sag = [q + (j - q) * s + (0, 0, 0.9 - 0.16 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 6)]
    for a, b in zip(sag, sag[1:]):
        rod(show, a, b, 0.018, 'rw_pal', swatch('rope'), (170, 126), 4)
    for flip in (1, -1):
        show.collide([q + (0, 0, 0), j + (0, 0, 0), j + (0, 0, 0.92), q + (0, 0, 0.92)][::flip])
# "Please do not pull", on the two posts at the front.
for i in (6, 7):
    q = posts[i]
    box(show, q + (-0.07, -0.05, 0.62), q + (0.07, -0.03, 0.78), 'wood', sides='-x +x +z -z +y')
    paper(show, 1, q[1] - 0.052, q[0], F + 0.70, 0.14, 0.15, -1, 'pull')
# Dell's stool beside the ball, inside the rope, with the next piece on it.
SX, SY = BALL[0] + 1.42, BALL[1] - 0.25
lathe(show, (SX, SY, F + 0.56), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.0, 0.055)], 'wood', 10)
for dx, dy in ((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)):
    rod(show, (SX + dx * 1.35, SY + dy * 1.35, F), (SX + dx * 0.7, SY + dy * 0.7, F + 0.56), 0.022, 'rw_pal', swatch('wood'), sides=4)
string_ball(show, (SX, SY, F + 0.615), 0.07, 0)
# The logbook on a stand, open. It is read from the south.
LX, LY = 0.2, -0.9
box(show, (LX - 0.04, LY - 0.04, F), (LX + 0.04, LY + 0.04, F + 0.98), 'wood')
box(show, (LX - 0.2, LY - 0.16, F), (LX + 0.2, LY + 0.16, F + 0.04), 'wood')
slope = lambda x, t, lift=0.0: (x, LY - 0.21 + 0.40 * t, F + 0.95 + 0.20 * t + lift)
show.face([slope(LX - 0.33, 0), slope(LX + 0.33, 0), slope(LX + 0.33, 1), slope(LX - 0.33, 1)], (0, -0.45, 0.9), 'rw_pal', swatch('deepred'), (160, 120))
show.face([slope(LX - 0.33, 0, -0.012), slope(LX + 0.33, 0, -0.012), slope(LX + 0.33, 1, -0.012), slope(LX - 0.33, 1, -0.012)], (0, 0.45, -0.9), 'rw_pal', swatch('deepred'), (120, 90))
for a, b, out in (((0, 0), (0, 1), (-1, 0, 0)), ((1, 0), (1, 1), (1, 0, 0)), ((0, 1), (1, 1), (0, 1, 0))):     # the edges of the lid
    edge = [(LX - 0.33 + 0.66 * u, t) for u, t in (a, b)]
    show.face([slope(*edge[0], -0.012), slope(*edge[1], -0.012), slope(*edge[1], 0.012), slope(*edge[0], 0.012)], out, 'rw_pal', swatch('deepred'), (140, 106))
flat_card(show, [slope(LX - 0.31, 0.03, 0.012), slope(LX + 0.31, 0.03, 0.012), slope(LX + 0.31, 0.97, 0.012), slope(LX - 0.31, 0.97, 0.012)], 'log',
          (206, 160), (0, -0.45, 0.9))
box(show, (LX - 0.33, LY - 0.225, F + 0.93), (LX + 0.33, LY - 0.195, F + 0.97), 'wood')
solid_box(show, (LX - 0.33, LY - 0.21, F), (LX + 0.33, LY + 0.19, F + 1.14))
# The table where visitors knot on their own piece, against the wall on the east.
KX, KY = 0.55, 2.55
box(show, (KX - 0.32, KY - 0.65, F + 0.71), (KX + 0.32, KY + 0.65, F + 0.75), 'wood', (190, 140))
for dx, dy in ((-0.27, -0.6), (0.27, -0.6), (-0.27, 0.6), (0.27, 0.6)):
    box(show, (KX + dx - 0.03, KY + dy - 0.03, F), (KX + dx + 0.03, KY + dy + 0.03, F + 0.71), 'wood')
solid_box(show, (KX - 0.32, KY - 0.65, F), (KX + 0.32, KY + 0.65, F + 0.75))
string_ball(show, (KX + 0.12, KY - 0.42, F + 0.75), 0.085, 0)
string_ball(show, (KX + 0.15, KY + 0.45, F + 0.75), 0.06, 2)
hank(show, KX + 0.05, KY + 0.12, F + 0.75, 0.2, 0.035, 1)
for k in range(9):      # odd ends that people brought
    a = (KX - 0.24 + 0.055 * (k % 4), KY - 0.55 + 0.13 * k, F + 0.757)
    rod(show, a, (a[0] + 0.1 * math.cos(k * 2.3), a[1] + 0.16 * math.sin(k * 1.7) + 0.05, F + 0.757), 0.006, 'rw_twine', twine((0, 1, 2, 0, 3)[k % 5], 8))
rod(show, (KX - 0.14, KY - 0.1, F + 0.757), (KX + 0.04, KY - 0.24, F + 0.757), 0.008, 'rw_pal', swatch('steel'))        # scissors
rod(show, (KX - 0.14, KY - 0.22, F + 0.757), (KX + 0.04, KY - 0.1, F + 0.757), 0.008, 'rw_pal', swatch('steel'))
for y in (KY - 0.245, KY - 0.085):
    lathe(show, (KX + 0.065, y, F + 0.75), [(0.02, 0.0), (0.035, 0.008), (0.02, 0.016)], 'black', 8)
paper(show, 0, P1 - 0.014, KY, F + 1.5, 0.96, 0.5, -1, 'knot', (150, 120))
# The name above the curtain, on the side of the corridor, and the way out.
paper(show, 1, P2 - 0.014, sum(CURTAIN) / 2, F + 2.74, 1.5, 0.375, -1, 'wonder', (190, 150))
paper(show, 0, P1 - 0.014, sum(EXIT) / 2, F + 2.62, 0.96, 0.336, -1, 'exit', (200, 160))


def curtain(m, x0, x1, tie):
    """One half of a red curtain that is tied back at the side `tie` (x), in folds. It hangs on the corridor side of the doorway."""
    folds = 6
    for k in range(folds):
        for z0, z1 in ((F + 0.02, F + 1.05), (F + 1.05, F + 2.42)):
            squeeze = lambda z: 0.55 if abs(z - F - 1.05) < 0.01 else 1.0
            edge = lambda i, z: (tie + (x0 + (x1 - x0) * i / folds - tie) * squeeze(z), P2 - 0.035 - 0.04 * (i % 2), z)
            m.face([edge(k, z0), edge(k + 1, z0), edge(k + 1, z1), edge(k, z1)], (0, -1, 0), 'rw_pal', swatch('red' if k % 2 else 'deepred'), (178, 140))
            m.face([edge(k, z0), edge(k + 1, z0), edge(k + 1, z1), edge(k, z1)], (0, 1, 0), 'rw_pal', swatch('deepred'), (120, 100))
    box(m, (min(tie, tie + (x1 - tie) * 0.55 if tie == x0 else tie + (x0 - tie) * 0.55), P2 - 0.09, F + 1.0),
        (max(tie, tie + (x1 - tie) * 0.55 if tie == x0 else tie + (x0 - tie) * 0.55), P2 - 0.02, F + 1.08), 'brass')


curtain(show, CURTAIN[0], CURTAIN[0] + 0.45, CURTAIN[0])
curtain(show, CURTAIN[1] - 0.45, CURTAIN[1], CURTAIN[1])
rod(show, (CURTAIN[0] - 0.08, P2 - 0.05, F + 2.45), (CURTAIN[1] + 0.08, P2 - 0.05, F + 2.45), 0.022, 'rw_pal', swatch('brass'), sides=6)
# The spotlight: a tin shade on a rod from the beam, straight above the ball.
rod(show, (BALL[0], BALL[1], H + 0.04), (BALL[0], BALL[1], 3.12), 0.02, 'rw_pal', swatch('black'), sides=4)
lathe(show, (BALL[0], BALL[1], 2.86), [(0.30, 0.0), (0.26, 0.08), (0.08, 0.26), (0.0, 0.28)], 'green', 12, (170, 120))
show.face([(BALL[0] + 0.28 * math.cos(a), BALL[1] + 0.28 * math.sin(a), 2.862) for a in np.arange(12) * math.pi / 6], (0, 0, -1),
          'rw_pal', swatch('glow'), (255, 255))
show.make('ar_rw_show')

# ---------------------------------------------------------------------------------------------------- the corridor of small wonders
cases = Model(p)
panes = Model(p)
jars = Model(p)          # the glass of the kitchen, a model of its own
CY = P2 - 0.27          # the middle of the cases


def case(x, wide):
    """A wooden stand with a box of glass on it, against the wall."""
    x0, x1, y0, y1 = x - wide / 2, x + wide / 2, P2 - 0.46, P2
    box(cases, (x0 + 0.03, y0 + 0.03, F), (x1 - 0.03, y1, F + 0.86), 'wood', (150, 112), sides='-x +x -y')
    box(cases, (x0, y0, F + 0.86), (x1, y1, F + 0.90), 'wood', (180, 132))
    cases.face([(x0 + 0.02, y0 + 0.02, F + 0.903), (x1 - 0.02, y0 + 0.02, F + 0.903), (x1 - 0.02, y1, F + 0.903), (x0 + 0.02, y1, F + 0.903)],
               (0, 0, 1), 'rw_pal', swatch('deepred'), (200, 150))
    for cx in (x0 + 0.008, x1 - 0.008):
        for cy in (y0 + 0.008, y1 - 0.008):
            box(cases, (cx - 0.008, cy - 0.008, F + 0.9), (cx + 0.008, cy + 0.008, F + 1.32), 'brass', sides='-x +x -y +y')
    for low, high in (((x0, y0, F + 1.32), (x1, y0 + 0.016, F + 1.336)), ((x0, y1 - 0.016, F + 1.32), (x1, y1, F + 1.336)),
                      ((x0, y0, F + 1.32), (x0 + 0.016, y1, F + 1.336)), ((x1 - 0.016, y0, F + 1.32), (x1, y1, F + 1.336))):
        box(cases, low, high, 'brass')
    for points, out in (([(x0, y0, F + 0.9), (x1, y0, F + 0.9), (x1, y0, F + 1.32), (x0, y0, F + 1.32)], (0, -1, 0)),
                        ([(x0, y0, F + 0.9), (x0, y1, F + 0.9), (x0, y1, F + 1.32), (x0, y0, F + 1.32)], (-1, 0, 0)),
                        ([(x1, y0, F + 0.9), (x1, y1, F + 0.9), (x1, y1, F + 1.32), (x1, y0, F + 1.32)], (1, 0, 0)),
                        ([(x0, y0, F + 1.33), (x1, y0, F + 1.33), (x1, y1, F + 1.33), (x0, y1, F + 1.33)], (0, 0, 1))):
        panes.face(points, out, GLASS, lambda pts: np.zeros((len(pts), 2)), (200, 130))
    solid_box(cases, (x0, y0, F), (x1, y1, F + 1.34))


def card_for(x, name):
    paper(cases, 1, P2 - 0.014, x, F + 1.62, 0.50, 0.293, -1, name, (210, 165))


TOP_OF_STAND = F + 0.905
# The potato that looks like the governor: a lumpy potato with a heavy brow, a nose and a chin, and a small flag beside it.
PX = -3.35
case(PX, 0.62)
def lumpy(m, middle, radii, sides, rings, colour, light, seed=4):
    """A potato: an egg with shallow lumps, each face a little lighter or darker than its neighbours."""
    rng = np.random.default_rng(seed)
    swell = rng.uniform(0.9, 1.08, (rings + 1, sides))
    swell[0], swell[-1] = 1, 1
    middle = np.array(middle)

    def at_(i, j):
        down, round_ = math.pi * i / rings, 2 * math.pi * j / sides
        way = np.array((math.sin(down) * math.cos(round_), math.sin(down) * math.sin(round_), -math.cos(down)))
        return middle + way * radii * swell[i, j % sides]

    for i in range(rings):
        for j in range(sides):
            quad = [at_(i, j), at_(i, j + 1), at_(i + 1, j + 1), at_(i + 1, j)]
            out = np.mean(quad, 0) - middle
            shade = rng.uniform(0.92, 1.05) * (0.82 + 0.18 * max(0, -out[1] / np.linalg.norm(out)))
            pts = [q for k, q in enumerate(quad) if np.linalg.norm(q - quad[k - 1]) > 1e-6]
            m.face(pts, tuple(out), 'rw_pal', swatch(colour), tuple(int(c * shade) for c in light))


lumpy(cases, (PX, CY, TOP_OF_STAND + 0.13), np.array((0.10, 0.08, 0.135)), 12, 9, 'potato', (206, 154))
lathe(cases, (PX, CY - 0.072, TOP_OF_STAND + 0.12), [(0.0, 0.0), (0.028, 0.012), (0.018, 0.045), (0.0, 0.07)], 'potato', 7, (206, 154))
box(cases, (PX - 0.05, CY - 0.083, TOP_OF_STAND + 0.188), (PX + 0.05, CY - 0.055, TOP_OF_STAND + 0.200), 'spot')
for dx in (-0.028, 0.028):
    box(cases, (PX + dx - 0.007, CY - 0.079, TOP_OF_STAND + 0.163), (PX + dx + 0.007, CY - 0.068, TOP_OF_STAND + 0.175), 'black')
box(cases, (PX - 0.022, CY - 0.073, TOP_OF_STAND + 0.078), (PX + 0.022, CY - 0.062, TOP_OF_STAND + 0.084), 'spot')
for dx, dz in ((0.055, 0.05), (-0.065, 0.1), (0.04, 0.22)):
    box(cases, (PX + dx - 0.009, CY - 0.068, TOP_OF_STAND + dz), (PX + dx + 0.009, CY - 0.052, TOP_OF_STAND + dz + 0.012), 'spot')
card_for(PX, 'potato')
# The second largest spoon of the county, 1.1 m long, on velvet.
SPX = -2.2
case(SPX, 1.35)
lathe(cases, (SPX - 0.38, CY, TOP_OF_STAND), [(0.0, 0.018), (0.09, 0.025), (0.145, 0.052), (0.155, 0.075)], 'steel', 14, (215, 160), (1.25, 0.95))
lathe(cases, (SPX - 0.38, CY, TOP_OF_STAND), [(0.155, 0.075), (0.130, 0.058), (0.07, 0.042), (0.0, 0.038)], 'steel', 14, (180, 134), (1.25, 0.95))
STEM = ((SPX - 0.20, 0.030, 0.062), (SPX - 0.05, 0.016, 0.056), (SPX + 0.20, 0.018, 0.034), (SPX + 0.42, 0.034, 0.028),
        (SPX + 0.54, 0.046, 0.034))       # along x: half width, height
for (x0, w0, z0), (x1, w1, z1) in zip(STEM, STEM[1:]):
    top = [(x0, CY - w0, TOP_OF_STAND + z0), (x1, CY - w1, TOP_OF_STAND + z1), (x1, CY + w1, TOP_OF_STAND + z1), (x0, CY + w0, TOP_OF_STAND + z0)]
    cases.face(top, (0, 0, 1), 'rw_pal', swatch('steel'), (222, 166))
    for side in (-1, 1):
        edge = [(x0, CY + side * w0, TOP_OF_STAND + z0 - 0.018), (x1, CY + side * w1, TOP_OF_STAND + z1 - 0.018),
                (x1, CY + side * w1, TOP_OF_STAND + z1), (x0, CY + side * w0, TOP_OF_STAND + z0)]
        cases.face(edge, (0, side, 0), 'rw_pal', swatch('dark_steel'), (210, 156))
lathe(cases, (SPX + 0.54, CY, TOP_OF_STAND + 0.012), [(0.0, 0.0), (0.046, 0.004), (0.046, 0.02), (0.0, 0.022)], 'steel', 10, (210, 156))
card_for(SPX, 'spoon')
# A jar with air of 1928.
AX = -1.05
case(AX, 0.62)
lathe(cases, (AX, CY, TOP_OF_STAND + 0.25), [(0.075, 0.0), (0.075, 0.045), (0.0, 0.05)], 'dark_steel', 12)
lathe(panes, (AX, CY, TOP_OF_STAND), [(0.085, 0.002), (0.092, 0.03), (0.092, 0.19), (0.07, 0.23), (0.07, 0.25)], 'white', 12, (220, 150), texture=GLASS,
      uv=lambda pts: np.zeros((len(pts), 2)))
paper(cases, 1, CY - 0.095, AX, TOP_OF_STAND + 0.11, 0.09, 0.09, -1, 'jar', (220, 170))
card_for(AX, 'air')
# The two-headed coin, leaned up on a little easel behind a magnifying glass.
MX = -0.05
case(MX, 0.62)
def coin_face():
    """One side of the coin: the head of a man of the game, seen from the side, struck in gold."""
    from PIL import ImageOps
    man = film.person('cwmofr', (0, 0, 0), (1, 0, 0), arms_down=False)
    head = scene.picture([man], (0.03, -1.5, 1.66), (0.03, 0, 1.66), (256, 256), 12).convert('RGB')
    a = np.asarray(head).astype(int)
    there = ~(abs(a - (150, 185, 215)) <= 3).all(2)
    gold = ImageOps.colorize(ImageOps.autocontrast(ImageOps.grayscale(head)), (110, 76, 20), (255, 226, 140))
    im = Image.new('RGB', (128 * 2, 128 * 2), (206, 162, 62))
    im.paste(gold, (0, 0), Image.fromarray((there * 255).astype(np.uint8)))
    ring = ImageDraw.Draw(im)
    ring.ellipse((3, 3, 252, 252), outline=(128, 92, 30), width=12)
    text(ring, (128, 232), '1921', 30, (110, 76, 20), 'georgiab', 90)
    return im


COIN = (p.texture('rw_coin', coin_face()))
COIN_Z = TOP_OF_STAND + 0.14
ring_of = lambda r, x, y, z: [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.arange(16) * math.pi / 8]
cases.face(ring_of(0.078, MX - 0.07, CY + 0.012, COIN_Z), (0, -1, 0), COIN,
           lambda q: np.stack([0.5 + (q[:, 0] - MX + 0.07) / 0.156, 0.5 - (q[:, 2] - COIN_Z) / 0.156], 1), (235, 185))
box(cases, (MX - 0.12, CY + 0.014, TOP_OF_STAND), (MX - 0.02, CY + 0.07, TOP_OF_STAND + 0.08), 'wood')
rim = ring_of(0.066, MX + 0.14, CY - 0.06, TOP_OF_STAND + 0.085)
for a, b in zip(rim, rim[1:] + rim[:1]):
    rod(cases, a, b, 0.008, 'rw_pal', swatch('black'), sides=4)
rod(cases, (MX + 0.18, CY - 0.06, TOP_OF_STAND + 0.035), (MX + 0.25, CY - 0.06, TOP_OF_STAND + 0.01), 0.012, 'rw_pal', swatch('black'), sides=5)
panes.face(rim, (0, -1, 0), GLASS, lambda pts: np.zeros((len(pts), 2)), (230, 160))
card_for(MX, 'coin')
cases.make('ar_rw_cases')


def heading(dx, dy):
    v = np.array((dx, dy, 0.0)) @ B.rows
    return round(math.degrees(math.atan2(-v[0], v[1]))) % 360


# ---------------------------------------------------------------------------------------------------- the ticket window and the gift shop
shop = Model(p)
# The booth: a counter with a window frame, open behind for Dell.
TX = 3.35
box(shop, (TX, Y0, F), (TX + 0.36, -2.75, F + 1.0), 'green', (170, 126), sides='-x +x +y')
box(shop, (TX - 0.06, Y0, F + 1.0), (TX + 0.42, -2.72, F + 1.05), 'wood', (196, 146))
solid_box(shop, (TX - 0.02, Y0, F), (TX + 0.38, -2.75, F + 1.05))
for y in (Y0 + 0.04, -2.79):
    box(shop, (TX, y - 0.035, F + 1.05), (TX + 0.07, y + 0.035, F + 2.45), 'wood', solid=True)
box(shop, (TX, Y0, F + 2.02), (TX + 0.07, -2.75, F + 2.45), 'wood')
paper(shop, 0, TX - 0.012, (Y0 - 2.75) / 2, F + 2.24, 1.36, 0.34, -1, 'tickets', (215, 170))
for y in np.linspace(Y0 + 0.2, -2.95, 6):
    if abs(y + 3.52) > 0.24:
        rod(shop, (TX + 0.035, y, F + 1.32), (TX + 0.035, y, F + 2.02), 0.008, 'rw_pal', swatch('brass'), sides=4)
rod(shop, (TX + 0.035, Y0 + 0.07, F + 1.32), (TX + 0.035, -2.82, F + 1.32), 0.012, 'rw_pal', swatch('brass'), sides=4)
paper(shop, 0, TX - 0.012, -3.0, F + 0.62, 0.42, 0.49, -1, 'rules')
# Rolls of tickets and a saucer for the coins.
for y in (-3.95, -3.78):
    lathe(shop, (TX + 0.14, y, F + 1.05), [(0.06, 0.0), (0.06, 0.05), (0.0, 0.052)], 'red' if y < -3.9 else 'cream', 10)
lathe(shop, (TX + 0.02, -2.96 - 0.13, F + 1.05), [(0.04, 0.0), (0.085, 0.018), (0.07, 0.012), (0.0, 0.006)], 'brass', 10)
solid_box(shop, (3.43, -3.69, F + 1.05), (3.93, -3.14, F + 1.55))     # the till
# A small radio on the counter, turned to the back of the booth.
box(shop, (TX + 0.14, -2.96, F + 1.05), (TX + 0.34, -2.76, F + 1.24), 'wood', (180, 132), solid=True)
for y, z, r in ((-2.90, 1.14, 0.045), (-2.81, 1.11, 0.018)):
    shop.face([(TX + 0.342, y + r * math.cos(a), F + z + r * math.sin(a)) for a in np.arange(10) * math.pi / 5], (1, 0, 0), 'rw_pal', swatch('black'), (170, 126))
box(shop, (TX + 0.34, -2.84, F + 1.17), (TX + 0.342, -2.77, F + 1.21), 'cream', (230, 210), sides='+x')
# The turnstile, which stands open: its arms point along the way and not across it.
UX, UY = P1 + 0.3, TURNSTILE[1] - 0.06
lathe(shop, (UX, UY, F), [(0.09, 0.0), (0.09, 0.02), (0.035, 0.04), (0.035, 0.94), (0.06, 0.96), (0.06, 1.02), (0.0, 1.04)], 'steel', 10)
for dx in (-0.34, 0.42):
    rod(shop, (UX, UY, F + 0.94), (UX + dx, UY + 0.015, F + 0.94), 0.018, 'rw_pal', swatch('steel'), sides=6)
rod(shop, (UX, UY, F + 0.94), (UX + 0.03, UY - 0.17, F + 0.66), 0.018, 'rw_pal', swatch('steel'), sides=6)     # the third arm, down
solid_box(shop, (UX - 0.34, UY - 0.04, F), (UX + 0.42, UY + 0.04, F + 1.02))
# Little balls of string on a shelf along the wall, in three sizes, and in a crate.
for z in (0.78, 1.16, 1.54):
    box(shop, (1.45, P3 - 0.30, F + z - 0.035), (3.7, P3, F + z), 'wood', (180, 134))
for x in (1.47, 2.6, 3.68):
    box(shop, (x - 0.02, P3 - 0.28, F), (x + 0.02, P3, F + 1.54), 'wood', (150, 112))
box(shop, (1.45, P3 - 0.30, F + 0.20), (3.7, P3, F + 0.235), 'wood', (160, 120))
solid_box(shop, (1.45, P3 - 0.30, F), (3.7, P3, F + 1.58))
for level, (z, radius, count) in enumerate(((0.235, 0.11, 7), (0.78, 0.085, 8), (1.16, 0.065, 10), (1.54, 0.045, 12))):
    for k in range(count):
        x = 1.62 + 1.93 * k / (count - 1)
        if abs(x - 2.6) > 0.07 and (k * 7 + level) % 11 != 4:
            string_ball(shop, (x + 0.01 * math.sin(k * 5), P3 - 0.15 - 0.02 * (k % 2), F + z), radius, (0, 0, 1, 0, 2, 0, 3)[(k + level * 2) % 7], 6)
paper(shop, 1, P3 - 0.014, 2.55, F + 1.92, 1.1, 0.34, -1, 'small', (215, 170))
# Pennants on the east wall.
for k, (y, z) in enumerate(((-1.95, 2.02), (-1.0, 1.72), (-0.35, 2.12))):
    u0, v0, u1, v1 = CELLS['pennant']
    pts = [(5.56, y + 0.36, F + z - 0.14), (5.56, y - 0.36, F + z), (5.56, y + 0.36, F + z + 0.14)]
    table = {tuple(np.round(q, 4)): uv for q, uv in zip(pts, ((u0, v1), (u1, (v0 + v1) / 2), (u0, v0)))}
    shop.face(pts, (-1, 0, 0), 'rw_atlas', lambda qs, t=table: np.array([t[tuple(q.round(4))] for q in qs]), (200, 150))
# A table by the east wall with a crate of seconds.
box(shop, (4.75, -2.05, F + 0.72), (5.55, -1.0, F + 0.76), 'wood', (190, 140))
for x, y in ((4.8, -2.0), (5.5, -2.0), (4.8, -1.05), (5.5, -1.05)):
    box(shop, (x - 0.03, y - 0.03, F), (x + 0.03, y + 0.03, F + 0.72), 'wood')
solid_box(shop, (4.75, -2.05, F), (5.55, -1.0, F + 0.86))
for low, high in (((4.9, -1.85, F + 0.76), (4.92, -1.2, F + 0.86)), ((5.38, -1.85, F + 0.76), (5.40, -1.2, F + 0.86)),
                  ((4.9, -1.85, F + 0.76), (5.40, -1.83, F + 0.86)), ((4.9, -1.22, F + 0.76), (5.40, -1.2, F + 0.86))):
    box(shop, low, high, 'wood', (170, 126))
for k in range(12):
    string_ball(shop, (5.0 + 0.155 * (k % 3), -1.73 + 0.14 * (k // 3), F + 0.765), 0.07, (0, 0, 2, 0, 1, 3)[k % 6], 7)
# A stand with postcards. Each of the four sides has three.
QX, QY = 3.55, -1.45
lathe(shop, (QX, QY, F), [(0.22, 0.0), (0.22, 0.03), (0.02, 0.06), (0.02, 1.62), (0.0, 1.66)], 'dark_steel', 10)
CARD_BOXES = {'card0': (384, 456, 128, 88), 'card1': (512, 456, 128, 88), 'card2': (896, 128, 128, 88)}
for name, (x, y, w, h) in CARD_BOXES.items():
    CELLS[name] = ((x + 0.5) / 1024, (y + 0.5) / 1024, (x + w - 0.5) / 1024, (y + h - 0.5) / 1024)
for level, z in enumerate((0.86, 1.14, 1.42)):
    for side, (axis, way) in enumerate(((1, -1), (0, 1), (1, 1), (0, -1))):
        value = (QX if axis == 0 else QY) + way * 0.135
        middle = QY if axis == 0 else QX
        paper(shop, axis, value, middle, F + z, 0.25, 0.172, way, 'card%d' % ((side + level) % 3), (210, 165))
        paper(shop, axis, value - way * 0.001, middle, F + z, 0.25, 0.172, -way, 'card%d' % ((side + level) % 3), (110, 90))
    for axis in (0, 1):
        low, high = [QX - 0.006, QY - 0.006, F + z - 0.10], [QX + 0.006, QY + 0.006, F + z - 0.088]
        low[axis], high[axis] = (QX, QY)[axis] - 0.135, (QX, QY)[axis] + 0.135
        box(shop, low, high, 'dark_steel')
lathe(shop, (QX, QY, F + 1.66), [(0.0, 0.0), (0.16, 0.0), (0.16, 0.012), (0.0, 0.02)], 'dark_steel', 10)
paper(shop, 1, QY - 0.165, QX, F + 1.75, 0.34, 0.142, -1, 'cards', (220, 170))
paper(shop, 1, QY - 0.164, QX, F + 1.75, 0.34, 0.142, 1, 'cards', (150, 120))
solid_box(shop, (QX - 0.16, QY - 0.16, F), (QX + 0.16, QY + 0.16, F + 1.68))
paper(shop, 1, P3 - 0.014, sum(KITCHEN_DOOR) / 2, F + 2.3, 0.5, 0.167, -1, 'private', (200, 150))
shop.make('ar_rw_shop')

# ---------------------------------------------------------------------------------------------------- the kitchen: sorted string everywhere
kitchen = Model(p)
# Shelves on the wall to the show, from floor to above the head. Each shelf has one sort, with its card.
SX0, SX1 = P1 + 0.1, P1 + 0.46
for y in (0.75, 2.2, 3.65):
    box(kitchen, (SX0, y - 0.02, F), (SX1, y + 0.02, F + 2.05), 'wood', (150, 112))
for level, z in enumerate((0.12, 0.62, 1.12, 1.62)):
    box(kitchen, (SX0, 0.75, F + z - 0.03), (SX1, 3.65, F + z), 'wood', (182, 136))
    for bay, (y0, y1) in enumerate(((0.79, 2.16), (2.24, 3.61))):
        sort = level * 2 + bay
        kind = (0, 1, 2, 3, 0, 1, 2, 0)[sort]
        if sort % 4 in (0, 3):
            for k in range(8):
                string_ball(kitchen, (SX0 + 0.17, y0 + 0.09 + 0.17 * k, F + z), 0.075 - 0.006 * level, kind, 6)
        elif sort % 4 == 1:
            for k in range(11):
                hank(kitchen, SX0 + 0.17, y0 + 0.07 + 0.122 * k, F + z, 0.27, 0.045, kind, 0)
        else:
            for k in range(6):     # jars with short pieces
                y = y0 + 0.12 + 0.226 * k
                for j in range(5):
                    a = j * 2.4 + k
                    rod(kitchen, (SX0 + 0.17 + 0.03 * math.cos(a), y + 0.03 * math.sin(a), F + z + 0.01),
                        (SX0 + 0.17 + 0.05 * math.sin(a * 2), y + 0.05 * math.cos(a * 2), F + z + 0.13 + 0.015 * (j % 3)), 0.008, 'rw_twine',
                        twine((kind + j) % 4, 8))
                lathe(jars, (SX0 + 0.17, y, F + z), [(0.07, 0.002), (0.075, 0.02), (0.075, 0.14), (0.055, 0.17)], 'white', 8, (200, 130), texture=GLASS,
                      uv=lambda pts: np.zeros((len(pts), 2)))
                lathe(kitchen, (SX0 + 0.17, y, F + z + 0.17), [(0.06, 0.0), (0.06, 0.02), (0.0, 0.022)], 'dark_steel', 8)
for i, (y, z) in enumerate(((1.47, 0.585), (2.92, 0.585), (1.47, 1.085), (2.92, 1.085), (1.47, 1.585), (2.92, 1.585))):
    paper(kitchen, 0, SX1 + 0.012, y, F + z, 0.44, 0.158, 1, 'bin%d' % i, (215, 165))
solid_box(kitchen, (SX0, 0.73, F), (SX1, 3.67, F + 2.05))
# Above the back door and beside it: the letter, the film and the card about it. They are on the wall to the right of the door.
paper(kitchen, 1, IN1 - 0.012, 3.0, F + 1.55, 0.42, 0.525, -1, 'letter', (210, 165))
box(kitchen, (3.45, IN1 - 0.014, F + 1.30), (3.91, IN1, F + 1.76), 'black', sides='-y -x +x +z -z')
paper(kitchen, 1, IN1 - 0.018, 3.68, F + 1.53, 0.42, 0.42, -1, 'xray', (245, 220))
paper(kitchen, 1, IN1 - 0.012, 3.68, F + 1.16, 0.22, 0.158, -1, 'note', (210, 165))
# A small shelf under them with the empty ring box, open.
box(kitchen, (2.9, IN1 - 0.2, F + 0.92), (3.9, IN1, F + 0.95), 'wood', solid=True)
box(kitchen, (3.34, IN1 - 0.14, F + 0.95), (3.42, IN1 - 0.07, F + 0.99), 'deepred')
box(kitchen, (3.355, IN1 - 0.125, F + 0.99), (3.405, IN1 - 0.085, F + 0.992), 'cream', sides='+z')
box(kitchen, (3.34, IN1 - 0.072, F + 0.99), (3.42, IN1 - 0.06, F + 1.06), 'deepred')
string_ball(kitchen, (3.7, IN1 - 0.11, F + 0.95), 0.06, 1)
# The table with a ball that Dell is winding, and a cup.
MT = np.array((3.55, 2.15, F))
box(kitchen, MT + (-0.45, -0.55, 0.70), MT + (0.45, 0.55, 0.74), 'white', (180, 134))
for dx, dy in ((-0.39, -0.49), (0.39, -0.49), (-0.39, 0.49), (0.39, 0.49)):
    box(kitchen, MT + (dx - 0.028, dy - 0.028, 0), MT + (dx + 0.028, dy + 0.028, 0.70), 'wood')
solid_box(kitchen, MT + (-0.45, -0.55, 0), MT + (0.45, 0.55, 0.74))
string_ball(kitchen, tuple(MT + (0.08, 0.2, 0.74)), 0.11, 0)
for a, b in (((0.0, 0.14), (-0.2, -0.05)), ((-0.2, -0.05), (-0.1, -0.3)), ((-0.1, -0.3), (0.2, -0.35))):
    rod(kitchen, MT + (*a, 0.748), MT + (*b, 0.748), 0.007, 'rw_twine', twine(0, 8))
hank(kitchen, MT[0] + 0.22, MT[1] - 0.12, F + 0.74, 0.2, 0.03, 2)
lathe(kitchen, tuple(MT + (-0.25, 0.28, 0.74)), [(0.038, 0.0), (0.042, 0.095), (0.034, 0.09), (0.0, 0.082)], 'red', 10)
for x, y in ((2.78, 2.35), (3.55, 1.22)):     # the two chairs, whose model has no collision
    solid_box(kitchen, (x - 0.27, y - 0.27, F), (x + 0.27, y + 0.27, F + 0.95))
kitchen.make('ar_rw_kitchen')
panes.make('ar_rw_glass')
jars.make('ar_rw_jars')

# Kitchen units and two chairs of the game.
sets.kitchen(p, (5.57, 2.42, F), 180, units=('sink', 'fridge'), style='green', wall_shelf=False, things=1, seed=4)
sets.cooker(p, (5.57, 3.93, F), 180, colour=(226, 222, 206), seed=2)


def rows_turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def add(number, where, turn=0):
    thing = p.add(number, where)
    thing.rows = rows_turn(turn) @ B.rows
    return thing


# Chairs of the game have their front at -x. The one west of the table looks east, the one south of it looks north.
add(2310, (2.78, 2.35, F + 0.5), 180)
add(2310, (3.55, 1.22, F + 0.5), -90)
add(2369, (3.92, -3.62, F + 1.05), -90)         # the till, with its keys to Dell

# ---------------------------------------------------------------------------------------------------- the signs on the barn
outside = Model(p)
paper(outside, 1, FRONT_OUT - 0.03, 1.6, 2.72, 2.7, 0.9, -1, 'door', (200, 110), 'rw_boards', SIGN_CELLS)
box(outside, (0.22, FRONT_OUT - 0.022, 2.24), (2.98, FRONT_OUT - 0.002, 3.2), 'wood', sides='-x +x +z -z -y')
# The long wall that faces the road. It leans a little, so the sign hangs clear of its foot.
paper(outside, 0, 6.09, 0.0, 2.35, 6.4, 1.6, 1, 'wall', (190, 105), 'rw_boards', SIGN_CELLS)
for y in (-2.6, 0.0, 2.6):
    box(outside, (5.93, y - 0.05, 1.5), (6.085, y + 0.05, 3.2), 'wood', sides='-y +y +z -z')
p.wall_sign([dff.merge(outside.parts())], (0, 0, 0), name='ar_rw_front')

# ---------------------------------------------------------------------------------------------------- doors, people, music
front = p.door('worn', (FRONT_DOOR[0] - 0.03, -4.42, F), 0)
back = p.door('dark', (BACK_DOOR[0] - 0.03, 4.44, F), 0)
inner = p.door('panel', (KITCHEN_DOOR[0] - 0.03, P3 + 0.05, F), 0)
music.add(p, 'radio', (TX + 0.36, -2.91, F + 1.15), 'CSR 103.9', hours=(9, 19), volume=0.25, reach=10)


def spot(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(at(x, y, z))


DELL = (4.2, -3.5)
# Dell Pruitt behind his window, and a couple on the way from San Fierro: she is enchanted, he wants his dollar back.
CROWD = [(160, DELL, (-1, 0), 'INT_SHOP, shop_cashier'),
         (41, (-2.0, -1.15), (-0.25, 1), 'ON_LOOKERS, lkaround_loop'),
         (94, (-0.35, 0.65), (-1, 0.25), 'COP_AMBIENT, Coplook_loop')]
def room_box():
    v = np.vstack([t.world(q.v) for t in p.room if not getattr(t, 'outside', False) for q in t.parts])
    return v.min(0), v.max(0)


low, high = room_box()
box_text = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = '''[Indoor.RoadsideWonder]
Box=%s
NameText=The Wonder
Sky=4
Street=1

[Crowd.RoadsideWonder]
Center=%s
%s
''' % (box_text, spot(0, 0), '\n'.join('Ped%d=%d, %s, %d\nPed%dAnim=%s' % (i + 1, model, spot(*xy), heading(*look), i + 1, anim)
                                      for i, (model, xy, look, anim) in enumerate(CROWD)))

# ---------------------------------------------------------------------------------------------------- what must work
p.explain('mirrored: des_woodslats2', 'the lining of the walls is plain boards, without writing or any one-way detail')
p.street = at(2.05, -7.0, 0.3)
p.opening((FRONT_DOOR[0], FRONT_OUT, F - 0.005), (FRONT_DOOR[1], IN0, TOP))
p.opening((BACK_DOOR[0], IN1, F - 0.005), (BACK_DOOR[1], BACK_OUT, TOP))
p.goals = {name: at(x, y, F + 0.3) for name, x, y in (
    ('inside the front door', 2.05, -3.6), ('at the ticket window', 2.75, -3.5), ('Dell in the booth', *DELL), ('the start of the corridor', 0.2, -3.5),
    ('the potato', -3.35, -3.35), ('the coin', -0.05, -3.35), ('the curtain', -4.8, -2.9), ('before the Wonder', -2.5, -1.2),
    ('west of the Wonder', -4.9, 1.35), ('behind the Wonder', -2.5, 3.7), ('the knot table', -0.3, 2.55), ('the logbook', 0.15, -1.55),
    ('the way out', 1.5, -1.15), ('the little balls', 2.4, -0.45), ('the postcards', 3.55, -2.1), ('the kitchen', 2.3, 2.2),
    ('the X-ray', 3.6, 3.7), ('outside the back door', 2.05, 5.7))}
EYES = [at(x, y, z) for x, y, z in ((2.05, -3.6, 1.7), (2.8, -3.3, 1.7), (-0.2, -3.6, 1.7), (-4.8, -3.0, 1.7), (-4.8, 0.0, 1.7), (-1.0, -1.4, 1.7),
                                    (-4.8, 3.4, 1.7), (-0.3, 3.4, 1.7), (2.0, -0.8, 1.7), (4.6, -0.6, 1.7), (2.2, 1.2, 1.7), (2.1, 3.5, 1.7),
                                    (4.3, 3.0, 1.7), (2.05, -3.9, 1.7))]


# ---------------------------------------------------------------------------------------------------- pictures
SHARP = txd.image


def shot(things, eye, target, size, fov, **kw):
    """The pictures of the kit use textures of 128 points. Our signs are parts of large ones, which need more."""
    txd.image = lambda archive, texture, size_=128: SHARP(archive, texture, 1024 if texture in ('rw_atlas', 'rw_boards', 'rw_string') else 256)
    im = scene.picture(things, eye, target, size, fov, **kw)
    txd.image = SHARP
    return im


p.texture('rw_atlas', ATLAS)


def old_photo(name, eye, target, size_of_ball, man):
    """The ball as it was, with Dell beside it: our own model, smaller, photographed in the room."""
    path = os.path.join(TMP, 'photo_%s.png' % name)
    if not os.path.exists(path):
        ball_thing = next(t for t in p.new if t.name == 'ar_rw_ball')
        keep = [t for t in p.things() if t is not ball_thing and t.name not in ('ar_rw_show', 'ar_rw_cases', 'ar_rw_glass')]
        part = ball_thing.parts[0]
        floor = at(BALL[0], BALL[1], F)
        small = dff.Part(floor + (ball_thing.world(part.v) - floor) * size_of_ball - ball_thing.position, part.t, part.mat, part.materials, part.uv,
                         part.normal, part.day, part.night, flags=part.flags)
        parts = [small] if size_of_ball < 1 else ball_thing.parts
        keep.append(scene.Thing(ball_thing.name, ball_thing.archive, ball_thing.position, B.rows, parts, None, ball_thing.number))
        if man:
            keep.append(film.person('cwmohb2', at(*man, F), eye))
        shot(keep, at(*eye), at(*target), (512, 384), 70).save(path)
    return Image.open(path).convert('RGB')


def sepia(im):
    from PIL import ImageFilter, ImageOps
    return ImageOps.colorize(ImageOps.grayscale(im), (48, 32, 20), (244, 228, 192)).filter(ImageFilter.GaussianBlur(0.5))


PHOTOS = (('1951', (-0.2, -1.7, 1.45), (-2.0, 1.2, 0.85), 0.3, (-1.7, 1.0)), ('1968', (0.1, -1.9, 1.6), (-2.1, 1.3, 0.95), 0.65, (-1.0, 0.8)),
          ('1985', (0.5, -2.0, 1.75), (-2.1, 1.3, 1.1), 0.92, (-0.8, 0.5)))


def cards():
    """The postcards show the Wonder, and the framed photos of the corridor its earlier years."""
    from PIL import ImageOps
    today = old_photo('today', (0.2, -1.9, 2.0), (-2.4, 1.35, 1.2), 1.0, None)
    for name, picture_, words in (('card0', today, 'GREETINGS FROM THE WONDER'),
                                  ('card1', old_photo('near', (-1.1, -1.0, 1.7), (-2.6, 1.35, 1.3), 1.0, None), 'STILL GROWING'),
                                  ('card2', sepia(old_photo('1951', *PHOTOS[0][1:])), 'HUMBLE BEGINNINGS')):
        im = Image.new('RGB', (256, 176), (244, 240, 228))
        im.paste(ImageOps.fit(picture_, (240, 140)), (8, 8))      # cut to shape, so that the ball stays round
        d = ImageDraw.Draw(im)
        text(d, (128, 162), words, 22, DARKRED, 'impact', 236)
        x, y, w, h = CARD_BOXES[name]
        ATLAS.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    p.texture('rw_atlas', ATLAS)


cards()
# The photos on the front wall of the corridor, one for each age of the ball.
for k, (year, *rest) in enumerate(PHOTOS):
    im = sepia(old_photo(year, *rest))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 330, 511, 383), fill=(232, 222, 194))
    text(d, (256, 357), 'June %s' % year, 40, INK, 'Inkfree', 480)
    sets.picture(p, (-3.3 + 1.5 * k, IN0 + 0.004, F), 90, image=im, name='rw_photo%d' % k, width=0.72, height=0.54, z=1.6, seed=k)

# ---------------------------------------------------------------------------------------------------- the boards by the road
# (name of the sign, world x, world y, the direction that the front looks to in degrees: 0 is north)
ROADSIDE = (('one', -1522.0, 1855.5, 90), ('two', -1491.0, 2062.0, 0), ('three', -1492.6, 2008.0, 0))


def road_boards():
    """Three painted boards on posts. They stand far from the barn."""
    for name, x, y, facing in ROADSIDE:
        m = Model(p)
        for way in (-1, 1):     # painted on both sides
            paper(m, 1, way * 0.045, 0.0, 2.05, 2.56, 1.6, way, name, (205, 110), 'rw_boards', SIGN_CELLS)
        box(m, (-1.34, -0.04, 1.19), (1.34, 0.04, 1.25), 'wood')
        box(m, (-1.34, -0.04, 2.85), (1.34, 0.04, 2.91), 'wood')
        for side in (-1, 1):
            box(m, (side * 1.31 - 0.035, -0.04, 1.25), (side * 1.31 + 0.035, 0.04, 2.85), 'wood')
            box(m, (side * 0.9 - 0.07, -0.035, -0.9), (side * 0.9 + 0.07, 0.035, 1.19), 'wood', solid=True)
        solid_box(m, (-1.34, -0.05, 1.19), (1.34, 0.05, 2.91))
        p.roadside_sign([dff.merge(m.parts())], x, y, facing, m.solid, name='ar_rw_%s' % name)


road_boards()


# ---------------------------------------------------------------------------------------------------- the pictures of the report
def people():
    return [film.person(model, at(*xy, F), at(xy[0] + look[0], xy[1] + look[1], F)) for model, xy, look in
            zip(('cwmohb2', 'hfori', 'wmori'), *zip(*((c[1], c[2]) for c in CROWD)))]


def sheet(path, views):
    w, h = views[0].size
    out = Image.new('RGB', (w * 2, h * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (w * (i % 2), h * (i // 2)))
    out.save(path + '.tmp.png')
    os.replace(path + '.tmp.png', path)


def look():
    """progress.png: the best views. plan.png: the floor from above, with the ways of the doors."""
    things = p.things() + people()
    sign = p.roadside[2]
    view = lambda e, t, f, size=(800, 500), what=things: shot(what, at(*e), at(*t), size, f)
    road = list(scene.ground([sign.position])) + [sign]
    sheet(os.path.join(OUT, 'progress.png'), [
        view((-0.3, -1.9, 2.05), (-2.9, 1.7, 1.15), 82), view((0.2, -3.75, 1.7), (-3.6, -2.7, 1.1), 75),
        view((2.0, -3.9, 1.8), (3.6, -0.9, 1.2), 85), view((2.25, 0.85, 2.1), (3.5, 3.9, 0.85), 85),
        view((13, -15, 3.2), (1.5, -3, 2.0), 55, what=p.things()),
        shot(road, sign.position + (1.0, 9.0, 2.0), sign.position + (0, 0, 1.7), (800, 500), 55)])
    g = B.position[2]
    above = lambda eye, target, fov, size, **kw: shot(things, at(*eye), at(*target), size, fov, cut=g + 2.0, swings=p, **kw)
    above((0, -0.05, 12.2), (0, 0, 0), 55, (1600, 1100)).save(os.path.join(OUT, 'plan.png'))
    sheet(os.path.join(TMP, 'seats.png'), [above((3.2, 1.75, 4.6), (3.2, 1.76, 0), 50, (800, 800)), above((3.7, -3.4, 4.6), (3.7, -3.39, 0), 50, (800, 800)),
                                           above((-1.2, 1.1, 4.6), (-1.2, 1.11, 0), 60, (800, 800)), above((-2.4, -3.2, 5.0), (-2.4, -3.19, 0), 60, (800, 800))])


if __name__ == '__main__':
    for t in p.things():
        for q in t.parts:
            for material in q.materials:
                if material['texture']:
                    txd.image(t.archive, material['texture'])
    if 'look' in sys.argv:
        look()
        sys.exit()
    problems = p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save())
    look()
