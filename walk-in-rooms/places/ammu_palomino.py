"""The Ammu-Nation of Palomino Creek: a hunting and fishing outfitter, with log walls, a flagstone floor and pine boards.

The room is our own and has the size of the building. The counter stands at the north end, so that the seller looks down the
length of the shop. The seller and the buy point have the arrangement of AMMUN2, turned by 180 degrees. AMMUN2 itself stays
in the game, because other Ammu-Nations use it. Its shooting range is a hunters' cellar under the shop, and a stair behind a
door at the south end leads down to it."""
import math
import random
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import ammu
import cut
import txd
import pictures
import scene
import sets
from place import Place

p = Place('AmmuPalomino', 'sw_block01a', (2338, 71), 18680)

# Frame of the building: the street front faces +x, +y is north. The shop is between y -13.1 and -3.12.
X0, X1, Y0, Y1 = -10.46, -5.36, -12.85, -3.35  # inner faces of the room
F, H = 1.215, 4.45                             # floor (the step at the street door is 1.21) and ceiling
OUT_BACK, OUT_FRONT = -10.71, -5.06            # outer faces of the back wall and of the front wall
DOOR = (-10.625, -9.195, 3.685)                # the visible opening of the street door: from y, to y, top
WINDOW = (-7.66, -4.56, 2.37, 3.73)            # the painted window: from y, to y, from z, to z
BACK = (-8.59, -7.70, F + 2.07)                # the back door: from y, to y, top

SOUTH = -11.45                                 # the shop face of the wall before the stair to the range
STAIR_DOOR = (-10.35, -9.45, F + 2.1)          # its doorway: from x, to x, top
STAIRWELL = (-9.35, Y0, X1, -11.55)            # the opening in the floor behind that wall: x0, y0, x1, y1
CELLAR = F - 5.0                               # the floor of the range
CEILING = F - 0.6                              # the ceiling of the range
FIRING = -15.0                                 # where the shooters stand, facing south
RANGE_X, RANGE_Y = (-9.6, 5.0), (FIRING - 20.0, FIRING + 4.5)


# ---------------------------------------------------------------------------------------------- the shop script# The seller stands at the north end and looks south. We build our own counter around the same spot, so only the numbers of
# the move are needed.
SELLER = (-8.45, -4.2, F)
seller = ammu.SELLER['AMMUN2']
p.put([], 180, (seller[0], seller[1], 1000.52), SELLER)


# ---------------------------------------------------------------------------------------------- the shell
def rectangles(a0, a1, z0, z1, holes):
    """The parts of a wall from a0 to a1 and z0 to z1 around its holes: (from a, to a, from z, to z)."""
    edges = sorted({a0, a1, *(v for h in holes for v in h[:2] if a0 < v < a1)})
    for a, b in zip(edges, edges[1:]):
        heights = sorted({z0, z1, *(v for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6 for v in h[2:] if z0 < v < z1)})
        for c, d in zip(heights, heights[1:]):
            if not any(h[0] <= a + 1e-6 and h[1] >= b - 1e-6 and h[2] <= c + 1e-6 and h[3] >= d - 1e-6 for h in holes):
                yield a, b, c, d


for name, archive in (('cw2_logwall', 'cw2_logcabins'), ('des_flatlogs', 'cs_mountaintop'), ('fakestone1_la', 'casinoshops1'),
                      ('cj_cammonet', 'cj_ammo_net'), ('cj_slatedwood2', 'cj_ammo')):
    p.texture(name, like=(archive, name))

GREEN = (76, 100, 72)
# Bands of a wall from the floor up: (up to z, texture, colour, size of the texture).
BANDS = ((F + 1.15, 'cw2_logwall', (255, 255, 255), 1.3), (F + 1.22, sets.WOOD, (120, 88, 60), 1.0),
         (H, 'mcstraps_wall2', (150, 180, 138), 2.0))
LOGS = ((H, 'cw2_logwall', (235, 225, 210), 1.3),)
p.texture('mcstraps_wall2', like=('svcunthoose', 'mcstraps_wall2'))

shell = sets.Set(p, 'shell', (0, 0, 0), -90, 0)
m = shell.mesh


def wall(axis, at, a0, a1, side, holes=(), bands=BANDS, solid_holes=None):
    """An upright wall at the coordinate `at` of `axis`, seen from its side `side` (1 or -1), with its collision behind."""
    normal = [0, 0, 0]
    normal[axis] = side
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    z0 = F
    for z1, texture, colour, tile in bands:
        for a, b, c, d in rectangles(a0, a1, z0, z1, holes):
            m.face([point(a, c), point(b, c), point(b, d), point(a, d)], normal, texture, colour, tile)
        z0 = z1
    back = sorted((at, at - side * 0.1))
    for a, b, c, d in rectangles(a0, a1, F, H, solid_holes or holes):
        low, high = [back[0], a, c], [back[1], b, d]
        if axis == 1:
            low, high = [a, back[0], c], [b, back[1], d]
        m.solid(low, high)


wall(0, X0, Y0, Y1, 1, [(BACK[0], BACK[1], 0.0, BACK[2])])
# The leaf of the street door is a little larger than its opening and swings through the thickness of the wall, so the
# collision of the wall leaves it that room.
wall(0, X1, Y0, Y1, -1, [(DOOR[0], DOOR[1], 0.0, DOOR[2]), WINDOW],
     solid_holes=[(DOOR[0] - 0.11, DOOR[1] + 0.11, 0.0, DOOR[2] + 0.08), WINDOW])
wall(1, Y0, X0, X1, 1)
wall(1, SOUTH, X0, X1, 1, [(STAIR_DOOR[0], STAIR_DOOR[1], 0.0, STAIR_DOOR[2])])
wall(1, SOUTH - 0.1, X0, X1, -1, [(STAIR_DOOR[0], STAIR_DOOR[1], 0.0, STAIR_DOOR[2])], LOGS)
for x0, x1, z0, z1 in ((STAIR_DOOR[0] - 0.05, STAIR_DOOR[0], F, STAIR_DOOR[2]), (STAIR_DOOR[1], STAIR_DOOR[1] + 0.05, F, STAIR_DOOR[2]),
                       (STAIR_DOOR[0] - 0.05, STAIR_DOOR[1] + 0.05, STAIR_DOOR[2], STAIR_DOOR[2] + 0.07)):
    m.box((x0, SOUTH - 0.112, z0), (x1, SOUTH + 0.012, z1), sets.WOOD, (112, 80, 54))
