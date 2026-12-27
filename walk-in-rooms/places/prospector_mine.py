"""A gold digger's shack in the empty town of Las Brujas, and his mine under it.

The house is the north-east one of the town (part of des_westrn7_02). Its two painted doors and four painted windows are real now.
Upstairs are two rooms: he lives in the front one and weighs, labels and files in the back one. A stair under an open trapdoor goes
down into the mine: the old workings with his chalk dates since 1951, and a straight narrow tunnel that he has dug since 1974,
when the gold stopped, towards the cellar of the old saloon.

The house stands 9 degrees turned in its model, so all positions are in the frame of the house: a runs from the west wall to the
east wall, b from the back door to the front door. L() turns such a point into the frame of the building."""
import copy
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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

p = Place('ProspectorMine', 'des_westrn7_02', (-367.8, 2248.9), 100920)
house = p.building

ANG = -8.94
T = sets.turn(ANG)
HR = T @ house.rows                              # the rows of a model that is built in house coordinates
Z0 = house.position[2]


def L(a, b, z):
    return tuple(np.array((a, b, z), float) @ T)


def W(a, b, z):
    return p.world(L(a, b, z))[0]


# ---------------------------------------------------------------------------------------------- measures
GROUND = -2.92
F, C = -2.35, 0.33                               # floor and ceiling of the house
OA0, OA1, OB0, OB1 = 8.85, 17.07, -2.76, 6.37    # outer faces
A0, A1, B0, B1 = 9.0, 16.92, -2.61, 6.22         # inner faces
PART = (1.30, 1.42)                              # the wall between the two rooms
ARCH = (9.55, 10.70)                             # the doorway in it, along a
FRONT_DOOR, BACK_DOOR = (11.925, 12.815), (13.99, 14.88)
# name, axis of the wall (0: a, 1: b), inner face, direction into the room (degrees from +a), from, to, z from, z to
WINDOWS = (('west, by the scales', 0, A0, 0, -0.64, 0.67, -1.73, -0.17), ('west, by the table', 0, A0, 0, 3.70, 5.02, -1.73, -0.17),
           ('east, by the bed', 0, A1, 180, 3.88, 5.19, -1.73, -0.17), ('east, small', 0, A1, 180, -1.36, -0.57, -1.73, -0.17),
           ('front', 1, B1, 270, 9.83, 10.62, -1.70, -0.12))
FC = F - 3.25                                    # floor of the mine
CC = FC + 2.45                                   # ceiling of the mine
TOPC = -3.0                                      # top of the mine for the checks, just below the land
RISERS, TREAD, STAIR_TOP = 19, 0.26, 15.6
RISE = (F - FC) / RISERS
STAIR_FOOT = STAIR_TOP - (RISERS - 1) * TREAD
SHAFT_B = (0.10, 1.30)
HOLE = (11.2, SHAFT_B[0], STAIR_TOP, SHAFT_B[1])  # the opening of the trapdoor in the floor

for name, archive in (('des_woodslats1', house.archive), ('des_ghotwood1', house.archive), ('des_redrock1', 'desert'),
                      ('des_redrock2', 'desert'), ('des_dirt1', 'des_cen')):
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


def new_mesh(label):
    """A mesh in house coordinates."""
    return sets.Set(p, label, (0, 0, 0), ANG - 90, 0).mesh


def upright(m, axis, at, a0, a1, z0, z1, side, texture, colour=(255, 255, 255), tile=1.0, holes=(), most=1.6):
    """An upright wall at the coordinate `at` of `axis` (0 is a, 1 is b), seen from its side `side` (1 or -1)."""
    normal = [0, 0, 0]
    normal[axis] = side
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    for a, b, c, d in rectangles(a0, a1, z0, z1, holes):
        for s, t in pieces(a, b, most):
            m.face([point(s, c), point(t, c), point(t, d), point(s, d)], normal, texture, colour, tile)


def flat(m, a0, b0, a1, b1, z, up, texture, colour=(255, 255, 255), tile=1.0, most=2.0, fit=False, uv=None):
    if fit or uv is not None:
        m.face([(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)], (0, 0, up), texture, colour, tile, fit=fit, uv=uv)
        return
    for a, b in pieces(a0, a1, most):
        for c, d in pieces(b0, b1, most):
            m.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, up), texture, colour, tile)


def cyl(m, a, b, z0, z1, radius, texture=sets.STEEL, colour=(255, 255, 255), sides=8, end_radius=None, caps=True):
    m.rod((a, b, z0), (a, b, z1), radius, texture, colour, sides, caps, end_radius)


def made(m, name=None):
    """A model of its own from a mesh in house coordinates."""
    return p.make([m.part()], (0, 0, 0), m.collision, rows=HR, name=name)


# ---------------------------------------------------------------------------------------------- the house: openings
def holes_of(axis, at):
    out = [(s, e, z0, z1) for _, ax, inner, _, s, e, z0, z1 in WINDOWS if ax == axis and inner == at]
    if axis == 1:
        door = FRONT_DOOR if at == B1 else BACK_DOOR
        out.append((door[0], door[1], F, F + 2.07))
    return out


boxes = []                                       # what is cut out of the building, in house coordinates
for _, axis, inner, _, s, e, z0, z1 in WINDOWS:
    outer = {A0: OA0, A1: OA1, B1: OB1}[inner]
    lo, hi = sorted((outer - 0.1 * np.sign(inner - outer), inner + 0.06 * np.sign(inner - outer)))
    boxes.append(((lo, s, z0), (hi, e, z1)) if axis == 0 else ((s, lo, z0), (e, hi, z1)))
PAINTED_FRONT, PAINTED_BACK = (11.86, 12.88), (13.90, 14.97)
boxes += [((PAINTED_FRONT[0], B1 - 0.2, F), (PAINTED_FRONT[1], OB1 + 0.06, -0.15)),
          ((PAINTED_BACK[0], OB0 - 0.06, F), (PAINTED_BACK[1], B0 + 0.2, -0.15)),
          ((A0 + 0.001, B0 + 0.001, F - 0.4), (A1 - 0.001, B1 - 0.001, C + 0.03))]
parts, solid = list(house.parts), house.collision
for low, high in boxes:
    parts = [cut.part(q, low, high, T, (0, 0, 0)) for q in parts]
    solid = cut.collision(solid, low, high, T, (0, 0, 0))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------- the house: walls, floor, ceiling
shell = new_mesh('shell')
m = shell
BOARDS = dict(texture='des_woodslats1', colour=(232, 214, 186), tile=2.0)
for axis, at, side, span in ((0, A0, 1, (B0, B1)), (0, A1, -1, (B0, B1)), (1, B0, 1, (A0, A1)), (1, B1, -1, (A0, A1))):
    holes = holes_of(axis, at)
    upright(m, axis, at, span[0], span[1], F, C, side, holes=holes, **BOARDS)
    upright(m, axis, at + side * 0.012, span[0], span[1], F, F + 0.12, side, sets.WOOD, (96, 70, 46), holes=holes)
    for a, b, c, d in rectangles(span[0], span[1], F, C, holes):
        lo, hi = sorted((at, at - side * 0.13))
        m.solid(*(((lo, a, c), (hi, b, d)) if axis == 0 else ((a, lo, c), (b, hi, d))))
# The wall between the two rooms, with a doorway without a door.
hole = [(ARCH[0], ARCH[1], F, F + 2.12)]
upright(m, 1, PART[0], A0, A1, F, C, -1, holes=hole, **BOARDS)
upright(m, 1, PART[1], A0, A1, F, C, 1, holes=hole, **BOARDS)
for a, b, c, d in rectangles(A0, A1, F, C, hole):
    m.solid((a, PART[0], c), (b, PART[1], d))
FRAME = dict(texture=sets.WOOD, colour=(104, 76, 50))
for a in ARCH:
    m.box((a - 0.05, PART[0] - 0.015, F), (a + 0.05, PART[1] + 0.015, F + 2.12), **FRAME)
m.box((ARCH[0] - 0.05, PART[0] - 0.015, F + 2.12), (ARCH[1] + 0.05, PART[1] + 0.015, F + 2.21), **FRAME)
# The two street doors: jambs, lintel, sill and a casing outside that covers the edge of the painted door.
for door, painted, inner, outer, out in ((FRONT_DOOR, PAINTED_FRONT, B1, OB1, 1), (BACK_DOOR, PAINTED_BACK, B0, OB0, -1)):
    lo, hi = sorted((inner, outer + out * 0.02))
    m.box((painted[0] - 0.02, lo, F), (door[0], hi, F + 2.07), **FRAME)
    m.box((door[1], lo, F), (painted[1] + 0.02, hi, F + 2.07), **FRAME)
    m.box((painted[0] - 0.02, lo, F + 2.07), (painted[1] + 0.02, hi, -0.13), **FRAME)
    flat(m, door[0], lo, door[1], hi, F + 0.004, 1, 'des_ghotwood1', (170, 150, 130))
    m.solid((door[0], lo, F - 0.2), (door[1], hi, F))
# The plank floor around the trapdoor, and the ceiling with its beams.
ha0, hb0, ha1, hb1 = HOLE
for a, b, c, d in rectangles(A0, A1, B0, B1, [(ha0, ha1, hb0, hb1)]):
    flat(m, a, c, b, d, F, 1, 'des_ghotwood1', (196, 170, 140), 1.8)
    m.solid((a, c, F - 0.08), (b, d, F))
flat(m, A0, B0, A1, B1, C, -1, 'des_woodslats1', (150, 130, 110), 2.0)
m.solid((A0, B0, C), (A1, B1, C + 0.05))
for a in (10.95, 12.9, 14.85):
    m.box((a - 0.07, B0, C - 0.14), (a + 0.07, PART[0], C), skip='yYZ', **FRAME)
    m.box((a - 0.07, PART[1], C - 0.14), (a + 0.07, B1, C), skip='yYZ', **FRAME)
# The frame of the trapdoor on the floor, the rail at its two open sides and the two leaves against the wall.
RAIL = dict(texture=sets.WOOD, colour=(128, 92, 60))
m.box((ha0 - 0.09, hb0 - 0.09, F), (ha1, hb0, F + 0.035), **FRAME)
m.box((ha0 - 0.09, hb0, F), (ha0, hb1, F + 0.035), **FRAME)
for a in np.linspace(ha0 - 0.045, ha1 - 0.5, 4):
    m.box((a - 0.035, hb0 - 0.085, F), (a + 0.035, hb0 - 0.015, F + 1.0), **RAIL)
m.box((ha0 - 0.08, hb1 - 0.09, F), (ha0 - 0.01, hb1 - 0.02, F + 1.0), **RAIL)
for z in (F + 0.55, F + 0.96):
    m.box((ha0 - 0.08, hb0 - 0.08, z), (ha1 - 0.47, hb0 - 0.02, z + 0.07), **RAIL)
    m.box((ha0 - 0.075, hb0 - 0.02, z), (ha0 - 0.015, hb1 - 0.02, z + 0.07), **RAIL)
