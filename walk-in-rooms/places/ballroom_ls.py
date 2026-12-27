"""The Marigold Ballroom of 1928, in Jefferson: the back half of the old corner block with the painted shop fronts, east of the
railway. It still opens every afternoon for a handful of dancers over sixty.

The street sides of the block have missions of the game within 30 m, so the ballroom door is in the plain east wall, on the yard of
the church, where no mission point is nearer than 30 m. The shop fronts on the north and west stay painted, and the rest of the block
stays closed behind our walls.

A wide worn floor of inlaid wood, a stage with a painted shell and music stands, a mirror ball that turns, round tables along the
walls under the photographs of the couples of each decade, a tea counter, a cloakroom with numbers, a rack of dance shoes and a
record cabinet beside the stage. One table is laid for two.

All positions are (u, v, z): u goes east from the west wall of the room, v goes north from its south wall, z is up from the floor."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import film
import life
import moving
import music
import scene
import sets
from place import Place

p = Place('BallroomLS', 'laejeffers06', (2190, -1324), 100720, shared=True)
building = p.building
ORIGIN = building.position            # the building is not turned

X0, Y0 = 2189.4 - ORIGIN[0], -1337.8 - ORIGIN[1]        # the south-west corner of the room, in the frame of the building
W, D = 14.5, 18.2
F = 23.06 - ORIGIN[2]                 # our floor, 8 cm over the yard
H = 4.54                              # ceiling over the floor; the roof of the building is at 4.71
EAST_OUT = 2204.2 - ORIGIN[0]         # the outer face of the east wall
DOOR_V = (1.45, 3.29)                 # the opening of the double door in the east wall
DOOR_HIGH = 2.07
GROUND = 22.98 - ORIGIN[2] - F        # the yard, under our floor


def local(u, v, z=0.0):
    return (X0 + u, Y0 + v, F + z)


def world(u, v, z=0.0):
    return p.world(local(u, v, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='timesbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(a, seed, amount):
    rng = np.random.default_rng(seed)
    return Image.fromarray(np.clip(a + rng.normal(0, amount, a.shape[:2])[..., None], 0, 255).astype(np.uint8))


def blotches(a, seed, count, depth, radius):
    """Darker and lighter patches, for age. A patch that crosses an edge goes on at the other edge."""
    rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(count):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(*radius)
        dx, dy = np.abs(xx - x), np.abs(yy - y)
        far = np.hypot(np.minimum(dx, w - dx), np.minimum(dy, h - dy))
        a *= 1 - rng.uniform(-depth * 0.4, depth) * np.clip(1 - far / r, 0, 1)[..., None]
    return a


WOODS = {'oak': (170, 118, 66), 'light': (206, 160, 98), 'walnut': (96, 58, 36), 'cherry': (142, 72, 42), 'dark': (66, 40, 28)}


def parquet():
    """The dance floor: a border of dark lines, a field of parquet squares with their grain turned in turn, and a star in the middle.
    It is pale and shining where everybody turned."""
    ppm = 112
    w, h = round(9.1 * ppm), round(10.2 * ppm)
    rng = np.random.default_rng(5)
    image = Image.new('RGB', (w, h), WOODS['walnut'])
    d = ImageDraw.Draw(image)

    def shade(name, spread=0.09):
        k = rng.uniform(1 - spread, 1 + spread)
        return tuple(int(min(255, c * k)) for c in WOODS[name])

    def ring(inset, width, name):
        d.rectangle((inset, inset, w - 1 - inset, h - 1 - inset), outline=WOODS[name], width=width)

    inner = 62
    side = (w - 2 * inner) / 16
    rows = math.ceil((h - 2 * inner) / side)
    for i in range(16):
        for j in range(rows):
            x, y = inner + i * side, inner + j * side
            wood = 'oak' if (i + j) % 2 else 'light'
            for k in range(4):
                box = (x, y + k * side / 4, x + side, y + (k + 1) * side / 4) if (i + j) % 2 else (x + k * side / 4, y, x + (k + 1) * side / 4, y + side)
                d.rectangle(box, fill=shade(wood), outline=shade('cherry'))
    d.rectangle((0, h - inner, w, h), fill=WOODS['walnut'])
    ring(0, 14, 'dark')
    ring(16, 6, 'light')
    ring(24, 20, 'cherry')
    ring(46, 5, 'light')
    ring(53, 9, 'dark')
    for x in range(30, w - 30, 46):         # small diamonds in the red band
        for y in (34, h - 35):
            d.polygon([(x, y - 8), (x + 10, y), (x, y + 8), (x - 10, y)], fill=WOODS['light'])
    for y in range(30, h - 30, 46):
        for x in (34, w - 35):
            d.polygon([(x - 8, y), (x, y - 10), (x + 8, y), (x, y + 10)], fill=WOODS['light'])
    cx, cy = w / 2, h / 2
    for r, name in ((214, 'dark'), (204, 'light'), (190, 'cherry'), (168, 'light'), (160, 'oak')):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WOODS[name])
    for points, long, short in ((8, 158, 46), (8, 100, 30)):
        turn = 0 if long > 120 else math.pi / 8
        for k in range(points):
            a = turn + k * 2 * math.pi / points
            tip = (cx + long * math.cos(a), cy + long * math.sin(a))
            for sign, name in ((-1, 'walnut'), (1, 'light' if long > 120 else 'cherry')):
                b = a + sign * math.pi / points
                d.polygon([(cx, cy), (cx + short * math.cos(b), cy + short * math.sin(b)), tip], fill=WOODS[name])
    d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=WOODS['dark'])
    a = np.asarray(image, float)
    yy, xx = np.mgrid[0:h, 0:w]
    radius = np.hypot((xx - cx) / (w * 0.43), (yy - cy) / (h * 0.43))
    shine = np.clip(1 - radius, 0, 1) ** 0.8
    a = a * (0.92 + 0.3 * shine[..., None]) + shine[..., None] * np.array((22, 20, 16))
    # The path where the couples went round: paler, with fine scratches.
    path = np.exp(-((radius - 0.66) / 0.13) ** 2)[..., None]
    a = a * (1 - 0.16 * path) + 0.16 * path * np.array((196, 168, 128))
    # Reflections of the two lamps and the mirror ball.
    for x, y, rx, ry, strength in ((cx, h * 0.17, 90, 190, 55), (cx, h * 0.83, 90, 190, 55), (cx - 130, cy + 80, 60, 110, 34)):
        a += strength * np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))[..., None]
    scratches = Image.new('L', (w, h), 0)
    s = ImageDraw.Draw(scratches)
    for _ in range(900):
        angle, r = rng.uniform(0, 2 * math.pi), rng.normal(0.62, 0.12)
        x, y = cx + r * w * 0.43 * math.cos(angle), cy + r * h * 0.43 * math.sin(angle)
        t = angle + math.pi / 2 + rng.normal(0, 0.25)
        length = rng.uniform(6, 34)
        s.line((x, y, x + length * math.cos(t), y + length * math.sin(t)), fill=int(rng.uniform(30, 90)), width=1)
    a += np.asarray(scratches, float)[..., None] * 0.32
    a = blotches(a, 6, 60, 0.12, (20, 130))
    p.texture('mb_parquet', noise(a, 7, 4).resize((1024, 1024), Image.LANCZOS), plain=True)


def surfaces():
    rng = np.random.default_rng(3)
    a = np.zeros((256, 256, 3))                       # plain boards around the dance floor
    for k in range(8):
        x = k * 32
        a[:, x:x + 32] = np.array((128, 86, 54)) * rng.uniform(.85, 1.1)
        a[:, x:x + 2] *= .6
        joint = int(rng.uniform(0, 250))
        a[joint:joint + 2, x:x + 32] *= .6
    a *= 1 + rng.normal(0, .045, (1, 256, 1))
    p.texture('mb_boards', noise(blotches(a, 4, 18, .16, (10, 50)), 8, 4), plain=True)

    image = Image.new('RGB', (256, 256), (104, 64, 40))     # one panel of the wainscot, 1 m wide and 1.15 m high
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 256, 18), fill=(132, 86, 52))
    d.rectangle((0, 18, 256, 24), fill=(62, 36, 24))
    d.rectangle((0, 228, 256, 256), fill=(66, 40, 26))
    for inset, colour in ((0, (58, 34, 22)), (6, (146, 98, 60)), (12, (78, 46, 30)), (26, (124, 78, 48)), (30, (112, 70, 44))):
        d.rectangle((24 + inset, 44 + inset, 232 - inset, 208 - inset), fill=colour)
    a = np.asarray(image, float) * (1 + rng.normal(0, .05, (1, 256, 1)))
    p.texture('mb_panel', noise(blotches(a, 9, 14, .18, (10, 60)), 10, 4), plain=True)

    a = np.full((256, 256, 3), (226, 208, 166), float)
    p.texture('mb_plaster', noise(blotches(a, 11, 45, .06, (12, 80)), 12, 3), plain=True)

    image = Image.new('RGB', (256, 128), (44, 78, 74))      # the frieze: fans in gold, 1 m wide
    d = ImageDraw.Draw(image)
    gold, pale = (204, 164, 84), (232, 208, 140)
    d.rectangle((0, 0, 256, 9), fill=gold)
    d.rectangle((0, 117, 256, 128), fill=gold)
    for cx in (0, 128, 256):
        for k, r in enumerate((86, 70, 54, 38, 22)):
            d.pieslice((cx - r, 112 - r, cx + r, 112 + r), 180, 360, fill=(gold, (44, 78, 74), pale, (44, 78, 74), gold)[k])
        for angle in range(200, 341, 28):
            d.line((cx, 112, cx + 84 * math.cos(math.radians(angle)), 112 + 84 * math.sin(math.radians(angle))), fill=gold, width=2)
    p.texture('mb_frieze', noise(blotches(np.asarray(image, float), 13, 20, .2, (8, 40)), 14, 4), plain=True)

    x = np.tile(np.arange(256), (256, 1))
    fold = 0.62 + 0.38 * np.abs(np.sin(x / 256 * 5 * math.pi + 0.5 * np.sin(x / 40))) ** 1.5
    a = fold[..., None] * np.array((140, 30, 40), float)
    a[232:240] = a[232:240] * 0.3 + np.array((200, 160, 80)) * 0.7
    p.texture('mb_velvet', noise(a, 15, 4), plain=True)

    w, h = 1024, 512                                          # the painted shell, seen from the front
    image = Image.new('RGB', (w, h), (52, 96, 104))
    d = ImageDraw.Draw(image)
    sun = (w / 2, h - 30)
    for k in range(24):
        a0 = 180 + k * 7.5
        colour = ((236, 206, 130), (210, 142, 82), (236, 206, 130), (78, 130, 128))[k % 4]
        d.pieslice((sun[0] - 620, sun[1] - 620, sun[0] + 620, sun[1] + 620), a0, a0 + 7.5, fill=colour)
    for r, colour in ((190, (120, 62, 52)), (172, (238, 190, 90)), (136, (246, 214, 130)), (96, (250, 232, 170))):
        d.ellipse((sun[0] - r, sun[1] - r, sun[0] + r, sun[1] + r), fill=colour)
    for r in (250, 330, 420):
        d.arc((sun[0] - r, sun[1] - r, sun[0] + r, sun[1] + r), 180, 360, fill=(120, 72, 56), width=7)
    for k, angle in enumerate(range(188, 360, 16)):
        x, y = sun[0] + 375 * math.cos(math.radians(angle)), sun[1] + 375 * math.sin(math.radians(angle))
        d.polygon([(x, y - 17), (x + 5, y - 5), (x + 17, y), (x + 5, y + 5), (x, y + 17), (x - 5, y + 5), (x - 17, y), (x - 5, y - 5)], fill=(248, 236, 190))
    a = np.asarray(image, float)
    p.texture('mb_shell', noise(blotches(a, 16, 40, .22, (16, 90)), 17, 6), plain=True)
    p.texture('mb_paint', noise(np.full((64, 64, 3), 236, float), 18, 3), plain=True)


parquet()
surfaces()

# ---------------------------------------------------------------------------------------------------------------- papers
INK, CREAM, RED, BLUE, GOLD_INK = (38, 30, 26), (236, 226, 196), (132, 34, 30), (30, 48, 104), (214, 174, 90)
CELLS, ATLASES, _shelf = {}, [], [0, 0, 0]


def cell(name, image):
    w, h = image.size
    x, y, row = _shelf
    if x + w > 1024:
        x, y, row = 0, y + row + 4, 0
    if not ATLASES or y + h > 1024:
        ATLASES.append(Image.new('RGB', (1024, 1024), CREAM))
        x, y, row = 0, 0, 0
    ATLASES[-1].paste(image, (x, y))
    CELLS[name] = ('mb_papers%d' % len(ATLASES), (x + 1) / 1024, (y + 1) / 1024, (x + w - 1) / 1024, (y + h - 1) / 1024)
    _shelf[:] = [x + w + 4, y, max(row, h)]


def paper(name, size, ground, lines, border=None):
    """lines: (text, height as a share, letter size, colour, font[, left edge as a share])."""
    w, h = size
    image = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(image)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(2, w // 110))
    for text, y, letters, colour, face, *left in lines:
        f = font(letters, face)
        room = w * (0.93 - left[0]) if left else w * 0.88
        while d.textlength(text, font=f) > room and f.size > 8:
            f = font(f.size - 1, face)
        d.text((left[0] * w if left else w / 2, y * h), text, font=f, fill=colour, anchor='lm' if left else 'mm')
    a = blotches(np.asarray(image, float), len(name), 5, .1, (w / 12, w / 4))
    cell(name, noise(a, len(name) + 1, 3))


paper('name', (1024, 160), (38, 60, 56), [('MARIGOLD BALLROOM', .52, 100, GOLD_INK, 'timesbd')], GOLD_INK)
paper('rules', (480, 640), CREAM, [
    ('HOUSE RULES', .07, 58, RED, 'timesbd'), ('Marigold Ballroom, 1928', .135, 28, INK, 'timesi')]
      + [(line, .215 + .054 * i, 29, INK, 'times', .07) for i, line in enumerate((
          'I.  A gentleman asks. A lady may', '     decline and owes no reason.',
          'II.  Daylight shall be seen between', '     partners.',
          'III.  Hats and coats go to the', '     cloakroom.',
          'IV.  No gum and no politics.',
          'V.  The floor turns one way only.',
          'VI.  Nobody who has danced here', '     longer than the Management',
          '     has been alive is to be hurried.'))]
      + [('BY ORDER OF THE MANAGEMENT', .89, 27, INK, 'timesbd')], INK)
paper('hours', (320, 256), (38, 60, 56), [('AFTERNOON', .19, 46, CREAM, 'timesbd'), ('DANCING', .38, 46, CREAM, 'timesbd'),
                                           ('every day 2 till 8', .62, 30, GOLD_INK, 'timesbd'), ('admission $1 with tea', .81, 27, CREAM, 'timesi')], GOLD_INK)
paper('tea', (320, 288), (44, 52, 46), [('TEA', .14, 46, (230, 234, 222), 'segoepr'), ('Tea, the pot   50c', .38, 30, (230, 234, 222), 'segoepr', .08),
                                         ('Lemonade      35c', .54, 30, (230, 234, 222), 'segoepr', .08),
                                         ('Seed cake     40c', .70, 30, (230, 234, 222), 'segoepr', .08),
                                         ('Jam tart        25c', .86, 30, (230, 234, 222), 'segoepr', .08)], (130, 92, 60))
paper('cloak', (384, 96), (38, 60, 56), [('CLOAKROOM', .52, 58, GOLD_INK, 'timesbd')], GOLD_INK)
paper('cards', (256, 96), CREAM, [('DANCE CARDS', .33, 34, RED, 'timesbd'), ('take one, and a pencil', .72, 22, INK, 'timesi')], INK)
paper('dancecard', (256, 384), (244, 236, 214), [('MARIGOLD', .07, 30, RED, 'timesbd'), ('Dance Card', .14, 24, INK, 'timesi')]
      + [(line, .26 + .09 * i, 25, BLUE, 'segoepr', .05) for i, line in enumerate((
          '1 Waltz      Walter', '2 Foxtrot    Walter', '3 Two-step  Walter', '4 Tango      Walter',
          '5 Quickstep Walter', '6 Rumba     Walter', '7 Polka       Walter', '8 Last waltz  Walter'))], RED)
paper('blankcard', (128, 192), (244, 236, 214), [('Dance Card', .12, 20, RED, 'timesi')]
      + [('%d ...............' % i, .2 + .095 * i, 16, INK, 'times', .08) for i in range(1, 9)], RED)
paper('record', (192, 192), (24, 22, 24), [('WALTZES', .42, 30, CREAM, 'timesbd'), ('for dancing', .62, 24, CREAM, 'timesi')], (150, 130, 90))
paper('sheet', (192, 256), (240, 234, 216), [('Valse Lente', .08, 24, INK, 'timesi')]
      + [('=' * 13, .2 + .11 * i, 22, INK, 'times') for i in range(7)])
for year in ('1928', '1930s', '1940s', '1950s', '1960s', '1970s', '1980s'):
    paper('y' + year, (128, 48), (188, 150, 84), [(year, .52, 30, (40, 26, 12), 'timesbd')], (90, 66, 30))
paper('champions', (384, 64), (188, 150, 84), [('WALTER & JUNE  -  FIRST PRIZE 1956', .52, 24, (40, 26, 12), 'timesbd')], (90, 66, 30))
for n in range(1, 13):
    paper('tag%d' % n, (48, 48), (196, 158, 90), [(str(n), .52, 27, (40, 26, 12), 'timesbd')], (90, 66, 30))
for n, atlas in enumerate(ATLASES):
    p.texture('mb_papers%d' % (n + 1), atlas)

# ---------------------------------------------------------------------------------------------------------------- the room
s = sets.Set(p, 'room', local(0, 0), -90, 3)      # facing -90: the set has the axes of the building, so it counts in (u, v, z)
q = s.mesh
PAINT, WOOD, BRASSY = 'mb_paint', 'cj_wood1', 'metalic_64'
BRASS, IRON, BLACK, WHITE, DARKWOOD, TRIM = (224, 178, 92), (70, 68, 70), (26, 24, 26), (255, 255, 255), (112, 72, 52), (168, 122, 88)
GILT, IVORY = (214, 168, 80), (244, 232, 202)


def box(u0, v0, z0, u1, v1, z1, texture=WOOD, colour=WHITE, skip='', tile=1.0, solid=False, light=1.0):
    q.box((u0, v0, z0), (u1, v1, z1), texture, colour, tile, False, skip, light=light)
    if solid:
        q.solid((u0, v0, z0), (u1, v1, z1))


def face(points, normal, texture=PAINT, colour=WHITE, light=None, uv=None, tile=1.0, fit=False):
    q.face(points, normal, texture, colour, tile, fit, light, uv)


def rod(a, b, radius, colour=BRASS, sides=6, end=None, texture=BRASSY, caps=False):
    q.rod(a, b, radius, texture, colour, sides, caps, end)


def disc(u, v, z, radius, texture=PAINT, colour=WHITE, sides=10, light=None, up=1):
    face([(u + radius * math.cos(k), v + radius * math.sin(k), z) for k in np.arange(sides) * 2 * math.pi / sides], (0, 0, up),
         texture, colour, light)


def upright(u, v, z0, z1, radius, colour, sides=8, end=None, texture=PAINT, top=True):
    """A post or a pot. Nobody sees it from below."""
    rod((u, v, z0), (u, v, z1), radius, colour, sides, end, texture)
    if top:
        disc(u, v, z1, radius if end is None else end, texture, colour, sides)


def card(name, corners, normal, light=1.0):
    """A paper of the sheet. corners: lower left, lower right, upper right, upper left, as who reads it sees them."""
    texture, u0, v0, u1, v1 = CELLS[name]
    face(corners, normal, texture, light=light, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def on_wall(name, wall, along, z, width, height, out=0.012, light=1.0):
    """A paper on a wall. wall: 'S', 'N', 'W' or 'E'. along: u on S and N, v on W and E."""
    w, h = width / 2, height / 2
    normal, at, right = {'S': ((0, 1, 0), (along, out, z), (-1, 0, 0)), 'N': ((0, -1, 0), (along, D - out, z), (1, 0, 0)),
                         'W': ((1, 0, 0), (out, along, z), (0, 1, 0)), 'E': ((-1, 0, 0), (W - out, along, z), (0, -1, 0))}[wall]
    at, right, up = np.array(at, float), np.array(right, float), np.array((0, 0, 1.0))
    card(name, [at - right * w - up * h, at + right * w - up * h, at + right * w + up * h, at - right * w + up * h], normal, light)


def lying(name, u, v, z, width, height, angle=0.0):
    """A paper on a table. angle: 0 is read by someone who looks north, counter-clockwise."""
    a = math.radians(angle)
    right, up = np.array((math.cos(a), math.sin(a), 0)) * width / 2, np.array((-math.sin(a), math.cos(a), 0)) * height / 2
    at = np.array((u, v, z), float)
    card(name, [at - right - up, at + right - up, at + right + up, at - right + up], (0, 0, 1))


def wall_box(wall, a0, a1, z0, z1, depth, texture=WOOD, colour=WHITE, light=1.0):
    """Something long on a wall: a moulding or a pilaster."""
    low, high, skip = {'S': ((a0, 0), (a1, depth), 'y'), 'N': ((a0, D - depth), (a1, D), 'Y'),
                       'W': ((0, a0), (depth, a1), 'x'), 'E': ((W - depth, a0), (W, a1), 'X')}[wall]
    box(*low, z0, *high, z1, texture, colour, skip, light=light)


def wall_face(wall, a0, a1, z0, z1, texture, tile_u, tile_z, z_base, light, out=0.0):
    """A stretch of wall with a texture that repeats every tile_u metres along it and tile_z metres up from z_base."""
    normal = {'S': (0, 1, 0), 'N': (0, -1, 0), 'W': (1, 0, 0), 'E': (-1, 0, 0)}[wall]
    at = {'S': lambda a, z: (a, out, z), 'N': lambda a, z: (a, D - out, z), 'W': lambda a, z: (out, a, z), 'E': lambda a, z: (W - out, a, z)}[wall]
    sign = {'S': -1, 'N': 1, 'W': 1, 'E': -1}[wall]
    pts = [at(a0, z0), at(a1, z0), at(a1, z1), at(a0, z1)]
    uv = [(sign * a / tile_u, -(z - z_base) / tile_z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]
    q.face(pts, normal, texture, WHITE, light=light, uv=uv)


# ---- floor: the inlaid dance floor, and plain boards around it
FU0, FU1, FV0, FV1 = 2.7, 11.8, 4.5, 14.7
face([(FU0, FV0, 0), (FU1, FV0, 0), (FU1, FV1, 0), (FU0, FV1, 0)], (0, 0, 1), 'mb_parquet', light=1.02,
     uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
for u0, v0, u1, v1 in ((0, 0, W, FV0), (0, FV1, W, D), (0, FV0, FU0, FV1), (FU1, FV0, W, FV1)):
    face([(u0, v0, 0), (u1, v0, 0), (u1, v1, 0), (u0, v1, 0)], (0, 0, 1), 'mb_boards', (240, 226, 214), 0.92, tile=2.0)
q.collision.add_faces(np.array([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], float), np.array([(0, 1, 2), (0, 2, 3)]), 4)

# ---- walls: panels up to the elbow, plaster above, the frieze and the cornice
WAINSCOT = 1.15
for wall, length in (('S', W), ('N', W), ('W', D), ('E', D)):
    spans = [(0, length)]
    if wall == 'E':
        spans = [(0, DOOR_V[0]), (DOOR_V[1], D)]
        wall_face(wall, *DOOR_V, DOOR_HIGH, H, 'mb_plaster', 2.0, 2.0, 0, 0.93)
    for a0, a1 in spans:
        wall_face(wall, a0, a1, 0, WAINSCOT, 'mb_panel', 1.0, WAINSCOT, 0, 0.95)
        wall_face(wall, a0, a1, WAINSCOT, 3.62, 'mb_plaster', 2.0, 2.0, 0, 0.93)
        wall_box(wall, a0, a1, WAINSCOT, WAINSCOT + 0.055, 0.05, colour=TRIM)
    wall_face(wall, 0, length, 3.62, 4.12, 'mb_frieze', 1.0, 0.5, 3.62, 0.96, out=0.004)
    wall_face(wall, 0, length, 4.12, H, 'mb_plaster', 2.0, 2.0, 0, 0.88)
    wall_box(wall, 0, length, 3.57, 3.62, 0.05, PAINT, GILT)
    wall_box(wall, 0, length, 4.12, 4.20, 0.08, PAINT, IVORY, 0.95)
    wall_box(wall, 0, length, H - 0.2, H - 0.1, 0.11, PAINT, IVORY, 0.95)
    wall_box(wall, 0, length, H - 0.1, H, 0.17, PAINT, IVORY, 0.95)
for low, high in (((-0.1, -0.1), (W + 0.1, 0)), ((-0.1, D), (W + 0.1, D + 0.1)), ((-0.1, 0), (0, D)),
                  ((W, 0), (W + 0.1, DOOR_V[0])), ((W, DOOR_V[1]), (W + 0.1, D))):
    q.solid((*low, 0), (*high, H))
q.solid((W, DOOR_V[0], DOOR_HIGH), (W + 0.1, DOOR_V[1], H))
# the passage through the outer wall
OUT_U = EAST_OUT - X0
for v, inward in ((DOOR_V[0], 1), (DOOR_V[1], -1)):
    face([(W, v, -0.005), (OUT_U, v, -0.005), (OUT_U, v, DOOR_HIGH), (W, v, DOOR_HIGH)], (0, inward, 0), 'mb_plaster', (200, 190, 170))
face([(W, DOOR_V[0], DOOR_HIGH), (OUT_U, DOOR_V[0], DOOR_HIGH), (OUT_U, DOOR_V[1], DOOR_HIGH), (W, DOOR_V[1], DOOR_HIGH)], (0, 0, -1), 'mb_plaster',
     (190, 180, 160))
face([(W, DOOR_V[0], 0), (OUT_U, DOOR_V[0], 0), (OUT_U, DOOR_V[1], 0), (W, DOOR_V[1], 0)], (0, 0, 1), WOOD, (150, 112, 82))
q.collision.add_faces(np.array([(W, DOOR_V[0], 0), (OUT_U, DOOR_V[0], 0), (OUT_U, DOOR_V[1], 0), (W, DOOR_V[1], 0)], float),
                      np.array([(0, 1, 2), (0, 2, 3)]), 4)
# the casing around the door, inside
for v0, v1 in ((DOOR_V[0] - 0.11, DOOR_V[0]), (DOOR_V[1], DOOR_V[1] + 0.11)):
    wall_box('E', v0, v1, 0, DOOR_HIGH, 0.035, colour=DARKWOOD)
wall_box('E', DOOR_V[0] - 0.14, DOOR_V[1] + 0.14, DOOR_HIGH, DOOR_HIGH + 0.13, 0.05, colour=DARKWOOD)

# ---- ceiling: plaster in coffers, beams, and a rosette over each lamp
face([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], (0, 0, -1), 'mb_plaster', (236, 232, 222), 0.9, tile=3.0)
BEAMS_V, BEAMS_U = (3.6, 7.6, 12.0, 15.2), (3.35, 11.15)
for v in BEAMS_V:
    box(0, v - 0.12, H - 0.24, W, v + 0.12, H, WOOD, (128, 90, 66), 'xXZ')
    for u in (0.17, W - 0.17):              # a carved bracket where it meets the wall
        box(u - 0.17, v - 0.09, H - 0.42, u + 0.17, v + 0.09, H - 0.24, WOOD, (108, 74, 54), 'Z')
for u in BEAMS_U:
    box(u - 0.09, 0, H - 0.17, u + 0.09, D, H, WOOD, (118, 82, 60), 'yYZ')
for v0, v1 in zip((0,) + BEAMS_V, BEAMS_V + (D,)):
    for u0, u1 in zip((0,) + BEAMS_U, BEAMS_U + (W,)):
        a, b, c, d = u0 + 0.35, u1 - 0.35, v0 + 0.35, v1 - 0.35
        for x0, y0, x1, y1 in ((a, c, b, c + 0.06), (a, d - 0.06, b, d), (a, c + 0.06, a + 0.06, d - 0.06), (b - 0.06, c + 0.06, b, d - 0.06)):
            face([(x0, y0, H - 0.008), (x1, y0, H - 0.008), (x1, y1, H - 0.008), (x0, y1, H - 0.008)], (0, 0, -1), PAINT, IVORY, 0.95)


def rosette(u, v, radius):
    for r, z, colour in ((radius, H - 0.012, IVORY), (radius * 0.68, H - 0.02, GILT), (radius * 0.52, H - 0.028, IVORY),
                         (radius * 0.18, H - 0.045, GILT)):
        disc(u, v, z, r, PAINT, colour, 12, 0.9, -1)


def chandelier(u, v, arms):
    """An old brass lamp with two rings of candle bulbs and drops of glass."""
    rosette(u, v, 0.62)
    rod((u, v, H - 0.85), (u, v, H), 0.018, BRASS, 5)
    upright(u, v, H - 1.0, H - 0.85, 0.04, BRASS, 8, 0.09, BRASSY, False)
    rod((u, v, H - 1.16), (u, v, H - 1.0), 0.012, BRASS, 8, 0.05)
    for radius, z, count in ((0.62, H - 0.98, arms), (0.34, H - 0.70, arms // 2)):
        for k in range(count):
            a = 2 * math.pi * (k + 0.25) / count
            x, y = u + radius * math.cos(a), v + radius * math.sin(a)
            rod((u, v, z - 0.08), (x, y, z), 0.012, BRASS, 3)
            disc(x, y, z + 0.015, 0.045, BRASSY, BRASS, 6)
            upright(x, y, z, z + 0.11, 0.014, IVORY, 4, None, PAINT, False)
            rod((x, y, z + 0.11), (x, y, z + 0.175), 0.024, (255, 230, 160), 4, 0.004, PAINT)
            for sign in (1, -1):        # a drop of glass under each arm
                face([(x, y, z - 0.02), (x + 0.022, y, z - 0.07), (x, y, z - 0.13), (x - 0.022, y, z - 0.07)], (0, sign, 0), PAINT,
                     (226, 236, 244), 1.3)


chandelier(7.25, 5.7, 8)
chandelier(7.25, 13.6, 8)
# the mirror ball hangs from a chain between them
BALL = (7.25, 9.6, H - 1.02)
rosette(BALL[0], BALL[1], 0.45)
rod((BALL[0], BALL[1], BALL[2] + 0.31), (BALL[0], BALL[1], H), 0.008, IRON, 4)
box(BALL[0] - 0.07, BALL[1] - 0.07, H - 0.14, BALL[0] + 0.07, BALL[1] + 0.07, H - 0.03, BRASSY, IRON)

# ---- pilasters with a lamp, and red swags between them
PILASTERS_V = (4.3, 6.9, 9.5, 12.1, 14.7)


def sconce(wall, along):
    wall_box(wall, along - 0.06, along + 0.06, 2.18, 2.44, 0.03, BRASSY, BRASS)
    u, v = {'S': (along, 0.2), 'N': (along, D - 0.2), 'W': (0.2, along), 'E': (W - 0.2, along)}[wall]
    wu, wv = {'S': (along, 0.03), 'N': (along, D - 0.03), 'W': (0.03, along), 'E': (W - 0.03, along)}[wall]
    rod((wu, wv, 2.3), (u, v, 2.44), 0.014, BRASS, 3)
    q.rod((u, v, 2.42), (u, v, 2.62), 0.13, PAINT, (255, 214, 140), 8, False, 0.065, True)
    disc(u, v, 2.44, 0.1235, PAINT, (255, 238, 190), 8, 1.35, -1)


def pilaster(wall, along):
    wall_box(wall, along - 0.19, along + 0.19, 0, 0.2, 0.13, colour=DARKWOOD)
    wall_box(wall, along - 0.15, along + 0.15, 0.2, 3.34, 0.085, 'mb_plaster', (246, 238, 220))
    wall_box(wall, along - 0.07, along + 0.07, 1.3, 2.1, 0.09, PAINT, (44, 78, 74))       # a green panel with gilt diamonds
    normal = {'S': (0, 1, 0), 'N': (0, -1, 0), 'W': (1, 0, 0), 'E': (-1, 0, 0)}[wall]
    at = {'S': lambda a, z: (a, 0.092, z), 'N': lambda a, z: (a, D - 0.092, z), 'W': lambda a, z: (0.092, a, z),
          'E': lambda a, z: (W - 0.092, a, z)}[wall]
    for z, size in ((1.45, 0.075), (1.7, 0.13), (1.95, 0.075)):
        face([at(along - 0.05, z), at(along, z - size), at(along + 0.05, z), at(along, z + size)], normal, PAINT, GILT, 1.05)
    wall_box(wall, along - 0.19, along + 0.19, 3.34, 3.42, 0.12, PAINT, GILT)
    wall_box(wall, along - 0.23, along + 0.23, 3.42, 3.57, 0.15, PAINT, IVORY)


def swag(wall, a0, a1):
    """A red cloth that hangs in a curve under the frieze."""
    at = {'S': lambda a, z, out: (a, out, z), 'N': lambda a, z, out: (a, D - out, z),
          'W': lambda a, z, out: (out, a, z), 'E': lambda a, z, out: (W - out, a, z)}[wall]
    normal = {'S': (0, 1, 0), 'N': (0, -1, 0), 'W': (1, 0, 0), 'E': (-1, 0, 0)}[wall]
    steps = 6
    for k in range(steps):
        t0, t1 = k / steps, (k + 1) / steps
        x0, x1 = a0 + (a1 - a0) * t0, a0 + (a1 - a0) * t1
        low = lambda t: 3.34 - 0.36 * math.sin(math.pi * t)
        high = lambda t: 3.57 - 0.1 * math.sin(math.pi * t)
        face([at(x0, low(t0), 0.05 + 0.05 * math.sin(math.pi * t0)), at(x1, low(t1), 0.05 + 0.05 * math.sin(math.pi * t1)),
              at(x1, high(t1), 0.03), at(x0, high(t0), 0.03)], normal, 'mb_velvet', light=0.95,
             uv=[(t0 * 2, 1), (t1 * 2, 1), (t1 * 2, 0.55), (t0 * 2, 0.55)])
    for a in (a0, a1):                      # the tail at the knot
        face([at(a - 0.11, 2.95, 0.16), at(a + 0.11, 2.95, 0.16), at(a + 0.05, 3.55, 0.16), at(a - 0.05, 3.55, 0.16)], normal, 'mb_velvet',
             light=1.0, uv=[(0, 1), (0.3, 1), (0.22, 0), (0.08, 0)])


for wall in ('W', 'E'):
    for v in PILASTERS_V:
        pilaster(wall, v)
        sconce(wall, v)
    for v0, v1 in zip((1.9,) + PILASTERS_V, PILASTERS_V + (17.2,)):
        if not (wall == 'E' and v0 < 3.3):
            swag(wall, v0, v1)
for u in (5.55, 9.75):
    pilaster('S', u)
    sconce('S', u)
for u0, u1 in ((0.4, 2.9), (2.9, 5.55), (5.55, 9.75), (9.75, 12.0), (12.0, 14.1)):
    swag('S', u0, u1)
for u in (3.25, 11.25):
    pilaster('N', u)
    sconce('N', u)
for u0, u1 in ((0.4, 3.25), (11.25, 14.1)):
    swag('N', u0, u1)


# ---- furniture
def chair(u, v, facing, colour=(120, 66, 40), z=0.0):
    """A bentwood chair with a red seat. facing: where the person on it looks, '+x', '-x', '+y' or '-y'."""
    fx, fy = {'+x': (1, 0), '-x': (-1, 0), '+y': (0, 1), '-y': (0, -1)}[facing]
    at = lambda front, side, h: (u + front * fx - side * fy, v + front * fy + side * fx, z + h)
    ring = [at(0.21 * math.cos(k), 0.21 * math.sin(k), 0.45) for k in np.arange(8) * math.pi / 4 + math.pi / 8]
    face(ring, (0, 0, 1), 'mb_velvet', (255, 235, 225), uv=[(0.3 + p_[0] - u, 0.3 + p_[1] - v) for p_ in ring])
    for a, b in zip(ring, ring[1:] + ring[:1]):
        normal = ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v, 0)
        face([(a[0], a[1], z + 0.40), (b[0], b[1], z + 0.40), b, a], normal, WOOD, colour)
    for side in (-0.14, 0.14):
        rod(at(0.15, side, 0), at(0.13, side, 0.41), 0.02, colour, 3, texture=WOOD)
        rod(at(-0.20, side, 0), at(-0.16, side, 0.45), 0.022, colour, 3, texture=WOOD)
        rod(at(-0.16, side, 0.45), at(-0.21, side, 0.80), 0.021, colour, 3, texture=WOOD)
    hoop = [at(-0.21, 0.14, 0.80), at(-0.219, 0.08, 0.90), at(-0.219, -0.08, 0.90), at(-0.21, -0.14, 0.80)]
    for a, b in zip(hoop, hoop[1:]):
        rod(a, b, 0.021, colour, 3, texture=WOOD)
    rod(at(-0.185, -0.14, 0.64), at(-0.185, 0.14, 0.64), 0.018, colour, 3, texture=WOOD)
    q.solid((u - 0.19, v - 0.19, z), (u + 0.19, v + 0.19, z + 0.45))
    bx, by = u - 0.19 * fx, v - 0.19 * fy           # the back of the chair
    q.solid((bx - 0.04 - 0.14 * abs(fy), by - 0.04 - 0.14 * abs(fx), z + 0.45), (bx + 0.04 + 0.14 * abs(fy), by + 0.04 + 0.14 * abs(fx), z + 0.9))
    s.occupies((u - 0.21, v - 0.21, z), (u + 0.21, v + 0.21, z + 0.45))


def table(u, v, radius=0.34, cloth=(246, 242, 232)):
    """A round table with a cloth that hangs to the knees."""
    sides = 10
    top = [(u + radius * math.cos(k), v + radius * math.sin(k), 0.74) for k in np.arange(sides + 1) * 2 * math.pi / sides]
    low = [(u + (radius + 0.06 + 0.02 * (i % 2)) * math.cos(k), v + (radius + 0.06 + 0.02 * (i % 2)) * math.sin(k), 0.40)
           for i, k in enumerate(np.arange(sides + 1) * 2 * math.pi / sides)]
    low[-1] = low[0]
    face(top[:-1], (0, 0, 1), PAINT, cloth, 0.97)
    for i in range(sides):
        normal = ((top[i][0] + top[i + 1][0]) / 2 - u, (top[i][1] + top[i + 1][1]) / 2 - v, 0.3)
        face([low[i], low[i + 1], top[i + 1], top[i]], normal, PAINT, cloth, 0.78 + 0.14 * (i % 2))
    upright(u, v, 0.02, 0.56, 0.035, (60, 44, 36), 6, None, PAINT, False)
    upright(u, v, 0.0, 0.03, 0.22, (60, 44, 36), 8)
    q.solid((u - radius + 0.02, v - radius + 0.02, 0), (u + radius - 0.02, v + radius - 0.02, 0.9))
    s.occupies((u - radius, v - radius, 0), (u + radius, v + radius, 0.74))


def cup(u, v, z=0.74, tea=True):
    upright(u, v, z, z + 0.008, 0.07, IVORY, 10)
    q.vessel((u, v, z + 0.008), 0.07, 0.028, 0.042, 0.05 if tea else 0.008, IVORY, (150, 86, 40) if tea else IVORY, PAINT, sides=6)
    box(u + 0.036, v - 0.006, z + 0.022, u + 0.062, v + 0.006, z + 0.062, PAINT, IVORY, 'x')


def plate(u, v, z, radius):
    disc(u, v, z, radius, PAINT, IVORY, 8)


def teapot(u, v, z=0.74, colour=(58, 100, 108)):
    upright(u, v, z, z + 0.05, 0.055, colour, 8, 0.085, PAINT, False)
    upright(u, v, z + 0.05, z + 0.12, 0.085, colour, 8, 0.04)
    upright(u, v, z + 0.12, z + 0.15, 0.015, colour, 5)
    rod((u + 0.07, v, z + 0.05), (u + 0.15, v, z + 0.11), 0.015, colour, 5, 0.01, PAINT)
    rod((u - 0.07, v, z + 0.09), (u - 0.13, v, z + 0.07), 0.009, colour, 4, texture=PAINT)
    rod((u - 0.13, v, z + 0.07), (u - 0.075, v, z + 0.035), 0.009, colour, 4, texture=PAINT)


def lamp_on_table(u, v):
    """A small candle in red glass."""
    upright(u, v, 0.74, 0.80, 0.028, (170, 40, 40), 7, 0.035)
    rod((u, v, 0.80), (u, v, 0.825), 0.008, (255, 224, 140), 4, 0.001, PAINT)


# The tables along the two long walls, two chairs each, turned to each other.
WEST_U, EAST_U = 1.05, W - 1.05
TABLES_V = (5.6, 8.2, 10.8, 13.4)
PULLED = {('w', 8.2, '+y'), ('e', 10.8, '-y')}       # chairs that someone uses, a little further from the table
for side, u in (('w', WEST_U), ('e', EAST_U)):
    for i, v in enumerate(TABLES_V):
        table(u, v)
        for facing, sign in (('+y', -1), ('-y', 1)):
            chair(u, v + sign * (0.9 if (side, v, facing) in PULLED else 0.66), facing)
        lamp_on_table(u + (-0.12 if side == 'w' else 0.12), v)
for side, v, what in (('w', 5.6, 'tea'), ('w', 8.2, 'cards'), ('e', 5.6, 'cake'), ('e', 8.2, 'tea'), ('e', 10.8, 'cards'),
                      ('w', 13.4, 'tea'), ('e', 13.4, 'empty')):
    u = WEST_U if side == 'w' else EAST_U
    if what == 'tea':
        teapot(u + 0.08, v + 0.02)
        cup(u - 0.02, v - 0.2)
        cup(u + 0.02, v + 0.21, tea=side == 'w')
    elif what == 'cards':
        lying('blankcard', u + 0.05, v - 0.17, 0.744, 0.10, 0.15, 12)
        cup(u - 0.06, v + 0.18)
        rod((u + 0.12, v - 0.06, 0.748), (u + 0.02, v + 0.05, 0.748), 0.006, (210, 170, 40), 5, texture=PAINT)
    elif what == 'cake':
        upright(u, v - 0.16, 0.74, 0.748, 0.1, IVORY, 12)
        upright(u, v - 0.16, 0.748, 0.79, 0.05, (206, 150, 84), 8)
        cup(u + 0.05, v + 0.19)
# a coat over a chair, a handbag
box(WEST_U - 0.13, 10.8 - 0.90 , 0.52, WEST_U + 0.13, 10.8 - 0.84, 0.82, PAINT, (70, 88, 120))
box(EAST_U - 0.1, 13.4 - 0.12, 0.74, EAST_U + 0.06, 13.4 + 0.1, 0.87, PAINT, (120, 44, 52))
rod((EAST_U - 0.08, 13.4 - 0.01, 0.87), (EAST_U + 0.04, 13.4 - 0.01, 0.87), 0.012, BRASS, 5)

# ---- the table for two, in the corner beside the stage
TU, TV = 1.25, 16.0
table(TU, TV, 0.38, (250, 240, 226))
chair(TU, TV - 0.78, '+y')
chair(TU, TV + 0.70, '-y')
cup(TU - 0.16, TV - 0.17)
cup(TU + 0.02, TV + 0.21, tea=False)
q.vessel((TU + 0.17, TV + 0.05, 0.74), 0.2, 0.035, 0.028, 0.13, (170, 206, 214), (150, 190, 200), PAINT, sides=8)
rod((TU + 0.17, TV + 0.05, 0.86), (TU + 0.16, TV + 0.04, 1.08), 0.004, (60, 120, 50), 4, texture=PAINT)
for k in range(6):                       # one marigold, fresh
    a = k * math.pi / 3
    face([(TU + 0.16, TV + 0.04, 1.09), (TU + 0.16 + 0.045 * math.cos(a - 0.45), TV + 0.04 + 0.045 * math.sin(a - 0.45), 1.105),
          (TU + 0.16 + 0.06 * math.cos(a), TV + 0.04 + 0.06 * math.sin(a), 1.10),
          (TU + 0.16 + 0.045 * math.cos(a + 0.45), TV + 0.04 + 0.045 * math.sin(a + 0.45), 1.105)], (0, 0, 1), PAINT, (255, 160, 20), 1.3)
disc(TU + 0.16, TV + 0.04, 1.112, 0.022, PAINT, (230, 110, 10), 8, 1.3)
face([(TU + 0.162, TV + 0.04, 0.99), (TU + 0.22, TV + 0.06, 1.02), (TU + 0.19, TV + 0.08, 0.99)], (0, 0, 1), PAINT, (80, 140, 60))
lying('dancecard', TU + 0.06, TV - 0.15, 0.744, 0.15, 0.225, 8)
rod((TU + 0.17, TV - 0.24, 0.748), (TU + 0.19, TV - 0.09, 0.748), 0.006, (210, 170, 40), 5, texture=PAINT)

# ---- the stage, its shell and curtain, and the music
STAGE_U0, STAGE_U1, STAGE_V, STAGE_Z = 3.55, 10.95, 15.3, 0.36
box(STAGE_U0, STAGE_V, 0, STAGE_U1, D, STAGE_Z, WOOD, (168, 118, 80), 'Yz', solid=True)
box(STAGE_U0 - 0.04, STAGE_V - 0.04, STAGE_Z - 0.06, STAGE_U1 + 0.04, STAGE_V, STAGE_Z + 0.006, WOOD, (104, 68, 46))
for k in range(9):
    u = STAGE_U0 + 0.42 + k * (STAGE_U1 - STAGE_U0 - 0.84) / 8
    box(u - 0.3, STAGE_V - 0.015, 0.06, u + 0.3, STAGE_V, 0.27, 'mb_panel', (230, 220, 210), 'Y', tile=0.6)
for k in range(7):                       # footlights: small brass shells
    u = 4.45 + k * 0.93
    q.rod((u, STAGE_V + 0.1, STAGE_Z), (u, STAGE_V + 0.1, STAGE_Z + 0.09), 0.09, BRASSY, BRASS, 8, False, 0.05, True)
    disc(u, STAGE_V + 0.1, STAGE_Z + 0.075, 0.057, PAINT, (255, 226, 150), 8, 1.35)

SU, SV, SRU, SRV, SRZ = 7.25, D - 0.04, 2.75, 1.45, 2.95       # the shell: a quarter of an egg
NA, NB = 10, 5


def shell_point(i, j, scale=1.0):
    a, b = math.pi * i / NA, math.pi / 2 * j / NB
    return (SU - SRU * scale * math.cos(a) * math.cos(b), SV - SRV + SRV * scale * math.sin(a) * math.cos(b), STAGE_Z + SRZ * scale * math.sin(b))


def shell_uv(point):
    return ((point[0] - (SU - SRU)) / (2 * SRU), 1 - (point[2] - STAGE_Z) / SRZ)


for i in range(NA):
    for j in range(NB):
        corners = [shell_point(i, j), shell_point(i + 1, j), shell_point(i + 1, j + 1), shell_point(i, j + 1)]
        if j == NB - 1:
            corners = corners[:3]
        middle = np.mean(corners, 0)
        normal = np.array((SU, SV - SRV, STAGE_Z + 0.5)) - middle
        rib = 0.9 + 0.14 * (i % 2)
        face(corners, normal, 'mb_shell', light=rib, uv=[shell_uv(c) for c in corners])
        face(corners, -normal, PAINT, (96, 70, 60), 0.7)            # its back
for i in range(NA):                        # the gilt edge of the shell
    t0, t1 = math.pi * i / NA, math.pi * (i + 1) / NA
    point = lambda t, scale: (SU - SRU * scale * math.cos(t), SV - SRV - 0.02, STAGE_Z + SRZ * scale * math.sin(t))
    for side in (-1, 1):
        face([point(t0, 0.985), point(t1, 0.985), point(t1, 1.075), point(t0, 1.075)], (0, side, 0), PAINT, GILT, 1.0 + 0.1 * (i % 2))
q.solid((SU - SRU, SV - 0.5, STAGE_Z), (SU + SRU, SV, STAGE_Z + 2.0))
for u in (SU - SRU, SU + SRU - 0.45):         # the sides of the shell
    q.solid((u, SV - SRV, STAGE_Z), (u + 0.45, SV - 0.5, STAGE_Z + 2.0))
# curtains at the sides and the valance over everything
for u0, u1 in ((STAGE_U0, SU - SRU - 0.04), (SU + SRU + 0.04, STAGE_U1)):
    for k in range(3):
        a, b = u0 + (u1 - u0) * k / 3, u0 + (u1 - u0) * (k + 1) / 3
        out = 0.12 if k % 2 else 0.0
        face([(a, 16.5 - out, STAGE_Z), (b, 16.5 - (0.12 - out), STAGE_Z), (b, 16.5 - (0.12 - out), 3.6), (a, 16.5 - out, 3.6)], (0, -1, 0),
             'mb_velvet', light=0.85 + 0.15 * (k % 2), uv=[(k * 0.4, 0.9), (k * 0.4 + 0.4, 0.9), (k * 0.4 + 0.4, -1.6), (k * 0.4, -1.6)])
        face([(a, 16.5 - out, STAGE_Z), (b, 16.5 - (0.12 - out), STAGE_Z), (b, 16.5 - (0.12 - out), 3.6), (a, 16.5 - out, 3.6)], (0, 1, 0),
             'mb_velvet', light=0.55, uv=[(k * 0.4, 0.9), (k * 0.4 + 0.4, 0.9), (k * 0.4 + 0.4, -1.6), (k * 0.4, -1.6)])
    q.solid((u0, 16.4, STAGE_Z), (u1, 16.6, 2.4))
for k in range(8):
    a, b = STAGE_U0 + k * (STAGE_U1 - STAGE_U0) / 8, STAGE_U0 + (k + 1) * (STAGE_U1 - STAGE_U0) / 8
    m_ = (a + b) / 2
    face([(a, 16.3, 3.45), (m_, 16.3, 3.2), (b, 16.3, 3.45), (b, 16.3, 3.95), (a, 16.3, 3.95)], (0, -1, 0), 'mb_velvet', light=1.0,
         uv=[(0, 0.9), (0.25, 1.0), (0.5, 0.9), (0.5, 0.3), (0, 0.3)])
    face([(a, 16.3, 3.45), (m_, 16.3, 3.2), (b, 16.3, 3.45), (b, 16.3, 3.95), (a, 16.3, 3.95)], (0, 1, 0), 'mb_velvet', light=0.5,
         uv=[(0, 0.9), (0.25, 1.0), (0.5, 0.9), (0.5, 0.3), (0, 0.3)])
box(STAGE_U0 - 0.05, 16.28, 3.93, STAGE_U1 + 0.05, 16.36, 4.02, PAINT, GILT)
on_wall('y1928', 'N', SU, 3.75, 0.5, 0.19, out=D - 16.28)


def music_stand(u, v):
    z = STAGE_Z
    for a in (0.5, 2.6, 4.7):
        rod((u + 0.2 * math.cos(a), v + 0.2 * math.sin(a), z), (u, v, z + 0.14), 0.012, IRON, 3)
    rod((u, v, z + 0.1), (u, v, z + 0.86), 0.012, IRON, 5)
    face([(u - 0.24, v - 0.07, z + 0.81), (u + 0.24, v - 0.07, z + 0.81), (u + 0.24, v + 0.03, z + 1.12), (u - 0.24, v + 0.03, z + 1.12)],
         (0, -1, 0.28), PAINT, (40, 30, 26))
    face([(u - 0.24, v - 0.07, z + 0.81), (u + 0.24, v - 0.07, z + 0.81), (u + 0.24, v + 0.03, z + 1.12), (u - 0.24, v + 0.03, z + 1.12)],
         (0, 1, -0.28), PAINT, (60, 46, 38))
    face([(u - 0.06, v - 0.03, z + 0.965), (u, v - 0.045, z + 0.92), (u + 0.06, v - 0.03, z + 0.965), (u, v - 0.015, z + 1.01)],
         (0, -1, 0.32), PAINT, GILT, 1.1)      # a gilt diamond on the front of the desk
    # the sheet of music is on the side of the player, who sits behind the stand
    card('sheet', [(u + 0.17, v - 0.056, z + 0.83), (u - 0.17, v - 0.056, z + 0.83), (u - 0.17, v + 0.015, z + 1.05), (u + 0.17, v + 0.015, z + 1.05)],
         (0, 1, -0.32))
    box(u - 0.07, v - 0.06, z + 1.13, u + 0.07, v + 0.05, z + 1.18, BRASSY, BRASS)
    q.solid((u - 0.1, v - 0.1, z), (u + 0.1, v + 0.1, z + 0.6))


for u, v in ((5.9, 16.2), (7.25, 16.0), (8.6, 16.2)):
    music_stand(u, v)
    chair(u, v + 0.95, '-y', (70, 44, 34), STAGE_Z)
# the upright piano at the left of the stage, with its keys to the player, who looks west
PU, PV0, PV1 = 3.7, 15.45, 16.33
box(PU, PV0, STAGE_Z, PU + 0.38, PV1, STAGE_Z + 1.14, WOOD, (64, 36, 26), solid=True)
box(PU - 0.02, PV0 - 0.03, STAGE_Z + 1.14, PU + 0.41, PV1 + 0.03, STAGE_Z + 1.18, WOOD, (84, 48, 32))
box(PU + 0.38, PV0, STAGE_Z + 0.66, PU + 0.60, PV1, STAGE_Z + 0.74, WOOD, (64, 36, 26))
face([(PU + 0.40, PV0 + 0.04, STAGE_Z + 0.742), (PU + 0.58, PV0 + 0.04, STAGE_Z + 0.742), (PU + 0.58, PV1 - 0.04, STAGE_Z + 0.742),
      (PU + 0.40, PV1 - 0.04, STAGE_Z + 0.742)], (0, 0, 1), PAINT, IVORY, 1.1)
for k in range(11):
    if k % 7 not in (2, 6):
        v = PV0 + 0.07 + k * 0.07
        box(PU + 0.40, v, STAGE_Z + 0.742, PU + 0.50, v + 0.035, STAGE_Z + 0.752, PAINT, BLACK, 'z')
for v in (PV0 + 0.01, PV1 - 0.05):
    box(PU + 0.54, v, STAGE_Z, PU + 0.59, v + 0.04, STAGE_Z + 0.66, WOOD, (54, 30, 22))
box(PU + 0.75, 15.65, STAGE_Z + 0.44, PU + 1.05, 16.15, STAGE_Z + 0.5, 'mb_velvet')
q.solid((PU + 0.75, 15.65, STAGE_Z), (PU + 1.05, 16.15, STAGE_Z + 0.5))
for u, v in ((PU + 0.78, 15.68), (PU + 1.02, 15.68), (PU + 0.78, 16.12), (PU + 1.02, 16.12)):
    rod((u, v, STAGE_Z), (u, v, STAGE_Z + 0.44), 0.02, (60, 34, 24), 3, texture=WOOD)
# the double bass leans at the right
BU, BV = 9.85, 16.0
for z0, z1, w0, w1 in ((0.16, 0.34, 0.14, 0.29), (0.34, 0.6, 0.29, 0.26), (0.6, 0.76, 0.26, 0.15), (0.76, 0.94, 0.15, 0.21),
                       (0.94, 1.13, 0.21, 0.13), (1.13, 1.2, 0.13, 0.04)):
    for v, normal, light in ((BV - 0.09, (0, -1, 0), 1.0), (BV + 0.09, (0, 1, 0), 0.8)):
        face([(BU - w0, v, STAGE_Z + z0), (BU + w0, v, STAGE_Z + z0), (BU + w1, v, STAGE_Z + z1), (BU - w1, v, STAGE_Z + z1)], normal,
             WOOD, (190, 110, 60), light)
    for sign in (-1, 1):
        face([(BU + sign * w0, BV - 0.09, STAGE_Z + z0), (BU + sign * w0, BV + 0.09, STAGE_Z + z0), (BU + sign * w1, BV + 0.09, STAGE_Z + z1),
              (BU + sign * w1, BV - 0.09, STAGE_Z + z1)], (sign, 0, 0), WOOD, (130, 70, 40))
rod((BU, BV - 0.1, STAGE_Z + 0.75), (BU, BV - 0.1, STAGE_Z + 1.85), 0.028, BLACK, 5, texture=PAINT)
rod((BU, BV - 0.1, STAGE_Z + 1.85), (BU, BV - 0.1, STAGE_Z + 1.95), 0.045, (100, 56, 34), 8, texture=PAINT, caps=True)
rod((BU, BV, STAGE_Z), (BU, BV, STAGE_Z + 0.18), 0.012, IRON, 4)
box(BU - 0.05, BV - 0.115, STAGE_Z + 0.42, BU + 0.05, BV - 0.095, STAGE_Z + 0.46, PAINT, BLACK)
for k in (-0.018, 0.018):
    rod((BU + k, BV - 0.125, STAGE_Z + 0.35), (BU + k, BV - 0.135, STAGE_Z + 1.8), 0.0025, (230, 230, 220), 3, texture=PAINT)
rod((BU, BV + 0.17, STAGE_Z), (BU, BV + 0.13, STAGE_Z + 0.72), 0.018, IRON, 5, caps=True)        # its stand: a post behind it,
for side in (-1, 1):                                                                              # two feet and two arms
    rod((BU + side * 0.27, BV - 0.02, STAGE_Z), (BU, BV + 0.16, STAGE_Z + 0.22), 0.015, IRON, 4, caps=True)
    rod((BU, BV + 0.13, STAGE_Z + 0.66), (BU + side * 0.19, BV + 0.1, STAGE_Z + 0.7), 0.014, IRON, 4, caps=True)
    rod((BU + side * 0.19, BV + 0.1, STAGE_Z + 0.7), (BU + side * 0.19, BV - 0.11, STAGE_Z + 0.7), 0.014, IRON, 4, caps=True)
q.solid((BU - 0.3, BV - 0.14, STAGE_Z), (BU + 0.3, BV + 0.18, STAGE_Z + 1.9))

# ---- the record cabinet with its horn, on the floor left of the stage
GU, GV = 2.75, D - 0.36
box(GU - 0.36, GV - 0.26, 0.08, GU + 0.36, GV + 0.26, 0.92, WOOD, (124, 66, 40), solid=True)
box(GU - 0.40, GV - 0.30, 0.92, GU + 0.40, GV + 0.30, 0.97, WOOD, (92, 50, 32))
for u in (GU - 0.32, GU + 0.26):
    for v in (GV - 0.23, GV + 0.17):
        box(u, v, 0, u + 0.06, v + 0.06, 0.08, WOOD, (72, 40, 26), 'z')
for u0 in (GU - 0.32, GU + 0.02):
    box(u0, GV - 0.275, 0.2, u0 + 0.30, GV - 0.26, 0.82, 'mb_panel', (240, 226, 214), 'Y', tile=0.62)
for u in (GU - 0.05, GU + 0.05):
    upright(u, GV - 0.285, 0.52, 0.56, 0.014, BRASS, 6, None, BRASSY)
upright(GU - 0.08, GV - 0.03, 0.97, 0.99, 0.19, IRON, 14)
upright(GU - 0.08, GV - 0.03, 0.99, 0.996, 0.17, BLACK, 14)
upright(GU - 0.08, GV - 0.03, 0.996, 0.999, 0.055, (170, 50, 40), 10)
rod((GU + 0.2, GV + 0.12, 0.97), (GU + 0.2, GV + 0.12, 1.12), 0.02, BRASS, 6)
rod((GU + 0.2, GV + 0.12, 1.12), (GU - 0.04, GV + 0.02, 1.02), 0.012, BRASS, 5)
rod((GU + 0.2, GV + 0.12, 1.11), (GU + 0.14, GV + 0.06, 1.34), 0.03, BRASS, 8, 0.055, caps=True)
throat, mouth = np.array((GU + 0.14, GV + 0.06, 1.34)), np.array((GU - 0.06, GV - 0.22, 1.56))
along_ = (mouth - throat) / np.linalg.norm(mouth - throat)
side_ = np.cross(along_, (0, 0, 1)) / np.linalg.norm(np.cross(along_, (0, 0, 1)))
face([throat + 0.056 * (math.cos(a) * side_ + math.sin(a) * np.cross(side_, along_)) for a in np.arange(10) * math.pi / 5], along_, BRASSY, (150, 118, 62))
q.rod((GU + 0.14, GV + 0.06, 1.34), (GU - 0.06, GV - 0.22, 1.56), 0.055, BRASSY, BRASS, 10, False, 0.25, True)
rod((GU + 0.33, GV - 0.05, 0.99), (GU + 0.46, GV - 0.05, 0.99), 0.01, BRASS, 4)
upright(GU + 0.46, GV - 0.05, 0.97, 1.02, 0.02, BLACK, 6)
# a crate of records beside it
box(GU - 0.98, GV - 0.16, 0.0, GU - 0.52, GV + 0.2, 0.3, WOOD, (176, 136, 98), 'Zz', solid=True)
for k in range(8):
    u = GU - 0.95 + 0.052 * k
    box(u, GV - 0.14, 0.02, u + 0.028, GV + 0.18, 0.36 + 0.012 * (k % 3), PAINT, ((150, 40, 40), (60, 80, 100), (200, 180, 130), (60, 60, 60))[k % 4])
on_wall('record', 'N', 2.15, 2.2, 0.36, 0.36, out=0.03)
on_wall('record', 'N', 2.68, 2.34, 0.36, 0.36, out=0.03)

# ---- the rack of dance shoes and the bench where they change them, right of the stage
RU0, RU1 = 11.6, 13.9
for u in (RU0, (RU0 + RU1) / 2, RU1):
    box(u - 0.025, D - 0.34, 0, u + 0.025, D - 0.02, 1.32, WOOD, DARKWOOD)
def shoe(u, z, colour):
    """A dance shoe with its pointed toe to the room, on a small heel."""
    toe, waist, back, w = D - 0.31, D - 0.19, D - 0.09, 0.042
    for sign in (-1, 1):        # the sides, which slope down to the toe
        face([(u + sign * w * 0.3, toe, z), (u + sign * w, waist, z + 0.015), (u + sign * w, waist, z + 0.06)], (sign, 0, 0), PAINT, colour, 0.75)
        face([(u + sign * w, waist, z + 0.015), (u + sign * w, back, z + 0.035), (u + sign * w, back, z + 0.085), (u + sign * w, waist, z + 0.06)],
             (sign, 0, 0), PAINT, colour, 0.75)
    face([(u - w * 0.3, toe, z + 0.008), (u + w * 0.3, toe, z + 0.008), (u + w, waist, z + 0.06), (u - w, waist, z + 0.06)], (0, -0.4, 1), PAINT,
         colour, 1.05)
    face([(u - w, waist, z + 0.06), (u + w, waist, z + 0.06), (u + w, back, z + 0.085), (u - w, back, z + 0.085)], (0, -0.2, 1), PAINT, colour, 0.55)
    box(u - 0.012, back - 0.03, z, u + 0.012, back, z + 0.035, PAINT, BLACK, 'zZ')


PAIRS = ((28, 26, 28), (150, 40, 40), (206, 170, 90), (232, 228, 214), (90, 56, 36), (40, 44, 80), (190, 190, 196))
for row, z in enumerate((0.10, 0.50, 0.90)):
    box(RU0, D - 0.34, z - 0.025, RU1, D - 0.02, z, WOOD, TRIM)
    for k in range(7):
        u = RU0 + 0.17 + k * 0.32
        colour = PAIRS[(k + 3 * row) % 7]
        for du in (-0.06, 0.06):
            shoe(u + du, z, colour)
    for k in range(7):
        n = row * 7 + k
        if n < 12:
            u = RU0 + 0.17 + k * 0.32
            card('tag%d' % (n + 1), [(u - 0.035, D - 0.343, z - 0.06), (u + 0.035, D - 0.343, z - 0.06), (u + 0.035, D - 0.343, z + 0.005),
                                     (u - 0.035, D - 0.343, z + 0.005)], (0, -1, 0))
q.solid((RU0, D - 0.34, 0), (RU1, D, 1.32))
s.occupies((RU0, D - 0.34, 0), (RU1, D, 1.32))
# the bench along the east wall, in the corner
box(W - 0.46, 15.3, 0.40, W - 0.02, 17.2, 0.47, 'mb_velvet', skip='X')
for v in (15.35, 16.2, 17.09):
    box(W - 0.42, v, 0, W - 0.08, v + 0.07, 0.40, WOOD, DARKWOOD, 'z')
box(W - 0.06, 15.3, 0.6, W - 0.02, 17.2, 1.0, 'mb_velvet', skip='X')
q.solid((W - 0.46, 15.3, 0), (W, 17.2, 0.47))
s.occupies((W - 0.46, 15.3, 0), (W, 17.2, 0.47))
for dv in (0.0, 0.14):
    box(W - 0.66, 16.55 + dv, 0, W - 0.47, 16.63 + dv, 0.07, PAINT, (28, 26, 28), 'z')

# ---- the tea counter in the south-west, with the shelves behind it
CU0, CU1, CV0, CV1 = 1.15, 4.9, 1.45, 2.05
box(CU0, CV0 + 0.04, 0, CU1, CV1 - 0.05, 0.98, WOOD, (132, 84, 54), 'z', solid=True)
for k in range(6):
    u = CU0 + 0.06 + k * 0.615
    box(u, CV1 - 0.05, 0.1, u + 0.55, CV1 - 0.035, 0.9, 'mb_panel', (245, 232, 220), 'y', tile=0.8)
box(CU0 - 0.06, CV0 - 0.04, 0.98, CU1 + 0.06, CV1 + 0.06, 1.025, WOOD, (88, 48, 32))
rod((CU0, CV1 + 0.05, 0.16), (CU1, CV1 + 0.05, 0.16), 0.02, BRASS, 6)
s.occupies((CU0, CV0, 0), (CU1, CV1, 1.03))
# the cake stand, the plates, the cups and the cash tin
upright(2.0, 1.72, 1.025, 1.10, 0.05, IVORY, 8, 0.03, PAINT, False)
upright(2.0, 1.72, 1.10, 1.112, 0.16, IVORY, 10)
for k in range(6):
    a = k * math.pi / 3
    upright(2.0 + 0.095 * math.cos(a), 1.72 + 0.095 * math.sin(a), 1.112, 1.155, 0.035, (232, 190, 200) if k % 2 else (206, 150, 84), 5)
upright(2.0, 1.72, 1.112, 1.17, 0.045, (146, 80, 44), 8)
plate(2.55, 1.72, 1.028, 0.15)
upright(2.55, 1.72, 1.028, 1.10, 0.11, (214, 160, 90), 9)          # the seed cake
disc(2.55, 1.72, 1.101, 0.085, PAINT, (176, 116, 62), 9)
plate(3.05, 1.75, 1.028, 0.14)
for k in range(5):
    a = k * 2 * math.pi / 5
    upright(3.05 + 0.075 * math.cos(a), 1.75 + 0.075 * math.sin(a), 1.028, 1.055, 0.036, (228, 190, 110), 6, 0.042)
    disc(3.05 + 0.075 * math.cos(a), 1.75 + 0.075 * math.sin(a), 1.056, 0.026, PAINT, (164, 34, 40), 5)
for k in range(3):
    cup(3.55 + 0.19 * k, 1.68, 1.025, False)
teapot(4.3, 1.72, 1.025, (150, 56, 44))
box(4.55, 1.55, 1.025, 4.8, 1.75, 1.11, BRASSY, (100, 130, 110))
box(1.3, 0.0, 0, 4.7, 0.36, 0.90, WOOD, (132, 84, 54), 'zy', solid=True)
box(1.27, 0.0, 0.90, 4.73, 0.40, 0.935, WOOD, (88, 48, 32), 'y')
for k in range(5):
    u = 1.36 + 0.67 * k
    box(u, 0.36, 0.1, u + 0.6, 0.375, 0.82, 'mb_panel', (240, 228, 214), 'y', tile=0.8)
upright(1.75, 0.2, 0.935, 1.40, 0.16, (222, 224, 228), 14, None, BRASSY)       # the urn
upright(1.75, 0.2, 1.40, 1.49, 0.14, (222, 224, 228), 14, 0.04, BRASSY)
upright(1.75, 0.2, 1.49, 1.53, 0.03, BLACK, 8)
rod((1.75, 0.34, 1.02), (1.75, 0.43, 1.02), 0.016, BLACK, 5, caps=True)
for side in (-0.19, 0.19):
    box(1.75 + side - 0.012, 0.18, 1.15, 1.75 + side + 0.012, 0.22, 1.30, PAINT, BLACK)
for z in (1.40, 1.82):
    box(2.15, 0.0, z, 4.6, 0.22, z + 0.035, WOOD, DARKWOOD, 'y')
for k in range(7):
    upright(2.3 + 0.17 * k, 0.11, 1.435, 1.51, 0.035, IVORY, 6, 0.045)
for k, u in enumerate(np.arange(3.6, 4.5, 0.2)):
    upright(u, 0.11, 1.435, 1.60, 0.065, ((150, 60, 50), (70, 100, 80), (200, 170, 100), (70, 80, 120), (150, 60, 50))[k % 5], 6)
    upright(u, 0.11, 1.60, 1.63, 0.068, IRON, 6)
for k in range(9):          # plates that stand against the wall, with a blue middle
    u = 2.32 + 0.26 * k
    for radius, v, colour in ((0.11, 0.05, IVORY), (0.05, 0.053, (70, 110, 130))):
        face([(u + radius * math.cos(a), v, 1.97 + radius * math.sin(a)) for a in np.arange(8) * math.pi / 4], (0, 1, 0), PAINT, colour)
box(2.55, 0.0, 2.24, 3.75, 0.025, 3.02, WOOD, DARKWOOD, 'y')
on_wall('tea', 'S', 3.15, 2.63, 1.1, 0.70, out=0.03)

# ---- the cloakroom: a counter, the coats on their numbered hooks behind it
KU0, KU1 = 6.1, 9.5
box(KU0, 1.30, 0, KU1, 1.66, 0.98, WOOD, (112, 72, 48), 'z', solid=True)
for k in range(5):
    u = KU0 + 0.07 + k * 0.665
    box(u, 1.66, 0.1, u + 0.58, 1.675, 0.9, 'mb_panel', (232, 220, 208), 'y', tile=0.8)
box(KU0 - 0.05, 1.25, 0.98, KU1 + 0.05, 1.74, 1.02, WOOD, (80, 46, 30))
s.occupies((KU0, 1.3, 0), (KU1, 1.66, 1.02))
box(KU0, 0.0, 1.86, KU1, 0.06, 2.02, WOOD, DARKWOOD, 'y')
box(KU0, 0.0, 2.16, KU1, 0.34, 2.19, WOOD, TRIM, 'y')       # the hat shelf
HANGING = {0: (60, 52, 48), 1: (120, 100, 70), 3: (40, 56, 84), 6: (104, 40, 44), 7: (70, 84, 60), 10: (150, 140, 124)}
for k in range(12):
    u = KU0 + 0.17 + k * 0.278
    rod((u, 0.05, 1.90), (u, 0.17, 1.88), 0.009, BRASS, 4)
    rod((u, 0.17, 1.88), (u, 0.18, 1.93), 0.011, BRASS, 4)
    card('tag%d' % (k + 1), [(u + 0.045, 0.064, 1.935), (u - 0.045, 0.064, 1.935), (u - 0.045, 0.064, 2.015), (u + 0.045, 0.064, 2.015)], (0, 1, 0))
    if k in HANGING:      # a coat: shoulders, a body that widens downwards and two sleeves
        c = HANGING[k]
        for dv, light, normal in ((0.19, 1.0, (0, 1, 0)), (0.07, 0.7, (0, -1, 0))):
            face([(u - 0.13, dv, 1.02), (u + 0.13, dv, 1.02), (u + 0.11, dv, 1.72), (u + 0.035, dv, 1.86), (u - 0.035, dv, 1.86),
                  (u - 0.11, dv, 1.72)], normal, PAINT, c, light)
        for sign in (-1, 1):
            face([(u + sign * 0.13, 0.07, 1.02), (u + sign * 0.13, 0.19, 1.02), (u + sign * 0.11, 0.19, 1.72), (u + sign * 0.11, 0.07, 1.72)],
                 (sign, 0, 0), PAINT, c, 0.75)
            rod((u + sign * 0.10, 0.16, 1.72), (u + sign * 0.135, 0.2, 1.16), 0.035, tuple(int(v_ * 0.85) for v_ in c), 5, 0.028, PAINT)
        face([(u - 0.035, 0.192, 1.86), (u + 0.035, 0.192, 1.86), (u, 0.192, 1.58)], (0, 1, 0), PAINT, IVORY, 0.8)
for k, (u, colour) in enumerate(((6.5, (60, 46, 38)), (7.6, (120, 110, 96)), (8.9, (40, 40, 46)))):
    upright(u, 0.18, 2.19, 2.205, 0.15, colour, 12)
    upright(u, 0.18, 2.205, 2.30, 0.085, colour, 10, 0.075)
    upright(u, 0.18, 2.215, 2.245, 0.087, BLACK, 10, None, PAINT, False)
q.solid((KU0, 0, 0), (KU1, 0.22, 2.2))
q.vessel((8.6, 1.48, 1.02), 0.055, 0.09, 0.12, 0.035, BRASS, (160, 130, 70), BRASSY, sides=10)
for k in range(4):
    disc(8.55 + 0.035 * k, 1.46 + 0.025 * (k % 2), 1.06 + 0.002 * k, 0.028, BRASSY, BRASS, 8)
for u in (6.45, 9.15):
    rod((u, 1.3, 1.0), (u, 1.3, 2.55), 0.02, BRASS, 6)
box(6.3, 1.28, 2.45, 9.3, 1.33, 2.82, WOOD, DARKWOOD)
on_wall('cloak', 'S', 7.8, 2.635, 1.4, 0.35, out=1.342)

# ---- by the door: the rules, the desk with dance cards, an umbrella stand and a palm
box(11.55, 0.0, 1.26, 12.85, 0.03, 2.90, WOOD, DARKWOOD, 'y')
on_wall('rules', 'S', 12.2, 2.08, 1.14, 1.52, out=0.034)
on_wall('hours', 'E', 4.85, 1.75, 0.55, 0.44, out=0.03)
box(10.0, 0.05, 0.68, 10.95, 0.55, 0.72, WOOD, (104, 62, 40))
for u in (10.04, 10.87):
    for v in (0.09, 0.47):
        box(u, v, 0, u + 0.05, v + 0.05, 0.68, WOOD, (84, 50, 34), 'zZ')
q.solid((10.0, 0.05, 0), (10.95, 0.55, 0.72))
s.occupies((10.0, 0.05, 0), (10.95, 0.55, 0.72))
for k in range(6):
    lying('blankcard', 10.22 + 0.004 * k, 0.34 - 0.003 * k, 0.722 + 0.004 * k, 0.11, 0.165, 180 + 3 * k)
lying('blankcard', 10.42, 0.36, 0.722, 0.11, 0.165, 162)
upright(10.72, 0.28, 0.72, 0.82, 0.04, (58, 100, 108), 8)
for k in range(5):
    a = k * 1.25
    rod((10.72 + 0.015 * math.cos(a), 0.28 + 0.015 * math.sin(a), 0.74), (10.72 + 0.05 * math.cos(a), 0.28 + 0.05 * math.sin(a), 0.93), 0.005,
        (214, 170, 40), 4, texture=PAINT)
box(10.0, 0.0, 1.27, 10.95, 0.025, 1.61, WOOD, DARKWOOD, 'y')
on_wall('cards', 'S', 10.47, 1.44, 0.82, 0.31, out=0.03)
q.vessel((13.3, 0.3, 0.0), 0.55, 0.13, 0.14, 0.02, (90, 70, 50), (50, 40, 32), PAINT, sides=10)
for k, (du, dv) in enumerate(((0.05, 0.02), (-0.06, 0.03), (0.0, -0.06))):
    rod((13.3 + du, 0.3 + dv, 0.06), (13.3 + du * 2.1, 0.3 + dv * 2.1, 0.98), 0.014, ((30, 30, 34), (130, 34, 34), (44, 60, 96))[k], 5, texture=PAINT)
q.solid((13.08, 0.08, 0), (13.52, 0.52, 0.95))


def palm(u, v):
    upright(u, v, 0, 0.45, 0.19, (176, 100, 62), 10, 0.25, PAINT)
    disc(u, v, 0.452, 0.22, PAINT, (60, 42, 30), 10)
    rod((u, v, 0.45), (u, v, 0.95), 0.035, (110, 84, 50), 6, texture=PAINT, caps=True)
    for k in range(11):
        a = k * 2 * math.pi / 11 + 0.3 * (k % 2)
        out, top = 0.55 - 0.12 * (k % 3), 1.35 + 0.17 * (k % 4)
        base = np.array((u, v, 0.95))
        mid = np.array((u + out * 0.55 * math.cos(a), v + out * 0.55 * math.sin(a), top))
        tip = np.array((u + out * math.cos(a), v + out * math.sin(a), top - 0.18))
        side = np.array((-math.sin(a), math.cos(a), 0)) * 0.09
        green = (52 + 8 * (k % 3), 116 + 10 * (k % 2), 50)
        for pts in ((base, mid + side, mid - side), (mid - side, mid + side, tip)):
            normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            normal = normal if normal[2] > 0 else -normal
            face(list(pts), normal, PAINT, green)
            face(list(pts), -normal, PAINT, tuple(int(c_ * 0.6) for c_ in green))
    q.solid((u - 0.24, v - 0.24, 0), (u + 0.24, v + 0.24, 1.0))


palm(13.95, 0.55)
palm(0.5, 3.85)
# a clock over the tea counter's end
def clock(u, z):
    q.rod((u, 0.0, z), (u, 0.07, z), 0.27, WOOD, DARKWOOD, 12, False)
    for radius, y, colour in ((0.27, 0.07, DARKWOOD), (0.215, 0.074, IVORY)):
        face([(u + radius * math.cos(a), y, z + radius * math.sin(a)) for a in np.arange(12) * math.pi / 6], (0, 1, 0), PAINT, colour, 1.05)
    for i in range(12):
        a = i * math.pi / 6
        x, w_ = u + 0.175 * math.sin(a), z + 0.175 * math.cos(a)
        box(x - 0.008, 0.074, w_ - 0.008, x + 0.008, 0.078, w_ + 0.008, PAINT, BLACK, 'y')
    # five to four; the viewer's right is at the lower u
    rod((u, 0.082, z), (u - 0.09 * math.sin(math.radians(118)), 0.082, z + 0.09 * math.cos(math.radians(118))), 0.009, BLACK, 4, texture=PAINT)
    rod((u, 0.086, z), (u + 0.082, 0.086, z + 0.14), 0.006, BLACK, 4, texture=PAINT)


clock(4.6, 2.75)

# ---- the gallery: two photographs for each decade above the tables, with the year on a brass plate
GALLERY = [('W', 5.6, '1928'), ('W', 8.2, '1930s'), ('W', 10.8, '1940s'), ('W', 13.4, '1950s'),
           ('E', 8.2, '1960s'), ('E', 10.8, '1970s'), ('E', 13.4, '1980s')]


def framed(wall, along, z, width, height, name, u_range):
    """A frame on a long wall with a part of the sheet of photographs. u_range: (u0, v0, u1, v1) on the texture."""
    w, h = width / 2, height / 2
    for a0, a1, z0, z1 in ((-w - 0.035, w + 0.035, z - h - 0.035, z - h), (-w - 0.035, w + 0.035, z + h, z + h + 0.035),
                           (-w - 0.035, -w, z - h, z + h), (w, w + 0.035, z - h, z + h)):
        wall_box(wall, along + a0, along + a1, z0, z1, 0.035, WOOD if name == 'mb_photos' else BRASSY, (86, 54, 36) if along < 9 else (150, 110, 60))
    u, sign = (0.014, 1) if wall == 'W' else (W - 0.014, -1)
    u0, v0, u1, v1 = u_range
    face([(u, along - sign * w, z - h), (u, along + sign * w, z - h), (u, along + sign * w, z + h), (u, along - sign * w, z + h)],
         (sign, 0, 0), name, light=1.0, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


PHOTO_CELLS = []
for k in range(16):
    x, y = (k % 4) * 256, (k // 4) * 256
    PHOTO_CELLS.append(((x + 26) / 1024, (y + 2) / 1024, (x + 230) / 1024, (y + 254) / 1024))
slot = 0
for wall, v, year in GALLERY:
    for dv in (-0.43, 0.43):
        framed(wall, v + dv, 1.94 + (0.05 if dv > 0 else 0), 0.70, 0.86, 'mb_photos', PHOTO_CELLS[slot])
        slot += 1
    on_wall('y' + year, wall, v, 1.36, 0.34, 0.128, out=0.02)
# the champions of 1956, larger, on the north wall over the table for two
for x0, x1, z0, z1 in ((-0.44, 0.44, 1.38, 1.42), (-0.44, 0.44, 2.42, 2.46), (-0.44, -0.40, 1.42, 2.42), (0.40, 0.44, 1.42, 2.42)):
    box(TU + x0, D - 0.04, z0, TU + x1, D, z1, BRASSY, GILT, 'Y')
u0, v0, u1, v1 = PHOTO_CELLS[14]
face([(TU - 0.4, D - 0.016, 1.42), (TU + 0.4, D - 0.016, 1.42), (TU + 0.4, D - 0.016, 2.42), (TU - 0.4, D - 0.016, 2.42)], (0, -1, 0), 'mb_photos',
     light=1.0, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
on_wall('champions', 'N', TU, 1.28, 0.72, 0.12, out=0.02)
q.make()

# ---------------------------------------------------------------------------------------------------------------- the mirror ball
ball = sets.Set(p, 'ball', local(*BALL), -90, 8)
m = sets.Mesh(ball)
rng = np.random.default_rng(12)
RADIUS, AROUND, DOWNWARDS = 0.31, 16, 9


def on_ball(i, j):
    a, b = 2 * math.pi * i / AROUND, math.pi * j / DOWNWARDS - math.pi / 2
    return np.array((RADIUS * math.cos(a) * math.cos(b), RADIUS * math.sin(a) * math.cos(b), RADIUS * math.sin(b)))


for i in range(AROUND):
    for j in range(DOWNWARDS):
        corners = [on_ball(i, j), on_ball(i + 1, j), on_ball(i + 1, j + 1), on_ball(i, j + 1)]
        if j == 0:
            corners = [corners[0], corners[2], corners[3]]
        elif j == DOWNWARDS - 1:
            corners = corners[:3]
        value = rng.choice((0.55, 0.75, 0.95, 1.15, 1.38), p=(0.16, 0.26, 0.28, 0.2, 0.1))
        tint = ((255, 255, 255), (214, 228, 255), (255, 236, 214), (232, 240, 255))[int(rng.integers(4))]
        m.face(corners, np.mean(corners, 0), 'mb_paint', tint, light=float(value))
ball_part = m.part()
ball_thing = p.make([ball_part], local(*BALL))
moving.turn(p, ball_thing, 'z', 22, hours=(14, 20))

# ---------------------------------------------------------------------------------------------------------------- the building
# Only our own part of the block changes: the door in the plain east wall, and the collision inside our room.
low = (X0 + W - 0.1, Y0 + DOOR_V[0], F - 0.005)
high = (EAST_OUT + 0.15, Y0 + DOOR_V[1], F + DOOR_HIGH)
parts = [cut.part(part, low, high) for part in building.parts]
solid = cut.collision(building.collision, (X0 - 0.05, Y0 - 0.05, F - 0.02), (X0 + W + 0.05, Y0 + D + 0.05, F + H))
solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---- the double door, two leaves with glass in slim frames of dark wood
DOOR_U = X0 + W + (EAST_OUT - X0 - W) - 0.11
doors = [p.door('portal', (DOOR_U, Y0 + DOOR_V[0] - 0.03, F), 90), p.door('portal', (DOOR_U, Y0 + DOOR_V[1] + 0.03, F), 270)]

# ---------------------------------------------------------------------------------------------------------------- outside
o = sets.Set(p, 'outside', local(0, 0), -90, 5)
out = sets.Mesh(o)
OU = OUT_U
mid = (DOOR_V[0] + DOOR_V[1]) / 2


def obox(u0, v0, z0, u1, v1, z1, texture=WOOD, colour=WHITE, skip='', light=1.0):
    out.box((u0, v0, z0), (u1, v1, z1), texture, colour, 1.0, False, skip, light=light)


for v0, v1 in ((DOOR_V[0] - 0.16, DOOR_V[0]), (DOOR_V[1], DOOR_V[1] + 0.16)):
    obox(OU, v0, GROUND, OU + 0.05, v1, DOOR_HIGH, WOOD, DARKWOOD, 'x')
obox(OU, DOOR_V[0] - 0.22, DOOR_HIGH, OU + 0.08, DOOR_V[1] + 0.22, DOOR_HIGH + 0.14, WOOD, DARKWOOD, 'x')
obox(OU, DOOR_V[0] - 0.05, GROUND - 0.02, OU + 0.45, DOOR_V[1] + 0.05, -0.002, PAINT, (172, 168, 158), 'zx')      # a stone step
out.solid((OU, DOOR_V[0], GROUND - 0.02), (OU + 0.45, DOOR_V[1], -0.002))
# the canopy of striped velvet, on two iron brackets
top, edge, deep = 2.72, 2.42, 1.0
for k in range(10):
    a, b = mid - 1.35 + 0.27 * k, mid - 1.35 + 0.27 * (k + 1)
    colour = (255, 255, 255) if k % 2 else (255, 232, 190)
    texture = 'mb_velvet' if k % 2 else PAINT
    colour = WHITE if k % 2 else (228, 212, 176)
    for sign, light in ((1, 1.0), (-1, 0.6)):
        out.face([(OU, a, top), (OU + deep, a, edge), (OU + deep, b, edge), (OU, b, top)], (0.28 * sign, 0, 1 * sign), texture, colour, light=light)
    for sign in (1, -1):
        out.face([(OU + deep, a, edge), (OU + deep, b, edge), (OU + deep, (a + b) / 2, edge - 0.17)], (sign, 0, 0), texture, colour)
for v in (mid - 1.3, mid + 1.3):
    out.rod((OU + 0.02, v, 1.98), (OU + 0.8, v, 2.46), 0.018, BRASSY, IRON, 5)
# the name over the canopy, the hours and two lamps
obox(OU, mid - 1.82, 3.04, OU + 0.05, mid + 1.82, 3.70, WOOD, (80, 50, 34), 'x')


def outer(name, v, z, width, height, at):
    texture, u0, v0, u1, v1 = CELLS[name]
    out.face([(at, v - width / 2, z - height / 2), (at, v + width / 2, z - height / 2), (at, v + width / 2, z + height / 2),
              (at, v - width / 2, z + height / 2)], (1, 0, 0), texture, light=1.05, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


outer('name', mid, 3.37, 3.5, 0.55, OU + 0.055)
obox(OU, DOOR_V[1] + 0.45, 1.02, OU + 0.035, DOOR_V[1] + 1.15, 1.66, WOOD, (80, 50, 34), 'x')
outer('hours', DOOR_V[1] + 0.80, 1.34, 0.64, 0.51, OU + 0.04)
for v in (DOOR_V[0] - 0.55, DOOR_V[1] + 0.55):
    out.rod((OU, v, 2.02), (OU + 0.16, v, 2.08), 0.014, BRASSY, IRON, 5)
    out.rod((OU + 0.16, v, 1.93), (OU + 0.16, v, 2.20), 0.06, PAINT, (255, 220, 150), 8, True, 0.095)
    out.rod((OU + 0.16, v, 2.20), (OU + 0.16, v, 2.28), 0.11, BRASSY, IRON, 8, False, 0.02)
    out.rod((OU + 0.16, v, 1.89), (OU + 0.16, v, 1.93), 0.02, BRASSY, IRON, 8, True, 0.06)


def outside_model():
    """The things on the outer wall get a model of their own, because they are seen from the street."""
    part = out.part()
    spin = sets.turn(o.yaw)
    part.v, part.normal = part.v @ spin, part.normal @ spin
    model_ = p.wall_sign([part], local(0, 0))
    solid_ = col.Collision(model_.name, model_.number)
    solid_.boxes = list(out.collision.boxes)
    model_.collision = solid_
    return model_


# ---------------------------------------------------------------------------------------------------------------- photographs
# The couples of the gallery are people of the game, posed in our own ballroom.
def arm_points(part, side):
    """Which points are of one arm. From the hand we go along the edges: first all over the hand and the forearm, which only join
    the body at the elbow, and from there only upwards along the outside, so the hips stay out."""
    v = part.v
    _, same = np.unique(v.round(3), axis=0, return_inverse=True)
    out_, z = side * v[:, 1], v[:, 2]
    edges = np.vstack([part.t[:, [i, j]] for i, j in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2))])
    a, b = edges[:, 0], edges[:, 1]

    def spread(reached, allowed):
        while True:
            more = reached.copy()
            more[b[reached[a] & allowed]] = True
            points = np.zeros(same.max() + 1, bool)
            points[same[more]] = True          # points in one place stay together
            more = points[same]
            if (more == reached).all():
                return reached
            reached = more

    forearm = spread((out_ > 0.24) & (z < 0.15) & (z > -0.3), (z[b] < 0.15) & (out_[b] > 0.05))
    return spread(forearm, (z[b] >= 0.15) & (z[b] < 0.55) & (out_[b] > 0.15) & (z[b] >= z[a] - 0.03))


def hold(thing, angle, inward):
    """Swing both arms of a standing person forward around the shoulders, as to hold a partner. angle: degrees."""
    for part in thing.parts:
        v = part.v
        for side in (-1, 1):
            arm = arm_points(part, side) * np.clip((film.SHOULDER[1] + 0.08 - v[:, 2]) / 0.22, 0, 1)
            turn = math.radians(angle) * arm
            x, down = v[:, 0].copy(), v[:, 2] - film.SHOULDER[1]
            v[:, 0] = x * np.cos(turn) - down * np.sin(turn)
            v[:, 2] = film.SHOULDER[1] + down * np.cos(turn) + x * np.sin(turn)
            v[:, 1] -= side * inward * arm * np.clip(-down / 0.6, 0, 1)
    return thing


def photograph(man, woman, seed, look, pose):
    """One couple on the dance floor. look: 'sepia', 'grey' or 'colour'. pose: how they stand."""
    rng = np.random.default_rng(seed)
    centre = np.array((7.25 + rng.uniform(-1.6, 1.6), 11.2 + rng.uniform(-0.5, 1.0)))
    eye = world(centre[0] + rng.uniform(-0.25, 0.25), centre[1] - 2.55, 1.35)
    turn = math.radians(rng.uniform(-18, 18))
    across = np.array((math.cos(turn), math.sin(turn)))
    forward = np.array((-math.sin(turn), math.cos(turn)))
    apart, back = {0: (0.18, 0.0), 1: (0.17, 0.04), 2: (0.22, -0.02)}[pose]
    a, b = centre - across * apart - forward * back, centre + across * apart + forward * back
    couple = []
    for model, at, to, angle, inward in ((man, a, b, 58, 0.04), (woman, b, a, 72, 0.06)):
        heading_to = to if pose < 2 else (at + (to - at) * 0.6 - forward * 0.5)        # half turned to the camera
        t = film.person(model, world(at[0], at[1], 0), world(heading_to[0], heading_to[1], 0), arms_down=True)
        couple.append(hold(t, angle - 6 * pose, inward))
    image = scene.picture(p.things() + couple, eye, world(centre[0], centre[1], 0.98), (512, 640), 41, textures=256).resize((256, 320), Image.LANCZOS)
    a_ = np.asarray(image.convert('RGB'), float)
    yy, xx = np.mgrid[0:320, 0:256]
    edge = np.clip(np.hypot((xx - 128) / 150, (yy - 160) / 190) - 0.45, 0, 1)[..., None]
    if look != 'colour':
        grey = a_ @ (0.3, 0.59, 0.11)
        grey = np.clip((grey - np.percentile(grey, 2)) / (np.percentile(grey, 98) - np.percentile(grey, 2)), 0, 1)
        dark, light = ((48, 30, 18), (232, 210, 168)) if look == 'sepia' else ((26, 26, 28), (226, 226, 222))
        a_ = np.array(dark, float) + grey[..., None] * (np.array(light, float) - dark)
    else:
        a_ = a_ * 1.18 + (10, 4, -6)
    a_ = a_ * (1 - 0.55 * edge)
    return film._like_film(noise(a_, seed, 4), rng)


COUPLES = [('wmori', 'wfyri'), ('bmyri', 'bfyri'), ('wmyri', 'wfyst'), ('hmyri', 'hfyri'), ('wmybu', 'wfybu'), ('bmybu', 'bfybu'),
           ('somyri', 'sofyri'), ('wmyst', 'wfyst'), ('bmost', 'bfost'), ('hmost', 'hfost'), ('wmyconb', 'wfyburg'), ('bmyst', 'bfori'),
           ('omori', 'wfost'), ('wmost', 'wfori'), ('hmyst', 'wfyri')]
LOOKS = ['sepia', 'sepia', 'sepia', 'sepia', 'grey', 'grey', 'grey', 'grey', 'colour', 'colour', 'colour', 'colour', 'colour', 'colour', 'grey']


def gallery():
    sheet_ = Image.new('RGB', (1024, 1024), (40, 30, 24))
    for k, ((man, woman), look) in enumerate(zip(COUPLES, LOOKS)):
        image = photograph(man, woman, 40 + k, look, 0 if k == 14 else k % 3)
        # A cell is square, so that the texture keeps its size; the frames take its middle 204 of 256 pixels.
        x, y = (k % 4) * 256, (k // 4) * 256
        sheet_.paste(image.resize((204, 252), Image.LANCZOS), (x + 26, y + 2))
    p.texture('mb_photos', sheet_)


outside_model()
p.texture('mb_photos', Image.new('RGB', (64, 64), (60, 46, 36)))
gallery()

# ---------------------------------------------------------------------------------------------------------------- the zone
a, b = world(-0.1, -0.1, -0.4), world(W + 0.1, D + 0.1, H + 0.15)
p.ini = '''[Indoor.BallroomLS]
; the back of a corner block that never had an enex
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Marigold Ballroom
Sky=4
Windows=1
''' % (*a, *b)

music.add(p, 'record player', local(GU, GV - 0.3, 0.9), 'K-Rose', hours=(14, 20), volume=0.45, reach=18)

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
G = F + GROUND
for name, u, v, z in (('street', W + 1.5, mid, GROUND), ('step', W + 0.6, mid, 0), ('inside', W - 0.9, mid, 0), ('turn', 12.4, 3.0, 0),
                      ('south', 10.0, 3.2, 0), ('middle', 5.5, 3.2, 0), ('westend', 0.55, 2.6, 0), ('behind', 0.55, 0.9, 0),
                      ('bar', 2.7, 0.9, 0), ('aisle_w', 2.3, 3.5, 0), ('w_low', 2.3, 7.2, 0), ('w_edge', 2.45, 11.2, 0),
                      ('w_top', 2.3, 15.0, 0), ('record', 2.75, 16.7, 0), ('e_aisle', 12.1, 5.0, 0), ('e_mid', 12.1, 11.8, 0)):
    h.point(name, *local(u, v, z))
h.link('street', 'step', 'inside', 'turn', 'south', 'middle', 'aisle_w', 'w_low', 'w_edge', 'w_top', 'record')
h.link('aisle_w', 'westend', 'behind', 'bar')
h.link('turn', 'e_aisle', 'e_mid')
PEOPLE_SPOTS = (
    ('serving', 'bar', (2.7, 0.9), (0, 1), 'stand'),
    ('record', 'record', (2.75, 17.05), (0, 1), 'stand'),
    ('two', 'w_top', (TU, TV - 0.78), (0, 1), 'at_table'),
    ('walter_table', 'w_low', (WEST_U, 8.2 - 0.9), (0, 1), 'at_table'),
    ('east_table', 'e_mid', (EAST_U, 10.8 + 0.9), (0, -1), 'at_table'),
    ('talk_a', 'w_edge', (2.75, 10.9), (0, 1), 'talk'),
    ('talk_b', 'w_edge', (2.75, 11.75), (0, -1), 'talk'),
)
for name, point, at, look, action in PEOPLE_SPOTS:
    h.spot(name, point, local(*at)[:2], look, action, F, up=0.08 if action == 'at_table' else 0.0)
h.away(*local(W + 1.9, 25.5, GROUND))
h.away(*local(W + 1.9, 29.0, GROUND))
h.person(9, 'woman', {13: 'serving', 15: 'record', 16: 'serving', 19: 'record', 20: 'serving', 21: 'out'})      # she runs it
h.person(89, 'woman', {14: 'two', 19: 'out'})                                                                  # the table for two
h.person(57, 'man', {14: 'walter_table', 15: 'talk_a', 17: 'walter_table', 18: 'talk_a', 20: 'out'})
h.person(10, 'woman', {15: 'talk_b', 17: 'east_table', 18: 'talk_b', 20: 'out'})
h.away_during('INTRO', 'DRUGS4', 'SWEET4')

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = world(W + 2.0, mid, GROUND + 0.5)
p.opening((X0 + W, Y0 + DOOR_V[0], F - 0.005), (EAST_OUT, Y0 + DOOR_V[1], F + DOOR_HIGH), 0)
p.goals = {'inside the door': world(W - 1.2, mid, 0.1), 'at the tea counter': world(3.0, 2.8, 0.1), 'behind the counter': world(2.7, 0.9, 0.1),
           'at the cloakroom': world(7.8, 2.4, 0.1), 'at the rules': world(12.2, 1.2, 0.1), 'on the dance floor': world(7.25, 9.6, 0.1),
           'before the stage': world(7.25, 14.6, 0.1), 'at the record cabinet': world(2.75, 16.8, 0.1),
           'at the table for two': world(2.4, 16.0, 0.1), 'at the shoes': world(12.7, 17.0, 0.1)}
EYES = [world(u, v, 1.65) for u, v in ((13.2, mid), (12.8, 1.4), (12.8, 3.6), (7.25, 3.3), (3.0, 3.2), (2.7, 0.9), (7.25, 9.6), (2.4, 12.0),
                                       (12.1, 9.0), (7.25, 14.7), (2.4, 16.8), (12.6, 16.5), (13.6, 2.4))]

VIEWS = {  # name: (eye in (u, v, z), target, field of view)
    'street': ((W + 9.5, 9.0, 1.9), (W, 2.6, 1.7), 62),
    'front': ((W + 6.0, 2.4, 1.6), (W, 2.4, 1.9), 65),
    'entry': ((13.6, 2.4, 1.7), (4.0, 9.0, 1.3), 85),
    'hall': ((7.25, 2.9, 2.1), (7.25, 16.0, 1.3), 80),
    'back': ((7.25, 15.1, 2.2), (7.25, 2.0, 1.2), 80),
    'west': ((11.0, 12.5, 1.8), (0.0, 8.0, 1.6), 78),
    'east': ((3.5, 12.5, 1.8), (14.5, 7.6, 1.6), 78),
    'stage': ((7.0, 10.6, 1.75), (7.25, 18.0, 1.5), 70),
    'tea': ((4.2, 4.4, 1.7), (2.6, 0.3, 1.2), 70),
    'cloak': ((8.2, 4.3, 1.7), (7.9, 0.2, 1.5), 70),
    'door': ((10.2, 3.4, 1.7), (13.0, 0.6, 1.3), 80),
    'two': ((2.9, 14.8, 1.6), (0.9, 16.9, 1.0), 65),
    'card': ((1.45, 15.45, 1.45), (1.3, 15.95, 0.74), 55),
    'record': ((2.55, 15.55, 1.75), (2.55, 18.0, 1.15), 68),
    'shoes': ((11.0, 15.0, 1.7), (13.6, 17.8, 0.7), 70),
    'ball': ((4.0, 6.0, 1.6), (7.6, 10.4, 3.6), 70),
    'gallery': ((3.2, 9.2, 1.65), (0.0, 9.4, 1.75), 65),
}


def shot(name, size=(1600, 1000)):
    e, t, fov = VIEWS[name]
    return scene.picture(p.things(), world(*e), world(*t), size, fov, swings=p if name in ('street', 'front') else None, textures=512)


def above(u, v):
    return scene.picture(p.things(), world(u, v, 3.3), world(u, v + 0.01, 0), (800, 800), 50, cut=ORIGIN[2] + F + 2.0, textures=256)


SEATS = [(WEST_U, v) for v in TABLES_V] + [(EAST_U, v) for v in TABLES_V] + [(TU, TV), (7.25, 16.5)]

if __name__ == '__main__':
    if 'pictures' not in sys.argv[1:]:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    sheet_ = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('hall', 'back', 'two', 'front')):
        sheet_.paste(shot(name, (800, 450)), ((i % 2) * 800, (i // 2) * 450))
    sheet_.save(os.path.join(folder, 'progress.png'))
    os.makedirs(os.path.join(folder, 'views'), exist_ok=True)
    for name in [a for a in sys.argv[1:] if a in VIEWS] or (VIEWS if 'views' in sys.argv[1:] else ()):
        shot(name).save(os.path.join(folder, 'views', name + '.png'))
    if 'views' in sys.argv[1:] or 'plan' in sys.argv[1:]:
        plan = scene.picture(p.things(), world(W / 2, D / 2, 34), world(W / 2, D / 2 + 0.01, 0), (1400, 1600), 36, cut=ORIGIN[2] + F + 2.0,
                             swings=p, textures=256)
        plan.save(os.path.join(folder, 'plan.png'))
        seats = Image.new('RGB', (4000, 1600))
        for i, at in enumerate(SEATS):
            seats.paste(above(*at), ((i % 5) * 800, (i // 5) * 800))
        seats.save(os.path.join(folder, 'views', 'seats.png'))
