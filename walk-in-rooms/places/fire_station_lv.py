"""The fire station of Las Venturas: the front block of the building, with two of its four gates open.

The block is 25.6 m wide, 22.9 m deep and 10 m high, and nobody could ever enter it. Inside, in the frame of the building:

    the engine hall   y -24.75 to -12, over the whole width, two floors high. Gates 2 and 3 stand open. Behind gate 1 stands the
                      reserve engine, which is the model of the game, and two of the watch clean it
    behind the hall   the watch room and the kitchen on the ground, and the day room and the dormitory upstairs
    upstairs          a stair along the east wall to a gallery, and a pole from the gallery to the floor

The story of today: the captain turns forty. The cake is on the long table, where a card game was left in a hurry.

The engine of the game is parked on the apron, 6 m before the third gate (car generator of main.scm at 1763.8, 2075.8). Nothing
of ours reaches there."""
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import life
import music
import pictures
import scene
import sets
import stairs
import txd
from assets import chunks
from place import Place

p = Place('FireStationLV', 'vgnfirestat', (1755.43, 2107.43), 19500)
# The ground of the apron has its origin far away, and the checks and pictures need it.
ahead = [p.world((x, y, 0))[0] for x in (-10, 2, 14, 30) for y in (-27, -36, -48)]
here = {(t.name, *t.position.round(1)) for t in p.context}
p.context += [t for t in scene.ground(ahead) if (t.name, *t.position.round(1)) not in here]
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
rng = random.Random(1992)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.07                                    # our floor. The apron outside is at -3.12
U = 2.15                                     # the floor upstairs, about 1 m below the sills of the windows
TOP = 6.35                                   # the ceiling of the hall and of the rooms upstairs
LOW = F + 3.0                                # the ceiling of the two rooms under the upper floor
WEST, EAST, SOUTH, NORTH = -7.12, 17.03, -24.75, -3.45
BACK = -12.0                                 # the hall side of the wall behind the hall
GATE_Y = -25.023                             # the roller doors of the building
GATES = ((-7.578, -1.711), (-1.172, 4.695), (5.234, 11.102), (11.641, 17.508))   # the roller doors, as the model has them
OPEN = GATES[1:3]
GATE_TOP = 1.547
WIN_LOW, WIN_HIGH = 3.13, 6.18
FRONT_GLASS, BACK_GLASS, WEST_GLASS, EAST_GLASS = -24.92, -3.30, -7.30, 17.21
STAIR_X = (15.80, EAST)
STAIR_TOP_Y, STEPS, TREAD = -13.6, 30, 0.27
STAIR_FOOT_Y = STAIR_TOP_Y - STEPS * TREAD
GALLERY = (10.4, STAIR_TOP_Y)                # its west end and its south edge
POLE = (11.5, -12.85)

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (
        ('fs_conc', 'int_kbsgarage3', 'bow_abattoir_conc2'), ('fs_wall', 'mp_policesf', 'mp_cop_floor2'),
        ('fs_ceil', 'genintwarehsint3', 'sjmlawarwall5'), ('fs_plate', 'genintwarehsint3', 'metpat64'),
        ('fs_stripe', 'genintwarehsint3', 'ws_carparkwall2'), ('fs_beam', 'genintwarehsint3', 'girder2_red_64hv'),
        ('fs_roller', 'int_kbsgarage3', 'gragedoorkb2'), ('fs_locker', 'genintwarehsint3', 'metaldoor01_256'),
        ('fs_lino', 'mp_policesf', 'mp_cop_floor'), ('fs_carpet', 'mp_policesf', 'mp_cop_carpet'),
        ('fs_paint', 'mp_policesf', 'mp_cop_wall'), ('fs_tile', 'mp_policesf', 'mp_cop_ceilingtile'),
        ('fs_planks', 'rybath', 'mp_diner_woodwall'), ('fs_wood', 'cj_kitchen', 'cj_wood1'),
        ('fs_dark', 'cj_kitchen', 'cj_wood5'), ('fs_marble', 'cj_kitchen', 'marble2'),
        ('fs_cab', 'cj_office', 'la_kitch1'), ('fs_drawers', 'cj_office', 'la_kitch2'),
        ('fs_red', 'cj_office', 'redfabric'),
        ('fs_steel', 'cj_office', 'chromepipe2_64hv'), ('fs_file', 'cj_office', 'cj_file'),
        ('fs_cork', 'mp_policesf', 'mp_cop_pinboard'), ('fs_white', 'genintint711_1', 'cj_white_wall2'),
        ('fs_lamp', 'int_policea03a', 'striplight1'), ('fs_box', 'genintintgarage2', 'cardboxes_128'),
        ('fs_tool', 'genintintgarage2', 'tool_store')):
    p.texture(name, like=(archive, texture))


# A grey copy of the fabric of the game, which we can give any colour.
fabric = np.asarray(txd.decode(txd.find('cj_office', 'blue_fabric')).convert('L'), float)
p.texture('fs_cloth', Image.fromarray(np.clip(fabric * 190 / fabric.mean(), 0, 255).astype(np.uint8)).convert('RGB').resize((64, 64)), plain=True)


p.texture('fs_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)           # for brass rails and the pole: no pattern along them
rug = Image.new('RGB', (64, 128), (128, 78, 66))
d = ImageDraw.Draw(rug)
for inset, colour in ((4, (176, 150, 108)), (8, (92, 70, 66)), (12, (132, 84, 70))):
    d.rectangle((inset, inset, 63 - inset, 127 - inset), outline=colour, width=3)
for k in range(3):
    d.polygon([(32, 24 + 32 * k), (48, 40 + 32 * k), (32, 56 + 32 * k), (16, 40 + 32 * k)], outline=(184, 158, 114), width=2)
worn = random.Random(8)
for k in range(900):                                                                   # worn down to the threads in the middle
    x, y = int(worn.gauss(32, 10)), int(worn.gauss(64, 26))
    d.point((x, y), fill=(158, 134, 112))
p.texture('fs_rug', rug, plain=True)


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, at, text, f, fill, width):
    """Text in the middle of a point, made smaller until it fits the width."""
    size = f.size
    while d.textlength(text, font=f) > width:
        size -= 2
        f = ImageFont.truetype(f.path, size)
    d.text(at, text, font=f, fill=fill, anchor='mm')


def sign(name, size, ground, lines, border=None):
    """lines: (text, y, height of the letters, colour, font)."""
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=6)
    for text, y, high, colour, face in lines:
        centred(d, (size[0] / 2, y), text, font(face, high), colour, size[0] * 0.88)
    return p.texture(name, im)