m.solid((ha0 - 0.09, hb0 - 0.085, F), (ha1 - 0.47, hb0 - 0.02, F + 1.05))
m.solid((ha0 - 0.09, hb0 - 0.02, F), (ha0 - 0.01, hb1, F + 1.05))
for a in (11.35, 13.45):                         # the leaves of the trapdoor, folded back
    for k in range(6):
        u = a + 0.33 * k
        m.box((u, hb1 - 0.045, F + 0.06 + 0.008 * (k % 2)), (u + 0.33, hb1, F + 1.18), sets.WOOD, (146 - 9 * (k % 3), 108 - 6 * (k % 3), 72), skip='Y')
    for z in (F + 0.25, F + 0.95):
        m.box((a + 0.04, hb1 - 0.056, z), (a + 1.93, hb1 - 0.045, z + 0.07), sets.STEEL, (78, 72, 68), skip='Y')
    cyl(m, a + 0.99, hb1 - 0.075, F + 0.56, F + 0.585, 0.06, colour=(90, 84, 78), sides=8, caps=False)
made(m, 'ar_pm_house')
# A plank landing and a step behind the back door, which the house never had.
m = new_mesh('steps')
for b0, b1, top in ((OB0 - 1.25, OB0, F - 0.17), (OB0 - 1.6, OB0 - 1.25, F - 0.37)):
    m.box((BACK_DOOR[0] - 0.2, b0, GROUND - 0.05), (BACK_DOOR[1] + 0.2, b1, top), 'des_ghotwood1', (176, 156, 136), 1.6, solid=True, skip='z')
# The porch steps of the house can be seen but not walked on, so they get solid boxes of the same size.
for b0, b1, top in ((8.44, 8.74, -2.5), (8.74, 8.99, -2.65), (8.99, 9.24, -2.8)):
    m.solid((12.01, b0, GROUND - 0.05), (13.59, b1, top))
made(m, 'ar_pm_steps').outside = True

# ---------------------------------------------------------------------------------------------- the windows
for name, axis, inner, facing, s, e, z0, z1 in WINDOWS:
    mid = (s + e) / 2
    at = (inner, mid, F) if axis == 0 else (mid, inner, F)
    sets.window(p, L(*at), facing + ANG, width=e - s, sill=z0 - F, height=z1 - z0, wall=0.15, panes=2, frame=(196, 186, 164),
                drapes=None, opening=False)
    outer = {A0: OA0, A1: OA1, B1: OB1}[inner]
    lo, hi = sorted((inner, outer))
    low, high = ((lo, s, z0), (hi, e, z1)) if axis == 0 else ((s, lo, z0), (e, hi, z1))
    p.opening(low, high, axis, ANG)
for door, inner, outer in ((FRONT_DOOR, B1, OB1), (BACK_DOOR, B0, OB0)):
    lo, hi = sorted((inner, outer))
    p.opening((door[0], lo, F), (door[1], hi, F + 2.07), 1, ANG)

# ---------------------------------------------------------------------------------------------- pictures and papers
INK = (40, 30, 24)
# Labels of the stones: two columns of six.
STONES = ('QUARTZ  Apr 51', 'PYRITE  1953', 'GALENA  1955', 'TURQUOISE  58', 'AGATE  1959', 'WIRE GOLD  61',
          'IRON HAT  1963', 'CINNABAR  64', 'SELENITE  67', 'JASPER  1969', 'MALACHITE  71', 'LAST COLOR  73')