wall(1, Y1, X0, X1, -1, bands=LOGS)

# Flagstone floor and a ceiling of pine boards on four log beams.
hx0, hy0, hx1, hy1 = STAIRWELL
floor = list(rectangles(X0, X1, Y0, Y1, [(hx0, hx1, hy0, hy1)]))
for a, b, c, d in floor:
    m.face([(a, c, F), (b, c, F), (b, d, F), (a, d, F)], (0, 0, 1), 'fakestone1_la', (188, 180, 170), 2.2)
m.face([(X0, Y0, H), (X1, Y0, H), (X1, Y1, H), (X0, Y1, H)], (0, 0, -1), 'des_flatlogs', (215, 200, 175), 2.4, light=1.2)
for y in (-11.0, -8.6, -6.2):
    m.box((X0, y - 0.09, H - 0.18), (X1, y + 0.09, H), sets.WOOD, (112, 80, 54), 1.0, skip='xXZ')
for a, b, c, d in floor:
    m.solid((a, c, F - 0.12), (b, d, F))
m.solid((X0, Y0, H), (X1, Y1, H + 0.1))

# A log post in each corner covers where the two walls meet.
for x, y in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
    m.box((x - 0.09, y - 0.09, F), (x + 0.09, y + 0.09, H), sets.WOOD, (112, 80, 54), 1.0)

# The street door: a steel casing that reaches from the floor of the room to the front face of the building.
steel = dict(texture=sets.STEEL, colour=(112, 116, 112))
for x0, x1 in ((X1 - 0.025, X1), (-5.16, -5.14)):
    m.box((x0, DOOR[0] - 0.08, F), (x1, DOOR[0] + 0.005, DOOR[2] + 0.07), **steel)
    m.box((x0, DOOR[1] - 0.005, F), (x1, DOOR[1] + 0.08, DOOR[2] + 0.07), **steel)
    m.box((x0, DOOR[0] + 0.005, DOOR[2] - 0.005), (x1, DOOR[1] - 0.005, DOOR[2] + 0.07), **steel)
m.make()

sets.window(p, (X1, (WINDOW[0] + WINDOW[1]) / 2, F), 180, width=WINDOW[1] - WINDOW[0], sill=WINDOW[2] - F,
            height=WINDOW[3] - WINDOW[2], wall=OUT_FRONT - X1, panes=4, frame=(70, 92, 66), drapes=None)

# ---------------------------------------------------------------------------------------------- the building
building = p.building
ROOM = ((X0 - 0.02, Y0 - 0.02, 1.05), (X1 + 0.02, Y1 + 0.02, H))
PASSAGES = (((X1, DOOR[0], F + 0.002), (-5.02, DOOR[1], DOOR[2])),
            ((X1, WINDOW[0], WINDOW[2]), (-5.02, WINDOW[1], WINDOW[3])),
            ((-10.75, BACK[0], F), (X0 + 0.02, BACK[1], BACK[2])))
HOLE = ((STAIRWELL[0], STAIRWELL[1], CEILING), (STAIRWELL[2], STAIRWELL[3], F + 0.01))
parts = []
for q in building.parts:
    # The painted window, the dark space behind the street door and the painted back door are not needed any more.
    building_points = building.local(building.world(q.v))
    mine = [(lambda v: (v[:, 1] > -13.11).all() and (v[:, 1] < -3.1).all())(building_points[t]) for t in q.t]
    q = q.keep([i for i in range(len(q.t)) if not (mine[i] and q.texture(i) in ('sjmalley', 'ws_basheddoor2', 'sw_storewin01'))])
    for low, high in (ROOM, *PASSAGES):
        q = cut.part(q, low, high)
    # The recess of the old back door.
    q = cut.part(q, (-10.7, -8.66, 1.001), (X0, -7.63, 3.161))
    q = cut.part(q, *HOLE)
    parts.append(q)
solid = building.collision
for low, high in ((ROOM[0], (ROOM[1][0], ROOM[1][1], H + 0.1)), *PASSAGES, ((-10.75, BACK[0], F), (X0, BACK[1], BACK[2])), HOLE):
    solid = cut.collision(solid, low, high)
# The walls of the two doorways, from the outside of the building to the room.
for low, high, texture, uv in (((OUT_BACK, BACK[0], F), (X0, BACK[1], BACK[2]), 'bow_dryclean_wall_upr', 0.4),
                               ((X1, DOOR[0], F), (OUT_FRONT, DOOR[1], DOOR[2]), 'vgs_whitewall_128', 0.4)):
    parts.append(cut.frame(low, high, 0, texture, uv=uv))
    sides = cut.frame((low[0], low[1] - 0.11, low[2]), (high[0], high[1] + 0.11, high[2] + 0.08), 0, texture)
    solid.add_faces(sides.v, sides.t, 0)
p.change_building(parts, solid)
# The painted back door was larger than the new one. Strips of wall close the difference, and a riser closes the 21 cm
# between the alley and the floor.
paint = ('bow_dryclean_wall_upr', lambda c: np.stack([c[:, 1] * 0.4, -c[:, 2] * 0.4], 1))
for low, high in (((-8.66, F), (BACK[0], 3.17)), ((BACK[1], F), (-7.63, 3.17)), ((-8.66, 1.0), (-7.63, F))):
    p.close_wall(p.building, low, high, 0, OUT_BACK, -1, paint)

# ---------------------------------------------------------------------------------------------- doors
p.swap_door('gen_doorext15', 'shop_tall')
p.door('dark', (-10.6, BACK[0] - 0.03, F), 90)
p.door('steel', (STAIR_DOOR[0] - 0.03, SOUTH - 0.05, F), 0)


# ---------------------------------------------------------------------------------------------- pictures and papers
def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def text(d, size, xy, words, face, fill, width):
    f = font(face, size)
    assert d.textlength(words, font=f) <= width, (words, 'runs over its paper')
    d.text(xy, words, font=f, fill=fill, anchor='mm')


