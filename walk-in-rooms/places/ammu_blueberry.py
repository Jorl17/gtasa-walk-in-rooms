"""The Ammu-Nation of Blueberry: a country gun store, with the counter and racks of the room AMMUN2 of the game.

The room is our own: wood boards, plank floor and beams, inside the four barred windows of the building. The counter, seller
and shop points have the arrangement of AMMUN2, turned by 90 degrees so that the counter faces the street door. The shooting
range of AMMUN2 is in a cellar, and a stair leads down to it from the store room."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import ammu
import cut
import pictures
import scene
import sets
from place import Place

p = Place('AmmuBlueberry', 'sw_block05', (243, -178), 12540)

# Frame of the building: the street front is at x -8 and faces -x, +y is north. Inner faces of the room:
X0, X1, Y0, Y1 = -7.72, 5.0, -11.2, 13.35
F, H = 0.08, 3.6                      # floor and ceiling
PART = (9.65, 9.8)                    # the wall before the store room
OUTER = -7.92                         # the painted windows of the building
WINDOWS = ((-10.37, -7.82), (-5.74, -3.15), (2.14, 4.66), (6.76, 9.32))
SILL, TOP = 0.76, 2.76
NOTCH = (-2.25, 1.26, -7.1)           # the room goes around the porch of the street door
DOOR = (-1.18, 0.32, 2.55)            # the dark opening behind the street door
BLUE = (10.975, 11.865, 2.15)         # the doorway of the blue door to the store room
STAFF = (-4.5, -3.61, 2.15)           # the doorway between shop and store room, to the stair of the range
STAIRWELL = (-3.4, 11.85, 0.55, 13.2)  # the opening in the floor of the store room: x0, y0, x1, y1
CELLAR = -4.5 - 0.53                  # the floor of the range, 4.5 m below the sea, in the frame of the building
FIRING = 8.7                          # where the shooters stand, facing south

# ---------------------------------------------------------------------------------------------- the counter of the game
SELLER = (0.86, 1.0, F)
ammu.counter(p, 90, SELLER)


# ---------------------------------------------------------------------------------------------- the shell
def rectangles(a0, a1, z0, z1, holes):
    """The parts of a wall from a0 to a1 and z0 to z1 around its holes: (from a, to a, from z, to z)."""
    edges = sorted({a0, a1, *(v for h in holes for v in h[:2] if a0 < v < a1)})
    for a, b in zip(edges, edges[1:]):
        heights = sorted({z0, z1, *(v for h in holes if h[0] < b - 1e-6 and h[1] > a + 1e-6 for v in h[2:] if z0 < v < z1)})
        for c, d in zip(heights, heights[1:]):
            if not any(h[0] <= a + 1e-6 and h[1] >= b - 1e-6 and h[2] <= c + 1e-6 and h[3] >= d - 1e-6 for h in holes):
                yield a, b, c, d


# Bands of a wall from the floor up: (up to z, texture, colour, size of the texture).
SHOP_BANDS = ((1.1, 'ah_pnwainscot12', (255, 255, 255), 1.1), (2.88, 'mcstraps_wall2', (228, 216, 190), 2.0),
              (2.98, sets.WHITE, (170, 40, 34), 2.0), (3.06, sets.WHITE, (235, 232, 222), 2.0),
              (3.16, sets.WHITE, (38, 52, 104), 2.0), (H, 'mcstraps_wall2', (228, 216, 190), 2.0))
STORE_BANDS = ((H, 'washapartwall1_256', (140, 142, 134), 2.0),)

shell = sets.Set(p, 'shell', (0, 0, 0), -90, 0)
m = shell.mesh


def wall(axis, at, a0, a1, side, holes=(), bands=SHOP_BANDS):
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
    for a, b, c, d in rectangles(a0, a1, F, H, holes):
        low, high = [back[0], a, c], [back[1], b, d]
        if axis == 1:
            low, high = [a, back[0], c], [b, back[1], d]
        m.solid(low, high)


hole = lambda y0, y1, top: (y0, y1, 0.0, top)
# The front, around the windows, the porch and the blue door.
front_holes = [(a, b, SILL, TOP) for a, b in WINDOWS] + [(NOTCH[0], NOTCH[1], 0.0, H), hole(*BLUE)]
wall(0, X0, Y0, PART[0], 1, front_holes)
wall(0, X0, PART[1], Y1, 1, front_holes, STORE_BANDS)
wall(0, NOTCH[2], NOTCH[0], NOTCH[1], 1, [hole(*DOOR)])
wall(1, NOTCH[0], X0, NOTCH[2], -1)
wall(1, NOTCH[1], X0, NOTCH[2], 1)
wall(0, X1, Y0, PART[0], -1)
wall(1, Y0, X0, X1, 1)
wall(0, X1, PART[1], Y1, -1, bands=STORE_BANDS)
wall(1, Y1, X0, X1, -1, bands=STORE_BANDS)
wall(1, PART[0], X0, X1, -1, [hole(*STAFF)])
wall(1, PART[1], X0, X1, 1, [hole(*STAFF)], STORE_BANDS)
# The sides and top of the staff doorway.
for x0, x1, z0, z1 in ((STAFF[0] - 0.05, STAFF[0], F, STAFF[2]), (STAFF[1], STAFF[1] + 0.05, F, STAFF[2]),
                       (STAFF[0] - 0.05, STAFF[1] + 0.05, STAFF[2], STAFF[2] + 0.06)):
    m.box((x0, PART[0] - 0.012, z0), (x1, PART[1] + 0.012, z1), sets.WOOD, (110, 82, 60))

# Floor: boards in the shop, grey in the store room. Ceiling with dark beams.
# The boards end at the porch of the street door.
for x0, x1, y0, y1 in ((NOTCH[2], X1, Y0, PART[0]), (X0, NOTCH[2], Y0, NOTCH[0]), (X0, NOTCH[2], NOTCH[1], PART[0])):
    m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), 'mp_diner_woodwall', (165, 152, 140), 2.2)
hx0, hy0, hx1, hy1 = STAIRWELL
store_floor = list(rectangles(X0, X1, PART[0], Y1, [(hx0, hx1, hy0, hy1)]))
for a, b, c, d in store_floor:
    m.face([(a, c, F), (b, c, F), (b, d, F), (a, d, F)], (0, 0, 1), 'ammu_floor', (206, 200, 188), 2.0)
m.face([(X0, Y0, H), (X1, Y0, H), (X1, Y1, H), (X0, Y1, H)], (0, 0, -1), sets.WHITE, (178, 170, 152), 2.0, light=1.2)
for y in np.arange(Y0 + 2.0, PART[0] - 1, 4.1):
    m.box((X0, y - 0.11, H - 0.17), (X1, y + 0.11, H), sets.WOOD, (105, 78, 55), 1.0, skip='xXZ')
m.solid((X0, Y0, F - 0.12), (X1, PART[0], F))
for a, b, c, d in store_floor:
    m.solid((a, c, F - 0.12), (b, d, F))
m.solid((X0, Y0, H), (X1, Y1, H + 0.1))

# The casing of the street door, and the steel surround of the blue door, which is smaller than the painted one.
steel = dict(texture=sets.STEEL, colour=(120, 124, 130))
for x0, x1 in ((-7.215, -7.198), (-7.102, -7.085)):
    m.box((x0, -1.23, F - 0.03), (x1, -1.165, 2.56), **steel)
    m.box((x0, 0.30, F - 0.03), (x1, 0.365, 2.56), **steel)
    m.box((x0, -1.165, 2.495), (x1, 0.30, 2.56), **steel)
# The threshold. Without it, people see under the floor, because the porch is 9 cm lower.
m.box((-7.215, -1.165, -0.1), (NOTCH[2], 0.30, F), **steel)
for low, high in (((-7.815, 10.85, 0.04), (-7.79, BLUE[0], 2.45)), ((-7.815, BLUE[1], 0.04), (-7.79, 11.99, 2.45)),
                  ((-7.815, BLUE[0], BLUE[2]), (-7.79, BLUE[1], 2.45)),
                  ((-7.79, BLUE[0] - 0.02, 0.04), (X0 - 0.003, BLUE[0], BLUE[2])), ((-7.79, BLUE[1], 0.04), (X0 - 0.003, BLUE[1] + 0.02, BLUE[2])),
                  ((-7.79, BLUE[0], BLUE[2]), (X0 - 0.003, BLUE[1], BLUE[2] + 0.02))):
    m.box(low, high, solid=True, **steel)
m.box((-7.91, 10.85, 0.02), (X0, 11.99, F - 0.004), sets.STEEL, (90, 92, 96))
# A display table at the north end, in the wood of the panels.
for x in (-1.15, 0.45):
    for y in (5.75, 6.65):
        m.box((x, y, F), (x + 0.09, y + 0.09, F + 0.72), 'ah_pnwainscot12', (150, 118, 90))
m.box((-1.25, 5.65, F + 0.72), (0.65, 6.85, F + 0.8), 'ah_pnwainscot12', (175, 140, 108), 1.0, solid=True)
# The rail around the opening of the stair. It is a part of the store room, because people see it from the shop.
for a, b in (((hx0, hy0 - 0.03), (hx1, hy0 - 0.03)), ((hx1 + 0.03, hy0), (hx1 + 0.03, hy1))):
    for t in np.linspace(0, 1, 5 if a[1] == b[1] else 3):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        m.rod((x, y, F), (x, y, F + 1.0), 0.022, 'metalic_64', (70, 72, 76), sides=5, caps=False)
    for z in (0.55, 1.0):
        m.rod((*a, F + z), (*b, F + z), 0.026, 'metalic_64', (170, 40, 34), sides=6)
    m.solid((min(a[0], b[0]) - 0.02, min(a[1], b[1]) - 0.02, F), (max(a[0], b[0]) + 0.02, max(a[1], b[1]) + 0.02, F + 1.0))
m.make()

# ---------------------------------------------------------------------------------------------- the range in the cellar
below = sets.Set(p, 'cellar', (0, 0, 0), -90, 0).mesh
shade = ammu.cellar(p, below, (X0, Y0, CELLAR), (X1, Y1, -0.63), STAIRWELL, FIRING)
steps = len(below.v)
ammu.stair(below, STAIRWELL[0], 3.6, 11.9, 13.15, F, CELLAR)
shade(steps)
# The walls of the opening, between the ceiling of the cellar and the floor of the store room.
for points, normal in (([(hx0, hy0), (hx0, hy1)], (1, 0, 0)), ([(hx1, hy0), (hx1, hy1)], (-1, 0, 0)),
                       ([(hx0, hy0), (hx1, hy0)], (0, 1, 0)), ([(hx0, hy1), (hx1, hy1)], (0, -1, 0))):
    below.face([(*points[0], -0.63), (*points[1], -0.63), (*points[1], F - 0.001), (*points[0], F - 0.001)], normal,
               'ammu_wall', (150, 146, 136), 2.0)
for a, b, c, d in rectangles(X0, X1, Y0, Y1, [(hx0, hx1, hy0, hy1)]):
    below.solid((a, c, -0.63), (b, d, -0.53))
cellar = p.make([below.part()], (0, 0, 0), below.collision, rows=p.building.rows)
p.cellar((X0 - 0.15, Y0 - 0.15, CELLAR - 0.2), (X1 + 0.15, Y1 + 0.15, -0.63), STAIRWELL)
# People see the handrail and the first steps of the stair in the store room, and in the west half of the shop through the staff
# doorway. The box of that half goes on into the street, for the windows and the blue door.
p.part([cellar], ((X0, PART[0], F - 0.1), (X1, Y1, H + 0.2)), ((-16.0, Y0 - 1, F - 0.6), (STAFF[1] + 0.2, Y1 + 4, H + 0.2)))

ammu.barred_windows(p, WINDOWS, X0, OUTER, SILL, TOP, pane_at=-7.84)

# ---------------------------------------------------------------------------------------------- the building
building = p.building
parts = []
for q in building.parts:
    # The dark space behind the street door and the painted blue door are not needed any more.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'black64' and not (
        q.texture(i) in ('black16', 'mp_bluemetaldoor_256') and (lambda v: v[:, 0].max() < -4 and v[:, 1].min() > -2 and v[:, 1].max() < 12.1)(q.v[q.t[i]]))])
    for y0, y1 in WINDOWS:
        q = cut.part(q, (-8.0, y0, SILL), (-7.85, y1, TOP))
    q = cut.part(q, (STAIRWELL[0], STAIRWELL[1], -0.8), (STAIRWELL[2], STAIRWELL[3], 0.1))
    parts.append(q)
solid = building.collision
for low, high in (((X0 - 0.02, Y0 - 0.02, 0.055), (X1 + 0.02, Y1 + 0.02, H + 0.1)),
                  ((-8.2, BLUE[0], F), (X0, BLUE[1], BLUE[2])), ((-8.2, DOOR[0], F), (-4.5, DOOR[1], DOOR[2])),
                  ((STAIRWELL[0], STAIRWELL[1], -0.8), (STAIRWELL[2], STAIRWELL[3], 0.1))):
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------- doors
p.swap_door('gen_doorext15', 'shop_tall')
p.door('steel', (-7.76, BLUE[0] - 0.03, F), 90)
p.door('steel', (STAFF[0] - 0.03, (PART[0] + PART[1]) / 2, F), 0)


# ---------------------------------------------------------------------------------------------- pictures and papers
def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def text(d, size, xy, words, face, fill, width):
    f = font(face, size)
    assert d.textlength(words, font=f) <= width, (words, 'runs over its paper')
    d.text(xy, words, font=f, fill=fill, anchor='mm')


# The notice about the range in the cellar.
poster = Image.new('RGB', (1024, 512), (232, 224, 198))
d = ImageDraw.Draw(poster)
text(d, 78, (512, 80), 'SHOOTING RANGE', 'arialbd', (150, 34, 28), 960)
text(d, 58, (512, 188), 'IN THE CELLAR', 'arialbd', (20, 24, 60), 900)
for k, radius in enumerate((100, 72, 44, 16)):
    d.ellipse((512 - radius, 350 - radius, 512 + radius, 350 + radius), fill=(30, 26, 22) if k % 2 == 0 else (240, 236, 220))
text(d, 40, (200, 350), 'THROUGH THE', 'arialbd', (20, 24, 60), 340)
text(d, 40, (824, 350), 'RANGE DOOR', 'arialbd', (20, 24, 60), 340)
p.texture('ab_range', poster.resize((1024, 512)))
door_sign = Image.new('RGB', (256, 64), (150, 34, 28))
text(ImageDraw.Draw(door_sign), 40, (128, 32), 'RANGE', 'arialbd', (245, 240, 225), 240)
p.texture('ab_rangesign', door_sign)

# The one joke of the store, written by hand.
note = Image.new('RGB', (256, 256), (242, 226, 140))
d = ImageDraw.Draw(note)
for i, words in enumerate(("NO, you can't", "try it out in", "the parking lot.", "", "- Mgmt")):
    text(d, 30, (128, 48 + 40 * i), words, 'Inkfree', (30, 30, 60), 236)
d.ellipse((120, 8, 136, 24), fill=(170, 40, 36))
p.texture('ab_note', note)

for name, archive in (('cj_coltposter', 'cj_ammo_posters'), ('cj_flag1', 'cj_ammo_posters'), ('gun_xtra4', 'cj_ammun_extra'),
                      ('ammu_boots3', 'cj_ammun_extra'), ('ammu_clothes', 'cj_ammun_extra'), ('cj_back_board', 'cj_ammun_extra'), ('mp_gun_man', 'posters'), ('mp_gun_man2', 'posters'), ('mp_gun_targets', 'posters'),
                      *((n, 'cj_ammun_extra') for n in ammu.BOARDS)):
    p.texture(name, like=(archive, name))
for name in ('cj_coltposter', 'cj_flag1', 'gun_xtra4'):
    p.signs.add(name)

decor = sets.Set(p, 'decor', (0, 0, 0), -90, 0)
m = decor.mesh


def hang(texture, axis, at, side, centre, z, width, height, frame=(60, 45, 34), out=0.012, tilt=0.0):
    """A flat picture on a wall at the coordinate `at` of `axis`, towards `side`, with its middle at `centre` along the wall."""
    normal = [0, 0, 0]
    normal[axis] = side
    right = -side if axis == 1 else side
    front = at + side * out

    def point(u, v):
        a, b = u * math.cos(tilt) - v * math.sin(tilt), u * math.sin(tilt) + v * math.cos(tilt)
        along = centre + right * a
        return (front, along, z + b) if axis == 0 else (along, front, z + b)
    w, h = width / 2, height / 2
    m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, fit=not tilt, light=1.05) if not tilt else \
        m.face([point(-w, -h), point(w, -h), point(w, h), point(-w, h)], normal, texture, fit=True, light=1.05)
    if frame:
        for u0, u1, v0, v1 in ((-w - 0.035, w + 0.035, h, h + 0.035), (-w - 0.035, w + 0.035, -h - 0.035, -h),
                               (-w - 0.035, -w, -h, h), (w, w + 0.035, -h, h)):
            corners = np.array([point(u, v) for u in (u0, u1) for v in (v0, v1)])
            low, high = corners.min(0), corners.max(0)
            low[axis], high[axis] = sorted((at, front + side * 0.008))
            m.box(low, high, sets.WOOD, frame)


# The gun wall behind the counter: four pegboards, and the sign of the company above them.
for i, name in enumerate(ammu.BOARDS):
    hang(name, 0, X1, -1, -1.55 + 1.72 * i, 1.92, 1.6, 1.3, out=0.03)
# A dark board for the long guns of the game, north of the pegboards.
m.box((X1 - 0.03, 5.0, 1.22), (X1, 8.9, 2.62), 'cj_back_board', (205, 200, 190), 0.45)
m.make()

banner = sets.Set(p, 'sign', (X1, 1.0, F), 180, 0)
ammu.company_sign(banner, 3.9, 2.66, y=-0.09)
banner.mesh.make()


posters = sets.Set(p, 'posters', (0, 0, 0), -90, 0)
m = posters.mesh
# Front wall, between the windows.
hang('cj_coltposter', 0, X0, 1, -6.75, 1.95, 1.1, 1.1)
hang('ab_range', 0, X0, 1, 5.72, 1.95, 1.64, 0.82)
# South wall: boots, clothes, a trophy and targets.
hang('ammu_boots3', 1, Y0, 1, -5.6, 1.85, 1.7, 1.55)
hang('ammu_clothes', 1, Y0, 1, -3.55, 1.85, 1.7, 1.55)
hang('mp_gun_man', 1, Y0, 1, 2.7, 1.9, 0.62, 1.24, frame=None)
hang('mp_gun_man2', 1, Y0, 1, 3.55, 1.82, 0.62, 1.24, frame=None)
# Back wall of the hunting corner.
hang('cj_flag1', 0, X1, -1, -7.2, 2.3, 2.0, 1.05, frame=None, out=0.02)
hang('mp_gun_targets', 0, X1, -1, -4.3, 1.95, 1.0, 1.0, frame=None)
# North end of the shop, beside the staff door.
hang('gun_xtra4', 1, PART[0], -1, -2.7, 1.65, 0.62, 0.62)
hang('ab_rangesign', 1, PART[0], -1, (STAFF[0] + STAFF[1]) / 2, STAFF[2] + 0.26, 0.82, 0.21)
# The note beside the staff door.
hang('ab_note', 1, PART[0], -1, -5.3, 1.5, 0.34, 0.34, frame=None, tilt=0.07)
m.make()

# ---------------------------------------------------------------------------------------------- furniture of the game
def panel_wood(parts):
    """The pale wood of the rifle racks, replaced by the darker wood of the wall panels."""
    for q, _ in parts:
        q.materials = [dict(x, texture='ah_pnwainscot12', colour=(205, 185, 165, 255)) if x['texture'].startswith('cj_wood1') else x for x in q.materials]
    return parts


racks = ammu.Island(p, panel_wood(ammu.pieces(('cj_ammun_bits1', 'vg_mun_xtras3'), (286.0, -76.6, 1000.3), (290.0, -74.4, 1003.0))))
shelves = ammu.Island(p, ammu.pieces(('cj_ammun_bits1', 'vg_mun_xtras3'), (286.0, -63.4, 1000.3), (290.0, -59.6, 1003.0),
                                  textures=lambda name: name != 'cj_tar1' and not name.startswith('cj_wood')))
# The bear target of the game, a figure cut to its shape.
bear = ammu.Island(p, ammu.pieces(('cj_ammun_bits1',), (292.0, -77.2, 1000.3), (294.0, -76.2, 1003.0), textures=lambda name: name == 'cj_griz'))
bear.place((0.6, PART[0] - 0.16, F), 0)
racks.place((-3.9, -5.4, F), 0)
racks.place((0.6, -5.4, F), 0)
shelves.place((-3.9, -8.4, F), 0)
shelves.place((0.6, -8.4, F), 0)
# The rack of the game has its boxes on one side only. The same boxes, turned around, fill the other side.
stock = ammu.pieces(('cj_ammun_bits1', 'vg_mun_xtras3'), (286.0, -63.4, 1000.3), (290.0, -59.6, 1003.0),
                    textures=lambda name: name.startswith(('cj_bulletbox', 'cj_nail')))
stock = ammu.Island(p, stock)
for x, y in ((-3.9, -8.4), (0.6, -8.4)):
    stock.place((x + 0.175, y + 0.42, F + 0.28), 180)
# The north end of the shop has a third rack for rifles, and in the store room the stock stands on racks of the same kind.
racks.place((-4.2, 6.6, F), 0)
shelves.place((-6.0, Y1 - 0.75, F), 0)
# Racks on the open floor: two at the north end and one between the door and the counter. The walks of the customers
# pass beside them.
racks.place((-6.2, 8.3, F), 0)
racks.place((-1.0, 7.75, F), 0)
racks.place((-2.3, 3.8, F), 0)


def game(number, x, y, z=F, yaw=0, solid=True):
    """A model of the game with the middle of its footprint at (x, y) and its lowest point at z."""
    thing = p.add(number, (x, y, z))
    thing.rows = sets.turn(yaw) @ p.building.rows
    v = np.vstack([q.v for q in thing.parts])
    low, high = v.min(0), v.max(0)
    thing.position = p.world((x, y, z))[0] - np.array([(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]) @ thing.rows
    return thing


game(1736, X1 - 0.34, -7.2 - 2.0, 1.9, yaw=-90, solid=False)   # a stag head
game(2359, -0.6, 6.25, F + 0.8, yaw=10, solid=False)    # ammunition on the display table
game(2358, 0.2, 6.2, F + 0.8, yaw=-8, solid=False)
game(2359, 4.5, -10.4, yaw=90)
game(2358, 4.6, -9.2, yaw=90)
game(2358, 4.6, -9.2, F + 0.24, yaw=82)
game(2358, 4.6, -1.9 - 4.9, yaw=90)
game(1885, -6.9, -2.75, yaw=10)                                 # shop baskets beside the door
game(1886, X1 - 0.3, PART[0] - 0.35, H - 0.75, yaw=-135, solid=False)
game(1886, X0 + 0.3, Y0 + 0.35, H - 0.75, yaw=45, solid=False)

# South of the way from the door to the seller: a table of cartridges, and crates of them on the floor beside it.
table = sets.Set(p, 'offer', (0, 0, 0), -90, 0)
for x in (-4.0, -2.45):
    for y in (-2.75, -1.94):
        table.mesh.box((x, y, F), (x + 0.09, y + 0.09, F + 0.72), 'ah_pnwainscot12', (150, 118, 90))
table.mesh.box((-4.1, -2.85, F + 0.72), (-2.26, -1.75, F + 0.8), 'ah_pnwainscot12', (175, 140, 108), 1.0, solid=True)
table.mesh.solid((-4.1, -2.85, F), (-2.26, -1.75, F + 0.72))
table.mesh.make()
for number, x, y, yaw in ((2358, -3.65, -2.3, 6), (2359, -2.75, -2.25, -12)):
    game(number, x, y, F + 0.8, yaw=yaw, solid=False)
for number, x, y, z, yaw in ((2358, -1.6, -2.35, F, 88), (2358, -1.6, -2.35, F + 0.24, 96), (2359, -1.55, -1.75, F, 4)):
    game(number, x, y, z, yaw=yaw)

# The store room: crates, ammunition and the gunsmith's bench.
for x, y, yaw in ((3.9, 10.6, 8), (3.9, 12.3, -5), (2.1, 12.55, 90)):
    game(2977, x, y, F - 0.1, yaw=yaw)
for x, y, z, yaw in ((1.3, 12.9, F, 0), (1.3, 12.9, F + 0.24, 4), (1.3, 12.9, F + 0.48, -3), (1.3, 11.6, F, 92), (1.3, 11.6, F + 0.24, 84)):
    game(2358, x, y, z, yaw=yaw)
bench = game(941, -2.3, PART[1] + 0.66, yaw=180)
bench_top = F + np.ptp(np.vstack([q.v for q in bench.parts])[:, 2])

# On the front of the counter, beside the place where CJ buys: the till, boxes of cartridges and two guns that somebody
# wants to see.
TOP_OF_COUNTER = F + 1.0
game(2369, -0.25, 3.0, TOP_OF_COUNTER, yaw=-90, solid=False)
# Weapons of the game: hunting guns and others on the light board of the back wall, two on the counter for somebody
# who wants to see them, and one on the bench of the gunsmith.
HUNG = (('cuntgun', 5.75, 2.32), ('chromegun', 7.15, 2.32), ('mp5lng', 8.35, 2.3), ('shotgspa', 5.7, 1.9), ('m4', 7.0, 1.9),
        ('micro_uzi', 8.35, 1.9), ('sniper', 6.0, 1.47), ('sawnoff', 7.4, 1.47), ('desert_eagle', 8.5, 1.47))
ammu.guns(p, [(name, (X1 - 0.09, y, z), -90, False) for name, y, z in HUNG]
          + [('cuntgun', (-0.3, -0.7, TOP_OF_COUNTER + 0.05), 97, True), ('silenced', (-0.28, 2.45, TOP_OF_COUNTER + 0.035), 115, True), ('chromegun', (-2.5, PART[1] + 0.55, bench_top + 0.05), 12, True)])

# Lamps.
sets.ceiling_lamps(p, (-1.35, -0.75, F), 180, H - F - 0.002, columns=5, rows=3, spacing=(4.1, 4.0), style='panel')

# ---------------------------------------------------------------------------------------------- the shop script and people
p.remove_door('AMMUN2', 242.7, -178.5)
# The game does not draw what is behind an occluder, and two of them stand where the room is now.
p.map_lines += ['NoOccluder=251.171, -176.798, -0.68824', 'NoOccluder=260.626, -177.153, -0.68824']
low, high = p.box()
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*(low - (0, 0, 1)), *(high + (0, 0, 1)))
p.ini = ammu.zone(p, 'AMMUN2', box)
# The challenge of the range takes place in the cellar.
p.ini = p.ini.replace('Virtual=AMUNAT\n', 'Virtual=AMUNAT,SHOOT,SHRANGE\n%s\n' % ammu.range_zone(
    p, p.world((0, FIRING, CELLAR))[0], p.world((0, 10.2, CELLAR))[0]))
p.ini += 'QuietN=%.1f,%.1f,%.1f, %.1f,%.1f,%.1f\n' % (*p.world((X0, Y0, CELLAR - 0.3))[0], *p.world((X1, Y1, -0.65))[0])

NODES = [(-9.4, -0.45), (-7.6, -0.45), (-6.2, -0.45), (-6.0, -3.6), (-6.0, -6.9), (-1.6, -6.9), (-1.6, -10.0), (-6.0, -10.0),
         (-4.6, 3.0), (-6.0, 6.8), (-1.6, -3.6), (-2.8, 6.0)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 5), (3, 9), (9, 10), (4, 11), (11, 6), (9, 12)]
SPOTS = [(7, (0, -1)), (8, (0, -1)), (6, (-1, 0)), (11, (-0.3, -1)), (10, (0, 1)), (12, (1, 0.3)), (9, (-1, 0))]
p.ini += '\n' + ammu.customers(p, (0, -2), NODES, LINKS, SPOTS, exits=[(-10.0, -15.0), (-10.0, 16.0)])
# Two people who are inside already when CJ arrives: a hunter looks at the boots, another man at the rifle racks.
INSIDE = [(161, (-5.3, -10.6), (0, -1), 'COP_AMBIENT, Coplook_think'), (34, (-2.15, -5.4), (1, 0), 'ON_LOOKERS, lkaround_loop')]
p.ini += '\n' + ammu.crowd(p, (0, -2), INSIDE, F + 0.02)

# ---------------------------------------------------------------------------------------------- what must work
p.street = p.world((-9.6, -0.45, 0.6))[0]
p.opening((-7.2, -1.165, F), (-7.1, 0.30, 2.495), 0)
p.opening((-7.89, BLUE[0], F), (X0, BLUE[1], BLUE[2]), 0)
at = lambda x, y: p.world((x, y, F + 0.5))[0]
p.goals = {'inside the street door': at(-6.0, -0.45), 'in front of the seller': at(-1.32, 1.0), 'the hunting corner': at(-6.0, -10.0),
           'the north end': at(-1.0, 8.6), 'the store room': at(-3.0, 11.2), 'the street at the blue door': at(-10.6, 11.4), 'the range': p.world((0.0, 10.4, CELLAR + 0.5))[0]}
EYES = [p.world((x, y, F + 1.62))[0] for x, y in ((-6.0, -0.45), (-3.0, 1.0), (-4.0, -7.0), (0.0, -10.0), (-4.0, 6.0), (2.5, 8.0),
                                                    (-1.0, 11.0), (-6.5, 9.0), (2.8, -3.0))]

p.explain('m2 without a visible floor at [ 250.  -165.3]', 'the opening of the stair in the store room, with a rail around it')
p.explain('through a hole of 3.51 m2 at [ 250.  -165.4]', 'the opening of the stair: the stair has its own collision, and a rail keeps people out')
p.explain('wallwindblank_256', 'it is the plain plastered wall of the back buildings behind our back wall, without a window in the picture')

if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES)
    print('\n'.join(problems) or 'every check passed')
    print(p.save(), 'zone:', p.zone_numbers.replace('\n', ' '))
    W = lambda *q: p.world(q)[0]
    picture = lambda eye, target, size=(800, 500), **options: scene.picture(p.things(), W(*eye), W(*target), size, **options)
    picture((-6.6, -3.6, 2.0), (3.0, 3.0, 1.3), (1600, 900), fov=85).save(os.path.join(p.save(), 'progress.png'))
    views = [picture((-19, -9, 3.0), (-7, 0, 2.0)), picture((-19, 13, 3.0), (-7, 4, 2.0)),
             picture((-6.4, -0.4, 1.75), (3, 1.4, 1.4), fov=85), picture((-1.5, -2.4, 1.75), (5, 5, 1.5), fov=85),
             picture((-6.8, -3.2, 2.0), (1, -10, 1.0), fov=85), picture((3.8, -10.3, 2.0), (-6, -4, 1.0), fov=85),
             picture((-0.5, 2.0, 1.75), (-7.7, 4.5, 1.5), fov=85), picture((3.5, 3.0, 2.0), (-7.7, -4, 1.3), fov=85),
             picture((-6.5, 3.5, 1.9), (-1, 9.6, 1.3), fov=85), picture((-6.8, 10.3, 1.9), (2, 12.8, 0.9), fov=85),
             picture((-1.3, -1.0, 30), (-1.28, 1.0, 0), fov=60, cut=p.building.position[2] + 3.3),
             picture((-1.3, -1.0, 30), (-1.28, 1.0, 0), fov=60, cut=p.building.position[2] + 1.3, collision=True)]
    sheet = Image.new('RGB', (1600, 3000))
    for i, v in enumerate(views):
        sheet.paste(v, (800 * (i % 2), 500 * (i // 2)))
    sheet.save(os.path.join(p.save(), 'views.png'))