sheet = Image.new('RGB', (512, 384), (226, 214, 180))
d = ImageDraw.Draw(sheet)
for i, words in enumerate(STONES):
    x, y = 256 * (i % 2), 64 * (i // 2)
    d.rectangle((x + 3, y + 3, x + 252, y + 60), outline=(150, 128, 92), width=2)
    text(d, (x + 128, y + 32), words, 'Inkfree', 29, (34, 30, 60), 246)
p.texture('pm_labels', sheet.resize((512, 512)))


def claim(number, filed, name):
    form = Image.new('RGB', (256, 320), (230, 218, 184))
    d = ImageDraw.Draw(form)
    d.rectangle((8, 8, 247, 311), outline=(90, 70, 46), width=3)
    text(d, (128, 34), 'NOTICE OF LOCATION', 'timesbd', 20, INK, 236)
    text(d, (128, 60), 'LODE MINING CLAIM', 'times', 19, INK, 232)
    d.line((30, 76, 226, 76), fill=INK, width=2)
    for y, label, value in ((100, 'Claim', name), (138, 'No.', number), (176, 'County', 'Bone'), (214, 'Claimant', 'E. Pruett'), (252, 'Filed', filed)):
        text(d, (22, y), label, 'times', 18, INK, 90, 'lm')
        text(d, (240, y), value, 'Inkfree', 23, (30, 36, 90), 148, 'rm')
        d.line((100, y + 14, 240, y + 14), fill=(140, 120, 90), width=1)
    d.ellipse((24, 268, 64, 308), fill=(214, 148, 124), outline=(146, 44, 34), width=3)
    d.ellipse((29, 273, 59, 303), outline=(146, 44, 34), width=1)
    for y, words in ((282, 'BONE'), (294, 'CO.')):
        text(d, (44, y), words, 'timesbd', 10, (120, 30, 24), 34)
    return form


claims = Image.new('RGB', (768, 320))
for i, (number, filed, name) in enumerate((('1', 'Apr. 9, 1951', 'Lucky Jenny'), ('2', 'June 2, 1956', 'Little Jenny'), ('3', 'Oct. 17, 1962', 'Last Chance'))):
    claims.paste(claim(number, filed, name), (256 * i, 0))
p.texture('pm_claims', claims.resize((1024, 512)))

calendar = Image.new('RGB', (256, 320), (236, 230, 212))
d = ImageDraw.Draw(calendar)
d.rectangle((0, 0, 255, 74), fill=(150, 62, 40))
text(d, (128, 38), 'OCTOBER 1992', 'arialbd', 30, (244, 236, 220), 236)
for i in range(31):
    x, y = 26 + 34 * ((i + 4) % 7), 104 + 40 * ((i + 4) // 7)
    text(d, (x, y), str(i + 1), 'arial', 18, INK, 30)
    if i < 19:
        d.line((x - 11, y - 11, x + 11, y + 11), fill=(40, 40, 110), width=3)
p.texture('pm_calendar', calendar.resize((256, 256)))

# His plan: the town from above, a photo of the game, with his ruled line from the house to the cellar of the saloon.
EYE_PLAN, LOOK_PLAN = (-379.0, 2233.0, 150.0), (-379.0, 2233.3, 41.0)
plan_photo = pictures.photo(EYE_PLAN, LOOK_PLAN, (512, 512), fov=45, old=True, lod=True).convert('RGB')
d = ImageDraw.Draw(plan_photo)
FOCAL = 256 / math.tan(math.radians(45) / 2)
pixel = lambda x, y: (256 + FOCAL * (x - EYE_PLAN[0]) / (EYE_PLAN[2] - 45), 256 - FOCAL * (y - EYE_PLAN[1]) / (EYE_PLAN[2] - 45))
start, along = W(8.6, 1.1, 0)[:2], W(-1.9, 1.1, 0)[:2] - W(8.6, 1.1, 0)[:2]
mine, saloon = pixel(*start), pixel(*(start + 52 * along / np.linalg.norm(along)))   # the saloon is 170 ft on, straight ahead
d.line((*mine, *saloon), fill=(170, 30, 24), width=6)
for at_, words, dx, half in ((mine, 'ME', 62, 40), (saloon, "PEARL'S", -110, 96)):
    d.ellipse((at_[0] - 13, at_[1] - 13, at_[0] + 13, at_[1] + 13), outline=(170, 30, 24), width=6)
    d.rectangle((at_[0] + dx - half, at_[1] - 30, at_[0] + dx + half, at_[1] + 30), fill=(232, 222, 190))
    text(d, (at_[0] + dx, at_[1]), words, 'Inkfree', 48, (150, 24, 20), 2 * half)
p.texture('pm_plan', plan_photo)

# Everything that he wrote in chalk, on one sheet of 1024 x 1024: name -> (box on the sheet, lines, size of the writing).
CHALK = (('begun', (0, 0, 512, 192), ('BEGUN', 'APRIL 3  1951', 'E.P. and JENNY'), 50),
         ('tally', (0, 192, 1024, 448), ("'51  4 oz    '52  11 oz    '55  7 oz", "'58  9 oz    '61  14 oz    '63  2 oz",
                                        "'66  3 oz    '69  1/2 oz    '71  a pinch", "'73  one flake.   '74  NOTHING."), 50),
         ('change', (0, 448, 640, 704), ('MARCH 1974', 'Pearl\'s saloon had a cellar.', 'Shut in 31. Never emptied.'), 48),
         ('arrow', (640, 448, 1024, 640), ('SALOON', '170 FT', '<------'), 54),
         ('seventy', (0, 704, 384, 864), ("AUG '79", '160 FT'), 58),
         ('eighty', (384, 704, 768, 864), ("MAY '86", '149 FT'), 58),
         ('last', (0, 864, 640, 1024), ("AUG '92  136 FT", 'Smells like it.'), 56))
chalk = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(chalk)
rnd = random.Random(8)
for _, (x0, y0, x1, y1), lines, size in CHALK:
    step = (y1 - y0) / len(lines)
    for i, words in enumerate(lines):
        text(d, ((x0 + x1) / 2 + rnd.randint(-8, 8), y0 + step * (i + 0.5)), words, 'Inkfree', size, (238, 236, 224, 255), x1 - x0 - 24)
alpha = np.asarray(chalk, float)
alpha[..., 3] *= 0.75 + 0.25 * np.random.RandomState(3).rand(1024, 1024)
p.texture('pm_chalk', Image.fromarray(alpha.astype(np.uint8), 'RGBA'), plain=True)


rnd = np.random.RandomState(5)
for name, colour, spread in (('pm_quartz', (252, 240, 214), 16), ('pm_gold', (255, 192, 36), 26)):
    grain = np.array(colour) + rnd.randint(-spread, spread // 2, (64, 64, 1))
    p.texture(name, Image.fromarray(np.clip(grain, 0, 255).astype(np.uint8), 'RGB'))


def sheet_of_writing(size, lines):
    page = Image.new('RGB', size, (232, 224, 200))
    d = ImageDraw.Draw(page)
    for i, words in enumerate(lines):
        text(d, (20, 30 + 38 * i), words, 'Inkfree', 24, (32, 34, 70), size[0] - 30, 'lm')
    return page.resize((256, 256))


p.texture('pm_letter', sheet_of_writing((300, 360), ('Dear Earl,', 'Your sister says', 'you are still down', 'that hole. Come to', 'Tucson for the',
                                                     'winter. There is', 'a bed. Bring no', 'rocks.      Ruthie')))
p.texture('pm_weights', sheet_of_writing((360, 300), ('DUST, 1973', 'May    3 grains', 'June    1 grain', 'Aug.    nothing', 'Oct.    one flake',
                                                      'Coffee owed  $4.10')))


def hang(m, texture, axis, at, side, centre, z, width, height, crop=(0, 0, 1, 1), frame=(70, 50, 34), out=0.015):
    """A flat picture on a wall at the coordinate `at` of `axis`, towards `side`, with its middle at `centre` along the wall.
    crop: the part of the texture, from left, top, right, bottom."""
    normal = [0, 0, 0]
    normal[axis] = side
    front = at + side * out
    w, h = width / 2, height / 2
    # Someone who looks at the wall has this direction along the wall on their right.
    right = side if axis == 0 else -side
    point = lambda a, b: (front, centre + right * a, z + b) if axis == 0 else (centre + right * a, front, z + b)
    u0, v0, u1, v1 = crop
    m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.05)
    if frame:
        for a0, a1, b0, b1 in ((-w - 0.025, w + 0.025, h, h + 0.025), (-w - 0.025, w + 0.025, -h - 0.025, -h), (-w - 0.025, -w, -h, h), (w, w + 0.025, -h, h)):
            corners = np.array([point(a, b) for a in (a0, a1) for b in (b0, b1)])
            low, high = corners.min(0), corners.max(0)
            low[axis], high[axis] = sorted((at, front + side * 0.008))
            m.box(low, high, sets.WOOD, frame)


# ---------------------------------------------------------------------------------------------- the back room: stones, scales, claims
back = new_mesh('assay')
m = back
WOODEN = dict(texture=sets.WOOD, colour=(150, 112, 76))
DARKWOOD = dict(texture=sets.WOOD, colour=(104, 76, 52))
ROCKS = ((214, 210, 200), (196, 164, 70), (118, 122, 130), (70, 150, 148), (170, 110, 70), (224, 190, 90),
         (122, 80, 52), (176, 52, 44), (232, 228, 214), (158, 74, 50), (52, 128, 82), (206, 196, 160))


def lump(m, a, b, z, r, colour, seed, texture='des_redrock2'):
    """An uneven stone: two rings of five points and a top, on the point (a, b, z)."""
    rnd = random.Random(seed)
    rings = []
    for high, wide in ((0.0, 0.85), (0.6, 1.0)):
        rings.append([(a + r * wide * rnd.uniform(0.75, 1.15) * math.cos(k * 1.2566), b + r * wide * rnd.uniform(0.75, 1.15) * math.sin(k * 1.2566),
                       z + r * (high * rnd.uniform(0.8, 1.2) if high else 0)) for k in range(5)])
    m.face(rings[0], (0, 0, -1), texture, colour, r * 4)
    top = (a + r * rnd.uniform(-0.2, 0.2), b + r * rnd.uniform(-0.2, 0.2), z + r * 1.15)
    for k in range(5):
        j = (k + 1) % 5
        out = (math.cos(k * 1.2566 + 0.63), math.sin(k * 1.2566 + 0.63), 0.2)
        m.face([rings[0][k], rings[0][j], rings[1][j], rings[1][k]], out, texture, colour, r * 4)
        m.face([rings[1][k], rings[1][j], top], (out[0], out[1], 1.5), texture, colour, r * 4)


# The shelves of stones on the back wall, four on each of three boards, each with its label on the edge of the board.
SA0, SA1 = 9.25, 11.75
for a in (SA0, SA1 - 0.05):
    m.box((a, B0, F), (a + 0.05, B0 + 0.3, F + 1.62), **DARKWOOD)
for level, z in enumerate((F + 0.72, F + 1.12, F + 1.52)):
    m.box((SA0, B0, z - 0.04), (SA1, B0 + 0.32, z), **WOODEN)
    for i in range(4):
        k = level * 4 + i
        a = SA0 + 0.35 + 0.6 * i
        lump(m, a, B0 + 0.16, z, 0.085 + 0.02 * (k % 3), ROCKS[k], k)
        u, v = (k % 2) / 2, (k // 2) / 6
        hang(m, 'pm_labels', 1, B0 + 0.32, 1, a, z - 0.04, 0.44, 0.075, (u, v, u + 0.5, v + 1 / 6), None, 0.004)
m.solid((SA0, B0, F), (SA1, B0 + 0.32, F + 1.75))
# The bench with the gold scales.
BA0, BA1 = 11.95, 13.65
TOPZ = F + 0.76
m.box((BA0, B0, TOPZ - 0.05), (BA1, B0 + 0.62, TOPZ), **WOODEN)
for a in (BA0 + 0.04, BA1 - 0.1):
    for b in (B0 + 0.04, B0 + 0.52):
        m.box((a, b, F), (a + 0.06, b + 0.06, TOPZ - 0.05), skip='zZ', **DARKWOOD)
m.solid((BA0, B0, F), (BA1, B0 + 0.62, TOPZ))
BRASS = (222, 178, 84)
SX, SY = 12.75, B0 + 0.24
m.box((SX - 0.14, SY - 0.09, TOPZ), (SX + 0.14, SY + 0.09, TOPZ + 0.035), **DARKWOOD)
cyl(m, SX, SY, TOPZ + 0.035, TOPZ + 0.42, 0.012, colour=BRASS, sides=6)
m.rod((SX - 0.24, SY, TOPZ + 0.40), (SX + 0.24, SY, TOPZ + 0.385), 0.009, sets.STEEL, BRASS, 6)
m.rod((SX, SY, TOPZ + 0.40), (SX, SY, TOPZ + 0.47), 0.006, sets.STEEL, BRASS, 4)
for side, drop in ((-1, 0.27), (1, 0.29)):
    x, z = SX + side * 0.235, TOPZ + 0.40 - drop
    for k in range(3):
        t = k * 2.094
        m.rod((x, SY, z + drop - 0.005), (x + 0.075 * math.cos(t), SY + 0.075 * math.sin(t), z + 0.015), 0.002, sets.STEEL, BRASS, 3, False)
    m.vessel((x, SY, z), 0.02, 0.07, 0.085, 0.008, BRASS, BRASS if side < 0 else (250, 204, 70), sets.STEEL, sets.WHITE, 8)
for i, (dx, r) in enumerate(((0.0, 0.028), (0.07, 0.022), (0.125, 0.018), (0.17, 0.014))):
    cyl(m, SX + 0.3 + dx, B0 + 0.3, TOPZ, TOPZ + 1.7 * r, r, colour=BRASS, sides=8)
cyl(m, BA0 + 0.2, B0 + 0.2, TOPZ, TOPZ + 0.11, 0.028, sets.WHITE, (224, 188, 72), sides=8)         # the dust in its bottle
cyl(m, BA0 + 0.2, B0 + 0.2, TOPZ + 0.11, TOPZ + 0.14, 0.018, sets.WOOD, (120, 90, 60), sides=8)
cyl(m, BA0 + 0.32, B0 + 0.42, TOPZ, TOPZ + 0.02, 0.05, colour=(60, 56, 52), sides=10)               # his glass
m.rod((BA0 + 0.36, B0 + 0.45, TOPZ + 0.01), (BA0 + 0.46, B0 + 0.52, TOPZ + 0.01), 0.011, **DARKWOOD, sides=5)
# Each page reads upright from where he sits or stands: the corners are its bottom left, bottom right, top right and top left.
PAGE = [(0, 1), (1, 1), (1, 0), (0, 0)]
m.face([(BA0 + 0.7, B0 + 0.6, TOPZ + 0.004), (BA0 + 0.42, B0 + 0.6, TOPZ + 0.004), (BA0 + 0.42, B0 + 0.36, TOPZ + 0.004),
        (BA0 + 0.7, B0 + 0.36, TOPZ + 0.004)], (0, 0, 1), 'pm_weights', uv=PAGE, light=1.05)
m.rod((BA0 + 0.9, B0 + 0.34, TOPZ + 0.012), (BA0 + 1.02, B0 + 0.46, TOPZ + 0.012), 0.005, sets.STEEL, (190, 150, 60), 4)
# The claims above the bench.
for i in range(3):
    hang(m, 'pm_claims', 1, B0, 1, 12.22 + 0.52 * i, F + 1.62, 0.4, 0.5, (i / 3, 0, (i + 1) / 3, 1))
# Gold pans on nails on the east wall, and the tools in the corner.
for i, (b, z) in enumerate(((0.1, F + 1.55), (0.6, F + 1.2))):
    m.rod((A1 - 0.005, b, z), (A1 - 0.085, b, z), 0.19, sets.STEEL, (112, 100, 92), 12, False, 0.23, True)
    m.face([(A1 - 0.008, b + 0.19 * math.cos(k * math.pi / 6), z + 0.19 * math.sin(k * math.pi / 6)) for k in range(12)], (-1, 0, 0),
           sets.STEEL, (92, 82, 76))
    m.rod((A1, b, z + 0.23), (A1 - 0.1, b, z + 0.23), 0.008, sets.STEEL, (60, 58, 56), 4)


def pick(m, a, b, z, to_a, to_b, high):
    """A pick that leans: its head on the floor or the wall."""
    top = (a + to_a, b + to_b, z + high)
    m.rod((a, b, z), top, 0.022, sets.WOOD, (170, 128, 86), 6)
    across = np.cross((to_a, to_b, high), (to_a, to_b, 0))
    across = across / np.linalg.norm(across) * 0.25
    for s in (-1, 1):
        m.rod(top, tuple(np.array(top) + s * across - (0, 0, 0.06)), 0.028, sets.STEEL, (92, 90, 90), 5, True, 0.004)


def shovel(m, a, b, z, to_a, to_b, high):
    top = np.array((a + to_a, b + to_b, z + high))
    base = np.array((a, b, z + 0.28))
    m.rod(tuple(base), tuple(top), 0.019, sets.WOOD, (176, 134, 90), 6)
    m.rod(tuple(top - (0.06, 0.06, 0)), tuple(top + (0.06, 0.06, 0)), 0.019, sets.WOOD, (150, 110, 74), 6)
    for side in (1, -1):
        m.face([(a - 0.11, b - 0.02, z + 0.02), (a + 0.11, b - 0.02, z + 0.02), (a + 0.09, b, z + 0.30), (a - 0.09, b, z + 0.30)],
               (0, side, 0), sets.STEEL, (98, 94, 92))


shovel(m, 16.45, B0 + 0.2, F, 0.0, -0.17, 1.28)
pick(m, 16.55, B0 + 0.55, F, 0.3, 0.0, 0.92)
# Sacks of ore under the west window.
for a, b, high in ((9.3, -1.9, 0.5), (9.33, -1.4, 0.4)):
    cyl(m, a, b, F, F + high * 0.6, 0.21, sets.WHITE, (160, 132, 90), 9, 0.23)
    cyl(m, a, b, F + high * 0.6, F + high, 0.23, sets.WHITE, (170, 142, 98), 9, 0.07)
    cyl(m, a, b, F + high, F + high + 0.09, 0.05, sets.WHITE, (150, 122, 84), 7, 0.1)
    m.solid((a - 0.22, b - 0.22, F), (a + 0.22, b + 0.22, F + high))
made(m, 'ar_pm_assay')

# ---------------------------------------------------------------------------------------------- the front room
home = new_mesh('home')
m = home
# His iron bed against the wall between the rooms, the head at the east wall.
MA0, MA1, MB0, MB1 = 14.75, 16.85, 1.47, 2.47
IRON = (62, 58, 56)
for a, high in ((MA0, 0.78), (MA1, 1.08)):
    for b in (MB0, MB1):
        cyl(m, a, b, F, F + high, 0.025, colour=IRON, sides=6)
    for z in (F + high - 0.03, F + 0.34):
        m.rod((a, MB0, z), (a, MB1, z), 0.018, sets.STEEL, IRON, 6)
    for k in range(1, 4):
        cyl(m, a, MB0 + 0.25 * k, F + 0.34, F + high - 0.03, 0.009, colour=IRON, sides=4, caps=False)
m.box((MA0 + 0.03, MB0, F + 0.3), (MA1 - 0.03, MB1, F + 0.36), sets.STEEL, IRON)
m.box((MA0 + 0.05, MB0 + 0.02, F + 0.36), (MA1 - 0.05, MB1 - 0.02, F + 0.52), sets.WHITE, (206, 198, 176))
m.box((MA0 + 0.04, MB0 + 0.0, F + 0.50), (MA1 - 0.62, MB1 + 0.015, F + 0.565), sets.WHITE, (126, 62, 46))
for a in (MA0 + 0.3, MA0 + 0.95):
    m.box((a, MB0 - 0.002, F + 0.566), (a + 0.09, MB1 + 0.017, F + 0.568), sets.WHITE, (196, 164, 112), skip='z')
m.box((MA1 - 0.48, MB0 + 0.14, F + 0.52), (MA1 - 0.1, MB1 - 0.14, F + 0.63), sets.WHITE, (228, 222, 204))
m.solid((MA0 - 0.03, MB0 - 0.02, F), (MA1 + 0.03, MB1 + 0.03, F + 0.62))
# A crate beside the bed with the lamp and his glasses.
m.box((16.45, 2.72, F), (16.88, 3.2, F + 0.52), sets.WOOD, (156, 118, 78), solid=True)
for z in (F + 0.14, F + 0.34):
    m.box((16.444, 2.74, z), (16.45, 3.18, z + 0.03), sets.WOOD, (90, 66, 44), skip='X')
cyl(m, 16.68, 2.96, F + 0.52, F + 0.57, 0.075, colour=(150, 112, 60))
cyl(m, 16.68, 2.96, F + 0.57, F + 0.72, 0.045, sets.WHITE, (250, 226, 160), 8, 0.03)
cyl(m, 16.68, 2.96, F + 0.72, F + 0.76, 0.034, colour=(120, 90, 50))
# The round iron stove with its pipe, and the wood box beside it.
KA, KB = 14.35, 5.62
STOVE = (58, 52, 50)
for t in range(4):
    cyl(m, KA + 0.2 * math.cos(t * 1.571 + 0.785), KB + 0.2 * math.sin(t * 1.571 + 0.785), F + 0.02, F + 0.14, 0.022, colour=STOVE, sides=5)
m.box((KA - 0.48, KB - 0.5, F), (KA + 0.48, B1, F + 0.02), sets.STEEL, (132, 126, 118))             # the sheet under it
cyl(m, KA, KB, F + 0.14, F + 0.3, 0.24, colour=STOVE, sides=12, end_radius=0.29)
cyl(m, KA, KB, F + 0.3, F + 0.66, 0.29, colour=STOVE, sides=12)
cyl(m, KA, KB, F + 0.66, F + 0.78, 0.29, colour=STOVE, sides=12, end_radius=0.2)
cyl(m, KA, KB, F + 0.78, F + 0.81, 0.25, colour=(90, 84, 80), sides=12)
cyl(m, KA, KB + 0.04, F + 0.81, C, 0.07, colour=STOVE, sides=8, caps=False)
m.box((KA - 0.1, KB - 0.3, F + 0.36), (KA + 0.1, KB - 0.27, F + 0.56), sets.STEEL, (96, 88, 82), skip='Y')
m.box((KA - 0.06, KB - 0.306, F + 0.4), (KA + 0.06, KB - 0.3, F + 0.44), sets.WHITE, (255, 130, 36), skip='Y', light=1.3)
cyl(m, KA - 0.06, KB - 0.05, F + 0.81, F + 0.98, 0.1, colour=(70, 84, 110), sides=10, end_radius=0.085)   # the coffee pot
m.rod((KA - 0.15, KB - 0.05, F + 0.87), (KA - 0.22, KB - 0.05, F + 0.99), 0.014, sets.STEEL, (70, 84, 110), 5)
m.solid((KA - 0.3, KB - 0.3, F), (KA + 0.3, B1, F + 1.0))
m.box((15.05, 5.72, F), (15.65, 6.2, F + 0.3), sets.WOOD, (132, 98, 66), solid=True)
for i in range(3):
    for j in range(2):
        m.rod((15.08, 5.82 + 0.13 * i + 0.05 * j, F + 0.29 + 0.1 * j), (15.6, 5.82 + 0.13 * i + 0.05 * j, F + 0.29 + 0.1 * j), 0.062,
              sets.WOOD, (176 - 12 * i, 130 - 8 * i, 88), 6)
# The table with his plate, tin cup, beans and the paper.
TA, TB = 11.0, 3.95
m.box((TA - 0.38, TB - 0.5, F + 0.69), (TA + 0.38, TB + 0.5, F + 0.74), sets.WOOD, (164, 122, 82))
for a in (TA - 0.33, TA + 0.27):
    for b in (TB - 0.45, TB + 0.39):
        m.box((a, b, F), (a + 0.06, b + 0.06, F + 0.69), skip='zZ', **DARKWOOD)
m.solid((TA - 0.38, TB - 0.5, F), (TA + 0.38, TB + 0.5, F + 0.74))
for a in (TA - 0.19, ):
    cyl(m, a, TB, F + 0.74, F + 0.755, 0.12, sets.WHITE, (214, 210, 196), 12)
    m.vessel((a + 0.02, TB + 0.24, F + 0.74), 0.09, 0.04, 0.043, 0.07, (186, 190, 196), (70, 44, 28), sets.STEEL, sets.WHITE, 8)
    m.rod((a - 0.02, TB - 0.17, F + 0.745), (a + 0.14, TB - 0.17, F + 0.745), 0.006, sets.STEEL, (190, 192, 196), 4)
cyl(m, TA + 0.12, TB + 0.28, F + 0.74, F + 0.85, 0.045, sets.WHITE, (176, 70, 44), 10)
cyl(m, TA + 0.12, TB + 0.28, F + 0.85, F + 0.857, 0.047, colour=(200, 200, 204), sides=10)
m.face([(TA + 0.02, TB - 0.02, F + 0.743), (TA + 0.02, TB - 0.38, F + 0.743), (TA + 0.32, TB - 0.38, F + 0.743),
        (TA + 0.32, TB - 0.02, F + 0.743)], (0, 0, 1), 'pm_letter', uv=PAGE, light=1.05)
labels = Image.new('RGB', (256, 384), (236, 226, 196))
d = ImageDraw.Draw(labels)
for i, words in enumerate(('BEANS', 'PEAS', 'COFFEE', 'SALT', 'OATS', 'LARD')):
    d.rectangle((0, 64 * i, 255, 64 * i + 63), outline=(130, 50, 40), width=6)
    text(d, (128, 64 * i + 32), words, 'arialbd', 40, (60, 30, 24), 236)
p.texture('pm_tins', labels.resize((256, 512)))
# A dry sink against the wall between the rooms: basin, jug, and a shelf of tins and cups over it.
NA0, NA1 = 11.55, 12.95
m.box((NA0, PART[1], F), (NA1, PART[1] + 0.5, F + 0.82), sets.WOOD, (150, 112, 76), skip='zZ', solid=True)
m.box((NA0 - 0.03, PART[1], F + 0.82), (NA1 + 0.03, PART[1] + 0.54, F + 0.86), sets.WOOD, (110, 80, 54))
for a in (NA0 + 0.06, NA0 + 0.74):
    m.box((a, PART[1] + 0.5, F + 0.1), (a + 0.6, PART[1] + 0.514, F + 0.74), sets.WOOD, (130, 96, 64), skip='y')
    m.box((a + 0.5, PART[1] + 0.514, F + 0.44), (a + 0.54, PART[1] + 0.53, F + 0.48), sets.STEEL, (70, 66, 60), skip='y')
m.vessel((NA0 + 0.4, PART[1] + 0.27, F + 0.86), 0.11, 0.14, 0.2, 0.06, (214, 214, 208), (120, 146, 156), sets.WHITE, sets.WHITE)
cyl(m, NA0 + 0.85, PART[1] + 0.22, F + 0.86, F + 1.12, 0.09, sets.WHITE, (208, 204, 190), 10, 0.06)
m.rod((NA0 + 0.92, PART[1] + 0.22, F + 1.08), (NA0 + 0.98, PART[1] + 0.22, F + 0.95), 0.012, sets.WHITE, (208, 204, 190), 5)
m.box((NA0, PART[1], F + 1.45), (NA1, PART[1] + 0.22, F + 1.48), **WOODEN)
for i, (kind, colour) in enumerate((('tin', (176, 60, 44)), ('tin', (64, 110, 82)), ('jar', (170, 130, 70)), ('tin', (190, 188, 180)),
                                    ('jar', (206, 190, 140)), ('tin', (176, 60, 44)))):
    a = NA0 + 0.14 + 0.22 * i
    cyl(m, a, PART[1] + 0.11, F + 1.48, F + 1.48 + (0.13 if kind == 'tin' else 0.18), 0.055, sets.WHITE, colour, 9)
    k = i / 6
    m.face([(a + 0.042, PART[1] + 0.168, F + 1.505), (a - 0.042, PART[1] + 0.168, F + 1.505), (a - 0.042, PART[1] + 0.168, F + 1.575),
            (a + 0.042, PART[1] + 0.168, F + 1.575)], (0, 1, 0), 'pm_tins', uv=[(0, k + 1 / 6), (1, k + 1 / 6), (1, k), (0, k)], light=1.05)
    cyl(m, a, PART[1] + 0.11, F + (1.61 if kind == 'tin' else 1.66), F + (1.618 if kind == 'tin' else 1.69), 0.052, colour=(190, 190, 186), sides=9)
# A trunk under the small front window, the coat and hat on their pegs, the calendar, and a rag rug.
m.box((9.05, 5.5, F), (9.6, 6.18, F + 0.45), sets.WOOD, (112, 72, 46), solid=True)
for b in (5.62, 6.0):
    m.box((9.044, b, F), (9.606, b + 0.06, F + 0.456), sets.STEEL, (80, 74, 68))
m.box((9.6, 5.8, F + 0.28), (9.615, 5.88, F + 0.36), sets.STEEL, (170, 140, 80), skip='x')
for a in (13.15, 13.45, 13.75):
    m.rod((a, B1, F + 1.68), (a, B1 - 0.09, F + 1.7), 0.014, sets.STEEL, (60, 56, 52), 5)
# His canvas coat: narrow at the peg, wide at the hem, with the two sleeves hanging beside it.
COAT, C_AT = ('des_dirt1', (112, 82, 56)), 13.15
outline_ = ((-0.05, 1.70), (-0.17, 1.55), (-0.15, 1.25), (-0.21, 0.80), (0.0, 0.84), (0.21, 0.78), (0.15, 1.25), (0.17, 1.55), (0.05, 1.70))
front = [(C_AT + a, B1 - 0.085, F + z) for a, z in outline_]
m.face(front, (0, -1, 0), *COAT, 0.6)
for (a0, z0), (a1, z1) in zip(outline_, outline_[1:]):
    m.face([(C_AT + a0, B1 - 0.085, F + z0), (C_AT + a1, B1 - 0.085, F + z1), (C_AT + a1, B1 - 0.01, F + z1), (C_AT + a0, B1 - 0.01, F + z0)],
           (-(z1 - z0), 0, a1 - a0), *COAT, 0.6)
for side in (-1, 1):
    m.rod((C_AT + side * 0.15, B1 - 0.08, F + 1.55), (C_AT + side * 0.23, B1 - 0.08, F + 0.98), 0.055, 'des_dirt1', (98, 70, 48), 7, True, 0.042)
m.rod((C_AT, B1 - 0.09, F + 1.68), (C_AT, B1 - 0.092, F + 0.84), 0.006, sets.STEEL, (70, 60, 46), 4)
m.rod((13.6, B1 - 0.09, F + 1.69), (13.6, B1 - 0.075, F + 1.69), 0.19, 'des_dirt1', (132, 98, 62), 12)        # the hat
m.rod((13.6, B1 - 0.09, F + 1.69), (13.6, B1 - 0.17, F + 1.69), 0.1, 'des_dirt1', (112, 80, 50), 10, True, 0.08)
hang(m, 'pm_calendar', 0, A0, 1, 2.6, F + 1.55, 0.34, 0.43, frame=None)
for k, colour in enumerate(((132, 66, 48), (176, 146, 100), (86, 96, 88), (132, 66, 48))):
    inset = 0.11 * k
    flat(m, 12.4 + inset, 3.0 + inset, 14.2 - inset, 4.4 - inset, F + 0.004 + 0.002 * k, 1, sets.WHITE, colour)
made(m, 'ar_pm_home')


def game(number, a, b, z, yaw=0):
    """A model of the game with the middle of its footprint at (a, b) and its lowest point at z. yaw: degrees counter-clockwise from the
    direction of the model, in the frame of the house."""
    thing = p.add(number, L(a, b, z))
    thing.rows = sets.turn(yaw + ANG) @ house.rows
    v = np.vstack([q.v for q in thing.parts]) @ sets.turn(yaw)
    low, high = v.min(0), v.max(0)
    thing.position = W(a - (low[0] + high[0]) / 2, b - (low[1] + high[1]) / 2, z - low[2])
    return thing


# The fronts of the dining chair 1811 are at -x, and that of the rocking chair 2096 at -y.
game(1811, TA - 0.66, TB, F, yaw=180)
game(1811, 13.5, B0 + 1.1, F, yaw=60)             # pushed back from the scales
game(2096, 14.35, 4.35, F, yaw=180)              # by the stove
for a, b in ((12.1, 3.7), (15.2, 4.0), (10.6, -1.3), (14.9, -1.3)):
    lamps = new_mesh('lamp')
    cyl(lamps, a, b, C - 0.42, C, 0.008, colour=(40, 40, 42), sides=4, caps=False)
    lamps.rod((a, b, C - 0.6), (a, b, C - 0.42), 0.21, sets.WHITE, (96, 120, 96), 12, False, 0.07, True)
    lamps.face([(a + 0.18 * math.cos(k * math.pi / 6), b + 0.18 * math.sin(k * math.pi / 6), C - 0.57) for k in range(12)], (0, 0, -1),
               sets.WHITE, (255, 236, 180), light=1.38)
    made(lamps)

# ---------------------------------------------------------------------------------------------- the mine: the rock
# The open space in plan: (from a, from b, to a, to b). The rock is built around the union of these.
ROOMS = {
    'shaft': (10.66, SHAFT_B[0], STAIR_TOP, SHAFT_B[1]),
    'foot': (8.6, -0.25, 10.66, 2.6),
    'gallery': (8.6, 2.6, 10.66, 8.6),
    'vein': (10.66, 6.4, 15.2, 8.6),
    'drip': (6.6, 4.0, 8.6, 6.4),
    'straight': (-0.4, 0.45, 8.6, 1.75),
    'end': (-1.9, -0.25, -0.4, 2.25),
}
# Walls that stay flat, because he wrote on them: (axis of the wall, its coordinate, from, to).
FLAT = ((0, 8.6, 2.6, 4.0), (1, 8.6, 10.66, 14.0), (0, 10.66, 3.0, 6.4), (0, 8.6, 1.75, 2.6), (1, 1.75, 4.7, 6.3), (1, 1.75, 1.4, 3.0), (0, 6.6, 4.4, 5.7),
        (0, -1.9, -0.25, 2.25), (1, SHAFT_B[0], 10.66, STAIR_TOP), (1, SHAFT_B[1], 10.66, STAIR_TOP), (0, STAIR_TOP, SHAFT_B[0], SHAFT_B[1]))


def lines(axis):
    edges = sorted({r[i] for r in ROOMS.values() for i in (axis, axis + 2)} | ({HOLE[0]} if axis == 0 else set()))
    out = [edges[0]]
    for s, e in zip(edges, edges[1:]):
        out += [float(v) for _, v in pieces(s, e, 0.55)]
    return out


GA, GB = lines(0), lines(1)


def room_of(i, j):
    """The open cell (i, j) of the grid: the name of its room, or None for rock."""
    if not (0 <= i < len(GA) - 1 and 0 <= j < len(GB) - 1):
        return None
    a, b = (GA[i] + GA[i + 1]) / 2, (GB[j] + GB[j + 1]) / 2
    return next((n for n, r in ROOMS.items() if r[0] < a < r[2] and r[1] < b < r[3]), None)


CELLS = {(i, j): room_of(i, j) for i in range(len(GA) - 1) for j in range(len(GB) - 1) if room_of(i, j)}
LEVELS = (FC, FC + 0.7, FC + 1.45, FC + 2.1, CC)


def noise(*key):
    return random.Random(hash(tuple(int(round(v * 1000)) for v in key))).random()


def corner(i, j, k):
    """The point of the rock at the grid corner (i, j) and the height level k. Every face uses these, so the rock closes without gaps.
    The points move away from the open space, never into it, except above the heads."""
    a, b, z = GA[i], GB[j], LEVELS[k]
    around = [(i - 1, j - 1), (i, j - 1), (i - 1, j), (i, j)]
    centres = lambda cells: np.mean([((GA[c[0]] + GA[c[0] + 1]) / 2 if 0 <= c[0] < len(GA) - 1 else a + np.sign(c[0] - i + 0.5),
                                      (GB[c[1]] + GB[c[1] + 1]) / 2 if 0 <= c[1] < len(GB) - 1 else b + np.sign(c[1] - j + 0.5)) for c in cells], 0)
    shut, open_ = [c for c in around if c not in CELLS], [c for c in around if c in CELLS]
    if not shut:                                 # in the middle of the floor or of the ceiling
        return np.array((a, b, z + (0.13 * noise(a, b, 7) - 0.02 if k == len(LEVELS) - 1 else 0)))
    out = np.array((np.sign((centres(shut) - (a, b))[0]) if abs((centres(shut) - (a, b))[0]) > 0.12 else 0,
                    np.sign((centres(shut) - (a, b))[1]) if abs((centres(shut) - (a, b))[1]) > 0.12 else 0), float)
    for axis, value, s, e in FLAT:
        here, along = (a, b) if axis == 0 else (b, a)
        if abs(here - value) < 0.01 and s - 0.01 <= along <= e + 0.01:
            return np.array((a, b, z))
    n = np.linalg.norm(out)
    out = out / n if n else out
    move = (0.02, 0.05, 0.04, 0.03, 0.0)[k] + (0.16, 0.24, 0.24, 0.16, 0.1)[k] * noise(a, b, z)
    if k == len(LEVELS) - 1:
        move -= 0.2                              # the roof comes in over the walls, like a vault
        z -= 0.04 + 0.12 * noise(a, b, 3)
    elif k:
        z += 0.18 * (noise(a, b, z, 1) - 0.5)
    return np.array((a + out[0] * move, b + out[1] * move, z))


def rock_face(m, points, uv, texture, colour):
    """Two triangles of rock, each flat. They are seen from the side from which the points run counter-clockwise."""
    for tri in ((0, 1, 2), (0, 2, 3)):
        q = [points[k] for k in tri]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(n) < 1e-6:
            continue
        m.face(q, n, texture, colour, uv=[uv[k] for k in tri])


mine_rock = new_mesh('mine')
m = mine_rock
TOPK = len(LEVELS) - 1
for (i, j), room in CELLS.items():
    q = [corner(i, j, 0), corner(i + 1, j, 0), corner(i + 1, j + 1, 0), corner(i, j + 1, 0)]
    rock_face(m, q, [(v[0] / 1.7, v[1] / 1.7) for v in q], 'des_dirt1', (178, 146, 122))
    if not (room == 'shaft' and (GA[i] + GA[i + 1]) / 2 > HOLE[0]):
        q = [corner(i, j, TOPK), corner(i, j + 1, TOPK), corner(i + 1, j + 1, TOPK), corner(i + 1, j, TOPK)]
        rock_face(m, q, [(v[0] / 1.9, v[1] / 1.9) for v in q], 'des_redrock1', (176, 150, 132))
    # The two ends of each wall of the cell, from right to left for someone in the cell who looks at it.
    for (di, dj), ends in (((-1, 0), ((i, j), (i, j + 1))), ((1, 0), ((i + 1, j + 1), (i + 1, j))),
                           ((0, -1), ((i + 1, j), (i, j))), ((0, 1), ((i, j + 1), (i + 1, j + 1)))):
        if (i + di, j + dj) in CELLS:
            continue
        for k in range(TOPK):
            q = [corner(*ends[0], k), corner(*ends[1], k), corner(*ends[1], k + 1), corner(*ends[0], k + 1)]
            u = lambda v: (v[1] if di else v[0]) / 1.8
            planks = room == 'shaft'
            rock_face(m, q, [(u(v), -v[2] / 1.8) for v in q], 'des_woodslats1' if planks else 'des_redrock1',
                      (170, 140, 112) if planks else (206, 182, 160))
        # A box of collision behind each piece of wall.
        a0, a1, b0, b1 = GA[i], GA[i + 1], GB[j], GB[j + 1]
        if di:
            x = a0 if di < 0 else a1
            m.solid((min(x, x + 0.14 * di), b0 - 0.02, FC - 0.1), (max(x, x + 0.14 * di), b1 + 0.02, CC + 0.05))
        else:
            y = b0 if dj < 0 else b1
            m.solid((a0 - 0.02, min(y, y + 0.14 * dj), FC - 0.1), (a1 + 0.02, max(y, y + 0.14 * dj), CC + 0.05))
# Floor and roof of collision, in runs along a.
for j in range(len(GB) - 1):
    run = []
    for i in range(len(GA)):
        if (i, j) in CELLS:
            run.append(i)
        elif run:
            m.solid((GA[run[0]], GB[j], FC - 0.25), (GA[run[-1] + 1], GB[j + 1], FC))
            roof = min(GA[run[-1] + 1], HOLE[0]) if CELLS[run[-1], j] == 'shaft' else GA[run[-1] + 1]
            if roof > GA[run[0]]:
                m.solid((GA[run[0]], GB[j], CC), (roof, GB[j + 1], CC + 0.08))
            run = []
# The sides of the shaft above the roof of the mine, up to the floor of the house.
PLANKS = dict(texture='des_woodslats1', colour=(150, 122, 98), tile=1.8)
ga = [v for v in GA if HOLE[0] - 1e-3 <= v <= HOLE[2] + 1e-3]
for b, side in ((SHAFT_B[0], 1), (SHAFT_B[1], -1)):
    for s, e in zip(ga, ga[1:]):
        upright(m, 1, b, s, e, CC, F, side, most=9, **PLANKS)
    lo, hi = sorted((b, b - side * 0.12))
    m.solid((HOLE[0], lo, CC), (HOLE[2], hi, F - 0.08))
gb = [v for v in GB if SHAFT_B[0] - 1e-3 <= v <= SHAFT_B[1] + 1e-3]
for a, side in ((HOLE[0], 1), (HOLE[2], -1)):
    for s, e in zip(gb, gb[1:]):
        upright(m, 0, a, s, e, CC, F, side, most=9, **PLANKS)
    lo, hi = sorted((a, a - side * 0.1))
    m.solid((lo, SHAFT_B[0], CC), (hi, SHAFT_B[1], F - 0.08))

# The stair: thick plank steps on two beams, filled underneath with rock.
for n in range(RISERS - 1):
    a1, a0, z = STAIR_TOP - n * TREAD, STAIR_TOP - (n + 1) * TREAD, F - (n + 1) * RISE
    m.box((a0, SHAFT_B[0], z - 0.06), (a1, SHAFT_B[1], z), sets.WOOD, (154, 116, 80), 0.9, skip='yY')
    m.face([(a0, SHAFT_B[0], z - RISE), (a0, SHAFT_B[1], z - RISE), (a0, SHAFT_B[1], z - 0.06), (a0, SHAFT_B[0], z - 0.06)], (-1, 0, 0),
           'des_redrock1', (110, 92, 80), 1.0)
    m.solid((a0, SHAFT_B[0], FC), (a1, SHAFT_B[1], z))

# Timber sets that hold the roof: two posts and a cap. (axis along which the set stands, coordinate, from, to)
TIMBER = dict(texture=sets.WOOD, colour=(134, 100, 68))
for axis, at, s, e, sturdy in ((1, 2.75, 8.6, 10.66, True), (1, 6.3, 8.6, 10.66, True), (0, 11.3, 6.4, 8.6, True), (0, 13.6, 6.4, 8.6, True),
                               (0, 8.2, 0.45, 1.75, False), (0, 3.9, 0.45, 1.75, False), (0, 0.4, 0.45, 1.75, False)):
    w = 0.075 if sturdy else 0.055
    for x in (s, e - 2 * w):
        low, high = ((x, at - w, FC), (x + 2 * w, at + w, FC + 2.16)) if axis == 1 else ((at - w, x, FC), (at + w, x + 2 * w, FC + 2.16))
        m.box(low, high, solid=True, skip='z', **TIMBER)
    low, high = ((s - 0.08, at - w - 0.02, FC + 2.16), (e + 0.08, at + w + 0.02, FC + 2.3)) if axis == 1 else \
                ((at - w - 0.02, s - 0.08, FC + 2.16), (at + w + 0.02, e + 0.08, FC + 2.3))
    m.box(low, high, **TIMBER)

# The rail: from the face of the vein along the gallery to a plate at the corner, and from there towards the stair.
RUST = (126, 92, 70)


def track(a0, b0, a1, b1):
    along = np.array((a1 - a0, b1 - b0), float)
    length = np.linalg.norm(along)
    along /= length
    across = np.array((-along[1], along[0]))
    for s in (-0.23, 0.23):
        m.rod((a0 + across[0] * s, b0 + across[1] * s, FC + 0.055), (a1 + across[0] * s, b1 + across[1] * s, FC + 0.055), 0.018, sets.STEEL, RUST, 4)
    for t in np.arange(0.15, length, 0.55):
        c = np.array((a0, b0)) + along * t
        ends = (c - across * 0.34, c + across * 0.34)
        lo, hi = np.minimum(*ends) - np.abs(along) * 0.06, np.maximum(*ends) + np.abs(along) * 0.06
        m.box((lo[0], lo[1], FC), (hi[0], hi[1], FC + 0.035), sets.WOOD, (108, 80, 56), skip='z')


track(14.75, 7.15, 9.95, 7.15)
track(9.45, 6.65, 9.45, 2.9)
cyl(m, 9.45, 7.15, FC, FC + 0.03, 0.46, 'des_dirt1', (100, 72, 58), 14)
# The ore cart at the face, open on top.
CA, CB = 13.95, 7.15
TUB = (116, 90, 76)
low_, high_ = [(CA - 0.34, CB - 0.24), (CA + 0.34, CB - 0.24), (CA + 0.34, CB + 0.24), (CA - 0.34, CB + 0.24)], \
    [(CA - 0.46, CB - 0.34), (CA + 0.46, CB - 0.34), (CA + 0.46, CB + 0.34), (CA - 0.46, CB + 0.34)]
for k in range(4):
    j = (k + 1) % 4
    q = [(*low_[k], FC + 0.3), (*low_[j], FC + 0.3), (*high_[j], FC + 0.78), (*high_[k], FC + 0.78)]
    out = np.array(((low_[k][0] + low_[j][0]) / 2 - CA, (low_[k][1] + low_[j][1]) / 2 - CB, 0))
    m.face(q, out, sets.STEEL, TUB)
    m.face(q, -out, sets.STEEL, (84, 66, 56))
    m.rod((*high_[k], FC + 0.78), (*high_[j], FC + 0.78), 0.022, sets.STEEL, (90, 70, 60), 5)
flat(m, CA - 0.34, CB - 0.24, CA + 0.34, CB + 0.24, FC + 0.3, 1, sets.STEEL, (70, 56, 48))
for x, y in ((CA - 0.2, CB - 0.1), (CA + 0.12, CB + 0.08), (CA + 0.22, CB - 0.12), (CA - 0.08, CB + 0.12), (CA, CB - 0.06)):
    lump(m, x, y, FC + 0.52, 0.17, (196, 170, 150), x * 10 + y)
flat(m, CA - 0.4, CB - 0.29, CA + 0.4, CB + 0.29, FC + 0.54, 1, 'des_redrock2', (150, 124, 108))
for x in (CA - 0.24, CA + 0.24):
    for y in (CB - 0.29, CB + 0.23):
        m.rod((x, y, FC + 0.16), (x, y + 0.06, FC + 0.16), 0.11, sets.STEEL, (72, 66, 62), 10)
    m.box((x - 0.04, CB - 0.23, FC + 0.14), (x + 0.04, CB + 0.23, FC + 0.3), sets.STEEL, (72, 66, 62))
m.solid((CA - 0.46, CB - 0.34, FC), (CA + 0.46, CB + 0.34, FC + 0.8))

# The vein in the face at the end of the old workings: white quartz with gold in it, and what broke off it on the ground.
rnd = random.Random(12)
spine = [(6.75, 0.55), (7.1, 0.85), (7.3, 1.2), (7.75, 1.4), (7.95, 1.75), (8.35, 2.05)]
widths = (0.04, 0.08, 0.12, 0.09, 0.11, 0.04)
VEIN_A = 15.2
vein_from = len(m.v)


def fleck(a, b, z, r):
    m.face([(a, b - r, z), (a, b, z - r * 0.7), (a, b + r, z), (a, b, z + r * 0.7)], (-1, 0, 0), 'pm_gold', light=1.2)


for (b0, z0), (b1, z1), w0, w1 in zip(spine, spine[1:], widths, widths[1:]):
    q = [(VEIN_A - 0.012, b0, FC + z0 - w0), (VEIN_A - 0.012, b1, FC + z1 - w1), (VEIN_A - 0.012, b1, FC + z1 + w1),
         (VEIN_A - 0.012, b0, FC + z0 + w0)]
    m.face(q, (-1, 0, 0), 'pm_quartz', tile=0.5)
    for k in range(3):
        u = (k + rnd.random()) / 3
        w = w0 + (w1 - w0) * u
        lump(m, VEIN_A - 0.03, b0 + (b1 - b0) * u, FC + z0 + (z1 - z0) * u + rnd.uniform(-0.6, 0.3) * w, 0.025 + 0.3 * w,
             (255, 255, 255), b0 * 37 + k, 'pm_quartz')
    for k in range(8):                           # a ragged edge
        u, side = (k // 2 + rnd.random()) / 4, 1 if k % 2 else -1
        lump(m, VEIN_A - 0.01, b0 + (b1 - b0) * u, FC + z0 + (z1 - z0) * u + side * (w0 + (w1 - w0) * u) - 0.02, rnd.uniform(0.018, 0.05),
             (232, 214, 196), b0 * 91 + k, 'pm_quartz')
    for k in range(7):                           # the gold, in front of the lumps of quartz
        u = rnd.random()
        fleck(VEIN_A - 0.13, b0 + (b1 - b0) * u, FC + z0 + (z1 - z0) * u + rnd.uniform(-0.75, 0.75) * (w0 + (w1 - w0) * u),
              rnd.uniform(0.018, 0.036))
for k in range(16):
    a, b = rnd.uniform(14.72, 15.08), rnd.uniform(6.95, 8.05)
    if k % 3:
        lump(m, a, b, FC, rnd.uniform(0.018, 0.04), (255, 255, 255), 70 + k, 'pm_quartz')
    else:
        lump(m, a, b, FC, rnd.uniform(0.016, 0.026), (255, 255, 255), 70 + k, 'pm_gold')
vein_to = len(m.v)
pick(m, 14.6, 8.1, FC, 0.42, 0.1, 0.9)
for k, (x, y, r) in enumerate(((14.9, 6.62, 0.17), (14.6, 6.55, 0.1), (14.95, 6.95, 0.09), (14.85, 8.35, 0.16), (11.0, 8.4, 0.14),
                               (8.75, 8.4, 0.18), (8.85, 2.75, 0.08), (-1.7, 2.05, 0.2), (-1.6, 0.15, 0.13), (-1.35, 2.1, 0.11))):
    lump(m, x, y, FC, r, (200, 172, 150), 40 + k)
m.solid((14.7, 6.4, FC), (15.2, 6.9, FC + 0.2))

# The side chamber: water drips from the roof into a bucket.
DA, DB = 6.9, 5.05
points = [(DA + (0.45 + rnd.uniform(-0.12, 0.14)) * math.cos(t), DB + (0.4 + rnd.uniform(-0.1, 0.16)) * math.sin(t), FC + 0.006)
          for t in np.linspace(0, 6.28, 15)[:-1]]
for u, v in zip(points, points[1:] + points[:1]):                              # the wet ground
    m.face([(DA, DB, FC + 0.006), u, v], (0, 0, 1), 'des_dirt1', (96, 82, 78), 1.0)
water = Image.new('RGB', (64, 64), (58, 86, 108))
d = ImageDraw.Draw(water)
for y, x0, x1 in ((18, 8, 30), (24, 14, 24), (44, 34, 56)):
    d.line((x0, y, x1, y), fill=(150, 184, 204), width=2)
p.texture('pm_water', water)
m.vessel((DA, DB, FC), 0.3, 0.14, 0.18, 0.24, (150, 156, 160), (255, 255, 255), sets.STEEL, 'pm_water', 12)
for k in range(6):
    t0, t1 = k * math.pi / 6, (k + 1) * math.pi / 6
    m.rod((DA + 0.18 * math.cos(t0), DB, FC + 0.3 + 0.13 * math.sin(t0)), (DA + 0.18 * math.cos(t1), DB, FC + 0.3 + 0.13 * math.sin(t1)), 0.006,
          sets.STEEL, (80, 80, 84), 4, False)
m.solid((DA - 0.18, DB - 0.18, FC), (DA + 0.18, DB + 0.18, FC + 0.32))
m.vessel((DA - 0.15, DB + 0.85, FC), 0.26, 0.11, 0.14, 0.232, (128, 62, 34), (255, 255, 255), 'des_dirt1', 'pm_water', 10)   # one that he forgot, full
drop = Image.new('RGBA', (32, 64), (0, 0, 0, 0))
d = ImageDraw.Draw(drop)
d.polygon([(16, 2), (27, 44), (5, 44)], fill=(188, 214, 236, 120))
d.ellipse((5, 33, 27, 60), fill=(188, 214, 236, 130))
d.ellipse((11, 40, 16, 48), fill=(255, 255, 255, 200))
p.texture('pm_drop', drop, plain=True)
for z in (2.3, 1.7, 1.02, 0.47):                                             # the drops on their way
    for u, v in ((0.011, 0.0), (0.0, 0.011)):
        for side in (1, -1):
            m.face([(DA - u, DB - v, FC + z), (DA + u, DB + v, FC + z), (DA + u, DB + v, FC + z + 0.045), (DA - u, DB - v, FC + z + 0.045)],
                   (side * v, -side * u, 0), 'pm_drop', fit=True)
m.rod((DA, DB, FC + 2.62), (DA, DB, FC + 2.32), 0.07, 'des_redrock1', (150, 130, 118), 6, True, 0.008)
for x, y in ((DA + 0.14, DB + 0.3), (DA - 0.35, DB - 0.1)):
    m.rod((x, y, FC + 2.55), (x, y, FC + 2.3), 0.05, 'des_redrock1', (140, 120, 108), 5, True, 0.005)

streak = Image.new('RGBA', (128, 384), (0, 0, 0, 0))
d = ImageDraw.Draw(streak)
for left, right, dark in ((30, 34, 130), (18, 20, 160), (8, 9, 200)):           # a wet patch with ragged edges, darkest in the middle
    ys = np.linspace(0, 383, 22)
    d.polygon([(64 - left * rnd.uniform(0.4, 1.4), y) for y in ys] + [(64 + right * rnd.uniform(0.4, 1.4), y) for y in ys[::-1]],
              fill=(30, 20, 18, dark))
for _ in range(14):                                                          # the light on the running water
    x, y = 64 + rnd.uniform(-10, 10), rnd.uniform(20, 360)
    d.line((x, y, x + rnd.uniform(-2, 2), y + rnd.uniform(5, 16)), fill=(196, 208, 220, 110), width=2)
p.texture('pm_streak', streak.resize((128, 512)), plain=True)
hang(m, 'pm_streak', 0, 6.6, 1, DB, FC + 1.28, 0.6, 1.95, frame=None, out=0.008)

# The end of the straight tunnel: a crate as a table with his lunch, the plan on the rock, and the drill that he stopped at.
EA = -1.9
m.box((-1.9, 0.05, FC), (-1.5, 0.65, FC + 0.66), sets.WOOD, (150, 112, 74), solid=True)
for z in (FC + 0.2, FC + 0.42):
    m.box((-1.5, 0.07, z), (-1.494, 0.63, z + 0.035), sets.WOOD, (86, 62, 42), skip='x')
m.box((-1.84, 0.15, FC + 0.66), (-1.58, 0.45, FC + 0.78), sets.STEEL, (84, 104, 90))                 # the lunch box
m.rod((-1.71, 0.23, FC + 0.78), (-1.71, 0.37, FC + 0.8), 0.012, sets.STEEL, (50, 52, 50), 5)
cyl(m, -1.7, 0.55, FC + 0.66, FC + 0.9, 0.045, colour=(150, 46, 36), sides=10)
cyl(m, -1.7, 0.55, FC + 0.9, FC + 0.95, 0.03, colour=(196, 196, 200), sides=8)
pick(m, -1.45, 1.98, FC, -0.33, 0.0, 0.92)
shovel(m, -1.65, 1.68, FC, -0.18, 0.0, 1.15)
m.rod((-1.82, 0.78, FC + 0.017), (-1.62, 1.45, FC + 0.017), 0.016, sets.STEEL, (110, 100, 92), 6)
hang(m, 'pm_plan', 0, EA, 1, 1.62, FC + 1.55, 0.9, 0.9, frame=None)
for db, dz in ((-0.41, 0.41), (0.41, 0.41)):
    cyl_at = (EA + 0.02, 1.62 + db, FC + 1.55 + dz)
    m.rod(cyl_at, (cyl_at[0] + 0.02, cyl_at[1], cyl_at[2]), 0.012, sets.STEEL, (170, 50, 40), 6)


def writing(name, axis, at, side, centre, z, width):
    """A panel of chalk from the sheet, on a flat piece of rock."""
    (x0, y0, x1, y1) = next(box for n, box, *_ in CHALK if n == name)
    hang(m, 'pm_chalk', axis, at, side, centre, z, width, width * (y1 - y0) / (x1 - x0), (x0 / 1024, y0 / 1024, x1 / 1024, y1 / 1024), None, 0.004)


writing('begun', 0, 8.6, 1, 3.5, FC + 1.55, 1.25)
writing('change', 0, 10.66, -1, 4.55, FC + 1.45, 1.9)
writing('tally', 1, 8.6, -1, 12.3, FC + 1.45, 2.3)
writing('arrow', 0, 8.6, 1, 2.18, FC + 1.45, 0.78)
writing('seventy', 1, 1.75, -1, 5.5, FC + 1.45, 1.1)
writing('eighty', 1, 1.75, -1, 2.2, FC + 1.45, 1.1)
writing('last', 0, EA, 1, 0.62, FC + 1.6, 1.05)

# Lanterns. Their light is in the colours of the points of the rock.
LAMPS = ((9.0, 0.75, 1.0), (9.6, 4.55, 0.8), (9.6, 7.6, 0.75), (13.2, 7.5, 0.95), (5.2, 1.1, 0.55), (1.6, 1.1, 0.55), (-1.0, 1.55, 0.9))
BULB = []
for a, b, strength in LAMPS:
    z = FC + 2.12
    BULB.append((a, b, z, strength))
    m.rod((a, b, z + 0.11), (a, b, CC + 0.02), 0.006, sets.STEEL, (40, 40, 42), 3, False)
    cyl(m, a, b, z + 0.07, z + 0.11, 0.035, colour=(70, 66, 60), sides=6, end_radius=0.02)
    cyl(m, a, b, z - 0.07, z + 0.07, 0.045, sets.WHITE, (255, 228, 150), 6)
    cyl(m, a, b, z - 0.1, z - 0.07, 0.07, colour=(70, 66, 60), sides=8)
    for k in range(3):
        t = k * 2.094
        m.rod((a + 0.065 * math.cos(t), b + 0.065 * math.sin(t), z - 0.08), (a + 0.035 * math.cos(t), b + 0.035 * math.sin(t), z + 0.09),
              0.004, sets.STEEL, (60, 58, 54), 3, False)

points = np.array(m.v)
glow = np.full(len(points), 0.3)
for a, b, z, strength in BULB:
    glow += strength * np.exp(-((points - (a, b, z - 0.2)) ** 2).sum(1) / 3.4)
glow += 0.55 * np.exp(-((points - (13.4, 0.7, F - 0.4)) ** 2).sum(1) / 3.0)      # daylight down the trapdoor
glow = np.minimum(glow, 1.15)
for i in range(len(points)):
    k = glow[i]
    if any(math.dist(points[i], q[:3]) < 0.09 for q in BULB):
        k = 1.4
    if vein_from <= i < vein_to:                 # a little brighter than the rock around it
        k = max(k * 1.05, 0.8)
    m.light[i] = m.light[i] * k * np.array((1.0, 0.93, 0.83))
rock_part = m.part()
rock_part.night = rock_part.day.copy()
mine_thing = p.make([rock_part], (0, 0, 0), m.collision, rows=HR, name='ar_pm_mine')
# His chair at the end, with its front to the table and the face of the tunnel. The front of 1811 is at -x.
chair = game(1811, -0.75, 0.35, FC)

for room, (a0, b0, a1, b1) in ROOMS.items():
    p.cellar((a0 - 0.3, b0 - 0.3, FC - 0.3), (a1 + 0.3, b1 + 0.3, TOPC), HOLE if room == 'shaft' else None)
    p.cellars[-1]['rows'] = HR


def outline(a0, b0, a1, b1, z0, z1):
    """The box in the frame of the building around a box in the frame of the house."""
    q = np.array([L(a, b, z) for a in (a0, a1) for b in (b0, b1) for z in (z0, z1)])
    return tuple(q.min(0)), tuple(q.max(0))


p.part([mine_thing, chair], outline(A0, B0, A1, B1, F - 0.3, C), outline(10.5, 6.37, 14.5, 10.0, F - 0.6, C),
       outline(12.5, -6.0, 16.5, -2.6, F - 0.6, C))
stairs.add(p, L(STAIR_FOOT, sum(SHAFT_B) / 2, FC), L(STAIR_TOP, sum(SHAFT_B) / 2, F), SHAFT_B[1] - SHAFT_B[0], RISERS)

# ---------------------------------------------------------------------------------------------- the land with its hole
here = {(t.name, *t.position.round(1)) for t in p.context}
p.context += [t for t in scene.ground([W(a, b, 0) for a in (-2.0, 8.0, 16.0) for b in (-4.0, 8.0)])
              if (t.name, *t.position.round(1)) not in here and t.name != house.name]
land = min((t for t in p.context if t.name == 'cen_bit_04'), key=lambda t: np.linalg.norm(t.position - house.position))
cut_box = ((HOLE[0] - 0.05, HOLE[1] - 0.02, F - 1.5), (HOLE[2] + 0.02, HOLE[3] + 0.02, F + 0.4))
to_land = dict(rows=HR @ land.rows.T, origin=land.local(W(0, 0, 0)))
land_cut = scene.Thing(land.name, land.archive, land.position, land.rows, [cut.part(q, *cut_box, **to_land) for q in land.parts],
                       cut.collision(land.collision, *cut_box, **to_land), land.number, land.quaternion)
p.context[p.context.index(land)] = land_cut

# ---------------------------------------------------------------------------------------------- the doors
p.door('worn', L(FRONT_DOOR[0] - 0.03, OB1 - 0.09, F), ANG, (-95, 95))
p.door('dark', L(BACK_DOOR[0] - 0.03, OB0 + 0.09, F), ANG, (-95, 95))

# ---------------------------------------------------------------------------------------------- the zones
ANGLE = math.degrees(math.atan2(HR[0, 1], HR[0, 0]))


def turned_box(a0, b0, a1, b1, z0, z1):
    c = W((a0 + a1) / 2, (b0 + b1) / 2, 0)
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (a1 - a0) / 2, c[1] - (b1 - b0) / 2, Z0 + z0,
                                               c[0] + (a1 - a0) / 2, c[1] + (b1 - b0) / 2, Z0 + z1)


p.ini = '''[Indoor.ProspectorMine]
Box=%s
Rotation=%.2f
Sky=4
Windows=1

[Indoor.ProspectorMineBelow]
Box=%s
Rotation=%.2f
Sky=4
''' % (turned_box(A0, B0, A1, B1, F - 0.3, C), ANGLE % 180, turned_box(-2.0, -0.5, 15.7, 8.7, FC - 0.2, F - 0.3), ANGLE % 180)

# ---------------------------------------------------------------------------------------------- the old man
# Earl Pruett lives alone. He has no radio: below he listens to the water, and the nearest houses of the town are empty.
h = life.Home(p)
STREET = (12.4, 9.6)
for name, a, b, z in (('street', *STREET, GROUND), ('porch', 12.4, 7.0, F), ('inside', 12.4, 5.4, F), ('middle', 12.2, 3.2, F),
                      ('stove', 13.5, 4.9, F), ('bedside', 14.2, 2.9, F), ('table side', 11.8, 2.75, F), ('left of table', 10.9, 2.7, F),
                      ('arch', 10.1, 2.0, F), ('through', 10.1, 0.5, F), ('walk', 10.6, -0.7, F), ('scales', 12.0, -0.75, F),
                      ('stones', 10.6, -1.5, F), ('pass', 15.9, -0.7, F), ('head', 16.0, 0.7, F),
                      ('top', STAIR_TOP + 0.05, 0.7, F), ('foot', STAIR_FOOT - 0.25, 0.7, FC), ('landing', 9.5, 1.1, FC),
                      ('gallery', 9.5, 3.4, FC), ('gallery2', 10.1, 5.4, FC), ('corner', 10.0, 7.9, FC), ('works', 12.4, 8.0, FC),
                      ('drip door', 8.9, 5.1, FC), ('drip in', 7.9, 5.1, FC), ('tunnel', 8.0, 1.1, FC), ('middle tunnel', 3.9, 1.1, FC),
                      ('far', 0.0, 1.1, FC), ('lunch', -1.34, 1.42, FC)):
    h.point(name, *L(a, b, z))
h.link('street', 'porch', 'inside', 'middle', 'stove')
h.link('middle', 'bedside')
h.link('middle', 'table side', 'left of table', 'arch', 'through', 'walk', 'scales', 'pass', 'head', 'top', 'foot', 'landing')
h.link('walk', 'stones')
h.link('landing', 'gallery', 'gallery2', 'corner', 'works')
h.link('gallery', 'drip door', 'drip in')
h.link('landing', 'tunnel', 'middle tunnel', 'far', 'lunch')
look = lambda a, b: tuple((np.array((a, b, 0.0)) @ T)[:2])
h.spot('coffee', 'stove', L(14.0, 5.1, F)[:2], look(0.3, 1), 'stand', F)
h.spot('chair', 'stove', L(14.35, 4.35, F)[:2], look(0, 1), 'sit', F, up=0.08)
h.spot('scales', 'scales', L(12.6, -1.6, F)[:2], look(0.15, -1), 'look', F)
h.spot('stones', 'stones', L(10.5, -1.9, F)[:2], look(0, -1), 'look', F)
h.spot('face', 'works', L(14.2, 7.95, FC)[:2], look(1, 0), 'wash', FC)
h.spot('bucket', 'drip in', L(7.6, 5.05, FC)[:2], look(-1, 0), 'look', FC)
h.spot('lunch', 'lunch', L(-0.77, 0.35, FC)[:2], look(-1, 0), 'eat', FC, up=0.08)
h.spot('bed', 'bedside', L(15.8, 1.97, F)[:2], look(0, 1), 'sleep_left', F, up=-0.15)
h.away(*L(20.0, 16.0, GROUND))
h.away(*L(4.0, 15.0, GROUND))
h.away_during('DES3', 'CPRACE')
h.person(161, 'man', {6: 'coffee', 7: 'face', 10: 'bucket', 11: 'face', 12: 'lunch', 13: 'face', 17: 'scales', 18: 'stones',
                      20: 'chair', 21: 'bed'})

# ---------------------------------------------------------------------------------------------- what must work
p.street = W(*STREET, GROUND + 0.5)
at = lambda a, b, z=F: W(a, b, z + 0.5)
p.goals = {'inside the front door': at(12.4, 5.3), 'at the stove': at(13.4, 5.0), 'beside the bed': at(14.6, 3.0), 'at the table': at(11.9, 3.9),
           'the back room': at(10.4, -0.9), 'at the scales': at(12.0, -0.9), 'inside the back door': at(14.4, -1.9), 'the head of the stair': at(16.2, 0.7),
           'the foot of the stair': at(STAIR_FOOT - 0.4, 0.7, FC), 'at the bucket': at(7.9, 5.1, FC), 'at the vein': at(12.5, 7.9, FC),
           'halfway': at(3.9, 1.1, FC), 'where he eats': at(-0.8, 1.4, FC)}
EYES = [W(a, b, z + 1.62) for a, b, z in ((12.4, 5.3, F), (10.0, 3.0, F), (15.0, 3.6, F), (10.4, -0.9, F), (14.4, -1.7, F), (16.1, 0.7, F),
                                          (9.6, 0.9, FC), (9.6, 4.8, FC), (12.6, 7.9, FC), (7.6, 5.1, FC), (4.0, 1.1, FC), (-0.8, 1.6, FC))]


def save():
    """Save, and add the land with its hole: a new number, the model and collision files, and the line that swaps it in."""
    folder = p.save()
    with open(os.path.join(folder, 'place.json')) as f:
        data = json.load(f)
    # save() numbers the joined furniture without telling p, so the land takes the number after the last one of the file.
    p.used = max(int(line.split(',')[0]) for line in data['ide']) + 1 - p.numbers
    p.model(land_cut, 'ar_prosp_land')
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
    return scene.picture(p.things(), W(*eye), W(*target), size, fov=fov, textures=options.pop('textures', 1024), **options)


def views():
    Z, Y = F + 1.65, FC + 1.65
    return {
        'porch': lambda: shot((15.6, 11.0, GROUND + 1.7), (12.4, 8.4, F - 0.2), fov=65),
        'letter': lambda: shot((TA - 0.25, TB - 0.2, F + 1.35), (TA + 0.17, TB - 0.2, F + 0.74), fov=50),
        'paper': lambda: shot((BA0 + 0.56, B0 + 0.95, F + 1.4), (BA0 + 0.56, B0 + 0.45, F + 0.76), fov=55),
        'claim': lambda: shot((12.74, -1.5, F + 1.62), (12.74, -2.6, F + 1.62), fov=60),
        'leaves': lambda: shot((13.4, 3.0 - 2.5, F + 1.5), (13.4, 1.2, F + 0.6), fov=80),
        'tins': lambda: shot((12.2, 2.6, F + 1.6), (12.2, 1.4, F + 1.53), fov=60),
        'front_room': lambda: shot((12.4, 5.9, Z), (13.2, 2.0, F + 0.7), fov=95),
        'bed': lambda: shot((12.6, 5.0, Z), (16.4, 1.8, F + 0.6), fov=80),
        'table': lambda: shot((13.6, 4.8, Z), (9.6, 3.2, F + 0.8), fov=75),
        'stove': lambda: shot((12.4, 2.6, Z), (15.0, 6.0, F + 0.8), fov=75),
        'sink': lambda: shot((13.0, 4.6, Z), (11.8, 1.4, F + 1.0), fov=70),
        'back_room': lambda: shot((10.1, 1.1, Z), (14.6, -1.8, F + 0.6), fov=90),
        'stones': lambda: shot((10.9, -0.5, F + 1.6), (10.4, -2.6, F + 1.0), fov=70),
        'scales': lambda: shot((13.6, -0.6, F + 1.6), (12.4, -2.6, F + 1.0), fov=70),
        'back_west': lambda: shot((15.4, -1.4, Z), (9.0, -0.4, F + 0.8), fov=80),
        'back_east': lambda: shot((13.4, -1.3, Z), (17.0, -0.6, F + 0.9), fov=85),
        'trapdoor': lambda: shot((16.6, -0.7, F + 2.0), (12.6, 0.8, F - 1.2), fov=75),
        'stair_up': lambda: shot((9.0, 1.1, Y), (14.0, 0.7, F - 0.6), fov=75),
        'foot': lambda: shot((10.3, 0.6, Y), (8.4, 4.0, FC + 1.1), fov=90),
        'gallery': lambda: shot((9.4, 2.9, Y), (9.7, 8.0, FC + 1.0), fov=80),
        'chalk_1974': lambda: shot((8.9, 4.0, Y), (10.6, 4.7, FC + 1.4), fov=80),
        'vein': lambda: shot((10.8, 7.8, Y), (15.2, 7.4, FC + 1.0), fov=75),
        'tally': lambda: shot((12.3, 6.7, Y), (12.3, 8.6, FC + 1.35), fov=82),
        'drip': lambda: shot((8.9, 4.6, Y), (6.8, 5.2, FC + 0.7), fov=85),
        'junction': lambda: shot((10.4, 0.5, Y), (6.0, 1.6, FC + 1.1), fov=80),
        'straight': lambda: shot((7.6, 1.1, Y), (-1.9, 1.1, FC + 1.0), fov=70),
        'lunch': lambda: shot((0.8, 0.9, Y), (-1.9, 1.1, FC + 1.0), fov=80),
        'outside_front': lambda: shot((8.0, 17.0, GROUND + 1.8), (13.0, 4.0, F + 0.7), fov=70),
        'outside_back': lambda: shot((17.0, -11.0, GROUND + 1.8), (13.0, -1.0, F + 0.7), fov=70),
        'outside_west': lambda: shot((0.0, 3.0, GROUND + 1.8), (10.0, 2.0, F + 0.9), fov=70),
        'outside_east': lambda: shot((26.0, 3.0, GROUND + 2.2), (16.0, 2.0, F + 0.9), fov=70),
        'plan_house': lambda: shot((13.0, 1.75, F + 14.0), (13.0, 1.8, F), fov=64, cut=Z0 + F + 2.0, swings=p),
        'plan_mine': lambda: shot((6.8, 4.15, FC + 13.0), (6.8, 4.2, FC), fov=78, cut=Z0 + FC + 1.9),
        'lunch_above': lambda: shot((-0.9, 0.95, FC + 2.0), (-0.9, 1.0, FC), fov=75, cut=Z0 + FC + 1.8),
        'table_above': lambda: shot((TA - 0.2, TB - 0.05, F + 2.2), (TA - 0.2, TB, F), fov=75, cut=Z0 + F + 2.0),
    }


def sheets(folder):
    """progress.png: six views on one picture. plan.png: the house and the mine from above."""
    all_ = views()
    progress = Image.new('RGB', (1599, 900))
    for i, name in enumerate(('front_room', 'back_room', 'gallery', 'vein', 'straight', 'lunch')):
        picture = all_[name]().crop((207, 0, 1393, 1000)).resize((533, 450), Image.LANCZOS)
        progress.paste(picture, ((i % 3) * 533, (i // 3) * 450))
    progress.save(os.path.join(folder, 'progress.png'))
    plan = Image.new('RGB', (1600, 2000))
    plan.paste(all_['plan_house'](), (0, 0))
    plan.paste(all_['plan_mine'](), (0, 1000))
    plan.save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    if sys.argv[1:2] == ['views']:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp')
        for name, view in views().items():
            if not sys.argv[2:] or name in sys.argv[2:]:
                view().save(os.path.join(out, name + '.png'))
        raise SystemExit
    p.explain('still painted glass', 'the model holds the whole town: these panes are on other houses, and on the closed store beside this one')
    p.explain('is only there from its other side', 'the check leaves the ground out: these are the backs of the mine rock, under the ground')
    p.explain('looks at a wall', 'he eats at his crate at the face of his new tunnel, with his plan on the rock before him')
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    folder = save()
    sheets(folder)
    print(folder)
