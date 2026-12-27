"""The household goods shop of Palomino Creek with the flat of its owner above: our first building with two floors.

The shop window, the shop door, the red door beside it, the side door and the back door are all real. The red door and the
shop both lead to an open staircase along the south wall. Upstairs are a living room with a kitchen, a bedroom and a
bathroom. Everything is in the frame of the building, which is not turned: +x is the street (east), +y is north.
The owner of the shop lives in the flat over it. That is why the stair is open to the shop and they walk through it at night.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import life
import looks
import music
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('PalominoShopFlat', 'sw_shopflat01', (2328, 18), 12660)
B = p.building
ORIGIN = B.position


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---- the measures
F, C0, F1, C1 = 0.10, 3.95, 4.25, 7.15           # floor, ceiling, upper floor, upper ceiling
X0, X1, Y0, Y1 = -5.74, 5.76, -4.09, 3.75        # inner faces of the outer walls
OUT_W, OUT_E, OUT_S, OUT_N = -5.99, 6.01, -4.34, 4.0
RECESS_X, RECESS = 5.01, (-0.39, 2.38)           # the porch of the shop door, 2.44 m high
GLAZING = (-1.75, 3.68)                          # the shop window from one side to the other
DOOR_HIGH = F + 2.07
RED = (-3.685, -2.795)                           # openings of the doors, 0.89 m wide
SIDE = (-4.525, -3.635)
BACK = (2.125, 3.015)
SHOP = (0.55, 1.44)
STAIR_FOOT, TREAD, STEPS = 4.1, 0.26, 24
RISE = (F1 - F) / STEPS
STAIR_TOP = STAIR_FOOT - (STEPS - 1) * TREAD     # where the last riser is, the upper floor starts here
STAIR_N = -2.89                                  # the open side of the stair
STRING_N = -2.83
WELL = (STAIR_TOP, 2.1)                          # the opening in the upper floor, x
STORE_X = -2.6                                   # the wall between the shop and its store room
BATH_X, BATH_Y, BED_X = -3.1, -1.55, -3.1        # the walls upstairs, their west or south face
THICK = 0.1
FRONT_WINDOWS = ((-3.38, -2.34), (-1.39, 1.07), (2.03, 3.05))   # y, the same on the back
SIDE_WINDOW = (1.82, 4.28)                                       # x, north and south
SILL, HEAD = 5.29, 6.95

# ---- textures of the game
for name, archive in (('mp_diner_wood', 'burg_1'), ('whiteceil_int', 'svvgmid'), ('cj_wood5', 'cj_office'), ('ah_wpaper12', 'sweetsmain'),
                      ('ah_blu_paper2', 'svlamid'), ('ab_tile1', 'sweetsmain')):
    p.texture(name, like=(archive, name))
for name in ('mcstraps_wall2', 'ws_stationfloor', 'cj_white_wall2', 'mp_gs_kitchwall', 'mp_apt1_bathfloor1', 'ah_pnwainscot12',
             'cj_wood1', 'ah_curtains1', 'mp_cloth_subwall', 'ab_rug', 'ah_bantisto', 'chipboard_256128', 'metalic_64'):
    p.texture(name, like=(sets.TEXTURES[name], name))


# ---- the windows of the building, with glass that people can see through. The frames stay as they are.
def clear_glass(name, texture, panes):
    """panes: (x0, y0, x1, y1) in points of the texture at 1024 x 1024."""
    a = np.array(Image.fromarray(txd.image(B.archive, texture)).convert('RGBA').resize((1024, 1024), Image.LANCZOS))
    a[..., 3] = 255
    for x0, y0, x1, y1 in panes:
        a[y0:y1, x0:x1, 3] = 55
    p.texture(name, Image.fromarray(a, 'RGBA').resize((512, 512), Image.LANCZOS), plain=True)


NINE = [(x0, y0, x1, y1) for x0, x1 in ((36, 164), (192, 322), (348, 480), (536, 672), (694, 830), (856, 990))
        for y0, y1 in ((38, 164), (188, 318), (338, 470))]
clear_glass('ar_sf_upwin', 'ws_boxhouse_wins1', NINE + [(44, 550, 248, 668), (268, 550, 474, 668), (44, 714, 250, 962),
                                                       (268, 714, 474, 962), (546, 532, 734, 760), (794, 532, 984, 760),
                                                       (546, 780, 734, 996), (794, 780, 984, 996)])
clear_glass('ar_sf_shopwin', 'sw_wind08', [(66, 60, 474, 300), (538, 56, 956, 298), (60, 338, 474, 998), (534, 336, 962, 998)])
clear_glass('ar_sf_doorwin', 'sw_door09', [])
GLASS_OF = {'ws_boxhouse_wins1': 'ar_sf_upwin', 'sw_wind08': 'ar_sf_shopwin', 'sw_door09': 'ar_sf_doorwin'}

# Door openings: (low, high, axis of the wall). Each one goes from our wall to the outside of the building.
DOORWAYS = {
    'red': ((X1 - 0.02, RED[0], F), (OUT_E, RED[1], DOOR_HIGH), 0),
    'side': ((SIDE[0], OUT_S, F), (SIDE[1], Y0 + 0.02, DOOR_HIGH), 1),
    'back': ((OUT_W, BACK[0], F), (X0 + 0.02, BACK[1], DOOR_HIGH), 0),
    'shop': ((4.90, SHOP[0], F), (5.02, SHOP[1], DOOR_HIGH), 0),
}

# ---------------------------------------------------------------------------------------------------- the building
panes = []          # the glass faces that we take out of the building and build again
parts = []
for q in B.parts:
    for low, high, _ in DOORWAYS.values():
        q = cut.part(q, (low[0] - 0.012, low[1] - 0.001, 0.05), (high[0] + 0.012, high[1] + 0.001, high[2]))
    glass = [i for i in range(len(q.t)) if q.texture(i) in GLASS_OF]
    if glass:
        g = q.keep(glass)
        g.materials = [dict(m, texture=GLASS_OF[m['texture']], colour=(255, 255, 255, 255)) for m in g.materials]
        g.extension = b''
        panes.append(g)
    parts.append(q.keep([i for i in range(len(q.t)) if q.texture(i) not in GLASS_OF]))
solid = cut.collision(B.collision, (X0, Y0, 0.0), (X1, Y1, 7.6))
for low, high, axis in DOORWAYS.values():
    deep = np.where(np.arange(2) == axis, 0.015, 0.001)  # the solid walls are 1 cm thicker than the visible ones
    solid = cut.collision(solid, (*(low[:2] - deep), 0.0), (*(high[:2] + deep), high[2]))
for x0, x1, y0, y1, z0, z1 in ((X1, 6.02, GLAZING[0], RECESS[0], 0.0, C0), (X1, 6.02, RECESS[1], GLAZING[1], 0.0, C0),
                               (X1, 6.02, RECESS[0], RECESS[1], 2.45, C0)):
    solid = cut.collision(solid, (x0, y0, z0), (x1, y1, z1))
for x0, x1, y0, y1, z0, z1 in [(X1, OUT_E, a, b, SILL, HEAD) for a, b in FRONT_WINDOWS] \
        + [(OUT_W, X0, a, b, SILL, HEAD) for a, b in FRONT_WINDOWS] \
        + [(*SIDE_WINDOW, Y1, OUT_N, SILL, HEAD), (*SIDE_WINDOW, OUT_S, Y0, SILL, HEAD)]:
    solid = cut.collision(solid, (x0 - 0.002, y0 - 0.002, z0), (x1 + 0.002, y1 + 0.002, z1))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------- our shell
frame = sets.Set(p, 'shell', (0, 0, 0), -90, 1)   # facing -90: the frame of the set is the frame of the building


def box_solid(m, x0, x1, y0, y1, z0, z1):
    m.solid((x0, y0, z0), (x1, y1, z1))


def model(m, name):
    return p.make([m.part()], (0, 0, 0), m.collision, rows=B.rows, name=name)


def rects(u0, u1, v0, v1, holes):
    """The rectangle without the holes, as rectangles."""
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(m, axis, at, facing, u0, u1, z0, z1, texture, holes=(), tile=2.0, deep=0.12, colour=(255, 255, 255)):
    """An upright wall face at `at` along `axis`, seen towards facing (+1 or -1), solid behind."""
    for a, b, c, d in rects(u0, u1, z0, z1, holes):
        ring = [(a, c), (b, c), (b, d), (a, d)]
        pts = [(at, u, z) if axis == 0 else (u, at, z) for u, z in ring]
        normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
        m.face(pts, normal, texture, colour, tile)
        lo, hi = sorted((at, at - facing * deep))
        if axis == 0:
            box_solid(m, lo, hi, a, b, c, d)
        else:
            box_solid(m, a, b, lo, hi, c, d)


def flat(m, x0, x1, y0, y1, z, up, texture, tile=2.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), texture, colour, tile)


def skirting(m, axis, at, facing, u0, u1, z, holes=()):
    for a, b, _, _ in rects(u0, u1, 0, 1, [(h[0], h[1], 0, 1) for h in holes]):
        lo, hi = sorted((at, at + facing * 0.018))
        if axis == 0:
            m.box((lo, a, z), (hi, b, z + 0.11), 'cj_wood5', skip='z' + ('x' if facing > 0 else 'X'))
        else:
            m.box((a, lo, z), (b, hi, z + 0.11), 'cj_wood5', skip='z' + ('y' if facing > 0 else 'Y'))


def window_reveal(m, axis, inner, outer, u0, u1, z0=SILL, z1=HEAD):
    """The four faces inside a window opening, a sill board and curtains on the side of the room."""
    into = 1 if inner > outer else -1
    q = lambda d, u, z: (d, u, z) if axis == 0 else (u, d, z)
    normal = lambda u, z: (0, u, z) if axis == 0 else (u, 0, z)
    for ring, n in (([(u0, z0), (u0, z1)], normal(1, 0)), ([(u1, z0), (u1, z1)], normal(-1, 0))):
        m.face([q(inner, *ring[0]), q(outer, *ring[0]), q(outer, *ring[1]), q(inner, *ring[1])], n, 'cj_white_wall2')
    for z, n in ((z0, 1), (z1, -1)):
        m.face([q(inner, u0, z), q(inner, u1, z), q(outer, u1, z), q(outer, u0, z)], (0, 0, n), 'cj_white_wall2')
    a, b = q(inner + into * 0.07, u0 - 0.06, z0 - 0.04), q(inner, u1 + 0.06, z0)
    m.box(np.minimum(a, b), np.maximum(a, b), 'cj_wood1')
    # A curtain of plain cloth on each side, beyond the glass.
    for u, side in ((u0, -1), (u1, 1)):
        ys = [u + side * (0.01 + 0.05 * i) for i in range(7)]
        for i in range(6):
            d0, d1 = (inner + into * (0.035 if j % 2 else 0.085) for j in (i, i + 1))
            ring = [q(d0, ys[i], z0 - 0.3), q(d1, ys[i + 1], z0 - 0.3), q(d1, ys[i + 1], z1 + 0.1), q(d0, ys[i], z1 + 0.1)]
            n = np.array(normal(0, 0), float)
            n[axis] = into
            m.face(ring, n, 'cj_white_wall2', (150, 72, 60), light=0.8 if i % 2 else 1.05)
    a, b = q(inner + into * 0.05, u0 - 0.36, z1 + 0.1), q(inner + into * 0.08, u1 + 0.36, z1 + 0.14)
    m.box(np.minimum(a, b), np.maximum(a, b), 'cj_wood5')


def shop_wall(m, axis, at, facing, u0, u1, holes=(), deep=0.12):
    """A wall of the shop: painted cream, green up to 1 m, with a wooden rail between the two."""
    wall(m, axis, at, facing, u0, u1, F, F + 1.0, 'cj_white_wall2', holes, deep=deep, colour=(104, 140, 116))
    wall(m, axis, at, facing, u0, u1, F + 1.0, C0, 'cj_white_wall2', holes, deep=deep, colour=(240, 222, 180))
    for a, b, _, _ in rects(u0, u1, 0, 1, [(h[0], h[1], 0, 1) for h in holes]):
        lo, hi = sorted((at, at + facing * 0.022))
        low, high = ((lo, a, F + 0.98), (hi, b, F + 1.04)) if axis == 0 else ((a, lo, F + 0.98), (b, hi, F + 1.04))
        m.box(low, high, 'cj_wood5', skip=('x' if facing > 0 else 'X') if axis == 0 else ('y' if facing > 0 else 'Y'))


# ---- the ground floor: shop and store room
g = sets.Mesh(frame)
WAINSCOT = 'ah_pnwainscot12'
for x0, x1, y0, y1 in ((STORE_X, RECESS_X, Y0, Y1), (RECESS_X, X1, Y0, RECESS[0]), (RECESS_X, X1, RECESS[1], Y1),
                       (X1, 6.0, GLAZING[0], RECESS[0]), (X1, 6.0, RECESS[1], GLAZING[1])):
    flat(g, x0, x1, y0, y1, F, 1, 'mp_diner_wood')
    box_solid(g, x0, x1, y0, y1, 0.0, F)
flat(g, X0, STORE_X, Y0, Y1, F, 1, 'ws_stationfloor')
box_solid(g, X0, STORE_X, Y0, Y1, 0.0, F)
# Thresholds of the doors: red, side, back, shop.
for (x0, y0, x1, y1), texture in (((X1, RED[0], OUT_E, RED[1]), 'cj_wood5'), ((SIDE[0], OUT_S, SIDE[1], Y0), 'ws_stationfloor'),
                                  ((OUT_W, BACK[0], X0, BACK[1]), 'ws_stationfloor'), ):
    flat(g, x0, x1, y0, y1, F, 1, texture)
    box_solid(g, x0, x1, y0, y1, 0.0, F)
# Ceiling, without the well of the stair.
for a, b, c, d in rects(X0, X1, Y0, Y1, [(WELL[0], WELL[1], Y0, STRING_N)]):
    flat(g, a, b, c, d, C0, -1, 'whiteceil_int')
for y0, y1 in ((GLAZING[0], GLAZING[1]),):
    flat(g, X1, 6.0, y0, y1, C0, -1, 'whiteceil_int')
# Outer walls: the shop has plaster, the store room is painted.
red_hole = (RED[0], RED[1], 0, DOOR_HIGH)
shop_wall(g, 1, Y0, 1, STORE_X + THICK, X1)
wall(g, 1, Y0, 1, X0, STORE_X, F, C0, 'cj_white_wall2', holes=[(SIDE[0], SIDE[1], 0, DOOR_HIGH)])
shop_wall(g, 1, Y1, -1, STORE_X + THICK, X1)
wall(g, 1, Y1, -1, X0, STORE_X, F, C0, 'cj_white_wall2')
wall(g, 0, X0, 1, Y0, Y1, F, C0, 'cj_white_wall2', holes=[(BACK[0], BACK[1], 0, DOOR_HIGH)])
shop_wall(g, 0, X1, -1, Y0, GLAZING[0], holes=[red_hole])
shop_wall(g, 0, X1, -1, GLAZING[1], Y1)
# The two ends of the shop window.
wall(g, 1, GLAZING[0], 1, X1, 6.0, F, C0, 'cj_wood1', deep=0.1)
wall(g, 1, GLAZING[1], -1, X1, 6.0, F, C0, 'cj_wood1', deep=0.05)
# The porch of the shop door is 2.44 m high. Above it, the room reaches to the glass: a shelf of wood.
# the ceiling of the porch, and the ledge that one sees on it from inside
for z, up in ((2.47, 1), (2.42, -1)):
    g.face([(x, y, z) for x, y in ((RECESS_X, RECESS[0]), (OUT_E, RECESS[0]), (OUT_E, RECESS[1]), (RECESS_X, RECESS[1]))], (0, 0, up),
           'cj_white_wall2', (222, 210, 180))
box_solid(g, RECESS_X, 6.0, RECESS[0], RECESS[1], 2.44, 2.47)
# The floor is 10 cm above the pavement: a step face under each door.
for y0, y1 in (RECESS,):
    g.face([(RECESS_X, y0, 0), (RECESS_X, y1, 0), (RECESS_X, y1, F), (RECESS_X, y0, F)], (1, 0, 0), 'cj_wood5')
g.face([(OUT_E, RED[0], 0), (OUT_E, RED[1], 0), (OUT_E, RED[1], F), (OUT_E, RED[0], F)], (1, 0, 0), 'ws_stationfloor')
g.face([(SIDE[0], OUT_S, 0), (SIDE[1], OUT_S, 0), (SIDE[1], OUT_S, F), (SIDE[0], OUT_S, F)], (0, -1, 0), 'ws_stationfloor')
g.face([(OUT_W, BACK[0], 0), (OUT_W, BACK[1], 0), (OUT_W, BACK[1], F), (OUT_W, BACK[0], F)], (-1, 0, 0), 'ws_stationfloor')
# The floor of the porch: without it people would fall through at the shop door.
box_solid(g, RECESS_X, OUT_E, RECESS[0], RECESS[1], -0.2, 0.02)
g.face([(RECESS_X, y, z) for y, z in ((RECESS[0], 2.42), (RECESS[1], 2.42), (RECESS[1], 2.47), (RECESS[0], 2.47))], (-1, 0, 0),
       'cj_white_wall2', (222, 210, 180))                                                          # the edge of the porch ledge
# Reveals of the four doors.
for low, high, axis in DOORWAYS.values():
    d0, d1 = low[axis], high[axis]
    u0, u1, z1 = low[1 - axis], high[1 - axis], high[2]
    if axis == 0 and abs(d0 - 4.9) < 0.01:
        continue  # the shop door has the painted frame around it
    q = lambda d, u, z: (d, u, z) if axis == 0 else (u, d, z)
    for u, n in ((u0, 1), (u1, -1)):
        g.face([q(d0, u, F), q(d1, u, F), q(d1, u, z1), q(d0, u, z1)], (0, n, 0) if axis == 0 else (n, 0, 0), 'cj_wood5')
    g.face([q(d0, u0, z1), q(d1, u0, z1), q(d1, u1, z1), q(d0, u1, z1)], (0, 0, -1), 'cj_wood5')
# Over the red door the building still shows the top of its painted one: a white panel with a frame covers it.
g.face([(5.822, RED[0], DOOR_HIGH), (5.822, RED[1], DOOR_HIGH), (5.822, RED[1], 2.45), (5.822, RED[0], 2.45)], (1, 0, 0), 'cj_white_wall2')
for y0, y1, z0, z1 in ((RED[0], RED[1], 2.41, 2.45), (RED[0], RED[1], DOOR_HIGH, DOOR_HIGH + 0.035), (RED[0], RED[0] + 0.03, DOOR_HIGH, 2.45),
                       (RED[1] - 0.03, RED[1], DOOR_HIGH, 2.45)):
    g.box((5.822, y0, z0), (5.84, y1, z1), 'cj_white_wall2', (205, 205, 210), skip='x')
# Over the side and back doors the building shows the top of its painted ones too: a sheet of metal covers each.
STEEL_SHEET = dict(texture='cj_white_wall2', colour=(84, 92, 90))
g.box((-5.81, BACK[0] - 0.01, DOOR_HIGH), (-5.79, BACK[1] + 0.01, 2.44), skip='X', **STEEL_SHEET)
g.box((SIDE[0] - 0.02, -4.17, DOOR_HIGH), (SIDE[1] + 0.02, -4.15, 2.44), skip='Y', **STEEL_SHEET)
# The wall of the store room, with its door.
STORE_DOOR = (-0.5, 0.39)
for at, facing in ((STORE_X, -1), (STORE_X + THICK, 1)):
    if facing < 0:
        wall(g, 0, at, facing, Y0, Y1, F, C0, 'cj_white_wall2', holes=[(*STORE_DOOR, 0, DOOR_HIGH)], deep=0.05)
    else:
        shop_wall(g, 0, at, facing, Y0, Y1, holes=[(*STORE_DOOR, 0, DOOR_HIGH)], deep=0.05)
    skirting(g, 0, at, facing, Y0, Y1, F, holes=[STORE_DOOR])
for u, n in ((STORE_DOOR[0], 1), (STORE_DOOR[1], -1)):
    g.face([(STORE_X, u, F), (STORE_X + THICK, u, F), (STORE_X + THICK, u, DOOR_HIGH), (STORE_X, u, DOOR_HIGH)], (0, n, 0), 'cj_wood5')
g.face([(STORE_X, STORE_DOOR[0], DOOR_HIGH), (STORE_X + THICK, STORE_DOOR[0], DOOR_HIGH), (STORE_X + THICK, STORE_DOOR[1], DOOR_HIGH),
        (STORE_X, STORE_DOOR[1], DOOR_HIGH)], (0, 0, -1), 'cj_wood5')
skirting(g, 1, Y0, 1, STAIR_FOOT, X1, F)
skirting(g, 1, Y1, -1, STORE_X + THICK, X1, F)
skirting(g, 0, X1, -1, Y0, GLAZING[0], F, holes=[RED])
model(g, 'ar_sf_ground')

# ---- the stair
s = sets.Mesh(frame)
for k in range(1, STEPS):
    x0, x1, top = STAIR_FOOT - k * TREAD, STAIR_FOOT - (k - 1) * TREAD, F + k * RISE
    flat(s, x0, x1 + 0.025, Y0, STAIR_N, top, 1, 'cj_wood5', 1.0)
    s.face([(x1, Y0, top - RISE), (x1, STAIR_N, top - RISE), (x1, STAIR_N, top), (x1, Y0, top)], (1, 0, 0), 'cj_wood1', (215, 200, 180))
    s.face([(x1 + 0.025, Y0, top - 0.035), (x1 + 0.025, STAIR_N, top - 0.035), (x1 + 0.025, STAIR_N, top), (x1 + 0.025, Y0, top)],
           (1, 0, 0), 'cj_wood5')
s.face([(STAIR_TOP, Y0, F1 - RISE), (STAIR_TOP, STAIR_N, F1 - RISE), (STAIR_TOP, STAIR_N, F1), (STAIR_TOP, Y0, F1)], (1, 0, 0), 'cj_wood1',
       (215, 200, 180))
# People walk on a smooth slope, through the middle of the treads.
RAMP_LOW, RAMP_HIGH = STAIR_FOOT + TREAD / 2 + TREAD, STAIR_TOP + TREAD / 2


def ramp_z(x):
    return F + (F1 - F) * min(1.0, max(0.0, (RAMP_LOW - x) / (RAMP_LOW - RAMP_HIGH)))


ramp = np.array([(RAMP_LOW, Y0, F), (RAMP_LOW, STAIR_N, F), (RAMP_HIGH, STAIR_N, F1), (RAMP_HIGH, Y0, F1),
                 (STAIR_TOP, STAIR_N, F1), (STAIR_TOP, Y0, F1)])
tri = []
for a, b, c, d in ((0, 1, 2, 3), (3, 2, 4, 5)):
    for t in ((a, b, c), (a, c, d)):
        n = np.cross(ramp[t[1]] - ramp[t[0]], ramp[t[2]] - ramp[t[0]])
        tri.append(t if n[2] > 0 else t[::-1])
s.collision.add_faces(ramp, np.array(tri), 0)


def two_sided(m, ring):
    """Collision for a flat shape that people meet from both sides."""
    v = np.array(ring, float)
    t = np.array([(0, i, i + 1) for i in range(1, len(v) - 1)])
    m.collision.add_faces(v, t, 0)
    m.collision.add_faces(v, t[:, ::-1], 0)


# The side of the stair towards the shop: boards from the floor to 6 cm above the slope.
string = [(RAMP_LOW, F), (RAMP_LOW, F + 0.08), (RAMP_HIGH, F1 + 0.06), (WELL[0], F1 + 0.06), (WELL[0], F)]
s.face([(x, STRING_N, z) for x, z in string], (0, 1, 0), 'cj_wood1', (190, 165, 140), 1.2)
s.face([(x, STAIR_N, z) for x, z in string], (0, -1, 0), 'cj_wood1', (170, 148, 125), 1.2)
for (xa, za), (xb, zb) in ((string[0], string[1]), (string[1], string[2]), (string[2], string[3])):
    n = np.array((zb - za, 0, xa - xb))
    n = n if n[2] > 0 or (n[2] == 0 and n[0] > 0) else -n
    s.face([(xa, STAIR_N, za), (xb, STAIR_N, zb), (xb, STRING_N, zb), (xa, STRING_N, za)], n, 'cj_wood5')
# The handrail: 0.95 m above the slope, with a bar every 14 cm and a post at each end.
RAIL_Y = (STAIR_N + STRING_N) / 2
s.rod((RAMP_LOW, RAIL_Y, F + 0.97), (RAMP_HIGH, RAIL_Y, F1 + 0.97), 0.04, 'cj_wood5', sides=8)
for x in np.arange(RAMP_LOW - 0.14, RAMP_HIGH + 0.02, -0.14):
    s.rod((x, RAIL_Y, ramp_z(x)), (x, RAIL_Y, ramp_z(x) + 0.95), 0.016, 'metalic_64', (60, 55, 50), sides=5, caps=False)
for x in (RAMP_LOW + 0.02, RAMP_HIGH - 0.02):
    s.box((x - 0.05, RAIL_Y - 0.05, F), (x + 0.05, RAIL_Y + 0.05, ramp_z(x) + 1.08), 'cj_wood5')
two_sided(s, [(RAMP_LOW + 0.05, RAIL_Y, F), (RAMP_LOW + 0.05, RAIL_Y, F + 1.0), (RAMP_HIGH, RAIL_Y, F1 + 1.0), (RAMP_HIGH, RAIL_Y, F)])
two_sided(s, [(RAMP_HIGH, RAIL_Y, F), (RAMP_HIGH, RAIL_Y, F1), (WELL[0], RAIL_Y, F1), (WELL[0], RAIL_Y, F)])
# Under the top of the stair a cupboard wall closes the space.
s.face([(WELL[0], Y0, F), (WELL[0], STRING_N, F), (WELL[0], STRING_N, C0), (WELL[0], Y0, C0)], (-1, 0, 0), 'cj_wood1', (190, 165, 140), 1.2)
s.box((WELL[0] - 0.02, -3.85, F), (WELL[0], -3.1, F + 1.6), 'cj_wood1', skip='X', light=1.12)
s.box((WELL[0] - 0.035, -3.2, F + 0.82), (WELL[0] - 0.02, -3.16, F + 0.92), 'metalic_64')
box_solid(s, WELL[0] - 0.02, WELL[0], Y0, STRING_N, F, C0)
# The edges of the opening in the ceiling: 30 cm of floor, with a board around it.
for ring, n in (([(WELL[1], Y0), (WELL[1], STRING_N)], (-1, 0, 0)), ([(WELL[0], STRING_N), (WELL[1], STRING_N)], (0, -1, 0))):
    (xa, ya), (xb, yb) = ring
    s.face([(xa, ya, C0), (xb, yb, C0), (xb, yb, F1), (xa, ya, F1)], n, 'cj_wood1', (200, 180, 155), 1.0)
s.face([(WELL[0], Y0, C0), (WELL[0], STRING_N, C0), (WELL[0], STRING_N, F1 - RISE), (WELL[0], Y0, F1 - RISE)], (1, 0, 0), 'cj_wood1', (200, 180, 155))
# The wall of the stair between the floors.
wall(s, 1, Y0, 1, WELL[0], WELL[1], C0, F1, 'mcstraps_wall2')
# The rail around the opening upstairs, 1 m high.
UPRAIL_Y = STRING_N + 0.03
for x in np.arange(WELL[0] + 0.14, WELL[1], 0.14):
    s.rod((x, UPRAIL_Y, F1), (x, UPRAIL_Y, F1 + 0.98), 0.016, 'metalic_64', (60, 55, 50), sides=5, caps=False)
for y in np.arange(Y0 + 0.14, STRING_N, 0.14):
    s.rod((WELL[1] + 0.03, y, F1), (WELL[1] + 0.03, y, F1 + 0.98), 0.016, 'metalic_64', (60, 55, 50), sides=5, caps=False)
s.rod((WELL[0], UPRAIL_Y, F1 + 1.0), (WELL[1] + 0.05, UPRAIL_Y, F1 + 1.0), 0.04, 'cj_wood5')
s.rod((WELL[1] + 0.03, Y0, F1 + 1.0), (WELL[1] + 0.03, UPRAIL_Y, F1 + 1.0), 0.04, 'cj_wood5')
for x, y in ((WELL[0], UPRAIL_Y), (WELL[1] + 0.03, UPRAIL_Y)):
    s.box((x - 0.05, y - 0.05, F1), (x + 0.05, y + 0.05, F1 + 1.08), 'cj_wood5')
box_solid(s, WELL[0], WELL[1] + 0.06, STRING_N, STRING_N + 0.06, F1, F1 + 1.04)
box_solid(s, WELL[1], WELL[1] + 0.06, Y0, STRING_N, F1, F1 + 1.04)
model(s, 'ar_sf_stair')

# ---- the upper floor
u = sets.Mesh(frame)
floor_holes = [(WELL[0], WELL[1], Y0, STRING_N)]
for a, b, c, d in rects(BATH_X + THICK, X1, Y0, Y1, floor_holes):
    flat(u, a, b, c, d, F1, 1, 'cj_wood1', 1.6, (205, 175, 145))
    box_solid(u, a, b, c, d, C0, F1)
for a, b, c, d, texture in ((X0, BATH_X + THICK, Y0, BATH_Y + THICK, 'mp_apt1_bathfloor1'), (X0, BATH_X + THICK, BATH_Y + THICK, Y1, 'cj_wood1')):
    flat(u, a, b, c, d, F1, 1, texture, 1.6, (205, 175, 145) if texture == 'cj_wood1' else (255, 255, 255))
    box_solid(u, a, b, c, d, C0, F1)
flat(u, X0, X1, Y0, Y1, C1, -1, 'whiteceil_int')
box_solid(u, X0, X1, Y0, Y1, C1, C1 + 0.1)

front = [(a, b, SILL, HEAD) for a, b in FRONT_WINDOWS]
side_hole = [(*SIDE_WINDOW, SILL, HEAD)]
LIVING, BED, BATH = 'ah_wpaper12', 'ah_blu_paper2', 'mp_gs_kitchwall'
wall(u, 0, X1, -1, Y0, Y1, F1, C1, LIVING, holes=front, tile=1.5)
wall(u, 1, Y0, 1, BATH_X + THICK, X1, F1, C1, LIVING, holes=side_hole, tile=1.5)
wall(u, 1, Y1, -1, BED_X + THICK, X1, F1, C1, LIVING, holes=side_hole, tile=1.5)
wall(u, 1, Y1, -1, X0, BED_X, F1, C1, BED, tile=1.5)
wall(u, 0, X0, 1, BATH_Y + THICK, Y1, F1, C1, BED, holes=front, tile=1.5)
wall(u, 0, X0, 1, Y0, BATH_Y, F1, C1, BATH, holes=front, tile=1.2)
wall(u, 1, Y0, 1, X0, BATH_X, F1, C1, BATH, tile=1.2)
BATH_DOOR, BED_DOOR = (-3.6, -2.71), (0.45, 1.34)    # not above the store door: the kit compares doors of both floors
door_hole = lambda d: (d[0], d[1], 0, F1 + 2.07)
wall(u, 0, BATH_X, -1, Y0, BATH_Y, F1, C1, BATH, holes=[door_hole(BATH_DOOR)], tile=1.2, deep=0.05)
wall(u, 0, BED_X, -1, BATH_Y + THICK, Y1, F1, C1, BED, holes=[door_hole(BED_DOOR)], tile=1.5, deep=0.05)
wall(u, 0, BED_X + THICK, 1, Y0, Y1, F1, C1, LIVING, holes=[door_hole(BATH_DOOR), door_hole(BED_DOOR)], tile=1.5, deep=0.05)
wall(u, 1, BATH_Y, -1, X0, BATH_X, F1, C1, BATH, tile=1.2, deep=0.05)
wall(u, 1, BATH_Y + THICK, 1, X0, BED_X, F1, C1, BED, tile=1.5, deep=0.05)
for d0, d1 in (BATH_DOOR, BED_DOOR):
    for y, n in ((d0, 1), (d1, -1)):
        u.face([(BATH_X, y, F1), (BATH_X + THICK, y, F1), (BATH_X + THICK, y, F1 + 2.07), (BATH_X, y, F1 + 2.07)], (0, n, 0), 'cj_wood5')
    u.face([(BATH_X, d0, F1 + 2.07), (BATH_X + THICK, d0, F1 + 2.07), (BATH_X + THICK, d1, F1 + 2.07), (BATH_X, d1, F1 + 2.07)], (0, 0, -1), 'cj_wood5')
for a, b in FRONT_WINDOWS:
    window_reveal(u, 0, X1, OUT_E, a, b)
    window_reveal(u, 0, X0, OUT_W, a, b)
window_reveal(u, 1, Y1, OUT_N, *SIDE_WINDOW)
window_reveal(u, 1, Y0, OUT_S, *SIDE_WINDOW)
skirting(u, 0, X1, -1, Y0, Y1, F1)
skirting(u, 1, Y0, 1, WELL[1] + 0.06, X1, F1)
skirting(u, 1, Y1, -1, BED_X + THICK, X1, F1)
skirting(u, 0, BED_X + THICK, 1, Y0, Y1, F1, holes=[BATH_DOOR, BED_DOOR])
skirting(u, 0, BED_X, -1, BATH_Y + THICK, Y1, F1, holes=[BED_DOOR])
skirting(u, 1, Y1, -1, X0, BED_X, F1)
skirting(u, 1, BATH_Y + THICK, 1, X0, BED_X, F1)
# Two plates on the dining table, flat discs of 36 triangles each.
for x, y in ((-1.3, 0.75), (-0.5, 0.75)):
    ring = [(math.cos(a), math.sin(a)) for a in np.arange(13) * math.pi / 6]
    for (c, n), (d_, e) in zip(ring, ring[1:]):
        inner = [(x + 0.09 * c, y + 0.09 * n, F1 + 0.808), (x + 0.09 * d_, y + 0.09 * e, F1 + 0.808)]
        outer = [(x + 0.13 * d_, y + 0.13 * e, F1 + 0.814), (x + 0.13 * c, y + 0.13 * n, F1 + 0.814)]
        u.face([(x, y, F1 + 0.808), *inner], (0, 0, 1), 'cj_white_wall2', (245, 245, 240), light=1.1)
        u.face(inner + outer, (0, 0, 1), 'cj_white_wall2', (95, 125, 170), light=1.1)
# Rugs of the living room and the bedroom, and the low cabinets for the television and the stereo.
flat_rug = lambda x0, x1, y0, y1, texture: u.face([(x0, y0, F1 + 0.012), (x1, y0, F1 + 0.012), (x1, y1, F1 + 0.012), (x0, y1, F1 + 0.012)],
                                                   (0, 0, 1), texture, fit=True)
flat_rug(2.2, 4.7, -1.5, 1.2, 'ab_rug')
flat_rug(-5.2, -3.5, 0.1, 1.5, 'ah_bantisto')
TV_AT, STEREO_AT = (5.45, -0.16), (5.47, 1.55)
for (x, y), wide, high in ((TV_AT, 1.2, 0.45), (STEREO_AT, 0.7, 0.62)):
    u.box((x - 0.24, y - wide / 2, F1 + 0.07), (x + 0.24, y + wide / 2, F1 + high), 'cj_wood1', solid=True)
    u.box((x - 0.2, y - wide / 2 + 0.04, F1), (x + 0.2, y + wide / 2 - 0.04, F1 + 0.07), 'cj_wood5')
    for side in (-1, 1):
        u.box((x - 0.265, y + side * wide / 4 - wide / 4 + 0.03, F1 + 0.11), (x - 0.24, y + side * wide / 4 + wide / 4 - 0.03, F1 + high - 0.05),
              'cj_wood5', skip='X')
u.solid((TV_AT[0] - 0.25, TV_AT[1] - 0.38, F1 + 0.45), (TV_AT[0] + 0.21, TV_AT[1] + 0.38, F1 + 1.02))    # the television
# A low table half way between the couch and the television.
u.box((3.72, -0.61, F1 + 0.36), (4.22, 0.29, F1 + 0.41), 'cj_wood5', solid=True)
for x in (3.75, 4.15):
    for y in (-0.58, 0.22):
        u.box((x, y, F1), (x + 0.04, y + 0.04, F1 + 0.36), 'cj_wood5', skip='zZ')
# The owner lives over the shop: the books lie on the dining table, and boxes of stock stand beside the couch.
u.box((-1.04, 0.56, F1 + 0.8), (-0.66, 0.94, F1 + 0.835), 'cj_wood5', (150, 60, 50))                  # the ledger, open
for x0, x1 in ((-1.025, -0.852), (-0.848, -0.675)):
    u.face([(x0, 0.575, F1 + 0.837), (x1, 0.575, F1 + 0.837), (x1, 0.925, F1 + 0.837), (x0, 0.925, F1 + 0.837)], (0, 0, 1),
           'cj_white_wall2', (250, 244, 220))
    for y in np.arange(0.62, 0.9, 0.05):
        u.face([(x0 + 0.015, y, F1 + 0.838), (x1 - 0.015, y, F1 + 0.838), (x1 - 0.015, y + 0.008, F1 + 0.838),
                (x0 + 0.015, y + 0.008, F1 + 0.838)], (0, 0, 1), 'cj_white_wall2', (90, 100, 140))
u.box((-0.62, 0.66, F1 + 0.8), (-0.6, 0.86, F1 + 0.815), 'metalic_64', (40, 40, 45))                   # a pen
for x, y, z, w, h in ((2.0, -1.55, 0.0, 0.5, 0.38), (2.55, -1.58, 0.0, 0.44, 0.3), (2.06, -1.55, 0.38, 0.4, 0.3)):
    u.box((x - w / 2, y - w / 2, F1 + z), (x + w / 2, y + w / 2, F1 + z + h), 'chipboard_256128', solid=True, tile=0.6, skip='z')
    u.box((x - 0.04, y - w / 2 - 0.002, F1 + z + h - 0.12), (x + 0.04, y + w / 2 + 0.002, F1 + z + h + 0.002), 'cj_white_wall2',
          (200, 180, 120), skip='z')
# The bed of the game has next to nothing under its frame and seemed to float: it stands on a base of drawers.
u.box((-5.69, 1.42, F1), (-3.91, Y1 - 0.05, F1 + 0.62), 'cj_wood1', (170, 140, 115), skip='Z')
for x in (-5.25, -4.35):
    u.box((x - 0.12, 1.34, F1 + 0.3), (x + 0.12, 1.37, F1 + 0.34), 'metalic_64', (90, 80, 70))
model(u, 'ar_sf_upper')

# ---- the displays in the two shop windows
d = sets.Mesh(frame)
for y0, y1 in ((-1.68, -0.47), (2.46, 3.6)):
    x0, x1 = 5.12, 5.94
    d.box((x0, y0, F), (x1, y1, F + 0.38), 'cj_wood1', solid=True)
    d.box((x0 + 0.3, y0 + 0.02, F + 0.38), (x1 - 0.02, y1 - 0.02, F + 0.62), 'mp_cloth_subwall', (120, 40, 45), solid=True)
    y = y0 + 0.14
    k = 0
    while y < y1 - 0.1:
        colour = ((170, 70, 50), (70, 110, 150), (225, 220, 205), (90, 120, 80), (200, 160, 70))[k % 5]
        if k % 3 == 0:        # a pot with its lid
            d.rod((x0 + 0.16, y, F + 0.38), (x0 + 0.16, y, F + 0.55), 0.105, 'metalic_64', sides=8)
            d.rod((x0 + 0.16, y, F + 0.55), (x0 + 0.16, y, F + 0.58), 0.11, 'metalic_64', (170, 170, 175), sides=8)
            d.rod((x0 + 0.16, y, F + 0.58), (x0 + 0.16, y, F + 0.61), 0.02, 'metalic_64', (40, 40, 40), sides=4)
        else:                 # a jug
            d.rod((x0 + 0.16, y, F + 0.38), (x0 + 0.16, y, F + 0.56), 0.075, 'cj_white_wall2', colour, sides=6, end_radius=0.05)
            d.rod((x0 + 0.16, y, F + 0.56), (x0 + 0.16, y, F + 0.63), 0.04, 'cj_white_wall2', colour, sides=6, end_radius=0.055)
        # A small jar on the raised step behind.
        d.rod((x1 - 0.22, y + 0.05, F + 0.62), (x1 - 0.22, y + 0.05, F + 0.75), 0.06, 'cj_white_wall2', colour[::-1], sides=5, end_radius=0.042)
        y += 0.27
        k += 1
model(d, 'ar_sf_display')

# ---- the glass that was in the building, two-sided

# The lit windows of the night are ONE model for a whole part of the county (ce_nitewindows1, 13461, placed once), 1 cm
# before the windows of the buildings, and drawn from both sides. Over our glass they would be a wall of light that nobody
# can look out of. Only one place may replace a model (kit/build.py), so every place cuts its windows HERE:
# to add yours, append one box around your faces, (low, high) in world coordinates, with a comment that names the place.
# Then do not touch ce_nitewindows1 in your own file.
NIGHT_CUTS = [
    ((2333.82, 14.3, 30.7), (2334.07, 20.9, 32.5)),     # PalominoShopFlat, the front
    ((2329.6, 13.3, 30.7), (2332.3, 13.52, 32.5)),      # PalominoShopFlat, the south
    ((2229.55, 185.6, 27.8), (2230.6, 185.82, 29.2)),   # HousePalomino, a window in the north
]
nights = next(t for t in p.context if t.name == 'ce_nitewindows1')
night_parts = nights.parts
for low, high in NIGHT_CUTS:
    low, high = (p.building.local(np.array([q], float))[0] for q in (low, high))
    night_parts = [cut.part(q, low, high, **p.in_building(nights)) for q in night_parts]
nights_cut = scene.Thing(nights.name, nights.archive, nights.position, nights.rows, night_parts, nights.collision, nights.number,
                         nights.quaternion)
p.context[p.context.index(nights)] = nights_cut
for group in ('ar_sf_shopwin', 'ar_sf_upwin'):
    mine = []
    for q in panes:
        use = [k for k in range(len(q.t)) if (q.texture(k) == 'ar_sf_upwin') == (group == 'ar_sf_upwin')]
        if use:
            mine.append(q.keep(use))
    c = col.Collision('new', 0)
    for q in mine:
        c.add_faces(q.v, q.t, 45)
        c.add_faces(q.v, q.t[:, ::-1], 45)
    pane = p.make(mine, (0, 0, 0), c, rows=B.rows, name=group + 's')
    pane.flags = 0x200004

# The frames of the porch glass: on those faces of the building, the picture has no frame of its own.
w = sets.Mesh(frame)
CREAM = dict(texture='cj_white_wall2', colour=(222, 210, 180))
(a, b) = RECESS
for x, y in ((RECESS_X, a), (RECESS_X, b), (5.98, a), (5.98, b), (RECESS_X, SHOP[0] - 0.06), (RECESS_X, SHOP[1] + 0.06)):
    w.box((x - 0.035, y - 0.035, F), (x + 0.035, y + 0.035, 2.44), **CREAM)
for z0, z1 in ((F, 0.42), (2.36, 2.44)):
    for y in (a, b):
        w.box((RECESS_X, y - 0.025, z0), (5.98, y + 0.025, z1), skip='xX', **CREAM)
    for y0, y1 in ((a, SHOP[0] - 0.06), (SHOP[1] + 0.06, b)):
        w.box((RECESS_X - 0.025, y0, z0), (RECESS_X + 0.025, y1, z1), skip='yY', **CREAM)
w.box((RECESS_X - 0.025, SHOP[0] - 0.06, 2.2), (RECESS_X + 0.025, SHOP[1] + 0.06, 2.44), skip='yY', **CREAM)
model(w, 'ar_sf_porch')

# ---------------------------------------------------------------------------------------------------- doors
p.door('shop_narrow', (4.955, SHOP[0] - 0.03, F), 90)
p.door('office', (5.775, RED[0] - 0.03, F), 90)
p.door('steel', (SIDE[0] - 0.03, -4.125, F), 0)
p.door('steel', (-5.775, BACK[0] - 0.03, F), 90)
p.door('panel', (STORE_X + 0.05, STORE_DOOR[0] - 0.03, F), 90, (-95, 95))
p.door('panel', (BATH_X + 0.05, BATH_DOOR[1] + 0.03, F1), 270)
p.door('panel', (BED_X + 0.05, BED_DOOR[0] - 0.03, F1), 90)


# ---------------------------------------------------------------------------------------------------- the goods of the shop
# One picture with everything that is printed: signs, the boards with keys and clocks, fronts of boxes. No brands.
def draw_art():
    art = Image.new('RGB', (512, 512), (150, 120, 85))
    d = ImageDraw.Draw(art)
    big, small = ImageFont.truetype('arialbd.ttf', 24), ImageFont.truetype('arialbd.ttf', 15)
    for i, text in enumerate(('BROOMS & MOPS', 'KEYS CUT · CLOCKS', 'PAINT', 'POTS & PANS', 'CLEANING', 'PAPER GOODS')):
        x, y = 256 * (i % 2), 48 * (i // 2)
        d.rectangle((x, y, x + 255, y + 47), fill=(36, 66, 52), outline=(220, 200, 150), width=3)
        d.text((x + 128, y + 24), text, font=big if len(text) < 15 else ImageFont.truetype('arialbd.ttf', 21), anchor='mm', fill=(240, 228, 190))
    # a pegboard with keys
    d.rectangle((0, 144, 255, 319), fill=(176, 142, 98), outline=(90, 62, 40), width=5)
    for row in range(4):
        for col in range(8):
            x, y = 22 + col * 30, 166 + row * 40
            metal = ((222, 188, 90), (205, 210, 218), (190, 150, 80))[(row * 3 + col) % 3]
            d.ellipse((x - 2, y - 3, x + 2, y + 1), fill=(50, 40, 30))
            d.ellipse((x - 7, y, x + 7, y + 13), outline=metal, width=4)
            d.rectangle((x - 2, y + 12, x + 2, y + 31), fill=metal)
            d.rectangle((x + 2, y + 24, x + 6, y + 27), fill=metal)
            d.rectangle((x + 2, y + 29, x + 5, y + 31), fill=metal)
    # a dark board with clocks
    d.rectangle((256, 144, 511, 319), fill=(74, 46, 34), outline=(40, 24, 16), width=5)
    for k, (cx, cy, r) in enumerate(((306, 192, 36), (386, 200, 42), (466, 190, 33), (300, 275, 30), (374, 280, 26), (458, 272, 38))):
        rim = ((214, 178, 92), (188, 40, 36), (40, 44, 52), (60, 120, 100), (225, 225, 228), (214, 178, 92))[k]
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rim)
        d.ellipse((cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6), fill=(246, 242, 228))
        for h in range(12):
            v = math.radians(h * 30)
            d.line((cx + (r - 11) * math.sin(v), cy - (r - 11) * math.cos(v), cx + (r - 8) * math.sin(v), cy - (r - 8) * math.cos(v)),
                   fill=(30, 30, 30), width=2)
        for length, v, w in ((r - 16, math.radians(305), 4), (r - 10, math.radians(62), 3)):
            d.line((cx, cy, cx + length * math.sin(v), cy - length * math.cos(v)), fill=(20, 20, 20), width=w)
    # colour cards of paint
    d.rectangle((0, 448, 511, 511), fill=(244, 242, 236))
    for i, c in enumerate(((190, 60, 50), (222, 130, 50), (235, 200, 70), (120, 160, 80), (60, 140, 140), (60, 90, 160), (130, 80, 140), (110, 90, 75))):
        for j in range(3):
            d.rectangle((8 + 63 * i, 454 + 18 * j, 62 + 63 * i, 469 + 18 * j), fill=tuple(int(v + (255 - v) * j * 0.3) for v in c))
    # price cards
    for x, top, bottom, colour in ((0, '2 FOR $3', 'BRUSHES', (246, 214, 60)), (256, 'ONLY 99c', 'EVERY DAY', (244, 240, 228))):
        d.rectangle((x, 320, x + 255, 447), fill=colour, outline=(170, 40, 30), width=7)
        d.text((x + 128, 366), top, font=ImageFont.truetype('arialbd.ttf', 46), anchor='mm', fill=(170, 40, 30))
        d.text((x + 128, 418), bottom, font=big, anchor='mm', fill=(30, 30, 30))
    return art


def goods_of_the_shop():
    """Each part of the walls has its own kind of goods, with a shape of its own, so that one sees from the door what is sold."""
    p.texture('ar_sf_art', draw_art())
    m = sets.Mesh(frame)
    wood, metal, paint = 'cj_wood1', 'metalic_64', 'cj_white_wall2'

    def picture_on(x0, x1, y, z0, z1, region, facing=-1):
        """A flat picture on an upright face at y, seen from the south (-1) or the north (1)."""
        u0, v0, u1, v1 = np.array(region, float) / 512
        left, right = (x0, x1) if facing < 0 else (x1, x0)
        m.face([(left, y, z0), (right, y, z0), (right, y, z1), (left, y, z1)], (0, facing, 0), 'ar_sf_art',
               uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])

    def sign(number, middle, z=F + 2.55, width=1.3):
        x, y = 256 * (number % 2), 48 * (number // 2)
        m.box((middle - width / 2 - 0.02, Y1 - 0.035, z - 0.02), (middle + width / 2 + 0.02, Y1 - 0.005, z + width * 0.1875 + 0.02), wood, skip='Y')
        picture_on(middle - width / 2, middle + width / 2, Y1 - 0.037, z, z + width * 0.1875, (x, y, x + 256, y + 48))

    def rack(x0, x1, levels, deep=0.36):
        """Two sides and boards, with the back to the north wall."""
        for x in (x0, x1 - 0.03):
            m.box((x, Y1 - deep, F), (x + 0.03, Y1 - 0.01, F + levels[-1] + 0.02), wood)
        for z in levels:
            m.box((x0 + 0.03, Y1 - deep, F + z), (x1 - 0.03, Y1 - 0.01, F + z + 0.025), wood, skip='Y')
        m.solid((x0, Y1 - deep, F), (x1, Y1, F + levels[-1] + 0.02))

    def bucket(x, y, z, colour, size=1.0):
        m.rod((x, y, z), (x, y, z + 0.27 * size), 0.11 * size, paint, colour, sides=8, caps=False, end_radius=0.15 * size, inside=True)
        m.face([(x + 0.11 * size * math.cos(k * math.pi / 4), y + 0.11 * size * math.sin(k * math.pi / 4), z + 0.01) for k in range(8)],
               (0, 0, 1), paint, colour, light=0.6)

    colours = ((188, 54, 46), (52, 100, 170), (236, 190, 48), (80, 140, 80), (225, 225, 228))

    # Brooms and mops hang from a rail, with buckets under them.
    m.box((-2.45, Y1 - 0.09, F + 1.72), (-0.65, Y1 - 0.01, F + 1.78), wood, skip='Y', solid=True)
    for i, x in enumerate(np.linspace(-2.3, -0.8, 7)):
        y = Y1 - 0.13
        m.rod((x, y, F + 0.62), (x, y, F + 1.86), 0.017, wood, colours[i] if i < 5 else (255, 255, 255), sides=4)
        if i % 3 == 2:          # a mop
            m.rod((x, y, F + 0.34), (x, y, F + 0.64), 0.1, paint, (215, 208, 190), sides=6, caps=False, end_radius=0.035)
        else:                   # a broom
            m.box((x - 0.1, y - 0.045, F + 0.56), (x + 0.1, y + 0.045, F + 0.64), wood, colours[(i + 1) % 4])
            m.box((x - 0.11, y - 0.035, F + 0.38), (x + 0.11, y + 0.035, F + 0.56), paint, (205, 170, 80), skip='Z')
    for i, x in enumerate((-2.2, -1.82, -1.44, -1.06)):
        bucket(x, Y1 - 0.45, F, colours[i])
    m.solid((-2.4, Y1 - 0.62, F), (-0.88, Y1, F + 0.32))
    sign(0, -1.55)
    # Behind the counter: keys and clocks over a low shelf.
    rack(-0.4, 2.6, (0.08, 0.55, 0.95), deep=0.32)
    picture_on(-0.33, 1.02, Y1 - 0.02, F + 1.2, F + 2.13, (0, 144, 256, 320))
    picture_on(1.18, 2.53, Y1 - 0.02, F + 1.2, F + 2.13, (256, 144, 512, 320))
    sign(1, 1.1, width=1.7)
    wide, tall = sets.OWN_GOODS['tools'][:2]
    for z in (0.105, 0.575):
        for i in range(int(2.8 / (wide + 0.03))):
            m.product('tools', (i + int(z * 7)) % len(sets.OWN_GOODS['tools'][4]), -0.33 + i * (wide + 0.03) + wide / 2, Y1 - 0.28,
                      F + z, 1, min(1.0, 0.4 / tall))
    # Paint, on a rack of the kit, with the colour card above.
    picture_on(2.8, 3.9, Y1 - 0.02, F + 1.86, F + 2.0, (0, 448, 512, 512))
    sign(2, 3.35, width=1.05)
    # Pots on the shelves, pans on hooks above.
    rack(4.07, 5.35, (0.08, 0.55, 1.02), deep=0.4)
    for level, z in enumerate((0.105, 0.575, 1.045)):
        for i in range(3):
            x, y = 4.32 + i * 0.4, Y1 - 0.23
            r, h = 0.155 - 0.025 * ((i + level) % 3), 0.2 - 0.03 * ((i + 2 * level) % 3)
            colour = ((255, 255, 255), (190, 60, 50), (255, 255, 255), (70, 90, 130))[(i + level) % 4]
            m.rod((x, y, F + z), (x, y, F + z + h), r, metal, colour, sides=8)
            m.rod((x, y, F + z + h), (x, y, F + z + h + 0.035), r * 0.9, metal, colour, sides=8, end_radius=0.03)
            m.box((x - 0.02, y - r - 0.11, F + z + h - 0.05), (x + 0.02, y - r, F + z + h - 0.025), paint, (35, 30, 28))
    for i, x in enumerate((4.3, 4.72, 5.12)):
        y, z, r = Y1 - 0.06, F + 1.55, 0.17 - 0.02 * i
        m.rod((x, y + 0.035, z), (x, y - 0.015, z), r, paint, (45, 45, 48), sides=10)
        m.box((x - 0.018, y - 0.01, z + r - 0.02), (x + 0.018, y + 0.02, z + r + 0.24), paint, (35, 30, 28))
    sign(3, 4.7, width=1.2)

    m.box((-0.02, -0.02, F + 1.37), (1.12, 0.02, F + 1.59), wood, solid=True)     # the signs on the free rack
    for facing in (1, -1):
        picture_on(0.0, 1.1, facing * 0.022, F + 1.38, F + 1.58, (0, 96, 256, 144) if facing > 0 else (256, 96, 512, 144), facing)
    # The ends of the racks towards the aisles: a price card, and small things on hooks under it.
    def card_on(x, side, y, width, z, region):
        u0, v0, u1, v1 = np.array(region, float) / 512
        left, right = (y - width / 2, y + width / 2)[::side]
        face = x + side * 0.006
        m.face([(face, left, z), (face, right, z), (face, right, z + width / 2), (face, left, z + width / 2)], (side, 0, 0),
               'ar_sf_art', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])

    def hanging(x, side, y, z, kind):
        a, b = sorted((x + side * 0.004, x + side * 0.05))
        mid = x + side * 0.03
        m.rod((mid, y, z - 0.04), (mid, y, z), 0.008, metal, sides=4, caps=False)
        if kind == 0:       # a dustpan
            m.box((a, y - 0.02, z - 0.16), (b, y + 0.02, z - 0.04), paint, colours[0])
            m.box((a, y - 0.09, z - 0.3), (b, y + 0.09, z - 0.16), paint, colours[0])
        elif kind == 1:     # a scrubbing brush
            m.box((a, y - 0.035, z - 0.19), (b, y + 0.035, z - 0.04), wood)
            m.box((a, y - 0.045, z - 0.3), (b, y + 0.045, z - 0.19), paint, (225, 205, 130))
        elif kind == 2:     # a ladle
            m.rod((mid, y, z - 0.24), (mid, y, z - 0.04), 0.012, metal, sides=5)
            m.rod((mid, y, z - 0.3), (mid, y, z - 0.23), 0.025, metal, sides=8, end_radius=0.06)
        else:               # a coil of rope
            ring = [(mid, y + 0.085 * math.sin(v), z - 0.14 - 0.1 * math.cos(v)) for v in np.arange(9) * math.pi / 4]
            for q, r in zip(ring, ring[1:]):
                m.rod(q, r, 0.018, paint, (205, 180, 130), sides=5)

    number = 0
    for x, side, y, wide, high in ((-0.95, -1, 0.0, 0.84, 1.35), (2.05, 1, 0.0, 0.84, 1.35),
                                   (1.05, -1, STAIR_N + 0.21, 0.42, 0.95), (4.05, 1, STAIR_N + 0.21, 0.42, 0.95)):
        size = min(0.56, wide * 0.8)
        top = F + high - 0.06 - size / 2
        card_on(x, side, y, size, top, ((0, 320, 256, 448), (256, 320, 512, 448))[number % 2])
        hooks = 4 if wide > 0.5 else 2
        a, b = sorted((x, x + side * 0.02))
        m.box((a, y - wide / 2 + 0.05, top - 0.07), (b, y + wide / 2 - 0.05, top - 0.03), wood)
        for i in range(hooks):
            hanging(x, side, y + (i - (hooks - 1) / 2) * (wide - 0.1) / hooks, top - 0.055, (i + number) % 4)
        number += 1
    model(m, 'ar_sf_goods')


# ---------------------------------------------------------------------------------------------------- furniture
def put(number, x, y, z, faces, seed=1, solid=True, spin=0):
    """A model of the game with its front towards `faces` (degrees in the building)."""
    one = sets.Set(p, 'piece%d' % number, (x, y, z), faces, seed)
    thing = one.game(number, 0, 0, spin=spin)
    if solid:
        one.solid_game(thing, 0, 0)
        one.mesh.make()
    return thing


def store_rack(at, facing, seed):
    """A metal rack, 2 m wide, with the goods of the shop: opened cartons with the packets in them, closed cartons on top."""
    one = sets.Set(p, 'store%d' % seed, at, facing, seed)
    m, deep = one.mesh, 0.42
    card = dict(texture='chipboard_256128', tile=0.6)
    for x in (-1.0, -0.015, 0.97):
        m.box((x, -deep, 0), (x + 0.03, -0.02, 1.9), 'metalic_64')
    for level in range(4):
        z = 0.08 + level * 0.45
        m.box((-0.97, -deep, z), (0.97, -0.02, z + 0.025), 'metalic_64')
        z += 0.025
        for k, x0 in enumerate((-0.95, -0.47, 0.02, 0.5)):
            kind = ('cleaning', 'paper')[(level + k // 2) % 2]
            width = sets.OWN_GOODS[kind][0] + 0.008
            label = one.random.randrange(6)
            # The front of an opened carton is cut down low, its sides stay higher.
            m.box((x0, -deep, z), (x0 + 0.45, -deep + 0.012, z + 0.07), colour=(215, 190, 150), **card)
            for x in (x0, x0 + 0.438):
                m.box((x, -deep + 0.012, z), (x + 0.012, -0.06, z + 0.15), colour=(190, 165, 130), skip='z', **card)
            for i in range(int(0.43 / width)):
                m.product(kind, label, x0 + 0.012 + width * (i + 0.5), -deep + 0.03, z, 1)
    # The closed cartons stand on a top board. Without it people see into them from below.
    m.box((-0.97, -deep, 1.855), (0.97, -0.02, 1.88), 'metalic_64')
    for k, x0 in enumerate((-0.9, -0.42, 0.3)):
        m.box((x0, -deep + 0.02, 1.88), (x0 + 0.4, -0.04, 2.14), colour=(225, 200, 160), skip='z', **card)
        m.product(('paper', 'cleaning', 'paper')[k], (seed + k) % 6, x0 + 0.2, -deep + 0.016, 1.89, 1, 0.8, lid=False)
    m.solid((-1.0, -deep, 0), (1.0, -0.012, 1.9))
    m.make()
    one.occupies((-1.0, -deep, 0), (1.0, -0.012, 1.9))


# The shop.
sets.counter(p, (1.2, 2.38, F), 270, width=2.2, style='slats', front_colour=(200, 175, 150), items=('bell', 'jar'), seed=3)
goods_of_the_shop()
WOODEN = dict(frame='cj_wood1', colour=(255, 255, 255))
sets.shelves(p, (3.35, Y1, F), 270, units=1, levels=4, goods=('paint',), seed=3, **WOODEN)
sets.shelves(p, (0.55, 0.42, F), 270, units=3, levels=3, height=1.35, goods=('cleaning', 'paper'), double=True, seed=7, **WOODEN)
sets.shelves(p, (2.55, STRING_N, F), 90, units=3, levels=2, height=0.95, goods=('tools', 'cleaning'), seed=8, **WOODEN)
# The store room.
store_rack((-4.15, Y1, F), 270, seed=9)
store_rack((X0, -0.9, F), 0, seed=10)
for number, x, y, z in ((1221, -3.05, -1.2, 0), (1220, -3.0, -2.2, 0), (1230, -3.05, -3.2, 0)):
    put(number, x, y, F + z, 0, seed=number)
# The living room.
put(1702, 2.2, -0.16, F1, 0)
put(2322, TV_AT[0] - 0.02, TV_AT[1], F1 + 0.45, 180, solid=False)
put(2101, STEREO_AT[0] - 0.02, STEREO_AT[1], F1 + 0.62, 180, solid=False)
put(1735, 2.9, 2.75, F1, 290)
put(2244, 5.25, -3.65, F1, 90)
# Kitchen and dining table.
sets.kitchen(p, (-0.95, Y1, F1), 270, style='steel', units=('fridge', 'sink', 'cooker'), splash='mp_gs_kitchwall', seed=11)
put(2115, -0.9, 0.75, F1, 270)
# The chair of the game has its seat towards -x, so it "faces" 90 degrees less than the way a person on it looks.
for x, y, faces in ((-1.35, 0.15, 180), (-0.45, 0.15, 180), (-0.9, 1.35, 0)):
    put(2120, x, y, F1, faces, solid=False)
# The bedroom.
# The bed is a copy of one of the game, which is only drawn from 30 m: people would see it appear behind the window.
BED = assets.models()[1794]
bed = scene.Thing(BED[0], BED[1], local(0, 0, 0), B.rows, number=1794)
for name in {m['texture'].lower() for q in bed.parts for m in q.materials if m['texture']}:
    p.texture(name, like=(BED[1], name))
points = np.vstack([q.v for q in bed.parts])
low_, high_ = points.min(0), points.max(0)
p.make(bed.parts, (-4.8 - (low_[0] + high_[0]) / 2, Y1 - 0.03 - high_[1], F1 - low_[2]), bed.collision, rows=B.rows, name='ar_sf_bed')
put(2088, -4.45, BATH_Y + THICK + 0.41, F1, 90)
# The wardrobe's doors and knobs are the same pale wood as its body and could not be seen: dark knobs and gaps on its front.
trim = sets.Mesh(frame)
DARK_WOOD = (70, 48, 30)
for x, z, size in ((-5.03, 0.306, 0.04), (-3.853, 0.306, 0.04), (-5.03, 0.627, 0.04), (-3.853, 0.627, 0.04),
                   (-4.511, 1.324, 0.035), (-4.376, 1.324, 0.035)):
    trim.box((x - size, -0.642, F1 + z - size), (x + size, -0.632, F1 + z + size), sets.WHITE, DARK_WOOD, skip='y')
# Between the two doors, under them, and between the two drawers.
for x0, x1, z0, z1, y in ((-4.448, -4.431, 0.81, 1.825, -0.699), (-5.11, -3.77, 0.79, 0.81, -0.699), (-5.11, -3.77, 0.46, 0.48, -0.699)):
    trim.box((x0, y - 0.003, F1 + z0), (x1, y, F1 + z1), sets.WHITE, DARK_WOOD, skip='yxXzZ')
trim.make()
put(2167, BED_X - 0.27, -0.6, F1, 180)          # the wardrobe, on the wall beside the bedroom door
# The bathroom.
sets.bathroom(p, (-4.4, Y0, F1), 90, width=2.2, mirror='cabinet', seed=13,
              tiles=None)     # the walls are tiled; the set's own panel would show its top as a pale line
# Pictures, taken from the game. Drawing them takes long, so we keep them.
def photo(name, *view, **options):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp', name + '.png')
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(*view, **options).save(path)
    return Image.open(path)


sets.picture(p, (BED_X + THICK, -1.7, F1), 0, image=photo('town', (2300, 60, 40), (2340, -20, 28), old=True), width=0.8, height=0.6, z=1.6, seed=15)
sets.picture(p, (BED_X, 2.2, F1), 180, image=photo('chiliad', (-2300, -1750, 560), (-2250, -1620, 480), radius=300), width=0.7, height=0.5, seed=17)
# Lamps.
sets.ceiling_lamps(p, (1.4, 0.45, F), 270, C0 - F, rows=2, columns=2, spacing=(3.0, 2.2), style='panel', seed=18)
sets.ceiling_lamps(p, (-4.2, 0.0, F), 270, C0 - F, rows=2, columns=1, spacing=(2.0, 3.2), style='shade', seed=19)
for x, y, seed in ((3.4, -0.16, 20), (-0.9, 0.8, 21), (-4.4, 1.3, 22), (-4.4, -2.85, 23), (-2.45, -3.2, 24)):
    sets.ceiling_lamps(p, (x, y, F1), 270, C1 - F1, rows=1, columns=1, style='shade', seed=seed)

# The occluder of the game in this building would hide the room.
p.map_lines.append('NoOccluder=2327.48, 17.6792, 25.1914')

# ---------------------------------------------------------------------------------------------------- the zone and the people
def point(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


def heading(dx, dy):
    """As the game counts: counter-clockwise from north."""
    return math.degrees(math.atan2(-dx, dy)) % 360


low, high = local(X0, Y0, -0.3), local(6.0, Y1, C1 + 0.2)
porch = (*local(RECESS_X, RECESS[0], 0.0), *local(6.0, RECESS[1], 2.44))
p.ini = '''[Indoor.PalominoShopFlat]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Out1=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Palomino Creek Household Goods
Sky=4
Windows=1
''' % (*low, *high, *porch)

# The owner keeps the shop, cooks, eats, sits and sleeps upstairs. Two customers come and go while the shop is open.
h = life.Home(p)
for name, x, y, z in (('street', 7.5, 1.0, 0.0), ('porch', 5.45, 1.0, F), ('door', 4.3, 1.0, F), ('front', 4.2, 1.9, F),
                      ('till', 2.9, 1.1, F), ('paint', 3.3, 2.5, F), ('behind the counter', 2.75, 2.85, F), ('left of the counter', -0.6, 1.1, F),
                      ('brooms', -1.5, 2.2, F), ('beside the rack', 3.0, -0.9, F), ('to the stair', 4.6, -2.0, F), ('below', 5.15, -3.5, F),
                      ('foot', STAIR_FOOT, -3.5, ramp_z(STAIR_FOOT)), ('halfway', 1.3, -3.5, ramp_z(1.3)), ('top', -1.95, -3.5, F1),
                      ('landing', -2.4, -2.3, F1), ('flat', -2.35, -0.8, F1), ('beside the table', -2.3, 2.1, F1), ('kitchen', -0.9, 2.3, F1), ('under the table', 0.45, -0.9, F1),
                      ('table side', 0.45, 0.0, F1), ('north of the couch', 1.4, 1.6, F1),
                      ('by the couch', 3.05, 1.4, F1), ('before the couch', 3.05, -0.16, F1), ('bedroom door', -2.4, 0.9, F1),
                      ('in the bedroom', -3.6, 0.9, F1)):
    h.point(name, x, y, z)
h.link('street', 'porch', 'door', 'front', 'till', 'paint', 'behind the counter')
h.link('door', 'till', 'left of the counter', 'brooms')
h.link('door', 'beside the rack', 'to the stair', 'below', 'foot', 'halfway', 'top', 'landing', 'flat', 'beside the table', 'kitchen')
h.link('flat', 'under the table', 'table side', 'north of the couch', 'by the couch', 'before the couch')
h.link('flat', 'bedroom door', 'in the bedroom')
h.spot('counter', 'behind the counter', (1.2, 2.85), (0, -1), 'stand', F)
h.spot('at the till', 'till', (1.7, 1.35), (0, 1), 'talk', F)
h.spot('paint', 'paint', (3.3, 2.8), (0, 1), 'look', F)
h.spot('brooms', 'brooms', (-1.55, 2.55), (0, 1), 'look', F)
h.spot('cooker', 'kitchen', (-0.3, 2.75), (0, 1), 'stand', F1)
h.spot('sink', 'kitchen', (-0.95, 2.8), (0, 1), 'wash', F1)
h.spot('couch', 'before the couch', (2.3, -0.16), (1, 0), 'sit', F1, up=0.12)
h.spot('bed', 'in the bedroom', (-4.45, 2.4), (1, 0), 'sleep_left', F1)
h.away(7.6, 17.0, 0.0)
h.away(7.6, -15.0, 0.0)
h.away_during('CAT2', 'CASINO4', 'VCR2', 'VCRASH1', 'HEIST4', 'CRASH4')
h.person(158, 'man', {8: 'counter', 18: ('cooker', 'sink'), 20: 'couch', 23: 'bed'})
h.person(31, 'woman', {0: 'out', 9: ('brooms', 'paint'), 11: 'out', 14: ('paint', 'brooms'), 16: 'out'})
h.person(161, 'man', {0: 'out', 10: 'at the till', 12: 'out', 15: 'at the till', 17: 'out'})

# The owner's stereo upstairs plays in the evening. The television stays silent: it stands 2 m from the stereo.
music.add(p, 'stereo', (STEREO_AT[0], STEREO_AT[1], F1 + 0.95), 'CSR 103.9', hours=(18, 23), volume=0.4, reach=10,
          doors=p.doors[:4])     # the shop, red, side and back door; the kit would also count the doors inside

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(7.6, 1.0, 0.1)
for low_, high_, axis in DOORWAYS.values():
    p.opening(low_, high_, axis)
p.opening((STORE_X, STORE_DOOR[0], F), (STORE_X + THICK, STORE_DOOR[1], DOOR_HIGH), 0)
for d0, d1 in (BATH_DOOR, BED_DOOR):
    p.opening((BATH_X, d0, F1), (BATH_X + THICK, d1, F1 + 2.07), 0)
# The shop window: beside the porch, above it, and the glass of the porch.
p.opening((X1, GLAZING[0], F), (6.02, RECESS[0], C0), 0)
p.opening((X1, RECESS[1], F), (6.02, GLAZING[1], C0), 0)
p.opening((X1, RECESS[0], 2.44), (6.02, RECESS[1], C0), 0)
# The porch glass, beside and above the door.
p.opening((4.98, RECESS[0], F), (5.03, SHOP[0] - 0.06, 2.44), 0)
p.opening((4.98, SHOP[1] + 0.06, F), (5.03, RECESS[1], 2.44), 0)
p.opening((4.98, RECESS[0], 2.2), (5.03, RECESS[1], 2.44), 0)
p.opening((RECESS_X, RECESS[0] - 0.02, F), (6.02, RECESS[0] + 0.02, 2.44), 1)
p.opening((RECESS_X, RECESS[1] - 0.02, F), (6.02, RECESS[1] + 0.02, 2.44), 1)
for a, b in FRONT_WINDOWS:
    p.opening((X1, a, SILL), (OUT_E, b, HEAD), 0)
    p.opening((OUT_W, a, SILL), (X0, b, HEAD), 0)
p.opening((SIDE_WINDOW[0], Y1, SILL), (SIDE_WINDOW[1], OUT_N, HEAD), 1)
p.opening((SIDE_WINDOW[0], OUT_S, SILL), (SIDE_WINDOW[1], Y0, HEAD), 1)

GROUND = {'inside the shop door': (4.4, 1.0), 'at the counter': (1.2, 1.4), 'behind the counter': (1.3, 2.95), 'aisle by the stair': (0.6, -1.7),
          'shelves at the back': (-1.6, 2.6), 'inside the red door': (5.1, -3.2), 'foot of the stair': (4.95, -3.5),
          'store room': (-3.9, 0.3), 'back door inside': (-5.0, 2.55), 'side door inside': (-4.1, -3.3),
          'right of the counter': (3.7, 2.4), 'between gondola and door': (3.1, -0.4), 'front of the shop': (4.3, 2.4),
          'behind the back door': (-7.0, 2.55), 'outside the side door': (-4.1, -5.2)}
UPPER = {'top of the stair': (-2.5, -3.45), 'landing': (-2.3, -2.2), 'sofa': (3.4, 1.0), 'living room window': (4.6, 2.0),
         'front window': (4.7, -2.3), 'kitchen': (-0.9, 2.2), 'dining table': (-2.2, 0.6), 'bedroom': (-3.9, -0.2),
         'bathroom': (-4.0, -2.5)}
p.goals = {n: local(x, y, F + 0.2) for n, (x, y) in GROUND.items()}
p.goals.update({n: local(x, y, F1 + 0.2) for n, (x, y) in UPPER.items()})
EYES = [local(x, y, F + 1.6) for x, y in ((4.4, 1.0), (3.5, -1.5), (0.6, -1.6), (-1.6, 1.4), (1.2, 3.0), (3.6, 1.6), (5.0, -3.2),
                                          (-4.0, 0.4), (-4.6, 2.6), (-4.0, -3.0), (2.0, -3.4))] \
    + [local(x, y, F1 + 1.6) for x, y in ((-2.4, -2.4), (0.4, -1.6), (3.4, 1.4), (4.4, -2.6), (-0.9, 2.2), (-4.0, 0.2), (-4.2, -2.6),
                                          (-4.6, 2.4), (1.2, -3.4))]

# The way up, for whoever makes people walk it: from the street through the red door to the sofa.
PATH = [(7.6, -3.24, 0.0), (5.2, -3.24, F), (4.75, -3.5, F), (STAIR_FOOT, -3.5, ramp_z(STAIR_FOOT)), (1.3, -3.5, ramp_z(1.3)),
        (-1.91, -3.5, F1), (-2.5, -3.45, F1), (-2.4, -2.2, F1), (0.8, -2.0, F1), (1.3, -0.2, F1), (3.4, 1.1, F1)]
STEREOS = {'stereo between the front windows upstairs': (STEREO_AT[0], STEREO_AT[1], F1 + 0.95),
           'television upstairs': (TV_AT[0], TV_AT[1], F1 + 0.75)}


def stair_problems():
    """The rules of a stair that the kit does not check: step height, slope, width, free height and no way over the rail."""
    out = []
    tri = np.vstack([t.solid() for t in p.things() if t.name not in [q.name for q in p.doors]])
    for x in np.arange(STAIR_TOP - 0.6, RAMP_LOW + 0.3, 0.1):
        for y in (Y0 + 0.05, (Y0 + STAIR_N) / 2, STAIR_N - 0.08):
            feet = max(ramp_z(x), F + math.ceil(max(0, STAIR_FOOT - x) / TREAD - 1e-6) * RISE if x > STAIR_TOP else F1)
            if checks._hits(tri, local(x, y, min(feet, F1) + 0.12), (0, 0, 1), 1.98):
                out.append('stair: less than 2.1 m above the step at x %.2f, y %.2f' % (x, y))
    # Along the opening in the upper floor, and across its far end, something must stand between the floor and the drop.
    for x in np.arange(WELL[0] + 0.15, WELL[1] - 0.05, 0.1):
        a, b = local(x, STRING_N + 0.4, F1 + 0.5), local(x, STAIR_N - 0.2, F1 + 0.5)
        if not checks._hits(tri, a, b - a, 1.0):
            out.append('stair: no rail along the opening at x %.2f' % x)
    for y in np.arange(Y0 + 0.1, STRING_N - 0.05, 0.1):
        a, b = local(WELL[1] + 0.4, y, F1 + 0.5), local(WELL[1] - 0.3, y, F1 + 0.5)
        if not checks._hits(tri, a, b - a, 1.0):
            out.append('stair: no rail at the far end of the opening at y %.2f' % y)
    width = STAIR_N - Y0
    if RISE > 0.18 or width < 1.0:
        out.append('stair: steps of %.3f m, %.2f m wide' % (RISE, width))
    return out


def aisle_problems():
    """Ways in the shop and the store room: 0.9 m wide everywhere, 1.2 m between the shop door, the counter and the stair."""
    cell = 0.04
    tri = np.vstack([t.solid() for t in p.things() if t.name not in [d.name for d in p.doors]])
    tri = p.building.local(tri.reshape(-1, 3)).reshape(-1, 3, 3)
    low = np.array((X0 - 0.2, Y0 - 0.2))
    taken = np.zeros((int((6.2 - low[0]) / cell), int((Y1 + 0.2 - low[1]) / cell)), bool)
    for a, b, c in tri:
        if max(a[2], b[2], c[2]) < F + 0.15 or min(a[2], b[2], c[2]) > F + 1.5:
            continue
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / (cell / 2)) + 2
        u, v = [q.ravel() / (n - 1) for q in np.meshgrid(np.arange(n), np.arange(n))]
        keep = u + v <= 1
        q = a + u[keep, None] * (b - a) + v[keep, None] * (c - a)
        q = q[(q[:, 2] > F + 0.15) & (q[:, 2] < F + 1.5)]
        i = ((q[:, :2] - low) / cell).astype(int)
        i = i[((i >= 0) & (i < taken.shape)).all(1)]
        taken[i[:, 0], i[:, 1]] = True

    def way(start, goal, width):
        """Can a disc of this width get from start to goal?"""
        r = int(width / 2 / cell)
        near = taken.copy()
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    near |= np.roll(taken, (dx, dy), (0, 1))
        a, b = (tuple(((np.array(q) - low) / cell).astype(int)) for q in (start, goal))
        todo, seen = [a], {a}
        if near[a] or near[b]:
            return False
        while todo:
            x, y = todo.pop()
            if (x, y) == b:
                return True
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in seen and 0 <= q[0] < near.shape[0] and 0 <= q[1] < near.shape[1] and not near[q]:
                    seen.add(q)
                    todo.append(q)
        return False

    door = (4.3, 1.0)
    wanted = [(n, q, 0.9) for n, q in (('the brooms', (-1.55, 2.3)), ('the paint', (3.35, 2.6)), ('behind the counter', (1.2, 2.9)),
                                         ('the south side of the middle rack', (0.5, -1.2)), ('the north side of the rack', (0.5, 1.2)),
                                         ('the store room', (-3.9, 0.3)), ('the back door', (-5.0, 2.55)), ('the side door', (-4.1, -3.4)))]
    wanted = [(n, q, 0.84 if q[0] < STORE_X else w) for n, q, w in wanted]     # through a doorway of 0.89 m
    wanted += [('the counter', (1.7, 1.06), 1.2), ('the foot of the stair', (5.1, -3.38), 1.2)]
    if '--grid' in sys.argv:
        Image.fromarray((~taken.T[::-1] * 255).astype(np.uint8)).resize((taken.shape[0] * 4, taken.shape[1] * 4), 0).save(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'tmp', 'aisles.png'))
    out = ['aisle: no way %.1f m wide from the shop door to %s' % (width, n) for n, q, width in wanted if not way(door, q, width)]
    return out


p.explain('m2 without a visible floor at [2328.5', 'upstairs: the opening of the stair, with a rail around it')
p.explain('through a hole of 2.73 m2', 'upstairs: the opening of the stair, with a rail around it')
p.explain('no rail at the opening in the upper floor, near [3.9', 'over the first steps the upper floor is closed, the opening starts at x 2.1; stair_problems() tests the rail along the opening')
# The kit reports our own models as 'new'. With their names, an explanation covers one model and no other.
for thing in p.new:
    thing.copy_name = thing.name
p.explain('clips: ar_sf_display', 'the displays stand in the shop windows, between the shop and the glass')
p.explain('seats: ar_sf_upper at (5.48, 1.56)', 'this is the hi-fi on its cupboard, and not a seat')
p.explain('clips: ar_sf_shopwins', 'the glass of the shop window, which belongs into the wall')
stairs.add(p, (RAMP_LOW, (Y0 + STAIR_N) / 2, F), (RAMP_HIGH, (Y0 + STAIR_N) / 2, F1), STAIR_N - Y0, STEPS)


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def plan_view(z, size):
    return scene.picture(p.things(), local(0.2, -9.0, 17.0), local(0.2, -0.8, z - 2.0), size, 52, cut=ORIGIN[2] + z)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    out = Image.new('RGB', (1600, 900), (20, 20, 20))
    out.paste(plan_view(3.6, (800, 450)), (0, 0))
    out.paste(plan_view(6.6, (800, 450)), (800, 0))
    out.paste(look((13.0, 8.0, 3.0), (3.0, -0.5, 3.6), (533, 450), 70), (0, 450))
    out.paste(look((4.3, 2.6, F + 1.75), (0.0, -2.8, 1.6), (533, 450), 90), (533, 450))
    out.paste(look((-2.6, -2.2, F1 + 1.75), (4.0, 0.2, F1 + 0.8), (534, 450), 95), (1066, 450))
    out.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    # The kit's pictures take "draw both sides" from the models of the game only. The game also does it for ours.
    for thing in p.room:
        if thing.name.endswith('wins'):
            assets.models()[thing.number] = (thing.name, thing.archive, 300.0, 0x200004, '')
    progress()
    a, b = F + 1.7, F1 + 1.7
    outside = [((14.0, -8.0, 2.5), (3.0, 0.0, 3.6), 70), ((13.0, 9.0, 2.0), (3.0, 0.0, 3.6), 70), ((9.5, 1.0, 1.7), (3.0, 0.5, 1.4), 70),
               ((8.5, -3.2, 1.7), (3.0, -3.3, 1.4), 70), ((-14.0, 6.0, 4.0), (-2.0, 0.0, 3.5), 70), ((-9.5, -6.5, 2.5), (-3.0, -1.0, 2.5), 80)]
    inside = [((4.6, 1.0, a), (-1.0, 0.0, 1.2)), ((3.8, -1.6, a), (0.0, 3.0, 1.0)), ((-1.8, -1.6, a), (4.0, 1.5, 1.0)),
              ((5.3, -2.0, a), (0.0, -3.6, 2.4)), ((-1.9, 2.8, a), (5.0, -3.0, 1.2)), ((5.4, -3.3, a), (0.0, -3.4, 2.6)),
              ((-3.0, -0.5, a), (-5.7, 2.0, 1.0)), ((-3.2, 2.5, a), (-4.5, -4.0, 1.0)),
              ((-2.6, -3.45, b), (3.0, -3.0, F1 + 0.3)), ((-2.5, -2.4, b), (3.0, 1.0, F1 + 0.6)), ((0.0, -1.8, b), (5.7, 0.5, F1 + 0.7)),
              ((4.8, 2.8, b), (0.0, -2.5, F1 + 0.6)), ((2.0, -1.0, b), (-1.5, 3.5, F1 + 0.8)), ((-4.0, -1.3, b), (-4.8, 3.0, F1 + 0.2)),
              ((-3.3, -2.0, b), (-5.3, -3.6, F1 + 0.6)), ((3.5, -2.0, b), (-1.5, -3.6, F1 - 1.0)),
              # out of the upper windows
              ((5.5, -0.16, b), (20.0, -3.0, 1.0)), ((4.0, 2.4, b), (16.0, 8.0, 1.0)), ((-5.5, -0.16, b), (-20.0, 1.0, 1.0)),
              ((3.0, 3.5, b), (4.0, 15.0, 2.0)), ((3.0, -3.8, b), (2.0, -15.0, 2.0)), ((5.5, 2.54, b), (12.0, 3.0, 1.0))]
    views = [look(e, t, fov=f) for e, t, f in outside] + [look(e, t, fov=88) for e, t in inside]
    views += [plan_view(3.6, (800, 500)), plan_view(6.6, (800, 500))]
    for k in range(3):
        part = views[k * 10:(k + 1) * 10]
        out = Image.new('RGB', (1600, 500 * ((len(part) + 1) // 2)))
        for i, v in enumerate(part):
            out.paste(v, (800 * (i % 2), 500 * (i // 2)))
        out.save(os.path.join(p.save(), 'views%d.png' % (k + 1)))


if __name__ == '__main__':
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    progress()
    if '--quick' not in sys.argv:
        problems = p.check(EYES) + stair_problems() + aisle_problems()
        print('\n'.join(problems) or 'every check passed')
    print('\n'.join('%s: %s' % (n, point(*q)) for n, q in STEREOS.items()))
    print('path: ' + ' | '.join(point(*q) for q in PATH))
    p.changed[nights_cut.name] = nights_cut     # after the checks, which compare a changed model with the building
    print(p.save(), 'numbers used:', p.used)
    sheet()