sign('fs_station', (1024, 128), (150, 30, 28), [('LAS VENTURAS FIRE DEPT.  STATION 7', 66, 70, (244, 226, 170), 'arialbd')], (244, 226, 170))
sign('fs_board', (512, 128), (38, 34, 30), [('DUTY WATCH', 66, 66, (240, 236, 220), 'arialbd')])
sign('fs_party', (1024, 128), (246, 240, 222), [('HAPPY 40th, CAPTAIN MARLA!', 66, 76, (36, 70, 160), 'comicbd')])
NAMES = ('DUTCH', 'MARLA', 'REYES', 'TIBBS', 'OKADA', 'BRUNO')
tags = Image.new('RGB', (512, 256), (232, 226, 205))
d = ImageDraw.Draw(tags)
for i, name in enumerate(NAMES):
    x, y = (i % 2) * 256, (i // 2) * 85
    d.rectangle((x + 4, y + 4, x + 251, y + 80), outline=(60, 50, 40), width=3)
    centred(d, (x + 128, y + 44), name, font('arialbd', 52), (40, 30, 26), 220)
p.texture('fs_tags', tags)

# The alarm board: the districts of the city, each with its lamp. One is lit red.
board = Image.new('RGB', (512, 384), (196, 190, 170))
d = ImageDraw.Draw(board)
d.rectangle((0, 0, 511, 62), fill=(120, 28, 26))
centred(d, (256, 32), 'ALARM PANEL', font('arialbd', 40), (240, 232, 200), 470)
for i, district in enumerate(('THE STRIP', 'REDSANDS', 'ROCA ESCALANTE', 'WHITEWOOD', 'PILGRIM', 'OLD VENTURAS', 'ROCKSHORE', 'AIRPORT')):
    x, y = 18 + (i % 2) * 250, 82 + (i // 2) * 74
    d.rectangle((x, y, x + 226, y + 60), fill=(222, 216, 196), outline=(80, 74, 60), width=3)
    lit = district == 'REDSANDS'
    d.ellipse((x + 10, y + 13, x + 44, y + 47), fill=(235, 50, 30) if lit else (96, 110, 80), outline=(40, 40, 36), width=4)
    centred(d, (x + 135, y + 31), district, font('arialbd', 24), (36, 32, 28), 165)
p.texture('fs_alarm', board.resize((512, 512), Image.LANCZOS))

# The map of the city, from the radar pictures of the game.
LOW_XY, HIGH_XY = (850, 650), (2950, 2950)
city = pictures.state_map(LOW_XY, HIGH_XY, (512, 560))
full = Image.new('RGB', (512, 640), (232, 226, 205))
full.paste(city, (0, 60))
d = ImageDraw.Draw(full)
centred(d, (256, 30), 'LAS VENTURAS  -  DISTRICTS', font('arialbd', 30), (36, 32, 28), 480)
sx, sy = pictures.on_map(1763, 2076, LOW_XY, HIGH_XY, (512, 560))
d.ellipse((sx - 9, sy + 51, sx + 9, sy + 69), fill=(220, 30, 20), outline=(255, 255, 255), width=3)
p.texture('fs_map', full.resize((512, 512), Image.LANCZOS))

# A calendar and a chalk rota.
cal = Image.new('RGB', (256, 256), (238, 232, 214))
d = ImageDraw.Draw(cal)
d.rectangle((0, 0, 255, 60), fill=(150, 30, 28))
centred(d, (128, 30), 'OCTOBER 1992', font('arialbd', 30), (246, 236, 214), 236)
for k in range(31):
    x, y = 14 + ((k + 3) % 7) * 33, 76 + ((k + 3) // 7) * 33
    d.text((x + 14, y + 10), str(k + 1), font=font('arial', 18), fill=(40, 36, 30), anchor='mm')
    if k == 16:
        d.ellipse((x, y - 4, x + 29, y + 25), outline=(200, 30, 20), width=3)
p.texture('fs_cal', cal)

# ------------------------------------------------------------------------------------------------------------- the mesh
S = sets.Set(p, 'station', (0, 0, 0), 270, 0)
m = S.mesh
GM = sets.Set(p, 'glass', (0, 0, 0), 270, 0)
g = GM.mesh


def quad(points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, solid=False, light=None):
    m.face(points, normal, texture, colour, tile=tile, fit=fit, uv=uv, light=light)
    if solid:
        collide(points)


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def plane(axis, at, a0, a1, z0, z1, facing, texture, holes=(), tile=2.0, colour=(255, 255, 255), solid=True, fit=False, light=None):
    """An upright wall at `at` of an axis (0 or 1) from a0 to a1 along the other axis, with holes (a0, a1, z0, z1)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
    up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for t0, t1 in zip(up, up[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, 1 - axis] = [s0, s1, s1, s0]
            c[:, 2] = [t0, t0, t1, t1]
            n = np.zeros(3)
            n[axis] = facing
            quad(c, n, texture, colour, tile, fit, solid=solid, light=light)


def flat(x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255), solid=False, holes=(), light=None):
    """A floor (up 1) or a ceiling (up -1), with holes (x0, x1, y0, y1)."""
    xs = sorted({x0, x1} | {min(max(h[i], x0), x1) for h in holes for i in (0, 1)})
    ys = sorted({y0, y1} | {min(max(h[i], y0), y1) for h in holes for i in (2, 3)})
    for a, b in zip(xs, xs[1:]):
        for c, d_ in zip(ys, ys[1:]):
            if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d_) / 2 < h[3] for h in holes):
                continue
            # Large floors in pieces, so that the light of the game has points to work with.
            for i in np.arange(a, b - 1e-6, 6.0):
                for j in np.arange(c, d_ - 1e-6, 6.0):
                    q = [(i, j, z), (min(i + 6, b), j, z), (min(i + 6, b), min(j + 6, d_), z), (i, min(j + 6, d_), z)]
                    quad(q, (0, 0, up), texture, colour, tile, light=light)
                    if solid:
                        collide(q)


def box(low, high, texture, colour=(255, 255, 255), skip='', **options):
    """A box without the bottom that nobody can see, because it is close above one of the two floors."""
    if any(z - 0.05 <= low[2] < z + 1.0 for z in (F, U)):
        skip += 'z'
    m.box(low, high, texture, colour, skip=skip, **options)


rod = m.rod


def picture_on(axis, at, centre, z, width, height, facing, name, uv=None, frame=None):
    """A flat picture on a wall, readable from the side that it faces."""
    a0, a1 = centre - width / 2, centre + width / 2
    c = np.full((4, 3), at, float)
    # The viewer looks against the facing: to their right is +x for -y, -x for +y, -y for -x, +y for +x.
    right = {(1, -1): 1, (1, 1): -1, (0, -1): -1, (0, 1): 1}[axis, facing]
    left, rightmost = (a0, a1) if right > 0 else (a1, a0)
    c[:, 1 - axis] = [left, rightmost, rightmost, left]
    c[:, 2] = [z - height / 2, z - height / 2, z + height / 2, z + height / 2]
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    n = np.zeros(3)
    n[axis] = facing
    pts = [tuple(q) for q in c]
    m.face(pts, n, name, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)
    if frame:
        d_ = 0.025
        lo, hi = sorted((at - facing * 0.004, at - facing * 0.03))
        for x0, x1, t0, t1 in ((a0 - d_, a1 + d_, z + height / 2, z + height / 2 + d_), (a0 - d_, a1 + d_, z - height / 2 - d_, z - height / 2),
                               (a0 - d_, a0, z - height / 2, z + height / 2), (a1, a1 + d_, z - height / 2, z + height / 2)):
            low, high = [0, 0, t0], [0, 0, t1]
            low[1 - axis], high[1 - axis] = x0, x1
            low[axis], high[axis] = sorted((at - facing * 0.02, at + facing * 0.015))
            box(tuple(low), tuple(high), 'fs_dark', frame)


# ------------------------------------------------------------------------------------------------------------- the building
# The painted upper windows go, and the roller doors of gates 2 and 3.
parts = []
for q in B.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'courthsewin2_128'])
    for x0, x1 in OPEN:
        q = cut.part(q, (x0, GATE_Y - 0.1, F - 0.3), (x1, GATE_Y + 0.1, GATE_TOP), only=lambda i, q=q: q.texture(i) == 'ws_rollerdoor_silver')
    parts.append(q)
solid = cut.collision(B.collision, (WEST, SOUTH, F - 0.01), (EAST, NORTH, 6.9))
for x0, x1 in OPEN:
    solid = cut.collision(solid, (x0, -25.7, F - 0.01), (x1, SOUTH + 0.01, GATE_TOP))
solid = cut.collision(solid, (-7.2, -25.7, WIN_LOW), (17.1, SOUTH + 0.01, WIN_HIGH))
solid = cut.collision(solid, (-7.2, NORTH - 0.01, WIN_LOW), (17.1, -2.5, WIN_HIGH))
solid = cut.collision(solid, (-7.95, SOUTH, WIN_LOW), (WEST + 0.01, NORTH, WIN_HIGH))
solid = cut.collision(solid, (EAST - 0.01, SOUTH, WIN_LOW), (17.9, NORTH, WIN_HIGH))
p.change_building(parts, solid)
B = p.building

# ------------------------------------------------------------------------------------------------------------- the windows
sets.glass(p)
CLEAR = sets.CLEAR_GLASS
FRAME = (70, 72, 78)


def window_run(axis, at, a0, a1, step, skip=()):
    """Glass with frames along a wall. axis: the direction through the wall."""
    n = max(1, round((a1 - a0) / step))
    edges = np.linspace(a0, a1, n + 1)
    for s0, s1 in zip(edges, edges[1:]):
        c = np.full((4, 3), at, float)
        c[:, 1 - axis] = [s0, s1, s1, s0]
        c[:, 2] = [WIN_LOW, WIN_LOW, WIN_HIGH, WIN_HIGH]
        normal = np.zeros(3)
        normal[axis] = 1
        g.face(c, normal, CLEAR, fit=True, light=1.0)
        lo, hi = [0, 0, WIN_LOW], [0, 0, WIN_HIGH]
        lo[1 - axis], hi[1 - axis], lo[axis], hi[axis] = s0, s1, at - 0.02, at + 0.02
        g.solid(tuple(lo), tuple(hi), 45)
    for s in edges:
        lo, hi = [0, 0, WIN_LOW], [0, 0, WIN_HIGH]
        lo[1 - axis], hi[1 - axis], lo[axis], hi[axis] = s - 0.04, s + 0.04, at - 0.04, at + 0.04
        box(tuple(lo), tuple(hi), 'fs_steel', FRAME)
    for z in (WIN_LOW, WIN_LOW + 2.1, WIN_HIGH - 0.07):
        lo, hi = [0, 0, z], [0, 0, z + 0.07]
        lo[1 - axis], hi[1 - axis], lo[axis], hi[axis] = a0, a1, at - 0.045, at + 0.045
        box(tuple(lo), tuple(hi), 'fs_steel', FRAME)


window_run(1, FRONT_GLASS, -7.30, 17.21, 2.04)
window_run(1, BACK_GLASS, -7.30, 17.21, 2.04)
window_run(0, WEST_GLASS, FRONT_GLASS, BACK_GLASS, 2.16)
window_run(0, EAST_GLASS, FRONT_GLASS, BACK_GLASS, 2.16)
# The sills and heads between the glass and our walls.
for z, up in ((WIN_LOW, 1), (WIN_HIGH, -1)):
    sill = 'fs_marble' if up > 0 else 'fs_ceil'
    flat(-7.30, 17.21, FRONT_GLASS, SOUTH, z, up, sill)
    flat(-7.30, 17.21, NORTH, BACK_GLASS, z, up, sill)
    flat(WEST_GLASS, WEST, SOUTH, NORTH, z, up, sill)
    flat(EAST, EAST_GLASS, SOUTH, NORTH, z, up, sill)
# The corners, where two runs of windows meet.
for x in (WEST_GLASS, EAST_GLASS):
    for y in (FRONT_GLASS, BACK_GLASS):
        box((x - 0.07, y - 0.07, WIN_LOW), (x + 0.07, y + 0.07, WIN_HIGH), 'fs_steel', FRAME)
# Pillars between the glass and the walls that end at a window.
for x0, x1 in ((WEST_GLASS, WEST), (EAST, EAST_GLASS)):
    box((x0, BACK - 0.02, WIN_LOW), (x1, BACK + 0.2, WIN_HIGH), 'fs_white')

# ------------------------------------------------------------------------------------------------------------- the hall: floor, walls, ceiling
flat(WEST, EAST, SOUTH, BACK, F, 1, 'fs_conc', 4.0, solid=True)
for x0, x1 in OPEN:                                              # the thresholds reach to the apron
    flat(x0, x1, -25.5, SOUTH, F, 1, 'fs_stripe', 1.0, solid=True)
RED = (170, 66, 54)
UPPER = (236, 232, 220)
DADO = F + 1.3
# Front wall. Openings: the gates and the windows.
front_holes = [(x0, x1, F, GATE_TOP) for x0, x1 in OPEN] + [(-7.30, 17.21, WIN_LOW, WIN_HIGH)]
plane(1, SOUTH, WEST, EAST, F, DADO, 1, 'fs_wall', front_holes, colour=RED)
plane(1, SOUTH, WEST, EAST, DADO, TOP, 1, 'fs_wall', front_holes, colour=UPPER)
# The sides of the open gates, from the gate to our wall.
for x0, x1 in OPEN:
    for x, facing in ((x0, 1), (x1, -1)):
        plane(0, x, GATE_Y, SOUTH, F, GATE_TOP, facing, 'fs_wall', colour=(200, 196, 188))
    flat(x0, x1, GATE_Y, SOUTH, GATE_TOP, -1, 'fs_wall', colour=(150, 146, 140))
# The closed gates, from inside: the same kind of roller door.
for x0, x1 in (GATES[0], GATES[3]):
    lo, hi = max(x0, WEST), min(x1, EAST)
    plane(1, SOUTH + 0.01, lo, hi, F, GATE_TOP, 1, 'fs_roller', tile=2.3, solid=False)
# The gates that stand open are rolled up above their openings, and their guides run down the sides.
for x0, x1 in OPEN:
    rod((x0 - 0.05, SOUTH + 0.28, GATE_TOP + 0.32), (x1 + 0.05, SOUTH + 0.28, GATE_TOP + 0.32), 0.27, 'fs_steel', (170, 172, 176), sides=10)
    for x in (x0 - 0.06, x1 + 0.06):
        box((x - 0.05, SOUTH + 0.005, F), (x + 0.05, SOUTH + 0.1, GATE_TOP + 0.6), 'fs_steel', (90, 92, 96))
        box((x - 0.12, SOUTH + 0.005, GATE_TOP + 0.05), (x + 0.12, SOUTH + 0.6, GATE_TOP + 0.65), 'fs_steel', (60, 62, 66))
# Side walls of the hall. The windows are up there.
for x, facing in ((WEST, 1), (EAST, -1)):
    hole = [(SOUTH, NORTH, WIN_LOW, WIN_HIGH)]
    plane(0, x, SOUTH, BACK, F, DADO, facing, 'fs_wall', hole, colour=RED)
    plane(0, x, SOUTH, BACK, DADO, TOP, facing, 'fs_wall', hole, colour=UPPER)
# The wall behind the hall, with the doors to the watch room and the kitchen, and upstairs to the dormitory.
WATCH_DOOR, KITCHEN_DOOR, DORM_DOOR = (-2.86, -1.97), (4.06, 4.95), (13.05, 13.94)
back_holes = [(WATCH_DOOR[0], WATCH_DOOR[1], F, F + 2.07), (KITCHEN_DOOR[0], KITCHEN_DOOR[1], F, F + 2.07), (DORM_DOOR[0], DORM_DOOR[1], U, U + 2.07)]
plane(1, BACK, WEST, EAST, F, DADO, -1, 'fs_wall', back_holes, colour=RED)
plane(1, BACK, WEST, EAST, DADO, TOP, -1, 'fs_wall', back_holes, colour=UPPER)
flat(WEST, EAST, SOUTH, BACK, TOP, -1, 'fs_ceil', 3.0, colour=(150, 146, 138))
for x in (-4.4, -1.44, 1.5, 4.97, 8.0, 11.37, 14.3):             # steel beams, under the pillars of the front
    box((x - 0.09, SOUTH, TOP - 0.45), (x + 0.09, BACK, TOP), 'fs_beam', (210, 190, 185))
box((WEST, SOUTH + 0.01, WIN_LOW - 0.3), (EAST, SOUTH + 0.12, WIN_LOW - 0.06), 'fs_beam', (210, 190, 185))
# Lines on the floor for the two bays, and the outline of the reserve bay.
YELLOW = (240, 196, 50)
for x in (-1.12, 4.72, 5.21, 11.05):
    flat(x, x + 0.1, SOUTH + 0.05, -13.6, F + 0.004, 1, 'fs_stripe', colour=YELLOW)
for x0, x1 in ((-1.12, 4.82), (5.21, 11.15)):
    flat(x0, x1, -13.7, -13.6, F + 0.004, 1, 'fs_stripe', colour=YELLOW)
# The name of the station above the gates, seen by those who turn round, and on the wall behind for those who come in.
picture_on(1, BACK - 0.012, 3.3, F + 4.4, 8.0, 1.0, -1, 'fs_station')


def lamp(x, y, z, long=1.6, along=0):
    """A strip light on two chains."""
    hx, hy = (long / 2, 0.14) if along == 0 else (0.14, long / 2)
    box((x - hx, y - hy, z), (x + hx, y + hy, z + 0.09), 'fs_steel', (120, 124, 128), skip='z')
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m.face([(x - hx, y - hy, z), (x + hx, y - hy, z), (x + hx, y + hy, z), (x - hx, y + hy, z)], (0, 0, -1), 'fs_lamp', uv=uv, light=1.4)
    for k in (-0.8, 0.8):
        cx, cy = (x + k * hx, y) if along == 0 else (x, y + k * hy)
        rod((cx, cy, z + 0.09), (cx, cy, TOP if z > 0 else LOW), 0.012, 'fs_steel', (60, 60, 64), sides=3, caps=False)


for x in (-4.4, 1.8, 8.0, 14.2):
    for y in (-21.0, -15.6):
        lamp(x, y, 4.1, along=1)

# ------------------------------------------------------------------------------------------------------------- the reserve engine
def engine():
    """The fire engine of the game as a static model: the parts of its file that are whole, in the colours of this station."""
    b = assets.files().get('firetruk.dff')
    atomics = dff.read(b)
    keep = [0, 1, 2, 3, 4, 10, 12, 14, 16, 17, 19]     # body, ladder, gun, exhaust, bumper, number, windscreen and the four doors
    wheel = atomics[22]
    centre = np.array([1.0486, 2.452, -0.70])
    placed = [(atomics[i], np.eye(3), np.zeros(3)) for i in keep]
    for x, y in ((1.0486, 2.452), (-1.0486, 2.452), (1.0486, -2.0486), (-1.0486, -2.0486)):
        spin = np.eye(3) if x > 0 else sets.turn(180)
        placed.append((wheel, spin, np.array([x, y, -0.70]) - centre @ spin))
    wanted = {'vehiclegeneric256': 'vehicle', 'vehiclegrunge256': 'vehicle', 'vehiclelights128': 'vehicle', 'vehicletyres128': 'vehicle',
              'firetruk92wheel': 'firetruk', 'firetruk92decal': 'firetruk', 'firetruk92sign64': 'firetruk', 'firetruk92num64': 'firetruk'}
    for name, archive in wanted.items():
        p.texture(name, like=(archive, name))
    out = {}
    for part, spin, move in placed:
        for mi, material in enumerate(part.materials):
            tex = material['texture']
            if tex not in wanted:
                continue
            faces = np.flatnonzero(part.mat == mi)
            if not len(faces):
                continue
            r, gr, bl, a = material['colour']
            colour = {(60, 255, 0): (128, 6, 4), (255, 0, 175): (228, 226, 218)}.get((r, gr, bl), (r, gr, bl))
            if tex == 'vehiclelights128':
                colour = (255, 255, 255)
            if tex == 'vehiclegeneric256' and a < 200:
                colour = (52, 66, 80)                                  # the windows, dark and closed
            tri = part.t[faces].reshape(-1)
            v = part.v[tri] @ spin + move
            normal = part.normal[tri] @ spin
            # The light of the game comes with the model: a little more from above than from the sides.
            shade = 0.72 + 0.28 * np.clip(normal[:, 2], 0, 1) + 0.08 * np.abs(normal[:, 0])
            day = np.clip(np.array(colour)[None] * shade[:, None] * 0.82, 0, 255)
            entry = out.setdefault(tex, [[], [], [], [], []])
            entry[0].append(v), entry[1].append(part.uv[tri]), entry[2].append(normal), entry[3].append(day), entry[4].append(len(v))
    parts = []
    for tex, (v, uv, normal, day, _) in out.items():
        v, uv, normal, day = np.vstack(v), np.vstack(uv), np.vstack(normal), np.vstack(day)
        rgba = np.hstack([day, np.full((len(day), 1), 255)]).astype(np.uint8)
        night = rgba.copy()
        night[:, :3] = (rgba[:, :3] * 0.8).astype(np.uint8)
        key = np.hstack([v.round(4), uv.round(4), normal.round(3), rgba])
        _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
        parts.append(dff.Part(v[first], index.reshape(-1, 3), np.zeros(len(v) // 3, int), [dff.material(tex)], uv[first], normal[first],
                              rgba[first], night[first]))
    return parts


ENGINE = (-3.95, -19.45)
truck = engine()
# It looks to the closed gate, so it is turned half around. Its wheels stand on our floor.
turned = sets.turn(180)
for part in truck:
    part.v, part.normal = part.v @ turned, part.normal @ turned
solid_truck = col.Collision('new', 0)
solid_truck.boxes += [(-1.3, -4.45, -1.0, 1.3, 3.85, 1.3, 4, 0, 187, 0), (-1.25, -4.45, 1.3, 1.25, -2.4, 1.6, 4, 0, 187, 0)]
p.make(truck, (ENGINE[0], ENGINE[1], F + 1.2), solid_truck, name='ar_fs_engine').flags |= 0x200000   # people see into it through its openings

# ------------------------------------------------------------------------------------------------------------- what the watch keeps in the hall
WHITE_HOSE, TAN = (236, 230, 210), (196, 166, 110)
# The hose rack along the west wall: two rails, and flat hoses that hang over them to dry.
for y in (-22.8, -19.6, -16.4):
    box((WEST + 0.02, y - 0.04, F), (WEST + 0.1, y + 0.04, F + 2.75), 'fs_steel', (80, 82, 88))
    box((WEST + 0.62, y - 0.04, F), (WEST + 0.70, y + 0.04, F + 2.3), 'fs_steel', (80, 82, 88))
    box((WEST + 0.1, y - 0.03, F + 2.22), (WEST + 0.62, y + 0.03, F + 2.28), 'fs_steel', (80, 82, 88))
for x in (WEST + 0.22, WEST + 0.55):
    rod((x, -22.9, F + 2.32), (x, -16.3, F + 2.32), 0.035, 'fs_steel', (150, 152, 158), sides=6)
for k in range(8):
    y = -22.6 + k * 0.79
    colour = TAN if k % 3 else WHITE_HOSE
    low = F + 0.35 + rng.random() * 0.5
    x0, x1 = WEST + 0.17, WEST + 0.60
    box((x0 - 0.02, y, low), (x0 + 0.0, y + 0.14, F + 2.36), 'fs_cloth', colour)
    box((x1, y, low + 0.25), (x1 + 0.02, y + 0.14, F + 2.36), 'fs_cloth', colour)
    box((x0 - 0.02, y, F + 2.34), (x1 + 0.02, y + 0.14, F + 2.375), 'fs_cloth', colour)
    box((x1 - 0.015, y + 0.01, low + 0.17), (x1 + 0.035, y + 0.13, low + 0.25), 'fs_steel', (186, 150, 70))   # the brass coupling
m.solid((WEST, -22.9, F), (WEST + 0.72, -16.3, F + 2.4))


def coil(x, y, z, radius, colour, sides=9):
    """A rolled hose that lies flat."""
    for a in np.arange(sides) * 2 * math.pi / sides:
        b_ = a + 2 * math.pi / sides
        rod((x + radius * math.cos(a), y + radius * math.sin(a), z), (x + radius * math.cos(b_), y + radius * math.sin(b_), z), 0.055,
            'fs_cloth', colour, sides=4, caps=False)


for k, (x, y) in enumerate(((WEST + 0.45, -15.6), (WEST + 0.45, -15.6), (WEST + 0.5, -14.85))):
    coil(x, y, F + 0.06 + (k == 1) * 0.11, 0.28, TAN if k < 2 else WHITE_HOSE)
    coil(x, y, F + 0.06 + (k == 1) * 0.11, 0.17, TAN if k < 2 else WHITE_HOSE, 6)

# Boots with the trousers pulled over them, ready to jump into: along the wall between the two doors.
BOOT = (48, 46, 50)


def boots(x, y, spin):
    """Two boots with the trousers pushed down over them, and the braces thrown to the front."""
    a = sets.turn(spin)

    def at(u, v, z):
        return tuple(np.array([x, y, F]) + np.array([u, v, z]) @ a)
    for side in (-0.14, 0.14):
        rod(at(side, -0.05, 0.07), at(side, -0.31, 0.06), 0.075, 'fs_cloth', BOOT, sides=5, end_radius=0.06, caps=False)   # the toe
        quad([at(side + 0.06 * math.cos(q), -0.31, 0.06 + 0.06 * math.sin(q)) for q in np.arange(5) * 2 * math.pi / 5], at(0, -1, 0) - np.array(at(0, 0, 0)), 'fs_cloth', BOOT)
        rod(at(side, 0, 0), at(side, 0, 0.14), 0.085, 'fs_cloth', BOOT, sides=5, caps=False)
        # The legs of the trousers lie in folds around the top of each boot.
        rod(at(side, 0, 0.12), at(side, 0, 0.2), 0.15, 'fs_cloth', TAN, sides=6, end_radius=0.125, caps=False)
        rod(at(side, 0, 0.2), at(side, 0, 0.24), 0.135, 'fs_cloth', (228, 208, 60), sides=6, end_radius=0.13, caps=False)
        rod(at(side, 0, 0.24), at(side, 0, 0.34), 0.125, 'fs_cloth', TAN, sides=6, end_radius=0.145, caps=False)
        ring = [at(side + 0.142 * math.cos(q), 0.142 * math.sin(q), 0.335) for q in np.arange(6) * math.pi / 3]
        quad(ring, (0, 0, 1), 'fs_cloth', (96, 80, 54))                                                   # the dark inside
        for q0, q1 in (((side, -0.12, 0.34), (side * 1.3, -0.17, 0.33)), ((side * 1.3, -0.17, 0.33), (side * 2.0, -0.16, 0.13))):
            rod(at(*q0), at(*q1), 0.015, 'fs_cloth', (190, 40, 34), sides=3, caps=False)


def helmet(x, y, z, colour, number):
    """A leather fire helmet on a peg: a dome with a comb, a wide brim that reaches down at the back, and a shield."""
    rod((x, y, z), (x, y, z + 0.035), 0.17, 'fs_white', colour, sides=6, end_radius=0.155)
    rod((x, y, z + 0.035), (x, y, z + 0.12), 0.125, 'fs_white', colour, sides=6, end_radius=0.105, caps=False)
    rod((x, y, z + 0.12), (x, y, z + 0.175), 0.105, 'fs_white', colour, sides=6, end_radius=0.04)
    box((x - 0.012, y - 0.11, z + 0.1), (x + 0.012, y + 0.11, z + 0.195), 'fs_white', colour)
    box((x - 0.05, y - 0.175, z + 0.04), (x + 0.05, y - 0.16, z + 0.14), 'fs_white', (222, 180, 60))
    box((x - 0.075, y + 0.14, z - 0.03), (x + 0.075, y + 0.21, z + 0.005), 'fs_white', colour)


BOOTS_X = [-0.55 + 0.72 * k for k in range(6)]
box((BOOTS_X[0] - 0.45, BACK - 0.06, F + 1.72), (BOOTS_X[-1] + 0.45, BACK - 0.002, F + 1.82), 'fs_wood')
box((BOOTS_X[0] - 0.45, BACK - 0.34, F + 1.82), (BOOTS_X[-1] + 0.45, BACK - 0.002, F + 1.86), 'fs_wood')
for k, x in enumerate(BOOTS_X):
    boots(x, BACK - 0.45 - 0.04 * (k % 2), rng.uniform(-9, 9))
    helmet(x, BACK - 0.19, F + 1.89, (180, 40, 30) if k != 1 else (236, 230, 214), k)
    # A coat on a hook below the helmet, with a yellow band.
    box((x - 0.21, BACK - 0.13, F + 0.82), (x + 0.21, BACK - 0.02, F + 1.62), 'fs_cloth', (150, 130, 92))
    box((x - 0.22, BACK - 0.14, F + 1.0), (x + 0.22, BACK - 0.015, F + 1.07), 'fs_white', (228, 208, 70))
    for side in (-1, 1):                                                                     # the sleeves hang out from the shoulders
        rod((x + side * 0.19, BACK - 0.08, F + 1.56), (x + side * 0.31, BACK - 0.09, F + 0.94), 0.05, 'fs_cloth', (132, 114, 80),
            sides=4, caps=False)
    box((x - 0.07, BACK - 0.1, F + 1.62), (x + 0.07, BACK - 0.02, F + 1.72), 'fs_steel', (90, 90, 96))
    picture_on(1, BACK - 0.064, x, F + 1.77, 0.4, 0.085, -1, 'fs_tags', uv=((k % 2) * 0.5 + 0.01, (k // 2) * 0.333 + 0.02, (k % 2) * 0.5 + 0.49, (k // 2) * 0.333 + 0.31))
m.solid((BOOTS_X[0] - 0.35, BACK - 0.3, F), (BOOTS_X[-1] + 0.35, BACK, F + 1.6))


def axe(x, z):
    """An axe that hangs on the wall behind the hall, head up."""
    rod((x, BACK - 0.05, z), (x, BACK - 0.05, z + 0.9), 0.022, 'fs_wood', (225, 185, 130), sides=6)
    box((x - 0.04, BACK - 0.075, z + 0.76), (x + 0.04, BACK - 0.025, z + 0.9), 'fs_steel', (170, 30, 26))
    quad([(x + 0.04, BACK - 0.05, z + 0.78), (x + 0.2, BACK - 0.05, z + 0.71), (x + 0.2, BACK - 0.05, z + 0.95), (x + 0.04, BACK - 0.05, z + 0.88)],
         (0, -1, 0), 'fs_steel', (190, 192, 198))
    quad([(x - 0.04, BACK - 0.05, z + 0.8), (x - 0.17, BACK - 0.05, z + 0.835), (x - 0.04, BACK - 0.05, z + 0.87)], (0, -1, 0), 'fs_steel', (170, 30, 26))


box((5.5, BACK - 0.03, F + 0.95), (8.1, BACK - 0.002, F + 2.25), 'fs_planks', (170, 140, 110))
for x in (5.9, 6.5, 7.1, 7.7):
    axe(x, F + 1.15)
# Extinguishers and a pike pole beside the axes.
for x in (8.55, 8.95):
    rod((x, BACK - 0.14, F), (x, BACK - 0.14, F + 0.55), 0.09, 'fs_white', (180, 32, 26), sides=8)
    rod((x, BACK - 0.14, F + 0.55), (x, BACK - 0.14, F + 0.64), 0.03, 'fs_steel', (40, 40, 44), sides=5)
    box((x - 0.07, BACK - 0.17, F + 0.62), (x + 0.02, BACK - 0.11, F + 0.64), 'fs_steel', (40, 40, 44))
m.solid((8.4, BACK - 0.25, F), (9.1, BACK, F + 0.65))
# The work bench under the gallery, with the red tool chest, the air bottles and two boxes.
box((13.9, BACK - 0.7, F + 0.86), (15.4, BACK - 0.02, F + 0.92), 'fs_wood', (180, 140, 100))
for x in (13.95, 15.3):
    for y in (BACK - 0.66, BACK - 0.12):
        box((x, y, F), (x + 0.06, y + 0.06, F + 0.86), 'fs_steel', (70, 72, 78))
box((14.0, BACK - 0.6, F + 0.92), (14.5, BACK - 0.3, F + 1.22), 'fs_tool', (255, 255, 255), fit=True)
rod((14.8, BACK - 0.35, F + 0.95), (15.2, BACK - 0.5, F + 0.95), 0.03, 'fs_steel', (170, 170, 176), sides=6)
box((15.15, BACK - 0.55, F + 0.92), (15.28, BACK - 0.45, F + 0.99), 'fs_steel', (60, 60, 66))
m.solid((13.9, BACK - 0.7, F), (15.4, BACK, F + 1.24))
for k in range(5):
    x = 9.55 + k * 0.28
    rod((x, BACK - 0.16, F + 0.05), (x, BACK - 0.16, F + 0.66), 0.105, 'fs_steel', (226, 190, 60), sides=8)
    rod((x, BACK - 0.16, F + 0.66), (x, BACK - 0.16, F + 0.74), 0.035, 'fs_steel', (50, 50, 56), sides=5)
box((9.38, BACK - 0.32, F), (10.82, BACK - 0.01, F + 0.05), 'fs_steel', (70, 72, 78), skip='z')
m.solid((9.38, BACK - 0.32, F), (10.82, BACK, F + 0.75))
box((15.55, BACK - 0.6, F), (16.15, BACK - 0.05, F + 0.55), 'fs_box', fit=True, solid=True, skip='z')
box((15.65, BACK - 0.55, F + 0.55), (16.05, BACK - 0.1, F + 0.92), 'fs_box', fit=True, skip='z', solid=True)
# The station bell and a clock.
rod((11.4, BACK - 0.09, F + 2.6), (11.4, BACK - 0.02, F + 2.6), 0.2, 'fs_steel', (200, 160, 60), sides=12, end_radius=0.22)
box((11.37, BACK - 0.13, F + 2.3), (11.43, BACK - 0.09, F + 2.6), 'fs_steel', (60, 60, 66))

# The things for washing the engine.
for x, y in ((-2.05, -20.9), (-6.0, -17.0)):
    rod((x, y, F), (x, y, F + 0.3), 0.13, 'fs_steel', (140, 146, 156), sides=10, end_radius=0.16, caps=False)
    m.face([(x, y, F + 0.3) + 0.16 * c for c in sets._ring(np.array((0.0, 0, 1)), 10)[:-1]], (0, 0, 1), 'fs_steel', (70, 96, 120))   # full of water
    rod((x, y, F + 0.01), (x, y, F + 0.24), 0.125, 'fs_white', (206, 224, 232), sides=10, end_radius=0.15)
    m.solid((x - 0.17, y - 0.17, F), (x + 0.17, y + 0.17, F + 0.32))
rod((-2.0, -16.4, F + 0.02), (-1.55, -16.0, F + 1.35), 0.018, 'fs_wood', sides=5)
m.solid((-2.16, -16.55, F), (-1.5, -15.95, F + 1.35))
box((-2.16, -16.55, F), (-1.84, -16.3, F + 0.09), 'fs_wood', (150, 110, 70))
for k in range(9):                                                                              # water on the floor around the engine
    x, y = rng.uniform(-2.3, -1.6), rng.uniform(-21.8, -17.4)
    coil_r = rng.uniform(0.1, 0.25)
    ring = [(x + coil_r * math.cos(a) * 1.3, y + coil_r * math.sin(a), F + 0.003 + 0.0002 * k) for a in np.arange(9) * 2 * math.pi / 9]
    quad(ring, (0, 0, 1), 'fs_conc', (150, 165, 180), tile=4.0, light=0.75)
# A hose that runs from the reel to the bucket.
way = [(WEST + 0.75, -15.3), (-5.4, -14.6), (-3.6, -14.9), (-2.3, -15.8), (-1.9, -17.6), (-2.05, -20.6)]
for (x0, y0), (x1, y1) in zip(way, way[1:]):
    rod((x0, y0, F + 0.035), (x1, y1, F + 0.035), 0.035, 'fs_cloth', (60, 90, 60), sides=5, caps=False)

# ------------------------------------------------------------------------------------------------------------- the stair, the gallery and the pole
sx0, sx1 = STAIR_X
rise = (U - F) / STEPS
for k in range(STEPS):
    y0 = STAIR_FOOT_Y + k * TREAD
    z1 = F + (k + 1) * rise
    box((sx0, y0, z1 - 0.05), (sx1, y0 + TREAD + 0.02, z1), 'fs_plate', (190, 192, 196), tile=0.6)
    for facing in (-1, 1):                                                                      # seen from below the stair too
        quad([(sx0, y0, z1 - rise), (sx1, y0, z1 - rise), (sx1, y0, z1 - 0.05), (sx0, y0, z1 - 0.05)], (0, facing, 0), 'fs_steel', (80, 82, 88))
quad([(sx0, STAIR_TOP_Y - TREAD, U - 0.05), (sx1, STAIR_TOP_Y - TREAD, U - 0.05), (sx1, STAIR_TOP_Y, U - 0.05), (sx0, STAIR_TOP_Y, U - 0.05)],
     (0, 0, -1), 'fs_steel', (80, 82, 88))                                                     # the underside of the top step
# People walk on a slope, so that nobody hangs at the edges of the steps.
collide([(sx0, STAIR_FOOT_Y, F), (sx1, STAIR_FOOT_Y, F), (sx1, STAIR_TOP_Y, U), (sx0, STAIR_TOP_Y, U)])
for x in (sx0, sx1 - 0.08):                                                                    # the two beams that carry the steps
    rod((x, STAIR_FOOT_Y + 0.15, F + 0.08), (x, STAIR_TOP_Y - 0.05, U - 0.15), 0.07, 'fs_beam', (200, 160, 150), sides=4)
RAIL = (170, 122, 36)               # brass


def rail(a, b, high=1.0, posts=1.2, solid=True):
    """A yellow hand rail from a to b, level or along a slope."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(1, int(np.linalg.norm(b - a) / posts + 0.999))
    for k in range(n + 1):
        q = a + (b - a) * k / n
        rod(tuple(q), tuple(q + (0, 0, high)), 0.025, 'fs_plain', RAIL, sides=4, caps=False)
    for h in (high, high * 0.55):
        rod(tuple(a + (0, 0, h)), tuple(b + (0, 0, h)), 0.028, 'fs_plain', RAIL, sides=4, caps=False)
    if solid:
        collide([tuple(a), tuple(b), tuple(b + (0, 0, high)), tuple(a + (0, 0, high))])


rail((sx0 + 0.02, STAIR_FOOT_Y + 0.05, F), (sx0 + 0.02, STAIR_TOP_Y, U), posts=1.3)
gx, gy = GALLERY
HOLE = (POLE[0] - 0.42, POLE[0] + 0.42, POLE[1] - 0.42, POLE[1] + 0.42)
flat(gx, EAST, gy, BACK, U, 1, 'fs_plate', 1.2, solid=True, holes=(HOLE,))
flat(gx, EAST, gy, BACK, U - 0.2, -1, 'fs_steel', 1.0, colour=(110, 112, 118), holes=(HOLE,))
box((gx, gy - 0.02, U - 0.22), (sx0, gy + 0.06, U - 0.004), 'fs_beam', (210, 190, 185))
box((sx0, gy - 0.01, U - 0.22), (EAST, gy + 0.05, U - 0.03), 'fs_beam', (210, 190, 185))
box((gx - 0.02, gy, U - 0.22), (gx + 0.06, BACK, U - 0.004), 'fs_beam', (210, 190, 185))
rail((gx + 0.04, gy + 0.04, U), (sx0 - 0.02, gy + 0.04, U))
rail((gx + 0.04, gy + 0.04, U), (gx + 0.04, BACK - 0.02, U))
# The edges of the slab around the pole, and the guard above them.
for x, facing in ((HOLE[0], 1), (HOLE[1], -1)):
    plane(0, x, HOLE[2], HOLE[3], U - 0.2, U, facing, 'fs_beam', colour=(210, 190, 185), solid=False)
for y, facing in ((HOLE[2], 1), (HOLE[3], -1)):
    plane(1, y, HOLE[0], HOLE[1], U - 0.2, U, facing, 'fs_beam', colour=(210, 190, 185), solid=False)
hx0, hx1, hy0, hy1 = HOLE
for a, b in (((hx0, hy0), (hx1, hy0)), ((hx1, hy0), (hx1, hy1)), ((hx1, hy1), (hx0, hy1)), ((hx0, hy1), (hx0, hy0))):
    rail((*a, U), (*b, U), posts=0.9)
# The pole: one brass colour with a soft highlight that runs down its whole length.
for k in range(10):
    q0, q1 = k * math.pi / 5, (k + 1) * math.pi / 5
    mid = (q0 + q1) / 2
    shine = 0.72 + 0.5 * max(0.0, math.cos(mid + 2.0)) ** 2
    colour = tuple(min(255, int(c * shine)) for c in (198, 148, 56))
    ring = [(POLE[0] + 0.055 * math.cos(q), POLE[1] + 0.055 * math.sin(q), z) for q, z in ((q0, F), (q1, F), (q1, TOP - 0.3), (q0, TOP - 0.3))]
    quad(ring, (math.cos(mid), math.sin(mid), 0), 'fs_plain', colour)
box((POLE[0] - 0.06, POLE[1], TOP - 0.42), (POLE[0] + 0.06, BACK, TOP - 0.3), 'fs_steel', (90, 92, 96))
rod((POLE[0], POLE[1], F), (POLE[0], POLE[1], F + 0.07), 0.45, 'fs_red', (120, 40, 36), sides=14)     # the mat at its foot
m.solid((POLE[0] - 0.08, POLE[1] - 0.08, F), (POLE[0] + 0.08, POLE[1] + 0.08, U + 2.0))

# ------------------------------------------------------------------------------------------------------------- the rooms behind the hall: shell
ROOM_Y = BACK + 0.2          # their south side
KY = -5.0                    # the north wall of the two rooms on the ground
WX = 0.0                     # the wall between the watch room and the kitchen
EX = 9.4                     # the east end of the kitchen
CREAMY, SAGE = (228, 214, 180), (168, 184, 156)
# Ground floor.
flat(WEST, WX, ROOM_Y, KY, F, 1, 'fs_planks', 2.0, solid=True, colour=(200, 180, 160))
flat(WX + 0.12, EX, ROOM_Y, KY, F, 1, 'fs_lino', 2.0, solid=True)
for x0, x1, y0, y1 in ((WATCH_DOOR[0], WATCH_DOOR[1], BACK, ROOM_Y), (KITCHEN_DOOR[0], KITCHEN_DOOR[1], BACK, ROOM_Y)):
    flat(x0, x1, y0, y1, F, 1, 'fs_plate', 1.0, solid=True)
    for x, facing in ((x0, 1), (x1, -1)):
        plane(0, x, y0, y1, F, F + 2.07, facing, 'fs_dark', tile=1.0)
    flat(x0, x1, y0, y1, F + 2.07, -1, 'fs_dark', 1.0)
plane(1, ROOM_Y, WEST, WX, F, LOW, 1, 'fs_paint', [(WATCH_DOOR[0], WATCH_DOOR[1], F, F + 2.07)], colour=CREAMY)
plane(1, KY, WEST, WX, F, LOW, -1, 'fs_paint', colour=CREAMY)
plane(0, WEST, ROOM_Y, KY, F, LOW, 1, 'fs_paint', colour=CREAMY)
plane(0, WX, ROOM_Y, KY, F, LOW, -1, 'fs_paint', colour=CREAMY)
plane(0, WX + 0.12, ROOM_Y, KY, F, LOW, 1, 'fs_paint', colour=SAGE)
plane(1, ROOM_Y, WX + 0.12, EX, F, LOW, 1, 'fs_paint', [(KITCHEN_DOOR[0], KITCHEN_DOOR[1], F, F + 2.07)], colour=SAGE)
plane(1, KY, WX + 0.12, EX, F, LOW, -1, 'fs_paint', colour=SAGE)
plane(0, EX, ROOM_Y, KY, F, LOW, -1, 'fs_paint', colour=SAGE)
flat(WEST, WX, ROOM_Y, KY, LOW, -1, 'fs_tile', 1.2)
flat(WX + 0.12, EX, ROOM_Y, KY, LOW, -1, 'fs_tile', 1.2)
# Upstairs: one floor slab. A passage runs along the hall side, with the day room and the dormitory behind it and shut store rooms
# between and beside them. The walls stand where two panes of the windows meet.
UY = -3.45
CY = -9.8                    # the wall between the passage and the rooms
SX0, SX1 = -1.18, 6.98       # the walls of the big store room
CX = -3.6                    # the end of the passage, with the small store room behind it
T = 0.06                     # half of the thickness of these walls
DAY_DOOR = (-3.0, -2.11)     # along x
BED_DOOR = (11.0, 11.89)     # along x
BLUEGREY = (176, 186, 200)
flat(WEST, SX0, CY, UY, U, 1, 'fs_planks', 2.0, solid=True, colour=(176, 140, 116))
flat(SX0, SX1, CY, UY, U, 1, 'fs_planks', 2.0, solid=True, colour=(150, 132, 116))
flat(SX1, EAST, CY, UY, U, 1, 'fs_planks', 2.0, solid=True, colour=(214, 190, 160))
flat(WEST, EAST, ROOM_Y, CY, U, 1, 'fs_planks', 2.0, solid=True, colour=(160, 144, 132))
flat(DORM_DOOR[0], DORM_DOOR[1], BACK, ROOM_Y, U, 1, 'fs_plate', 1.0, solid=True)
for x, facing in ((DORM_DOOR[0], 1), (DORM_DOOR[1], -1)):
    plane(0, x, BACK, ROOM_Y, U, U + 2.07, facing, 'fs_dark', tile=1.0)
flat(DORM_DOOR[0], DORM_DOOR[1], BACK, ROOM_Y, U + 2.07, -1, 'fs_dark', 1.0)
windows = [(WEST, EAST, WIN_LOW, WIN_HIGH)]
sides = [(SOUTH, NORTH, WIN_LOW, WIN_HIGH)]
plane(1, ROOM_Y, WEST, EAST, U, TOP, 1, 'fs_paint', [(DORM_DOOR[0], DORM_DOOR[1], U, U + 2.07)], colour=CREAMY)
plane(1, UY, WEST, SX1, U, TOP, -1, 'fs_paint', windows, colour=CREAMY)
plane(1, UY, SX1, EAST, U, TOP, -1, 'fs_paint', windows, colour=BLUEGREY)
plane(0, WEST, ROOM_Y, UY, U, TOP, 1, 'fs_paint', sides, colour=CREAMY)
plane(0, EAST, ROOM_Y, UY, U, TOP, -1, 'fs_paint', sides, colour=BLUEGREY)
# The wall along the passage, in pieces: the colour of the room on its far side.
doorways = [(a, b, U, U + 2.07) for a, b in (DAY_DOOR, BED_DOOR)]
plane(1, CY - T, WEST, EAST, U, TOP, -1, 'fs_paint', doorways, colour=CREAMY)
plane(1, CY + T, WEST, SX0 - T, U, TOP, 1, 'fs_paint', doorways, colour=CREAMY)
plane(1, CY + T, SX0 + T, SX1 - T, U, TOP, 1, 'fs_paint', colour=CREAMY)
plane(1, CY + T, SX1 + T, EAST, U, TOP, 1, 'fs_paint', doorways, colour=BLUEGREY)
for x0, x1 in (DAY_DOOR, BED_DOOR):
    for x, facing in ((x0, 1), (x1, -1)):
        plane(0, x, CY - T, CY + T, U, U + 2.07, facing, 'fs_dark', tile=1.0)
    flat(x0, x1, CY - T, CY + T, U + 2.07, -1, 'fs_dark', 1.0)
    flat(x0, x1, CY - T, CY + T, U, 1, 'fs_plate', 1.0, solid=True)
for x in (SX0, SX1):
    for facing in (-1, 1):
        plane(0, x + facing * T, CY + T, UY, U, TOP, facing, 'fs_paint', colour=BLUEGREY if x == SX1 and facing > 0 else CREAMY)
for facing in (-1, 1):
    plane(0, CX + facing * T, ROOM_Y, CY - T, U, TOP, facing, 'fs_paint', colour=CREAMY)
# Each wall goes on through the depth of the window, to the glass.
for x0, x1 in ((WEST_GLASS, WEST), (EAST, EAST_GLASS)):
    box((x0, CY - T, WIN_LOW), (x1, CY + T, WIN_HIGH), 'fs_paint', CREAMY, solid=True)
for x in (SX0, SX1):
    box((x - T, UY, WIN_LOW), (x + T, BACK_GLASS, WIN_HIGH), 'fs_paint', CREAMY, solid=True)
flat(WEST, EAST, ROOM_Y, UY, TOP, -1, 'fs_tile', 1.2)


# The slab itself, where it is seen from nowhere, is only collision.
m.solid((WEST, BACK + 0.001, U - 0.2), (DORM_DOOR[0], UY, U - 0.001))
m.solid((DORM_DOOR[1], BACK + 0.001, U - 0.2), (EAST, UY, U - 0.001))
m.solid((DORM_DOOR[0], ROOM_Y, U - 0.2), (DORM_DOOR[1], UY, U - 0.001))
for x, y, along in ((-3.6, -8.4, 0), (2.6, -8.4, 0), (7.4, -8.4, 0)):
    lamp(x, y, LOW - 0.35, long=1.4, along=along)
for x, y in ((-4.2, -6.6), (9.6, -6.8), (14.4, -6.8), (1.5, -10.8), (10.5, -10.8)):
    lamp(x, y, TOP - 0.45, long=1.4)


# ------------------------------------------------------------------------------------------------------------- furniture that we build
WOODEN = (180, 136, 96)


def chair(x, y, facing, seat=(150, 100, 66), z=F):
    """A wooden chair. facing: the direction in which its sitter looks, in degrees."""
    a = sets.turn(facing - 270)

    def cbox(x0, y0, z0, x1, y1, z1, colour, texture='fs_wood'):
        """A box in the frame of the chair, whose front is -y."""
        c = [np.array([x, y, z]) + np.array([u, v, w]) @ a for w in (z0, z1) for v in (y0, y1) for u in (x0, x1)]
        for idx, normal in (((4, 5, 7, 6), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (-1, 0, 0)),
                            ((1, 3, 7, 5), (1, 0, 0))):
            quad([tuple(c[i]) for i in idx], tuple(np.array(normal) @ a), texture, colour)
    cbox(-0.22, -0.22, 0.42, 0.22, 0.2, 0.47, seat)
    for u in (-0.21, 0.17):
        for v in (-0.21, 0.16):
            cbox(u, v, 0.0, u + 0.04, v + 0.04, 0.42, seat)
        cbox(u, 0.17, 0.47, u + 0.04, 0.21, 0.95, seat)
    cbox(-0.21, 0.17, 0.74, 0.21, 0.205, 0.93, seat)
    corners = np.array([[u, v, 0] for u in (-0.22, 0.22) for v in (-0.22, 0.21)]) @ a + (x, y, z)
    m.solid((*corners[:, :2].min(0), z), (*corners[:, :2].max(0), z + 0.47))
    back = np.array([[u, v, 0] for u in (-0.21, 0.21) for v in (0.17, 0.21)]) @ a + (x, y, z)
    m.solid((*back[:, :2].min(0), z + 0.47), (*back[:, :2].max(0), z + 0.95))


def table(x0, x1, y0, y1, high=0.75, z=F, colour=(170, 122, 82)):
    box((x0, y0, z + high - 0.05), (x1, y1, z + high), 'fs_wood', colour)
    for x in (x0 + 0.08, x1 - 0.16):
        for y in (y0 + 0.08, y1 - 0.16):
            box((x, y, z), (x + 0.08, y + 0.08, z + high - 0.05), 'fs_wood', colour)
    m.solid((x0, y0, z), (x1, y1, z + high))


def card(x, y, z, turn_, face=True):
    """A playing card that lies on a table."""
    a = sets.turn(turn_)
    c = [tuple(np.array([x, y, z]) + np.array([u, v, 0]) @ a) for u, v in ((-0.032, -0.046), (0.032, -0.046), (0.032, 0.046), (-0.032, 0.046))]
    quad(c, (0, 0, 1), 'fs_white' if face else 'fs_red', (250, 248, 240) if face else (255, 255, 255))
    if face:
        pip = (190, 30, 30) if rng.random() < 0.5 else (30, 30, 36)
        quad([tuple(np.array(q) * 0.45 + np.array([x, y, z + 0.0015]) * 0.55) for q in c], (0, 0, 1), 'fs_white', pip)


def mug(x, y, z, colour):
    rod((x, y, z), (x, y, z + 0.095), 0.04, 'fs_white', colour, sides=6, caps=False)
    rod((x, y, z + 0.001), (x, y, z + 0.072), 0.037, 'fs_white', (78, 46, 28), sides=6)
    box((x + 0.038, y - 0.007, z + 0.025), (x + 0.065, y + 0.007, z + 0.075), 'fs_white', colour)


def plate(x, y, z, cake=False):
    rod((x, y, z), (x, y, z + 0.012), 0.11, 'fs_white', (246, 244, 236), sides=6, end_radius=0.125)
    if cake:
        box((x - 0.05, y - 0.035, z + 0.012), (x + 0.045, y + 0.03, z + 0.065), 'fs_white', (232, 196, 140))
        box((x - 0.052, y - 0.037, z + 0.065), (x + 0.047, y + 0.032, z + 0.08), 'fs_white', (240, 150, 170))
        rod((x + 0.07, y - 0.05, z + 0.016), (x + 0.02, y - 0.08, z + 0.016), 0.006, 'fs_steel', sides=4)


# The kitchen: the long table with the cake and the cards.
TX0, TX1, TY0, TY1 = 3.0, 6.8, -9.3, -8.2
table(TX0, TX1, TY0, TY1)
TT = F + 0.75
SEATS = []
for x in (3.55, 4.5, 5.45, 6.4):
    SEATS += [(x - 0.1, TY0 - 0.32, 90), (x - 0.1, TY1 + 0.32, 270)]
for k, (x, y, facing) in enumerate(SEATS):
    # Two chairs were pushed back and turned by someone who jumped up.
    pushed, turned_ = {2: (0.16, 14), 7: (0.2, -17)}.get(k, (rng.uniform(0, 0.05), rng.uniform(-3, 3)))
    chair(x, y - pushed if facing == 90 else y + pushed, facing + turned_)
# One chair lies on its back where its sitter jumped up.
def fallen_chair(x, y):
    box((x - 0.22, y - 0.02, F + 0.2), (x + 0.22, y + 0.03, F + 0.62), 'fs_wood', (150, 100, 66))               # the seat, on edge
    for u in (-0.21, 0.17):
        box((x + u, y - 0.02, F), (x + u + 0.04, y + 0.53, F + 0.04), 'fs_wood', (150, 100, 66))                # the back posts
        box((x + u, y - 0.42, F + 0.2), (x + u + 0.04, y - 0.02, F + 0.24), 'fs_wood', (150, 100, 66))          # the legs in the air
        box((x + u, y - 0.42, F + 0.58), (x + u + 0.04, y - 0.02, F + 0.62), 'fs_wood', (150, 100, 66))
    box((x - 0.21, y + 0.32, F + 0.005), (x + 0.21, y + 0.5, F + 0.045), 'fs_wood', (150, 100, 66))
    m.solid((x - 0.22, y - 0.42, F), (x + 0.22, y + 0.53, F + 0.4))


fallen_chair(7.6, -6.7)
# A chair at each end of the table, where two play cards.
chair(TX0 - 0.55, -8.75, 0)
chair(TX1 + 0.55, -8.75, 180)
# The cake: round, iced, with a candle for every ten years. One slice is gone.
cx, cy = 4.9, -8.75
rod((cx, cy, TT), (cx, cy, TT + 0.012), 0.2, 'fs_white', (214, 214, 222), sides=14)
ring = [(cx + 0.16 * math.cos(a), cy + 0.16 * math.sin(a)) for a in np.arange(1, 13) * 2 * math.pi / 14]
for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
    normal = ((x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy, 0)
    quad([(x0, y0, TT + 0.012), (x1, y1, TT + 0.012), (x1, y1, TT + 0.11), (x0, y0, TT + 0.11)], normal, 'fs_white', (240, 150, 170))
    quad([(cx, cy, TT + 0.11), (x0, y0, TT + 0.11), (x1, y1, TT + 0.11)], (0, 0, 1), 'fs_white', (250, 244, 232))
for x1, y1 in (ring[0], ring[-1]):                                                               # the cut faces
    for facing in (1, -1):
        quad([(cx, cy, TT + 0.012), (x1, y1, TT + 0.012), (x1, y1, TT + 0.11), (cx, cy, TT + 0.11)], np.cross((x1 - cx, y1 - cy, 0), (0, 0, facing)),
             'fs_white', (236, 200, 140))
for k in range(4):
    x, y = cx - 0.09 + 0.06 * k, cy + 0.02 * (-1) ** k
    rod((x, y, TT + 0.11), (x, y, TT + 0.165), 0.006, 'fs_white', ((80, 130, 220), (230, 70, 60), (240, 200, 60), (90, 170, 90))[k], sides=5)
    if k in (0, 2):
        rod((x, y, TT + 0.168), (x, y, TT + 0.19), 0.008, 'fs_white', (255, 190, 60), sides=5, end_radius=0.001)
for x, y, cake in ((3.45, -8.98, True), (4.35, -8.45, False), (5.6, -9.0, True), (6.3, -8.45, True), (3.6, -8.45, False)):
    plate(x, y, TT, cake)
for x, y, colour in ((3.85, -8.95, (60, 100, 170)), (5.2, -8.4, (190, 60, 50)), (6.55, -8.95, (228, 224, 210)), (4.55, -9.1, (70, 130, 90))):
    mug(x, y, TT, colour)
# The card game: a pack, a heap in the middle, two hands face down where people sat, and one hand that fell to the floor.
for k in range(9):
    card(5.85 + rng.uniform(-0.12, 0.12), -8.72 + rng.uniform(-0.1, 0.1), TT + 0.002 + k * 0.0007, rng.uniform(0, 180), k % 3 != 0)
for x, y in ((3.45, -8.65), (6.35, -9.1)):
    for k in range(5):
        card(x + k * 0.028, y + 0.006 * k, TT + 0.002 + k * 0.0007, -16 + 8 * k, False)
box((5.45, -8.55, TT), (5.52, -8.45, TT + 0.025), 'fs_red')
for x, y in ((5.3, -9.75), (5.55, -9.62), (5.05, -9.9)):
    card(x, y, F + 0.004, rng.uniform(0, 180))
# A coffee pot and the sugar.
rod((4.15, -8.72, TT), (4.15, -8.72, TT + 0.19), 0.07, 'fs_steel', (200, 202, 208), sides=9, end_radius=0.052)
rod((4.19, -8.72, TT + 0.12), (4.27, -8.72, TT + 0.17), 0.012, 'fs_steel', (200, 202, 208), sides=4)
rod((3.98, -8.6, TT), (3.98, -8.6, TT + 0.08), 0.04, 'fs_white', (240, 236, 224), sides=8)
# The banner over the table, on the north wall of the kitchen.
picture_on(1, KY - 0.012, 4.9, F + 2.38, 3.6, 0.45, -1, 'fs_party')
for x in (3.0, 6.8):
    rod((x, KY - 0.03, F + 2.52), (x, KY - 0.03, F + 2.66), 0.008, 'fs_red', sides=4)
for x, colour in ((2.95, (210, 50, 45)), (6.85, (60, 100, 190))):                                 # balloons
    for dx, dz in ((0, 0), (0.17, 0.14)):
        bx = x + (dx if x > 5 else -dx)
        rod((bx, KY - 0.16, F + 2.55 + dz), (bx, KY - 0.16, F + 2.72 + dz), 0.05, 'fs_white', colour, sides=8, end_radius=0.13, caps=False)
        m.face([(bx + 0.05 * math.cos(a), KY - 0.16 + 0.05 * math.sin(a), F + 2.55 + dz) for a in np.arange(8) * math.pi / 4], (0, 0, -1), 'fs_white', colour)
        rod((bx, KY - 0.16, F + 2.72 + dz), (bx, KY - 0.16, F + 2.86 + dz), 0.13, 'fs_white', colour, sides=8, end_radius=0.02)
# The cooking side, along the east wall.
sets.kitchen(p, (EX, -8.4, F), 180, style='steel', units=('fridge', 'sink', 'unit', 'cooker', 'unit'))
sets.drinks_machine(p, (1.3, KY, F), 270, kinds=('sprunk',))
# A side table with the box of the cake, and the radio above it on the north wall.
table(7.6, 8.7, KY - 0.62, KY - 0.04, high=0.9)
box((7.75, KY - 0.55, F + 0.9), (8.15, KY - 0.15, F + 1.0), 'fs_box', fit=True, skip='z')
box((8.25, KY - 0.36, F + 0.9), (8.63, KY - 0.14, F + 1.14), 'fs_dark', (150, 110, 80))
for x in (8.35, 8.53):
    rod((x, KY - 0.36, F + 1.03), (x, KY - 0.372, F + 1.03), 0.055, 'fs_steel', (60, 62, 68), sides=10)
rod((8.6, KY - 0.25, F + 1.14), (8.75, KY - 0.25, F + 1.45), 0.006, 'fs_steel', sides=4)
picture_on(0, WX + 0.135, -7.0, F + 1.55, 0.62, 0.62, 1, 'fs_cal', frame=(120, 90, 60))
picture_on(1, ROOM_Y + 0.012, 7.2, F + 1.6, 1.4, 0.9, 1, 'fs_cork', frame=(140, 100, 66))

# The watch room: the desk looks at the door, the alarm panel and the map are on the walls beside it.
DESK_X, DESK_Y = -3.6, -8.0
box((DESK_X - 1.0, DESK_Y - 0.4, F + 0.72), (DESK_X + 1.0, DESK_Y + 0.4, F + 0.76), 'fs_wood', (180, 130, 86))
box((DESK_X - 0.96, DESK_Y - 0.36, F), (DESK_X + 0.96, DESK_Y - 0.32, F + 0.72), 'fs_dark')     # the closed front, to the door
for x0 in (DESK_X - 0.96, DESK_X + 0.46):
    box((x0, DESK_Y - 0.32, F), (x0 + 0.5, DESK_Y + 0.36, F + 0.72), 'fs_dark', faces={'Y': {'texture': 'fs_drawers', 'fit': True, 'colour': (255, 255, 255)}})
m.solid((DESK_X - 1.0, DESK_Y - 0.4, F + 0.72), (DESK_X + 1.0, DESK_Y + 0.4, F + 1.02))           # the top and what lies on it
m.solid((DESK_X - 0.96, DESK_Y - 0.36, F), (DESK_X + 0.96, DESK_Y - 0.32, F + 0.72))
for x0 in (DESK_X - 0.96, DESK_X + 0.46):
    m.solid((x0, DESK_Y - 0.32, F), (x0 + 0.5, DESK_Y + 0.36, F + 0.72))
chair(DESK_X, DESK_Y + 1.25, 270, (90, 60, 44))
# The radio set with its microphone, a ledger and a mug.
box((DESK_X - 0.75, DESK_Y - 0.25, F + 0.76), (DESK_X - 0.3, DESK_Y + 0.0, F + 0.98), 'fs_dark', (90, 92, 96))
box((DESK_X - 0.72, DESK_Y + 0.0, F + 0.87), (DESK_X - 0.34, DESK_Y + 0.004, F + 0.95), 'fs_steel', (170, 172, 176), skip='yxXzZ')
for k in range(4):
    rod((DESK_X - 0.68 + 0.1 * k, DESK_Y + 0.0, F + 0.83), (DESK_X - 0.68 + 0.1 * k, DESK_Y + 0.02, F + 0.83), 0.025, 'fs_steel', (40, 40, 44), sides=7)
rod((DESK_X - 0.2, DESK_Y + 0.05, F + 0.76), (DESK_X - 0.2, DESK_Y + 0.05, F + 0.79), 0.06, 'fs_steel', (40, 40, 44), sides=8)
rod((DESK_X - 0.2, DESK_Y + 0.05, F + 0.79), (DESK_X - 0.17, DESK_Y + 0.13, F + 0.98), 0.012, 'fs_steel', (60, 60, 66), sides=5)
rod((DESK_X - 0.17, DESK_Y + 0.13, F + 0.98), (DESK_X - 0.17, DESK_Y + 0.17, F + 1.0), 0.03, 'fs_steel', (30, 30, 34), sides=7)
quad([(DESK_X - 0.1, DESK_Y + 0.02, F + 0.762), (DESK_X + 0.34, DESK_Y + 0.02, F + 0.762), (DESK_X + 0.34, DESK_Y + 0.32, F + 0.762),
      (DESK_X - 0.1, DESK_Y + 0.32, F + 0.762)], (0, 0, 1), 'fs_white', (236, 232, 214))
box((DESK_X + 0.12 - 0.004, DESK_Y + 0.02, F + 0.762), (DESK_X + 0.12 + 0.004, DESK_Y + 0.32, F + 0.766), 'fs_red')
mug(DESK_X + 0.55, DESK_Y + 0.2, F + 0.76, (60, 100, 170))
sets.telephone(p, (DESK_X + 0.66, DESK_Y - 0.12, F + 0.76), 90, (228, 216, 182))
# The alarm panel on the west wall, with real lamps in front of the drawn ones, and the map on the north wall.
picture_on(0, WEST + 0.012, -8.4, F + 1.75, 2.4, 1.8, 1, 'fs_alarm', frame=(90, 66, 46))
box((WEST + 0.01, -9.4, F + 0.62), (WEST + 0.2, -7.4, F + 0.7), 'fs_dark')
picture_on(1, KY - 0.012, -3.6, F + 1.75, 1.9, 1.9, -1, 'fs_map', frame=(90, 66, 46))
picture_on(1, KY - 0.012, -1.1, F + 2.2, 1.4, 0.35, -1, 'fs_board', frame=(90, 66, 46))
for k in range(2):
    box((-6.95 + 0.62 * k, KY - 0.6, F), (-6.37 + 0.62 * k, KY - 0.02, F + 1.35), 'fs_file', (150, 156, 150), solid=True,
        faces={'y': {'texture': 'fs_file', 'fit': True, 'colour': (170, 176, 170)}}, skip='z')
box((-6.8, KY - 0.4, F + 1.35), (-6.5, KY - 0.15, F + 1.55), 'fs_box', fit=True, skip='z')
# A bench for those who wait, along the east wall of the watch room.
box((WX - 0.45, -9.6, F + 0.4), (WX - 0.02, -7.6, F + 0.46), 'fs_wood', WOODEN)
for y in (-9.55, -7.7):
    box((WX - 0.42, y, F), (WX - 0.05, y + 0.06, F + 0.4), 'fs_steel', (60, 62, 68))
m.solid((WX - 0.45, -9.6, F), (WX, -7.6, F + 0.46))
rod((WEST + 0.3, -11.4, F), (WEST + 0.3, -11.4, F + 1.7), 0.025, 'fs_wood', sides=6)             # the coat stand
m.solid((WEST + 0.1, -11.6, F), (WEST + 0.5, -11.2, F + 1.9))
box((WEST + 0.2, -11.52, F + 0.75), (WEST + 0.4, -11.28, F + 1.55), 'fs_cloth', (60, 66, 92))
helmet(WEST + 0.3, -11.4, F + 1.7, (236, 230, 214), 1)

# Beside the door, on the wall towards the kitchen: the rota of the watch and the clock.
sign('fs_rota', (512, 512), (34, 58, 46), [('WATCH  A', 60, 64, (232, 232, 220), 'comicbd'), ('DUTCH  -  ENGINE', 160, 46, (232, 232, 220), 'comic'),
                                           ('REYES  -  LADDER', 230, 46, (232, 232, 220), 'comic'), ('TIBBS  -  DESK', 300, 46, (232, 232, 220), 'comic'),
                                           ('OKADA  -  COOKS', 370, 46, (240, 214, 120), 'comic'), ('CAKE AT 1!', 450, 54, (240, 170, 160), 'comicbd')])
picture_on(0, WX - 0.012, -8.6, F + 1.75, 1.1, 1.1, -1, 'fs_rota', frame=(150, 108, 74))
rod((WX - 0.002, -6.6, F + 2.2), (WX - 0.04, -6.6, F + 2.2), 0.19, 'fs_white', (240, 238, 228), sides=14)
box((WX - 0.047, -6.61, F + 2.2), (WX - 0.042, -6.59, F + 2.34), 'fs_dark', (40, 40, 40))
box((WX - 0.047, -6.7, F + 2.19), (WX - 0.042, -6.6, F + 2.21), 'fs_dark', (40, 40, 40))
chair(DESK_X - 0.35, DESK_Y - 1.15, 90, (90, 60, 44))
flat(DESK_X - 1.5, DESK_X + 2.0, DESK_Y - 1.6, DESK_Y + 1.3, F + 0.006, 1, 'fs_red', 1.4, colour=(150, 84, 66))

# In the hall: two ladders on the inside of the fourth gate, and a hose cart in front of it.
for z in (F + 1.55, F + 2.25):
    for dz in (0, 0.42):
        box((11.9, SOUTH + 0.08, z + dz), (16.6, SOUTH + 0.13, z + dz + 0.06), 'fs_wood', (224, 184, 128))
    for k in range(11):
        box((12.1 + 0.42 * k, SOUTH + 0.09, z + 0.06), (12.14 + 0.42 * k, SOUTH + 0.12, z + 0.42), 'fs_wood', (200, 160, 110), skip='zZ')
    for x in (12.6, 15.9):
        box((x, SOUTH + 0.01, z - 0.05), (x + 0.07, SOUTH + 0.17, z), 'fs_steel', (60, 62, 68))
for x in (12.6, 13.55):
    for a_ in range(8):
        q0, q1 = (a_ * math.pi / 4 - 0.05, (a_ + 1) * math.pi / 4 + 0.05)     # overlapping, so that the joints are closed
        rod((x, -23.9 + 0.36 * math.cos(q0), F + 0.42 + 0.36 * math.sin(q0)), (x, -23.9 + 0.36 * math.cos(q1), F + 0.42 + 0.36 * math.sin(q1)), 0.045,
            'fs_cloth', (44, 42, 46), sides=4, caps=False)
    for a_ in range(3):
        q0 = a_ * math.pi / 3
        rod((x, -23.9 - 0.34 * math.cos(q0), F + 0.42 - 0.34 * math.sin(q0)), (x, -23.9 + 0.34 * math.cos(q0), F + 0.42 + 0.34 * math.sin(q0)), 0.012,
            'fs_steel', (160, 40, 34), sides=4)
rod((12.66, -23.9, F + 0.45), (13.49, -23.9, F + 0.45), 0.24, 'fs_cloth', TAN, sides=12)                 # the hose that is wound on it
for x in (12.62, 13.53):
    rod((x, -23.9, F + 0.42), (x, -23.2, F + 0.95), 0.022, 'fs_steel', (170, 36, 30), sides=5)
rod((12.62, -23.2, F + 0.95), (13.53, -23.2, F + 0.95), 0.022, 'fs_steel', (170, 36, 30), sides=5)
m.solid((12.55, -24.28, F), (13.6, -23.2, F + 0.95))

# The day room upstairs: a pool table, and a sofa that looks at the television.
PX0, PX1, PY0, PY1 = -5.75, -3.55, -8.75, -7.6
box((PX0, PY0, U + 0.62), (PX1, PY1, U + 0.8), 'fs_dark', (170, 120, 90))
quad([(PX0 + 0.09, PY0 + 0.09, U + 0.801), (PX1 - 0.09, PY0 + 0.09, U + 0.801), (PX1 - 0.09, PY1 - 0.09, U + 0.801), (PX0 + 0.09, PY1 - 0.09, U + 0.801)],
     (0, 0, 1), 'fs_cloth', (44, 132, 76))
for x0, x1, y0, y1 in ((PX0, PX1, PY0, PY0 + 0.09), (PX0, PX1, PY1 - 0.09, PY1), (PX0, PX0 + 0.09, PY0 + 0.09, PY1 - 0.09), (PX1 - 0.09, PX1, PY0 + 0.09, PY1 - 0.09)):
    box((x0, y0, U + 0.8), (x1, y1, U + 0.84), 'fs_dark', (190, 140, 100))
for x in (PX0 + 0.1, PX1 - 0.25):
    for y in (PY0 + 0.1, PY1 - 0.25):
        box((x, y, U), (x + 0.15, y + 0.15, U + 0.62), 'fs_dark')
m.solid((PX0, PY0, U), (PX1, PY1, U + 0.9))
for k, colour in enumerate(((240, 240, 232), (200, 40, 30), (230, 190, 40), (40, 70, 170), (30, 30, 30), (50, 130, 60))):
    x, y = (PX0 + 0.3, PY0 + 0.6) if k == 0 else (PX0 + 1.5 + 0.13 * (k % 3), PY0 + 0.45 + 0.14 * (k // 2))
    middle = U + 0.8285                                                          # two halves with slanted sides look round
    rod((x, y, middle - 0.027), (x, y, middle), 0.017, 'fs_white', colour, sides=6, end_radius=0.0285, caps=False)
    rod((x, y, middle), (x, y, middle + 0.027), 0.0285, 'fs_white', colour, sides=6, end_radius=0.015)
rod((PX0 + 0.15, PY0 + 0.95, U + 0.865), (PX0 + 1.35, PY0 + 0.3, U + 0.87), 0.012, 'fs_wood', (220, 180, 120), sides=5)
# The sofa with its back to the pool table, and the television against the north wall.
SOFA_X, SOFA_Y = -3.9, -5.95
GREEN = (96, 116, 84)
box((SOFA_X - 1.1, SOFA_Y - 0.45, U + 0.1), (SOFA_X + 1.1, SOFA_Y + 0.4, U + 0.38), 'fs_cloth', GREEN)
box((SOFA_X - 1.1, SOFA_Y - 0.62, U + 0.1), (SOFA_X + 1.1, SOFA_Y - 0.4, U + 0.92), 'fs_cloth', GREEN)
for x0 in (SOFA_X - 1.28, SOFA_X + 1.1):
    box((x0, SOFA_Y - 0.62, U + 0.05), (x0 + 0.18, SOFA_Y + 0.42, U + 0.64), 'fs_cloth', GREEN)
for x0 in (SOFA_X - 1.08, SOFA_X + 0.02):
    box((x0, SOFA_Y - 0.4, U + 0.38), (x0 + 1.06, SOFA_Y + 0.42, U + 0.5), 'fs_cloth', (112, 134, 98))
m.solid((SOFA_X - 1.28, SOFA_Y - 0.62, U), (SOFA_X + 1.28, SOFA_Y - 0.4, U + 0.92))
m.solid((SOFA_X - 1.28, SOFA_Y - 0.4, U), (SOFA_X + 1.28, SOFA_Y + 0.45, U + 0.5))
box((SOFA_X - 0.6, UY - 0.55, U), (SOFA_X + 0.6, UY - 0.02, U + 0.34), 'fs_wood', (150, 108, 74), solid=True, skip='z')
box((SOFA_X - 0.36, UY - 0.5, U + 0.34), (SOFA_X + 0.36, UY - 0.06, U + 0.9), 'fs_dark', (120, 100, 90), solid=True)
quad([(SOFA_X - 0.3, UY - 0.501, U + 0.42), (SOFA_X + 0.18, UY - 0.501, U + 0.42), (SOFA_X + 0.18, UY - 0.501, U + 0.84), (SOFA_X - 0.3, UY - 0.501, U + 0.84)],
     (0, -1, 0), 'fs_steel', (60, 70, 66))
for z in (0.48, 0.6):
    rod((SOFA_X + 0.27, UY - 0.5, U + z), (SOFA_X + 0.27, UY - 0.52, U + z), 0.025, 'fs_steel', sides=6)
table(SOFA_X - 0.6, SOFA_X + 0.6, SOFA_Y + 0.9, SOFA_Y + 1.45, high=0.42, z=U)
mug(SOFA_X - 0.3, SOFA_Y + 1.15, U + 0.42, (60, 100, 170))
box((SOFA_X + 0.05, SOFA_Y + 1.0, U + 0.42), (SOFA_X + 0.45, SOFA_Y + 1.3, U + 0.432), 'fs_box', fit=True, skip='z')
def worn_rug(x0, x1, y0, y1, colour=(255, 255, 255)):
    quad([(x0, y0, U + 0.008), (x1, y0, U + 0.008), (x1, y1, U + 0.008), (x0, y1, U + 0.008)], (0, 0, 1), 'fs_rug', colour, fit=True)


worn_rug(SOFA_X - 1.5, SOFA_X + 1.5, SOFA_Y - 0.55, SOFA_Y + 2.0)
# An armchair turned to the sofa, and a bookcase on the south wall.
AX, AY = -6.35, -5.0
box((AX - 0.42, AY - 0.38, U + 0.08), (AX + 0.42, AY + 0.38, U + 0.46), 'fs_cloth', (150, 98, 60))
box((AX - 0.44, AY - 0.38, U + 0.46), (AX - 0.22, AY + 0.38, U + 0.98), 'fs_cloth', (150, 98, 60))
for y0 in (AY - 0.5, AY + 0.38):
    box((AX - 0.44, y0, U + 0.05), (AX + 0.42, y0 + 0.12, U + 0.66), 'fs_cloth', (132, 86, 52))
m.solid((AX - 0.44, AY - 0.5, U), (AX + 0.42, AY + 0.5, U + 0.66))
m.solid((AX - 0.44, AY - 0.38, U + 0.66), (AX - 0.22, AY + 0.38, U + 1.1))
DW = SX0 - T                 # the east wall of the day room
box((DW - 0.3, -5.6, U), (DW, -3.9, U + 1.2), 'fs_wood', (132, 92, 62), skip='X')
for z in (0.2, 0.7):                                                                     # two shelves of books
    quad([(DW - 0.302, -5.52, U + z), (DW - 0.302, -3.98, U + z), (DW - 0.302, -3.98, U + z + 0.42), (DW - 0.302, -5.52, U + z + 0.42)], (-1, 0, 0),
         'fs_dark', (70, 50, 40))
    y = -5.5
    for k, wide in enumerate((0.13, 0.09, 0.16, 0.11, 0.08, 0.14, 0.1, 0.17)):
        high = (0.36, 0.3, 0.33, 0.38)[(k + int(z * 10)) % 4]
        colour = ((140, 52, 44), (58, 80, 120), (70, 100, 66), (176, 140, 72), (200, 190, 165))[(k * 2 + int(z * 10)) % 5]
        quad([(DW - 0.308, y, U + z), (DW - 0.308, y + wide, U + z), (DW - 0.308, y + wide, U + z + high), (DW - 0.308, y, U + z + high)], (-1, 0, 0),
             'fs_white', colour)
        y += wide + 0.012 + (0.2 if k == 5 else 0)
m.solid((DW - 0.31, -5.6, U), (DW, -3.9, U + 1.2))
# The rack for the cues.
box((DW - 0.04, -8.95, U + 0.75), (DW, -8.35, U + 0.85), 'fs_dark', (170, 120, 90), skip='X')
box((DW - 0.04, -8.95, U + 1.75), (DW, -8.35, U + 1.85), 'fs_dark', (170, 120, 90), skip='X')
for k in range(3):
    rod((DW - 0.06, -8.83 + 0.18 * k, U + 0.55), (DW - 0.06, -8.83 + 0.18 * k, U + 2.0), 0.014, 'fs_wood', (220, 180, 120), sides=4, caps=False)
# A shelf with cups that the watch won, and a small table for two with a chess board.
box((DW - 0.3, -7.6, U + 1.6), (DW - 0.002, -5.9, U + 1.64), 'fs_wood')
for k in range(4):
    y = -7.35 + 0.42 * k
    high = 0.14 + 0.05 * (k % 2)
    rod((DW - 0.16, y, U + 1.64), (DW - 0.16, y, U + 1.69), 0.06, 'fs_dark', sides=8)
    rod((DW - 0.16, y, U + 1.69), (DW - 0.16, y, U + 1.69 + high * 0.5), 0.015, 'fs_plain', (230, 190, 80), sides=6)
    rod((DW - 0.16, y, U + 1.69 + high * 0.5), (DW - 0.16, y, U + 1.69 + high), 0.02, 'fs_plain', (214, 170, 64), sides=6, end_radius=0.075)
# Old photographs in one picture, and the calendar.
pics = Image.new('RGB', (512, 512))
for k, (eye, target, old) in enumerate(((p.world((12.0, -52.0, F + 9.0))[0], p.world((3.0, -24.0, F + 3.0))[0], True),
                                        ((2040.0, 1180.0, 40.0), (2190.0, 1290.0, 22.0), False),
                                        (p.world((-30.0, -40.0, F + 4.0))[0], p.world((0.0, -24.0, F + 3.0))[0], True),
                                        ((2075.0, 2100.0, 45.0), (1950.0, 1900.0, 15.0), False))):
    pics.paste(pictures.photo(eye, target, (256, 256), radius=150, old=old).convert('RGB'), ((k % 2) * 256, (k // 2) * 256))
p.texture('fs_pics', pics)


def photo_on(axis, at, centre, z, facing, k, width=0.62, height=0.46):
    """One of the four photographs, in a flat dark frame."""
    picture_on(axis, at + facing * 0.012, centre, z, width, height, facing, 'fs_pics',
               uv=((k % 2) * 0.5 + 0.002, (k // 2) * 0.5 + 0.06, (k % 2) * 0.5 + 0.498, (k // 2) * 0.5 + 0.44))
    picture_on(axis, at + facing * 0.008, centre, z, width + 0.08, height + 0.08, facing, 'fs_dark')


photo_on(1, CY + T, -5.6, U + 1.6, 1, 0)
photo_on(1, CY + T, -4.6, U + 1.55, 1, 1)
photo_on(0, SX1 + T, -7.6, U + 1.6, 1, 2)
photo_on(1, CY - T, 0.6, U + 1.6, -1, 3)
photo_on(1, CY - T, 5.4, U + 1.6, -1, 1)
photo_on(1, ROOM_Y, 8.6, U + 1.6, 1, 0)
picture_on(0, DW - 0.012, -4.75, U + 1.75, 0.55, 0.55, -1, 'fs_cal', frame=(120, 90, 60))
# A worn runner along the passage.
worn_rug(1.0, 10.0, -11.35, -10.3, (214, 204, 196))

# The dormitory: six beds with their heads to the north wall, lockers along the south wall, a chest at each foot.
BEDS = (7.65, 9.37, 11.09, 12.81, 14.53, 16.25)


def bed(x, blanket, made):
    y1 = UY - 0.06
    y0 = y1 - 2.05
    frame_ = (70, 74, 84)
    for bx in (x - 0.48, x + 0.44):
        for by, high in ((y0, 0.62), (y1 - 0.04, 0.95)):
            box((bx, by, U), (bx + 0.04, by + 0.04, U + high), 'fs_steel', frame_, skip='z')
    for by, high in ((y0, 0.58), (y1 - 0.04, 0.9)):
        box((x - 0.44, by, U + high - 0.05), (x + 0.44, by + 0.04, U + high), 'fs_steel', frame_)
    box((x - 0.47, y0 + 0.03, U + 0.3), (x + 0.47, y1 - 0.03, U + 0.48), 'fs_white', (222, 216, 200))
    box((x - 0.33, y1 - 0.5, U + 0.48), (x + 0.33, y1 - 0.12, U + 0.58), 'fs_white', (244, 240, 230))
    if made:
        box((x - 0.485, y0 + 0.02, U + 0.36), (x + 0.485, y1 - 0.6, U + 0.52), 'fs_cloth', blanket)
    else:
        # Thrown back by someone who left in a hurry.
        box((x - 0.485, y0 + 0.02, U + 0.36), (x + 0.485, y0 + 0.9, U + 0.52), 'fs_cloth', blanket)
        box((x - 0.2, y0 + 0.9, U + 0.48), (x + 0.6, y0 + 1.35, U + 0.6), 'fs_cloth', blanket)
    m.solid((x - 0.48, y0, U), (x + 0.48, y1, U + 0.55))
    box((x - 0.35, y0 - 0.45, U), (x + 0.35, y0 - 0.08, U + 0.36), 'fs_dark', (150, 110, 80), solid=True, skip='z')


for k, x in enumerate(BEDS):
    bed(x, ((90, 100, 140), (150, 66, 58))[k % 2], made=k not in (1, 4))
    picture_on(1, CY + T + 0.545, 7.45 + 0.5 * k, U + 2.14, 0.4, 0.085, 1, 'fs_tags', uv=((k % 2) * 0.5 + 0.01, (k // 2) * 0.333 + 0.02, (k % 2) * 0.5 + 0.49, (k // 2) * 0.333 + 0.31))
    lx = 7.2 + 0.5 * k
    box((lx, CY + T + 0.01, U), (lx + 0.48, CY + T + 0.54, U + 2.0), 'fs_steel', (120, 134, 140), solid=True,
        faces={'Y': {'texture': 'fs_locker', 'fit': True, 'colour': (150, 170, 176)}}, skip='z')
for x in (8.51, 11.95, 15.39):
    box((x - 0.22, UY - 0.29, U), (x + 0.22, UY - 0.07, U + 0.55), 'fs_dark', (160, 120, 90), solid=True, skip='z')
    rod((x, UY - 0.18, U + 0.55), (x, UY - 0.18, U + 0.72), 0.018, 'fs_steel', sides=5)
    rod((x, UY - 0.18, U + 0.72), (x, UY - 0.18, U + 0.87), 0.12, 'fs_white', (244, 222, 170), sides=7, end_radius=0.07, caps=False)
    m.face([(x, UY - 0.18, U + 0.87) + 0.07 * c for c in sets._ring(np.array((0.0, 0, 1)), 7)[:-1]], (0, 0, 1), 'fs_white', (244, 222, 170))
for x, y in ((10.15, -6.3), (13.6, -6.2)):                                                       # shoes left by the beds
    for dx in (0, 0.17):
        rod((x + dx, y, U + 0.05), (x + dx + 0.02, y - 0.22, U + 0.05), 0.055, 'fs_dark', (90, 70, 60), sides=6)
box((13.6, -9.7, U), (16.0, -9.0, U + 0.74), 'fs_wood', (170, 122, 82), solid=True, skip='z')   # a long chest for blankets
for k in range(3):
    box((13.7 + 0.75 * k, -9.62, U + 0.74), (14.3 + 0.75 * k, -9.08, U + 0.9), 'fs_cloth', ((90, 100, 140), (150, 66, 58), (200, 190, 160))[k], skip='z')
worn_rug(12.2, 14.8, -8.5, -6.9, (200, 214, 226))

m.make()
g.make(glass=True)

# ------------------------------------------------------------------------------------------------------------- the doors
watch_door = p.door('office', (WATCH_DOOR[0] - 0.03, BACK + 0.1, F), 0)
kitchen_door = p.door('glass', (KITCHEN_DOOR[0] - 0.03, BACK + 0.1, F), 0)
dorm_door = p.door('panel', (DORM_DOOR[0] - 0.03, BACK + 0.1, U), 0)
day_door = p.door('panel', (DAY_DOOR[0] - 0.03, CY, U), 0)
bed_door = p.door('panel', (BED_DOOR[0] - 0.03, CY, U), 0)

# ------------------------------------------------------------------------------------------------------------- what the checks must know
stairs.add(p, (sum(STAIR_X) / 2, STAIR_FOOT_Y, F), (sum(STAIR_X) / 2, STAIR_TOP_Y, U), sx1 - sx0, STEPS)
for x0, x1 in OPEN:
    # The front above a gate goes back in a step up to 2.5 m, so a view that rises through the gate leaves it above the gate.
    p.opening((x0, -25.51, F), (x1, SOUTH, GATE_TOP + 0.45))
# Three occluders of the game stand where the hall now is, so the game would not draw what is in it.
p.map_lines += ['NoOccluder=1746.81, 2107.8, -1.38777', 'NoOccluder=1741.25, 2095.75, -1.38777', 'NoOccluder=1760.32, 2093.03, -1.38777']
for words in ('floor: a hole of 273.97 m2', 'floor: people fall through a hole of 282.87 m2'):
    p.explain(words, 'the engine hall is two floors high; the gallery around the upper floor has solid rails')
p.opening((-7.30, -25.51, WIN_LOW), (17.21, SOUTH, WIN_HIGH))
p.opening((-7.30, NORTH, WIN_LOW), (17.21, -2.65, WIN_HIGH))
p.opening((-7.84, FRONT_GLASS, WIN_LOW), (WEST, BACK_GLASS, WIN_HIGH), axis=0)
p.opening((EAST, FRONT_GLASS, WIN_LOW), (17.78, BACK_GLASS, WIN_HIGH), axis=0)


def W(x, y, z):
    return p.world((x, y, z))[0]


# ------------------------------------------------------------------------------------------------------------- the zone and the sound
a, b_ = W(-7.9, -25.6, F - 1), W(17.85, -2.6, TOP + 0.4)
p.ini = '''[Indoor.FireStationLV]
; a block that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Las Venturas Fire Station
Sky=4
Windows=1
''' % (*a, *b_)

music.add(p, 'radio', (8.44, KY - 0.38, F + 1.02), 'Radio X', hours=(8, 23), volume=0.3, reach=14,
          doors=[((x0 + x1) / 2, -24.9, F) for x0, x1 in OPEN])

# ------------------------------------------------------------------------------------------------------------- the watch and its day
h = life.Home(p)


def spot(name, point, x, y, look, action, z=F):
    h.spot(name, point, (x, y), look, action, z)


for name, x, y, z in (('street', 2.0, -27.0, F), ('gate', 2.0, -23.6, F), ('bay', 1.8, -16.4, F), ('reserve', -1.6, -19.3, F), ('boots', -1.3, -13.6, F),
                      ('wdoor', -2.4, -13.0, F), ('watch', -2.4, -10.6, F), ('desk', -1.9, DESK_Y + 0.75, F), ('kpass', 4.5, -13.3, F),
                      ('kitchen', 4.5, -10.6, F), ('table_w', 1.9, -7.5, F), ('table_e', 7.55, -7.5, F), ('north', 4.5, -6.6, F), ('kw', 1.6, -10.4, F), ('west', -4.0, -14.0, F),
                      ('hose', -6.1, -14.0, F), ('door_out', 3.0, -25.9, F)):
    h.point(name, x, y, z)
h.link('door_out', 'gate', 'bay', 'kpass', 'kitchen', 'kw', 'table_w', 'north', 'table_e')
h.link('street', 'door_out')
h.link('bay', 'reserve')
h.link('bay', 'boots', 'wdoor', 'watch', 'desk')
h.link('boots', 'west')
spot('wash_side', 'reserve', -2.05, -20.3, (-1, 0), 'wash')
spot('look_back', 'west', -4.0, -14.75, (0, -1), 'look')
spot('desk', 'desk', DESK_X, DESK_Y + 1.25, (0, -1), 'sit')
spot('cards_a', 'table_w', TX0 - 0.55, -8.75, (1, 0), 'at_table')
spot('cards_b', 'table_e', TX1 + 0.55, -8.75, (-1, 0), 'at_table')
spot('hose_look', 'bay', 0.4, -15.6, (-1, -0.3), 'stand')
spot('gate_stand', 'gate', 4.0, -23.8, (0, -1), 'stand')
h.away(34.0, -34.0, F)
h.away(-22.0, -34.0, F)
h.away_during('TRIA', 'TAXIODD')                       # both pass close to the front of the station
h.person(277, 'man', {7: 'wash_side', 12: 'cards_a', 14: 'wash_side', 19: 'cards_a', 0: 'out'})
h.person(278, 'man', {7: 'look_back', 12: 'cards_b', 14: 'look_back', 17: 'gate_stand', 19: 'cards_b', 0: 'out'})
h.person(279, 'man', {7: 'desk', 19: 'out'})
h.person(276, 'man', {22: 'desk', 6: 'out', 12: 'hose_look', 14: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
p.street = W(2.0, -28.0, F + 0.3)
p.goals = {name: W(*q) for name, q in (
    ('inside gate two', (1.8, -22.0, F + 0.1)), ('inside gate three', (8.0, -22.0, F + 0.1)), ('at the engine', (-1.7, -19.5, F + 0.1)),
    ('at the hose rack', (-6.1, -14.0, F + 0.1)), ('at the boots', (1.5, -13.3, F + 0.1)), ('at the axes', (6.8, -13.0, F + 0.1)),
    ('at the bench', (14.5, -13.3, F + 0.1)), ('at the hose cart', (14.4, -23.0, F + 0.1)), ('in the watch room', (-2.4, -9.6, F + 0.1)), ('behind the desk', (-1.9, -6.6, F + 0.1)),
    ('at the map', (-3.6, -5.6, F + 0.1)), ('in the kitchen', (2.0, -9.0, F + 0.1)), ('at the cooker', (8.2, -8.0, F + 0.1)),
    ('foot of the stair', (16.4, STAIR_FOOT_Y - 0.5, F + 0.1)), ('on the gallery', (13.5, -12.8, U + 0.1)), ('in the passage', (4.0, -10.8, U + 0.1)),
    ('in the dormitory', (11.45, -8.2, U + 0.1)), ('by the far bed', (15.4, -6.6, U + 0.1)), ('in the day room', (-2.2, -6.0, U + 0.1)),
    ('at the pool table', (-2.6, -8.4, U + 0.1)))}
EYES = [W(x, y, z) for x, y, z in (
    (1.8, -22.5, F + 1.7), (8.0, -22.0, F + 1.7), (1.8, -15.0, F + 1.7), (14.0, -20.0, F + 1.7), (-5.5, -14.5, F + 1.7), (-2.0, -22.8, F + 1.7),
    (8.0, -15.0, F + 2.5), (-2.4, -10.0, F + 1.7), (-5.5, -6.0, F + 1.7), (2.0, -10.5, F + 1.7), (8.0, -6.5, F + 1.7), (16.4, -15.0, U + 1.5),
    (12.5, -13.0, U + 1.7), (13.0, -8.0, U + 1.7), (8.5, -7.0, U + 1.7), (2.0, -10.8, U + 1.7), (12.0, -10.8, U + 1.7), (-2.2, -8.5, U + 1.7),
    (-4.5, -4.5, U + 1.7))]
DOORS = ()

VIEWS = {   # name: (eye, target) in the frame of the building
    'street': ((10.0, -46.0, F + 4.5), (4.0, -24.0, F + 2.6)),
    'gates': ((3.5, -31.0, F + 1.7), (1.0, -16.0, F + 2.0)),
    'hall_east': ((-1.0, -23.5, F + 2.4), (12.0, -13.0, F + 1.4)),
    'engine': ((1.6, -23.6, F + 2.2), (-5.0, -17.0, F + 1.2)),
    'hoses': ((-2.0, -13.2, F + 1.9), (-7.0, -21.0, F + 1.2)),
    'boots': ((0.6, -15.6, F + 1.7), (1.4, -12.0, F + 1.0)),
    'axes': ((6.6, -15.6, F + 1.7), (8.0, -12.0, F + 1.1)),
    'stair': ((8.0, -22.0, F + 2.6), (16.0, -14.0, F + 2.2)),
    'gallery': ((16.4, -13.0, U + 1.7), (2.0, -19.0, U - 3.5)),
    'watch': ((-0.6, -11.2, F + 1.8), (-5.0, -6.0, F + 1.1)),
    'alarm': ((-2.0, -7.0, F + 1.7), (-7.1, -9.0, F + 1.4)),
    'kitchen': ((1.0, -11.3, F + 2.3), (6.0, -7.4, F + 0.8)),
    'table': ((2.3, -10.0, F + 2.0), (5.2, -8.6, F + 0.7)),
    'cooking': ((5.0, -6.0, F + 1.9), (10.2, -9.0, F + 0.9)),
    'dorm': ((7.5, -9.0, U + 2.3), (14.0, -5.0, U + 0.5)),
    'dayroom': ((-1.5, -9.4, U + 2.2), (-5.2, -5.5, U + 0.6)),
    'passage': ((-3.0, -10.6, U + 1.7), (10.0, -11.0, U + 0.9)),
}


def picture(name, size=(800, 500)):
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, 80)


def contact(images, columns=2):
    w_, h_ = images[0].size
    out = Image.new('RGB', (w_ * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w_ * (i % columns), h_ * (i // columns)))
    return out


if __name__ == '__main__':
    folder = p.save()
    wanted = [a for a in sys.argv[1:] if a in VIEWS]
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    if wanted:
        for name in wanted:
            picture(name, (1600, 1000)).save(os.path.join(tmp, name + '.png'))
    if 'pictures' not in sys.argv[1:] and not wanted:
        problems = sets.clashes(p) + p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
    print(folder)
    if not wanted:
        contact([picture(n) for n in ('gates', 'engine', 'kitchen', 'dorm')]).save(os.path.join(folder, 'progress.png'))
        contact([picture(n) for n in VIEWS]).save(os.path.join(folder, 'views.png'))