# The fishing map: the lakes and creeks between Palomino Creek and Blueberry, from the map of the game.
LOW, HIGH_, SIZE = (-100, -450), (2900, 850), (1024, 444)
poster = Image.new('RGB', (1024, 512), (232, 224, 198))
poster.paste(pictures.state_map(LOW, HIGH_, SIZE), (0, 68))
d = ImageDraw.Draw(poster)
text(d, 46, (512, 36), 'KNOW YOUR WATER', 'georgiab', (30, 62, 40), 960)
for (x, y), words in (((2030, -110), "FISHER'S LAGOON"), ((2333, 62), 'YOU ARE HERE')):
    px, py = pictures.on_map(x, y, LOW, HIGH_, SIZE)
    py += 68
    d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=(190, 30, 26), outline=(255, 255, 255), width=4)
    f = font('arialbd', 34)
    w = d.textlength(words, font=f)
    cx = min(max(px, w / 2 + 16), 1024 - w / 2 - 16)
    above = 1 if words == 'YOU ARE HERE' else -1
    d.rectangle((cx - w / 2 - 8, py - 41 * above - 21, cx + w / 2 + 8, py - 41 * above + 21), fill=(250, 246, 230), outline=(60, 40, 30), width=2)
    d.text((cx, py - 41 * above), words, font=f, fill=(30, 26, 22), anchor='mm')
p.texture('ap_water', poster)

# The one joke, written by hand beside the deer head.
note = Image.new('RGB', (256, 256), (238, 232, 206))
d = ImageDraw.Draw(note)
for i, words in enumerate(("The deer is NOT", "for sale.", "Stop asking.", "He was a friend.")):
    text(d, 30, (128, 56 + 46 * i), words, 'Inkfree', (36, 32, 60), 238)
d.ellipse((120, 6, 136, 22), fill=(60, 90, 60))
p.texture('ap_deer', note)

# Printed notice of a shop: only what a shop prints.
notice = Image.new('RGB', (256, 320), (236, 232, 214))
d = ImageDraw.Draw(notice)
d.rectangle((8, 8, 247, 311), outline=(30, 62, 40), width=4)
text(d, 26, (128, 50), 'HUNTING', 'georgiab', (30, 62, 40), 220)
text(d, 26, (128, 86), 'AND FISHING', 'georgiab', (30, 62, 40), 220)
for i, words in enumerate(('RIFLES  -  AMMUNITION', 'RODS AND TACKLE', 'CAMPING GEAR', 'OUTDOOR CLOTHING')):
    text(d, 17, (128, 142 + 34 * i), words, 'arialbd', (30, 26, 22), 224)
text(d, 19, (128, 288), 'AMMU-NATION', 'timesbd', (150, 34, 28), 220)
p.texture('ap_notice', notice.resize((256, 256)))

# An old photo of the country around the town.
view = pictures.photo((2200, -140, 40), (2320, 20, 28), (512, 384), old=True)
p.texture('ap_lake', view.resize((512, 512)))

posters = sets.Set(p, 'posters', (0, 0, 0), -90, 0)
m = posters.mesh


def hang(texture, axis, at, side, centre, z, width, height, frame=(70, 50, 36), out=0.02):
    """A flat picture on a wall at the coordinate `at` of `axis`, towards `side`, with its middle at `centre` along the wall."""
    normal = [0, 0, 0]
    normal[axis] = side
    front = at + side * out
    w, h = width / 2, height / 2

    def point(a, b):
        along = centre + a
        return (front, along, z + b) if axis == 0 else (along, front, z + b)
    m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, fit=True, light=1.05)
    if frame:
        for a0, a1, b0, b1 in ((-w - 0.04, w + 0.04, h, h + 0.04), (-w - 0.04, w + 0.04, -h - 0.04, -h),
                               (-w - 0.04, -w, -h, h), (w, w + 0.04, -h, h)):
            corners = np.array([point(a, b) for a in (a0, a1) for b in (b0, b1)])
            low, high = corners.min(0), corners.max(0)
            low[axis], high[axis] = sorted((at, front + side * 0.008))
            m.box(low, high, sets.WOOD, frame)


hang('ap_water', 0, X1, -1, -8.42, F + 1.85, 1.12, 0.56)
hang('ap_deer', 1, SOUTH, 1, -7.45, F + 1.55, 0.36, 0.36, frame=None)
hang('ap_notice', 0, X0, 1, -7.05, F + 2.15, 0.56, 0.7)
hang('ap_lake', 1, Y1, -1, -5.95, F + 1.85, 0.72, 0.54)
m.make()

# ---------------------------------------------------------------------------------------------- the counter
CX = -6.6                                        # its east end
CF, CB = -5.55, -4.93                            # its front, towards the customers, and its back
TOP = F + 1.02
counter = sets.Set(p, 'counter', (0, 0, 0), -90, 0)
m = counter.mesh
pine = dict(texture='des_flatlogs', colour=(190, 160, 125))
# The front of logs, around a display niche for knives and pistols.
case = (-9.3, -7.5, F + 0.3, F + 0.85)
for a, b, c, d_ in rectangles(X0, CX, F, TOP - 0.06, [case]):
    m.face([(a, CF, c), (b, CF, c), (b, CF, d_), (a, CF, d_)], (0, -1, 0), 'cw2_logwall', (225, 210, 190), 0.9)
m.face([(CX, CF, F), (CX, Y1, F), (CX, Y1, TOP - 0.06), (CX, CF, TOP - 0.06)], (1, 0, 0), 'cw2_logwall', (225, 210, 190), 0.9)
m.face([(X0, CB, F), (CX - 0.45, CB, F), (CX - 0.45, CB, TOP - 0.06), (X0, CB, TOP - 0.06)], (0, 1, 0), **pine)
m.face([(CX - 0.45, CB, F), (CX - 0.45, Y1, F), (CX - 0.45, Y1, TOP - 0.06), (CX - 0.45, CB, TOP - 0.06)], (-1, 0, 0), **pine)
# Shelves on the side of the seller.
for x in (-9.7, -8.9, -8.1, -7.3):
    m.box((x - 0.3, CB, F + 0.55), (x + 0.3, CB + 0.02, F + 0.58), **pine)
