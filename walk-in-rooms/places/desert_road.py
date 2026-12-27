"""The rock shop in the red shack south of the gas station on the desert road.

Outside it is a shack of rusty tin with a wooden door, a screen door that hangs open and four small windows. So inside is what
one stubborn old man can run alone there: a shop for stones that he found himself, with a bench where he grinds them, and behind
a partition his bed, stove and table. The highway moved and he did not.

The model des_ruin2_ stands three times on the map, so the changed one has its own number and `Swap` puts it here. All positions
are in the frame of the building: +x is the front with the door, the back room is at +y."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import dff
import cut
import life
import moving
import music
import pictures
import scene
import txd
from flat import Model
from place import Place

p = Place('DesertRocks', 'des_ruin2_', (610.2, 1550.0), 19220)
B = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, '..', 'out', 'DesertRocks', 'tmp')
os.makedirs(TMP, exist_ok=True)

F, C = 0.62, 3.06                          # floor and ceiling. The top of the step before the door is at 0.6
X0, X1, Y0, Y1 = -2.10, 2.12, -3.39, 3.36  # inner faces of the outer walls
PY0, PY1 = 1.45, 1.55                      # the partition between the shop and the room behind it
DOORWAY = (-0.46, 0.45)                    # x, in the partition
DOOR = (-0.63, 0.26)                       # y, at the painted door
TOP = F + 2.07
# The windows of the building: the axis of the wall, the plane of the painted pane, and the hole (from, to, z from, z to).
WINDOWS = ((0, 2.16, (-2.66, -1.59, 1.52, 2.31)), (0, 2.16, (1.65, 2.37, 1.66, 2.37)),
           (0, -2.15, (-2.07, -1.20, 1.42, 2.26)), (1, 3.41, (-0.70, 0.06, 1.61, 2.30)))
INNER_FACE = {(0, 2.16): X1, (0, -2.15): X0, (1, 3.41): Y1}


def rows_turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def game_parts(number):
    name, archive = assets.models()[number][:2]
    return dff.read(assets.files().get(name + '.dff')), archive


def image_of(archive, name, size=256):
    return Image.fromarray(np.asarray(txd.image(archive, name, size)).astype(np.uint8)).convert('RGBA').resize((size, size))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- textures
# Painted boards: the old planks of the desert, washed over with a pale green that has faded.
planks = image_of('oldwest', 'des_woodslats2').convert('RGB')
grey = planks.convert('L').point(lambda v: min(255, int(v * 1.5 + 55)))
p.texture('rk_boards', Image.composite(Image.new('RGB', (256, 256), (178, 190, 166)), Image.new('RGB', (256, 256), (96, 92, 76)), grey), plain=True)
p.texture('rk_floor', planks.point(lambda v: min(255, int(v * 1.18 + 12))), plain=True)
p.texture('rk_wood', like=('cj_office', 'cj_wood5'))
p.texture('rk_tin', like=(B.archive, 'ws_corr_metal1'))
p.texture('ah_bantisto', like=('contachou1_lae2', 'ah_bantisto'))
p.texture('cj_lightwood', like=('cj_seating', 'cj_lightwood'))
p.texture('cj_tartan', like=('cj_beds', 'cj_tartan'))
p.texture('cj_pillowcase', like=('cj_beds', 'cj_pillowcase'))

# The window of the building, with the glass see-through. The dark wooden bars stay.
pane = np.array(image_of(B.archive, 'sw_cabwin01', 256))
bright = pane[..., :3].astype(int).mean(2) > 95
pane[..., 3] = np.where(bright, 55, 255)
p.texture('rk_win', Image.fromarray(pane, 'RGBA'), plain=True)

# All flat colours are squares of one picture.
COLOURS = dict(iron=(58, 54, 52), black=(30, 28, 28), alu=(150, 154, 156), cream=(222, 210, 176), red=(146, 46, 34), green=(78, 98, 66),
               blue=(70, 98, 128), brass=(176, 138, 66), glow=(255, 244, 208), cork=(150, 108, 66), brown=(92, 60, 40), white=(218, 214, 202),
               enamel=(206, 190, 148), water=(92, 112, 116), rag=(150, 70, 56), paper=(214, 202, 170))
NAMES = list(COLOURS)
pal = Image.new('RGB', (128, 128))
for i, n in enumerate(NAMES):
    pal.paste(COLOURS[n], (32 * (i % 4), 32 * (i // 4), 32 * (i % 4) + 32, 32 * (i // 4) + 32))
p.texture('rk_pal', pal, plain=True)


def swatch(name):
    i = NAMES.index(name)
    u, v = (i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4
    return lambda pts: np.tile((u, v), (len(pts), 1))


# The stones: eight kinds, cut from the rock textures of the game and some of them coloured, in one picture.
def tinted(archive, name, dark, light):
    g = image_of(archive, name, 128).convert('L')
    a = np.asarray(g).astype(float)
    a = np.clip((a - a.mean()) / (a.std() + 1e-6) * 0.22 + 0.5, 0, 1)[..., None]
    return Image.fromarray((np.array(dark) * (1 - a) + np.array(light) * a).astype(np.uint8))


STONES = dict(grey=image_of('weemap', 'rocktb128', 128).convert('RGB'), red=image_of('dynquarryrock', 'des_redrock2', 128).convert('RGB'),
              agate=image_of('kmb_rckx', 'larock256', 128).convert('RGB'),
              quartz=tinted('weemap', 'rocktb128', (150, 150, 160), (250, 248, 244)),
              amethyst=tinted('weemap', 'rocktb128', (52, 28, 78), (196, 150, 224)),
              copper=tinted('kmb_rckx', 'larock256', (20, 68, 60), (104, 190, 160)),
              sulphur=tinted('weemap', 'rocktb128', (132, 100, 24), (246, 214, 92)),
              wood=tinted('kmb_rckx', 'larock256', (58, 34, 26), (188, 128, 90)))
KINDS = list(STONES)
atlas = Image.new('RGB', (512, 256))
for i, n in enumerate(KINDS):
    atlas.paste(STONES[n], (128 * (i % 4), 128 * (i // 4)))
p.texture('rk_stones', atlas, plain=True)


def stone_uv(kind, pts, facing):
    """A flat projection of the points into the square of this kind of stone."""
    i = KINDS.index(kind)
    axis = int(np.argmax(np.abs(facing)))
    a, b = [k for k in range(3) if k != axis]
    q = pts[:, [a, b]]
    q = q - q.min(0)
    q = q / max(q.max(), 1e-3) * 0.86 + 0.07
    return np.stack([(i % 4 + q[:, 0]) / 4, (i // 4 + q[:, 1]) / 2], 1)


def stone_face(m, points, centre, kind, light=(190, 138)):
    points = np.asarray(points, float)
    n = np.cross(points[1] - points[0], points[2] - points[0])
    if np.linalg.norm(n) < 1e-9:
        return
    if n @ (points.mean(0) - centre) < 0:
        n = -n
    n = n / np.linalg.norm(n)
    shade = 0.72 + 0.28 * max(0, n @ (0.35, 0.25, 0.9)) + 0.08 * abs(n[0])
    m.face(points, n, 'rk_stones', lambda pts, k=kind, n=n: stone_uv(k, pts, n), (light[0] * shade, light[1] * shade))


ROCKS = [game_parts(n)[0] for n in (3929, 3930, 3931)]


def rock(m, at, size, kind, seed=0, flat=0.8):
    """A stone with the form of a rock of the game. at: the point on which it lies. size: its width in metres."""
    rng = np.random.default_rng(seed)
    parts = ROCKS[seed % 3]
    v = np.vstack([q.v for q in parts])
    low, high = v.min(0), v.max(0)
    centre = (low + high) / 2
    k = size / max((high - low)[:2])
    turn = rows_turn(rng.uniform(0, 360))
    stretch = np.array((1.0, rng.uniform(0.75, 1.0), flat))
    place = lambda q: ((q - centre) * k * stretch) @ turn
    bottom = place(v)[:, 2].min()
    move = np.array(at, float) - (0, 0, bottom)
    for part in parts:
        for t in part.t:
            stone_face(m, place(part.v[t]) + move, move, kind)


def crystals(m, at, size, kind, seed=0, count=5):
    """A group of crystals with six sides and a point."""
    rng = np.random.default_rng(seed)
    at = np.array(at, float)
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-.3, .3)
        lean = 0 if i == 0 else rng.uniform(.35, .7)
        up = np.array((math.cos(a) * lean, math.sin(a) * lean, 1.0))
        up /= np.linalg.norm(up)
        side = np.cross(up, (1, 0, 0))
        side /= np.linalg.norm(side)
        other = np.cross(up, side)
        long = size * (1.0 if i == 0 else rng.uniform(.5, .75))
        r = long * 0.2
        foot = at + np.array((math.cos(a), math.sin(a), 0)) * (0 if i == 0 else size * 0.2)
        ring = [side * math.cos(k * math.pi / 3) * r + other * math.sin(k * math.pi / 3) * r for k in range(6)]
        tip = foot + up * long
        middle = foot + up * long * 0.5
        for k in range(6):
            low0, low1 = foot + ring[k], foot + ring[(k + 1) % 6]
            high0, high1 = low0 + up * long * 0.68, low1 + up * long * 0.68
            stone_face(m, [low0, low1, high1, high0], middle, kind, (215, 160))
            stone_face(m, [high0, high1, tip], middle, kind, (235, 176))


def geode(m, at, size, kind, seed=0):
    """A round stone that was cut in two: rough brown outside, a pale ring, and crystals in the hollow that we look into."""
    rng = np.random.default_rng(seed)
    at = np.array(at, float)
    r, high, sides = size / 2, size * 0.40, 10
    wobble, bumps = rng.uniform(.8, 1.15, sides), rng.uniform(.9, 1.1, sides)

    def ring(k, share, z, rough=True):
        a, w = 2 * math.pi * k / sides, wobble[k % sides] if rough else 1
        return at + (math.cos(a) * r * share * w, math.sin(a) * r * share * w, z * (bumps[k % sides] if rough else 1))
    centre = at + (0, 0, high * 0.6)
    up = np.array((0, 0, 1.0))
    for k in range(sides):
        outer = 'agate' if k % 3 else 'red'
        stone_face(m, [ring(k, .55, 0), ring(k + 1, .55, 0), ring(k + 1, 1.05, high * .55), ring(k, 1.05, high * .55)], centre, outer, (160, 116))
        stone_face(m, [ring(k, 1.05, high * .55), ring(k + 1, 1.05, high * .55), ring(k + 1, .92, high), ring(k, .92, high)], centre, outer, (160, 116))
        for a, b, z0, z1, what in ((.92, .72, high, high, 'quartz'), (.72, .40, high, high * .5, kind), (.40, 0, high * .5, high * .4, kind)):
            q = [ring(k, a, z0), ring(k + 1, a, z0), ring(k + 1, b, z1)] + ([ring(k, b, z1)] if b else [])
            m.face(q, up, 'rk_stones', lambda pts, w=what: stone_uv(w, pts, up), (225, 165) if k % 2 else (150, 112))
        if k % 2:
            tip = ring(k, .48, high * 1.02, False)
            foot = [ring(k - .5, .62, high * .66, False), ring(k + .5, .62, high * .66, False), ring(k, .30, high * .5, False)]
            for i in range(3):
                stone_face(m, [foot[i], foot[(i + 1) % 3], tip], sum(foot) / 3, kind, (240, 180))


# ---- signs, papers and pictures, in one picture of 1024 x 1024
SIGNS = Image.new('RGB', (1024, 1024), (110, 90, 70))
CELLS = {}


def cell(name, box, picture):
    x, y, w, h = box
    SIGNS.paste(picture.convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
    CELLS[name] = ((x + .5) / 1024, (y + .5) / 1024, (x + w - .5) / 1024, (y + h - .5) / 1024)


def words(d, at, text, size, colour, face, width):
    while d.textlength(text, font=font(size, face)) > width:
        size -= 1
    d.text(at, text, font=font(size, face), fill=colour, anchor='mm')


def card(w, h, ground, lines, face='Inkfree', edge=None):
    """lines: (y as a share, text, letter height as a share, colour)."""
    im = Image.new('RGB', (w, h), ground)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((5, 5, w - 6, h - 6), outline=edge, width=max(3, h // 40))
    for y, text, tall, colour in lines:
        words(d, (w / 2, y * h), text, int(tall * h), colour, face, w * 0.88)
    return im


INK, PAPER, CREAM, RUST = (36, 30, 26), (230, 222, 198), (234, 220, 180), (140, 40, 24)


def painted(w, h, lines):
    """Letters painted by hand on old boards."""
    boards = image_of('oldwest', 'des_woodslats2', 512).convert('RGB').resize((w, w)).crop((0, 0, w, h))
    im = Image.blend(boards, Image.new('RGB', (w, h), (156, 128, 92)), 0.34)
    d = ImageDraw.Draw(im)
    for y, text, tall, colour in lines:
        d_size = int(tall * h)
        while d.textlength(text, font=font(d_size, 'impact')) > w * 0.9:
            d_size -= 1
        d.text((w / 2 + 3, y * h + 3), text, font=font(d_size, 'impact'), fill=(40, 26, 18), anchor='mm')
        d.text((w / 2, y * h), text, font=font(d_size, 'impact'), fill=colour, anchor='mm')
    return im


cell('board', (0, 0, 1024, 224), painted(1024, 224, [(0.36, 'ROCKS  &  GEMS', .56, CREAM), (0.80, 'PETRIFIED WOOD - GEODES CUT WHILE YOU WAIT', .19, (244, 190, 90))]))
cell('open', (0, 224, 192, 96), card(192, 96, PAPER, [(0.5, 'OPEN', .62, RUST)], 'impact', RUST))
cell('highway', (192, 224, 320, 160), card(320, 160, (238, 230, 204), [(0.30, 'THE HIGHWAY MOVED.', .20, INK), (0.64, 'I did not.', .24, INK), (0.88, '- Virgil', .14, INK)]))
cell('touch', (512, 224, 256, 96), card(256, 96, (236, 214, 140), [(0.33, 'You lick it,', .34, INK), (0.72, 'you bought it.', .34, INK)]))
for i, (name, a, b) in enumerate((('t1', 'GEODES', '$4 and $9'), ('t2', 'AGATE', '75c a piece'), ('t3', 'AMETHYST', '$6'), ('t4', 'PETRIFIED WOOD', '$2 a pound'),
                                  ('t5', 'COPPER ORE', '$1.50'), ('t6', 'DESERT ROSE', 'not for sale'))):
    cell(name, (768, 224 + 64 * i, 192, 64), card(192, 64, PAPER, [(0.30, a, .40, INK), (0.74, b, .38, RUST)]))


def found_map():
    """The map of the game with his finds marked in red."""
    low, high, size = (-900, 500), (1500, 2900), (480, 480)
    im = Image.new('RGB', (512, 560), PAPER)
    d = ImageDraw.Draw(im)
    words(d, (256, 30), 'WHERE I FOUND THEM', 36, RUST, 'Inkfree', 480)
    chart = pictures.state_map(low, high, size)
    c = ImageDraw.Draw(chart)
    for text, x, y in (('agate', -500, 1700), ('wood', -200, 2350), ('geodes', 120, 900), ('copper', 700, 1000), ('rose', -650, 2150)):
        q = pictures.on_map(x, y, low, high, size)
        c.line((q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8), fill=(210, 30, 24), width=5)
        c.line((q[0] - 8, q[1] + 8, q[0] + 8, q[1] - 8), fill=(210, 30, 24), width=5)
        c.text((q[0], q[1] + 20), text, font=font(24, 'Inkfree'), fill=(255, 250, 230), anchor='mm', stroke_width=3, stroke_fill=(30, 20, 16))
    q = pictures.on_map(610, 1550, low, high, size)
    c.ellipse((q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8), fill=(250, 220, 40), outline=(40, 20, 10), width=3)
    c.text((q[0] - 12, q[1]), 'ME', font=font(26, 'Inkfree'), fill=(255, 235, 90), anchor='rm', stroke_width=3, stroke_fill=(30, 20, 10))
    im.paste(chart, (16, 62))
    return im


cell('map', (0, 384, 384, 420), found_map())


def photo(name, eye, target):
    path = os.path.join(TMP, 'photo_%s.png' % name)
    if not os.path.exists(path):
        pictures.photo(eye, target, (256, 192), old=True).save(path)
    return Image.open(path)


def framed(picture, text):
    im = Image.new('RGB', (256, 220), (236, 228, 206))
    im.paste(picture.resize((232, 174)), (12, 12))
    words(ImageDraw.Draw(im), (128, 203), text, 24, INK, 'Inkfree', 230)
    return im


cell('photo1', (384, 384, 256, 220), framed(photo('rocks', (-640, 2250, 60), (-900, 2300, 100)), 'first dig, 1961'))
cell('photo2', (640, 612, 256, 220), framed(photo('here', (660, 1560, 14), (610, 1550, 5)), 'home'))
def calendar():
    im = card(128, 176, PAPER, [(0.10, 'JULY 1992', .11, RUST)], 'arialbd')
    d = ImageDraw.Draw(im)
    for k in range(31):
        x, y = 16 + 16 * ((k + 3) % 7), 44 + 26 * ((k + 3) // 7)
        d.text((x, y), str(k + 1), font=font(11), fill=RUST if (k + 3) % 7 == 0 else INK, anchor='mm')
    d.ellipse((16 + 16 * 6 - 9, 44 + 26 * 2 - 9, 16 + 16 * 6 + 9, 44 + 26 * 2 + 9), outline=RUST, width=2)
    return im


cell('calendar', (384, 612, 128, 176), calendar())
p.texture('rk_signs', SIGNS)


def paper(m, axis, value, centre, z, width, height, facing, name, light=(212, 160)):
    """A sign or paper flat on an upright surface, readable from the side that it faces."""
    u0, v0, u1, v1 = CELLS[name]
    side = 1 - axis
    right = facing if axis == 0 else -facing
    c = np.full((4, 3), value, float)
    c[:, side] = [centre - right * width / 2, centre + right * width / 2, centre + right * width / 2, centre - right * width / 2]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    table = {tuple(q.round(4)): t for q, t in zip(c, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))}
    f = np.zeros(3)
    f[axis] = facing
    m.face(c, f, 'rk_signs', lambda pts: np.array([table[tuple(q.round(4))] for q in pts]), light)


def box(m, low, high, colour, light=(184, 136), solid=False, sides='-x +x -y +y +z -z'):
    for side in sides.split():
        axis, way = 'xyz'.index(side[1]), 1 if side[0] == '+' else -1
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), (high if way > 0 else low)[axis], float)
        c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
        f = np.zeros(3)
        f[axis] = way
        shade = {2: 1.0 if way > 0 else 0.7, 0: 0.86, 1: 0.94}[axis]
        m.face(c, f, 'rk_pal', swatch(colour), (light[0] * shade, light[1] * shade))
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


def wood(m, low, high, solid=False, light=(170, 124)):
    m.box(low, high, 'rk_wood', 1.0, light, solid)


def prism(m, centre, radius, high, sides, side_face, cap_face, axis=2):
    """A prism along an axis, from its centre. side_face(points, middle) and cap_face(points, way) draw it."""
    a, b = [i for i in range(3) if i != axis]
    point = lambda k, h: np.array(centre, float) + np.eye(3)[a] * math.cos(2 * math.pi * k / sides) * radius \
        + np.eye(3)[b] * math.sin(2 * math.pi * k / sides) * radius + np.eye(3)[axis] * h
    for k in range(sides):
        side_face([point(k, 0), point(k + 1, 0), point(k + 1, high), point(k, high)], np.array(centre, float) + np.eye(3)[axis] * high / 2)
    for h, way in ((0, -1), (high, 1)):
        cap_face([point(k, h) for k in range(sides)], np.eye(3)[axis] * way)


# The paper labels of tins and bottles: one row for each word, with the word twice so that it goes around a tin.
LABELS = ('BEANS', 'COFFEE', 'SALT', 'GAS')
labels = Image.new('RGB', (256, 256), (228, 214, 176))
d = ImageDraw.Draw(labels)
for row, word in enumerate(LABELS):
    y = 64 * row
    for k, x in enumerate((0, 128)):
        d.rectangle((x, y, x + 128, y + 9), fill=(150, 46, 34))
        d.rectangle((x, y + 54, x + 128, y + 63), fill=(150, 46, 34))
        d.text((x + 64, y + 32), word, font=font(26), fill=(50, 34, 26), anchor='mm')
p.texture('rk_label', labels, plain=True)


def label(m, centre, radius, high, word, sides=8):
    """A paper label around the middle of a tin that stands at centre."""
    row = LABELS.index(word)
    ring_ = lambda k, h: np.array(centre, float) + (radius * 1.03 * math.cos(2 * math.pi * k / sides),
                                                    radius * 1.03 * math.sin(2 * math.pi * k / sides), h)
    for k in range(sides):
        # The first corner is at the right of the face as seen from outside, so u runs from the next corner back to it.
        u0, u1 = 1 - k / sides, 1 - (k + 1) / sides
        points = [ring_(k, high * 0.18), ring_(k + 1, high * 0.18), ring_(k + 1, high * 0.82), ring_(k, high * 0.82)]
        uv = np.array(((1 - u0, row + 1), (1 - u1, row + 1), (1 - u1, row), (1 - u0, row))) / (1, len(LABELS))
        m.face(points, sum(points) / 4 - centre - (0, 0, high / 2), 'rk_label', lambda pts, uv=uv: uv, (200, 146))


def handle(m, centre, radius, high, colour, way=1):
    """The handle of a mug or a jug, on its side towards +x (way 1) or -x (way -1)."""
    x, y, z = centre
    far = x + way * (radius + 0.03)
    for z0, z1 in ((0.2, 0.32), (0.68, 0.8)):
        box(m, (min(x + way * radius * 0.9, far), y - 0.007, z + high * z0), (max(x + way * radius * 0.9, far), y + 0.007, z + high * z1), colour)
    box(m, (far - 0.006, y - 0.007, z + high * 0.2), (far + 0.006, y + 0.007, z + high * 0.8), colour)


def can(m, centre, radius, high, colour, top='alu', sides=8):
    def side(q, middle):
        out = sum(q) / 4 - middle
        m.face(q, out, 'rk_pal', swatch(colour), (190, 140))
    prism(m, centre, radius, high, sides, side, lambda q, n: m.face(q, n, 'rk_pal', swatch(top), (205, 150)) if n[2] > 0 else None)


def log(m, centre, radius, high, seed=0, sides=11):
    """A piece of petrified trunk: uneven bark around it, and agate where it was cut."""
    rng = np.random.default_rng(seed)
    centre = np.array(centre, float)
    rings = []
    for z in (0, high * 0.45, high):
        wobble = rng.uniform(0.82, 1.12, sides)
        rings.append([centre + (math.cos(2 * math.pi * k / sides) * radius * wobble[k], math.sin(2 * math.pi * k / sides) * radius * wobble[k],
                                z if z < high else z + rng.uniform(-.02, .02)) for k in range(sides)])
    for low, up in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            for tri in ((low[k], low[j], up[j]), (low[k], up[j], up[k])):
                stone_face(m, list(tri), centre + (0, 0, high / 2), 'wood', (180, 130))
    top = rings[-1]
    middle = centre + (0, 0, high)
    inner = [middle + (q - middle) * 0.82 for q in top]
    up = np.array((0, 0, 1.0))
    for k in range(sides):
        j = (k + 1) % sides
        stone_face(m, [top[k], top[j], inner[j], inner[k]], middle - (0, 0, 1), 'wood', (215, 158))
        m.face([middle, inner[k], inner[j]], up, 'rk_stones', lambda pts: stone_uv('agate', pts, up), (225, 165))


# ---------------------------------------------------------------------------------------------------- the shell
shell = Model(p)
HOLES = {}
for axis, plane, hole in WINDOWS:
    HOLES.setdefault((axis, plane), []).append(hole)
front_holes = HOLES[(0, 2.16)] + [(*DOOR, F, TOP)]
shell.wall(0, X1, (Y0, Y1), C, -1, 'rk_boards', front_holes, uv=0.55, base=F, solid=False, light=(186, 138))
shell.wall(0, X0, (Y0, Y1), C, 1, 'rk_boards', HOLES[(0, -2.15)], uv=0.55, base=F, solid=False, light=(186, 138))
shell.wall(1, Y0, (X0, X1), C, 1, 'rk_boards', uv=0.55, base=F, solid=False, light=(172, 128))
shell.wall(1, Y1, (X0, X1), C, -1, 'rk_boards', HOLES[(1, 3.41)], uv=0.55, base=F, solid=False, light=(172, 128))
# Collision of the outer walls. The doorway is a little wider, so that the door can swing.
solid_walls = Model(p)
wide_door = (DOOR[0] - 0.08, DOOR[1] + 0.08, F - 0.06, TOP + 0.05)
solid_walls.wall(0, X1, (Y0, Y1), C, -1, 'rk_boards', HOLES[(0, 2.16)] + [wide_door], base=F)
solid_walls.wall(0, X0, (Y0, Y1), C, 1, 'rk_boards', HOLES[(0, -2.15)], base=F)
solid_walls.wall(1, Y0, (X0, X1), C, 1, 'rk_boards', base=F)
solid_walls.wall(1, Y1, (X0, X1), C, -1, 'rk_boards', HOLES[(1, 3.41)], base=F)
shell.solid.add(solid_walls.solid.v, solid_walls.solid.t, solid_walls.solid.mat)
# The partition starts at the floor. Model.partition starts at height 0, below this floor and outside the building.
for y, facing in ((PY0, -1), (PY1, 1)):
    shell.wall(1, y, (X0, X1), C, facing, 'rk_boards', [(*DOORWAY, F, TOP)], base=F)
for x, facing in ((DOORWAY[0], 1), (DOORWAY[1], -1)):
    shell.rect(0, x, (PY0, F), (PY1, TOP), facing, 'rk_wood', 1.0, solid=True)
shell.rect(2, TOP, (DOORWAY[0], PY0), (DOORWAY[1], PY1), -1, 'rk_wood', 1.0, solid=True)
for x in (DOORWAY[0] - 0.07, DOORWAY[1]):
    for y in (PY0 - 0.015, PY1):
        wood(shell, (x, y, F), (x + 0.07, y + 0.015, TOP + 0.07))
for y in (PY0 - 0.015, PY1):
    wood(shell, (DOORWAY[0], y, TOP), (DOORWAY[1], y + 0.015, TOP + 0.07))
shell.rect(2, F, (X0, Y0), (X1, Y1), 1, 'rk_floor', 0.55, (176, 128), True)
shell.rect(2, C, (X0, Y0), (X1, Y1), -1, 'rk_tin', 0.6, (160, 120))
for y in (-2.45, -0.95, 0.55, 2.45):
    wood(shell, (X0, y - 0.06, C - 0.11), (X1, y + 0.06, C), light=(130, 100))
# Corner posts and the plate on top of the walls: the frame of the shack shows inside.
for x in (X0, X1 - 0.07):
    for y in (Y0, Y1 - 0.07):
        wood(shell, (x, y, F), (x + 0.07, y + 0.07, C - 0.11), light=(140, 108))
# The sides of the windows, from the inner face to the pane, and of the door.
for axis, plane, hole in WINDOWS:
    inner = INNER_FACE[(axis, plane)]
    shell.reveal(axis, hole, *sorted((inner, plane)), 'rk_wood', solid=False)
    s0, s1, z0, z1 = hole
    way = -1 if plane > 0 else 1
    for a, b, c, d in ((s0 - 0.05, s0, z0 - 0.05, z1 + 0.05), (s1, s1 + 0.05, z0 - 0.05, z1 + 0.05), (s0, s1, z1, z1 + 0.05), (s0 - 0.08, s1 + 0.08, z0 - 0.05, z0)):
        low, high = [0, 0, c], [0, 0, d]
        low[axis], high[axis] = sorted((inner, inner + way * 0.018))
        low[1 - axis], high[1 - axis] = a, b
        wood(shell, low, high)
# The jambs of the two front windows also cover the thickness of the outer wall.
for axis, plane, hole in WINDOWS:
    if (axis, plane) == (0, 2.16):
        shell.reveal(axis, hole, plane, 2.257, 'rk_wood', solid=False)
shell.reveal(0, (*DOOR, F, TOP), X1, 2.26, 'rk_wood', floor='rk_wood', solid=False)
shell.rect(2, F, (X1, DOOR[0]), (2.26, DOOR[1]), 1, 'rk_floor', 0.55, (170, 120), True)
shell.make('ar_rk_shell')

# The panes: the painted windows of the building, each triangle from both sides.
glass = Model(p)
for part in B.parts:
    for i, t in enumerate(part.t):
        if part.texture(i) != 'sw_cabwin01':
            continue
        v, uv = part.v[t], part.uv[t]
        n = np.cross(v[1] - v[0], v[2] - v[0])
        table = {tuple(q.round(4)): s for q, s in zip(v, uv)}
        look_up = lambda pts, table=table: np.array([table[tuple(q.round(4))] for q in pts])
        out = np.zeros(3)
        axis = int(np.argmax(np.abs(n)))
        out[axis] = np.sign(v[:, axis].mean())
        for way, light in ((1, (200, 130)), (-1, (215, 130))):
            glass.face(v, out * way, 'rk_win', look_up, light)
        glass.collide(v, both=True)
window_glass = glass.make('ar_rk_glass')
window_glass.flags = 0x200004

# ---------------------------------------------------------------------------------------------------- the shop
shop = Model(p)
stones = Model(p)


def table(m, low, high, top, knees=0.0):
    """A table of planks. low, high: its plan. top: the height of its surface over the floor. knees: how far the collision is set
    back from the low x side, for the person who stands there before sitting down."""
    (x0, y0), (x1, y1) = low, high
    wood(m, (x0, y0, F + top - 0.05), (x1, y1, F + top), light=(196, 146))
    for x in (x0 + 0.02, x1 - 0.08):
        for y in (y0 + 0.02, y1 - 0.08):
            wood(m, (x, y, F), (x + 0.06, y + 0.06, F + top - 0.05), light=(140, 108))
    wood(m, (x0 + 0.04, y0 + 0.04, F + top - 0.13), (x1 - 0.04, y1 - 0.04, F + top - 0.05), light=(130, 100))
    solid_box(m, (x0 + knees, y0, F), (x1, y1, F + top))


def tag(m, axis, value, centre, z, name, facing, width=0.20):
    paper(m, axis, value, centre, z, width, width / 3, facing, name)


# The long rack on the wall without a window. It is a model of its own.
rack = Model(p)
RX0, RX1, RY = -2.03, 1.45, Y0 + 0.34
for x in (RX0, -0.89, 0.28, RX1 - 0.05):
    wood(rack, (x, Y0, F), (x + 0.05, RY, F + 1.95))
LEVELS = (0.30, 0.78, 1.26, 1.72)
for z in LEVELS:
    wood(rack, (RX0, Y0, F + z - 0.035), (RX1, RY, F + z), light=(196, 146))
solid_box(rack, (RX0, Y0, F), (RX1, RY, F + 1.95))
kinds_of_level = (('red', 'grey', 'agate', 'red', 'wood'), ('agate', 'copper', 'agate', 'sulphur', 'copper'),
                  ('amethyst', 'quartz', 'amethyst', 'quartz', 'sulphur'), ('grey', 'quartz', 'agate', 'red', 'amethyst'))
rng = np.random.default_rng(3)
for level, (z, row) in enumerate(zip(LEVELS, kinds_of_level)):
    x = RX0 + 0.20
    k = 0
    while x < RX1 - 0.18:
        kind = row[int((x - RX0) / (RX1 - RX0) * len(row))]
        size = rng.uniform(0.17, 0.27) if level < 2 else rng.uniform(0.13, 0.20)
        if not any(abs(x - q) < 0.12 for q in (-0.865, 0.305)):
            y = Y0 + 0.19 + rng.uniform(-0.03, 0.03)
            if level == 2 and k % 3 != 1:
                crystals(stones, (x, y, F + z), size * 0.95, kind, seed=30 + k)
            elif level == 1 and k % 4 == 2:
                geode(stones, (x, y, F + z), size * 1.1, 'amethyst', seed=k)
            else:
                rock(stones, (x, y, F + z), size, kind, seed=level * 20 + k, flat=0.85)
        x += size + rng.uniform(0.05, 0.11)
        k += 1
for x, name in ((-1.45, 't2'), (-0.3, 't3'), (0.85, 't5')):
    tag(shop, 1, RY + 0.003, x, F + 0.735, name, 1, 0.26)
# The corner beside the rack: two pieces of petrified trunks.
log(stones, (1.82, -3.05, F), 0.23, 0.78, seed=1)
log(stones, (1.70, -2.63, F), 0.14, 0.34, seed=2)
solid_box(shop, (1.52, -3.39, F), (X1, -2.66, F + 0.8))
# The table below the back window: flat finds, lower than the sill.
table(shop, (X0, -2.20), (-1.66, -1.00), 0.68)
for i in range(4):
    for j in range(8):
        rock(stones, (X0 + 0.07 + 0.10 * i, -2.12 + 0.146 * j, F + 0.68), 0.062 + 0.018 * ((i + j) % 3),
             KINDS[(j // 2 + (i // 2) * 3) % 7], seed=i * 9 + j, flat=0.6)
# The island in the middle: geodes on one half, desert roses and agate on the other.
IX = -0.20
table(shop, (IX, -2.12), (IX + 1.0, -1.45), 0.82)
for low, high in (((0.0, -2.12), (1.0, -2.09)), ((0.0, -1.48), (1.0, -1.45)), ((0.0, -2.09), (0.03, -1.48)), ((0.97, -2.09), (1.0, -1.48))):
    wood(shop, (IX + low[0], low[1], F + 0.82), (IX + high[0], high[1], F + 0.855), light=(150, 112))
for k, (x, y, size, kind) in enumerate(((0.18, -1.94, .21, 'amethyst'), (0.40, -1.68, .25, 'quartz'), (0.20, -1.62, .15, 'amethyst'), (0.44, -1.96, .15, 'copper'))):
    geode(stones, (IX + x, y, F + 0.82), size, kind, seed=10 + k)
for k in range(9):
    rock(stones, (IX + 0.65 + 0.13 * (k % 3), -1.98 + 0.19 * (k // 3), F + 0.82), 0.10 + 0.02 * (k % 2), ('agate', 'red', 'agate')[k % 3], seed=50 + k)
paper(shop, 1, -1.447, IX + 0.30, F + 0.73, 0.26, 0.087, 1, 't1')
paper(shop, 1, -1.447, IX + 0.76, F + 0.73, 0.26, 0.087, 1, 't6')
# The low stand below the front window, with the best pieces for people who look in.
table(shop, (1.70, -2.66), (X1, -1.60), 0.70)
crystals(stones, (1.90, -2.40, F + 0.70), 0.19, 'amethyst', seed=2, count=7)
geode(stones, (1.89, -2.06, F + 0.70), 0.28, 'amethyst', seed=4)
crystals(stones, (1.92, -1.76, F + 0.70), 0.17, 'quartz', seed=5, count=6)
paper(shop, 0, 2.145, -1.82, 1.66, 0.28, 0.14, -1, 'open')
paper(shop, 0, 2.15, -1.82, 1.66, 0.28, 0.14, 1, 'open')

# The counter, with a glass tray on top for the small expensive things. The clerk is on the side of the back wall.
CX0, CX1, CY0, CY1 = -1.00, -0.56, -0.35, PY0
wood(shop, (CX0 + 0.04, CY0 + 0.03, F), (CX1 - 0.02, CY1, F + 0.96), light=(150, 112))
wood(shop, (CX0, CY0, F + 0.96), (CX1 + 0.02, CY1, F + 1.01), light=(200, 150))
for k in range(8):
    y = CY0 + 0.06 + k * (CY1 - CY0 - 0.12) / 8
    wood(shop, (CX1 - 0.02, y, F + 0.08), (CX1, y + (CY1 - CY0 - 0.12) / 8 - 0.02, F + 0.90), light=(182, 134))
solid_box(shop, (CX0, CY0, F), (CX1, CY1, F + 1.02))
box(shop, (-0.94, 0.55, F + 1.01), (-0.62, 1.30, F + 1.022), 'black')
for i in range(3):
    for j in range(6):
        crystals(stones, (-0.87 + 0.09 * i, 0.63 + 0.12 * j, F + 1.02), 0.045, ('amethyst', 'quartz', 'copper', 'sulphur')[(i + j) % 4], seed=i * 7 + j, count=3)
paper(shop, 0, CX1 + 0.003, 0.45, F + 0.62, 0.52, 0.26, 1, 'highway')
paper(shop, 0, CX1 + 0.003, 1.08, F + 0.70, 0.36, 0.135, 1, 'touch')
# His cash box: old wood, a lid with a little overhang, brass corners and the latch on his side.
shop.box((-0.93, -0.22, F + 1.01), (-0.63, 0.16, F + 1.11), 'cj_lightwood', 2.0, (170, 126), False)
box(shop, (-0.925, -0.215, F + 1.11), (-0.635, 0.155, F + 1.12), 'black')
shop.box((-0.945, -0.235, F + 1.12), (-0.615, 0.175, F + 1.165), 'cj_lightwood', 2.0, (205, 150), False)
for x in (-0.933, -0.637):
    for y in (-0.223, 0.151):
        box(shop, (x, y, F + 1.01), (x + 0.01, y + 0.012, F + 1.12), 'brass')
box(shop, (-0.957, -0.055, F + 1.08), (-0.945, -0.005, F + 1.15), 'brass')            # the latch
box(shop, (-0.80, -0.08, F + 1.165), (-0.76, 0.02, F + 1.185), 'iron')                # the handle on the lid
# Behind the counter: the shelf with the radio and the map of his finds.
wood(shop, (X0, 0.14, F + 1.34), (X0 + 0.24, 0.89, F + 1.37))
box(shop, (X0 + 0.02, 0.29, F + 1.37), (X0 + 0.19, 0.73, F + 1.62), 'brown')
box(shop, (X0 + 0.19, 0.32, F + 1.40), (X0 + 0.195, 0.52, F + 1.59), 'black', sides='+x')
box(shop, (X0 + 0.19, 0.56, F + 1.50), (X0 + 0.195, 0.70, F + 1.57), 'cream', (235, 220), sides='+x')
for y in (0.59, 0.67):
    box(shop, (X0 + 0.19, y, F + 1.42), (X0 + 0.215, y + 0.035, F + 1.455), 'alu')
box(shop, (X0 + 0.06, 0.70, F + 1.62), (X0 + 0.068, 0.708, F + 1.95), 'alu')
paper(shop, 0, X0 + 0.012, -0.48, F + 1.62, 0.74, 0.81, 1, 'map')
rock(stones, (X0 + 0.12, 0.215, F + 1.37), 0.09, 'copper', seed=8)

# The grinding bench by the front window side. He stands before it and looks at the wall.
BX0, BY0, BY1 = 1.56, 0.42, 1.40
table(shop, (BX0, BY0), (X1, BY1), 0.84)
box(shop, (1.84, 0.56, F + 0.84), (2.02, 0.70, F + 0.93), 'iron')                  # the foot of the motor
ring = lambda k, y: np.array((1.93 + 0.09 * math.cos(2 * math.pi * k / 10), y, F + 1.00 + 0.09 * math.sin(2 * math.pi * k / 10)))
for k in range(10):
    q = [ring(k, 0.54), ring(k + 1, 0.54), ring(k + 1, 0.72), ring(k, 0.72)]
    shop.face(q, sum(q) / 4 - (1.93, 0.63, F + 1.00), 'rk_pal', swatch('green'), (150 + 9 * k, 108 + 6 * k))
for y, facing in ((0.54, -1), (0.72, 1)):
    shop.face([ring(k, y) for k in range(10)], (0, facing, 0), 'rk_pal', swatch('green'), (170, 126))
box(shop, (1.865, 0.72, F + 0.99), (1.885, 0.80, F + 1.01), 'alu')                  # the shaft to the wheel
box(shop, (1.75, 0.74, F + 0.84), (1.99, 0.86, F + 0.90), 'iron')                  # the trough under the wheel
box(shop, (1.62, 1.02, F + 0.84), (1.95, 1.34, F + 0.90), 'alu')                   # a pan of water with rough stones
box(shop, (1.64, 1.04, F + 0.90), (1.93, 1.32, F + 0.902), 'water', sides='+z')
for k in range(5):
    rock(stones, (1.70 + 0.05 * k, 1.08 + 0.05 * ((k * 2) % 5), F + 0.88), 0.07, ('agate', 'grey', 'red')[k % 3], seed=70 + k)
box(shop, (1.62, 0.46, F + 0.84), (1.74, 0.58, F + 0.852), 'rag')
for y, long in ((0.55, 0.30), (0.82, 0.34), (1.09, 0.26)):                          # rock hammers on their nails
    box(shop, (X1 - 0.03, y - 0.016, F + 1.45), (X1 - 0.005, y + 0.016, F + 1.45 + long), 'brown')
    box(shop, (X1 - 0.045, y - 0.040, F + 1.45 + long), (X1 - 0.005, y + 0.065, F + 1.50 + long), 'iron')
    tip = np.array((X1 - 0.025, y - 0.13, F + 1.455 + long))
    base = [np.array((X1 - 0.045 + a, y - 0.040, F + 1.45 + long + b)) for a, b in ((0, 0), (0.04, 0), (0.04, 0.05), (0, 0.05))]
    for k in range(4):
        tri = [base[k], base[(k + 1) % 4], tip]
        shop.face(tri, sum(tri) / 3 - (X1 - 0.025, y - 0.07, F + 1.475 + long), 'rk_pal', swatch('iron'), (190, 140))
wood(shop, (X1 - 0.02, 0.44, F + 1.80), (X1, 1.22, F + 1.90))
# A photo between the front window and the door.
paper(shop, 0, X1 - 0.012, -1.10, F + 1.55, 0.46, 0.395, -1, 'photo1')
# Lamps: enamel shades on cords.
for x, y in ((0.2, -1.75), (0.35, 0.3), (-1.55, 0.75), (0.35, 2.40)):
    box(shop, (x - 0.007, y - 0.007, F + 2.14), (x + 0.007, y + 0.007, C), 'black', sides='-x +x -y +y')
    ring = lambda k, r, z: (x + r * math.cos(2 * math.pi * k / 10), y + r * math.sin(2 * math.pi * k / 10), z)
    for k in range(10):
        q = [ring(k, 0.18, F + 2.05), ring(k + 1, 0.18, F + 2.05), ring(k + 1, 0.04, F + 2.16), ring(k, 0.04, F + 2.16)]
        out = np.array(q[0]) + q[1] - (2 * x, 2 * y, 2 * F + 4.0)
        shop.face(q, out, 'rk_pal', swatch('enamel'), (200, 150))
        shop.face(q, -out, 'rk_pal', swatch('glow'), (255, 245))
    shop.face([ring(k, 0.08, F + 2.08) for k in range(10)], (0, 0, -1), 'rk_pal', swatch('glow'), (255, 255))

# ---------------------------------------------------------------------------------------------------- the room behind
home = Model(p)
# The table below the front window, with a plate and a mug before the chair.
table(home, (1.52, 1.56), (X1, 2.24), 0.74, knees=0.24)
can(home, (1.72, 1.88, F + 0.74), 0.115, 0.012, 'white', 'white', 12)
can(home, (1.74, 2.12, F + 0.74), 0.038, 0.095, 'blue', 'brown')
handle(home, (1.74, 2.12, F + 0.74), 0.038, 0.095, 'blue', -1)
can(home, (1.96, 1.70, F + 0.74), 0.05, 0.13, 'red')
label(home, (1.96, 1.70, F + 0.74), 0.05, 0.13, 'BEANS')
# A washstand in the corner, past the cooking table.
table(home, (1.62, 2.90), (2.08, Y1), 0.80)
# The wash bowl stands on a narrow foot under its wide rim.
can(home, (1.85, 3.11, F + 0.80), 0.10, 0.05, 'white', 'white', 10)
can(home, (1.85, 3.11, F + 0.85), 0.16, 0.035, 'white', 'water', 10)
can(home, (1.98, 2.98, F + 0.80), 0.035, 0.12, 'enamel')
handle(home, (1.98, 2.98, F + 0.80), 0.035, 0.12, 'enamel', -1)
# His cooking: a ring on a low table below the side window, with a pot and a gas bottle.
table(home, (-0.08, 2.92), (0.58, Y1), 0.78)
box(home, (0.04, 3.00, F + 0.78), (0.34, 3.30, F + 0.84), 'iron')
# The pot with its lid, its knob and two ears.
can(home, (0.19, 3.15, F + 0.84), 0.11, 0.13, 'alu', 'iron', 10)
can(home, (0.19, 3.15, F + 0.97), 0.118, 0.015, 'alu', 'alu', 10)
can(home, (0.19, 3.15, F + 0.985), 0.022, 0.035, 'black', 'black', 6)
for x in (0.19 - 0.15, 0.19 + 0.105):
    box(home, (x, 3.11, F + 0.93), (x + 0.045, 3.19, F + 0.945), 'black')
can(home, (0.45, 3.10, F + 0.78), 0.05, 0.16, 'enamel')
label(home, (0.45, 3.10, F + 0.78), 0.05, 0.16, 'SALT')
# The gas bottle: a label, and a collar around its valve.
can(home, (0.25, 3.14, F), 0.14, 0.46, 'green', 'iron', 10)
label(home, (0.25, 3.14, F), 0.14, 0.46, 'GAS', 10)
can(home, (0.25, 3.14, F + 0.46), 0.09, 0.05, 'green', 'iron', 10)
can(home, (0.25, 3.14, F + 0.51), 0.025, 0.05, 'brass', 'brass', 6)
# A shelf with tins on the partition, over a rug.
wood(home, (0.62, PY1, F + 1.45), (1.50, PY1 + 0.20, F + 1.48))
for k, colour in enumerate(('red', 'green', 'cream', 'blue', 'red', 'enamel')):
    can(home, (0.70 + 0.14 * k, PY1 + 0.10, F + 1.48), 0.052, 0.13 + 0.03 * (k % 2), colour)
    label(home, (0.70 + 0.14 * k, PY1 + 0.10, F + 1.48), 0.052, 0.13 + 0.03 * (k % 2), LABELS[k % 3])
home.rect(2, F + 0.006, (-1.35, 1.72), (0.15, 2.30), 1, 'ah_bantisto', None, (160, 116), False, True)
paper(home, 0, X0 + 0.012, 2.90, F + 1.55, 0.50, 0.43, 1, 'photo2')
paper(home, 1, PY1 + 0.012, -0.80, F + 1.45, 0.26, 0.36, 1, 'calendar')
shop.make('ar_rk_shop')
rack.make('ar_rk_rack')
home.make('ar_rk_home')
stones.make('ar_rk_stones')

# The grinding wheel is a model of its own, because it turns.
AXIS = np.array((1.87, 0.80, F + 1.00))
wheel = Model(p)
ring = lambda k, r, y: np.array((r * math.cos(2 * math.pi * k / 14), y, r * math.sin(2 * math.pi * k / 14)))
for k in range(14):
    q = [ring(k, .13, -.03), ring(k + 1, .13, -.03), ring(k + 1, .13, .03), ring(k, .13, .03)]
    wheel.face(q, sum(q) / 4, 'rk_stones', lambda pts: stone_uv('grey', pts, (0, 0, 1)), (170, 126))
    for y in (-.03, .03):
        tri = [(0, y, 0), ring(k, .13, y), ring(k + 1, .13, y)]
        wheel.face(tri, (0, y, 0), 'rk_stones', lambda pts, k=k: stone_uv('grey' if k % 7 else 'quartz', pts, (0, 1, 0)), (200, 148))
wheel_thing = p.make([dff.merge(wheel.parts())], tuple(AXIS), col.Collision('new', 0), name='ar_rk_wheel')
moving.turn(p, wheel_thing, 'y', 700, hours=(11, 13, 16, 18))
music.machine(p, 'saw', tuple(AXIS), hours=(11, 13, 16, 18), volume=0.25, reach=14)

# ---------------------------------------------------------------------------------------------------- things of the game


def add(number, where, turn=0):
    thing = p.add(number, where)
    thing.rows = rows_turn(turn) @ B.rows
    return thing


ROCKING = (-1.63, 0.98)
add(2096, (*ROCKING, F), 33)                                   # his rocking chair, turned to the shop and the door
add(2310, (1.25, 1.90, F + 0.50), 180)                         # the chair at the table, facing the window
add(2147, (-1.60, PY1 + 0.45, F), 180)                        # fridge, in the corner by the partition
# The bed: the iron bed of the game, smaller and lower, so that its head and foot boards stay below the side window.
bed_parts, bed_archive = game_parts(1800)
v = np.vstack([q.v for q in bed_parts])
middle = (v.min(0) + v.max(0)) / 2
for q in bed_parts:
    w = (q.v - (middle[0], middle[1], v[:, 2].min())) * (0.74, 0.82, 0.82)
    q.v = w @ rows_turn(90)
    if q.normal is not None:
        q.normal = np.asarray(q.normal) @ rows_turn(90)
size = np.ptp(np.vstack([q.v for q in bed_parts]), axis=0)
bed_solid = Model(p)
BED = (X0 + 0.02 + size[0] / 2, Y1 - 0.008 - size[1] / 2)
solid_box(bed_solid, (-size[0] / 2, -size[1] / 2, 0), (size[0] / 2, size[1] / 2, 0.66))
for x0, x1 in ((-size[0] / 2, -size[0] / 2 + 0.08), (size[0] / 2 - 0.08, size[0] / 2)):    # the head and foot boards
    solid_box(bed_solid, (x0, -size[1] / 2, 0.66), (x1, size[1] / 2, 0.97))
bed = p.make(bed_parts, (*BED, F), bed_solid.solid, name='ar_rk_bed')
bed.archive = bed_archive
# His blanket and pillow on the mattress. The head is at the left end.
bedding = Model(p)
bx0, bx1 = BED[0] - size[0] / 2 + 0.06, BED[0] + size[0] / 2 - 0.06
by0, by1 = BED[1] - size[1] / 2 - 0.006, BED[1] + size[1] / 2 + 0.006
bedding.box((bx0 + 0.52, by0, F + 0.54), (bx1, by1, F + 0.66), 'cj_tartan', 1.4, (180, 132), False)
bedding.box((bx0 + 0.44, by0 - 0.004, F + 0.56), (bx0 + 0.58, by1 + 0.004, F + 0.675), 'cj_pillowcase', 1.0, (205, 150), False)
bedding.box((bx0 + 0.04, by0 + 0.12, F + 0.62), (bx0 + 0.38, by1 - 0.12, F + 0.73), 'cj_pillowcase', 1.0, (215, 156), False)
bedding.make('ar_rk_bedding')

# ---------------------------------------------------------------------------------------------------- outside
yard = Model(p)
# The sign stands on the front slope of the roof, so that drivers read it from the road.
for y in (-1.35, 1.35):
    wood(yard, (1.93, y - 0.05, 3.20), (2.01, y + 0.05, 4.10), light=(150, 80))
wood(yard, (1.99, -1.66, 3.50), (2.05, 1.66, 4.22), light=(150, 80))
paper(yard, 0, 2.056, 0.0, 3.86, 3.26, 0.70, 1, 'board', (215, 110))
# Rough stones for sale along the front wall, below the window.
rock(yard, (2.66, -2.95, 0.36), 0.62, 'red', seed=1)
rock(yard, (2.62, -2.30, 0.37), 0.42, 'agate', seed=5)
rock(yard, (3.00, -2.66, 0.38), 0.30, 'grey', seed=6)
rock(yard, (2.55, 2.90, 0.40), 0.55, 'grey', seed=9)
log(yard, (2.62, 2.30, 0.30), 0.24, 0.62, seed=3)
for low, high in (((2.3, -3.3), (3.2, -2.05)), ((2.3, 2.05), (2.95, 3.2))):
    solid_box(yard, (*low, 0.2), (*high, 0.85))
outside = yard.make('ar_rk_yard')
outside.outside = True

# ---------------------------------------------------------------------------------------------------- the building
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_cabwin01', 'sw_barndoor2')]) for q in B.parts]
solid = B.collision
for low, high in [((X0 - 0.012, Y0 - 0.012, F - 0.035), (X1 + 0.012, Y1 + 0.012, C + 0.02)),
                  ((X1 - 0.02, DOOR[0] - 0.08, F + 0.005), (2.34, DOOR[1] + 0.05, TOP + 0.05))] + \
        [(((plane - 0.3, h[0], h[2]) if axis == 0 else (h[0], plane - 0.3, h[2])),
          ((plane + 0.3, h[1], h[3]) if axis == 0 else (h[1], plane + 0.3, h[3]))) for axis, plane, h in WINDOWS]:
    solid = cut.collision(solid, low, high)
# The model is on the map three times. This placement gets a copy with its own number, and the map puts the copy here.
ours = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(ours, 'ar_rk_shack')
p.context[p.context.index(B)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, ours.number, *B.position))
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[B.number][2:])
B = ours

# ---------------------------------------------------------------------------------------------------- doors and Open San Andreas
street = p.door('glass', (2.19, DOOR[1] + 0.03, F), 270, (-90, 90))

c = p.world(((X0 + X1) / 2, (Y0 + Y1) / 2, 0))[0]
p.ini = '''[Indoor.DesertRocks]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=0.00
Name=SVCUNT
Sky=12
Windows=1
''' % (c[0] - (X1 - X0) / 2, c[1] - (Y1 - Y0) / 2, B.position[2] + F - 0.2, c[0] + (X1 - X0) / 2, c[1] + (Y1 - Y0) / 2, B.position[2] + C + 0.2)

# ---------------------------------------------------------------------------------------------------- people and music
h = life.Home(p)
for name, x, y, z in (('street', 4.6, -0.2, 0.52), ('step', 2.9, -0.2, 0.60), ('in', 1.5, -0.2, F), ('middle', 0.15, -0.3, F), ('turn', 0.0, -1.05, F),
                      ('front', 1.3, -1.15, F), ('left', -0.9, -1.05, F), ('rack', -0.55, -2.62, F), ('nook end', -1.6, -0.75, F),
                      ('nook', -1.55, 0.30, F), ('doorway', 0.0, 1.0, F), ('behind', 0.0, 2.05, F), ('kitchen', 0.60, 2.30, F), ('seat', 1.45, 2.55, F),
                      ('bedside', -1.0, 2.0, F)):
    h.point(name, x, y, z)
h.link('street', 'step', 'in', 'middle', 'turn', 'left', 'nook end', 'nook')
h.link('in', 'front')
h.link('left', 'rack')
h.link('middle', 'doorway', 'behind', 'kitchen', 'seat')
h.link('behind', 'bedside')
h.spot('rocker', 'nook', ROCKING, (0.55, -0.84), 'sit', F, up=0.07)
h.spot('table', 'seat', (1.25, 1.90), (1, 0), 'eat', F, up=0.12)
h.spot('stove', 'kitchen', (0.25, 2.60), (0, 1), 'stand', F)
h.spot('bench', 'in', (1.22, 0.80), (1, 0), 'wash', F)
h.spot('window', 'front', (1.33, -2.05), (1, 0), 'look', F)
h.spot('bed', 'bedside', (BED[0], BED[1]), (0, -1), 'sleep_right', F, up=-0.08)
h.spot('customer', 'middle', (-0.16, 0.30), (-1, 0), 'talk', F)
h.spot('shelves', 'rack', (0.35, -2.62), (0, -1), 'look', F)
h.away(4.0, -13.0, 0.3)
h.away(7.0, -15.0, 0.6)
h.person(160, 'man', {6: 'stove', 7: 'table', 9: 'rocker', 11: 'bench', 13: 'table', 14: 'rocker', 16: 'bench', 18: 'window', 19: 'table', 21: 'bed'})
h.person(201, 'woman', {0: 'out', 10: 'shelves', 11: 'out', 14: 'customer', 15: 'out'})
music.add(p, 'radio', (X0 + 0.22, 0.51, F + 1.50), 'WCTR', hours=(7, 19), volume=0.35, reach=12)

# ---------------------------------------------------------------------------------------------------- what must work
p.street = p.world((6.5, -0.2, 0.75))[0]
p.opening((X1, DOOR[0], F), (2.30, DOOR[1], TOP), 0)
for axis, plane, (s0, s1, z0, z1) in WINDOWS:
    a, b = sorted((INNER_FACE[(axis, plane)], plane + (0.1 if plane > 0 else -0.1)))
    p.opening((a, s0, z0) if axis == 0 else (s0, a, z0), (b, s1, z1) if axis == 0 else (s1, b, z1), axis)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the door': spot(1.4, -0.3), 'at the rack': spot(-0.5, -2.65), 'before the front window': spot(1.3, -2.0),
           'at the counter': spot(-0.15, 0.4), 'behind the counter': spot(-1.45, -0.2), 'at the bench': spot(1.15, 0.9),
           'by the bed': spot(-0.75, 2.0), 'at the stove': spot(0.3, 2.55)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((1.5, -0.2), (0.2, -0.8), (1.2, -2.6), (-1.1, -2.6), (-1.5, -0.6), (-0.2, 0.9), (1.1, 0.4), (-0.8, 2.0), (0.6, 2.2), (1.2, -1.1))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None):
    # The pictures of the kit take textures of 128 pixels, and our signs are in one of 1024. Draw them as sharp as the game does.
    small = scene.txd.image
    scene.txd.image = lambda archive, texture, size=128: small(archive, texture, 1024 if texture == 'rk_signs' else size)
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else B.position[2] + cut_at)


VIEWS = dict(front=((10.5, -3.5, 2.6), (0, 0, 2.0), 55), back=((-8.0, 8.0, 3.2), (0, 0, 2.0), 55),
             indoor=((1.75, -0.2, F + 1.65), (-1.5, -1.9, F + 0.6), 95), counter=((1.7, -0.9, F + 1.7), (-1.6, 0.9, F + 0.7), 85),
             bench=((-0.5, -0.9, F + 1.7), (1.9, 0.9, F + 0.8), 80), window=((-0.9, -1.0, F + 1.7), (2.1, -2.3, F + 0.6), 85),
             rack=((0.3, -0.9, F + 1.6), (-0.4, -3.4, F + 0.8), 90), backtable=((0.9, -2.7, F + 1.7), (-2.1, -1.1, F + 0.7), 85),
             living=((0.0, 1.62, F + 1.75), (-1.2, 3.3, F + 0.5), 100), kitchen=((-0.75, 1.62, F + 1.8), (1.2, 2.9, F + 0.5), 95),
             table=((-0.1, 1.7, F + 1.6), (1.9, 2.2, F + 0.6), 75), top=((0.0, 0.0, 12.0), (0.0, 0.001, 0), 42, F + 1.9),
             side=((0.6, -6.5, F + 1.1), (0.6, 0.0, F + 0.9), 70, None), window_out=((5.5, -2.2, 2.3), (0, -1.8, 1.4), 60),
             chair_side=((0.55, 1.62, F + 1.15), (1.45, 2.35, F + 0.55), 85), rocker=((-0.3, -0.85, F + 1.75), (-1.65, 1.0, F + 0.5), 70))

if __name__ == '__main__':
    if 'views' in sys.argv:
        for name in sys.argv[2:] or VIEWS:
            shot(*VIEWS[name][:3], cut_at=VIEWS[name][3] if len(VIEWS[name]) > 3 else None).save(os.path.join(TMP, name + '.png'))
    elif 'progress' in sys.argv:
        shot((1.8, -0.55, F + 1.75), (-1.0, -0.9, F + 0.65), 100, (1600, 900)).save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
