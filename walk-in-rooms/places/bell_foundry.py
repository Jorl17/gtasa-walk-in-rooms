"""A foundry that casts bells for churches, ships and cows, in one of the concrete blocks of the industrial plant in Flint County.

The model cuntplant06 is on the map once. It is a solid block on a 2 m plinth. We cut a bay out of the plinth on the east side, where
the yard is free between the two chimneys, and hollow out a room of 9.2 x 10.8 m behind it. We leave the rest of the block solid.

All positions are in the frame of the building, which has the axes of the world: x east, y north. z is measured from the origin of the
model, and F is the floor."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import scene
import sets
from place import Place

p = Place('BellFoundry', 'cuntplant06', (-1056.0, -624.0), 101060)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'BellFoundry')

F = -9.21  # the floor, 8 cm over the yard
PLINTH = -7.21  # the top of the plinth
CEIL = F + 5.6
W, E, S, N = 1.35, 10.55, -8.9, 1.9  # the inner faces of our walls
SKIN, OUTER = 10.75, 14.11  # the face of the upper block and the face of the plinth, both towards the east
BAY = (-6.6, -0.2)  # the bay in the plinth, along y
DOOR = (-4.32, -2.48)
LOW = [(-6.25, -4.85), (-1.95, -0.55)]  # windows beside the door, along y
HIGH = [(-6.65, -5.35), (-4.05, -2.75), (-1.45, -0.15)]  # windows under the roof
FURNACE = (3.0, -6.9)
MOUTH_DEGREES = 40
PIT = (5.3, -4.85)
BIG = (3.0, 0.35)  # the big bell in its frame
rnd = random.Random(1992)


# ---------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_image(colour, size, seed, amount, blotch=0):
    rng = np.random.default_rng(seed)
    a = np.array(colour, float) + rng.normal(0, amount, (size, size, 1))
    if blotch:
        coarse = Image.fromarray(np.uint8(np.tile(rng.uniform(40, 215, (8, 8)), (3, 3)))).resize((size * 3, size * 3), Image.BICUBIC)
        a += (np.asarray(coarse, float)[size:2 * size, size:2 * size, None] - 128) / 128 * blotch  # tiled and cropped, so that the texture has no seam
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


p.texture('bf_brick', like=('contachou1_lae2', 'brick'))
p.texture('bf_oak', like=('ufo_bar', 'des_ghotwood1'))
p.texture('bf_hay', like=('cuntwf', 'hay'))
p.texture('bf_earth', noise_image((106, 88, 68), 128, 4, 9, 13), plain=True)
p.texture('bf_plain', noise_image((236, 234, 230), 64, 5, 6, 8), plain=True)

p.texture('bf_clay', noise_image((150, 98, 68), 64, 7, 8, 16), plain=True)
p.texture('bf_hair', noise_image((62, 44, 30), 64, 8, 20, 14), plain=True)

p.texture('bf_velvet', noise_image((104, 22, 30), 64, 10, 7, 10), plain=True)

# Bronze: a warm brown metal with two soft upright lights and a little green in the grain.
bronze = np.array(noise_image((150, 108, 56), 128, 6, 7, 20), float)
u = np.arange(128) / 128
shine = np.exp(-((u - 0.25) / 0.07) ** 2) + 0.55 * np.exp(-((u - 0.68) / 0.11) ** 2)
bronze += shine[None, :, None] * np.array((78, 62, 34))
bronze[[18, 19, 104, 105, 112], :] *= 0.68  # the turned lines
p.texture('bf_bronze', Image.fromarray(np.clip(bronze, 0, 255).astype(np.uint8)), plain=True)

# The fire: yellow in the middle, deep red at the edge and dark coals below, with no white.
yy, xx = np.mgrid[0:128, 0:128] / 127.0
d = np.clip(np.hypot((xx - 0.5) * 1.6, (yy - 0.72) * 1.25), 0, 1)
stops = np.array((0, 0.3, 0.6, 1.0))
colours = np.array(((255, 196, 84), (250, 140, 34), (196, 68, 16), (92, 24, 10)), float)
fire = np.stack([np.interp(d, stops, colours[:, k]) for k in range(3)], 2)
rng = np.random.default_rng(9)
fire *= 1 + (np.asarray(Image.fromarray(np.uint8(rng.uniform(0, 255, (12, 12)))).resize((128, 128), Image.BICUBIC), float)[..., None] - 128) / 620
for _ in range(70):
    cx, cy, r = rng.uniform(4, 124), rng.uniform(100, 126), rng.uniform(3, 8)
    hit = (xx * 127 - cx) ** 2 + ((yy * 127 - cy) * 1.6) ** 2 < r * r
    fire[hit] = fire[hit] * 0.32
p.texture('bf_fire', Image.fromarray(np.clip(fire, 0, 255).astype(np.uint8)), plain=True)

SHEET = {}
sheet = Image.new('RGB', (1024, 1024), (228, 218, 190))
draw = ImageDraw.Draw(sheet)


def cell(name, left, top, width, height, ground):
    SHEET[name] = (left, top, width, height)
    draw.rectangle((left, top, left + width - 1, top + height - 1), fill=ground)
    return left, top, width, height


def words(x, y, text, face, fill, width):
    assert draw.textlength(text, font=face) <= width * 0.93, (text, 'runs over its paper')
    draw.text((x, y), text, font=face, fill=fill, anchor='mm')


x, y, w, h = cell('sign', 0, 0, 1024, 208, (52, 36, 24))
draw.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=(206, 166, 92), width=5)
words(x + w / 2, y + 74, 'FLINT COUNTY BELL FOUNDRY', font(50, 'georgiab'), (236, 204, 128), w)
words(x + w / 2, y + 154, 'for church, ship and cow', font(48, 'georgiai'), (232, 220, 192), w)

x, y, w, h = cell('band', 0, 208, 1024, 64, (128, 92, 48))
draw.line((x, y + 4, x + w, y + 4), fill=(212, 172, 98), width=4)
draw.line((x, y + 59, x + w, y + 59), fill=(212, 172, 98), width=4)
for left, text in ((0, 'I CALL THE LIVING'), (512, 'DILLIMORE  1992')):
    words(left + 258, y + 34, text, font(42, 'georgiab'), (70, 44, 20), 512)
    words(left + 256, y + 32, text, font(42, 'georgiab'), (240, 208, 132), 512)

CHALK = (222, 226, 218)
x, y, w, h = cell('tones', 0, 272, 576, 416, (38, 52, 46))
for _ in range(1400):
    sx, sy = x + rnd.randrange(w - 30), y + rnd.randrange(h - 2)
    draw.line((sx, sy, sx + rnd.randint(4, 26), sy), fill=(48, 62, 56))
words(x + w / 2, y + 42, 'TONES', font(56, 'segoepr'), CHALK, w)
for k, (what, note) in enumerate((('Great bell, Dillimore', 'D'), ('School, Blueberry', 'A'), ('Ship "Marylou"', 'C high'),
                                  ('Cows, Mr. Dunn', 'F sharp-ish'), ('Door of the diner', 'E'))):
    top = y + 110 + 58 * k
    draw.text((x + 28, top), what, font=font(37, 'Inkfree'), fill=CHALK, anchor='lm')
    draw.text((x + w - 26, top), note, font=font(37, 'Inkfree'), fill=(240, 214, 120), anchor='rm')
    draw.line((x + 24, top + 27, x + w - 24, top + 27), fill=(96, 112, 104), width=2)

for k, (name, lines) in enumerate((('anger', ('rung', 'in anger')), ('frost', ('frost',)), ('goat', ('a goat',)),
                                   ('wedding', ('a long', 'wedding')))):
    x, y, w, h = cell(name, 576 + 224 * (k % 2), 272 + 104 * (k // 2), 224, 104, (236, 228, 200))
    for i, line in enumerate(lines):
        words(x + w / 2, y + h / 2 + 42 * (i - (len(lines) - 1) / 2), line, font(40, 'Inkfree'), (44, 36, 30), w)

x, y, w, h = cell('cracked', 576, 480, 448, 80, (232, 222, 194))
words(x + w / 2, y + 42, 'CRACKED. NOT FOR SALE.', font(28, 'courbd'), (120, 30, 20), w)

x, y, w, h = cell('story', 576, 560, 448, 320, (240, 232, 206))
for k, (line, face, ink) in enumerate((('Chapel of Palo Seco', font(36, 'georgiab'), (40, 32, 28)),
                                       ('1 bell, no clapper.', font(30, 'courbd'), (40, 32, 28)),
                                       ('PAID - June 1961', font(30, 'courbd'), (120, 30, 20)),
                                       ('Village flooded, 1963.', font(30, 'courbd'), (40, 32, 28)),
                                       ('Polish on Saturdays.', font(36, 'Inkfree'), (30, 50, 140)))):
    words(x + w / 2, y + 40 + 60 * k, line, face, ink, w)

x, y, w, h = cell('prices', 0, 688, 352, 336, (236, 228, 204))
words(x + w / 2, y + 40, 'BY THE BELL', font(38, 'georgiab'), (40, 32, 28), w)
draw.line((x + 24, y + 68, x + w - 24, y + 68), fill=(90, 70, 50), width=3)
for k, (what, cost) in enumerate((('Thimble', '$4'), ('Cow', '$18'), ('Door', '$35'), ('Ship', '$240'), ('School', '$900'),
                                  ('Church', 'ask'))):
    top = y + 100 + 42 * k
    draw.text((x + 34, top), what, font=font(30, 'georgia'), fill=(40, 32, 28), anchor='lm')
    draw.text((x + w - 34, top), cost, font=font(30, 'georgia'), fill=(40, 32, 28), anchor='rm')

for k, (name, text) in enumerate((('straw', 'STRAW'), ('hair', 'HORSE HAIR'))):
    x, y, w, h = cell(name, 352, 688 + 80 * k, 224, 80, (206, 186, 140))
    words(x + w / 2, y + 42, text, font(32, 'courbd'), (40, 30, 20), w)

x, y, w, h = cell('forks', 608, 896, 416, 48, (214, 196, 156))
for k, note in enumerate(('C', 'D', 'E', 'F', 'G', 'A', 'B')):
    words(x + w * (k + 0.5) / 7, y + 25, note, font(34, 'courbd'), (40, 30, 20), w / 7)

x, y, w, h = cell('ledger', 352, 896, 256, 128, (232, 226, 204))
draw.line((x + 128, y, x + 128, y + h), fill=(120, 100, 80), width=4)
for k in range(1, 7):
    draw.line((x + 8, y + 17 * k, x + w - 8, y + 17 * k), fill=(130, 150, 180), width=1)
    for left in (14, 140):
        sx = x + left
        for _ in range(rnd.randint(2, 4)):
            length = rnd.randint(12, 30)
            draw.line((sx, y + 17 * k - 5, sx + length, y + 17 * k - 5 + rnd.randint(-2, 2)), fill=(40, 40, 70), width=3)
            sx += length + 7
            if sx > x + left + 80:
                break
p.texture('bf_sheet', sheet)


def uv_of(name):
    x, y, w, h = SHEET[name]
    return ((x + 1.5) / 1024, (y + 1.5) / 1024, (x + w - 1.5) / 1024, (y + h - 1.5) / 1024)


# ---------------------------------------------------------------------------------------------- the block
def cut_block(low, high):
    p.change_building([cut.part(q, low, high) for q in p.building.parts], cut.collision(p.building.collision, low, high))


cut_block((W - 0.1, S - 0.1, F - 0.3), (SKIN - 0.01, N + 0.1, CEIL + 0.1))  # the room, with the roof and floor of the plinth
cut_block((SKIN - 0.01, BAY[0], F - 0.3), (OUTER + 0.1, BAY[1], PLINTH + 0.005))  # the bay in the plinth
for (a, b), z0, z1 in [(DOOR, PLINTH - 0.01, F + 2.07)] + [(q, F + 1.0, F + 2.5) for q in LOW] + [(q, F + 3.4, F + 4.8) for q in HIGH]:
    cut_block((SKIN - 0.05, a, z0), (SKIN + 0.05, b, z1))
p.texture('bf_block', like=(building.archive, 'block'))


# ---------------------------------------------------------------------------------------------- drawing helpers
def new_set(label, seed):
    """A set whose frame is the frame of the building."""
    return sets.Set(p, label, (0, 0, 0), -90, seed)


kit = new_set('foundry', 3)
m = kit.mesh
STEEL, WOOD = sets.STEEL, 'bf_oak'
WHITE = (255, 255, 255)
IRON, SOOT = (62, 60, 62), (42, 36, 34)


def box(low, high, texture=WOOD, colour=WHITE, solid=False, tile=1.0, **more):
    m.box(low, high, texture, colour, tile, solid, **more)


def shade(normal, colour):
    n = np.asarray(normal, float)
    lit = max(0.0, float(n @ (0.45, -0.35, 0.82)))
    return (0.66 + 0.4 * lit) * np.asarray(colour, float) / 255


def smooth(points, normals, uvs, texture, colour=WHITE, light=None):
    """A face whose corners have their own normals, so that a round thing has no flat sides."""
    q, n = np.asarray(points, float), np.asarray(normals, float)
    order = range(len(q))
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n.sum(0) < 0:
        order = order[::-1]
    start, material = len(m.v), m.material(texture)
    for i in order:
        m.v.append(q[i])
        m.uv.append(uvs[i])
        m.normal.append(n[i] / np.linalg.norm(n[i]))
        m.light.append(shade(m.normal[-1], colour) if light is None else light * np.asarray(colour, float) / 255)
    for k in range(1, len(q) - 1):
        m.t.append((start, start + k, start + k + 1))
        m.mat.append(material)


def turned(x, y, z, profile, texture, colour=WHITE, sides=12, inward=False, start=0.0, repeat=1.0):
    """A round body from a profile of (radius, height) from below to above. Use radius 0 to close an end."""
    slopes = []
    for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
        length = math.hypot(r1 - r0, h1 - h0)
        slopes.append(np.array((h1 - h0, r0 - r1)) / length)  # (outwards, up)
    total = profile[-1][1] - profile[0][1] or 1.0
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(profile, profile[1:])):
        normals = []
        for end, other in ((j, j - 1), (j, j + 1)):
            n = slopes[end]
            if 0 <= other < len(slopes) and slopes[end] @ slopes[other] > 0.55:  # a soft bend
                n = slopes[end] + slopes[other]
            normals.append(n / np.linalg.norm(n))
        for k in range(sides):
            a0, a1 = start + k * 2 * math.pi / sides, start + (k + 1) * 2 * math.pi / sides
            corners, ns, uvs = [], [], []
            for a, r, h, (out, up), v in ((a0, r0, h0, normals[0], h0), (a1, r0, h0, normals[0], h0),
                                          (a1, r1, h1, normals[1], h1), (a0, r1, h1, normals[1], h1)):
                if r <= 1e-6 and a == a0 and h == h1 and len(corners) == 3:
                    continue
                if r <= 1e-6 and a == a1 and h == h0 and len(corners) == 1:
                    continue
                corners.append((x + r * math.cos(a), y + r * math.sin(a), z + h))
                sign = -1 if inward else 1
                ns.append((sign * out * math.cos(a), sign * out * math.sin(a), sign * up))
                uvs.append(((a - start) / (2 * math.pi) * repeat, 1 - (v - profile[0][1]) / total))
            smooth(corners, ns, uvs, texture, colour)


def ring(x, y, z, r0, r1, texture, colour=WHITE, sides=12, start=0.0):
    """A flat ring, seen from above."""
    for k in range(sides):
        a0, a1 = start + k * 2 * math.pi / sides, start + (k + 1) * 2 * math.pi / sides
        pts = [(x + r * math.cos(a), y + r * math.sin(a), z) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]
        if r0 <= 1e-6:
            pts = [pts[0], pts[2], pts[3]]
        m.face(pts, (0, 0, 1), texture, colour, 0.6)


def bell(x, y, z, h, colour=WHITE, clapper=True, sides=12, band=False, loop=True):
    """A bell with its lip at z and h metres high: the outer side, the lip, the inner side and the clapper."""
    r = 0.46 * h
    outer = [(r, 0), (0.80 * r, 0.10 * h), (0.62 * r, 0.38 * h), (0.54 * r, 0.80 * h), (0.36 * r, 0.95 * h), (0, h)]
    if band:
        outer = [(r, 0), (0.93 * r, 0.035 * h), (0.80 * r, 0.11 * h), (0.68 * r, 0.25 * h), (0.61 * r, 0.42 * h), (0.57 * r, 0.62 * h),
                 (0.54 * r, 0.80 * h), (0.44 * r, 0.91 * h), (0.26 * r, 0.975 * h), (0, h)]
    turned(x, y, z, outer, 'bf_bronze', colour, sides, repeat=2.0)
    inner = [(0.87 * r, 0.0), (0.47 * r, 0.62 * h), (0, 0.86 * h)]
    turned(x, y, z, inner, 'bf_bronze', tuple(int(c * 0.45) for c in colour), sides, inward=True)
    ring(x, y, z + 0.001, 0.87 * r, r, 'bf_bronze', colour, sides)
    if clapper:
        m.rod((x, y, z + 0.8 * h), (x, y, z + 0.14 * h), 0.022 * h, STEEL, (90, 84, 78), sides=3, caps=False)
        b = 0.085 * h
        turned(x, y, z + 0.06 * h, [(0, 0), (b, b), (0, 2 * b)], STEEL, (100, 94, 88), sides=4)
    if loop:
        t = max(0.006, 0.035 * h)
        for dx0, z0, dx1, z1 in ((-0.1, 0.98, -0.1, 1.09), (-0.1, 1.09, 0.1, 1.09), (0.1, 1.09, 0.1, 0.98)):
            m.rod((x + dx0 * h, y, z + z0 * h), (x + dx1 * h, y, z + z1 * h), t, 'bf_bronze', colour, sides=4)


def panel(name, middle, facing, width, height, light=None, tilt=0.0):
    """A picture of the sheet, upright, seen from `facing` degrees (0 is +x, 90 is +y)."""
    a = math.radians(facing)
    out = np.array((math.cos(a), math.sin(a), 0.0))
    right, up = np.array((-out[1], out[0], 0.0)), np.array((0, 0, 1.0))
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    right, up = (right * c + up * s) * width / 2, (up * c - right * s) * height / 2
    mid = np.asarray(middle, float)
    u0, v0, u1, v1 = uv_of(name)
    m.face([mid - right - up, mid + right - up, mid + right + up, mid - right + up], out, 'bf_sheet',
           uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


# ---------------------------------------------------------------------------------------------- the shell of the room
def pieces(a, b, cuts, most):
    """The points that split a..b at `cuts` and into parts of at most `most` metres."""
    marks = sorted({a, b, *(c for c in cuts if a < c < b)})
    out = [a]
    for q, r in zip(marks, marks[1:]):
        n = max(1, math.ceil((r - q) / most - 1e-6))
        out += [q + (r - q) * (i + 1) / n for i in range(n)]
    return out


def wall(axis, at, span, facing, holes=(), texture='bf_brick', colour=(196, 180, 170), z0=F, z1=CEIL, solid=True, tile=1.7):
    """A face of a wall at `at` on the axis (0 is x), seen towards `facing`, with holes (from, to, z from, z to). We make it from small
    pieces, so that we can fade the light of the furnace over it."""
    side = 1 - axis
    normal = np.zeros(3)
    normal[axis] = facing
    along = pieces(*span, [h[i] for h in holes for i in (0, 1)], 1.3)
    up = pieces(z0, z1, [h[i] for h in holes for i in (2, 3)], 1.15)
    for a0, a1 in zip(along, along[1:]):
        for h0, h1 in zip(up, up[1:]):
            if any(h[0] <= (a0 + a1) / 2 <= h[1] and h[2] <= (h0 + h1) / 2 <= h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, side] = [a0, a1, a1, a0]
            c[:, 2] = [h0, h0, h1, h1]
            m.face(c, normal, texture, tuple(int(k * (1 - 0.34 * max(0, (h0 + h1) / 2 - F - 2.6) / 3)) for k in colour), tile)  # soot
            if solid:
                low, high = c.min(0), c.max(0)
                low[axis], high[axis] = sorted((at, at - facing * 0.05))
                m.solid(tuple(low), tuple(high))


east_holes = [(*DOOR, F, F + 2.07)] + [(*q, F + 1.0, F + 2.5) for q in LOW] + [(*q, F + 3.4, F + 4.8) for q in HIGH]
wall(0, E, (S, N), -1, east_holes)
wall(0, W, (S, N), 1)
wall(1, S, (W, E), 1)
wall(1, N, (W, E), -1)

# The floor of packed earth, darker where the metal is poured, with a way of bricks from the door.
for x0, x1 in zip(pieces(W, E, (), 1.0), pieces(W, E, (), 1.0)[1:]):
    for y0, y1 in zip(pieces(S, N, (-4.2, -2.6), 1.0), pieces(S, N, (-4.2, -2.6), 1.0)[1:]):
        way = x0 > 6.9 and y0 >= -4.21 and y1 <= -2.59
        m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'bf_brick' if way else 'bf_earth',
               (184, 166, 154) if way else (206, 198, 190), 1.3 if way else 2.0)
m.solid((W, S, F - 0.15), (SKIN, N, F))
# The ceiling of boards, with beams and two trusses.
for x0, x1 in zip(pieces(W, E, (), 2.4), pieces(W, E, (), 2.4)[1:]):
    for y0, y1 in zip(pieces(S, N, (), 2.2), pieces(S, N, (), 2.2)[1:]):
        m.face([(x0, y0, CEIL), (x1, y0, CEIL), (x1, y1, CEIL), (x0, y1, CEIL)], (0, 0, -1), WOOD, (150, 132, 116), 2.0, light=0.95)
for x in (2.6, 4.9, 7.2, 9.5):
    box((x - 0.08, S, CEIL - 0.16), (x + 0.08, N, CEIL), colour=(150, 120, 96), skip='Z')
for x in (4.9, 7.2):
    box((x - 0.07, S, CEIL - 1.0), (x + 0.07, N, CEIL - 0.86), colour=(166, 134, 106))
    box((x - 0.05, -3.55, CEIL - 0.86), (x + 0.05, -3.45, CEIL - 0.16), colour=(166, 134, 106))
    for y0, y1 in ((S + 0.15, -3.5), (N - 0.15, -3.5)):
        m.rod((x, y0, CEIL - 0.9), (x, y1 + (y0 - y1) * 0.12, CEIL - 0.2), 0.055, WOOD, (150, 122, 98), sides=4)
# Short posts in the walls under the trusses.
for x in (4.9, 7.2):
    for y0, y1 in ((S, S + 0.12), (N - 0.12, N)):
        box((x - 0.09, y0, F), (x + 0.09, y1, CEIL - 0.86), colour=(150, 120, 96), solid=True)

# ---------------------------------------------------------------------------------------------- windows and door
for (a, b), sill in [(q, 1.0) for q in LOW] + [(q, 3.4) for q in HIGH]:
    sets.window(p, (E, (a + b) / 2, F), 180, width=b - a, sill=sill, height=1.5 if sill < 2 else 1.4, wall=SKIN - E, panes=3,
                frame=(84, 66, 52), drapes=None)

# The inside of the doorway.
for y0, y1 in ((DOOR[0] - 0.09, DOOR[0]), (DOOR[1], DOOR[1] + 0.09)):
    box((E - 0.02, y0, F), (SKIN + 0.006, y1, F + 2.16), colour=(120, 92, 70), solid=True)
box((E - 0.02, DOOR[0], F + 2.07), (SKIN + 0.006, DOOR[1], F + 2.16), colour=(120, 92, 70), solid=True)
box((E, DOOR[0], F - 0.1), (SKIN, DOOR[1], F + 0.004), STEEL, (110, 104, 98))
p.door('dark', (10.65, DOOR[0] - 0.03, F), 90, (-95, 95))
p.door('dark', (10.65, DOOR[1] + 0.03, F), 270, (-95, 95))
p.opening((E, DOOR[0], F), (SKIN, DOOR[1], F + 2.07), axis=0)

# ---------------------------------------------------------------------------------------------- the furnace
fx, fy = FURNACE
R = 1.2
mouth = math.radians(MOUTH_DEGREES)
half = math.pi / 12
turn0 = mouth - half  # a flat side looks towards the mouth
turned(fx, fy, F, [(R + 0.1, 0), (R + 0.1, 0.24)], 'bf_brick', (170, 150, 140), 12, start=turn0, repeat=5)
ring(fx, fy, F + 0.24, R, R + 0.1, 'bf_brick', (150, 130, 120), 12, turn0)
turned(fx, fy, F, [(R, 0.24), (R, 1.75)], 'bf_brick', (214, 188, 170), 12, start=turn0, repeat=5)
turned(fx, fy, F, [(R, 1.75), (1.02, 2.2), (0.68, 2.55), (0.4, 2.72)], 'bf_brick', (188, 160, 146), 12, start=turn0, repeat=4)
turned(fx, fy, F, [(0.4, 2.72), (0.32, 5.6)], 'bf_brick', (168, 142, 130), 12, start=turn0, repeat=2)
for z, r in ((0.55, R), (1.55, R), (2.72, 0.4), (4.4, 0.355)):
    turned(fx, fy, F + z, [(r + 0.018, 0), (r + 0.018, 0.07)], STEEL, IRON, 12, start=turn0, repeat=6)
m.solid((fx - 1.0, fy - 1.0, F), (fx + 1.0, fy + 1.0, F + 2.6))
m.solid((fx - R - 0.05, fy - 0.55, F), (fx + R + 0.05, fy + 0.55, F + 1.8))
m.solid((fx - 0.55, fy - R - 0.05, F), (fx + 0.55, fy + R + 0.05, F + 1.8))

forward = np.array((math.cos(mouth), math.sin(mouth), 0.0))
side = np.array((-forward[1], forward[0], 0.0))
FLAT = R * math.cos(half)


def at_mouth(u, z, out):
    return np.array((fx, fy, F + z)) + forward * (FLAT + out) + side * u


def arch(width, base, top):
    """The outline of an arched opening, from the lower left."""
    w = width / 2
    return [(-w, base), (w, base)] + [(w * math.cos(a), top - w + w * math.sin(a)) for a in np.linspace(0, math.pi, 7)]


inner, outer = arch(0.66, 0.72, 1.45), arch(1.02, 0.72, 1.63)
glow = [at_mouth(u, z, 0.012) for u, z in inner]
m.face(glow, forward, 'bf_fire', uv=[(u / 0.66 + 0.5, (1.45 - z) / 0.73) for u, z in inner], light=1.38)
for k in range(1, len(inner)):
    j = (k + 1) % len(inner)
    if k == len(inner) - 1:
        j = 0
    a, b, c, d = inner[k], inner[j], outer[j], outer[k]
    tone = (176, 128, 104) if k % 2 else (150, 108, 90)
    m.face([at_mouth(*a, 0.09), at_mouth(*b, 0.09), at_mouth(*c, 0.09), at_mouth(*d, 0.09)], forward, 'bf_brick', tone, 0.8)
    n = np.array((c[0] - d[0], c[1] - d[1]))
    mid = (np.array(c) + d) / 2 - (0, 1.0)
    normal = side * mid[0] + np.array((0, 0, mid[1]))
    m.face([at_mouth(*d, 0.09), at_mouth(*c, 0.09), at_mouth(*c, -0.17), at_mouth(*d, -0.17)], normal, 'bf_brick', tone, 0.8)
    inside = -normal
    m.face([at_mouth(*a, 0.09), at_mouth(*b, 0.09), at_mouth(*b, 0.0), at_mouth(*a, 0.0)], inside, 'bf_brick', (255, 150, 80), 0.8,
           light=1.2)


def slab(u0, u1, z0, z1, out0, out1, texture, colour):
    """A block before the mouth of the furnace."""
    c = [at_mouth(u, z, o) for u in (u0, u1) for z in (z0, z1) for o in (out0, out1)]
    for quad, normal in (((0, 1, 3, 2), -side), ((4, 5, 7, 6), side), ((1, 5, 7, 3), forward), ((2, 3, 7, 6), (0, 0, 1)),
                         ((0, 1, 5, 4), (0, 0, -1))):
        m.face([c[i] for i in quad], normal, texture, colour, 0.8)


slab(-0.56, 0.56, 0.62, 0.72, -0.17, 0.2, STEEL, (90, 80, 74))  # the iron sill
slab(-0.07, 0.07, 0.52, 0.62, -0.02, 0.26, STEEL, (80, 70, 66))  # the spout of the tap


def trough(start, end, width=0.2):
    """An open gutter of brick for the metal, from one point of its bed to another, on two props."""
    a, b = np.asarray(start, float), np.asarray(end, float)
    along = (b - a) / np.linalg.norm(b - a)
    wide = np.cross((0, 0, 1), along)
    wide = wide / np.linalg.norm(wide)
    up = np.array((0, 0, 1.0))
    m.face([a - wide * width / 2, a + wide * width / 2, b + wide * width / 2, b - wide * width / 2], up, STEEL, SOOT, 0.5)
    low = [q - up * 0.08 for q in (a - wide * (width / 2 + 0.07), a + wide * (width / 2 + 0.07), b + wide * (width / 2 + 0.07), b - wide * (width / 2 + 0.07))]
    m.face(low, -up, 'bf_brick', (150, 124, 110), 0.8)
    for s in (-1, 1):
        i, o = wide * s * width / 2, wide * s * (width / 2 + 0.07)
        for q, normal, colour in (((a + i, b + i, b + i + up * 0.09, a + i + up * 0.09), -wide * s, (120, 70, 50)),
                                  ((a + i + up * 0.09, b + i + up * 0.09, b + o + up * 0.09, a + o + up * 0.09), up, (170, 124, 100)),
                                  ((a + o - up * 0.08, b + o - up * 0.08, b + o + up * 0.09, a + o + up * 0.09), wide * s, (196, 160, 140))):
            m.face(q, normal, 'bf_brick', colour, 0.8)
    for end, out in ((a, -along), (b, along)):  # the gutter is closed at both ends
        w = wide * (width / 2 + 0.07)
        m.face([end - w - up * 0.08, end + w - up * 0.08, end + w + up * 0.09, end - w + up * 0.09], out, 'bf_brick', (170, 130, 108), 0.8)
    for f in (0.3, 0.75):
        q = a + (b - a) * f
        box((q[0] - 0.08, q[1] - 0.08, F), (q[0] + 0.08, q[1] + 0.08, q[2] - 0.02), 'bf_brick', (190, 160, 144), True)


px, py = PIT
tap = at_mouth(0, 0.55, 0.22)
lip = np.array((px, py, F + 0.5)) + (tap - (px, py, 0)) * (1, 1, 0) / np.linalg.norm((tap - (px, py, 0))[:2]) * 0.82
trough(tap, lip)

# ---------------------------------------------------------------------------------------------- the casting pit
# A low ring wall with sand in it, and the mould of a bell that stands in the sand.
turned(px, py, F, [(1.1, 0), (1.1, 0.42)], 'bf_brick', (210, 184, 168), 14, repeat=5)
turned(px, py, F, [(0.9, 0.2), (0.9, 0.42)], 'bf_brick', (170, 140, 124), 14, inward=True, repeat=4)
ring(px, py, F + 0.42, 0.9, 1.1, 'bf_brick', (188, 160, 144), 14)
ring(px, py, F + 0.2, 0.45, 0.9, 'bf_earth', (255, 232, 190), 14)
turned(px, py, F + 0.2, [(0.55, 0), (0.45, 0.16), (0.36, 0.42), (0.32, 0.66), (0.2, 0.8), (0.09, 0.84)], 'bf_clay', (255, 244, 230), 12)
ring(px, py, F + 1.04, 0.05, 0.09, 'bf_plain', (120, 80, 60))
ring(px, py, F + 1.02, 0.0, 0.05, STEEL, SOOT)
for z, r in ((0.12, 0.475), (0.4, 0.37), (0.62, 0.33)):
    turned(px, py, F + 0.2 + z, [(r + 0.012, 0), (r + 0.004, 0.045)], STEEL, IRON, 12)
m.solid((px - 1.1, py - 0.6, F), (px + 1.1, py + 0.6, F + 0.42))
m.solid((px - 0.6, py - 1.1, F), (px + 0.6, py + 1.1, F + 0.42))
m.solid((px - 0.9, py - 0.9, F), (px + 0.9, py + 0.9, F + 0.42))
m.solid((px - 0.4, py - 0.4, F), (px + 0.4, py + 0.4, F + 1.05))
# A ladle with a long handle, laid over the ring wall.
turned(px + 0.72, py - 0.72, F + 0.42, [(0.09, 0), (0.14, 0.12)], STEEL, (84, 76, 72), 8)
turned(px + 0.72, py - 0.72, F + 0.42, [(0.085, 0.015), (0.13, 0.12)], STEEL, (50, 44, 42), 8, inward=True)
ring(px + 0.72, py - 0.72, F + 0.45, 0.0, 0.1, STEEL, (60, 50, 46), 8)
ring(px + 0.72, py - 0.72, F + 0.54, 0.13, 0.14, STEEL, (110, 100, 94), 8)
m.rod((px + 0.84, py - 0.72, F + 0.53), (px + 1.55, py - 0.95, F + 0.04), 0.018, STEEL, (90, 80, 74), sides=5)

# ---------------------------------------------------------------------------------------------- the big bell in its frame
bx, by = BIG
for s in (-1, 1):
    x = bx + s * 1.08
    box((x - 0.11, by - 0.11, F), (x + 0.11, by + 0.11, F + 2.82), colour=(176, 140, 108))
    box((x - 0.14, by - 0.7, F), (x + 0.14, by + 0.7, F + 0.14), colour=(166, 132, 102))
    for end in (-0.62, 0.62):
        m.rod((x, by + end, F + 0.14), (x, by + end * 0.12, F + 0.9), 0.06, WOOD, (150, 118, 92), sides=4)
    m.solid((x - 0.14, by - 0.7, F), (x + 0.14, by + 0.7, F + 2.82))
    m.rod((bx + s * 0.7, by, F + 2.56), (x, by, F + 2.1), 0.05, WOOD, (150, 118, 92), sides=4)
box((bx - 1.3, by - 0.13, F + 2.56), (bx + 1.3, by + 0.13, F + 2.84), colour=(150, 116, 90))  # the beam
BELL_Z, BELL_H = F + 0.62, 1.55
box((bx - 0.34, by - 0.11, BELL_Z + BELL_H - 0.02), (bx + 0.34, by + 0.11, BELL_Z + BELL_H + 0.2), colour=(120, 90, 70))  # the yoke
for x in (-0.24, 0.24):
    box((bx + x - 0.02, by - 0.14, BELL_Z + BELL_H - 0.06), (bx + x + 0.02, by + 0.14, F + 2.58), STEEL, IRON)
bell(bx, by, BELL_Z, BELL_H, sides=24, band=True, loop=False)
# The band of letters, a little outside the bell.
r = 0.46 * BELL_H
for z0, z1, r0, r1 in ((0.44 * BELL_H, 0.62 * BELL_H, 0.61 * r + 0.012, 0.57 * r + 0.012),):
    u0, v0, u1, v1 = uv_of('band')
    for k in range(24):
        a0, a1 = -math.pi + k * math.pi / 12, -math.pi + (k + 1) * math.pi / 12
        pts = [(bx + rr * math.cos(a), by + rr * math.sin(a), BELL_Z + zz) for a, rr, zz in
               ((a0, r0, z0), (a1, r0, z0), (a1, r1, z1), (a0, r1, z1))]
        ua, ub = u0 + (u1 - u0) * k / 24, u0 + (u1 - u0) * (k + 1) / 24
        smooth(pts, [(math.cos(a), math.sin(a), 0.1) for a in (a0, a1, a1, a0)], [(ua, v1), (ub, v1), (ub, v0), (ua, v0)],
               'bf_sheet', (255, 250, 240))
m.solid((bx - 0.72, by - 0.72, BELL_Z), (bx + 0.72, by + 0.72, BELL_Z + BELL_H))
# A bell rope to the side and a mallet against a post.
m.rod((bx + 1.0, by - 0.16, F + 2.6), (bx + 0.98, by - 0.2, F + 0.9), 0.016, 'bf_hay', (210, 180, 140), sides=5)
m.rod((bx - 1.32, by - 0.3, F + 0.14), (bx - 1.2, by - 0.12, F + 0.95), 0.022, WOOD, (210, 170, 130), sides=5)
box((bx - 1.42, by - 0.4, F + 0.14), (bx - 1.24, by - 0.22, F + 0.27), colour=(120, 90, 66))

# ---------------------------------------------------------------------------------------------- bells from a thimble to a man
# The small ones stand on a bench against the north wall, the large ones on planks on the floor.
BENCH = F + 0.86
box((8.02, 1.4, BENCH - 0.06), (10.45, 1.9, BENCH), colour=(196, 160, 124), solid=True)
for x in (8.08, 9.2, 10.33):
    box((x, 1.46, F), (x + 0.08, 1.84, BENCH - 0.06), colour=(150, 118, 92))
m.solid((8.02, 1.4, F), (10.45, 1.9, BENCH))
# We put the thimble on a small red pad, so that people find it.
box((10.2, 1.5, BENCH), (10.34, 1.64, BENCH + 0.012), 'bf_velvet', WHITE)
bell(10.27, 1.57, BENCH + 0.013, 0.045, clapper=False)
for x, h in ((10.04, 0.09), (9.78, 0.15), (9.45, 0.23), (9.02, 0.33), (8.46, 0.48)):
    bell(x, 1.62, BENCH, h)
for x, h, z in ((7.55, 0.7, 0.1), (6.55, 1.02, 0.1), (5.1, 1.75, 0.08)):
    y = min(1.55, N - 0.46 * h - 0.04)
    box((x - 0.4 * h - 0.05, y - 0.3 * h, F), (x + 0.4 * h + 0.05, y + 0.3 * h, F + z), colour=(150, 118, 92))
    bell(x, y, F + z, h)
    m.solid((x - 0.42 * h, y - 0.42 * h, F), (x + 0.42 * h, y + 0.42 * h, F + z + h))

# Cow bells on a rail over the bench: flat bells of sheet metal, each on its strap, open below
# with an inner side and a clapper.
box((8.1, 1.84, F + 1.78), (10.3, 1.9, F + 1.86), colour=(150, 118, 92))
for i, x in enumerate((8.3, 8.68, 9.04, 9.38, 9.7, 10.02)):
    s = 1.0 - 0.09 * i
    z = F + 1.78 - 0.09 - 0.17 * s
    box((x - 0.012, 1.81, z + 0.16 * s), (x + 0.012, 1.84, F + 1.8), 'bf_hair', (255, 225, 200))
    top, low = [(x + dx * s, 1.81 + dy * s, z + 0.17 * s) for dx, dy in ((-0.045, -0.04), (0.045, -0.04), (0.045, 0.02), (-0.045, 0.02))], \
               [(x + dx * s, 1.81 + dy * s, z) for dx, dy in ((-0.075, -0.06), (0.075, -0.06), (0.075, 0.025), (-0.075, 0.025))]
    colour = (255, 236, 196) if i % 2 else (206, 190, 170)
    for k, normal in enumerate(((0, -1, 0.2), (1, 0, 0.2), (0, 1, 0), (-1, 0, 0.2))):
        j = (k + 1) % 4
        m.face([low[k], low[j], top[j], top[k]], normal, 'bf_bronze', colour, 0.4)
    m.face(top, (0, 0, 1), 'bf_bronze', colour, 0.4)
    mid = np.array((x, 1.81 - 0.0175 * s, z))
    under = [mid + (np.array(q) - mid) * (0.86, 0.86, 1) for q in low]  # the inner corners at the lip
    roof = [mid + (np.array(q) - mid) * (0.82, 0.82, 0.94) for q in top]
    dim = tuple(int(c * 0.45) for c in colour)
    for k, inward in enumerate(((0, 1, -0.2), (-1, 0, -0.2), (0, -1, 0), (1, 0, -0.2))):
        j = (k + 1) % 4
        m.face([under[k], under[j], roof[j], roof[k]], inward, 'bf_bronze', dim, 0.4)
        m.face([low[k], low[j], under[j], under[k]], (0, 0, -1), 'bf_bronze', colour, 0.4)
    m.face(roof, (0, 0, -1), 'bf_bronze', dim, 0.4)
    m.rod((x, mid[1], z + 0.155 * s), (x, mid[1], z), 0.006 * s, STEEL, (90, 84, 78), sides=3, caps=False)
    turned(x, mid[1], z - 0.022 * s, [(0, 0), (0.017 * s, 0.017 * s), (0, 0.034 * s)], STEEL, (100, 94, 88), sides=4)
panel('prices', (7.55, N - 0.012, F + 1.92), 270, 0.56, 0.54)
box((7.25, N - 0.008, F + 1.63), (7.85, N, F + 2.21), colour=(120, 92, 70), skip='Y')
panel('prices', (7.55, N - 0.016, F + 1.92), 270, 0.54, 0.515)

# A ship bell on an iron bracket, with a short rope of white cord.
m.rod((6.35, N, F + 2.45), (6.35, N - 0.42, F + 2.45), 0.022, STEEL, IRON, sides=5)
m.rod((6.35, N, F + 2.18), (6.35, N - 0.3, F + 2.44), 0.016, STEEL, IRON, sides=5)
bell(6.35, N - 0.38, F + 2.06, 0.35, (255, 236, 190))
m.rod((6.35, N - 0.38, F + 2.09), (6.35, N - 0.38, F + 1.8), 0.012, 'bf_plain', (236, 228, 204), sides=5)

# ---------------------------------------------------------------------------------------------- the tuning table
# A bell upside down on a turning block, which the worker files until its note is right.
TX, TY = 7.9, -1.0
turned(TX, TY, F, [(0.38, 0), (0.38, 0.09)], STEEL, IRON, 10)
ring(TX, TY, F + 0.09, 0.0, 0.38, STEEL, (90, 86, 86), 10)
turned(TX, TY, F, [(0.17, 0.09), (0.15, 0.52)], WOOD, (176, 140, 110), 8)
turned(TX, TY, F, [(0.36, 0.52), (0.36, 0.62)], WOOD, (196, 158, 122), 10)
ring(TX, TY, F + 0.62, 0.0, 0.36, WOOD, (210, 170, 132), 10)
rr, hh = 0.29, 0.54
upside = [(0, 0), (0.36 * rr, 0.05 * hh), (0.54 * rr, 0.2 * hh), (0.62 * rr, 0.62 * hh), (0.8 * rr, 0.9 * hh), (rr, hh)]
turned(TX, TY, F + 0.62, upside, 'bf_bronze', WHITE, 12, repeat=2.0)
turned(TX, TY, F + 0.62, [(0, 0.14 * hh), (0.47 * rr, 0.38 * hh), (0.87 * rr, hh)], 'bf_bronze', (130, 120, 110), 12, inward=True)
ring(TX, TY, F + 0.62 + hh, 0.87 * rr, rr, 'bf_bronze', (255, 240, 205))
m.solid((TX - 0.36, TY - 0.36, F), (TX + 0.36, TY + 0.36, F + 1.17))
# Its small table with files, a fork and a rag.
box((8.5, -0.72, F + 0.66), (9.0, -0.32, F + 0.71), colour=(186, 150, 116))
for x in (8.53, 8.93):
    for y in (-0.69, -0.39):
        box((x, y, F), (x + 0.04, y + 0.04, F + 0.66), colour=(140, 110, 86))
m.solid((8.5, -0.72, F), (9.0, -0.32, F + 0.71))
for k, (dx, turn_) in enumerate(((0.1, 0.2), (0.21, -0.15), (0.33, 0.05))):
    box((8.5 + dx, -0.66, F + 0.71), (8.525 + dx, -0.5, F + 0.722), STEEL, (130, 132, 140))
    box((8.502 + dx, -0.5, F + 0.71), (8.523 + dx, -0.41, F + 0.736), colour=(150, 80, 50))
box((8.82, -0.55, F + 0.71), (8.95, -0.42, F + 0.73), 'bf_velvet', WHITE)

# ---------------------------------------------------------------------------------------------- the west wall: the sweeps
# Boards with the outline of a bell, which shape the clay as they turn. Each hangs on two pegs.
box((W, -4.95, F + 2.5), (W + 0.04, -1.55, F + 2.62), colour=(150, 118, 92), skip='x')
for i, (y, h) in enumerate(((-4.55, 1.15), (-3.55, 0.92), (-2.7, 0.72), (-2.0, 0.55))):
    z = F + 2.45 - h
    edge = [(0.46, 0), (0.37, 0.1), (0.29, 0.38), (0.25, 0.8), (0.17, 0.95), (0.08, 1.0)]
    for (r0, h0), (r1, h1) in zip(edge, edge[1:]):
        quad = [(W + 0.045, y - 0.22 * h, z + h0 * h), (W + 0.045, y - 0.22 * h + r0 * h, z + h0 * h),
                (W + 0.045, y - 0.22 * h + r1 * h, z + h1 * h), (W + 0.045, y - 0.22 * h, z + h1 * h)]
        m.face(quad, (1, 0, 0), sets.WOOD, (255, 232, 190), 0.8)
        m.face([quad[1], quad[2], (W, *quad[2][1:]), (W, *quad[1][1:])], (0, 1, 0.3), sets.WOOD, (170, 140, 110), 0.5)
    m.face([(W + 0.045, y - 0.22 * h, z), (W + 0.045, y - 0.22 * h, z + h), (W, y - 0.22 * h, z + h), (W, y - 0.22 * h, z)], (0, -1, 0),
           sets.WOOD, (190, 160, 124), 0.5)
    box((W + 0.046, y - 0.17 * h, z + 0.05 * h), (W + 0.05, y - 0.12 * h, z + 0.95 * h), STEEL, (100, 92, 88), skip='x')  # its iron-worn back
    m.rod((y * 0 + W, y - 0.1 * h, F + 2.56), (W + 0.1, y - 0.1 * h, F + 2.56), 0.018, STEEL, IRON, sides=5)
    m.rod((W + 0.07, y - 0.1 * h, F + 2.56), (W + 0.05, y - 0.1 * h, z + h - 0.02), 0.006, 'bf_hay', (210, 180, 140), sides=4, caps=False)

# The stand where a core is swept: a ring of brick, the clay, the iron spindle and the board on its arm.
CX, CY = 2.45, -3.4
turned(CX, CY, F, [(0.5, 0), (0.5, 0.42)], 'bf_brick', (206, 180, 164), 10, repeat=3)
ring(CX, CY, F + 0.42, 0.0, 0.5, 'bf_brick', (180, 154, 140), 10)
turned(CX, CY, F + 0.42, [(0.34, 0), (0.28, 0.1), (0.22, 0.3), (0.19, 0.58), (0.12, 0.68), (0.0, 0.72)], 'bf_clay', (255, 244, 230), 14)
m.rod((CX, CY, F + 1.1), (CX, CY, F + 1.55), 0.022, STEEL, IRON, sides=6)
box((CX - 0.025, CY - 0.5, F + 1.42), (CX + 0.025, CY, F + 1.47), colour=(150, 118, 92))
for (r0, h0), (r1, h1) in zip([(0.36, 0), (0.30, 0.1), (0.24, 0.3), (0.21, 0.58), (0.14, 0.7)], [(0.30, 0.1), (0.24, 0.3), (0.21, 0.58), (0.14, 0.7)]):
    for s in (-1, 1):
        m.face([(CX + s * 0.014, CY - r0, F + 0.42 + h0), (CX + s * 0.014, CY - 0.47, F + 0.42 + h0), (CX + s * 0.014, CY - 0.47, F + 0.42 + h1),
                (CX + s * 0.014, CY - r1, F + 0.42 + h1)], (s, 0, 0), WOOD, (255, 214, 164), 0.6)
    for normal, r in ((1, (r0, r1)), (-1, (0.47, 0.47))):  # the two edges of the board
        m.face([(CX - 0.014, CY - r[0], F + 0.42 + h0), (CX + 0.014, CY - r[0], F + 0.42 + h0), (CX + 0.014, CY - r[1], F + 0.42 + h1),
                (CX - 0.014, CY - r[1], F + 0.42 + h1)], (0, normal, 0), WOOD, (220, 180, 140), 0.6)
for r, h0, normal in ((0.36, 0.0, -1), (0.14, 0.7, 1)):  # and its ends
    m.face([(CX - 0.014, CY - r, F + 0.42 + h0), (CX + 0.014, CY - r, F + 0.42 + h0), (CX + 0.014, CY - 0.47, F + 0.42 + h0),
            (CX - 0.014, CY - 0.47, F + 0.42 + h0)], (0, 0, normal), WOOD, (220, 180, 140), 0.6)
box((CX - 0.02, CY - 0.5, F + 1.12), (CX + 0.02, CY - 0.45, F + 1.42), colour=(150, 118, 92))
m.solid((CX - 0.5, CY - 0.5, F), (CX + 0.5, CY + 0.5, F + 1.15))


def barrel(x, y, filling, label, facing):
    turned(x, y, F, [(0.24, 0), (0.3, 0.2), (0.31, 0.38), (0.3, 0.56), (0.25, 0.76)], WOOD, (196, 150, 112), 12, repeat=6)
    turned(x, y, F, [(0.22, 0.6), (0.238, 0.76)], WOOD, (100, 76, 58), 12, inward=True, repeat=4)
    ring(x, y, F + 0.76, 0.238, 0.25, WOOD, (210, 170, 130))
    for z, r in ((0.1, 0.275), (0.62, 0.295)):
        turned(x, y, F + z, [(r + 0.008, 0), (r + 0.006, 0.05)], STEEL, IRON, 12)
    a = math.radians(facing)
    if filling == 'straw':
        turned(x, y, F, [(0.232, 0.73), (0.15, 0.86), (0, 0.9)], 'bf_hay', (255, 250, 220), 12, repeat=2)
        for k in range(16):
            q = rnd.uniform(0, 2 * math.pi)
            r0 = rnd.uniform(0.05, 0.18)
            m.rod((x + r0 * math.cos(q), y + r0 * math.sin(q), F + 0.8), (x + (r0 + 0.14) * math.cos(q + 0.3), y + (r0 + 0.14) * math.sin(q + 0.3), F + rnd.uniform(0.86, 1.02)),
                  0.004, 'bf_hay', (255, 236, 170), sides=3, caps=False)
    else:
        turned(x, y, F, [(0.232, 0.72), (0.14, 0.81), (0, 0.83)], 'bf_hair', WHITE, 12)
        for k in range(26):
            q = rnd.uniform(0, 2 * math.pi)
            r0 = rnd.uniform(0.02, 0.2)
            start = np.array((x + r0 * math.cos(q), y + r0 * math.sin(q), F + 0.79))
            mid = start + (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0.05, 0.1))
            m.rod(start, mid, 0.0035, 'bf_hair', (180, 170, 160), sides=3, caps=False)
            m.rod(mid, mid + (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), -0.05), 0.0025, 'bf_hair', WHITE, sides=3, caps=False)
    panel(label, (x + 0.322 * math.cos(a), y + 0.322 * math.sin(a), F + 0.44), facing, 0.4, 0.143)
    m.solid((x - 0.29, y - 0.29, F), (x + 0.29, y + 0.29, F + 0.8))


barrel(1.72, -2.3, 'straw', 'straw', 0)
barrel(1.72, -1.62, 'hair', 'hair', 0)
# A trough of wet clay under the sweeps, with a spade in it.
box((W + 0.02, -4.95, F), (W + 0.55, -4.05, F + 0.06), colour=(150, 118, 92))
for low, high in (((W + 0.02, -4.95), (W + 0.07, -4.05)), ((W + 0.5, -4.95), (W + 0.55, -4.05)),
                  ((W + 0.07, -4.95), (W + 0.5, -4.9)), ((W + 0.07, -4.1), (W + 0.5, -4.05))):
    box((*low, F + 0.06), (*high, F + 0.34), colour=(166, 130, 102))
m.face([(W + 0.07, -4.9, F + 0.27), (W + 0.5, -4.9, F + 0.27), (W + 0.5, -4.1, F + 0.27), (W + 0.07, -4.1, F + 0.27)], (0, 0, 1),
       'bf_clay', (220, 210, 200), 0.5)
turned(W + 0.28, -4.6, F + 0.27, [(0.2, 0), (0.13, 0.1), (0, 0.14)], 'bf_clay', (255, 244, 230), 9)
m.rod((W + 0.3, -4.3, F + 0.24), (W + 0.05, -4.16, F + 1.1), 0.018, WOOD, (220, 180, 140), sides=5)
box((W + 0.24, -4.38, F + 0.2), (W + 0.38, -4.24, F + 0.34), STEEL, (110, 100, 96))
m.solid((W, -4.95, F), (W + 0.55, -4.05, F + 0.34))

# ---------------------------------------------------------------------------------------------- the west wall beside the frame
# Two finished bells wait on straw for the carter.
for x, y, h in ((1.75, -0.86, 0.62), (1.68, 1.56, 0.4)):
    box((x - 0.32, y - 0.32, F), (x + 0.32, y + 0.32, F + 0.1), colour=(170, 138, 108))
    turned(x, y, F + 0.1, [(0.3, 0), (0.2, 0.05), (0, 0.06)], 'bf_hay', (240, 220, 170), 10)
    bell(x, y, F + 0.16, h)
    m.solid((x - 0.32, y - 0.32, F), (x + 0.32, y + 0.32, F + 0.16 + h))

# ---------------------------------------------------------------------------------------------- the south wall: the cracked ones
SHELF = F + 0.95
for z in (F + 0.4, SHELF):
    box((5.15, S, z - 0.05), (8.3, S + 0.42, z), colour=(186, 148, 114))
for x in (5.19, 6.72, 8.22):
    box((x, S + 0.02, F), (x + 0.06, S + 0.08, SHELF - 0.05), colour=(140, 110, 86))
    box((x, S + 0.32, F), (x + 0.06, S + 0.38, SHELF - 0.05), colour=(140, 110, 86))
m.solid((5.15, S, F), (8.3, S + 0.42, SHELF))


def crack(x, y, z, h):
    """A crack from the lip upwards, on the side of the bell that faces the room."""
    r = 0.46 * h
    profile = [(r, 0), (0.80 * r, 0.10 * h), (0.62 * r, 0.38 * h), (0.54 * r, 0.80 * h)]
    a, wide = math.pi / 2 + rnd.uniform(-0.25, 0.25), 0.02 * h
    previous = None
    for i, (rr, hh) in enumerate(profile):
        a += rnd.uniform(-0.3, 0.3) if i else 0
        point = np.array((x + (rr + 0.004) * math.cos(a), y + (rr + 0.004) * math.sin(a), z + hh))
        if previous is not None:
            across = np.array((-math.sin(a), math.cos(a), 0)) * wide
            m.face([previous - across, previous + across, point + across * 0.4, point - across * 0.4], (math.cos(a), math.sin(a), 0.2),
                   STEEL, (16, 12, 10), 0.3)
        previous = point


for x, h, label in ((5.62, 0.46, 'anger'), (6.38, 0.34, 'frost'), (7.1, 0.4, 'goat'), (7.82, 0.3, 'wedding')):
    bell(x, S + 0.22, SHELF, h, (206, 214, 176), clapper=False)
    crack(x, S + 0.22, SHELF, h)
    panel(label, (x, S + 0.425, SHELF - 0.085), 90, 0.34, 0.158, tilt=rnd.uniform(-4, 4))
# Below, the pieces that broke off, to be melted again.
for x, h, a in ((5.5, 0.26, 0), (6.1, 0.2, 0), (7.6, 0.24, 0)):
    bell(x, S + 0.22, F + 0.4, h, (190, 200, 160), clapper=False, loop=False)
for x, y in ((6.6, -8.7), (6.82, -8.62), (7.0, -8.72)):
    turned(x, y, F + 0.4, [(0.09, 0), (0.05, 0.05), (0, 0.07)], 'bf_bronze', (190, 200, 160), 5, start=rnd.random())
panel('cracked', (6.45, S + 0.012, SHELF + 0.66), 90, 0.9, 0.16)

# ---------------------------------------------------------------------------------------------- the tuning bench
box((8.95, S, F + 0.82), (10.5, S + 0.55, F + 0.88), colour=(196, 158, 122))
for x in (9.0, 10.39):
    for y in (S + 0.04, S + 0.45):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.82), colour=(150, 118, 92))
m.solid((8.95, S, F), (10.5, S + 0.55, F + 0.88))
# The forks stand in a rack on the wall, the longest first from the left of someone who looks at them.
box((8.98, S, F + 1.05), (10.48, S + 0.05, F + 1.12), colour=(170, 134, 104))
for k in range(7):
    x = 10.37 - 0.214 * k
    length = 0.34 - 0.028 * k
    z = F + 1.12
    m.rod((x, S + 0.035, z), (x, S + 0.035, z + 0.09), 0.009, STEEL, (200, 204, 214), sides=4)
    box((x - 0.028, S + 0.026, z + 0.09), (x + 0.028, S + 0.044, z + 0.11), STEEL, (210, 214, 224))
    for dx in (-0.019, 0.019):
        box((x + dx - 0.009, S + 0.026, z + 0.11), (x + dx + 0.009, S + 0.044, z + 0.11 + length * 0.65), STEEL, (210, 214, 224), skip='z')
panel('forks', (9.728, S + 0.052, F + 1.085), 90, 1.49, 0.062)
box((8.99, S, F + 1.56), (10.47, S + 0.025, F + 2.66), colour=(150, 118, 92), skip='y')
panel('tones', (9.73, S + 0.028, F + 2.11), 90, 1.4, 1.01)
box((9.05, S + 0.02, F + 1.5), (10.4, S + 0.1, F + 1.56), colour=(150, 118, 92))
box((9.3, S + 0.05, F + 1.56), (9.39, S + 0.07, F + 1.578), 'bf_plain', (240, 240, 236))
# A stool, and one fork in use on the bench with its wooden box.
turned(9.6, -7.9, F + 0.44, [(0.17, 0), (0.17, 0.05)], WOOD, (196, 156, 120), 10)
ring(9.6, -7.9, F + 0.49, 0.0, 0.17, WOOD, (210, 172, 134), 10)
for k in range(3):
    a = k * 2.1 + 0.4
    m.rod((9.6 + 0.16 * math.cos(a), -7.9 + 0.16 * math.sin(a), F), (9.6 + 0.08 * math.cos(a), -7.9 + 0.08 * math.sin(a), F + 0.45), 0.022,
          WOOD, (150, 118, 92), sides=5)
m.solid((9.43, -8.07, F), (9.77, -7.73, F + 0.49))
box((9.15, -8.62, F + 0.88), (9.55, -8.48, F + 0.95), colour=(120, 80, 52))
bell(10.15, -8.6, F + 0.88, 0.17)

# ---------------------------------------------------------------------------------------------- the desk by the south window
box((9.85, -7.55, F + 0.71), (10.5, -6.55, F + 0.75), colour=(176, 128, 92))
for x in (9.89, 10.41):
    for y in (-7.51, -6.64):
        box((x, y, F), (x + 0.05, y + 0.05, F + 0.71), colour=(130, 96, 70))
box((9.9, -7.5, F + 0.6), (10.45, -6.6, F + 0.71), colour=(150, 110, 80), skip='zZ')
m.solid((9.85, -7.55, F), (10.5, -6.55, F + 0.75))
u0, v0, u1, v1 = uv_of('ledger')
m.face([(9.92, -6.85, F + 0.768), (9.92, -7.25, F + 0.768), (10.18, -7.25, F + 0.768), (10.18, -6.85, F + 0.768)], (0, 0, 1), 'bf_sheet',
       uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
box((9.915, -7.255, F + 0.75), (10.185, -6.845, F + 0.766), 'bf_plain', (110, 44, 40))
m.rod((10.02, -7.34, F + 0.757), (10.17, -7.31, F + 0.757), 0.006, STEEL, (40, 40, 60), sides=4)
bell(10.3, -6.75, F + 0.75, 0.13, (255, 240, 200))
turned(10.28, -7.38, F + 0.75, [(0.038, 0), (0.043, 0.095)], 'bf_plain', (60, 90, 140), 10)
turned(10.28, -7.38, F + 0.75, [(0.032, 0.02), (0.037, 0.095)], 'bf_plain', (200, 196, 190), 10, inward=True)
ring(10.28, -7.38, F + 0.83, 0.0, 0.036, 'bf_plain', (70, 40, 24), 10)
ring(10.28, -7.38, F + 0.845, 0.037, 0.043, 'bf_plain', (60, 90, 140), 10)

# ---------------------------------------------------------------------------------------------- the bell that nobody came for
SX, SY = 10.18, 0.15
turned(SX, SY, F, [(0.24, 0), (0.24, 0.04)], WOOD, (130, 90, 64), 10)
ring(SX, SY, F + 0.04, 0.0, 0.24, WOOD, (140, 100, 72), 10)
turned(SX, SY, F, [(0.06, 0.04), (0.05, 0.76)], WOOD, (130, 90, 64), 8)
turned(SX, SY, F, [(0.27, 0.76), (0.27, 0.8)], WOOD, (150, 104, 74), 12)
ring(SX, SY, F + 0.8, 0.0, 0.27, 'bf_velvet', WHITE, 12)
bell(SX, SY, F + 0.8, 0.34, (255, 244, 206), clapper=False)
turned(SX - 0.16, SY - 0.08, F + 0.8, [(0.05, 0), (0.05, 0.035)], STEEL, (220, 190, 110), 10)  # the tin of polish
ring(SX - 0.16, SY - 0.08, F + 0.835, 0.0, 0.05, STEEL, (240, 210, 130), 10)
box((SX - 0.19, SY + 0.04, F + 0.8), (SX - 0.07, SY + 0.17, F + 0.815), 'bf_plain', (224, 214, 180))  # the cloth
m.solid((SX - 0.27, SY - 0.27, F), (SX + 0.27, SY + 0.27, F + 1.15))
box((E - 0.012, -0.12, F + 1.19), (E, 0.42, F + 1.59), colour=(110, 82, 60), skip='X')
panel('story', (E - 0.016, 0.15, F + 1.39), 180, 0.5, 0.357)

# ---------------------------------------------------------------------------------------------- the bench of those who come to listen
LX, LY = 3.0, -1.65
box((LX - 0.75, LY - 0.2, F + 0.39), (LX + 0.75, LY + 0.2, F + 0.45), colour=(206, 160, 116))
for x in (LX - 0.68, LX + 0.62):
    box((x, LY - 0.18, F), (x + 0.06, LY + 0.18, F + 0.39), colour=(150, 112, 82))
    box((x, LY - 0.22, F + 0.45), (x + 0.06, LY - 0.17, F + 0.92), colour=(150, 112, 82))
box((LX - 0.75, LY - 0.225, F + 0.68), (LX + 0.75, LY - 0.19, F + 0.9), colour=(206, 160, 116))
m.solid((LX - 0.75, LY - 0.22, F), (LX + 0.75, LY + 0.2, F + 0.45))
m.solid((LX - 0.75, LY - 0.23, F + 0.45), (LX + 0.75, LY - 0.18, F + 0.9))

# ---------------------------------------------------------------------------------------------- moulding sand by the south wall
# The wooden frames of the moulds in a stack, a heap of sand with a shovel, and a barrow.
for k, (dx, dy) in enumerate(((0, 0), (0.05, 0.04), (-0.03, 0.02))):
    x, y, z = 4.55 + dx, -8.55 + dy, F + 0.14 * k
    for low, high in (((-0.3, -0.28), (0.3, -0.22)), ((-0.3, 0.22), (0.3, 0.28)), ((-0.3, -0.22), (-0.24, 0.22)), ((0.24, -0.22), (0.3, 0.22))):
        box((x + low[0], y + low[1], z), (x + high[0], y + high[1], z + 0.13), colour=(196, 160, 120))
m.face([(4.3, -8.75, F + 0.36), (4.78, -8.75, F + 0.36), (4.78, -8.32, F + 0.36), (4.3, -8.32, F + 0.36)], (0, 0, 1), 'bf_earth',
       (255, 232, 190), 1.0)
m.solid((4.22, -8.84, F), (4.88, -8.22, F + 0.42))
turned(8.0, -7.35, F, [(0.55, 0), (0.33, 0.16), (0.12, 0.3), (0, 0.33)], 'bf_earth', (255, 232, 190), 11, repeat=2)
m.rod((7.75, -7.5, F + 0.16), (7.2, -7.95, F + 0.86), 0.018, WOOD, (220, 180, 140), sides=5)
box((7.68, -7.6, F + 0.1), (7.88, -7.4, F + 0.19), STEEL, (110, 102, 100))
m.solid((7.6, -7.75, F), (8.4, -6.95, F + 0.25))

# ---------------------------------------------------------------------------------------------- lamps
for x, y, z in ((7.9, -1.6, 2.9), (7.6, -6.4, 3.0), (3.0, -2.2, 3.5)):
    m.rod((x, y, F + z + 0.15), (x, y, CEIL), 0.008, STEEL, (46, 44, 44), sides=4, caps=False)
    turned(x, y, F + z, [(0.26, 0), (0.07, 0.16)], STEEL, (70, 90, 76), 10)
    turned(x, y, F + z, [(0.255, 0.001), (0.068, 0.155)], 'bf_plain', (255, 226, 160), 10, inward=True)
    ring(x, y, F + z + 0.16, 0.0, 0.07, STEEL, (60, 70, 62), 10)
    m.face([(x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), F + z + 0.04) for a in np.arange(8) * math.pi / 4], (0, 0, -1), 'bf_plain',
           (255, 236, 176), 0.5, light=1.38)

# ---------------------------------------------------------------------------------------------- the light of the furnace
# We give every point of the room that faces the mouth a warm tone, weaker with distance, and make the rest of the room a little
# darker than a plain room so that people notice the warmth.
source = at_mouth(0, 1.0, 0.5)
points, normals = np.array(m.v), np.array(m.normal)
away = source - points
distance = np.linalg.norm(away, axis=1)
facing = np.clip((normals * away).sum(1) / np.maximum(distance, 1e-3) + 0.35, 0, 1)
warm = np.exp(-(distance / 3.4) ** 2) * facing
for i in range(len(m.v)):
    light = np.asarray(m.light[i], float)
    if light.max() < 1.15 and points[i][0] < SKIN - 0.1:  # not the fire and the lamps
        m.light[i] = light * (0.88 + np.array((1.05, 0.42, -0.2)) * warm[i])
m.make()

# ---------------------------------------------------------------------------------------------- outside
p.explain(', 33.09), ', 'we have taken the top of the plinth away over the entrance bay, so people look down into the bay, which its sides, '
                       'its back wall and its floor close')
out = new_set('yard', 5)
o = out.mesh
BLOCK = 'bf_block'
# The bay in the plinth: its two sides, the wall at its back under the face of the upper block, and its floor.
for y, facing_y in ((BAY[0], 1), (BAY[1], -1)):
    o.face([(SKIN, y, F - 0.1), (OUTER, y, F - 0.1), (OUTER, y, PLINTH), (SKIN, y, PLINTH)], (0, facing_y, 0), BLOCK, (170, 170, 170), 4.0)
    o.solid((SKIN, min(y, y - facing_y * 0.1), F - 0.1), (OUTER, max(y, y - facing_y * 0.1), PLINTH))
for a, b, z0, z1 in ((BAY[0], LOW[0][0], F - 0.1, PLINTH), (LOW[0][0], LOW[0][1], F - 0.1, F + 1.0), (LOW[0][1], DOOR[0], F - 0.1, PLINTH),
                     (DOOR[1], LOW[1][0], F - 0.1, PLINTH), (LOW[1][0], LOW[1][1], F - 0.1, F + 1.0), (LOW[1][1], BAY[1], F - 0.1, PLINTH)):
    o.face([(SKIN, a, z0), (SKIN, b, z0), (SKIN, b, z1), (SKIN, a, z1)], (1, 0, 0), BLOCK, (185, 185, 185), 4.0)
    o.solid((SKIN - 0.05, a, z0), (SKIN, b, z1))
o.face([(SKIN, BAY[0], F), (OUTER, BAY[0], F), (OUTER, BAY[1], F), (SKIN, BAY[1], F)], (0, 0, 1), 'bf_brick', (150, 140, 132), 1.6)
o.solid((SKIN, BAY[0], F - 0.15), (OUTER, BAY[1], F))
# Oak frames around the door and the windows, and the sign over the door.
for a, b, z0, z1 in [(*DOOR, F, F + 2.07)] + [(*q, F + 1.0, F + 2.5) for q in LOW] + [(*q, F + 3.4, F + 4.8) for q in HIGH]:
    for y0, y1, h0, h1 in ((a - 0.09, a, z0, z1 + 0.1), (b, b + 0.09, z0, z1 + 0.1), (a, b, z1, z1 + 0.1), (a - 0.12, b + 0.12, z0 - 0.08, z0)):
        if h1 > h0 + 0.01 and not (z0 == F and h1 <= F):
            o.box((SKIN - 0.004, y0, h0), (SKIN + 0.05, y1, h1), WOOD, (150, 118, 92), 1.0)
o.box((SKIN, -5.0, F + 2.58), (SKIN + 0.05, -1.8, F + 3.3), WOOD, (150, 118, 92), 1.0)
u0, v0, u1, v1 = uv_of('sign')
o.face([(SKIN + 0.056, -4.93, F + 2.63), (SKIN + 0.056, -1.87, F + 2.63), (SKIN + 0.056, -1.87, F + 3.25), (SKIN + 0.056, -4.93, F + 3.25)],
       (1, 0, 0), 'bf_sheet', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)
m = o  # the helpers draw into this model now
# Two old bells on the ledge of the plinth, green from the weather.
for x, y, h in ((13.2, 0.9, 0.8), (13.3, -7.25, 0.55)):
    bell(x, y, PLINTH + 0.1, h, (96, 136, 124))
    o.box((x - 0.3 * h - 0.05, y - 0.4 * h, PLINTH), (x + 0.3 * h + 0.05, y + 0.4 * h, PLINTH + 0.1), WOOD, (120, 96, 76), 1.0)
# A lamp on each side of the sign.
for y in (-5.4, -1.4):
    o.rod((SKIN, y, F + 3.0), (SKIN + 0.3, y, F + 3.0), 0.018, STEEL, IRON, sides=5)
    turned(SKIN + 0.3, y, F + 2.86, [(0.15, 0), (0.05, 0.12)], STEEL, (60, 78, 66), 8)
    turned(SKIN + 0.3, y, F + 2.86, [(0.146, 0.001), (0.048, 0.116)], 'bf_plain', (255, 224, 150), 8, inward=True)
thing = p.make([o.part()], (0, 0, 0), o.collision)
thing.outside = True
m = kit.mesh

# ---------------------------------------------------------------------------------------------- the people
STREET_Z = -9.29
h = life.Home(p)
for name, x, y, z in (('street', 21.6, -3.4, STREET_Z), ('bay', 12.2, -3.4, F), ('door', 9.5, -3.4, F), ('mid', 7.3, -3.0, F),
                      ('tune', 7.0, -0.2, F), ('north', 5.6, -1.0, F), ('bells', 4.5, -0.7, F), ('bench', 4.2, -1.0, F),
                      ('west', 3.9, -2.4, F), ('core', 3.4, -3.4, F), ('tap', 3.9, -4.6, F), ('south', 7.6, -5.6, F),
                      ('shelf', 6.8, -7.4, F), ('desk', 9.0, -6.3, F), ('forks', 8.8, -7.6, F)):
    h.point(name, x, y, z)
h.link('street', 'bay', 'door', 'mid', 'tune', 'north', 'bells', 'bench', 'west', 'core', 'tap')
h.link('door', 'desk', 'forks')
h.link('mid', 'south', 'shelf')
h.link('south', 'desk')
h.spot('file', 'tune', (7.9, -0.3), (0, -1), 'wash', F)
h.spot('furnace', 'tap', (3.7, -5.0), (-0.45, -0.9), 'look', F)
h.spot('core', 'core', (3.3, -3.4), (-1, 0), 'wash', F)
h.spot('ledger', 'desk', (9.35, -7.05), (1, 0), 'stand', F)
h.spot('forks', 'forks', (9.6, -7.9), (0, -1), 'sit', F, up=0.12)
h.spot('listen', 'bench', (3.0, LY), (0, 1), 'sit', F, up=0.08)
h.spot('pit', 'south', (6.8, -5.0), (-1, 0), 'stand', F)
h.spot('cracked', 'shelf', (6.6, -7.7), (0, -1), 'look', F)
h.spot('bells', 'bells', (4.7, -0.3), (0.3, 1), 'look', F)
h.spot('story', 'door', (9.45, 0.15), (1, 0), 'stand', F)
h.point('story', 9.4, -1.6, F)
h.link('door', 'story')
h.spots['story']['point'] = 'story'
h.away(21.8, -20.0, STREET_Z)
h.away(21.8, 9.0, STREET_Z)
# The founder, his man, and the priest who orders the bell for Dillimore and comes to listen to it.
h.person(160, 'man', {6: 'furnace', 9: 'forks', 11: 'pit', 13: 'ledger', 15: 'furnace', 17: 'cracked', 19: 'out'})
h.person(27, 'man', {7: 'core', 10: 'file', 12: 'out', 13: 'file', 16: 'core', 18: 'out'})
h.person(68, 'man', {10: 'bells', 11: 'listen', 14: 'out', 16: 'listen', 18: 'story', 19: 'out'})

centre = p.world(((W + E) / 2, (S + N) / 2, 0))[0]
half_size = np.array(((E - W) / 2, (N - S) / 2))
floor_z = p.world((0, 0, F))[0][2]
p.ini = '''[Indoor.BellFoundry]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=0.00
Sky=12
Windows=1
''' % (centre[0] - half_size[0], centre[1] - half_size[1], floor_z - 0.3, centre[0] + half_size[0], centre[1] + half_size[1], floor_z + CEIL - F + 0.1)

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((17.0, -3.4, STREET_Z + 1.0))[0]
spot = lambda x, y, z=F: p.world((x, y, z + 0.6))[0]
p.goals = {'inside the door': spot(9.5, -3.4), 'the pit': spot(6.9, -4.6), 'the furnace': spot(3.6, -5.1), 'the big bell': spot(4.6, -0.9),
           'the row of bells': spot(7.4, 0.3), 'the sweeps': spot(2.4, -2.5), 'the cracked shelf': spot(6.6, -7.8),
           'the tuning bench': spot(8.9, -8.0), 'the desk': spot(9.2, -6.9), 'the bell nobody came for': spot(9.4, 0.15),
           'the bench': spot(3.0, -0.9)}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((9.5, -3.4), (7.0, -3.0), (7.0, 0.0), (4.2, -1.0), (2.4, -1.0), (3.6, -4.4), (6.8, -6.6),
                                                     (9.0, -7.5), (9.3, -0.8), (4.2, -7.9))]

VIEWS = {
    'front': ((22.0, -5.6, F + 2.0), (10.7, -3.0, F + 2.4)),
    'yard': ((30.0, 14.0, F + 7.0), (10.7, -4.0, F + 2.5)),
    'door': ((15.0, -2.2, F + 1.65), (10.7, -3.8, F + 1.4)),
    'entry': ((10.1, -3.0, F + 1.75), (3.0, -4.2, F + 1.2)),
    'furnace': ((6.9, -2.6, F + 1.75), (3.0, -6.6, F + 1.1)),
    'big': ((6.0, -3.0, F + 1.7), (2.6, 0.4, F + 1.3)),
    'row': ((8.6, -3.6, F + 1.8), (7.2, 1.9, F + 0.9)),
    'small_bells': ((9.2, 0.1, F + 1.5), (9.4, 1.8, F + 1.1)),
    'tuning': ((6.2, -3.2, F + 1.7), (9.0, -0.2, F + 0.7)),
    'story': ((9.0, -0.6, F + 1.55), (10.4, 0.2, F + 1.15)),
    'cracked': ((6.7, -6.3, F + 1.6), (6.7, -8.8, F + 0.9)),
    'forks': ((8.9, -6.6, F + 1.75), (9.8, -8.9, F + 1.4)),
    'desk': ((8.4, -5.6, F + 1.7), (10.3, -7.2, F + 0.8)),
    'cowbells': ((9.25, 1.05, F + 1.12), (9.0, 1.8, F + 1.6)),
    'sweeps': ((5.2, -0.9, F + 1.7), (1.4, -3.6, F + 1.2)),
    'corner': ((3.6, -1.6, F + 1.65), (1.6, 1.3, F + 0.5)),
    'back': ((2.0, -1.4, F + 2.0), (10.5, -4.6, F + 1.8)),
    'roof': ((9.9, -1.0, F + 1.7), (2.5, -6.0, F + 4.4)),
}


def draw_views(names=None, size=(1600, 1000), tag=''):
    replaced = {t.name for t in p.context}
    near = [t for t in scene.around(*p.world((14, -3, 0))[0][:2], 90) if t.parts and t.name not in replaced]
    things = p.things() + near
    for name, (eye, target) in VIEWS.items():
        if names is None or name in names:
            scene.picture(things, p.world(eye)[0], p.world(target)[0], size, fov=80, swings=p,
                          textures={'bf_sheet': 1024, None: 512}).save(os.path.join(OUT, 'view_%s%s.png' % (name, tag)))


def plan():
    """The floor from above with the circles of the doors."""
    eye, target = p.world((7.6, -3.5, 24.0))[0], p.world((7.6, -3.5, F))[0]
    scene.picture(p.things(), eye, target, (1500, 1300), fov=25, cut=p.world((0, 0, F + 2.3))[0][2], up=(0, 1, 0), swings=p,
                  textures={'bf_sheet': 1024, None: 256}).save(os.path.join(OUT, 'plan.png'))


def seats():
    """Each seat from straight above: the stool of the tuning bench and the bench before the great bell."""
    for name, (x, y), up in (('stool', (9.6, -8.1), (0, -1, 0)), ('bench', (3.0, -0.8), (0, 1, 0))):
        scene.picture(p.things(), p.world((x, y, F + 9.0))[0], p.world((x, y, F))[0], (1000, 1000), fov=22,
                      cut=p.world((0, 0, F + 2.3))[0][2], up=up, swings=p,
                      textures={'bf_sheet': 1024, None: 256}).save(os.path.join(OUT, 'seat_%s.png' % name))


def progress():
    image = Image.new('RGB', (1600, 900))
    for i, name in enumerate(('front', 'entry', 'big', 'back')):
        image.paste(Image.open(os.path.join(OUT, 'view_%s.png' % name)).resize((800, 500)).crop((0, 25, 800, 475)),
                    (800 * (i % 2), 450 * (i // 2)))
    image.save(os.path.join(OUT, 'progress.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if '--fast' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        for problem in problems:
            print(problem)
        print('triangles', sum(len(q.t) for t in p.room for q in t.parts))
        p.save()
        print('every check passed' if not problems else '%d problems' % len(problems))
    if '--pictures' in sys.argv or '--fast' in sys.argv:
        names = [a for a in sys.argv[1:] if not a.startswith('-')] or None
        draw_views(names)
        if not names:
            plan()
            seats()
            progress()