# The case: green felt inside and a frame around the glass.
a, b, c, d_ = case
felt = dict(texture=sets.WHITE, colour=(28, 52, 36))
m.face([(a, CF + 0.3, c), (b, CF + 0.3, c), (b, CF + 0.3, d_), (a, CF + 0.3, d_)], (0, -1, 0), **felt)
m.face([(a, CF, c), (b, CF, c), (b, CF + 0.3, c), (a, CF + 0.3, c)], (0, 0, 1), **felt)
m.face([(a, CF, d_), (b, CF, d_), (b, CF + 0.3, d_), (a, CF + 0.3, d_)], (0, 0, -1), **felt)
m.face([(a, CF, c), (a, CF + 0.3, c), (a, CF + 0.3, d_), (a, CF, d_)], (1, 0, 0), **felt)
m.face([(b, CF, c), (b, CF + 0.3, c), (b, CF + 0.3, d_), (b, CF, d_)], (-1, 0, 0), **felt)
m.box((a, CF + 0.1, c + 0.24), (b, CF + 0.3, c + 0.26), sets.WHITE, (28, 52, 36))
brass = dict(texture=sets.STEEL, colour=(190, 160, 90))
for low, high in (((a - 0.03, CF - 0.015, c - 0.03), (b + 0.03, CF, c)), ((a - 0.03, CF - 0.015, d_), (b + 0.03, CF, d_ + 0.03)),
                  ((a - 0.03, CF - 0.015, c), (a, CF, d_)), ((b, CF - 0.015, c), (b + 0.03, CF, d_)),
                  (((a + b) / 2 - 0.012, CF - 0.015, c), ((a + b) / 2 + 0.012, CF, d_))):
    m.box(low, high, skip='Y', **brass)
# The top, with a rounded log as its front edge.
for low, high in (((X0, CF - 0.04, TOP - 0.06), (CX + 0.04, CB + 0.02, TOP)), ((CX - 0.47, CB + 0.02, TOP - 0.06), (CX + 0.04, Y1, TOP))):
    m.box(low, high, 'des_flatlogs', (150, 112, 80), 1.2)
m.rod((X0, CF - 0.04, TOP - 0.045), (CX + 0.04, CF - 0.04, TOP - 0.045), 0.045, sets.WOOD, (130, 92, 62))
m.solid((X0, CF, F), (CX, CB, TOP))
m.solid((CX - 0.45, CB, F), (CX, Y1, TOP))
m.make()
# ---------------------------------------------------------------------------------------------- rifle walls, rods and camouflage
decor = sets.Set(p, 'decor', (0, 0, 0), -90, 0)
m = decor.mesh
dark = dict(texture='cj_slatedwood2', colour=(190, 170, 140))
# A pine board behind the seller for the long guns, with the sign of the company above it.
m.box((-10.1, Y1 - 0.035, F + 1.22), (-7.0, Y1, F + 2.42), 'des_flatlogs', (140, 105, 76), 1.0, skip='Y')
for x in (-10.1, -7.0):
    m.box((x - 0.05, Y1 - 0.06, F + 1.18), (x + 0.05, Y1, F + 2.46), sets.WOOD, (80, 56, 40), skip='Y')
# The rifle wall that one sees from the street door.
GY = (-10.4, -9.15)
m.box((X0, GY[0], F + 1.2), (X0 + 0.035, GY[1], F + 2.6), 'des_flatlogs', (140, 105, 76), 1.0, skip='x')
for y in GY:
    m.box((X0, y - 0.04, F + 1.16), (X0 + 0.06, y + 0.04, F + 2.64), sets.WOOD, (80, 56, 40), skip='x')
# Under it a chest for ammunition, with drawers.
m.box((X0, GY[0], F), (X0 + 0.46, GY[1], F + 0.82), 'des_flatlogs', (185, 150, 112), 1.0, skip='x', solid=True)
m.box((X0, GY[0] - 0.02, F + 0.82), (X0 + 0.5, GY[1] + 0.02, F + 0.87), 'des_flatlogs', (140, 105, 76), 1.0, skip='x')
for i in range(2):
    y = GY[0] + (i + 0.5) * (GY[1] - GY[0]) / 2
    for z in (F + 0.26, F + 0.6):
        m.box((X0 + 0.46, y - 0.29, z - 0.13), (X0 + 0.475, y + 0.29, z + 0.13), sets.WOOD, (150, 112, 82), skip='x')
        m.box((X0 + 0.475, y - 0.08, z), (X0 + 0.497, y + 0.08, z + 0.028), sets.STEEL, (185, 160, 95), skip='x')

# Fishing rods in a stand on the wall before the stair, at its east end.
RX = (-6.85, -5.45)
m.box((RX[0], SOUTH, F), (RX[1], SOUTH + 0.34, F + 0.28), 'des_flatlogs', (170, 136, 100), 0.8, skip='y')
m.solid((RX[0], SOUTH, F), (RX[1], SOUTH + 0.34, F + 1.1))
m.box((RX[0], SOUTH, F + 1.05), (RX[1], SOUTH + 0.24, F + 1.1), sets.WOOD, (90, 62, 44), skip='y')
for i, x in enumerate(np.linspace(RX[0] + 0.12, RX[1] - 0.12, 7)):
    y = SOUTH + 0.2
    top = F + (2.35, 2.55, 2.2, 2.6, 2.4, 2.25, 2.5)[i]
    colour = ((60, 80, 60), (110, 40, 34), (40, 44, 52), (130, 96, 50), (60, 80, 60), (40, 44, 52), (110, 40, 34))[i]
    m.rod((x, y, F + 0.28), (x, y, F + 0.62), 0.022, sets.WOOD, (215, 180, 130), sides=6)          # cork handle
    m.rod((x, y, F + 0.62), (x, y, top), 0.012, sets.STEEL, colour, sides=5, end_radius=0.003)     # pole
    m.rod((x - 0.025, y + 0.05, F + 0.68), (x + 0.025, y + 0.05, F + 0.68), 0.045, sets.STEEL, (175, 178, 182), sides=10)  # reel
    m.rod((x, y + 0.05, F + 0.68), (x, y, F + 0.68), 0.01, sets.STEEL, (120, 120, 124), sides=4)
