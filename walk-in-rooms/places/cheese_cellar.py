"""The Mabry dairy: a lonely plank barn on a hill in the west of Flint County, with a cheese cellar cut into the rock under it.

The barn (truth_barn05, once on the map) is only a roof and a ceiling on posts. Its walls in the game are loose breakable planks
(oldwoodpanel). We move those 19 planks deep under the hill and give the barn model solid plank walls in the same place, with a door
in the open gable end and real windows. Upstairs is the dairy; an open stair goes down to a vaulted cellar. The land under the barn
(cuntwland07b, once on the map) gets a copy with a hole for the stair. All positions are in the frame of the building."""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import assets
import col
import cut
import dff
import life
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('CheeseCellar', 'truth_barn05', (-1430, -966), 100740)
barn = p.building

# ---------------------------------------------------------------------------------------------- measures
F = 0.27                                         # floor of the dairy: the land under the barn rises to 0.21
TOP = 3.0                                        # the plank ceiling of the barn model
OX0, OX1, OY0, OY1 = -6.14, 7.89, -4.17, 2.14    # outer faces of the plank walls, where the loose planks stood
X0, X1, Y0, Y1 = -5.83, 3.70, -3.89, 1.87        # inner faces of the dairy
DOOR = (-2.35, -1.46, F + 2.07)                  # the front door: from y, to y, top
# name, axis of the wall's normal, inner face, direction into the room, middle, width, sill, height
WINDOWS = (('south by the milk cans', 1, Y0, 90, -4.0, 1.2, 0.95, 1.1), ('south by the press', 1, Y0, 90, 2.65, 0.9, 1.05, 1.0),
           ('gable', 0, X0, 0, -0.75, 0.9, 1.0, 1.05), ('behind the counter', 1, Y1, 270, -4.1, 1.1, 1.05, 1.0))

RISE, TREAD, STEPS = 3.3 / 19, 0.25, 18
STAIR_X, STAIR_Y = -0.9, (0.69, 1.86)            # the top of the stair, and its two sides
HOLE = (STAIR_X, 0.64, 3.63, 1.86)               # the opening in the floor
FC = F - 3.3                                     # floor of the cellar
CX0, CX1, CY0, CY1 = -0.9, 11.8, -2.15, 1.86     # inner faces of the cellar
SPRING, CROWN = FC + 1.85, FC + 2.58             # where the vault begins, and its highest point
TC = CROWN + 0.1                                 # top of the cellar for the checks, below the land

for name, archive in (('stonewall3_la', 'bevcunto2_lahills'), ('des_brick1', 'des_ntown'), ('man_cellarfloor128', 'hubint1_sfse'),
                      ('cj_bricks', 'cj_urb'), ('ws_terratiles', 'genintintfastb2'), ('marble1', 'cj_tables'), ('brickred', 'la_gene'),
                      ('cj_bulletbrass', 'ab_jetlite'), ('ws_stoneblock', 'des_trainstuff'), ('ws_whitewall2_bottom', 'des_nwtown')):
    p.texture(name, like=(archive, name))


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def text(d, xy, words, face, size, fill, width, anchor='mm'):
    f = font(face, size)
    assert d.textlength(words, font=f) <= width, (words, d.textlength(words, font=f), 'runs over', width)
    d.text(xy, words, font=f, fill=fill, anchor=anchor)


def rectangles(a0, a1, z0, z1, holes):
    """The parts of a wall from a0 to a1 and z0 to z1 around its holes: (from a, to a, from z, to z)."""
    edges = sorted({a0, a1, *(v for h in holes for v in h[:2] if a0 < v < a1)})
    for a, b in zip(edges, edges[1:]):
        heights = sorted({z0, z1, *(v for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6 for v in h[2:] if z0 < v < z1)})
        for c, d in zip(heights, heights[1:]):
            if not any(h[0] <= a + 1e-6 and h[1] >= b - 1e-6 and h[2] <= c + 1e-6 and h[3] >= d - 1e-6 for h in holes):
                yield a, b, c, d


def pieces(a, b, most):
    n = max(1, math.ceil((b - a) / most - 1e-6))
    edges = np.linspace(a, b, n + 1)
    return list(zip(edges, edges[1:]))


def upright(m, axis, at, a0, a1, z0, z1, side, texture, colour=(255, 255, 255), tile=1.0, holes=(), most=99.0, light=None):
    """An upright wall at the coordinate `at` of `axis`, seen from its side `side` (1 or -1)."""
    normal = [0, 0, 0]
    normal[axis] = side
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    for a, b, c, d in rectangles(a0, a1, z0, z1, holes):
        for s, t in pieces(a, b, most):
            for u, v in pieces(c, d, most):
                m.face([point(s, u), point(t, u), point(t, v), point(s, v)], normal, texture, colour, tile, light=light)


def flat(m, x0, y0, x1, y1, z, up, texture, colour=(255, 255, 255), tile=1.0, most=99.0, fit=False):
    for a, b in pieces(x0, x1, most):
        for c, d in pieces(y0, y1, most):
            m.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, up), texture, colour, tile, fit=fit)


def new_set(label):
    return sets.Set(p, label, (0, 0, 0), -90, 0)


# ---------------------------------------------------------------------------------------------- the outside: plank walls
def hole_of(axis, mid, width, sill, height):
    return (mid - width / 2, mid + width / 2, F + sill, F + sill + height)


def holes_in(axis, inner):
    out = [hole_of(a, mid, w, s, h) for _, a, at, _, mid, w, s, h in WINDOWS if a == axis and at == inner]
    if axis == 0 and inner == X0:
        out.append((DOOR[0], DOOR[1], F, DOOR[2]))
    return out


# The posts in the room are lit black on three sides and bright yellow-green on one. All sides get the same dim light.
for q in barn.parts:
    middle = q.v[q.t].mean(1)
    of_posts = np.ptp(q.v[q.t][:, :, 2], axis=1) > 2.5    # the faces of a post run from the floor to the ceiling
    faces = of_posts & (abs(middle[:, 1]) < 0.2) & (middle[:, 0] < X1)
    corners = np.unique(q.t[faces])
    for name, tone in (('day', (46, 42, 32)), ('night', (30, 28, 24))):
        colours = getattr(q, name)
        if colours is not None and len(corners):
            colours = colours.copy()
            colours[corners, :3] = tone
            setattr(q, name, colours)
wood = next(m for q in barn.parts for m in q.materials if m['texture'] == 'des_ghotwood1')
outer_v, outer_t, outer_uv, outer_n, outer_solid = [], [], [], [], col.Collision('new', 0)
rnd = random.Random(5)
for axis, at, side, span, holes in ((0, OX0, -1, (OY0, OY1), holes_in(0, X0)), (0, OX1, 1, (OY0, OY1), []),
                                    (1, OY0, -1, (OX0, OX1), holes_in(1, Y0)), (1, OY1, 1, (OX0, OX1), holes_in(1, Y1))):
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    normal = [0, 0, 0]
    normal[axis] = side
    # Planks of 0.42 m with their grain upright, as the loose planks had it.
    for a, b, c, d in rectangles(span[0], span[1], -0.3, TOP, holes):
        cuts = sorted({a, b, *(v for v in np.arange(span[0], span[1], 0.42) if a < v < b)})
        for s, t in zip(cuts, cuts[1:]):
            q = [point(s, c), point(t, c), point(t, d), point(s, d)]
            u = ((s - span[0]) / 0.42) % 1 * 0.5
            uv = [(u, -c / 3.0), (u + (t - s) / 0.84, -c / 3.0), (u + (t - s) / 0.84, -d / 3.0), (u, -d / 3.0)]
            if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) @ np.array(normal) < 0:
                q, uv = q[::-1], uv[::-1]
            k = len(outer_v)
            outer_v += q
            outer_uv += uv
            outer_n += [normal] * 4
            outer_t += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    for a, b, c, d in rectangles(span[0], span[1], -0.3, TOP, holes):
        low, high = sorted((at, at - side * 0.1))
        box = ((low, a, c), (high, b, d)) if axis == 0 else ((a, low, c), (b, high, d))
        outer_solid.boxes.append((*map(float, box[0]), *map(float, box[1]), 4, 0, 187, 0))

n = len(outer_v)
sample = barn.parts[0]
planks = dff.Part(np.array(outer_v, float), outer_t, np.zeros(len(outer_t), int), [wood], np.array(outer_uv), np.array(outer_n, float),
                  None if sample.day is None else np.tile((165, 160, 150, 255), (n, 1)).astype(np.uint8),
                  None if sample.night is None else np.tile((70, 72, 80, 255), (n, 1)).astype(np.uint8), flags=sample.flags)
solid = col.Collision(barn.collision.name, barn.collision.model)
solid.boxes = list(barn.collision.boxes) + outer_solid.boxes
solid.spheres = list(barn.collision.spheres)
if len(barn.collision.t):
    solid.add(barn.collision.v, barn.collision.t, barn.collision.mat, barn.collision.light)
p.change_building(barn.parts + [planks], solid)

# The loose planks go far under the hill. One leaf of the old gate stays, open beside the corner of the barn.
LOOSE = loose = [t for t in p.context if t.name == 'oldwoodpanel' and abs(barn.local(t.position)[0]) < 9 and abs(barn.local(t.position)[1] + 1) < 5]
assert len(loose) == 20, len(loose)
for t in loose:
    x, y, _ = barn.local(t.position)
    if not (x < -6.5 and y < -3):
        p.move('oldwoodpanel', (t.position[0], t.position[1]), (0, 0, -60))

# ---------------------------------------------------------------------------------------------- the dairy: walls and floor
shell = new_set('shell')
m = shell.mesh
CREAM = (232, 226, 208)
for axis, at, side, span, holes in ((0, X0, 1, (Y0, Y1), holes_in(0, X0)), (0, X1, -1, (Y0, Y1), []),
                                    (1, Y0, 1, (X0, X1), holes_in(1, Y0)), (1, Y1, -1, (X0, X1), holes_in(1, Y1))):
    upright(m, axis, at, span[0], span[1], F, F + 1.2, side, 'cj_bricks', (222, 218, 204), 1.6, holes)
    upright(m, axis, at, span[0], span[1], F + 1.2, TOP, side, 'ws_whitewall2_bottom', (255, 250, 232), 3.4, holes)
    upright(m, axis, at + side * 0.012, span[0], span[1], F + 1.19, F + 1.25, side, sets.WOOD, (128, 96, 64), 1.0, holes)
    for a, b, c, d in rectangles(span[0], span[1], F, TOP, holes):
        low, high = sorted((at, at - side * 0.12))
        m.solid(*(((low, a, c), (high, b, d)) if axis == 0 else ((a, low, c), (b, high, d))))
