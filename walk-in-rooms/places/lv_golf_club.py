"""The club house of the Yellow Bell golf course in Las Venturas.

A hall with the reception, the trophies and a small pro shop on the ground floor, a stair, and upstairs the members' lounge
with the bar, over the terrace and the course. The two teleports of the old building (street door and terrace door) are
real doors. Everything is in the frame of the building, which is not turned: +x is the street (east), +y is north.
The rest of the large building stays closed: behind the walls of these two rooms nobody can see anything.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import cut
import dff
import flat
import music
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('GolfClubLV', 'vegasglfhse1', (1436, 2774), 19100)
B = p.building

# ---------------------------------------------------------------------------------------------------- the measures
F, C0, BAY_C = 0.08, 3.62, 2.74         # ground floor, its ceiling, the lower ceiling of the two window bays
F2, C2 = 4.06, 7.30                     # the lounge upstairs
EAST, EAST_OUT = 19.79, 19.91           # the wall of the hall at the entrance, and the glazed wall of the building
BAY, BAY_OUT = 21.58, 21.73             # the walls of the window bays, and the outer wall
HALL_W = 7.50                           # the west wall of the hall
WEST, WEST_OUT = -5.50, -5.65           # the west wall of the lounge, and the outer wall towards the terrace
UP_E = 4.40                             # the east wall of the lounge; a passage leads from it to the stair
S, N = -9.60, 9.60
HS, HN = -3.35, 8.30             # the side walls of the hall; the building behind them stays closed
BAY_N = (3.60, HN)                # the window bay beside the entrance
GLAZED = (-3.16, 2.35, 2.81)            # the glazed entrance wall: y from, y to, height
FRONT_DOOR = (-1.30, 0.54)              # opening of the two leaves of the street door
TERRACE_DOOR = (-0.62, 0.82)
GROUND_WINDOWS = ((3.71, 8.01),)
UP_WINDOWS = ((-9.23, -5.01), (-4.38, -0.20), (0.42, 4.61), (5.23, 9.45))
SILL, HEAD = 0.72, 2.24
UP_SILL, UP_HEAD = 5.03, 7.19
STEPS, TREAD = 23, 0.27
RISE = (F2 - F) / STEPS
FOOT = HALL_W + STEPS * TREAD
STAIR = (6.70, HN)                    # y of the stair
WELL_E, WELL_C = 11.70, 6.70            # the stairwell goes up to here through the ceiling of the hall


def L(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise(a, amount, seed):
    r = np.random.default_rng(seed)
    a = a.astype(float) + r.normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def plaid():
    a = np.zeros((256, 256, 3))
    a[:] = (34, 66, 46)
    for low, high, colour, share in ((0, 70, (18, 38, 32), 0.6), (104, 116, (128, 40, 36), 0.65), (176, 236, (30, 40, 70), 0.55),
                                     (86, 90, (190, 158, 84), 0.7), (130, 134, (190, 158, 84), 0.7), (204, 208, (128, 40, 36), 0.6)):
        for axis in (0, 1):
            band = a[low:high] if axis == 0 else a[:, low:high]
            band[...] = band * (1 - share) + np.array(colour) * share
    return noise(a, 5, 1)


def wallpaper():
    a = np.zeros((256, 256, 3))
    a[:] = (44, 76, 58)
    for x in range(0, 256, 32):
        a[:, x:x + 12] = (38, 68, 52)
        a[:, x + 21:x + 23] = (112, 108, 68)
    return noise(a, 3, 2)


PALETTE = {'brass': (190, 152, 72), 'darkbrass': (128, 98, 46), 'white': (228, 224, 212), 'black': (26, 26, 26), 'green': (30, 62, 44),
           'tan': (158, 112, 66), 'red': (122, 38, 34), 'navy': (32, 40, 68), 'cream': (214, 200, 164), 'steel': (168, 170, 172),
           'felt': (62, 118, 56), 'shadow': (52, 40, 30), 'silver': (205, 208, 212), 'brown': (92, 58, 34), 'ivory': (240, 236, 222),
           'gold': (214, 176, 80)}


def palette():
    im = Image.new('RGB', (128, 128))
    for i, colour in enumerate(PALETTE.values()):
        x, y = 32 * (i % 4), 32 * (i // 4)
        tile = np.zeros((32, 32, 3)) + colour
        tile *= np.linspace(1.12, 0.86, 32)[None, :, None]
        im.paste(Image.fromarray(tile.clip(0, 255).astype(np.uint8)), (x, y))
    return im


PAINT = p.texture('gc_paint', palette(), plain=True)
CARPET = p.texture('gc_plaid', plaid(), plain=True)
GREEN = p.texture('gc_green', wallpaper(), plain=True)
WOOD = p.texture('cj_wood5', like=('cj_office', 'cj_wood5'))
PANEL = p.texture('ah_pnwainscot12', like=(sets.TEXTURES['ah_pnwainscot12'], 'ah_pnwainscot12'))
PARQUET = p.texture('mp_diner_wood', like=('burg_1', 'mp_diner_wood'))
CEIL = p.texture('whiteceil_int', like=('svvgmid', 'whiteceil_int'))


def swatch(name):
    i = list(PALETTE).index(name)
    u, v = (i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4
    return lambda pts: np.stack([u + 0.05 * np.sin(pts[:, 0] * 7 + pts[:, 1] * 5), np.full(len(pts), v)], 1)


# ---------------------------------------------------------------------------------------------------- helpers
def box(m, low, high, colour, solid=True, light=(178, 126), skip=()):
    """A box in one colour of the palette. skip: the sides that nobody sees, as (axis, -1 or 1)."""
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side in ((low[axis], -1), (high[axis], 1)):
            c = np.full((4, 3), value, float)
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            facing = np.zeros(3)
            facing[axis] = side
            shade = light if axis == 2 and side > 0 else (light[0] - 14 * (axis + 1), light[1] - 10)
            if (axis, side) in skip or axis == 2 and side < 0 and value < 1.0:
                continue
            m.face(c, facing, PAINT, swatch(colour), shade, solid)


def lathe(m, at, profile, colour, sides=10, light=(188, 130)):
    """A turned shape: profile is a list of (radius, height) from the bottom up."""
    at = np.asarray(at, float)
    ang = np.linspace(0, 2 * math.pi, sides + 1)
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for a, b in zip(ang, ang[1:]):
            ring = [at + (r * math.cos(t), r * math.sin(t), z) for r, z, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]
            ring = [q for i, q in enumerate(ring) if i == 0 or np.linalg.norm(q - ring[i - 1]) > 1e-4]
            if len(ring) < 3:
                continue
            mid = (a + b) / 2
            facing = np.array([math.cos(mid) * (z1 - z0), math.sin(mid) * (z1 - z0), r0 - r1])
            if np.linalg.norm(facing) < 1e-6:
                continue
            k = 0.72 + 0.28 * abs(math.cos(mid - 0.8))
            m.face(ring, facing, PAINT, swatch(colour), (int(light[0] * k), int(light[1] * k)))


def flatface(m, axis, at, low, high, facing, texture, light=(190, 140)):
    """A picture that fills a rectangle and reads correctly from the side it faces."""
    m.rect(axis, at, low, high, facing, texture, light=light, fit=True)


def wall(m, axis, at, span, base, height, facing, holes=()):
    """A wall of the club: wood panels up to 1 m, green paper above, and two brass-coloured mouldings."""
    m.wall(axis, at, span, base + 1.0, facing, PANEL, holes, v=(base, base + 1.0), uv=1.0, base=base)
    m.wall(axis, at, span, height, facing, GREEN, holes, uv=0.55, base=base + 1.0)
    side = 1 - axis
    # Mouldings, cut at the holes.
    for z, tall, out, colour in ((base + 1.0, 0.045, 0.025, 'darkbrass'), (base, 0.11, 0.018, 'shadow'), (height - 0.09, 0.09, 0.03, 'cream')):
        gaps = sorted((h[0], h[1]) for h in holes if h[2] < z + tall and h[3] > z)
        here = span[0]
        for a, b in gaps + [(span[1], span[1])]:
            if a - here > 0.04:
                low, high = [0, 0, z], [0, 0, z + tall]
                low[axis], high[axis] = sorted((at, at + facing * out))
                low[side], high[side] = here, min(a, span[1])
                box(m, low, high, colour, solid=False)
            here = max(here, b)


def jambs(m, x0, x1, ya, yb, z0, z1, colour='white'):
    """The four sides of an opening through an outer wall, from x0 to x1."""
    for y, f in ((ya, 1), (yb, -1)):
        m.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, f, 0), PAINT, swatch(colour), (170, 120), True)
    m.face([(x0, ya, z1), (x1, ya, z1), (x1, yb, z1), (x0, yb, z1)], (0, 0, -1), PAINT, swatch(colour), (150, 110), True)
    m.face([(x0, ya, z0), (x1, ya, z0), (x1, yb, z0), (x0, yb, z0)], (0, 0, 1), PAINT, swatch('steel'), (170, 120), True)


def sign(name, size, lines, back, ink, border=None):
    im = Image.new('RGB', size, back)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([8, 8, size[0] - 9, size[1] - 9], outline=border, width=6)
    for text, y, high, face in lines:
        f = font(high, face)
        while d.textlength(text, font=f) > size[0] * 0.9:
            high -= 2
            f = font(high, face)
        d.text((size[0] / 2, y), text, font=f, fill=ink, anchor='mm')
    return p.texture(name, im)


# ---------------------------------------------------------------------------------------------------- the building
# The glass of the windows: the faces of the building with their texture, whose dark panes we make see-through.
def clear(name, texture, panes):
    a = np.array(Image.fromarray(txd.image(B.archive, texture)).convert('RGBA').resize((512, 512), Image.LANCZOS))
    a[..., 3] = 255
    for x0, y0, x1, y1 in panes:
        part = a[y0:y1, x0:x1]
        part[part[..., :3].max(2) < 120, 3] = 50
    p.texture(name, Image.fromarray(a, 'RGBA'), plain=True)
    return name


GLASS_WIN = clear('ar_gc_win', 'hotel2base1_256', [(22, 102, 470, 380)])


def inside_of(q, x, ya, yb, za, zb):
    """The piece of a part that lies on the plane x within a rectangle."""
    v = B.local(B.world(q.v))
    ids = [i for i in range(len(q.t)) if np.allclose(v[q.t[i]][:, 0], x, atol=0.03)]
    if not ids:
        return None
    q = q.keep(ids)
    for low, high in (((-50, -50, -5), (50, ya, 30)), ((-50, yb, -5), (50, 50, 30)), ((-50, ya, -5), (50, yb, za)), ((-50, ya, zb), (50, yb, 30))):
        q = cut.part(q, low, high)
    return q if len(q.t) else None


RECTS = [(BAY_OUT, a, b, SILL, HEAD, 'hotel2base1_256', GLASS_WIN) for a, b in GROUND_WINDOWS] \
    + [(WEST_OUT, a, b, UP_SILL, UP_HEAD, 'hotel2base1_256', GLASS_WIN) for a, b in UP_WINDOWS] \
    + [(EAST_OUT, GLAZED[0], GLAZED[1], 0.0, GLAZED[2], 'marinadoor1_256', None)]
DOOR_HOLES = [(19.70, 19.98, *FRONT_DOOR, 0.02, F + 2.07), (-5.76, -5.55, *TERRACE_DOOR, F2, F2 + 2.39)]
panes = []
for q in B.parts:
    for x, ya, yb, za, zb, old, new in RECTS:
        g = None if new is None else inside_of(q, x, ya, yb, za, zb)
        if g is None:
            continue
        g = g.keep([i for i in range(len(g.t)) if g.texture(i) == old])
        for x0, x1, da, db, z0, z1 in DOOR_HOLES:
            if x0 < x < x1:
                g = cut.part(g, (x0, da, z0 - 0.1), (x1, db, z1))
        if len(g.t):
            g.materials = [dict(m, texture=new, colour=(255, 255, 255, 255)) for m in g.materials]
            g.extension = b''
            panes.append(g)

parts = []
for q in B.parts:
    for x, ya, yb, za, zb, *_ in RECTS:
        q = cut.part(q, (x - 0.04, ya, za - 0.001 if za else 0.005), (x + 0.06, yb, zb))
    for x0, x1, ya, yb, z0, z1 in DOOR_HOLES:
        q = cut.part(q, (x0, ya, z0), (x1, yb, z1))
    parts.append(q)
solid = B.collision
for low, high in (((HALL_W - 0.15, HS - 0.02, 0.02), (EAST + 0.02, HN + 0.02, C0 + 0.05)),
                  ((EAST - 0.1, BAY_N[0], 0.02), (BAY + 0.02, BAY_N[1], BAY_C)),
                  ((WEST - 0.02, S - 0.02, F2 - 0.1), (UP_E + 0.15, N + 0.02, C2 + 0.05)),
                  ((HALL_W - 0.15, STAIR[0] - 0.02, C0 - 0.1), (WELL_E, HN + 0.02, WELL_C)),
                  ((UP_E, STAIR[0] - 0.02, F2 - 0.1), (HALL_W, HN + 0.02, C2))):
    solid = cut.collision(solid, low, high)
for x, ya, yb, za, zb, *_ in RECTS:
    solid = cut.collision(solid, (x - 0.2, ya, max(za, 0.02)), (x + 0.1, yb, zb))
for x0, x1, ya, yb, z0, z1 in DOOR_HOLES:
    solid = cut.collision(solid, (x0, ya - 0.02, z0), (x1, yb + 0.02, z1 + 0.02))
p.change_building(parts, solid)

# The golden doors that Enterable Hidden Interiors has hung in front of the terrace windows go away: ours is a real door.
for y in (2771.96, 2775.94):
    p.move('newtowerdoor1', (1430.33, y), (0, 0, -40))

# ---------------------------------------------------------------------------------------------------- the glass
both = []
for g in panes:
    g.t = np.vstack([g.t, g.t[:, ::-1]])
    g.mat = np.concatenate([g.mat, g.mat])
    both.append(g)
import col as _col
pane_solid = _col.Collision('new', 0)
for x, ya, yb, za, zb, *_ in RECTS:
    spans = [(ya, yb)]
    if x == EAST_OUT:
        spans = [(ya, FRONT_DOOR[0]), (FRONT_DOOR[1], yb)]
    if x == WEST_OUT and ya < TERRACE_DOOR[1] and yb > TERRACE_DOOR[0]:
        spans = [(a, b) for a, b in ((ya, min(yb, TERRACE_DOOR[0])), (max(ya, TERRACE_DOOR[1]), yb)) if b - a > 0.05]
    for a, b in spans:
        c = np.array([(x - 0.02, a, max(za, 0.03)), (x - 0.02, b, max(za, 0.03)), (x - 0.02, b, zb), (x - 0.02, a, zb)])
        pane_solid.add_faces(c, np.array([(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)]), 45)
p.make([dff.merge(both)], (0, 0, 0), pane_solid, name='ar_golf_glass')

# ---------------------------------------------------------------------------------------------------- the hall
# The glazed entrance, with the bars where the painted ones were.
e = flat.Model(p)
X = EAST_OUT - 0.02
WIDE_ = GLAZED[1] - GLAZED[0]
ALU = 'steel'


def bar(ya, yb, za, zb):
    box(e, (X - 0.025, ya, za), (X + 0.015, yb, zb), ALU, solid=False)


for share in (0.0, 0.163, 0.845, 1.0):
    y = min(max(GLAZED[0] + share * WIDE_, GLAZED[0] + 0.03), GLAZED[1] - 0.03)
    bar(y - 0.025, y + 0.025, F, GLAZED[2])
for y in (FRONT_DOOR[0] - 0.035, FRONT_DOOR[1] + 0.035):
    bar(y - 0.04, y + 0.04, F, GLAZED[2])
bar(FRONT_DOOR[0], FRONT_DOOR[1], F + 2.07, F + 2.15)
bar((FRONT_DOOR[0] + FRONT_DOOR[1]) / 2 - 0.025, (FRONT_DOOR[0] + FRONT_DOOR[1]) / 2 + 0.025, F + 2.15, GLAZED[2])
bar(GLAZED[0], GLAZED[1], GLAZED[2] - 0.06, GLAZED[2])
for ya, yb in ((GLAZED[0], FRONT_DOOR[0] - 0.07), (FRONT_DOOR[1] + 0.07, GLAZED[1])):
    for z in (0.93, 1.82):
        bar(ya, yb, z - 0.022, z + 0.022)
    bar(ya, yb, F, F + 0.1)
for ya, yb, za in ((GLAZED[0], FRONT_DOOR[0], F), (FRONT_DOOR[1], GLAZED[1], F), (*FRONT_DOOR, F + 2.07)):
    for side in (-1, 1):
        e.face([(X, ya, za), (X, yb, za), (X, yb, GLAZED[2]), (X, ya, GLAZED[2])], (side, 0, 0), flat.GLASS, lambda pts: pts[:, 1:] * 0.1)
e.make('ar_golf_entrance')

m = flat.Model(p)
# floor and ceiling
m.rect(2, F, (HALL_W - 0.12, HS), (EAST, HN), 1, PARQUET, uv=0.45, solid=True)
m.rect(2, F, (EAST, BAY_N[0]), (BAY, BAY_N[1]), 1, PARQUET, uv=0.45, solid=True)
m.rect(2, BAY_C, (EAST, BAY_N[0]), (BAY, BAY_N[1]), -1, CEIL, uv=0.4, light=(150, 112), solid=True)
for low, high in (((HALL_W, HS), (WELL_E, STAIR[0] - 0.06)), ((WELL_E, HS), (EAST, HN))):
    m.rect(2, C0, low, high, -1, CEIL, uv=0.4, light=(150, 112), solid=True)
# the entrance wall with the glass, and beside it the window bay
m.wall(0, EAST, (HS, BAY_N[0]), C0, -1, GREEN, [(GLAZED[0], GLAZED[1], 0.0, GLAZED[2])], uv=0.55, base=F)
# people in the street see the part above the glass from behind, through the top of the building's window
m.wall(0, EAST + 0.02, (HS, BAY_N[0]), C0, 1, GREEN, uv=0.55, base=GLAZED[2])
m.wall(0, EAST + 0.02, BAY_N, C0, 1, GREEN, uv=0.55, base=BAY_C)
for y, f in ((GLAZED[0], 1), (GLAZED[1], -1)):
    m.face([(EAST, y, F), (EAST_OUT, y, F), (EAST_OUT, y, GLAZED[2]), (EAST, y, GLAZED[2])], (0, f, 0), PAINT, swatch('white'), (170, 120), True)
m.face([(EAST, GLAZED[0], GLAZED[2]), (EAST_OUT, GLAZED[0], GLAZED[2]), (EAST_OUT, GLAZED[1], GLAZED[2]), (EAST, GLAZED[1], GLAZED[2])],
       (0, 0, -1), PAINT, swatch('white'), (150, 110), True)
m.rect(2, F, (EAST, GLAZED[0]), (EAST_OUT, GLAZED[1]), 1, PARQUET, uv=0.45, solid=True)
(ya, yb), (a, b) = BAY_N, GROUND_WINDOWS[0]
wall(m, 0, BAY, (ya, yb), F, BAY_C, -1, [(a, b, SILL, HEAD)])
for y, f in ((a, 1), (b, -1)):
    m.face([(BAY, y, SILL), (BAY_OUT, y, SILL), (BAY_OUT, y, HEAD), (BAY, y, HEAD)], (0, f, 0), PAINT, swatch('white'), (170, 120), True)
for z, f in ((SILL, 1), (HEAD, -1)):
    m.face([(BAY, a, z), (BAY_OUT, a, z), (BAY_OUT, b, z), (BAY, b, z)], (0, 0, f), PAINT, swatch('white'), (170, 120), True)
box(m, (BAY - 0.07, a - 0.05, SILL - 0.05), (BAY, b + 0.05, SILL), 'brown', solid=False)
wall(m, 1, ya, (EAST, BAY), F, BAY_C, 1)
wall(m, 1, yb, (EAST, BAY), F, BAY_C, -1)
# The face above the bay, from its ceiling to the ceiling of the hall.
m.wall(0, EAST, (ya, yb), C0, -1, GREEN, uv=0.55, base=BAY_C)
box(m, (EAST - 0.07, ya, BAY_C - 0.01), (EAST, yb, BAY_C + 0.14), 'brown', solid=False)     # a beam at the front of the bay
# the side walls and the west wall
wall(m, 1, HS, (HALL_W, EAST), F, C0, 1)
wall(m, 1, HN, (HALL_W, EAST), F, C0, -1)
wall(m, 0, HALL_W, (HS, STAIR[0]), F, C0, 1)
m.wall(0, HALL_W, (STAIR[0] - 0.06, HN), F2, 1, WOOD, uv=0.6, base=F)     # under the landing
# the threshold under the two leaves of the street door
m.rect(0, EAST_OUT, (GLAZED[0], -0.03), (GLAZED[1], F), 1, PAINT, light=(150, 105), solid=True)
m.faces[PAINT][-1] = (*m.faces[PAINT][-1][:2], swatch('steel'), (170, 120))
# a runner of plaid inside the door, with a brass edge
m.rect(2, F + 0.008, (14.4, -1.2), (18.5, 0.45), 1, CARPET, uv=0.62)
for y in (-1.24, 0.45):
    box(m, (14.4, y, F), (18.5, y + 0.04, F + 0.012), 'darkbrass', solid=False)


def shut_door(m, axis, at, facing, left):
    """A closed door with four panels and a knob, in its frame on the wall across `axis` at `at`. left: where it begins along the wall."""
    right = left + 0.95

    def part(a, b, z0, z1, near, far, colour):
        low, high = [0.0, 0.0, F_ + z0], [0.0, 0.0, F_ + z1]
        low[axis], high[axis] = sorted((at + facing * near, at + facing * far))
        low[1 - axis], high[1 - axis] = a, b
        box(m, low, high, colour, solid=near == 0.0)

    F_ = F if axis == 1 else F2
    part(left - 0.08, left, 0.0, 2.18, 0.0, 0.04, 'shadow')
    part(right, right + 0.08, 0.0, 2.18, 0.0, 0.04, 'shadow')
    part(left, right, 2.10, 2.18, 0.0, 0.04, 'shadow')
    m.rect(axis, at + facing * 0.02, (left, F_), (right, F_ + 2.10), facing, WOOD, uv=0.9, light=(150, 105), solid=True)
    for z0, z1 in ((0.2, 0.95), (1.1, 1.95)):
        for a, b in ((left + 0.12, left + 0.42), (left + 0.53, left + 0.83)):
            for u0, u1, w0, w1 in ((a, b, z0, z0 + 0.03), (a, b, z1 - 0.03, z1), (a, a + 0.03, z0, z1), (b - 0.03, b, z0, z1)):
                part(u0, u1, w0, w1, 0.02, 0.035, 'brown')
    part(right - 0.16, right - 0.10, 1.0, 1.06, 0.02, 0.09, 'brass')


# The closed door of the members' lockers, on the north wall.
LOCK = (16.0, 16.95)
shut_door(m, 1, HN, -1, LOCK[0])

# the stair: steps to look at, a slope to walk on
for i in range(STEPS):
    x1 = FOOT - i * TREAD
    x0, z = x1 - TREAD, F + (i + 1) * RISE
    m.rect(2, z, (x0, STAIR[0]), (x1, STAIR[1]), 1, CARPET, uv=0.9)
    m.rect(0, x1, (STAIR[0], z - RISE), (STAIR[1], z), 1, WOOD, uv=1.0, light=(150, 105))
    box(m, (x1 - 0.035, STAIR[0] + 0.01, z - 0.02), (x1 + 0.012, STAIR[1] - 0.01, z + 0.004), 'brass', solid=False)
m.collide(np.array([(FOOT + 0.02, STAIR[0], F), (FOOT + 0.02, STAIR[1], F), (HALL_W, STAIR[1], F2), (HALL_W, STAIR[0], F2)]))
step_z = lambda x: F + (FOOT - x) / (FOOT - HALL_W) * (F2 - F)
# the closed side of the stair, with a hand rail
for face, y in ((-1, STAIR[0] - 0.06), (1, STAIR[0])):
    m.face([(HALL_W, y, F), (FOOT, y, F), (FOOT, y, F + 0.28), (HALL_W, y, F2 + 0.28)], (0, face, 0), WOOD,
           lambda pts: np.stack([pts[:, 0] * 0.6, -pts[:, 2] * 0.6], 1), (160, 112), True)
m.face([(HALL_W, STAIR[0] - 0.06, F2 + 0.28), (FOOT, STAIR[0] - 0.06, F + 0.28), (FOOT, STAIR[0], F + 0.28), (HALL_W, STAIR[0], F2 + 0.28)],
       (0, 0, 1), PAINT, swatch('brown'))
m.face([(FOOT, STAIR[0] - 0.06, F), (FOOT, STAIR[0], F), (FOOT, STAIR[0], F + 0.28), (FOOT, STAIR[0] - 0.06, F + 0.28)], (1, 0, 0), PAINT, swatch('brown'))
rail = [(HALL_W, F2 + 0.95), (FOOT, F + 0.95)]
for y in (STAIR[0] - 0.055, STAIR[0] - 0.005):
    m.face([(HALL_W, y, F2 + 0.90), (FOOT, y, F + 0.90), (FOOT, y, F + 0.96), (HALL_W, y, F2 + 0.96)], (0, -1 if y < STAIR[0] - 0.03 else 1, 0),
           PAINT, swatch('brass'))
m.face([(HALL_W, STAIR[0] - 0.055, F2 + 0.96), (FOOT, STAIR[0] - 0.055, F + 0.96), (FOOT, STAIR[0] - 0.005, F + 0.96), (HALL_W, STAIR[0] - 0.005, F2 + 0.96)],
       (0, 0, 1), PAINT, swatch('brass'))
for x in np.arange(FOOT - 0.06, HALL_W + 0.3, -0.54):
    box(m, (x - 0.015, STAIR[0] - 0.045, step_z(x) + 0.2), (x + 0.015, STAIR[0] - 0.015, step_z(x) + 0.92), 'darkbrass', solid=False)
box(m, (FOOT - 0.04, STAIR[0] - 0.09, F), (FOOT + 0.06, STAIR[0] + 0.01, F + 1.08), 'brown')
m.collide(np.array([(HALL_W, STAIR[0] - 0.03, F2), (FOOT, STAIR[0] - 0.03, F), (FOOT, STAIR[0] - 0.03, F + 1.0), (HALL_W, STAIR[0] - 0.03, F2 + 1.0)]), both=True)
m.face([(HALL_W, STAIR[0] - 0.055, F2 + 0.90), (FOOT, STAIR[0] - 0.055, F + 0.90), (FOOT, STAIR[0] - 0.005, F + 0.90),
        (HALL_W, STAIR[0] - 0.005, F2 + 0.90)], (0, 0, -1), PAINT, swatch('darkbrass'))
# the stairwell above the ceiling of the hall, and the passage into the lounge
m.wall(1, STAIR[0] - 0.06, (HALL_W, WELL_E), WELL_C, 1, GREEN, uv=0.55, base=C0)
m.wall(1, HN, (HALL_W, WELL_E), WELL_C, -1, GREEN, uv=0.55, base=C0)
m.wall(0, WELL_E, (STAIR[0] - 0.06, HN), WELL_C, -1, GREEN, uv=0.55, base=C0)
m.rect(2, WELL_C, (HALL_W, STAIR[0] - 0.06), (WELL_E, HN), -1, CEIL, uv=0.4, light=(150, 112), solid=True)
PASS = (STAIR[0] + 0.02, HN - 0.05, F2, 6.45)
m.wall(0, HALL_W, (STAIR[0] - 0.06, HN), WELL_C, 1, GREEN, [PASS], uv=0.55, base=C0)
for y, f in ((PASS[0], 1), (PASS[1], -1)):
    wall(m, 1, y, (UP_E, HALL_W), F2, PASS[3], f)
m.face([(UP_E, PASS[0], PASS[3]), (HALL_W, PASS[0], PASS[3]), (HALL_W, PASS[1], PASS[3]), (UP_E, PASS[1], PASS[3])], (0, 0, -1), PAINT, swatch('brown'),
       (150, 110), True)
m.rect(2, F2, (UP_E, PASS[0]), (HALL_W, PASS[1]), 1, PARQUET, uv=0.45, solid=True)
m.make('ar_golf_hall')

# ---------------------------------------------------------------------------------------------------- the lounge
u = flat.Model(p)
u.rect(2, F2, (WEST, S), (UP_E, N), 1, CARPET, uv=0.62, solid=True)
u.rect(2, C2, (WEST, S), (UP_E, N), -1, CEIL, uv=0.4, light=(145, 108), solid=True)
west_holes = [(a, b, UP_SILL, UP_HEAD) for a, b in UP_WINDOWS] + [(*TERRACE_DOOR, F2, F2 + 2.39)]
wall(u, 0, WEST, (S, N), F2, C2, 1, west_holes)
def reveal_y(y, f, z0, z1):
    u.face([(WEST_OUT, y, z0), (WEST, y, z0), (WEST, y, z1), (WEST_OUT, y, z1)], (0, f, 0), PAINT, swatch('white'), (170, 120), True)


DOOR_TOP = F2 + 2.39
for a, b in UP_WINDOWS:
    # the sill, in two pieces where the terrace door goes through it
    for ya, yb in [(x, y) for x, y in ((a, min(b, TERRACE_DOOR[0])), (max(a, TERRACE_DOOR[1]), b)) if y - x > 0.05]:
        u.face([(WEST_OUT, ya, UP_SILL), (WEST, ya, UP_SILL), (WEST, yb, UP_SILL), (WEST_OUT, yb, UP_SILL)], (0, 0, 1), PAINT, swatch('white'),
               (170, 120), True)
        box(u, (WEST, ya, UP_SILL - 0.05), (WEST + 0.07, yb, UP_SILL), 'brown', solid=False)
    u.face([(WEST_OUT, a, UP_HEAD), (WEST, a, UP_HEAD), (WEST, b, UP_HEAD), (WEST_OUT, b, UP_HEAD)], (0, 0, -1), PAINT, swatch('white'),
           (170, 120), True)
    # the sides, which above the door are those of the whole window
    for y, f in ((a, 1), (b, -1)):
        reveal_y(y, f, DOOR_TOP if TERRACE_DOOR[0] < y < TERRACE_DOOR[1] else UP_SILL, UP_HEAD)
    for y, f in ((TERRACE_DOOR[0], -1), (TERRACE_DOOR[1], 1)):
        if a < y < b:
            reveal_y(y, f, UP_SILL, DOOR_TOP)
jambs(u, WEST_OUT, WEST, *TERRACE_DOOR, F2, F2 + 2.39)
wall(u, 1, S, (WEST, UP_E), F2, C2, 1)
wall(u, 1, N, (WEST, UP_E), F2, C2, -1)
wall(u, 0, UP_E, (S, N), F2, C2, -1, [PASS])
# beams of dark wood under the ceiling
for y in (-6.4, -3.2, 0.0, 3.2, 6.4):
    box(u, (WEST, y - 0.09, C2 - 0.14), (UP_E, y + 0.09, C2), 'brown', solid=False)
# Behind the east wall the house goes on: the committee has its room there.
COMMITTEE = -0.40
shut_door(u, 0, UP_E, -1, COMMITTEE)
u.make('ar_golf_lounge')


# ---------------------------------------------------------------------------------------------------- furniture of the game
def furniture(number, at, face, centre):
    """A model of the game whose front is its -y side. centre: the middle of its floor plan in the model. face: degrees in the building."""
    name, archive = assets.models()[number][:2]
    a = math.radians(face + 90)
    rows = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    parts_ = dff.read(assets.files().get(name + '.dff'))
    low = min(q.v[:, 2].min() for q in parts_)
    position = np.array(at, float) - np.array([centre[0], centre[1], low]) @ rows
    t = scene.Thing(name, archive, L(*position), rows @ B.rows, number=number)
    p.room.append(t)
    return t


ARMCHAIR, COUCH, DINING = 1705, 1764, 1825
armchair = lambda x, y, face, z=F2: furniture(ARMCHAIR, (x, y, z), face, (0.5, 0.0))
couch = lambda x, y, face, z=F2: furniture(COUCH, (x, y, z), face, (1.01, 0.0))

# Two old players by the middle window face each other, and two more chairs look out over the course.
armchair(-3.9, -5.25, 90)
armchair(-3.9, -2.45, 270)
armchair(-3.7, 2.4, 180)
armchair(-3.7, 4.0, 180)
armchair(-4.0, -8.3, 45)
armchair(-4.0, 8.2, 315)
couch(-0.8, 8.95, 270)
armchair(-2.5, 7.2, 0)
couch(2.8, 8.95, 270)
furniture(DINING, (1.2, 5.0, F2), 0, (0.0, 0.0))
furniture(DINING, (1.6, -4.3, F2), 90, (0.0, 0.0))
couch(18.4, HN - 0.5, 270, F)           # waiting, under a picture
# the waiting chairs in the north bay of the hall
armchair(20.45, 4.6, 90, F)
armchair(20.45, 7.7, 270, F)


def plant(number, x, y, z):
    name, archive = assets.models()[number][:2]
    low = min(q.v[:, 2].min() for q in dff.read(assets.files().get(name + '.dff')))
    return p.add(number, (x, y, z - low))


for at in ((-4.9, -9.0, F2), (-4.9, 9.0, F2), (3.9, -6.2, F2)):
    plant(2010, *at)

# ---------------------------------------------------------------------------------------------------- golf clubs
p.texture('csgolfclub01', like=('golfclub', 'csgolfclub01'))
p.texture('gb_mike01', like=('golfclub', 'gb_mike01'))
CLUB = dff.read(assets.files().get('golfclub.dff'))


def club_part(at, head_up, lean=(0.0, 0.0), turn=0.0):
    """The club of the game. head_up=False: it stands with its head on the floor at `at`. Else its grip is at `at`."""
    out = []
    for q in CLUB:
        q = q.keep(range(len(q.t)))
        v = q.v - (0.06, -0.01, 0)
        v = v + (0, 0, 0.21) if head_up else v * (1, -1, -1) + (0, 0, 0.79)
        c, s = math.cos(turn), math.sin(turn)
        v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        v[:, 0] += v[:, 2] * lean[0]
        v[:, 1] += v[:, 2] * lean[1]
        q.v = v + at
        q.extension = b''
        if q.normal is not None:
            n = q.normal if head_up else q.normal * (1, -1, -1)
            q.normal = n @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        n_points = len(q.v)
        q.day = np.tile(np.array([190, 190, 186, 255], np.uint8), (n_points, 1))
        q.night = np.tile(np.array([130, 126, 120, 255], np.uint8), (n_points, 1))
        out.append(q)
    return out


clubs = []
g = flat.Model(p)
# The pro shop fills the corner of the west wall and the south wall. On the west wall: clubs from end to end, standing and hung.
box(g, (HALL_W, HS + 0.45, F), (HALL_W + 0.34, 0.9, F + 0.10), 'brown')
box(g, (HALL_W, HS + 0.45, F + 0.88), (HALL_W + 0.04, 0.9, F + 0.96), 'brown')
box(g, (HALL_W + 0.15, HS + 0.45, F + 0.88), (HALL_W + 0.19, 0.9, F + 0.94), 'brass', solid=False)
box(g, (HALL_W, HS + 0.45, F + 2.18), (HALL_W + 0.06, 0.9, F + 2.26), 'brown', solid=False)
for y in (HS + 0.45, 0.85):
    box(g, (HALL_W, y, F + 0.1), (HALL_W + 0.22, y + 0.05, F + 1.0), 'brown')
    box(g, (HALL_W, y, F + 1.0), (HALL_W + 0.04, y + 0.05, F + 2.2), 'brown', solid=False)
for i in range(13):
    clubs += club_part((HALL_W + 0.22, HS + 0.62 + i * 0.285, F + 0.1), False, (-0.13, 0.0), 0.0)
for i in range(10):
    clubs += club_part((HALL_W + 0.09, HS + 0.68 + i * 0.366, F + 1.14), True)
g.collide(np.array([(HALL_W + 0.3, HS, F), (HALL_W + 0.3, 0.92, F), (HALL_W + 0.3, 0.92, F + 1.0), (HALL_W + 0.3, HS, F + 1.0)]), both=True)


def bag(x, y, z, colour, trim, seed):
    r = np.random.default_rng(seed)
    lathe(g, (x, y, z), [(0.0, 0.0), (0.13, 0.0), (0.135, 0.06)], 'black')
    lathe(g, (x, y, z), [(0.135, 0.06), (0.15, 0.55), (0.165, 0.84)], colour)
    lathe(g, (x, y, z), [(0.175, 0.84), (0.175, 0.90), (0.13, 0.90), (0.0, 0.84)], trim)
    lathe(g, (x, y, z), [(0.155, 0.28), (0.158, 0.34)], trim)
    box(g, (x + 0.10, y - 0.09, z + 0.12), (x + 0.20, y + 0.09, z + 0.48), colour, solid=False)
    g.collide(np.array([(x - 0.17, y - 0.17, z), (x + 0.17, y - 0.17, z), (x + 0.17, y - 0.17, z + 0.95), (x - 0.17, y - 0.17, z + 0.95)]), both=True)
    g.collide(np.array([(x - 0.17, y + 0.17, z), (x + 0.17, y + 0.17, z), (x + 0.17, y + 0.17, z + 0.95), (x - 0.17, y + 0.17, z + 0.95)]), both=True)
    g.collide(np.array([(x - 0.17, y - 0.17, z), (x - 0.17, y + 0.17, z), (x - 0.17, y + 0.17, z + 0.95), (x - 0.17, y - 0.17, z + 0.95)]), both=True)
    g.collide(np.array([(x + 0.17, y - 0.17, z), (x + 0.17, y + 0.17, z), (x + 0.17, y + 0.17, z + 0.95), (x + 0.17, y - 0.17, z + 0.95)]), both=True)
    out = []
    for dx, dy in ((-0.06, -0.05), (0.06, -0.04), (0.0, 0.06), (-0.05, 0.05)):
        out += club_part((x + dx, y + dy, z + 0.35), True, (dx * 1.3 + r.uniform(-0.04, 0.04), dy * 1.3), r.uniform(0, 6.2))
    return out


for i, (colour, trim) in enumerate((('red', 'black'), ('green', 'tan'), ('navy', 'white'))):
    clubs += bag(14.35 + i * 0.55, HS + 0.3, F, colour, trim, i)
clubs += bag(WEST + 0.35, 6.3, F2, 'tan', 'brown', 9)

# An indoor putting green with three holes, where somebody tries a club.
MAT = (8.6, 14.4, 0.05, 5.1)
box(g, (MAT[0], MAT[2], F), (MAT[1], MAT[3], F + 0.012), 'felt', solid=False)
for x0, x1, y0, y1 in ((MAT[0] - 0.1, MAT[1] + 0.1, MAT[2] - 0.1, MAT[2]), (MAT[0] - 0.1, MAT[1] + 0.1, MAT[3], MAT[3] + 0.1),
                       (MAT[0] - 0.1, MAT[0], MAT[2], MAT[3]), (MAT[1], MAT[1] + 0.1, MAT[2], MAT[3])):
    box(g, (x0, y0, F), (x1, y1, F + 0.035), 'brown', solid=False)
for cx, cy in ((MAT[0] + 0.55, 0.6), (MAT[0] + 1.3, 4.2), (MAT[1] - 1.5, 2.7)):
    lathe(g, (cx, cy, F), [(0.11, 0.014), (0.075, 0.016)], 'steel', 8)
    lathe(g, (cx, cy, F), [(0.075, 0.016), (0.0, 0.015)], 'black', 8)
    lathe(g, (cx, cy, F), [(0.008, 0.0), (0.008, 0.6)], 'white', 4)
    for dx, dy in ((0.1, 0.0), (0.0, 0.1)):
        g.collide(np.array([(cx - dx, cy - dy, F), (cx + dx, cy + dy, F), (cx + dx, cy + dy, F + 0.6), (cx - dx, cy - dy, F + 0.6)]), both=True)
    for side in (-1, 1):
        g.face([(cx, cy, F + 0.60), (cx, cy + 0.2, F + 0.53), (cx, cy, F + 0.46)], (side, 0, 0), PAINT, swatch('red'))
for bx, by in ((12.0, 0.6), (10.6, 0.48), (11.1, 3.6), (13.4, 4.4)):
    lathe(g, (bx, by, F), [(0.0, 0.012), (0.03, 0.03), (0.033, 0.045), (0.02, 0.07), (0.0, 0.078)], 'ivory', 6)

# Boxes of balls on a table in the shop, and caps of the club beside them.
label = Image.new('RGB', (256, 128), (228, 224, 208))
d = ImageDraw.Draw(label)
d.rectangle([0, 0, 255, 26], (30, 62, 44))
d.rectangle([0, 100, 255, 127], (30, 62, 44))
d.text((128, 48), 'YELLOW BELL', font=font(28), fill=(30, 62, 44), anchor='mm')
d.text((128, 80), '3 BALLS', font=font(22), fill=(122, 38, 34), anchor='mm')
BALLS = p.texture('gc_balls', label)


# shelves on the south wall: shoes, ball boxes, gloves and visors
SHELF = (8.0, 11.5)
BACK = ((1, -1), (2, -1))
for x in (SHELF[0], (SHELF[0] + SHELF[1]) / 2 - 0.025, SHELF[1] - 0.05):
    box(g, (x, HS, F), (x + 0.05, HS + 0.36, F + 2.1), 'brown')
for z in (0.40, 0.95, 1.45, 1.95):
    box(g, (SHELF[0], HS, F + z), (SHELF[1], HS + 0.36, F + z + 0.035), 'brown', solid=False)
g.collide(np.array([(SHELF[0], HS + 0.38, F), (SHELF[1], HS + 0.38, F), (SHELF[1], HS + 0.38, F + 2.0), (SHELF[0], HS + 0.38, F + 2.0)]), both=True)


def shoe(x, z, colour):
    """A golf shoe seen from its side, with the heel at x and the toe towards +x."""
    back, front = HS + 0.14, HS + 0.25
    outline = [(0.0, 0.025), (0.005, 0.11), (0.075, 0.115), (0.11, 0.08), (0.19, 0.065), (0.25, 0.05), (0.26, 0.025)]
    g.face([(x + a, front, z + h) for a, h in outline], (0, 1, 0), PAINT, swatch(colour), (188, 130))
    for (a0, h0), (a1, h1) in zip(outline, outline[1:]):
        g.face([(x + a0, back, z + h0), (x + a0, front, z + h0), (x + a1, front, z + h1), (x + a1, back, z + h1)], (h0 - h1, 0, a1 - a0), PAINT,
               swatch(colour), (170, 118))
    box(g, (x - 0.004, back, z), (x + 0.266, front + 0.006, z + 0.025), 'shadow', solid=False, skip=BACK)
    g.face([(x + 0.085, front + 0.002, z + 0.05), (x + 0.14, front + 0.002, z + 0.04), (x + 0.13, front + 0.002, z + 0.07)], (0, 1, 0), PAINT,
           swatch('red' if colour == 'white' else 'ivory'), (188, 130))


for i, colour in enumerate(('white', 'tan', 'black', 'white', 'brown', 'tan')):
    for dx in (0.0, 0.29):
        shoe(SHELF[0] + 0.07 + i * 0.57 + dx * 0.96, F + 0.435, colour)
for i in range(11):
    for k in range((3, 2, 3, 1)[i % 4]):
        x, z = SHELF[0] + 0.12 + i * 0.3, F + 0.985 + k * 0.072
        box(g, (x, HS + 0.12, z), (x + 0.2, HS + 0.28, z + 0.07), 'ivory', solid=False, skip=BACK + ((1, 1),))
        flatface(g, 1, HS + 0.281, (x, z), (x + 0.2, z + 0.07), 1, BALLS)
for i in range(6):
    x, z, colour = SHELF[0] + 0.22 + i * 0.27, F + 1.485, ('white', 'white', 'tan', 'white', 'black', 'white')[i]
    box(g, (x - 0.03, HS + 0.02, z), (x + 0.11, HS + 0.035, z + 0.32), 'green', solid=False, skip=BACK)
    box(g, (x, HS + 0.035, z + 0.04), (x + 0.085, HS + 0.055, z + 0.17), colour, solid=False, skip=BACK)
    for k in range(4):
        box(g, (x + k * 0.022, HS + 0.035, z + 0.17), (x + k * 0.022 + 0.018, HS + 0.05, z + (0.25, 0.27, 0.265, 0.235)[k]), colour, solid=False, skip=BACK)
    box(g, (x - 0.022, HS + 0.035, z + 0.09), (x, HS + 0.05, z + 0.17), colour, solid=False, skip=BACK)
for i, colour in enumerate(('green', 'white', 'red', 'navy', 'green')):
    at = (SHELF[0] + 2.0 + i * 0.29, HS + 0.16, F + 1.485)
    lathe(g, at, [(0.095, 0.0), (0.095, 0.055), (0.08, 0.055), (0.08, 0.0)], colour, 8)
    box(g, (at[0] - 0.065, at[1] + 0.085, at[2]), (at[0] + 0.065, at[1] + 0.18, at[2] + 0.012), colour, solid=False)


def counter(x0, x1, y0, y1, high):
    """A counter of the dark wood of the bar, with a brass edge. Its front is towards +y."""
    box(g, (x0, y0, F), (x1, y1, F + high), 'brown')
    g.rect(1, y1 + 0.002, (x0 + 0.06, F + 0.12), (x1 - 0.06, F + high - 0.08), 1, PANEL, uv=1.1)
    box(g, (x0 - 0.06, y0 - 0.04, F + high), (x1 + 0.06, y1 + 0.07, F + high + 0.05), 'shadow')
    box(g, (x0 - 0.065, y1 + 0.07, F + high + 0.006), (x1 + 0.065, y1 + 0.085, F + high + 0.044), 'brass', solid=False)
    box(g, (x0, y1 + 0.04, F + 0.17), (x1, y1 + 0.07, F + 0.2), 'brass', solid=False)


# the counter of the shop, with a till and a basket of tees
counter(12.1, 13.9, HS + 0.95, HS + 1.45, 0.9)
# Its keys and its display look at the clerk, behind the counter. The customer sees the price in a small window.
box(g, (13.3, HS + 1.02, F + 0.95), (13.7, HS + 1.36, F + 1.03), 'shadow', solid=False)
box(g, (13.33, HS + 1.14, F + 1.03), (13.67, HS + 1.34, F + 1.17), 'cream', solid=False)
g.face([(13.33, HS + 1.02, F + 1.031), (13.67, HS + 1.02, F + 1.031), (13.67, HS + 1.14, F + 1.11), (13.33, HS + 1.14, F + 1.11)], (0, -1, 1),
       PAINT, swatch('black'))
for k in range(5):
    box(g, (13.36 + 0.06 * k, HS + 1.055, F + 1.05), (13.40 + 0.06 * k, HS + 1.085, F + 1.077), 'ivory', solid=False)
box(g, (13.40, HS + 1.20, F + 1.17), (13.60, HS + 1.28, F + 1.27), 'cream', solid=False)
box(g, (13.42, HS + 1.281, F + 1.19), (13.58, HS + 1.284, F + 1.25), 'black', solid=False)
for k in range(2):
    box(g, (13.47 + 0.05 * k, HS + 1.285, F + 1.205), (13.50 + 0.05 * k, HS + 1.286, F + 1.235), 'gold', solid=False)
lathe(g, (12.45, HS + 1.2, F + 0.95), [(0.0, 0.0), (0.09, 0.0), (0.12, 0.09), (0.0, 0.07)], 'tan', 10)

shop = sign('gc_shop', (512, 512), [('PRO SHOP', 62, 60, 'georgiab'), ('Green fee, weekdays   $95', 140, 34, 'georgia'),
                                    ('Green fee, weekends   $140', 190, 34, 'georgia'), ('Electric cart   $30', 240, 34, 'georgia'),
                                    ('3 balls   $9', 290, 34, 'georgia'), ('Glove   $14     Visor   $12', 340, 34, 'georgia'),
                                    ('Shoes   $85', 390, 34, 'georgia'), ('Guests play with a member.', 456, 30, 'georgiai')],
            (226, 218, 196), (32, 46, 34), (32, 46, 34))
box(g, (12.45, HS, F + 1.35), (13.55, HS + 0.03, F + 2.45), 'brown', solid=False)
flatface(g, 1, HS + 0.033, (12.5, F + 1.4), (13.5, F + 2.4), 1, shop)

# The reception, right beside the entrance: the same wood as the bar, a bell, the book of tee times and the keys behind.
DESK = (16.3, 18.6, -2.3, -1.75)
counter(*DESK, 1.04)
TOP = F + 1.09
lathe(g, (18.25, -1.9, TOP), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.015), (0.07, 0.02), (0.06, 0.06), (0.03, 0.09), (0.008, 0.095), (0.008, 0.125),
                             (0.0, 0.125)], 'brass', 10)
box(g, (16.55, -2.2, TOP), (16.8, -1.98, TOP + 0.06), 'black', solid=False)
box(g, (16.52, -2.14, TOP + 0.06), (16.83, -2.05, TOP + 0.1), 'black', solid=False)
book = Image.new('RGB', (512, 320), (236, 230, 212))
d = ImageDraw.Draw(book)
d.line([256, 0, 256, 320], fill=(120, 100, 70), width=6)
for side, day in ((0, 'SATURDAY'), (256, 'SUNDAY')):
    d.text((side + 128, 24), day, font=font(24), fill=(32, 46, 34), anchor='mm')
    for i, who in enumerate(('Harcourt', 'Belmont', '', 'Fenwick', 'Vance', 'Kessler', '', 'Okada')):
        y = 58 + 33 * i
        d.line([side + 10, y + 16, side + 246, y + 16], fill=(150, 160, 190), width=2)
        d.text((side + 18, y), '%d:%02d' % (7 + i // 2, 30 * (i % 2)), font=font(20, 'georgia'), fill=(122, 38, 34), anchor='lm')
        d.text((side + 100, y), who if side == 0 else ('Mercer', 'Thorne', 'Garland', '', 'Lockhart', '', 'Sterling', 'Aldridge')[i],
               font=font(24, 'segoepr'), fill=(30, 36, 90), anchor='lm')
BOOK = p.texture('gc_book', book.resize((512, 256), Image.LANCZOS))
box(g, (17.14, -2.29, TOP), (17.86, -1.81, TOP + 0.025), 'green', solid=False)
g.face([(17.16, -1.83, TOP + 0.027), (17.84, -1.83, TOP + 0.027), (17.84, -2.27, TOP + 0.027), (17.16, -2.27, TOP + 0.027)], (0, 0, 1), BOOK,
       lambda pts: np.stack([(17.84 - pts[:, 0]) / 0.68, (pts[:, 1] + 2.27) / 0.44], 1), (210, 165))
box(g, (16.7, HS, F + 1.35), (18.3, HS + 0.03, F + 2.1), 'brown', solid=False)
box(g, (16.66, HS, F + 2.1), (18.34, HS + 0.05, F + 2.14), 'brass', solid=False)
for row, z in enumerate((1.95, 1.6)):
    for i in range(6):
        x = 16.86 + i * 0.26
        box(g, (x - 0.012, HS + 0.03, F + z), (x + 0.012, HS + 0.07, F + z + 0.024), 'brass', solid=False)
        if (row * 6 + i) % 4 != 2:
            box(g, (x - 0.008, HS + 0.055, F + z - 0.09), (x + 0.008, HS + 0.065, F + z), 'silver', solid=False)
            box(g, (x - 0.035, HS + 0.045, F + z - 0.19), (x + 0.035, HS + 0.06, F + z - 0.09), 'cream', solid=False)

# ---------------------------------------------------------------------------------------------------- champions
# Framed photographs on the side of the stair: golfers of the game, with names that we made up.
CHAMPIONS = (('wmygol1', 'ALDRIDGE', 1961), ('swfori', 'OKADA', 1968), ('wmori', 'HARCOURT', 1974), ('wmygol2', 'DELACROIX', 1983),
             ('omori', 'PEMBERTON', 1990))


def portrait(model):
    body = dff.read(assets.files().get(model + '.dff'))
    for q in body:
        q.normal = None
        q.day = np.tile(np.array([225, 225, 225, 255], np.uint8), (len(q.v), 1))
    top = max(q.v[:, 2].max() for q in body)
    import col
    t = scene.Thing(model, model, (0, 0, 0), None, body, col.Collision(model))
    a = np.array(scene.picture([t], (1.5, 0.25, top - 0.25), (0, 0, top - 0.24), (160, 164), 18, culling=False)).astype(float)
    a[(np.abs(a - (150, 185, 215)) < 3).all(2)] = (72, 96, 80)
    grey = a @ (0.3, 0.55, 0.15)
    return Image.fromarray((a * 0.45 + grey[..., None] * (0.62, 0.54, 0.42)).clip(0, 255).astype(np.uint8))


atlas = Image.new('RGB', (800, 224), (214, 176, 80))
d = ImageDraw.Draw(atlas)
for i, (model, name, year) in enumerate(CHAMPIONS):
    atlas.paste(portrait(model), (160 * i, 0))
    size = next(n for n in range(23, 10, -1) if d.textlength(name, font=font(n)) <= 136)     # room on both sides of the plate
    d.text((160 * i + 80, 180), name, font=font(size), fill=(40, 28, 14), anchor='mm')
    d.text((160 * i + 80, 208), str(year), font=font(22), fill=(40, 28, 14), anchor='mm')
CHAMP = p.texture('gc_champ', atlas.resize((1024, 256), Image.LANCZOS))
FACE_Y = STAIR[0] - 0.06
for i in range(len(CHAMPIONS)):
    x, z = 7.85 + i * 0.82, F + 0.72
    box(g, (x - 0.05, FACE_Y - 0.03, z - 0.05), (x + 0.65, FACE_Y, z + 0.89), 'brown', solid=False)
    g.face([(x, FACE_Y - 0.032, z), (x + 0.6, FACE_Y - 0.032, z), (x + 0.6, FACE_Y - 0.032, z + 0.84), (x, FACE_Y - 0.032, z + 0.84)], (0, -1, 0), CHAMP,
           lambda pts, i=i, x=x, z=z: np.stack([(i + (pts[:, 0] - x) / 0.6) / 5, (z + 0.84 - pts[:, 2]) / 0.84], 1), (200, 150))
HEAD_SIGN = sign('gc_champs', (512, 64), [('CLUB CHAMPIONS', 32, 44, 'georgiab')], (190, 152, 72), (30, 24, 14), (90, 68, 30))
flatface(g, 1, FACE_Y - 0.004, (8.25, F + 1.76), (10.25, F + 2.01), -1, HEAD_SIGN)

# ---------------------------------------------------------------------------------------------------- trophies
CASE = (1.55, 5.65)
MID = sum(CASE) / 2
box(g, (HALL_W, CASE[0], F), (HALL_W + 0.55, CASE[1], F + 0.72), 'brown')
for y in np.linspace(CASE[0] + 0.08, CASE[1] - 0.63, 6):
    box(g, (HALL_W + 0.55, y, F + 0.14), (HALL_W + 0.562, y + 0.55, F + 0.6), 'shadow', solid=False)
    box(g, (HALL_W + 0.562, y + 0.24, F + 0.45), (HALL_W + 0.59, y + 0.31, F + 0.49), 'brass', solid=False)
g.rect(0, HALL_W + 0.02, (CASE[0], F + 0.72), (CASE[1], F + 2.2), 1, PAINT)
g.faces[PAINT][-1] = (g.faces[PAINT][-1][0], g.faces[PAINT][-1][1], swatch('red'), (150, 130))
for y in (CASE[0], CASE[1] - 0.05, MID - 0.72, MID + 0.67):
    box(g, (HALL_W + 0.50, y, F + 0.72), (HALL_W + 0.55, y + 0.05, F + 2.2), 'darkbrass')
box(g, (HALL_W, CASE[0], F + 2.2), (HALL_W + 0.55, CASE[1], F + 2.32), 'brown')
box(g, (HALL_W + 0.02, CASE[0], F + 1.42), (HALL_W + 0.48, CASE[1], F + 1.445), 'silver', solid=False)


def cup(x, y, z, high, colour):
    h = high
    lathe(g, (x, y, z), [(0.32 * h, 0.0), (0.30 * h, 0.14 * h), (0.0, 0.14 * h)], 'black', 6)
    lathe(g, (x, y, z), [(0.20 * h, 0.14 * h), (0.05 * h, 0.24 * h), (0.05 * h, 0.42 * h), (0.20 * h, 0.55 * h), (0.27 * h, 0.95 * h),
                         (0.29 * h, h), (0.0, 0.93 * h)], colour, 6, (215, 165))
    for side in (-1, 1):
        arm = sorted((y + side * 0.16 * h, y + side * 0.36 * h + side * 0.008))  # from inside the cup to the upright
        box(g, (x - 0.008, arm[0], z + 0.62 * h), (x + 0.008, arm[1], z + 0.66 * h), colour, solid=False)
        box(g, (x - 0.008, y + side * 0.36 * h - 0.008, z + 0.66 * h), (x + 0.008, y + side * 0.36 * h + 0.008, z + 0.88 * h), colour, solid=False)


for i, (y, high) in enumerate(((-1.65, 0.34), (-1.1, 0.26), (-0.33, 0.48), (0.33, 0.3), (1.08, 0.38), (1.65, 0.24))):
    cup(HALL_W + 0.27, MID + y, F + 0.72, high, 'gold' if i % 3 else 'silver')
for i, (y, high) in enumerate(((-1.5, 0.25), (-0.95, 0.32), (0.0, 0.24), (0.95, 0.27), (1.5, 0.34))):
    cup(HALL_W + 0.27, MID + y, F + 1.445, high, 'silver' if i % 2 else 'gold')
# the glass of the case
for a, b in ((CASE[0] + 0.05, MID - 0.72), (MID - 0.67, MID + 0.67), (MID + 0.72, CASE[1] - 0.05)):
    g.rect(0, HALL_W + 0.53, (a, F + 0.72), (b, F + 2.2), 1, flat.GLASS, solid=True)

# ---------------------------------------------------------------------------------------------------- signs and papers
NAME = sign('gc_name', (1024, 128), [('YELLOW BELL GOLF CLUB  ·  1958', 64, 60, 'georgiab')], (32, 46, 34), (214, 176, 80), (214, 176, 80))
flatface(g, 0, HALL_W + 0.035, (MID - 1.9, F + 2.5), (MID + 1.9, F + 3.0), 1, NAME)
LOCKERS = sign('gc_lockers', (512, 128), [('MEMBERS\u2019 LOCKERS', 64, 54, 'georgiab')], (190, 152, 72), (30, 24, 14), (90, 68, 30))
flatface(g, 1, HN - 0.037, (LOCK[0] + 0.2, F + 1.55), (LOCK[1] - 0.2, F + 1.69), -1, LOCKERS)
ROOM = sign('gc_committee', (512, 128), [('COMMITTEE ROOM', 64, 54, 'georgiab')], (190, 152, 72), (30, 24, 14), (90, 68, 30))
flatface(g, 0, UP_E - 0.037, (COMMITTEE + 0.2, F2 + 1.55), (COMMITTEE + 0.75, F2 + 1.69), -1, ROOM)
STAIRS = sign('gc_up', (512, 128), [('LOUNGE & BAR UPSTAIRS', 64, 54, 'georgiab')], (32, 46, 34), (228, 224, 212), (214, 176, 80))
flatface(g, 1, HN - 0.004, (14.1, F + 1.6), (15.6, F + 1.92), -1, STAIRS)

board = Image.new('RGB', (1024, 512), (44, 30, 20))
d = ImageDraw.Draw(board)
d.rectangle([10, 10, 1013, 501], outline=(214, 176, 80), width=6)
d.text((512, 50), 'MEMBERS AND THEIR HANDICAPS  \u00b7  1992', font=font(36), fill=(214, 176, 80), anchor='mm')
d.line([60, 84, 964, 84], fill=(214, 176, 80), width=3)
MEMBERS = [('R. Aldridge', 4), ('Dr. P. Bancroft', 11), ('Mrs. C. Belmont', 7), ('T. Carraway', 18), ('J. Delacroix', 9),
           ('H. Fenwick III', 24), ('Mrs. V. Garland', 13), ('Col. M. Harcourt', 2), ('L. Kessler', 16), ('B. Lockhart', 21),
           ('Judge A. Mercer', 14), ('Mrs. D. Okada', 5), ('S. Pemberton', 28), ('F. Rosenthal', 10), ('G. Sterling Jr.', 36),
           ('W. Thorne', 8), ('Mrs. E. Vance', 12), ('K. Whitcombe', 19)]
for i, (name, handicap) in enumerate(MEMBERS):
    x, y = 70 + 480 * (i // 9), 122 + 41 * (i % 9)
    d.text((x, y), name, font=font(30, 'georgia'), fill=(236, 228, 208), anchor='lm')
    d.text((x + 400, y), str(handicap), font=font(30), fill=(236, 228, 208), anchor='rm')
BOARD = p.texture('gc_board', board)
box(g, (UP_E - 0.04, -4.7, F2 + 1.15), (UP_E, -1.3, F2 + 2.85), 'brown', solid=False)
flatface(g, 0, UP_E - 0.042, (-4.6, F2 + 1.25), (-1.4, F2 + 2.75), -1, BOARD)

# the one joke: a note by hand on the bar
note = Image.new('RGB', (256, 256), (240, 230, 150))
d = ImageDraw.Draw(note)
for i, text in enumerate(('Mr. Carraway,', 'your tab is now', 'older than our', 'new greenkeeper.', '  - Sal')):
    d.text((20, 40 + 44 * i), text, font=font(30, 'segoepr'), fill=(30, 36, 90), anchor='lm')
NOTE = p.texture('gc_note', note)

# ---------------------------------------------------------------------------------------------------- the bar
BAR_Y, BAR = -7.75, (-2.4, 3.6)
box(g, (BAR[0], BAR_Y - 0.25, F2), (BAR[1], BAR_Y + 0.25, F2 + 1.06), 'brown')
g.rect(1, BAR_Y + 0.252, (BAR[0], F2 + 0.12), (BAR[1], F2 + 0.98), 1, PANEL, uv=1.1)
box(g, (BAR[0] - 0.08, BAR_Y - 0.33, F2 + 1.06), (BAR[1] + 0.08, BAR_Y + 0.36, F2 + 1.12), 'shadow')
box(g, (BAR[0], BAR_Y + 0.36, F2 + 0.18), (BAR[1], BAR_Y + 0.40, F2 + 0.22), 'brass', solid=False)
for x in np.arange(BAR[0] + 0.3, BAR[1], 1.2):
    box(g, (x, BAR_Y + 0.25, F2 + 0.18), (x + 0.04, BAR_Y + 0.38, F2 + 0.22), 'brass', solid=False)
# the back of the bar: a cupboard, a mirror-dark panel and three shelves of bottles
box(g, (BAR[0], S, F2), (BAR[1], S + 0.45, F2 + 0.9), 'brown')
box(g, (BAR[0], S, F2 + 1.0), (BAR[1], S + 0.03, F2 + 2.55), 'shadow', solid=False)
for z in (1.30, 1.75, 2.20):
    box(g, (BAR[0] + 0.1, S + 0.03, F2 + z), (BAR[1] - 0.1, S + 0.25, F2 + z + 0.035), 'brown', solid=False)
box(g, (BAR[0], S, F2 + 2.55), (BAR[1], S + 0.3, F2 + 2.65), 'brown', solid=False)


def bottle(x, z, high, colour):
    """A bottle on a shelf of the bar, with its label. Only the half that looks into the room."""
    y = S + 0.15
    profile = [(0.045, 0.0, colour), (0.047, 0.18 * high, 'ivory'), (0.047, 0.46 * high, colour), (0.016, 0.70 * high, colour),
               (0.018, 0.90 * high, 'gold' if colour != 'gold' else 'black'), (0.018, high, None)]
    for (r0, z0, paint), (r1, z1, _) in zip(profile, profile[1:]):
        for a, b in zip((0, 60, 120), (60, 120, 180)):
            a, b = math.radians(a), math.radians(b)
            mid = (a + b) / 2
            ring = [(x + r * math.cos(t), y + r * math.sin(t), z + h) for r, h, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]
            k = 0.72 + 0.28 * abs(math.cos(mid - 0.8))
            g.face(ring, (math.cos(mid) * (z1 - z0), math.sin(mid) * (z1 - z0), r0 - r1), PAINT, swatch(paint), (int(188 * k), int(130 * k)))


r = np.random.default_rng(4)
for z in (1.335, 1.785, 2.235):
    for x in np.arange(BAR[0] + 0.28, BAR[1] - 0.2, 0.33):
        high = r.uniform(0.24, 0.33)
        colour = ('green', 'tan', 'brown', 'red', 'silver', 'gold')[r.integers(6)]
        bottle(x + r.uniform(-0.03, 0.03), F2 + z, high, colour)
# things on the bar: a tap, glasses, the note, and the radio
# two beer pumps over a drip tray, each with a black handle and the badge of its beer
box(g, (-0.88, BAR_Y - 0.2, F2 + 1.12), (-0.42, BAR_Y - 0.02, F2 + 1.135), 'steel', solid=False)
for x, badge in ((-0.77, 'red'), (-0.53, 'green')):
    lathe(g, (x, BAR_Y - 0.11, F2 + 1.135), [(0.045, 0.0), (0.022, 0.05), (0.022, 0.24), (0.0, 0.25)], 'brass', 6)
    lathe(g, (x, BAR_Y - 0.11, F2 + 1.385), [(0.012, 0.0), (0.028, 0.14), (0.0, 0.16)], 'black', 6)
    box(g, (x - 0.035, BAR_Y - 0.085, F2 + 1.29), (x + 0.035, BAR_Y - 0.075, F2 + 1.37), badge, solid=False)
    box(g, (x - 0.008, BAR_Y - 0.11, F2 + 1.34), (x + 0.008, BAR_Y - 0.02, F2 + 1.355), 'brass', solid=False)
for x, y in ((-1.7, BAR_Y + 0.1), (0.7, BAR_Y + 0.15), (0.88, BAR_Y - 0.05), (2.1, BAR_Y + 0.12)):
    lathe(g, (x, y, F2 + 1.12), [(0.03, 0.0), (0.04, 0.12), (0.0, 0.1)], 'silver', 5)
g.face([(-0.18, BAR_Y - 0.02, F2 + 1.122), (0.06, BAR_Y + 0.02, F2 + 1.122), (0.02, BAR_Y + 0.26, F2 + 1.122), (-0.22, BAR_Y + 0.22, F2 + 1.122)], (0, 0, 1),
       NOTE,
       lambda pts: np.stack([(0.06 - pts[:, 0]) / 0.28, (pts[:, 1] - BAR_Y + 0.02) / 0.28], 1), (200, 160))
RADIO = (2.95, BAR_Y)
box(g, (RADIO[0] - 0.22, RADIO[1] - 0.09, F2 + 1.12), (RADIO[0] + 0.22, RADIO[1] + 0.09, F2 + 1.36), 'brown', solid=False)
box(g, (RADIO[0] - 0.19, RADIO[1] + 0.09, F2 + 1.15), (RADIO[0] + 0.01, RADIO[1] + 0.096, F2 + 1.33), 'cream', solid=False)
for z in np.arange(1.17, 1.32, 0.03):
    box(g, (RADIO[0] - 0.18, RADIO[1] + 0.096, F2 + z), (RADIO[0], RADIO[1] + 0.099, F2 + z + 0.01), 'shadow', solid=False)
for x in (0.06, 0.13):
    lathe(g, (RADIO[0] + x, RADIO[1] + 0.09, F2 + 1.19), [(0.028, 0.0), (0.028, 0.012), (0.0, 0.012)], 'silver', 8)
box(g, (RADIO[0] + 0.03, RADIO[1] + 0.09, F2 + 1.26), (RADIO[0] + 0.18, RADIO[1] + 0.097, F2 + 1.32), 'gold', solid=False)
# the snooker table of the club in the middle of the lounge
TX, TY = 0.5, 0.5
for dx in (-0.66, 0.56):
    for dy in (-1.35, 1.23):
        box(g, (TX + dx, TY + dy, F2), (TX + dx + 0.1, TY + dy + 0.12, F2 + 0.62), 'shadow', solid=False)
box(g, (TX - 0.78, TY - 1.45, F2 + 0.62), (TX + 0.78, TY + 1.45, F2 + 0.80), 'brown')
box(g, (TX - 0.68, TY - 1.35, F2 + 0.80), (TX + 0.68, TY + 1.35, F2 + 0.812), 'felt', solid=False)
for x0, x1, y0, y1 in ((-0.78, -0.68, -1.45, 1.45), (0.68, 0.78, -1.45, 1.45), (-0.68, 0.68, -1.45, -1.35), (-0.68, 0.68, 1.35, 1.45)):
    box(g, (TX + x0, TY + y0, F2 + 0.80), (TX + x1, TY + y1, F2 + 0.85), 'brown', solid=False)
for x in (-0.69, 0.59):
    for y in (-1.36, -0.05, 1.26):
        box(g, (TX + x, TY + y, F2 + 0.812), (TX + x + 0.1, TY + y + 0.1, F2 + 0.851), 'black', solid=False)
for dx, dy, colour in ((0.0, 0.62, 'red'), (-0.06, 0.73, 'red'), (0.06, 0.73, 'red'), (0.0, 0.84, 'red'), (0.0, 0.2, 'navy'),
                       (0.0, -0.75, 'white'), (0.18, -0.62, 'gold'), (-0.22, -0.55, 'black')):
    lathe(g, (TX + dx, TY + dy, F2 + 0.812), [(0.0, 0.0), (0.035, 0.035), (0.0, 0.07)], colour, 6)
g.face([(TX + 0.30, TY - 1.3, F2 + 0.858), (TX + 0.33, TY - 1.3, F2 + 0.858), (TX + 0.14, TY + 0.15, F2 + 0.84), (TX + 0.12, TY + 0.15, F2 + 0.84)],
       (0, 0, 1), PAINT, swatch('tan'))

# low tables by the chairs, with a glass or two
for x, y, z in ((-3.9, -3.85, F2), (-3.85, 3.2, F2), (-0.8, 7.6, F2), (2.8, 7.6, F2), (20.7, 6.15, F), (18.4, HN - 1.55, F)):
    lathe(g, (x, y, z), [(0.0, 0.0), (0.24, 0.0), (0.05, 0.04), (0.04, 0.47), (0.33, 0.47), (0.33, 0.52), (0.0, 0.52)], 'brown', 8)
    g.collide(np.array([(x - 0.28, y - 0.28, z + 0.52), (x + 0.28, y - 0.28, z + 0.52), (x + 0.28, y + 0.28, z + 0.52), (x - 0.28, y + 0.28, z + 0.52)]))
    for dx, dy in ((0.0, -0.28), (0.0, 0.28), (-0.28, 0.0), (0.28, 0.0)):
        g.collide(np.array([(x + dx - abs(dy), y + dy - abs(dx), z), (x + dx + abs(dy), y + dy + abs(dx), z),
                            (x + dx + abs(dy), y + dy + abs(dx), z + 0.52), (x + dx - abs(dy), y + dy - abs(dx), z + 0.52)]), both=True)
    lathe(g, (x + 0.12, y - 0.05, z + 0.52), [(0.03, 0.0), (0.04, 0.10), (0.0, 0.085)], 'silver', 5)
# the doormat
box(g, (18.5, -1.25, F), (19.6, 0.5, F + 0.012), 'green', solid=False)
g.make('ar_golf_things')
p.make([dff.merge(clubs)], (0, 0, 0), name='ar_golf_clubs')

# ---------------------------------------------------------------------------------------------------- sets
sets.stools(p, (0.1, BAR_Y + 0.36, F2), 90, count=4, spacing=1.0, colour=(40, 75, 55), seed=5)

COURSE = [((1352, 2752, 17), (1300, 2775, 10)), ((1300, 2850, 22), (1250, 2800, 9)), ((1385, 2830, 15), (1330, 2860, 9))]
photo = lambda i, old=False: pictures.photo(*COURSE[i], old=old)
sets.picture(p, (UP_E, 2.4, F2), 180, image=photo(1), name='gc_photo2', width=1.6, height=1.05, z=1.9, frame=(110, 80, 40), mount=0.07)
sets.picture(p, (1.3, N, F2), 270, image=photo(2), name='gc_photo3', width=1.4, height=0.95, z=2.0, frame=(110, 80, 40), mount=0.07)
sets.picture(p, (18.4, HN, F), 270, image=photo(1, True), name='gc_photo4', width=1.0, height=0.75, z=1.75, frame=(70, 50, 30), mount=0.06)

sets.ceiling_lamps(p, (13.7, 2.3, F), 0, C0, rows=2, columns=3, spacing=(3.9, 4.6), style='shade', colour=(255, 232, 185))
sets.ceiling_lamps(p, (-0.55, -1.6, F2), 0, C2 - 0.14, rows=3, columns=2, spacing=(4.8, 4.8), style='shade', colour=(255, 228, 175))

# ---------------------------------------------------------------------------------------------------- doors
FRONT_A = p.door('shop_narrow', (EAST + 0.06, FRONT_DOOR[0] - 0.03, F), 90)
FRONT_B = p.door('shop_narrow', (EAST + 0.06, FRONT_DOOR[1] + 0.03, F), 270)
BACK = p.door('shop', (WEST_OUT + 0.08, TERRACE_DOOR[0] - 0.03, F2), 90)

stairs.add(p, (FOOT, sum(STAIR) / 2, F), (HALL_W, sum(STAIR) / 2, F2), STAIR[1] - STAIR[0], STEPS)

# ---------------------------------------------------------------------------------------------------- the zone
p.remove_door('K_LVGOE', 1456.4, 2773.4)
p.remove_door('K_LVGOE', 1429.5, 2773.9)
a, b = L(WEST_OUT, S - 0.2, F - 0.3), L(BAY_OUT, N + 0.2, C2 + 0.2)
box_text = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (*a, *b)
p.ini = '''[Indoor.GolfClubLV]
Box=%s
Name=K_LVGOE
Sky=4
Windows=1
''' % box_text

music.add(p, 'radio', (RADIO[0], RADIO[1] + 0.1, F2 + 1.25), 'WCTR', hours=(10, 23), volume=0.3, reach=14)


def at(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(L(x, y, z))


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


G, U = F + 1.0, F2 + 1.0
# (model, point, look, animation, who)
CROWD = [(150, (17.45, -2.75, G), (0, 1), 'INT_SHOP, shop_loop', 'the receptionist, behind the desk'),
         (177, (1.4, -8.6, U), (0, 1), 'BAR, Barserve_loop', 'the barman, behind the bar'),
         (94, (-3.9, -5.05, U + 0.25), (0, 1), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'an old player in an armchair, who tells of a hole in one'),
         (235, (-3.9, -2.65, U + 0.25), (0, -1), 'INT_OFFICE, OFF_Sit_Bored_Loop', 'the other old player, who does not believe it'),
         (36, (12.5, 0.55, G), (-1, 0), 'GANGS, prtial_gngtlkA', 'tries a club on the putting mat')]
p.ini += '\n[Crowd.GolfClubLV]\nCenter=%s\nRadius=45\n' % at(8, 0, 1.1) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], at(*c[1]), heading(*c[2]), i + 1, c[3]) for i, c in enumerate(CROWD))

# Guests from the street: in at the front door, to the desk, the trophies, the shop table and the window chairs.
NODES = [(23.5, -0.4), (18.4, -0.4), (15.4, -0.4), (17.45, -0.9), (9.4, 3.4), (11.2, -1.3), (18.0, 3.0), (19.7, 6.1)]
LINKS = [(1, 2), (2, 3), (2, 4), (3, 5), (3, 6), (2, 7), (7, 8)]
SPOTS = [(4, (0, -1)), (5, (-1, 0)), (6, (0, -1)), (8, (1, 0))]
EXITS = [(24.6, -19.0), (24.6, 19.0)]
p.ini += '''
[Shop.GolfClubLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,50
Outside=1
%s
%s
Links=%s
%s
''' % (at(14, 0, 1.1), '\n'.join('Exit%d=%s' % (i + 1, at(x, y, 1.1)) for i, (x, y) in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(x, y, G if i else 1.1)) for i, (x, y) in enumerate(NODES)),
       ','.join('%d-%d' % q for q in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = L(23.3, -0.4, 0.6)
for a_, b_, z0, z1 in ((GLAZED[0], FRONT_DOOR[0], -0.36, GLAZED[2]), (FRONT_DOOR[1], GLAZED[1], -0.36, GLAZED[2]),
                       (*FRONT_DOOR, F, F + 2.07), (*FRONT_DOOR, F + 2.07, GLAZED[2])):
    p.opening((EAST - 0.03, a_, z0), (EAST_OUT, b_, z1), axis=0)
for a_, b_ in GROUND_WINDOWS:
    p.opening((BAY - 0.03, a_, SILL), (BAY_OUT, b_, HEAD), axis=0)
for a_, b_ in UP_WINDOWS:
    p.opening((WEST_OUT, a_, UP_SILL), (WEST + 0.03, b_, UP_HEAD), axis=0)
p.opening((WEST_OUT, TERRACE_DOOR[0], F2), (WEST + 0.03, TERRACE_DOOR[1], F2 + 2.39), axis=0)
g_ = lambda x, y, z=F: L(x, y, z + 0.55)
p.goals = {'inside the front door': g_(18.6, -0.4), 'at the desk': g_(17.4, -1.1), 'at the trophies': g_(9.0, 3.6), 'in the shop': g_(10.0, -1.9),
           'at the counter of the shop': g_(13.0, -1.0), 'by the window chairs': g_(19.6, 6.1), 'at the foot of the stair': g_(14.4, 7.5),
           'at the top of the stair': g_(6.6, 7.5, F2), 'at the bar': g_(1.2, -6.4, F2), 'by the old players': g_(-2.4, -3.8, F2),
           'behind the bar': g_(1.4, -8.6, F2), 'at the terrace door': g_(-4.5, 0.1, F2), 'on the terrace': L(-8.5, 0.1, 4.55)}
EYES = [L(x, y, z + 1.65) for x, y, z in ((18.6, -0.4, F), (14.5, -0.4, F), (9.5, 3.0, F), (10.0, -2.0, F), (14.0, -2.6, F), (17.4, -2.75, F),
                                          (20.6, 6.1, F), (15.0, 6.5, F), (10.0, 7.5, F2 - 1.6), (6.6, 7.5, F2), (-4.4, 0.1, F2),
                                          (-4.0, -7.0, F2), (-4.0, 6.5, F2), (1.5, 0.5, F2), (3.4, -6.0, F2), (3.4, 5.5, F2))]


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), L(*eye), L(*target), size, fov, **kw)


def sheet(name, views):
    im = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, view in enumerate(views):
        im.paste(view, (800 * (i % 2), 500 * (i // 2)))
    im.save(os.path.join(os.path.dirname(__file__), '..', 'out', p.name, name + '.png'))


if __name__ == '__main__':
    path = os.path.join(p.save(), 'progress.png')
    im = Image.new('RGB', (1600, 900))
    im.paste(look((19.4, -2.4, 2.3), (9.0, 2.5, 1.0), (800, 450), 88), (0, 0))
    im.paste(look((14.6, 3.2, 2.2), (9.0, -3.2, 0.8), (800, 450), 88), (800, 0))
    im.paste(look((3.8, 6.8, F2 + 1.9), (-4.5, -4.0, F2 + 0.8), (800, 450), 88), (0, 450))
    im.paste(look((-4.2, -1.0, F2 + 1.9), (4.0, -8.5, F2 + 0.9), (800, 450), 88), (800, 450))
    im.save(path)
    if 'views' in sys.argv:
        sheet('views', [look((18.8, -0.4, 1.8), (10, 1.0, 1.3)), look((12.5, 1.5, 1.9), (19.8, -1.4, 1.2), fov=80),
                        look((13.0, 1.5, 1.8), (7.5, 4.0, 1.3), fov=70), look((13.6, 3.8, 1.9), (9.5, -3.3, 0.9), fov=80),
                        look((12.6, 0.8, 1.9), (10.0, 6.7, 1.1), fov=75), look((15.5, 2.0, 1.9), (21.5, 7.0, 1.1), fov=80),
                        look((14.6, 3.5, 1.8), (18.0, 8.3, 1.2), fov=80), look((7.0, 7.5, F2 + 1.7), (-3, 2.0, F2 + 0.8), fov=80),
                        look((5.5, 2.0, F2 + 1.9), (-5.5, -0.5, F2 + 1.0), fov=85), look((0.0, 0.5, F2 + 1.8), (-4.0, -5.0, F2 + 0.8), fov=70),
                        look((1.0, -4.0, F2 + 1.8), (2.0, -9.5, F2 + 1.2), fov=80), look((0.0, -2.0, F2 + 1.8), (7.4, -3.0, F2 + 1.6), fov=80),
                        look((-3.0, 1.0, F2 + 1.8), (2.0, 9.5, F2 + 0.8), fov=85), look((-4.6, 3.2, F2 + 1.7), (-30, -2.0, 1.0), fov=80)])
        sheet('outside', [look((34, -9, 3.0), (20, -1, 1.5), fov=60), look((28, 6.0, 1.8), (21.7, 6.0, 1.4), fov=60),
                          look((23.3, -0.4, 1.7), (19.8, -0.4, 1.4), fov=70), look((22.6, -3.0, 1.7), (19.8, 0.5, 1.4), fov=60),
                          look((-12.0, -5.0, F2 + 1.8), (-5.6, 0.0, F2 + 1.3), fov=70), look((-8.0, 1.8, F2 + 1.7), (-5.6, 0.0, F2 + 1.2), fov=60),
                          look((-40, -12, 12), (-6, 0, 5), fov=55), look((45, 25, 16), (10, 0, 3), fov=60),
                          look((8, -0.2, 60), (8, 0, 0), fov=45, cut=B.position[2] + 3.4), look((1, -0.2, 50), (1, 0, 0), fov=45, cut=B.position[2] + 7.0)])
    else:
        p.explain('marinawindow1_256 is still painted glass', 'the windows of the third floor, above the ceiling of our lounge, where the '
                  'building stays closed')
        problems = p.check(EYES)
        print('\n'.join(map(str, problems)) or 'every check passed')
        print(p.save(), 'zone box:', box_text)