# Tackle boxes on the stand.
for x, colour in ((RX[0] + 0.25, (52, 92, 58)), (RX[0] + 1.05, (150, 44, 36))):
    m.box((x - 0.2, SOUTH + 0.24, F + 0.28), (x + 0.2, SOUTH + 0.34, F + 0.44), sets.STEEL, colour)
    m.rod((x - 0.07, SOUTH + 0.29, F + 0.46), (x + 0.07, SOUTH + 0.29, F + 0.46), 0.012, sets.STEEL, (50, 50, 52))

# Beside the rods: a low bench with sleeping bags and packs, and a camouflage net above the rods.
m.box((-9.25, SOUTH, F + 0.3), (-7.55, SOUTH + 0.44, F + 0.36), 'des_flatlogs', (140, 105, 76), 1.0, skip='y')
for x in (-9.2, -7.6):
    m.box((x - 0.04, SOUTH + 0.02, F), (x + 0.04, SOUTH + 0.4, F + 0.3), sets.WOOD, (80, 56, 40))
m.solid((-9.25, SOUTH, F), (-7.55, SOUTH + 0.44, F + 0.8))


# It hangs in folds from the ceiling, and can be seen from both sides.
NX, NY = np.linspace(-7.3, X1 - 0.1, 7), np.linspace(SOUTH + 0.04, SOUTH + 0.9, 5)
sag = lambda i, j: H - 0.24 - (0.3 if i % 2 else 0.1) * (1 - j / 5) - 0.08 * (j % 2)
for i in range(6):
    for j in range(4):
        ring = np.array([(NX[a], NY[b], sag(a, b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
        for corners in (ring[[0, 1, 2]], ring[[0, 2, 3]]):
            n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            for side in (n, -n):
                # The same texture points on both sides, so that the holes of the net agree.
                m.face(corners, side, 'cj_cammonet', (210, 215, 195), uv=corners[:, :2] / 1.1)
m.make()

banner = sets.Set(p, 'sign', (-8.55, Y1, F), 270, 0)
ammu.company_sign(banner, 2.9, 2.55, y=-0.07)
banner.mesh.make()


# ---------------------------------------------------------------------------------------------- things of the game
def game(number, x, y, z=F, yaw=0, solid=True):
    """A model of the game with the middle of its footprint at (x, y) and its lowest point at z."""
    thing = p.add(number, (x, y, z))
    thing.rows = sets.turn(yaw) @ p.building.rows
    v = np.vstack([q.v for q in thing.parts]) @ sets.turn(yaw)
    low, high = v.min(0), v.max(0)
    thing.position = p.world((x - (low[0] + high[0]) / 2, y - (low[1] + high[1]) / 2, z - low[2]))[0]
    return thing


game(1736, -8.35, SOUTH + 0.33, F + 1.55, yaw=180, solid=False)     # the deer head
bags = game(2402, -8.4, SOUTH + 0.21, F + 0.36, solid=False)             # sleeping bags and packs
for y, yaw in ((-10.15, 90), (-9.45, 93)):
    game(2358, -10.22, y, F + 0.87, yaw=yaw, solid=False)
game(2046, X0 + 0.17, -6.6, F, yaw=90)                          # a gun cabinet
game(2096, -6.0, -5.0, F, yaw=-55)                              # a rocking chair by the window
game(2369, -7.05, -5.2, TOP, solid=False)                       # the till
game(1885, -5.75, -8.65, yaw=90)                                # shop baskets beside the door
# The model is wider than the bench, so we keep the bags over it.
for i, q in enumerate(bags.parts):
    x = p.building.local(bags.world(q.v))[q.t].mean(1)[:, 0]
    bags.parts[i] = q.keep([k for k in range(len(q.t)) if -9.15 < x[k] < -7.35])
# The bags get a number of ours, so that they are drawn from as far as the room.
p.model(bags)

# Weapons of the game: hunting rifles and shotguns on both boards, knives and pistols in the case.
HUNG = [('cuntgun', (-9.35, Y1 - 0.09, F + 2.2), 0, False), ('cuntgun', (-7.85, Y1 - 0.09, F + 2.18), 0, False),
        ('chromegun', (-9.35, Y1 - 0.09, F + 1.82), 0, False), ('cuntgun', (-7.85, Y1 - 0.09, F + 1.82), 0, False),
        ('chromegun', (-9.35, Y1 - 0.09, F + 1.45), 0, False), ('cuntgun', (-7.85, Y1 - 0.09, F + 1.45), 0, False)]
for i, name in enumerate(('cuntgun', 'chromegun', 'cuntgun', 'chromegun')):
    HUNG.append((name, (X0 + 0.09, sum(GY) / 2, F + 2.4 - 0.34 * i), 90, False))
ammu.guns(p, HUNG + [
    ('cuntgun', (-9.0, -5.3, TOP + 0.05), 4, True), ('knifecur', (-7.75, -5.25, TOP + 0.02), 120, True),
    ('knifecur', (-9.0, CF + 0.2, F + 0.32), 20, True), ('knifecur', (-8.75, CF + 0.2, F + 0.32), 160, True),
    ('colt45', (-8.05, CF + 0.18, F + 0.34), 15, True), ('colt45', (-7.7, CF + 0.18, F + 0.34), 165, True),
    ('colt45', (-8.9, CF + 0.2, F + 0.66), 0, False), ('colt45', (-7.9, CF + 0.2, F + 0.66), 0, False)])

# Lamps with green shades.
sets.ceiling_lamps(p, (-7.9, -7.3, F), 270, H - F - 0.002, columns=2, rows=3, spacing=(2.2, 2.6), style='shade', colour=(235, 220, 170))

# ---------------------------------------------------------------------------------------------- the range in the cellar
below = sets.Set(p, 'cellar', (0, 0, 0), -90, 0).mesh
(RX0, RX1), (RY0, RY1) = RANGE_X, RANGE_Y
shade = ammu.cellar(p, below, (RX0, RY0, CELLAR), (RX1, RY1, CEILING), STAIRWELL, FIRING)
first = len(below.v)
ammu.stair(below, STAIRWELL[0], STAIRWELL[0] + 7.0, Y0 + 0.05, STAIRWELL[3] - 0.02, F, CELLAR)
shade(first)
# The walls of the opening, between the ceiling of the cellar and the floor of the shop, and the ceiling of the cellar as a solid.
for points, normal in (([(hx0, hy0), (hx0, hy1)], (1, 0, 0)), ([(hx1, hy0), (hx1, hy1)], (-1, 0, 0)),
                       ([(hx0, hy0), (hx1, hy0)], (0, 1, 0)), ([(hx0, hy1), (hx1, hy1)], (0, -1, 0))):
    below.face([(*points[0], CEILING), (*points[1], CEILING), (*points[1], F - 0.001), (*points[0], F - 0.001)], normal,
               'ammu_wall', (150, 146, 136), 2.0)
for a, b, c, d in rectangles(RX0, RX1, RY0, RY1, [(hx0, hx1, hy0, hy1)]):
    below.solid((a, c, CEILING), (b, d, CEILING + 0.1))
    # The top of the ceiling is under the ground. The checks have no ground, so they would see the cellar from above.
    below.face([(a, c, CEILING + 0.1), (b, c, CEILING + 0.1), (b, d, CEILING + 0.1), (a, d, CEILING + 0.1)], (0, 0, 1),
               'ammu_floor', (90, 86, 80), 4.0)

# This is a cellar of hunters: logs and posts behind the firing line, and more beams.
# The north wall is under the shop, and the checks, which have no ground, would see it from behind.
below.face([(RX0, RY1, CELLAR), (RX1, RY1, CELLAR), (RX1, RY1, CEILING + 0.1), (RX0, RY1, CEILING + 0.1)], (0, 1, 0),
           'ammu_floor', (90, 86, 80), 4.0)
timber = dict(texture=sets.WOOD, colour=(112, 80, 54))
logs = dict(texture='cw2_logwall', colour=(215, 200, 180), tile=1.3)
HALF = CELLAR + 1.3                             # the top of the logs on the side walls
first = len(below.v)
for x, side in ((RX0 + 0.075, 1), (RX1 - 0.015, -1)):
    below.face([(x, FIRING - 0.3, CELLAR), (x, RY1, CELLAR), (x, RY1, HALF), (x, FIRING - 0.3, HALF)], (side, 0, 0), **logs)
    below.box((x - 0.035, FIRING - 0.3, HALF), (x + 0.035, RY1, HALF + 0.07), **timber)
    for y in (FIRING - 0.35, FIRING + 1.9, RY1 - 0.1):
        below.box((x - 0.07, y, CELLAR), (x + 0.07, y + 0.1, CEILING), **timber)
shade(first)
# The north wall is far from the lamps of the range, so it has its own lamp and its own light.
LAMPS = ((0.6, RY1 - 1.0), (3.3, RY1 - 1.0))
own = len(below.v)
below.face([(RX0, RY1 - 0.015, CELLAR), (RX1, RY1 - 0.015, CELLAR), (RX1, RY1 - 0.015, CEILING), (RX0, RY1 - 0.015, CEILING)],
           (0, -1, 0), **logs)
for x in (-2.0, 2.0):
    below.box((x - 0.07, RY1 - 0.12, CELLAR), (x + 0.07, RY1 - 0.015, CEILING), **timber)
for y in (FIRING + 1.2, FIRING + 3.0):
    below.box((-2.0, y - 0.09, CEILING - 0.2), (RX1, y + 0.09, CEILING), **timber)

# The bench with old rifles behind a screen of wire.
BX = (-1.5, 1.6)
below.box((BX[0], RY1 - 0.62, CELLAR + 0.84), (BX[1], RY1 - 0.015, CELLAR + 0.9), 'des_flatlogs', (170, 136, 100), 1.0, solid=True)
for x in (BX[0] + 0.05, (BX[0] + BX[1]) / 2, BX[1] - 0.12):
    below.box((x, RY1 - 0.58, CELLAR), (x + 0.07, RY1 - 0.5, CELLAR + 0.84), **timber)
    below.box((x, RY1 - 0.12, CELLAR), (x + 0.07, RY1 - 0.04, CELLAR + 0.84), **timber)
below.solid((BX[0], RY1 - 0.62, CELLAR), (BX[1], RY1, CELLAR + 2.2))
below.box((BX[0], RY1 - 0.05, CELLAR + 0.98), (BX[1], RY1 - 0.015, CELLAR + 2.15), 'des_flatlogs', (120, 90, 66), 1.0)
wire = dict(texture=sets.STEEL, colour=(128, 130, 132), sides=3, caps=False)
front, low_, high_ = RY1 - 0.3, CELLAR + 0.9, CELLAR + 2.15
for x in np.linspace(BX[0], BX[1], 26):
    below.rod((x, front, low_), (x, front, high_), 0.004, **wire)
for z in np.linspace(low_, high_, 11):
    below.rod((BX[0], front, z), (BX[1], front, z), 0.004, **wire)
for x in (BX[0], (BX[0] + BX[1]) / 2, BX[1]):
    below.box((x - 0.035, front - 0.025, low_), (x + 0.035, front + 0.025, high_ + 0.05), **timber)
below.box((BX[0] - 0.035, front - 0.025, high_), (BX[1] + 0.035, front + 0.025, high_ + 0.06), **timber)
# A tin of oil, rags and a box of shells on the bench, before the wire.
below.box((-1.25, RY1 - 0.55, CELLAR + 0.9), (-1.0, RY1 - 0.4, CELLAR + 0.98), sets.STEEL, (150, 44, 36))
below.box((0.55, RY1 - 0.56, CELLAR + 0.9), (0.95, RY1 - 0.38, CELLAR + 0.92), 'ammu_canvas', (150, 120, 90))
below.rod((1.3, RY1 - 0.46, CELLAR + 0.9), (1.3, RY1 - 0.46, CELLAR + 1.08), 0.05, sets.STEEL, (90, 96, 80), sides=8)

# Trophies of bad shots: targets with holes everywhere but in the middle, framed like prizes, each with the year on a brass plate.
random_ = random.Random(11)


def bad_shots(year, miss):
    """A printed target with its bull's-eye whole. miss: where the holes are, as points of the sheet from 0 to 1."""
    sheet = Image.new('RGB', (256, 256), (228, 220, 196))
    d = ImageDraw.Draw(sheet)
    for k, r in enumerate((100, 80, 60, 40, 20)):
        d.ellipse((128 - r, 114 - r, 128 + r, 114 + r), fill=(32, 30, 28) if k == 4 else None, outline=(32, 30, 28), width=3)
    for x, y in miss:
        for _ in range(5):
            cx, cy = x * 256 + random_.uniform(-14, 14), y * 224 + random_.uniform(-14, 14)
            d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(30, 24, 20), outline=(150, 130, 100), width=2)
    d.rectangle((72, 222, 184, 250), fill=(190, 160, 90), outline=(80, 60, 30), width=2)
    d.text((128, 236), year, font=font('timesbd', 26), fill=(50, 34, 14), anchor='mm')
    return sheet


for k, (year, miss) in enumerate((('1987', ((0.1, 0.1), (0.9, 0.15))), ('1989', ((0.88, 0.8), (0.12, 0.55))), ('1991', ((0.1, 0.82),)))):
    p.texture('ap_miss%d' % k, bad_shots(year, miss))
    x, z = 2.55 + 0.72 * k, CELLAR + (1.75, 1.55, 1.75)[k]
    below.face([(x - 0.27, RY1 - 0.05, z - 0.27), (x + 0.27, RY1 - 0.05, z - 0.27), (x + 0.27, RY1 - 0.05, z + 0.27),
                (x - 0.27, RY1 - 0.05, z + 0.27)], (0, -1, 0), 'ap_miss%d' % k, fit=True)
    for a, b, c, d_ in ((-0.31, 0.31, 0.27, 0.31), (-0.31, 0.31, -0.31, -0.27), (-0.31, -0.27, -0.27, 0.27), (0.27, 0.31, -0.27, 0.27)):
        below.box((x + a, RY1 - 0.07, z + c), (x + b, RY1 - 0.015, z + d_), sets.WOOD, (150, 112, 70))
for x, y in LAMPS:
    below.rod((x, y, CEILING - 0.3), (x, y, CEILING), 0.008, sets.STEEL, (50, 50, 52), sides=4, caps=False)
    below.rod((x, y, CEILING - 0.45), (x, y, CEILING - 0.3), 0.18, sets.STEEL, (60, 84, 60), sides=10, end_radius=0.05, caps=False)
    below.rod((x, y, CEILING - 0.46), (x, y, CEILING - 0.43), 0.07, sets.WHITE, (255, 240, 200), sides=8)
for i in range(own, len(below.v)):
    q = below.v[i]
    near = sum(math.exp(-((q[0] - x) ** 2 + (q[1] - y) ** 2) / 4.0) for x, y in LAMPS)
    below.light[i] = below.light[i] * min(1.2, 0.5 + 0.6 * near)

# Paper deer on the far wall, between the lanes, so that no target of the challenge is before them. The head is the deer of the game.
photo = txd.decode(txd.find('cj_ammo', 'cj_deer1')).convert('RGB').resize((256, 256))
paper = Image.new('RGB', (256, 256), (222, 212, 184))
head = Image.new('L', (256, 256), 0)
d = ImageDraw.Draw(head)
d.polygon([(82, 0), (200, 0), (250, 30), (226, 92), (240, 256), (74, 256), (50, 196), (10, 190), (6, 120), (50, 96), (84, 70)], fill=255)
paper.paste(photo, (0, 0), head)
d = ImageDraw.Draw(paper)
for r in (58, 38, 18):
    d.ellipse((150 - r, 176 - r, 150 + r, 176 + r), outline=(186, 34, 28), width=4)
for x, y in ((34, 40), (222, 140), (40, 232), (236, 214), (150, 30)):
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(30, 24, 20), outline=(236, 228, 206), width=2)
d.rectangle((3, 3, 252, 252), outline=(60, 46, 30), width=5)
p.texture('ap_paperdeer', paper)
for x in (-7.9, -4.6, -1.53, 2.6):
    z = CELLAR + 0.95
    below.face([(x - 0.5, RY0 + 0.03, z), (x + 0.5, RY0 + 0.03, z), (x + 0.5, RY0 + 0.03, z + 1.0), (x - 0.5, RY0 + 0.03, z + 1.0)],
               (0, 1, 0), 'ap_paperdeer', fit=True, light=0.95)

cellar = p.make([below.part()], (0, 0, 0), below.collision, rows=p.building.rows)
ammu.guns(p, [('cuntgun', (-0.75, RY1 - 0.09, CELLAR + 1.95), 0, False), ('chromegun', (0.85, RY1 - 0.09, CELLAR + 1.95), 0, False),
              ('chromegun', (-0.75, RY1 - 0.09, CELLAR + 1.6), 180, False), ('cuntgun', (0.85, RY1 - 0.09, CELLAR + 1.6), 0, False),
              ('cuntgun', (-0.75, RY1 - 0.09, CELLAR + 1.25), 0, False), ('cuntgun', (0.85, RY1 - 0.09, CELLAR + 1.25), 180, False)])
rifles = p.room[-1]
p.cellar((RX0 - 0.15, RY0 - 0.15, CELLAR - 0.2), (RX1 + 0.15, RY1 + 0.15, CEILING + 0.11), STAIRWELL)
# The cellar is seen from behind the wall before the stair, and from the west end of the shop through its doorway.
p.part([cellar, rifles], ((X0, Y0 - 0.1, F - 0.6), (X1, SOUTH, H + 0.2)), ((-16.0, SOUTH - 0.2, F - 0.6), (-8.4, -4.0, H + 0.2)))

# The sign over the door of the range.
sign = Image.new('RGB', (256, 64), (38, 60, 40))
d = ImageDraw.Draw(sign)
d.rectangle((3, 3, 252, 60), outline=(226, 206, 150), width=3)
text(d, 44, (128, 33), 'RANGE', 'georgiab', (236, 220, 170), 236)
p.texture('ap_rangesign', sign)
over = sets.Set(p, 'rangesign', (0, 0, 0), -90, 0)
m = over.mesh
hang('ap_rangesign', 1, SOUTH, 1, (STAIR_DOOR[0] + STAIR_DOOR[1]) / 2, F + 2.33, 0.84, 0.21)
m.make()

# ---------------------------------------------------------------------------------------------- the shop script and people
p.remove_door('AMMUN2', 2333.4, 61.5)
# The game does not draw what is behind an occluder, and one of them stands where the room is now.
p.map_lines.append('NoOccluder=2330.11, 69.6026, 25.414')
# Two more reach into the cellar from the south, and could hide the targets of the lanes.
p.map_lines += ['NoOccluder=2328.21, 49.3995, 25.3926', 'NoOccluder=2328.12, 30.8916, 25.1914']
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = ammu.zone(p, 'AMMUN2', box)

NODES = [(-2.0, -9.9), (-4.4, -9.9), (-6.2, -9.9), (-8.0, -9.9), (-9.1, -8.9), (-8.4, -10.45), (-6.3, -10.45), (-8.0, -8.2),
         (-7.0, -7.4), (-7.2, -6.3), (-9.5, -6.8)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 3), (4, 8), (8, 9), (8, 10), (9, 10), (8, 11), (11, 5)]
# No spot is at the buy point in front of the seller.
SPOTS = [(5, (-1, 0)), (6, (0, -1)), (7, (1, 0)), (11, (-1, 0)), (9, (1, 0)), (10, (0, 1))]
# The challenge of the range takes place in the cellar. The player walks to a point 1.5 m behind the first booth to start it.
p.ini = p.ini.replace('Virtual=AMUNAT\n', 'Virtual=AMUNAT,SHOOT,SHRANGE\n%s\n' % ammu.range_zone(
    p, p.world((0, FIRING, CELLAR))[0], p.world((0, FIRING + 1.5, CELLAR))[0]))
p.ini += 'QuietN=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f\n' % (*p.world((RANGE_X[0], RANGE_Y[0], CELLAR - 0.3))[0],
                                                     *p.world((RANGE_X[1], RANGE_Y[1], CEILING - 0.02))[0])
p.ini += '\n' + ammu.customers(p, (-8, -8), NODES, LINKS, SPOTS, exits=[(-2.0, -22.0), (-2.0, 8.0)])
# Two people who are inside when CJ arrives: an old hunter in the rocking chair, and a woman who looks at the rifles.
INSIDE = [(158, (-6.02, -5.02), (-0.82, -0.57), 'PED, SEAT_idle'), (198, (-9.35, -9.75), (-1, 0), 'COP_AMBIENT, Coplook_think')]
p.ini += '\n' + ammu.crowd(p, (-8, -8), INSIDE, F + 0.02)

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((-2.0, -9.9, F + 0.5))[0]
p.opening((X1, DOOR[0], F), (OUT_FRONT, DOOR[1], DOOR[2]), 0)
p.opening((-10.71, BACK[0], F), (X0, BACK[1], BACK[2]), 0)
at = lambda x, y: p.world((x, y, F + 0.5))[0]
p.goals = {'inside the street door': at(-6.2, -9.9), 'in front of the seller': at(-8.45, -6.38), 'the rifle wall': at(-9.3, -10.4),
           'the south end': at(-7.6, -10.5), 'the top of the stair': at(-9.9, -12.2), 'the window': at(-6.2, -6.6), 'the alley behind the back door': at(-11.3, -8.15)}
EYES = [p.world((x, y, F + 1.62))[0] for x, y in ((-6.2, -9.9), (-8.45, -6.4), (-6.2, -6.2), (-9.5, -8.15), (-8.0, -10.5), (-9.9, -12.2),
                                                    (-6.0, -11.0), (-9.5, -7.0))]

W = lambda *q: p.world(q)[0]


def picture(eye, target, size=(800, 500), **options):
    return scene.picture(p.things(), W(*eye), W(*target), size, **options)


p.goals['the range'] = p.world((0.0, FIRING + 1.5, CELLAR + 0.5))[0]
p.goals['the bench with the old rifles'] = p.world((0.5, RANGE_Y[1] - 1.3, CELLAR + 0.5))[0]

p.explain('m2 without a visible floor at [2331.    59.3]', 'the opening of the stair behind the door of the range')
p.explain('through a hole of 3.24 m2 at [2331.    59.3]', 'the opening of the stair: the stair has its own collision, and walls around it')
p.explain('sw_storewin01 is still painted glass, 5.1 m2 near [2333.8   55.4', 'a shop south of ours, above the ground; only the cellar reaches that far')
p.explain('sw_wind05 is still painted glass, 21.3 m2 near [2333.3   43.3', 'houses south of ours, above the ground; only the cellar reaches that far')

if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    picture((-5.7, -11.3, F + 1.95), (-9.4, -6.2, F + 1.2), (1600, 900), fov=88).save(os.path.join(p.save(), 'progress.png'))
    Z = F + 1.65
    views = [picture((6, -5, 3.5), (-5, -8, 3.0)), picture((-16, -4, 3.0), (-10, -8.5, 2.2)),
             picture((-5.7, -9.9, Z), (-10, -9.2, Z - 0.4), fov=88), picture((-7.6, -8.3, Z), (-8.6, -3.4, Z - 0.3), fov=85),
             picture((-9.0, -8.0, Z), (-6.5, -12.8, Z - 0.6), fov=88), picture((-9.6, -10.5, Z), (-5.4, -11.8, Z - 0.5), fov=85),
             picture((-9.4, -10.0, Z), (-5.4, -6.0, Z - 0.3), fov=85), picture((-6.0, -10.9, Z), (-10.4, -6.0, Z - 0.3), fov=85),
             picture((-7.2, -7.0, Z), (-5.6, -4.0, Z - 0.6), fov=85), picture((-3.0, -6.2, F + 1.7), (-8, -6, F + 1.2)), picture((-10.2, -11.95, Z), (-5.5, -12.5, F - 0.8), fov=85),
             picture((3.5, -11.3, CELLAR + 1.8), (-4, -19, CELLAR + 1.0), fov=85), picture((0.8, -14.0, CELLAR + 1.7), (1.2, -10.5, CELLAR + 1.2), fov=85),
             picture((-3.0, -29.0, CELLAR + 1.7), (-3.0, -35.0, CELLAR + 1.4), fov=85),
             picture((-7.9, -8, 30), (-7.88, -8, 0), fov=40, cut=p.building.position[2] + H - 0.3),
             picture((-7.9, -8, 30), (-7.88, -8, 0), fov=40, cut=p.building.position[2] + 2.2, collision=True)]
    sheet = Image.new('RGB', (1600, 4000))
    for i, v in enumerate(views):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