# The inner sides of the door opening and of the windows are in the sets; the door needs its jambs and a sill.
jamb = dict(texture=sets.WOOD, colour=(128, 96, 64))
for y, side in ((DOOR[0], 1), (DOOR[1], -1)):
    upright(m, 1, y, OX0, X0, F, DOOR[2], side, **jamb)
flat(m, OX0, DOOR[0], X0, DOOR[1], DOOR[2], -1, **jamb)
flat(m, OX0, DOOR[0], X0, DOOR[1], F, 1, 'ws_stoneblock', (190, 185, 172))
m.solid((OX0, DOOR[0], F - 0.2), (X0, DOOR[1], F))
# Casings around the door, outside and inside.
for x0, x1 in ((OX0 - 0.025, OX0), (X0, X0 + 0.02)):
    for y0, y1 in ((DOOR[0] - 0.09, DOOR[0]), (DOOR[1], DOOR[1] + 0.09)):
        m.box((x0, y0, F), (x1, y1, DOOR[2] + 0.09), sets.WOOD, (112, 80, 54))
    m.box((x0, DOOR[0], DOOR[2]), (x1, DOOR[1], DOOR[2] + 0.09), sets.WOOD, (112, 80, 54))
# The floor of red tiles around the opening of the stair.
hx0, hy0, hx1, hy1 = HOLE
for a, b, c, d in rectangles(X0, X1, Y0, Y1, [(hx0, hx1, hy0, hy1)]):
    flat(m, a, c, b, d, F, 1, 'ws_terratiles', (188, 160, 140), 1.6)
    m.solid((a, c, F - 0.1), (b, d, F))
# The edge of the floor in the opening.
upright(m, 0, hx0, hy0, hy1, F - 0.1, F, 1, sets.WOOD, (110, 80, 56))
upright(m, 0, hx1, hy0, hy1, F - 0.1, F, -1, sets.WOOD, (110, 80, 56))
upright(m, 1, hy0, hx0, hx1, F - 0.1, F, 1, sets.WOOD, (110, 80, 56))
# The plank ceiling is the one of the barn. Beams under it carry the lamps.
for x in (-4.3, -1.6, 1.1):
    m.box((x - 0.08, Y0, TOP - 0.17), (x + 0.08, Y1, TOP), sets.WOOD, (104, 76, 52), skip='yYZ')
# The rail around the opening.
rail = dict(texture=sets.WOOD, colour=(132, 96, 62))
for x in np.linspace(hx0 + 0.04, hx1 + 0.02, 6):
    m.box((x - 0.035, hy0 - 0.02, F), (x + 0.035, hy0 + 0.045, F + 1.0), **rail)
for y in (1.25, hy1 - 0.05):
    m.box((hx1 - 0.01, y - 0.035, F), (hx1 + 0.055, y + 0.035, F + 1.0), **rail)
for z in (F + 0.55, F + 0.98):
    m.box((hx0, hy0 - 0.015, z - 0.035), (hx1 + 0.05, hy0 + 0.04, z + 0.035), **rail)
    m.box((hx1, hy0 + 0.04, z - 0.035), (hx1 + 0.05, hy1, z + 0.035), **rail)
m.solid((hx0, hy0 - 0.01, F), (hx1 + 0.05, hy0 + 0.04, F + 1.02))
m.solid((hx1, hy0, F), (hx1 + 0.05, hy1, F + 1.02))
m.make()

for name, axis, inner, facing, mid, width, sill, height in WINDOWS:
    at = (inner, mid, F) if axis == 0 else (mid, inner, F)
    sets.window(p, at, facing, width=width, sill=sill, height=height, wall=0.27, panes=2, frame=(214, 208, 190), drapes=None)

# ---------------------------------------------------------------------------------------------- the dairy: the things
# Wheels of cheese: one sheet of pictures for every age, white to almost brown.
AGES = ((240, 234, 212), (236, 218, 160), (222, 190, 108), (196, 152, 78), (160, 112, 56), (112, 74, 40))


def shade(rgb, k):
    return tuple(max(0, min(255, int(v * k))) for v in rgb)


def wheel_sheet():
    """Cells of 128: row 0 and 1 the tops of the ages and the cut face, row 2 and 3 the sides."""
    sheet = Image.new('RGB', (512, 512), (128, 110, 70))
    random_ = random.Random(21)

    def mottle(d, box, base, age, count):
        for _ in range(count):
            x, y = random_.uniform(box[0], box[2]), random_.uniform(box[1], box[3])
            r = random_.uniform(1, 3 + age)
            d.ellipse((x - r, y - r, x + r, y + r), fill=shade(base, random_.uniform(0.86, 1.09)))

    for age, base in enumerate(AGES):
        top = Image.new('RGB', (128, 128), base)
        d = ImageDraw.Draw(top)
        mottle(d, (0, 0, 128, 128), base, age, 90 + 40 * age)
        d.ellipse((2, 2, 125, 125), outline=shade(base, 0.72), width=4)
        d.ellipse((12, 12, 115, 115), outline=shade(base, 0.9), width=2)
        ink = (56, 62, 112) if age < 4 else (38, 28, 40)
        d.ellipse((28, 28, 100, 100), outline=ink, width=3)
        text(d, (64, 55), 'MABRY', 'georgiab', 12, ink, 52)
        text(d, (64, 74), 'DAIRY', 'georgiab', 12, ink, 56)
        sheet.paste(top, ((age % 4) * 128, (age // 4) * 128))
        side = Image.new('RGB', (128, 128), base)
        d = ImageDraw.Draw(side)
        mottle(d, (0, 0, 128, 128), base, age, 80 + 30 * age)
        d.rectangle((0, 0, 128, 12), fill=shade(base, 0.82))
        d.rectangle((0, 116, 128, 128), fill=shade(base, 0.68))
        sheet.paste(side, ((age % 4) * 128, 256 + (age // 4) * 128))
    cut_face = Image.new('RGB', (128, 128), (240, 208, 116))
    d = ImageDraw.Draw(cut_face)
    for _ in range(26):
        x, y, r = random_.uniform(10, 118), random_.uniform(16, 112), random_.uniform(2, 6)
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(206, 168, 80))
    d.rectangle((0, 0, 127, 127), outline=(150, 104, 50), width=8)
    sheet.paste(cut_face, (384, 128))
    return sheet


p.texture('cc_wheels', wheel_sheet())


def cell(k, u, v):
    """A texture point of cc_wheels: cell k, and (u, v) from 0 to 1 in it, kept a little away from the edges."""
    return (((k % 4) + 0.02 + 0.96 * u) / 4, ((k // 4) + 0.02 + 0.96 * v) / 4)


def wheel(m, x, y, z, age, radius=0.19, height=0.115, turn=0.0, sides=12, under=False, flip=1):
    ring = [(math.cos(turn + 2 * math.pi * k / sides), math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides + 1)]
    for k in range(sides):
        (a, b), (c, d) = ring[k], ring[k + 1]
        u0, u1 = (k % 6) / 6, (k % 6 + 1) / 6
        m.face([(x + a * radius, y + b * radius, z), (x + c * radius, y + d * radius, z),
                (x + c * radius, y + d * radius, z + height), (x + a * radius, y + b * radius, z + height)],
               (a + c, b + d, 0), 'cc_wheels', uv=[cell(8 + age, u0, 1), cell(8 + age, u1, 1), cell(8 + age, u1, 0), cell(8 + age, u0, 0)])
    disc = [cell(age, 0.5 + 0.49 * flip * a, 0.5 - 0.49 * flip * b) for a, b in ring[:-1]]    # flip -1: the stamp reads from +y
    m.face([(x + a * radius, y + b * radius, z + height) for a, b in ring[:-1]], (0, 0, 1), 'cc_wheels', uv=disc)
    if under:
        m.face([(x + a * radius, y + b * radius, z) for a, b in ring[:-1]], (0, 0, -1), 'cc_wheels', uv=disc)


def half_wheel(m, x, y, z, age, radius=0.17, height=0.11, towards=-90):
    """Half a wheel with its cut face towards `towards` degrees."""
    angles = [math.radians(towards + 90 + 30 * k) for k in range(7)]
    ring = [(math.cos(a), math.sin(a)) for a in angles]
    for (a, b), (c, d) in zip(ring, ring[1:]):
        m.face([(x + a * radius, y + b * radius, z), (x + c * radius, y + d * radius, z), (x + c * radius, y + d * radius, z + height),
                (x + a * radius, y + b * radius, z + height)], (a + c, b + d, 0), 'cc_wheels',
               uv=[cell(8 + age, 0, 1), cell(8 + age, 0.3, 1), cell(8 + age, 0.3, 0), cell(8 + age, 0, 0)])
    m.face([(x + a * radius, y + b * radius, z + height) for a, b in ring], (0, 0, 1), 'cc_wheels',
           uv=[cell(age, 0.5 + 0.49 * a, 0.5 - 0.49 * b) for a, b in ring])
    (a, b), (c, d) = ring[0], ring[-1]
    out = (math.cos(math.radians(towards)), math.sin(math.radians(towards)), 0)
    m.face([(x + a * radius, y + b * radius, z), (x + c * radius, y + d * radius, z), (x + c * radius, y + d * radius, z + height),
            (x + a * radius, y + b * radius, z + height)], out, 'cc_wheels', uv=[cell(7, 1, 1), cell(7, 0, 1), cell(7, 0, 0), cell(7, 1, 0)])


def cyl(m, x, y, z0, z1, radius, texture=sets.STEEL, colour=(255, 255, 255), sides=10, end_radius=None, caps=True):
    m.rod((x, y, z0), (x, y, z1), radius, texture, colour, sides, caps, end_radius)


def milk_can(m, x, y, z=F, colour=(188, 192, 196)):
    cyl(m, x, y, z, z + 0.46, 0.17, colour=colour)
    cyl(m, x, y, z + 0.46, z + 0.58, 0.17, colour=colour, end_radius=0.09, caps=False)
    cyl(m, x, y, z + 0.58, z + 0.66, 0.09, colour=colour, caps=False)
    cyl(m, x, y, z + 0.66, z + 0.70, 0.11, colour=shade(colour, 0.8))
    for z_ in (z + 0.03, z + 0.43):
        cyl(m, x, y, z_, z_ + 0.03, 0.178, colour=shade(colour, 0.75), caps=False)
    for s in (-1, 1):
        m.rod((x + s * 0.17, y, z + 0.44), (x + s * 0.13, y, z + 0.58), 0.012, sets.STEEL, shade(colour, 0.7), 4)
    m.solid((x - 0.17, y - 0.17, z), (x + 0.17, y + 0.17, z + 0.7))


# Perforated tin of the moulds, and the white curd in them.
tin = Image.new('RGB', (128, 128), (182, 184, 180))
d = ImageDraw.Draw(tin)
for j in range(6):
    for i in range(8):
        x, y = 8 + 16 * i + 8 * (j % 2), 14 + 20 * j
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(92, 92, 88))
p.texture('cc_tin', tin, plain=True)

things = new_set('dairy')
m = things.mesh
# The kettle on its brick hearth, with the fire door towards the room.
KX, KY = -1.75, -3.05
m.box((KX - 0.75, Y0, F), (KX + 0.75, KY + 0.75, F + 0.5), 'brickred', (205, 180, 165), 1.2, skip='z', solid=True)
m.box((KX - 0.8, Y0, F + 0.5), (KX + 0.8, KY + 0.8, F + 0.56), 'ws_stoneblock', (150, 145, 135), skip='z')
m.box((KX - 0.2, KY + 0.75, F + 0.08), (KX + 0.2, KY + 0.772, F + 0.38), sets.STEEL, (52, 50, 50), skip='y')
m.box((KX - 0.14, KY + 0.772, F + 0.12), (KX + 0.14, KY + 0.776, F + 0.18), sets.WHITE, (255, 138, 40), skip='y', light=1.3)
m.rod((KX - 0.08, KY + 0.79, F + 0.3), (KX + 0.08, KY + 0.79, F + 0.3), 0.012, sets.STEEL, (160, 160, 165), 5)
COPPER = (228, 112, 46)
m.vessel((KX, KY, F + 0.56), 0.58, 0.46, 0.64, 0.45, COPPER, (246, 242, 228), sets.STEEL, sets.WHITE, sides=14)
for k in range(14):
    a, b = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
    m.rod((KX + 0.645 * math.cos(a), KY + 0.645 * math.sin(a), F + 1.14), (KX + 0.645 * math.cos(b), KY + 0.645 * math.sin(b), F + 1.14),
          0.022, sets.STEEL, (176, 98, 62), 5, caps=False)
m.solid((KX - 0.64, KY - 0.64, F + 0.5), (KX + 0.64, KY + 0.64, F + 1.15))
# The long curd paddle in the milk, and the hood over the fire with its pipe into the roof.
m.rod((KX + 0.1, KY + 0.1, F + 0.92), (KX + 0.55, KY + 0.62, F + 1.52), 0.022, sets.WOOD, (178, 140, 96), 6)
m.box((KX + 0.02, KY + 0.04, F + 0.9), (KX + 0.2, KY + 0.08, F + 1.04), sets.WOOD, (178, 140, 96))
m.rod((KX, KY - 0.1, F + 2.05), (KX, KY - 0.1, F + 2.35), 0.72, sets.STEEL, (112, 108, 102), 12, False, 0.16, True)
cyl(m, KX, KY - 0.1, F + 2.35, TOP, 0.16, colour=(100, 98, 94))

# The press: a bench with a mould, a long beam from the post, and the stone on its end.
PX, PY = 0.85, -3.45
m.box((PX - 0.55, PY - 0.34, F + 0.7), (PX + 0.55, PY + 0.34, F + 0.78), sets.WOOD, (150, 114, 78))
for x in (PX - 0.5, PX + 0.42):
    for y in (PY - 0.3, PY + 0.22):
        m.box((x, y, F), (x + 0.08, y + 0.08, F + 0.7), sets.WOOD, (110, 80, 54))
m.box((PX - 0.68, PY - 0.07, F), (PX - 0.54, PY + 0.07, F + 1.75), sets.WOOD, (100, 72, 48))
cyl(m, PX - 0.1, PY, F + 0.78, F + 1.02, 0.2, 'cc_tin', sides=12)
cyl(m, PX - 0.1, PY, F + 1.02, F + 1.08, 0.18, sets.WOOD, (170, 134, 94), sides=12)
cyl(m, PX - 0.1, PY, F + 1.08, F + 1.3, 0.05, sets.WOOD, (130, 96, 66), sides=8)
m.rod((PX - 0.62, PY, F + 1.33), (PX + 0.95, PY, F + 1.3), 0.06, sets.WOOD, (122, 90, 60), 6)
m.rod((PX + 0.88, PY, F + 1.3), (PX + 0.88, PY, F + 0.78), 0.012, sets.STEEL, (70, 68, 66), 4)
cyl(m, PX + 0.88, PY, F + 0.5, F + 0.78, 0.17, 'stonewall3_la', (210, 205, 195), sides=8, end_radius=0.11)
cyl(m, PX + 0.88, PY, F + 0.42, F + 0.5, 0.11, 'stonewall3_la', (200, 195, 185), sides=8, end_radius=0.17)
m.solid((PX - 0.7, PY - 0.35, F), (PX + 1.05, PY + 0.35, F + 1.35))

# The marble table with the young cheeses in their moulds, a cloth and a ladle.
TX, TY = 0.45, -1.35
m.box((TX - 0.85, TY - 0.43, F + 0.82), (TX + 0.85, TY + 0.43, F + 0.88), 'marble1', (250, 250, 246), 1.0)
for x in (TX - 0.78, TX + 0.72):
    for y in (TY - 0.36, TY + 0.3):
        m.box((x, y, F), (x + 0.06, y + 0.06, F + 0.82), sets.STEEL, (74, 76, 80))
m.box((TX - 0.72, TY - 0.33, F + 0.3), (TX + 0.72, TY + 0.33, F + 0.33), sets.WOOD, (140, 108, 76))
m.solid((TX - 0.85, TY - 0.43, F), (TX + 0.85, TY + 0.43, F + 1.04))
for i, (x, y) in enumerate(((-0.55, -0.16), (-0.18, -0.17), (-0.37, 0.18), (0.2, 0.12))):
    cyl(m, TX + x, TY + y, F + 0.88, F + 1.0, 0.14, 'cc_tin', sides=10, caps=False)
    m.vessel((TX + x, TY + y, F + 0.88), 0.12, 0.138, 0.138, 0.095 - 0.01 * (i % 2), (206, 208, 204), (248, 245, 232), 'cc_tin', sets.WHITE)
m.box((TX + 0.45, TY - 0.3, F + 0.88), (TX + 0.78, TY + 0.02, F + 0.895), sets.WHITE, (226, 222, 205))
wheel(m, TX + 0.55, TY + 0.2, F + 0.88, 0, 0.13, 0.08)
m.rod((TX + 0.42, TY - 0.18, F + 0.915), (TX + 0.75, TY - 0.3, F + 0.93), 0.012, sets.STEEL, (190, 192, 196), 5)
m.vessel((TX + 0.4, TY - 0.17, F + 0.895), 0.05, 0.03, 0.055, 0.025, (196, 198, 202), (245, 242, 230), sets.STEEL, sets.WHITE, 8)
for y, x in ((-0.2, -0.45), (0.05, 0.3)):
    m.vessel((TX + x, TY + y, F + 0.33), 0.2, 0.12, 0.15, 0.04, (176, 180, 184), (120, 124, 130), sets.STEEL, sets.WHITE)

# The empty moulds on shelves on the back wall.
for z in (F + 0.55, F + 1.05, F + 1.55):
    m.box((X1 - 0.3, -3.5, z - 0.03), (X1, -1.55, z), sets.WOOD, (146, 112, 78), skip='X')
for y in (-3.48, -2.52, -1.59):
    m.box((X1 - 0.3, y, F), (X1 - 0.27, y + 0.03, F + 1.55), sets.WOOD, (112, 82, 56))
for k, z in enumerate((F + 0.55, F + 1.05, F + 1.55)):
    y = -3.3
    for i in range(5 - (k == 2)):
        r, h = ((0.14, 0.14), (0.1, 0.16), (0.16, 0.11))[(i + k) % 3]
        m.rod((X1 - 0.15, y + r - 0.1, z), (X1 - 0.15, y + r - 0.1, z + h), min(r, 0.14), 'cc_tin' if (i + k) % 4 else sets.WOOD,
              (255, 255, 255) if (i + k) % 4 else (176, 140, 100), 10, False, None, True)
        y += 2 * min(r, 0.14) + 0.08
m.solid((X1 - 0.3, -3.5, F), (X1, -1.55, F + 1.7))

# The stone sink with its tap, for washing moulds.
SY = -0.35
m.box((X1 - 0.55, SY - 0.45, F), (X1, SY - 0.37, F + 0.74), 'brickred', (200, 178, 164))
m.box((X1 - 0.55, SY + 0.37, F), (X1, SY + 0.45, F + 0.74), 'brickred', (200, 178, 164))
m.box((X1 - 0.6, SY - 0.5, F + 0.74), (X1, SY + 0.5, F + 0.78), 'ws_stoneblock', (176, 172, 162))
for low, high in (((X1 - 0.6, SY - 0.5), (X1 - 0.52, SY + 0.5)), ((X1 - 0.09, SY - 0.5), (X1, SY + 0.5)),
                  ((X1 - 0.52, SY - 0.5), (X1 - 0.09, SY - 0.42)), ((X1 - 0.52, SY + 0.42), (X1 - 0.09, SY + 0.5))):
    m.box((*low, F + 0.78), (*high, F + 0.96), 'ws_stoneblock', (176, 172, 162), skip='z')
flat(m, X1 - 0.52, SY - 0.42, X1 - 0.09, SY + 0.42, F + 0.86, 1, sets.WHITE, (150, 176, 180))
m.box((X1 - 0.03, SY - 0.5, F + 0.96), (X1, SY + 0.5, F + 1.45), 'ws_stoneblock', (205, 200, 190), skip='X')
m.solid((X1 - 0.6, SY - 0.5, F), (X1, SY + 0.5, F + 0.96))

# Milk cans by the door and beside the sink.
for x, y in ((-5.55, -3.6), (-5.15, -3.62), (-5.55, -3.18)):
    milk_can(m, x, y)
for x, y in ((3.35, 0.42),):
    milk_can(m, x, y, colour=(170, 176, 180))
# A wooden butter churn and a sack of salt by the back wall.
cyl(m, 3.35, -1.15, F, F + 0.7, 0.19, sets.WOOD, (178, 138, 96), sides=10, end_radius=0.13)
for z in (F + 0.1, F + 0.55):
    cyl(m, 3.35, -1.15, z, z + 0.04, 0.19 - 0.06 * (z - F) / 0.7, sets.STEEL, (76, 74, 72), sides=10, caps=False)
m.rod((3.35, -1.15, F + 0.7), (3.35, -1.15, F + 1.15), 0.018, sets.WOOD, (190, 156, 112), 6)
m.solid((3.16, -1.34, F), (3.54, -0.96, F + 0.75))
for sx, sy, high in ((2.85, -3.6, 0.76), (3.32, -3.62, 0.86)):
    # Burlap: a wide belly, sloping shoulders and a tied neck.
    cyl(m, sx, sy, F, F + high * 0.62, 0.2, sets.WHITE, (168, 138, 92), sides=9, end_radius=0.23)
    cyl(m, sx, sy, F + high * 0.62, F + high * 0.93, 0.23, sets.WHITE, (178, 148, 100), sides=9, end_radius=0.08)
    cyl(m, sx, sy, F + high * 0.93, F + high * 0.96, 0.06, sets.WHITE, (90, 62, 40), sides=7, caps=False)
    cyl(m, sx, sy, F + high * 0.96, F + high * 1.07, 0.055, sets.WHITE, (168, 138, 92), sides=7, end_radius=0.12)
    m.solid((sx - 0.2, sy - 0.2, F), (sx + 0.2, sy + 0.2, F + high))

# The shop corner: a counter with half wheels under glass, a scale and wrapping paper.
NX0, NX1, NY0, NY1 = -5.05, -3.0, -0.12, 0.45
TOPZ = F + 0.95
m.box((NX0, NY0, F), (NX1, NY1, TOPZ - 0.05), sets.WOOD, (158, 120, 82), 0.9, skip='zZ')
for k in range(4):
    x = NX0 + 0.1 + 0.5 * k
    m.box((x, NY0 - 0.015, F + 0.12), (x + 0.36, NY0, F + 0.75), sets.WOOD, (128, 94, 62), skip='Y')
m.box((NX0 - 0.05, NY0 - 0.06, TOPZ - 0.05), (NX1 + 0.05, NY1 + 0.02, TOPZ), sets.WOOD, (104, 74, 50))
m.solid((NX0 - 0.05, NY0 - 0.06, F), (NX1 + 0.05, NY1 + 0.02, TOPZ + 0.02))
CHX = -3.88                                      # the glass cover, at the east end
m.box((CHX - 0.38, NY0 + 0.03, TOPZ), (CHX + 0.38, NY0 + 0.45, TOPZ + 0.025), 'marble1', (244, 242, 236))
half_wheel(m, CHX - 0.17, NY0 + 0.24, TOPZ + 0.025, 2, 0.16, 0.11, -100)
half_wheel(m, CHX + 0.19, NY0 + 0.22, TOPZ + 0.025, 3, 0.15, 0.1, -80)
for x in (CHX - 0.37, CHX + 0.37):
    for y in (NY0 + 0.05, NY0 + 0.43):
        m.box((x - 0.008, y - 0.008, TOPZ + 0.025), (x + 0.008, y + 0.008, TOPZ + 0.245), sets.STEEL, (190, 165, 100))
for y in (NY0 + 0.05, NY0 + 0.43):
    m.box((CHX - 0.378, y - 0.008, TOPZ + 0.237), (CHX + 0.378, y + 0.008, TOPZ + 0.253), sets.STEEL, (190, 165, 100))
for x in (CHX - 0.37, CHX + 0.37):
    m.box((x - 0.008, NY0 + 0.058, TOPZ + 0.237), (x + 0.008, NY0 + 0.422, TOPZ + 0.253), sets.STEEL, (190, 165, 100))
# A shop scale: a white body with a dial towards the customer, and a pan on top.
SX = -4.45
m.box((SX - 0.15, NY0 + 0.1, TOPZ), (SX + 0.15, NY0 + 0.36, TOPZ + 0.07), sets.STEEL, (226, 222, 210))
m.box((SX - 0.05, NY0 + 0.2, TOPZ + 0.07), (SX + 0.05, NY0 + 0.28, TOPZ + 0.3), sets.STEEL, (226, 222, 210))
dial = Image.new('RGB', (128, 128), (226, 222, 210))
d = ImageDraw.Draw(dial)
d.ellipse((4, 4, 123, 123), fill=(248, 246, 236), outline=(60, 56, 50), width=5)
for k in range(11):
    a = math.radians(225 - 27 * k)
    d.line((64 + 42 * math.cos(a), 64 - 42 * math.sin(a), 64 + 54 * math.cos(a), 64 - 54 * math.sin(a)), fill=(40, 36, 32), width=3)
text(d, (64, 92), 'LB', 'arialbd', 20, (40, 36, 32), 60)
d.line((64, 64, 40, 36), fill=(190, 34, 28), width=5)
d.ellipse((58, 58, 70, 70), fill=(60, 56, 50))
p.texture('cc_dial', dial)
# A round head, so no corners of the picture show round the dial.
turns = [2 * math.pi * k / 16 for k in range(16)]
m.face([(SX + 0.112 * math.cos(a), NY0 + 0.19, TOPZ + 0.32 + 0.112 * math.sin(a)) for a in turns], (0, -1, 0), 'cc_dial',
       uv=[(0.5 + 0.465 * math.cos(a), 0.5 - 0.465 * math.sin(a)) for a in turns])
m.rod((SX, NY0 + 0.192, TOPZ + 0.32), (SX, NY0 + 0.25, TOPZ + 0.32), 0.115, sets.STEEL, (226, 222, 210), 16)
cyl(m, SX, NY0 + 0.24, TOPZ + 0.43, TOPZ + 0.455, 0.17, colour=(196, 198, 202), sides=12)
# Wrapping paper: a roll on its iron holder, cut sheets and a ball of string.
paper = dict(texture=sets.WHITE, colour=(202, 170, 122))
m.rod((-4.98, 0.22, TOPZ + 0.11), (-4.62, 0.22, TOPZ + 0.11), 0.07, sets.WHITE, (202, 170, 122), 10)
for x in (-4.995, -4.605):
    m.box((x - 0.008, 0.19, TOPZ), (x + 0.008, 0.25, TOPZ + 0.13), sets.STEEL, (60, 58, 56))
flat(m, -4.96, -0.1, -4.62, 0.14, TOPZ + 0.004, 1, sets.WHITE, (214, 186, 140))
m.box((-4.2, 0.22, TOPZ), (-4.12, 0.30, TOPZ + 0.08), sets.WHITE, (222, 214, 188))
# A cash tin with its lid open towards the seller.
m.box((-3.42, 0.08, TOPZ), (-3.08, 0.32, TOPZ + 0.11), sets.STEEL, (70, 96, 74))
m.box((-3.42, 0.065, TOPZ + 0.11), (-3.08, 0.08, TOPZ + 0.33), sets.STEEL, (70, 96, 74))
m.box((-3.28, 0.06, TOPZ + 0.2), (-3.22, 0.065, TOPZ + 0.24), sets.STEEL, (196, 170, 100))
# A stool for the seller, and two hooks with an apron beside the stair.
for x in (-2.3, -2.06, -1.55):
    m.box((x - 0.02, Y1 - 0.05, F + 1.6), (x + 0.02, Y1, F + 1.64), sets.STEEL, (60, 58, 56), skip='Y')
m.box((-2.36, Y1 - 0.07, F + 0.75), (-1.98, Y1 - 0.045, F + 1.42), sets.WHITE, (214, 208, 192))
m.box((-2.24, Y1 - 0.069, F + 1.42), (-2.1, Y1 - 0.046, F + 1.61), sets.WHITE, (214, 208, 192))
m.box((-1.66, Y1 - 0.1, F + 1.1), (-1.44, Y1 - 0.04, F + 1.62), sets.WHITE, (90, 100, 76))
# A shelf of crocks on the back wall over the moulds, and cloths drying on a cord over the press.
m.box((X1 - 0.24, -1.2, F + 1.68), (X1, 0.55, F + 1.71), sets.WOOD, (146, 112, 78), skip='X')
for i, y in enumerate((-1.02, -0.62, -0.22, 0.2)):
    r_, h_ = ((0.13, 0.26), (0.1, 0.2), (0.14, 0.3), (0.11, 0.22))[i]
    tone = ((168, 120, 84), (214, 204, 180), (150, 104, 74), (188, 176, 150))[i]
    cyl(m, X1 - 0.14, y, F + 1.71, F + 1.71 + h_, min(r_, 0.11), sets.WHITE, tone, sides=10)
    cyl(m, X1 - 0.14, y, F + 1.71 + h_, F + 1.74 + h_, min(r_, 0.11) * 0.8, sets.WHITE, shade(tone, 0.8), sides=10)
m.rod((-0.35, Y0 + 0.06, F + 2.12), (1.75, Y0 + 0.06, F + 2.12), 0.012, sets.WOOD, (90, 66, 44), 4)
for x, long_ in ((-0.2, 0.5), (0.35, 0.62), (0.95, 0.46)):
    for k in range(4):
        a, b = x + 0.11 * k, x + 0.11 * (k + 1)
        ya, yb = Y0 + 0.05 + 0.025 * (k % 2), Y0 + 0.05 + 0.025 * ((k + 1) % 2)
        q = [(a, ya, F + 2.12 - long_), (b, yb, F + 2.12 - long_), (b, yb, F + 2.12), (a, ya, F + 2.12)]
        m.face(q, (0, 1, 0), sets.WHITE, (226, 218, 196))
        m.face(q, (0, -1, 0), sets.WHITE, (214, 210, 196))
        band = [(a, ya + 0.004, F + 2.18 - long_), (b, yb + 0.004, F + 2.18 - long_), (b, yb + 0.004, F + 2.22 - long_), (a, ya + 0.004, F + 2.22 - long_)]
        m.face(band, (0, 1, 0), sets.WHITE, (150, 60, 52))
# A broom against the back wall.
m.rod((X1 - 0.3, -3.68, F + 0.25), (X1 - 0.04, -3.72, F + 1.45), 0.016, sets.WOOD, (190, 156, 112), 6)
m.box((X1 - 0.4, -3.78, F), (X1 - 0.24, -3.58, F + 0.26), sets.WOOD, (170, 146, 84))
# Rubber boots by the door.
for y in (-0.98, -0.78):
    cyl(m, X0 + 0.2, y, F, F + 0.34, 0.065, sets.WHITE, (52, 66, 46), sides=8)
    m.box((X0 + 0.2, y - 0.06, F), (X0 + 0.36, y + 0.06, F + 0.09), sets.WHITE, (44, 56, 40))
m.make()
sets.tap(p, (X1 - 0.06, SY, F + 0.96), 180, reach=0.22, high=0.2)

# The glass of the cover.
glass = new_set('cover')
g = glass.mesh
for points, normal in (([(CHX - 0.37, NY0 + 0.05), (CHX + 0.37, NY0 + 0.05)], (0, -1, 0)), ([(CHX + 0.37, NY0 + 0.43), (CHX - 0.37, NY0 + 0.43)], (0, 1, 0)),
                       ([(CHX - 0.37, NY0 + 0.43), (CHX - 0.37, NY0 + 0.05)], (-1, 0, 0)), ([(CHX + 0.37, NY0 + 0.05), (CHX + 0.37, NY0 + 0.43)], (1, 0, 0))):
    g.face([(*points[0], TOPZ + 0.025), (*points[1], TOPZ + 0.025), (*points[1], TOPZ + 0.245), (*points[0], TOPZ + 0.245)], normal, sets.CLEAR_GLASS, fit=True)
flat(g, CHX - 0.37, NY0 + 0.05, CHX + 0.37, NY0 + 0.43, TOPZ + 0.253, 1, sets.CLEAR_GLASS, fit=True)
g.make(glass=True)

# Papers and pictures of the dairy.
board = Image.new('RGB', (512, 384), (38, 46, 40))
d = ImageDraw.Draw(board)
d.rectangle((6, 6, 505, 377), outline=(148, 112, 74), width=12)
text(d, (256, 54), 'MABRY DAIRY CHEESE', 'georgiab', 36, (240, 236, 220), 470)
for i, (what, price) in enumerate((('Fresh, by the tub', '$2'), ('Young, per pound', '$3'), ('Aged one year, per pound', '$5'),
                                   ('Butter, per pound', '$2'), ('Whey for pigs', 'free'))):
    text(d, (40, 122 + 52 * i), what, 'Inkfree', 34, (236, 232, 214), 360, 'lm')
    text(d, (474, 122 + 52 * i), price, 'Inkfree', 34, (240, 214, 140), 90, 'rm')
p.texture('cc_prices', board.resize((512, 512)))
view = pictures.photo((-1470, -1010, 232), (-1425, -962, 201), (512, 384), old=True, lod=True)
p.texture('cc_photo', view.resize((512, 512)))

# The painted board beside the door.
sign = Image.new('RGB', (512, 256), (214, 200, 166))
d = ImageDraw.Draw(sign)
d.rectangle((10, 10, 501, 245), outline=(70, 48, 30), width=8)
text(d, (256, 76), 'MABRY DAIRY', 'georgiab', 58, (60, 40, 26), 460)
text(d, (256, 162), 'CHEESE', 'georgiab', 74, (132, 44, 30), 460)
p.texture('cc_sign', sign)


def hang(m, texture, axis, at, side, centre, z, width, height, frame=(84, 58, 38), out=0.015):
    """A flat picture on a wall at the coordinate `at` of `axis`, towards `side`, with its middle at `centre` along the wall."""
    normal = [0, 0, 0]
    normal[axis] = side
    front = at + side * out
    w, h = width / 2, height / 2
    point = lambda a, b: (front, centre + a, z + b) if axis == 0 else (centre + a, front, z + b)
    m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, fit=True, light=1.05)
    if frame:
        for a0, a1, b0, b1 in ((-w - 0.03, w + 0.03, h, h + 0.03), (-w - 0.03, w + 0.03, -h - 0.03, -h), (-w - 0.03, -w, -h, h), (w, w + 0.03, -h, h)):
            corners = np.array([point(a, b) for a in (a0, a1) for b in (b0, b1)])
            low, high = corners.min(0), corners.max(0)
            low[axis], high[axis] = sorted((at, front + side * 0.008))
            m.box(low, high, sets.WOOD, frame)


paintings = new_set('papers')
m = paintings.mesh
hang(m, 'cc_prices', 1, Y1, -1, -2.95, F + 1.78, 0.8, 0.6, frame=None)
hang(m, 'cc_photo', 0, X0, 1, -3.1, F + 1.75, 0.52, 0.39)
m.make()

# Outside, a model of its own: the painted board on the front wall and a stone step before it.
outside = new_set('outside').mesh
hang(outside, 'cc_sign', 0, OX0, -1, 1.1, F + 1.75, 1.1, 0.55, out=0.03)
outside.box((OX0 - 0.45, DOOR[0] - 0.12, -0.2), (OX0, DOOR[1] + 0.12, 0.13), 'ws_stoneblock', (170, 165, 152), solid=True, skip='z')
p.make([outside.part()], (0, 0, 0), outside.collision, rows=p.building.rows).outside = True


def game(number, x, y, z=F, yaw=0):
    """A model of the game with the middle of its footprint at (x, y) and its lowest point at z."""
    thing = p.add(number, (x, y, z))
    thing.rows = sets.turn(yaw) @ p.building.rows
    v = np.vstack([q.v for q in thing.parts]) @ sets.turn(yaw)
    low, high = v.min(0), v.max(0)
    thing.position = p.world((x - (low[0] + high[0]) / 2, y - (low[1] + high[1]) / 2, z - low[2]))[0]
    return thing


sets.ceiling_lamps(p, (-4.3, -1.4, F), 270, TOP - F - 0.17, columns=1, rows=2, spacing=(2.6, 2.2), style='shade', colour=(240, 224, 180))
sets.ceiling_lamps(p, (0.45, -1.4, F), 270, TOP - F - 0.002, columns=2, rows=1, spacing=(2.4, 2.2), style='shade', colour=(240, 224, 180))

# ---------------------------------------------------------------------------------------------- the cellar
below = new_set('cellar').mesh
ARC_Y = (CY0 + CY1) / 2
HALF_W = (CY1 - CY0) / 2
RADIUS = (HALF_W ** 2 + (CROWN - SPRING) ** 2) / (2 * (CROWN - SPRING))


def vault_z(y, lower=0.0):
    return SPRING + math.sqrt(RADIUS ** 2 - (y - ARC_Y) ** 2) - (RADIUS - (CROWN - SPRING)) - lower


ARC = sorted({*np.linspace(CY0, CY1, 9).round(4), HOLE[1]})
STONE = dict(texture='stonewall3_la', colour=(214, 204, 186), tile=1.8)
BRICK = dict(texture='des_brick1', colour=(212, 190, 172), tile=1.6)
ROCK_F = dict(texture='man_cellarfloor128', colour=(186, 180, 170), tile=1.8)


def arch(x0, x1, y_to, lower=0.0, texture=BRICK):
    """A piece of the vault from x0 to x1, for y up to y_to, hanging `lower` under it."""
    for a, b in zip(ARC, ARC[1:]):
        if b > y_to + 1e-4:
            break
        for s, t in pieces(x0, x1, 0.9):
            q = [(s, a, vault_z(a, lower)), (t, a, vault_z(a, lower)), (t, b, vault_z(b, lower)), (s, b, vault_z(b, lower))]
            below.face(q, (0, -(vault_z(b) - vault_z(a)) / (b - a) * -1, -1), **texture)
            if not lower:
                t_ = np.array([(0, 1, 2), (0, 2, 3)])
                below.collision.add_faces(np.array(q, float), t_, 4)
                below.collision.add_faces(np.array(q, float), t_[:, ::-1], 4)


def end_wall(x, facing, y_to, lower=0.0, y_from=CY0, **texture):
    """An end of the cellar under the vault: from the floor up to the arch."""
    for a, b in zip(ARC, ARC[1:]):
        if b > y_to + 1e-4 or a < y_from - 1e-4:
            continue
        for u, v in ((0, 0.34), (0.34, 0.67), (0.67, 1)):
            za, zb = vault_z(a, lower) - FC, vault_z(b, lower) - FC
            below.face([(x, a, FC + za * u), (x, b, FC + zb * u), (x, b, FC + zb * v), (x, a, FC + za * v)], (facing, 0, 0), **texture)


flat(below, CX0, CY0, CX1, CY1, FC, 1, most=0.9, **ROCK_F)
below.solid((CX0 - 0.15, CY0 - 0.15, FC - 0.2), (CX1 + 0.15, CY1 + 0.15, FC))
upright(below, 1, CY0, CX0, CX1, FC, SPRING, 1, most=0.9, **STONE)
upright(below, 1, CY1, HOLE[2], CX1, FC, SPRING, -1, most=0.9, **STONE)
upright(below, 1, CY1, CX0, HOLE[2], FC, F, -1, most=0.9, **STONE)
below.solid((CX0, CY0 - 0.12, FC), (CX1, CY0, SPRING + 0.05))
below.solid((HOLE[2], CY1, FC), (CX1, CY1 + 0.12, SPRING + 0.05))
below.solid((CX0, CY1, FC), (HOLE[2], CY1 + 0.12, F - 0.1))
# The vault: over the stair only up to the side of the opening.
arch(CX0, HOLE[2], HOLE[1])
arch(HOLE[2], CX1, CY1)
end_wall(CX0, 1, HOLE[1], **STONE)
upright(below, 0, CX0, HOLE[1], CY1, FC, F - 0.1, 1, most=0.9, **STONE)
end_wall(CX1, -1, CY1, **STONE)
below.solid((CX0 - 0.12, CY0, FC), (CX0, CY1, F - 0.1))
below.solid((CX1, CY0, FC), (CX1 + 0.12, CY1, CROWN))
# The sides of the shaft above the stair.
upright(below, 1, HOLE[1], HOLE[0], HOLE[2], vault_z(HOLE[1]), F - 0.1, 1, most=0.9, **BRICK)
below.solid((HOLE[0], HOLE[1] - 0.05, vault_z(HOLE[1])), (HOLE[2], HOLE[1], F - 0.1))
for a, b in zip(ARC, ARC[1:]):
    if a >= HOLE[1] - 1e-4:
        below.face([(HOLE[2], a, vault_z(a)), (HOLE[2], b, vault_z(b)), (HOLE[2], b, F - 0.1), (HOLE[2], a, F - 0.1)], (-1, 0, 0), **BRICK)
for a, b in zip(ARC, ARC[1:]):
    if a >= HOLE[1] - 1e-4:
        q = np.array([(HOLE[2], a, vault_z(a)), (HOLE[2], b, vault_z(b)), (HOLE[2], b, F - 0.1), (HOLE[2], a, F - 0.1)])
        below.collision.add_faces(q, np.array([(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)]), 4)
# Ribs of brick under the vault.
for x in (1.45, 4.35, 7.25, 10.0):
    y_to = HOLE[1] if x < HOLE[2] else CY1
    arch(x - 0.14, x + 0.14, y_to, 0.07, dict(texture='ws_stoneblock', colour=(166, 156, 140), tile=1.0))
    for face_x, facing in ((x - 0.14, -1), (x + 0.14, 1)):
        for a, b in zip(ARC, ARC[1:]):
            if b <= y_to + 1e-4:
                below.face([(face_x, a, vault_z(a, 0.07)), (face_x, b, vault_z(b, 0.07)), (face_x, b, vault_z(b)), (face_x, a, vault_z(a))],
                           (facing, 0, 0), 'ws_stoneblock', (150, 140, 126))
    for y, side in ((CY0, 1), (CY1, -1)):
        if y > y_to + 1e-4:
            continue
        upright(below, 1, y + side * 0.07, x - 0.14, x + 0.14, FC, vault_z(y, 0.07), side, 'ws_stoneblock', (166, 156, 140))
        for face_x, facing in ((x - 0.14, -1), (x + 0.14, 1)):
            upright(below, 0, face_x, *sorted((y, y + side * 0.07)), FC, vault_z(y, 0.07), facing, 'ws_stoneblock', (150, 140, 126))

# The stair: stone steps, filled underneath, and an iron rail on the open side.
for i in range(STEPS):
    x0, x1, z = STAIR_X + i * TREAD, STAIR_X + (i + 1) * TREAD, F - (i + 1) * RISE
    below.box((x0, STAIR_Y[0], FC), (x1, STAIR_Y[1], z), 'ws_stoneblock', (176, 170, 158), 1.0, skip='xYz', solid=True)
    below.box((x1 - 0.035, STAIR_Y[0], z), (x1, STAIR_Y[1], z + 0.004), 'ws_stoneblock', (226, 220, 206), skip='z')
    below.solid((x0, HOLE[1], z + 0.05), (x1, STAIR_Y[0], z + 0.95))
IRON = (84, 80, 76)
step_top = lambda x: F - (math.floor((x - STAIR_X) / TREAD) + 1) * RISE
ry = (HOLE[1] + STAIR_Y[0]) / 2
for k in (2, 6, 10, 14, 17):
    x = STAIR_X + (k + 0.5) * TREAD
    below.rod((x, ry, step_top(x)), (x, ry, step_top(x) + 0.93), 0.018, sets.STEEL, IRON, 6)
below.rod((STAIR_X + 0.1, ry, F + 0.78), (STAIR_X + STEPS * TREAD - 0.05, ry, FC + 0.93), 0.024, sets.WOOD, (150, 112, 74), 6)

# The ripening racks. Young cheese stands near the stair and the oldest at the far end.
BOARD = dict(texture=sets.WOOD, colour=(190, 160, 118), tile=0.8)
LEVELS = (0.34, 0.74, 1.14, 1.54)

DATES = ('12 SEP 92', '2 JUN 92', '14 FEB 92', '6 OCT 91', '23 APR 91', '8 NOV 90')
chalk = Image.new('RGB', (512, 384), (74, 54, 36))
d = ImageDraw.Draw(chalk)
random_ = random.Random(4)
for age, words in enumerate(DATES):
    for j in range(2):
        cx, cy = 128 + 256 * j, 32 + 64 * age
        text(d, (cx + random_.randint(-8, 8), cy + random_.randint(-3, 3)), words, 'Inkfree', 46, (232, 230, 216), 236)
p.texture('cc_chalk', chalk.resize((512, 512)))


def rack(x0, x1, wall_y, side, first_age, last_age, seed):
    """Boards along a side wall with wheels on them. side: 1 when the room is at +y of the wall."""
    random_ = random.Random(seed)
    back, front = wall_y + side * 0.02, wall_y + side * 0.46
    for x in np.linspace(x0, x1 - 0.06, max(2, round((x1 - x0) / 1.5) + 1)):
        for y in (back + side * 0.01, front - side * 0.07):
            a, b = sorted((y, y + side * 0.06))
            below.box((x, a, FC), (x + 0.06, b, FC + LEVELS[-1] + 0.14), sets.WOOD, (128, 100, 70), skip='z')
    a, b = sorted((back, front))
    below.solid((x0, a, FC), (x1, b, FC + 1.75))
    count = int((x1 - x0) / 0.43)
    for level, z in enumerate(LEVELS):
        below.box((x0, a, FC + z - 0.05), (x1, b, FC + z), **BOARD)
        for i in range(count):
            x = x0 + 0.23 + i * (x1 - x0 - 0.04) / count
            age = first_age + int((last_age - first_age + 1) * i / count)
            if random_.random() < 0.06 and level > 0:
                continue
            wheel(below, x + random_.uniform(-0.01, 0.01), (back + front) / 2 + random_.uniform(-0.015, 0.015), FC + z, age,
                  0.19 + random_.uniform(-0.008, 0.008), 0.11 + random_.uniform(-0.008, 0.012), random_.uniform(0, 6.3), flip=-side)
            if i % 2 == 0:
                col_, row = (i // 2 + level) % 2, age
                edge = front + side * 0.003
                below.face([(x - 0.11, edge, FC + z - 0.048), (x + 0.11, edge, FC + z - 0.048), (x + 0.11, edge, FC + z - 0.002),
                            (x - 0.11, edge, FC + z - 0.002)], (0, side, 0), 'cc_chalk',
                           uv=[((col_ + (u if side < 0 else u)) / 2, (row + v) / 6) for u, v in
                               (((0, 1), (1, 1), (1, 0), (0, 0)) if side < 0 else ((1, 1), (0, 1), (0, 0), (1, 0)))])


rack(0.1, 9.3, CY0, 1, 0, 5, 1)
rack(4.6, 9.3, CY1, -1, 1, 5, 2)

# The listening table at the far end, with the wheel that is being listened to and the little hammer.
LX, LY = 10.75, -1.15
below.box((LX - 0.30, LY - 0.30, FC + 0.70), (LX + 0.30, LY + 0.30, FC + 0.74), sets.WOOD, (158, 118, 80))
for x in (LX - 0.27, LX + 0.21):
    for y in (LY - 0.27, LY + 0.21):
        below.box((x, y, FC), (x + 0.06, y + 0.06, FC + 0.70), sets.WOOD, (112, 82, 56), skip='zZ')
below.solid((LX - 0.30, LY - 0.30, FC), (LX + 0.30, LY + 0.30, FC + 0.74))
wheel(below, LX + 0.08, LY + 0.02, FC + 0.74, 3)
below.rod((LX - 0.25, LY + 0.2, FC + 0.755), (LX - 0.04, LY + 0.27, FC + 0.755), 0.011, sets.WOOD, (206, 170, 120), 6)
below.rod((LX - 0.025, LY + 0.235, FC + 0.758), (LX - 0.062, LY + 0.308, FC + 0.758), 0.019, sets.STEEL, (170, 172, 176), 8)
below.box((LX - 0.3, LY - 0.26, FC + 0.74), (LX - 0.12, LY - 0.06, FC + 0.752), sets.WHITE, (228, 222, 200))

# The children's wheels, in the far corner: a shelf of three places, two of them empty.
KX0, KX1 = 10.2, 11.72
below.box((KX0, CY1 - 0.44, FC + 0.95), (KX1, CY1, FC + 1.0), **BOARD)
for x in (KX0 + 0.04, KX1 - 0.1):
    below.box((x, CY1 - 0.42, FC), (x + 0.06, CY1 - 0.02, FC + 0.95), sets.WOOD, (112, 82, 56), skip='z')
below.solid((KX0, CY1 - 0.44, FC), (KX1, CY1, FC + 1.0))
ring = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
d = ImageDraw.Draw(ring)
d.ellipse((6, 6, 121, 121), fill=(176, 160, 128, 120), outline=(72, 52, 30, 210), width=9)
p.texture('cc_ring', ring, plain=True)
for x in (10.45, 10.96):
    flat(below, x - 0.2, CY1 - 0.42, x + 0.2, CY1 - 0.02, FC + 1.003, 1, 'cc_ring', fit=True)
wheel(below, 11.47, CY1 - 0.22, FC + 1.0, 5, 0.2, 0.125)

slate = Image.new('RGB', (768, 256), (34, 38, 38))
d = ImageDraw.Draw(slate)
d.rectangle((2, 2, 765, 253), outline=(120, 90, 60), width=10)
for k, (who, born, cut_) in enumerate((('ANNIE', '5/3/58', 'cut 6/19/79'), ('PETE', '1/12/61', 'cut 8/4/84'), ('DALE', '10/2/55', ''))):
    cx = 128 + 256 * k
    text(d, (cx, 58), who, 'Inkfree', 56, (236, 234, 220), 236)
    text(d, (cx, 128), 'born ' + born, 'Inkfree', 38, (222, 220, 206), 236)
    if cut_:
        text(d, (cx, 196), cut_, 'Inkfree', 38, (240, 214, 150), 236)
p.texture('cc_kids', slate.resize((1024, 256)))
# The slate reads from left to right for someone who looks north: the empty places first.
hang(below, 'cc_kids', 1, CY1, -1, 10.96, FC + 1.5, 1.5, 0.5, frame=(112, 82, 56))

note = Image.new('RGB', (256, 192), (238, 232, 206))
d = ImageDraw.Draw(note)
for i, words in enumerate(('Dale, you are', '37 in October.', 'ANY nice girl.', '- Mom')):
    text(d, (128, 36 + 40 * i), words, 'Inkfree', 33, (36, 32, 70), 236)
d.ellipse((121, 4, 135, 18), fill=(170, 40, 34))
p.texture('cc_note', note.resize((256, 256)))
hang(below, 'cc_note', 0, CX1, -1, 1.45, FC + 1.3, 0.3, 0.22, frame=None)

# The thermometer book on its shelf at the west end.
book = Image.new('RGB', (512, 320), (232, 224, 196))
d = ImageDraw.Draw(book)
d.line((256, 0, 256, 320), fill=(120, 100, 70), width=6)
for side_ in (0, 256):
    text(d, (side_ + 66, 24), 'DATE', 'arialbd', 22, (60, 50, 40), 100)
    text(d, (side_ + 154, 24), 'TEMP', 'arialbd', 22, (60, 50, 40), 70)
    text(d, (side_ + 220, 24), 'WET', 'arialbd', 22, (60, 50, 40), 60)
    for i in range(8):
        y = 62 + 33 * i
        d.line((side_ + 14, y + 15, side_ + 242, y + 15), fill=(150, 170, 200), width=2)
        day = 1 + i + (8 if side_ else 0) + 7
        text(d, (side_ + 66, y), '%d SEP' % day, 'Inkfree', 24, (30, 34, 80), 100)
        text(d, (side_ + 154, y), '%d F' % (52, 53, 52, 52, 54, 53, 52, 51)[(i + side_ // 256 * 3) % 8], 'Inkfree', 24, (30, 34, 80), 70)
        text(d, (side_ + 220, y), '%d%%' % (90, 91, 92, 90, 89, 91, 93, 92)[(i + side_ // 256 * 5) % 8], 'Inkfree', 24, (30, 34, 80), 60)
p.texture('cc_book', book.resize((512, 512)))
BY = -0.75
desk = [(CX0 + 0.02, BY - 0.3, FC + 1.3), (CX0 + 0.34, BY - 0.3, FC + 1.02), (CX0 + 0.34, BY + 0.3, FC + 1.02), (CX0 + 0.02, BY + 0.3, FC + 1.3)]
below.face(desk, (1, 0, 1), sets.WOOD, (146, 110, 76))
for y, side in ((BY - 0.3, -1), (BY + 0.3, 1)):
    below.face([(CX0, y, FC + 0.99), (CX0 + 0.34, y, FC + 0.99), (CX0 + 0.34, y, FC + 1.02), (CX0, y, FC + 1.31)], (0, side, 0), sets.WOOD, (120, 88, 60))
below.box((CX0 + 0.32, BY - 0.3, FC + 0.99), (CX0 + 0.35, BY + 0.3, FC + 1.045), sets.WOOD, (120, 88, 60))
for y in (BY - 0.24, BY + 0.21):
    below.box((CX0, y, FC + 0.82), (CX0 + 0.03, y + 0.03, FC + 0.99), sets.WOOD, (100, 72, 48))
page = [(CX0 + 0.065, BY - 0.25, FC + 1.272), (CX0 + 0.31, BY - 0.25, FC + 1.058), (CX0 + 0.31, BY + 0.25, FC + 1.058), (CX0 + 0.065, BY + 0.25, FC + 1.272)]
# For someone who looks west, the left of the page is at -y.
below.face(page, (1, 0, 1.14), 'cc_book', uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
below.rod((CX0 + 0.34, BY - 0.12, FC + 1.06), (CX0 + 0.34, BY + 0.1, FC + 1.06), 0.007, sets.STEEL, (190, 160, 60), 5)
# The thermometer: degrees Fahrenheit, one line for every 2, and the red column at the 52 of the book.
scale = Image.new('RGB', (128, 384), (232, 228, 214))
d = ImageDraw.Draw(scale)
degree = lambda t: 384 * (1.82 - (1.52 + (t - 30) * 0.007)) / 0.42
for t in range(30, 71, 2):
    y = degree(t)
    d.line((74 if t % 10 == 0 else 80, y, 96, y), fill=(40, 36, 32), width=3 if t % 10 == 0 else 2)
    if t % 10 == 0:
        text(d, (30, y), str(t), 'arialbd', 30, (40, 36, 32), 50)
text(d, (85, degree(30) + 34), 'F', 'arialbd', 30, (40, 36, 32), 30)
p.texture('cc_therm', scale.resize((128, 512), Image.LANCZOS))
below.box((CX0, BY - 0.07, FC + 1.4), (CX0 + 0.02, BY + 0.07, FC + 1.82), sets.WHITE, (232, 228, 214), skip='xX')
below.face([(CX0 + 0.02, BY - 0.07, FC + 1.82), (CX0 + 0.02, BY + 0.07, FC + 1.82), (CX0 + 0.02, BY + 0.07, FC + 1.4),
            (CX0 + 0.02, BY - 0.07, FC + 1.4)], (1, 0, 0), 'cc_therm', uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
below.rod((CX0 + 0.028, BY, FC + 1.45), (CX0 + 0.028, BY, FC + 1.674), 0.008, sets.STEEL, (190, 40, 34), 5)
below.rod((CX0 + 0.028, BY, FC + 1.674), (CX0 + 0.028, BY, FC + 1.80), 0.006, sets.STEEL, (200, 210, 214), 5)
below.solid((CX0, BY - 0.3, FC), (CX0 + 0.3, BY + 0.3, FC + 1.02))

# The floor drain in a wet patch.
drain = Image.new('RGB', (128, 128), (74, 74, 72))
d = ImageDraw.Draw(drain)
d.rectangle((0, 0, 127, 127), outline=(130, 128, 122), width=10)
for i in range(6):
    d.rectangle((20, 18 + 17 * i, 108, 26 + 17 * i), fill=(12, 12, 14))
p.texture('cc_drain', drain)
wet = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(wet)
random_ = random.Random(9)
points = [(128 + (88 + random_.uniform(-22, 30)) * math.cos(a), 128 + (70 + random_.uniform(-18, 24)) * math.sin(a)) for a in np.linspace(0, 6.28, 17)[:-1]]
d.polygon(points, fill=(22, 30, 38, 112))
for x, y, r in ((96, 104, 16), (160, 148, 22), (120, 160, 9)):
    d.ellipse((x - r, y - r / 4, x + r, y + r / 4), fill=(120, 140, 156, 104))
wet = wet.filter(ImageFilter.GaussianBlur(6))
p.texture('cc_wet', wet, plain=True)
flat(below, 5.3, -1.2, 7.3, 0.6, FC + 0.004, 1, 'cc_wet', fit=True)
flat(below, 6.08, -0.45, 6.44, -0.09, FC + 0.008, 1, 'cc_drain', fit=True)
# A bucket and a scrubbing brush by the foot of the stair.
below.vessel((4.0, 1.5, FC), 0.3, 0.14, 0.17, 0.2, (160, 164, 168), (90, 110, 118), sets.STEEL, sets.WHITE)
below.box((3.82, 1.15, FC), (4.06, 1.24, FC + 0.06), sets.WOOD, (170, 132, 88))
below.solid((3.82, 1.33, FC), (4.18, 1.67, FC + 0.3))

# Cobwebs in the last corner.
web = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(web)
spokes = [math.radians(a) for a in (0, 14, 31, 47, 62, 78, 90)]
for a in spokes:
    d.line((0, 0, 330 * math.cos(a), 330 * math.sin(a)), fill=(214, 214, 208, 190), width=2)
for r in (52, 88, 126, 168, 214):
    for a, b in zip(spokes, spokes[1:]):
        mid = (a + b) / 2
        d.line((r * math.cos(a), r * math.sin(a), 0.86 * r * math.cos(mid), 0.86 * r * math.sin(mid), r * math.cos(b), r * math.sin(b)),
               fill=(214, 214, 208, 150), width=2)
p.texture('cc_web', web, plain=True)


def cobweb(corner, along, down):
    c, a, b = np.array(corner, float), np.array(along, float), np.array(down, float)
    q = [c, c + a, c + a + b, c + b]
    n = np.cross(a, b)
    for side in (n, -n):
        below.face(q, side, 'cc_web', uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


top_ = vault_z(CY1) + 0.02
cobweb((CX1 - 0.01, CY1 - 0.01, top_), (-0.55, 0, 0), (0, -0.0, -0.55))
cobweb((CX1 - 0.01, CY1 - 0.01, top_), (0, -0.55, 0.08), (0, 0, -0.5))
cobweb((CX1 - 0.02, CY1 - 0.02, top_ - 0.05), (-0.5, -0.1, 0), (-0.05, -0.5, 0.1))
cobweb((11.7, CY1 - 0.02, FC + 1.0), (-0.3, 0, 0), (0, 0, 0.28))

# Lamps in wire baskets.
LAMPS = ((0.6, -0.35), (3.0, -0.6), (5.8, -0.13), (8.6, -0.13), (10.9, -0.35))
BULB = []
for x, y in LAMPS:
    top, z = vault_z(y), CROWN - 0.42
    BULB.append((x, y, z))
    below.rod((x, y, z + 0.09), (x, y, top), 0.008, sets.STEEL, (40, 40, 42), 4, False)
    below.rod((x, y, z + 0.05), (x, y, z + 0.11), 0.035, sets.STEEL, (60, 58, 56), 6)
    below.rod((x, y, z - 0.05), (x, y, z + 0.05), 0.04, sets.WHITE, (255, 240, 190), 8, True, 0.028)
    for k in range(6):
        a = 2 * math.pi * k / 6
        ox, oy = math.cos(a), math.sin(a)
        for start, end in (((0.04, 0.08), (0.095, 0.0)), ((0.095, 0.0), (0.05, -0.1)), ((0.05, -0.1), (0.0, -0.11))):
            below.rod((x + ox * start[0], y + oy * start[0], z + start[1]), (x + ox * end[0], y + oy * end[0], z + end[1]), 0.004,
                      sets.STEEL, (72, 70, 66), 3, False)
        b = 2 * math.pi * (k + 1) / 6
        below.rod((x + 0.095 * ox, y + 0.095 * oy, z), (x + 0.095 * math.cos(b), y + 0.095 * math.sin(b), z), 0.004, sets.STEEL, (72, 70, 66), 3, False)

# The light in the cellar is in the colours of its points: pools under the lamps, and daylight down the stair.
points = np.array(below.v)
glow = np.full(len(points), 0.34)
for x, y, z in BULB:
    glow += 0.62 * np.exp(-((points - (x, y, z)) ** 2).sum(1) / 3.6)
glow += 0.45 * np.exp(-((points - (-0.2, 1.3, F)) ** 2).sum(1) / 2.5)
glow = np.minimum(glow, 1.12)
for i in range(len(points)):
    k = glow[i]
    if any(np.linalg.norm(points[i] - b) < 0.07 for b in BULB):
        k = 1.35
    below.light[i] = below.light[i] * k * np.array((1.0, 0.95, 0.86))
part = below.part()
part.night = part.day.copy()
cellar = p.make([part], (0, 0, 0), below.collision, rows=p.building.rows)

# The one chair at the listening table. The front of this dining chair is at -x, so it is turned to look east.
chair = game(1811, LX - 0.66, LY, FC, yaw=180)
p.cellar((CX0 - 0.2, CY0 - 0.2, FC - 0.2), (CX1 + 0.2, CY1 + 0.2, TC), HOLE)
# The cellar is seen from the dairy down the stair, and from the open front door.
p.part([cellar, chair], ((X0, Y0, F - 0.3), (X1 + 0.1, Y1 + 0.1, TOP)), ((-10.0, -4.0, -0.3), (X0, 0.5, TOP)))
stairs.add(p, (STAIR_X + STEPS * TREAD, sum(STAIR_Y) / 2, FC), (STAIR_X, sum(STAIR_Y) / 2, F), STAIR_Y[1] - STAIR_Y[0], STEPS + 1)

# ---------------------------------------------------------------------------------------------- the land with its hole
land = min((t for t in p.context if t.name == 'cuntwland07b'), key=lambda t: np.linalg.norm(t.position - barn.position))
box = ((HOLE[0], HOLE[1], F - 1.5), (HOLE[2], HOLE[3] + 0.02, F + 0.6))
to_land = dict(rows=p.building.rows @ land.rows.T, origin=land.local(p.world((0, 0, 0)))[0])
land_cut = scene.Thing(land.name, land.archive, land.position, land.rows, [cut.part(q, *box, **to_land) for q in land.parts],
                       cut.collision(land.collision, *box, **to_land), land.number, land.quaternion)
p.context[p.context.index(land)] = land_cut

# ---------------------------------------------------------------------------------------------- the door
p.door('worn', (-6.05, DOOR[0] - 0.03, F), 90, (-95, 95))

# ---------------------------------------------------------------------------------------------- the zones
ANGLE = math.degrees(math.atan2(barn.rows[0, 1], barn.rows[0, 0]))


def turned_box(x0, y0, x1, y1, z0, z1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, barn.position[2] + z0,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, barn.position[2] + z1)


p.ini = '''[Indoor.CheeseCellar]
Box=%s
Rotation=%.2f
Sky=4
Windows=1

[Indoor.CheeseCellarBelow]
Box=%s
Rotation=%.2f
Sky=4
''' % (turned_box(X0, Y0, X1, Y1, F - 0.3, TOP), ANGLE % 180, turned_box(CX0, CY0, CX1, CY1, FC - 0.2, F - 0.3), ANGLE % 180)

# ---------------------------------------------------------------------------------------------- the people
# Mrs. Mabry makes the cheese and is the only one who goes down. Her son Dale helps upstairs. No radio: she has to hear the wheels.
LX, LY = 10.75, -1.15
h = life.Home(p)
for name, x, y, z in (('street', -7.3, -1.9, -0.03), ('step', -6.4, -1.9, 0.13), ('door', -5.2, -1.9, F), ('middle', -2.0, -1.5, F),
                      ('counter end', -2.2, 1.15, F), ('seller', -4.2, 0.95, F), ('kettle', -1.75, -1.75, F), ('table', 0.0, -0.4, F),
                      ('sink', 2.3, -0.4, F), ('head', -1.7, 1.29, F), ('top', STAIR_X - 0.05, 1.29, F), ('foot', STAIR_X + STEPS * TREAD + 0.05, 1.29, FC),
                      ('below', 4.6, 0.3, FC), ('aisle', 7.6, -0.6, FC), ('end', LX - 0.35, -0.4, FC)):
    h.point(name, x, y, z)
h.link('street', 'step', 'door', 'middle', 'kettle')
h.link('middle', 'counter end', 'seller')
h.link('middle', 'table', 'sink')
h.link('counter end', 'head', 'top', 'foot', 'below', 'aisle', 'end')
h.spot('kettle', 'kettle', (-1.75, -2.05), (0, -1), 'stand', F)
h.spot('sink', 'sink', (2.85, -0.35), (1, 0), 'wash', F)
h.spot('counter', 'seller', (-4.2, 0.85), (0, -1), 'stand', F)
h.spot('moulds', 'table', (0.3, -0.7), (0, -1), 'wash', F)
h.spot('boards', 'aisle', (7.6, -1.35), (0, -1), 'look', FC)
h.spot('listen', 'end', (LX - 0.66, LY), (1, 0), 'at_table', FC, up=0.08)
h.away(-18.0, -8.0, -0.2)
h.away(-20.0, 1.0, -0.3)
h.person(197, 'woman', {6: 'moulds', 9: 'listen', 11: 'counter', 14: 'boards', 16: 'listen', 17: 'moulds', 20: 'out'})
h.person(161, 'man', {6: 'kettle', 10: 'sink', 13: 'out', 14: 'sink', 16: 'kettle', 19: 'out'})

# ---------------------------------------------------------------------------------------------- what must work
# In the game the walls of this barn are the loose planks, where the plank walls of ours stand now. So for the check that nothing of the
# room sticks out, the planks belong to the building, as they stand on the map.
whole = np.vstack([p.original.solid()] + [t.solid() for t in LOOSE])


class Whole:
    solid = staticmethod(lambda: whole)
    parts = p.original.parts  # kit/textures.py reads them


p.in_game = Whole
p.explain('seats: new at (-5.15, -3.62)', 'it is a milk can, not a seat')
p.explain('looks at a wall 1.3 m', 'the one chair of the cellar stands at the little table before the end wall, where she listens to a wheel')
p.explain('cc_wet is see-through', 'the wet patch round the drain lies 4 mm over the stone floor of the cellar')
p.street = p.world((-9.0, -1.9, 0.5))[0]
p.opening((OX0, DOOR[0], F), (X0, DOOR[1], DOOR[2]), 0)
for name, axis, inner, facing, mid, width, sill, height in WINDOWS:
    outer = {X0: OX0, Y0: OY0, Y1: OY1}[inner]
    a, b = sorted((inner, outer))
    s, e = mid - width / 2, mid + width / 2
    low, high = (a, s, F + sill), (b, e, F + sill + height)
    if axis == 1:
        low, high = (s, a, F + sill), (e, b, F + sill + height)
    p.opening(low, high, axis)
at = lambda x, y, z=F: p.world((x, y, z + 0.5))[0]
p.goals = {'inside the door': at(-5.2, -1.9), 'before the counter': at(-4.2, -0.7), 'behind the counter': at(-4.2, 1.1), 'at the kettle': at(-1.75, -1.7),
           'at the marble table': at(0.4, -0.4), 'at the press': at(0.85, -2.55), 'at the sink': at(2.5, -0.35), 'the head of the stair': at(-1.6, 1.3),
           'the foot of the stair': at(4.2, 1.2, FC), 'between the racks': at(6.5, -0.4, FC), 'the book': at(0.0, -0.75, FC),
           'the listening table': at(10.0, -0.2, FC), 'the childrens wheels': at(10.8, 0.6, FC)}
EYES = [p.world(q)[0] for q in ((-5.2, -1.9, F + 1.62), (-4.2, 1.1, F + 1.62), (-2.7, -1.2, F + 1.62), (0.4, -0.4, F + 1.62), (2.4, -2.5, F + 1.62),
                                (-1.6, 1.3, F + 1.62), (2.6, -0.5, F + 1.62), (4.3, 1.2, FC + 1.62), (1.0, -0.6, FC + 1.62), (6.5, -0.4, FC + 1.62),
                                (10.0, 0.3, FC + 1.62))]
W = lambda *q: p.world(q)[0]


def save():
    """Save, and add the land with its hole: a new number, the model and collision files, and the line that swaps it in."""
    folder = p.save()
    with open(os.path.join(folder, 'place.json')) as f:
        data = json.load(f)
    # save() numbers the joined furniture without telling p, so the land takes the number after the last one of the file.
    p.used = max(int(line.split(',')[0]) for line in data['ide']) + 1 - p.numbers
    p.model(land_cut, 'ar_cheese_land')
    with open(os.path.join(folder, land_cut.name + '.dff'), 'wb') as f:
        f.write(dff.write(land_cut.parts, lambda t: txd.see_through(land.archive, t)))
    v = np.vstack([q.v for q in land_cut.parts])
    land_cut.collision.cover = np.vstack([v.min(0), v.max(0)])
    with open(os.path.join(folder, land_cut.name + '.col'), 'wb') as f:
        f.write(col.write(land_cut.collision))
    number, distance, flags = land_cut.number, assets.models()[land.number][2], assets.models()[land.number][3]
    data['ide'].append('%d, %s, %s, %g, %d' % (number, land_cut.name, land.archive, distance, flags))
    data['new'].append(land_cut.name)
    data['enex'].append('Swap=%d, %d, %.3f, %.3f, %.3f' % (land.number, number, *land.position))
    with open(os.path.join(folder, 'place.json'), 'w') as f:
        json.dump(data, f, indent=1)
    return folder


def shot(eye, target, size=(1600, 1000), fov=80, **options):
    return scene.picture(p.things(), W(*eye), W(*target), size, fov=fov, textures=512, **options)


def views():
    Z, C = F + 1.65, FC + 1.65
    z0 = barn.position[2]
    return {
        'from_door': lambda: shot((-5.4, -1.9, Z), (0.0, -1.2, F + 0.8), fov=90),
        'shop': lambda: shot((-4.0, -1.7, Z), (-4.3, 1.2, F + 1.0)),
        'kettle': lambda: shot((-4.6, -0.8, Z), (-1.2, -3.2, F + 0.8)),
        'press': lambda: shot((-0.5, -0.5, Z), (1.8, -3.5, F + 0.7)),
        'back': lambda: shot((-1.0, -2.3, Z), (3.7, -0.6, F + 0.8), fov=88),
        'from_back': lambda: shot((3.3, -2.6, Z), (-4.0, -0.2, F + 0.9), fov=90),
        'stair_top': lambda: shot((-2.5, 0.9, F + 1.8), (1.8, 1.3, FC + 0.7)),
        'stair_below': lambda: shot((5.6, -1.2, C), (1.0, 1.2, FC + 1.0), fov=88),
        'cellar_long': lambda: shot((3.9, -0.4, C), (11.5, -0.3, FC + 0.9), fov=85),
        'cellar_west': lambda: shot((5.6, -0.3, C), (-0.9, -1.0, FC + 0.9), fov=85),
        'racks': lambda: shot((5.9, 0.35, FC + 1.45), (7.3, -2.0, FC + 0.9), fov=75),
        'listen': lambda: shot((8.9, -0.1, C), (11.2, -0.9, FC + 0.7), fov=75),
        'children': lambda: shot((10.6, -0.2, FC + 1.55), (11.1, 1.8, FC + 1.15), fov=75),
        'corner': lambda: shot((9.5, -1.1, C), (11.8, 1.6, FC + 1.5), fov=75),
        'book': lambda: shot((0.25, -0.75, FC + 1.6), (-0.9, -0.75, FC + 1.1), fov=65),
        'outside_front': lambda: shot((-15.0, -6.0, 3.0), (-4.0, -1.0, 1.3), fov=65),
        'outside_south': lambda: shot((-4.0, -12.0, 2.4), (-0.5, -3.0, 1.2), fov=75),
        'outside_north': lambda: shot((-9.0, 9.0, 3.0), (-2.0, 1.0, 1.0), fov=70),
        'from_window': lambda: shot((-4.0, -5.4, F + 1.6), (-3.2, 0.0, F + 1.0), fov=75),
        'plan_dairy': lambda: shot((-1.05, -1.05, F + 9.0), (-1.05, -1.0, F), fov=62, cut=z0 + F + 2.0, swings=p),
        'plan_cellar': lambda: shot((5.45, -0.15, FC + 10.0), (5.45, -0.1, FC), fov=68, cut=z0 + FC + 1.8),
        'table_above': lambda: shot((LX - 0.2, LY - 0.05, FC + 2.0), (LX - 0.2, LY, FC), fov=75, cut=z0 + FC + 1.7),
        'counter_above': lambda: shot((-4.1, 0.2, F + 2.8), (-4.1, 0.25, F), fov=70, cut=z0 + F + 2.3),
    }


def sheets(folder):
    """progress.png: six views on one picture. plan.png: the two floors from above, the dairy with its door circle."""
    all_ = views()
    progress = Image.new('RGB', (1599, 900))
    for i, name in enumerate(('from_door', 'from_back', 'outside_front', 'cellar_long', 'racks', 'children')):
        picture = all_[name]().crop((207, 0, 1393, 1000)).resize((533, 450), Image.LANCZOS)
        progress.paste(picture, ((i % 3) * 533, (i // 3) * 450))
    progress.save(os.path.join(folder, 'progress.png'))
    plan = Image.new('RGB', (1600, 2000))
    for i, name in enumerate(('plan_dairy', 'plan_cellar')):
        plan.paste(all_[name](), (0, 1000 * i))
    plan.save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'views':
        folder = os.path.join(save(), 'tmp')
        os.makedirs(folder, exist_ok=True)
        wanted = sys.argv[2:] or list(views())
        for name in wanted:
            views()[name]().save(os.path.join(folder, name + '.png'))
    elif sys.argv[1:] == ['sheets']:
        sheets(save())
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(save())
