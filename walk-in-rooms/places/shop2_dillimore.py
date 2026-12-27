"""The General Store of Dillimore, in the north unit of sw_genstore02: a self-service store of 1992.

Checked linoleum, painted walls with the green of the awnings, a tiled ceiling with office lamps, a checkout, steel aisles,
coolers and freezers, hardware, fishing tackle and a corner with coffee. The other general store of the county, at
(822, -557), is the old wooden kind, so this one has none of its boards, stove or tin ceiling.

The shop has the door and the three windows of its unit. The teleport led to the 24/7 room X7_11D, which other buildings still
use: its drinks and snack machines and its two arcade machines are on the east wall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('MiniMartDillimore', 'sw_genstore02', (692, -547), 18780, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]

# Frame of the building: the street with the door is at -x, the north end at +y.
F, H = 0.08, 3.40                 # floor and ceiling; the flat roof is at 5.0
X0, X1 = -9.15, 9.75              # inner faces of the west and east wall
Y0, Y1 = 12.50, 24.00             # inner faces of the south and north wall
PART_X, PART_Y = 5.60, 18.20      # the two walls of the stock room in the south-east corner
THICK = 0.10
DOOR_Y = 18.36
DOOR = (DOOR_Y - 0.445, DOOR_Y + 0.445, F + 2.07)
TRANSOM = (2.22, 2.86)
SILL, HEAD = 1.31, 2.86           # the glass of the painted windows, above their green panels
WEST_WINDOWS = ((12.60, 16.75), (19.94, 23.96))
NORTH_WINDOW = (-1.98, 8.32)
WEST_GLASS, NORTH_GLASS = -9.36, 24.13
STOCK_DOOR = (14.75, 15.64, F + 2.07)

# ---------------------------------------------------------------------------------------------------- textures
for name, archive in (('gun_ceiling1128', 'genintint711_1'), ('toolwall1', 'genintintcarint3'), ('tool_store2', 'genintintcarint3'),
                      ('ws_stdcalendar', 'hubint1_sfse'), ('cj_nail_ammo', 'cj_ammun_extra'), ('sprunk_postersign1', 'billbox'),
                      ('cokopops_1', '7_11_posters'), ('munkyjuice_2', '7_11_posters')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    """texts: (y as a share of the height, text, letter height as a share, colour). Every text stays inside its border."""
    w, h = size
    picture = Image.new('RGB', size, background)
    d = ImageDraw.Draw(picture)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 30))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, picture)


CREAM, INK, RED, GREEN = (236, 228, 204), (38, 32, 28), (132, 38, 30), (30, 96, 74)
for name, text, ground, ink in (('me_hardware', 'HARDWARE', CREAM, RED), ('me_tackle', 'BAIT & TACKLE', CREAM, GREEN),
                                ('me_drinks', 'COLD DRINKS', GREEN, CREAM), ('me_grocery', 'GROCERIES', GREEN, CREAM),
                                ('me_house', 'HOUSEHOLD', GREEN, CREAM), ('me_coffee', 'COFFEE  50c', CREAM, RED),
                                ('me_ice', 'ICE  &  FROZEN', GREEN, CREAM)):
    sign(name, (512, 128), ground, [(0.5, text, .52, ink)], border=ink, face='arialbd')
sign('me_credit', (256, 128), (244, 240, 226), [(0.24, 'Credit is given to', .2, INK), (0.50, 'anyone over 90', .2, INK),
     (0.76, 'with both parents.', .2, INK)], face='Inkfree')
sign('me_lost', (256, 256), (240, 236, 220), [(0.16, 'LOST DOG', .17, INK), (0.42, 'Brown, one ear.', .12, INK),
     (0.60, 'Answers to "Duke".', .12, INK), (0.84, 'Ask at the counter.', .11, INK)], face='Inkfree')
sign('me_hours', (256, 256), CREAM, [(0.18, 'OPEN', .2, GREEN), (0.44, 'Mon to Sat  7 - 9', .11, INK),
     (0.60, 'Sunday  9 - 6', .11, INK), (0.82, 'No shirt, no service', .09, RED)], border=GREEN, face='arialbd')
sign('me_private', (256, 64), CREAM, [(0.5, 'STAFF ONLY', .52, RED)], border=RED, face='arialbd')

for name, text in (('me_icecream', 'ICE CREAM'), ('me_bagice', 'BAG ICE  $1'), ('me_dinners', 'TV DINNERS')):
    sign(name, (256, 64), CREAM, [(0.5, text, .5, RED)], border=RED, face='arialbd')

sign('me_rota', (256, 256), CREAM, [(0.14, 'SHIFTS', .16, INK), (0.40, 'Mon - Fri   DEE', .11, INK), (0.57, 'Saturday   DEE', .11, INK),
     (0.74, 'Sunday   DEE', .11, INK), (0.90, 'ask about KEVIN', .09, RED)], border=GREEN, face='arialbd')

# Linoleum in two colours, and a mat of ribbed rubber.
lino = Image.new('RGB', (128, 128), (214, 206, 182))
d = ImageDraw.Draw(lino)
d.rectangle((0, 0, 63, 63), fill=(92, 132, 112))
d.rectangle((64, 64, 127, 127), fill=(92, 132, 112))
noise = np.random.RandomState(4).normal(0, 6, (128, 128, 1))
p.texture('me_lino', Image.fromarray(np.clip(np.asarray(lino) + noise, 0, 255).astype(np.uint8)), plain=True)
paint = np.random.RandomState(5).normal(232, 3, (64, 64, 1)).repeat(3, 2)
p.texture('me_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)
mat = Image.new('RGB', (64, 64), (52, 50, 48))
d = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    d.rectangle((0, i, 63, i + 3), fill=(34, 32, 30))
p.texture('me_mat', mat, plain=True)

MAGAZINES = [p.texture(n, like=('gb_magazines01', n)) for n in ('gb_magazine01', 'gb_magazine02', 'gb_magazine03')]
FLOOR_T, PAINT = 'me_lino', 'me_paint'
GREY = (170, 172, 176)
STEEL, WOOD, DARK = sets.STEEL, sets.WOOD, sets.DARK

# ---------------------------------------------------------------------------------------------------- the room
# A set at the origin of the building, turned so that its frame is that of the building.
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile, light=light)


def wall(axis, at, a0, a1, facing, holes=(), bands=None):
    """A wall face in the plane `axis` = at, from a0 to a1 along the other axis, seen from the side `facing`.
    holes: (from, to, low, high). bands: (low, high, texture, tile, colour)."""
    bands = bands or ((F, 1.10, PAINT, 1.0, (70, 122, 100)), (1.10, H, PAINT, 1.0, (244, 236, 212)))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, texture, tile, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    at_ = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([at_(u0, z), at_(u1, z), at_(u1, z1), at_(u0, z1)], normal, texture, colour, tile)
                z = max(z, g1)
    # A maroon rail between the two colours, like the trim of the roof.
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < 1.1 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.02 * facing))
            low, high = ((v0, u0, 1.08), (v1, u1, 1.13)) if axis == 0 else ((u0, v0, 1.08), (u1, v1, 1.13))
            m.box(low, high, PAINT, (146, 62, 54))


# Solid walls. The hollowed collision of the building has no faces of its own at the room.
def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.0)
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.2, light=1.15)
m.solid((X0, Y0, F - 0.1), (X1, Y1, F))
west_holes = [(DOOR[0], DOOR[1], F, DOOR[2]), (DOOR[0], DOOR[1], *TRANSOM)] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1, [(*NORTH_WINDOW, SILL, HEAD)])
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1, [(*NORTH_WINDOW, SILL, HEAD)])
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)
# The stock room.
stock_holes = [(STOCK_DOOR[0], STOCK_DOOR[1], F, STOCK_DOOR[2])]
wall(0, PART_X, Y0, PART_Y + THICK, -1, stock_holes)
wall(0, PART_X + THICK, Y0, PART_Y, 1, stock_holes)
wall(1, PART_Y + THICK, PART_X, X1, 1)
wall(1, PART_Y, PART_X + THICK, X1, -1)
for y0, y1, z0 in ((Y0, STOCK_DOOR[0], F), (STOCK_DOOR[1], PART_Y + THICK, F), (STOCK_DOOR[0], STOCK_DOOR[1], STOCK_DOOR[2])):
    m.solid((PART_X, y0, z0), (PART_X + THICK, y1, H))
m.solid((PART_X, PART_Y, F), (X1, PART_Y + THICK, H))
m.box((PART_X, STOCK_DOOR[0], F), (PART_X + THICK, STOCK_DOOR[0] + 0.012, STOCK_DOOR[2]), STEEL, GREY)
m.box((PART_X, STOCK_DOOR[1] - 0.012, F), (PART_X + THICK, STOCK_DOOR[1], STOCK_DOOR[2]), STEEL, GREY)
m.box((PART_X, STOCK_DOOR[0], STOCK_DOOR[2] - 0.012), (PART_X + THICK, STOCK_DOOR[1], STOCK_DOOR[2]), STEEL, GREY)
m.make()

# ---------------------------------------------------------------------------------------------------- windows and doors
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
FRAME = (122, 126, 130)


def window(axis, a0, a1, z0, z1, pane_at, inner, every):
    """Frame, mullions and glass of one window. axis: across the wall. pane_at: where the glass is. inner: the room wall."""
    def box(u0, u1, w0, w1, deep=0.035, at=pane_at, colour=FRAME):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, STEEL, colour)

    for w0, w1 in ((z0, z0 + 0.05), (z1 - 0.05, z1), (z0 + 0.30, z0 + 0.34)):
        box(a0, a1, w0, w1)
    count = max(1, round((a1 - a0) / every))
    for u in np.linspace(a0, a1 - 0.05, count + 1):
        box(u, u + 0.05, z0, z1)
    point = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [point(a0, z0), point(a1, z0), point(a1, z1), point(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (200, 200, 200), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # The sill inside.
    low, high = [0, 0, z0 - 0.05], [0, 0, z0]
    low[axis], high[axis] = sorted((inner, inner + (0.07 if axis == 0 else -0.07)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, PAINT, (146, 62, 54))


for a, b in WEST_WINDOWS:
    window(0, a, b, SILL, HEAD, WEST_GLASS, X0, 1.4)
window(0, DOOR[0], DOOR[1], *TRANSOM, -9.21, X0, 0.9)
window(1, *NORTH_WINDOW, SILL, HEAD, NORTH_GLASS, Y1, 1.5)
frames.mesh.make()
glass.mesh.make(glass=True)

front = p.door('shop_narrow', (-9.19, DOOR_Y - 0.475, F), 90)
stock = p.door('steel', (PART_X + 0.05, STOCK_DOOR[0] - 0.03, F), 90)

# ---------------------------------------------------------------------------------------------------- the building
parts = []
holes = [((-9.8, DOOR[0], F - 0.03), (-9.12, DOOR[1], DOOR[2])), ((-9.8, DOOR[0], TRANSOM[0]), (-9.12, DOOR[1], TRANSOM[1]))]
holes += [((-9.8, a, SILL), (-9.12, b, HEAD)) for a, b in WEST_WINDOWS]
holes += [((NORTH_WINDOW[0], 23.9, SILL), (NORTH_WINDOW[1], 24.4, HEAD))]
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.01), (X1 + 0.02, Y1 + 0.02, 4.9))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
BRICKS = 0.3
parts.append(cut.frame((-9.27, DOOR[0], F - 0.005), (X0, DOOR[1], DOOR[2]), 0, 'sw_wall_05', uv=BRICKS))
parts.append(cut.frame((-9.27, DOOR[0], TRANSOM[0]), (X0, DOOR[1], TRANSOM[1]), 0, 'sw_wall_05', uv=BRICKS))
for a, b in WEST_WINDOWS:
    parts.append(cut.frame((-9.40, a, SILL), (X0, b, HEAD), 0, 'sw_wall_05', uv=BRICKS))
parts.append(cut.frame((NORTH_WINDOW[0], Y1, SILL), (NORTH_WINDOW[1], 24.16, HEAD), 1, 'sw_wall_05', uv=BRICKS))
solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.remove_door('X7_11D', 691.77, -546.81)
p.map_lines.append('NoOccluder=701.216, -565.244, 14.6398')  # it would hide the room

# ---------------------------------------------------------------------------------------------------- furniture
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    """A model of the game with the middle of its footprint at (x, y), its front towards `facing`."""
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# The checkout of the 24/7 shops, with the goods behind it. The clerk looks north.
prop(1984, -2.3, 14.4, 270)  # the keys of its till are at its front, towards the clerk
sets.shelves(p, (-2.3, Y0, F), 90, units=4, levels=5, height=2.2, goods=('sweets', 'bread'), seed=7,
             empty=0.06)

# Hardware on the south wall: nail drawers, the tool wall, and a radio.
s = sets.Set(p, 'drawers', (2.0, Y0, F), 90, 3)
s.mesh.box((-1.15, -0.45, 0), (1.15, -0.02, 1.05), STEEL, GREY, faces={'y': dict(texture='tool_store2', tile=1.15)})
s.mesh.box((-1.2, -0.5, 1.05), (1.2, -0.02, 1.09), STEEL, (110, 112, 118))
for u in (-0.15, 0.3, 0.75):
    s.mesh.box((u, -0.36, 1.09), (u + 0.3, -0.14, 1.34), 'cj_nail_ammo', fit=True)
s.mesh.solid((-1.2, -0.5, 0), (1.2, 0, 1.09))
s.mesh.make()
s.occupies((-1.2, -0.5, 0), (1.2, 0, 1.3))
s = sets.Set(p, 'tool wall', (4.4, Y0, F), 90, 4)
s.mesh.box((-1.05, -0.05, 0.95), (1.05, -0.012, 2.35), STEEL, GREY, skip='Y',
           faces={'y': dict(texture='toolwall1', fit=True)})
s.mesh.make()
RADIO_X = 2.75
s = sets.Set(p, 'radio', (RADIO_X, Y0 + 0.27, F + 1.09), 90, 29)
s.mesh.box((-0.21, -0.11, 0.0), (0.21, 0.09, 0.23), STEEL, (185, 186, 190))
s.mesh.box((-0.18, -0.118, 0.04), (0.02, -0.11, 0.19), STEEL, DARK, skip='Y')
s.mesh.box((0.05, -0.118, 0.11), (0.18, -0.11, 0.19), PAINT, (240, 214, 150), skip='Y', light=1.2)
s.mesh.rod((-0.15, 0.0, 0.23), (0.12, 0.0, 0.5), 0.006, STEEL, DARK, sides=4)
for u in (0.07, 0.16):
    s.mesh.rod((u, -0.11, 0.06), (u, -0.14, 0.06), 0.022, STEEL, DARK, sides=8)
s.mesh.make()

# The magazine rack in the south-west corner.
s = sets.Set(p, 'magazines', (-7.6, Y0, F), 90, 34)
s.mesh.box((-1.1, -0.05, 0.25), (1.1, -0.012, 1.55), STEEL, (120, 122, 128), skip='Y')
for row in range(3):
    z = 0.3 + row * 0.42
    s.mesh.box((-1.1, -0.2, z), (1.1, -0.05, z + 0.02), STEEL, GREY)
    for k in range(7):
        u = -1.05 + k * 0.305 + s.random.uniform(-0.01, 0.01)
        name = s.random.choice(MAGAZINES)
        s.mesh.face([(u, -0.17, z + 0.02), (u + 0.26, -0.17, z + 0.02), (u + 0.26, -0.07, z + 0.36), (u, -0.07, z + 0.36)],
                    (0, -1, 0.3), name, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
s.mesh.solid((-1.1, -0.22, 0), (1.1, 0, 1.55))
s.occupies((-1.1, -0.22, 0), (1.1, 0, 1.55))
s.keeps_free((-1.1, -1.0, 0), (1.1, -0.23, 2.0))
s.mesh.make()

# Five steel aisles.
for label, x, y, units, goods, seed in (('a', -3.6, 16.45, 3, ('bread',), 21),
                                         ('b', 0.4, 16.45, 3, ('paper',), 22),
                                         ('c', -3.0, 19.75, 2, ('sweets',), 23),
                                         ('d', -6.6, 20.4, 2, ('cleaning',), 24),
                                         ('e', 0.0, 19.75, 2, ('paper', 'cleaning'), 27)):
    sets.shelves(p, (x, y, F), 90, units=units, levels=3, height=1.35, double=True, goods=goods, frame=PAINT, colour=GREY, seed=seed)
    end = sets.Set(p, 'ends of aisle ' + label, (x, y, F), 90, 25)
    for u in (-units / 2 - 0.02, units / 2 - 0.01):
        end.mesh.box((u, -0.84, 0), (u + 0.03, 0, 1.38), PAINT, (70, 122, 100), solid=True)
    end.mesh.make()

# Fishing tackle in the north-west: a rack of boxes, and rods and reels on the wall.
sets.shelves(p, (-7.4, Y1, F), 270, units=3, levels=3, height=1.35, goods=('parcels',), seed=35)
s = sets.Set(p, 'rods', (-4.3, Y1, F), 270, 36)
s.mesh.box((-1.1, -0.07, 0.35), (1.1, -0.012, 0.47), PAINT, (146, 62, 54))
s.mesh.box((-1.1, -0.07, 1.6), (1.1, -0.012, 1.68), PAINT, (146, 62, 54))
for k in range(8):
    u = -0.95 + k * 0.27
    top = 2.35 + s.random.uniform(-0.2, 0.2)
    colour = s.random.choice(((60, 60, 66), (40, 80, 60), (140, 40, 36), (60, 70, 120)))
    s.mesh.rod((u, -0.09, 0.45), (u, -0.09, 0.85), 0.022, PAINT, (176, 140, 100), sides=6)
    s.mesh.rod((u, -0.09, 0.85), (u, -0.06, top), 0.012, STEEL, colour, sides=4)
    s.mesh.rod((u - 0.03, -0.1, 0.8), (u + 0.03, -0.1, 0.8), 0.055, STEEL, (190, 192, 196), sides=8)
s.mesh.solid((-1.1, -0.16, 0), (1.1, 0, 1.7))
s.occupies((-1.1, -0.16, 0), (1.1, 0, 2.4))
s.mesh.make()

# Under the north window: the chests of ice and frozen food, lower than the sill.
for x in (-0.55, 1.2):
    prop(2360, x, Y1 - 0.55, 270)
prop(2360, 2.95, Y1 - 0.55, 270)

# What lies in the chests, under their glass lids: tubs of ice cream, bags of ice, boxed dinners.
s = sets.Set(p, 'frozen goods', (0, Y1 - 0.55, F), 270, 41)
for i in range(30):                                             # five rows of six in each chest
    u, v = -0.52 + 0.208 * (i % 6), -0.30 + 0.15 * (i // 6)
    top = 0.855 - s.random.uniform(0.0, 0.025)
    for chest, x in enumerate((-0.55, 1.2, 2.95)):
        a = x + u
        if chest == 0 and i // 6 % 2 == 0:
            lid = s.random.choice(((214, 92, 120), (120, 74, 48), (240, 226, 170), (90, 160, 140)))
            s.mesh.rod((a, v + 0.075, 0.72), (a, v + 0.075, top), 0.085, PAINT, lid, sides=8)
        elif chest == 1:
            if i % 2:
                continue
            a += 0.1
            s.mesh.box((a - 0.19, v - 0.065, 0.72), (a + 0.19, v + 0.065, top), PAINT, (214, 232, 244), skip='z')
            s.mesh.box((a - 0.10, v - 0.045, top), (a + 0.10, v + 0.045, top + 0.004), PAINT, (40, 74, 160), skip='z')
        elif chest == 2:
            pack = s.random.choice(((170, 52, 40), (44, 90, 150), (210, 140, 40), (60, 120, 70)))
            s.mesh.box((a - 0.095, v - 0.065, 0.72), (a + 0.095, v + 0.065, top), PAINT, pack, skip='z')
            s.mesh.box((a - 0.06, v - 0.035, top), (a + 0.06, v + 0.035, top + 0.004), PAINT, (240, 232, 208), skip='z')
for x in (-0.55, 1.2, 2.95):
    s.mesh.solid((x - 0.62, -0.36, 0.72), (x + 0.62, 0.36, 0.86))
s.mesh.make()

for x, name in ((-0.55, 'me_icecream'), (1.2, 'me_bagice'), (2.95, 'me_dinners')):
    card = sets.Set(p, 'card ' + name, (x, Y1 - 1.05, F), 270, 39)
    card.mesh.box((-0.4, -0.012, 0.38), (0.4, 0.0, 0.62), PAINT, skip='Y', faces={'y': dict(texture=name, fit=True)})
    card.mesh.make()

# A sofa for people who wait, in the north-east.
prop(1702, 6.4, Y1 - 0.55, 270)

# Coffee: a small counter on the partition, and a table with two chairs.
s = sets.Set(p, 'coffee counter', (PART_X, 17.2, F), 180, 37)
s.mesh.box((-0.75, -0.5, 0), (0.75, -0.02, 0.88), PAINT, (70, 122, 100))
s.mesh.box((-0.8, -0.55, 0.88), (0.8, -0.02, 0.92), STEEL, (150, 152, 158))
for k in range(4):
    s.mesh.rod((0.15 + k * 0.1, -0.3, 0.92), (0.15 + k * 0.1, -0.3, 1.02), 0.035, PAINT, (240, 238, 230), sides=8)
s.mesh.solid((-0.8, -0.55, 0), (0.8, 0, 0.92))
s.occupies((-0.8, -0.55, 0), (0.8, 0, 1.4))
s.keeps_free((-0.8, -1.45, 0), (0.8, -0.56, 2.0))
s.mesh.make()
prop(2500, PART_X - 0.3, 17.55, 180, z=F + 0.92, collide=False)
TABLE = (3.2, 20.2)
CHAIR_W, CHAIR_E = (2.4, 20.2), (4.0, 20.2)
prop(2644, *TABLE, 270)
prop(2121, *CHAIR_W, 0)
prop(2121, *CHAIR_E, 180)

# The coolers for milk and drinks, on the north side of the stock room.
prop(1887, 7.35, PART_Y + THICK + 0.55, 90)

# What the room of the game had: drinks, snacks and the two arcade machines, on the east wall.
prop(1775, X1 - 0.5, 23.2, 180, drop_first=True)
prop(1776, X1 - 0.45, 21.85, 180, drop_first=True)
prop(2681, X1 - 0.55, 20.65, 180)
prop(2778, X1 - 0.55, 19.75, 180)

# The stock room.
sets.shelves(p, (X1, 15.0, F), 180, units=4, levels=4, height=2.2, goods=('parcels', 'parcels', 'paper'), empty=0.2, frame=WOOD,
             colour=(150, 118, 90), seed=31)
for number, x, y, turn_ in ((1221, 7.45, 17.65, 0), (1220, 8.35, 17.75, 9), (1230, 9.15, 17.8, -5)):
    prop(number, x, y, 270, spin=turn_)
# The desk in the corner where the owner does the orders, with a chair before it and the file cabinet beside it.
s = sets.Set(p, 'order desk', (6.55, Y0, F), 90, 41)      # v goes into the room, u goes to the west
desk = s.mesh
wood = dict(texture=WOOD, colour=(190, 150, 110))
desk.box((-0.7, -0.66, 0.72), (0.7, -0.02, 0.76), **wood)
for u in (-0.68, 0.64):
    desk.box((u, -0.62, 0), (u + 0.04, -0.04, 0.72), skip='zZ', **wood)
desk.box((-0.20, -0.50, 0.76), (0.12, -0.22, 0.775), WOOD, (250, 244, 225), skip='z')            # the order book
desk.box((0.30, -0.30, 0.76), (0.50, -0.10, 0.90), STEEL, (80, 84, 90), skip='z')                # the adding machine
desk.rod((-0.50, -0.20, 0.76), (-0.50, -0.20, 0.90), 0.045, PAINT, (180, 60, 50), sides=8)
desk.solid((-0.7, -0.66, 0), (0.7, -0.02, 0.76))
s.occupies((-0.7, -0.66, 0), (0.7, 0, 0.9))
desk.make()
prop(1720, 6.55, Y0 + 1.02, 270)
prop(2000, 8.0, Y0 + 0.02 + 0.27, 90)
# Cases of drinks by the west wall, the mop in its bucket, and a step stool.
s = sets.Set(p, 'drink cases', (PART_X + THICK, 17.2, F), 0, 42)  # v goes into the room, u goes to the north
cases = s.mesh
for u, high, colour in ((-0.56, 3, (70, 140, 80)), (0.0, 4, (170, 60, 50)), (0.56, 2, (70, 140, 80))):
    for n in range(high):
        z = 0.29 * n
        cases.box((u - 0.24, -0.40, z), (u + 0.24, -0.04, z + 0.27), PAINT, colour, skip='z')
        cases.face([(u - 0.14, -0.402, z + 0.09), (u + 0.14, -0.402, z + 0.09), (u + 0.14, -0.402, z + 0.18), (u - 0.14, -0.402, z + 0.18)],
                   (0, -1, 0), WOOD, (245, 236, 214))
    cases.solid((u - 0.24, -0.40, 0), (u + 0.24, -0.04, 0.29 * high))
s.occupies((-0.8, -0.40, 0), (0.8, 0, 1.16))
cases.make()
s = sets.Set(p, 'mop and stool', (0, 0, F), 270, 43)      # the coordinates of the building
k = s.mesh
k.rod((9.45, 12.82, 0), (9.45, 12.82, 0.28), 0.14, PAINT, (215, 180, 60), sides=8, end_radius=0.18)
k.rod((9.45, 12.82, 0.28), (9.68, 12.62, 1.40), 0.018, WOOD, (200, 170, 130), sides=5)
k.solid((9.27, 12.64, 0), (9.63, 13.0, 0.28))
for z, deep in ((0.20, 0.50), (0.42, 0.26)):
    k.box((6.25, 17.66, z), (6.75, 17.66 + deep, z + 0.04), STEEL, GREY)
for x in (6.26, 6.70):
    k.box((x, 17.68, 0), (x + 0.04, 18.14, 0.20), STEEL, (120, 124, 130), skip='z')
    k.box((x, 17.68, 0.20), (x + 0.04, 17.90, 0.42), STEEL, (120, 124, 130), skip='z')
k.solid((6.25, 17.66, 0), (6.75, 18.16, 0.46))
s.occupies((6.25, 17.66, 0), (6.75, 18.16, 0.46))
k.make()

# ---------------------------------------------------------------------------------------------------- signs and papers


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0, pin=False):
    """A flat sign on a wall or hanging in the room, seen from `facing`."""
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    if pin:
        s.mesh.box((-0.012, -0.035, z - F + height / 2 - 0.035), (0.012, -0.02, z - F + height / 2 - 0.012), STEEL, (170, 40, 40))
    s.mesh.make()
    return s


hang(2.0, Y0 + 0.005, 2.55, 90, 'me_hardware', 1.8, 0.45, 'hardware')
hang(-7.4, Y1 - 0.005, 2.2, 270, 'me_tackle', 1.9, 0.48, 'tackle')
hang(7.35, PART_Y + THICK + 0.005, 2.55, 90, 'me_drinks', 1.9, 0.48, 'drinks')
hang(3.0, Y1 - 0.005, 3.1, 270, 'me_ice', 1.7, 0.42, 'ice')
hang(PART_X - 0.005, 17.2, 1.75, 180, 'me_coffee', 1.1, 0.28, 'coffee')
hang(PART_X - 0.005, 15.2, 2.35, 180, 'me_private', 0.8, 0.2, 'private')
hang(X0 + 0.005, 17.15, 1.72, 0, 'me_hours', 0.45, 0.45, 'hours')
hang(X0 + 0.005, 17.55, 1.3, 0, 'me_lost', 0.34, 0.34, 'lost', tilt=-4, pin=True)
hang(X0 + 0.005, 19.35, 1.55, 0, 'me_credit', 0.44, 0.22, 'credit', tilt=-2, pin=True)
hang(PART_X - 0.005, 13.7, 1.65, 180, 'ws_stdcalendar', 0.55, 0.75, 'calendar')
hang(PART_X + THICK + 0.005, 13.2, 1.55, 0, 'me_rota', 0.42, 0.42, 'rota', tilt=-2, pin=True)
hang(X1 - 0.005, 23.2, 2.8, 180, 'sprunk_postersign1', 0.9, 0.9, 'sprunk')
# A map of the county over the magazines.
sets.picture(p, (-7.6, Y0, F), 90, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)), width=1.3, height=0.95,
             z=2.3, mount=0.04, frame=(90, 92, 98))
# The names of the aisles hang from the ceiling, printed on both sides.
for x, y, name in ((-3.6, 16.87, 'me_grocery'), (0.4, 16.87, 'me_house')):
    s = sets.Set(p, 'aisle sign ' + name, (x, y, F), 90, 38)
    face = dict(texture=name, colour=(255, 255, 255), fit=True)
    s.mesh.box((-0.65, -0.012, 2.45), (0.65, 0.012, 2.77), PAINT, GREY, faces={'y': face, 'Y': face})
    for u in (-0.55, 0.55):
        s.mesh.rod((u, 0.0, 2.77), (u, 0.0, H - F), 0.006, STEEL, DARK, sides=4)
    s.mesh.make()
# The cereal posters of the room of the game, and two of its cameras in the corners.
hang(-2.3, Y0 + 0.005, 2.8, 90, 'cokopops_1', 1.3, 0.75, 'cereal behind the counter')
hang(X0 + 0.005, 14.6, 3.12, 0, 'munkyjuice_2', 0.9, 0.45, 'juice west')
hang(X0 + 0.005, 21.9, 3.12, 0, 'cokopops_1', 0.9, 0.45, 'cereal west')
for x, y, facing in ((X0 + 0.6, Y0 + 0.6, 45), (X1 - 0.6, Y1 - 0.6, 225)):
    camera = prop(1886, x, y, facing, collide=False)
    camera.position[2] += H - F - camera.size[2]   # its stalk reaches the ceiling

# The mat inside the door.
s = sets.Set(p, 'mat', (0, 0, 0), 270, 33)
s.mesh.face([(-9.05, 17.7, F + 0.006), (-7.85, 17.7, F + 0.006), (-7.85, 19.0, F + 0.006), (-9.05, 19.0, F + 0.006)],
            (0, 0, 1), 'me_mat', fit=True)
s.mesh.make()

music.add(p, 'radio', (RADIO_X, Y0 + 0.45, F + 1.2), 'CSR 103.9', hours=(8, 20), volume=0.4, reach=12)

sets.ceiling_lamps(p, (-3.0, 18.25, F), 270, H - F, rows=2, columns=3, spacing=(4.4, 4.4), style='panel', colour=(255, 255, 245))
sets.ceiling_lamps(p, (7.6, 21.3, F), 270, H - F, rows=1, columns=1, style='panel', colour=(255, 255, 245))
sets.ceiling_lamps(p, (7.7, 15.3, F), 270, H - F, rows=1, columns=1, style='panel', colour=(255, 255, 245))

# ---------------------------------------------------------------------------------------------------- people
CLERK, PAY = (-1.6, 13.45), (-1.6, 15.25)
NODES = [(-11.6, DOOR_Y), (-8.3, DOOR_Y), (-5.3, 18.9), (-1.5, 18.6), (-5.3, 15.3), (-1.6, 15.6), (2.6, 15.6), (2.6, 18.4),
         (-5.3, 22.6), (-1.5, 22.6), (1.3, 18.5), (7.4, 20.2), PAY]
LINKS = '1-2,2-3,3-4,3-5,5-6,4-6,6-7,7-8,8-11,11-4,3-9,9-10,10-4,8-12,6-13'
EXITS = [(-12.0, -3.0), (-13.5, -4.5)]
SPOTS = [(6, 270), (5, 270), (9, 0), (10, 0), (7, 180), (12, 90)]  # heading in the building: 0 faces +y, 90 faces -x
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.5), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MiniMartDillimore]
Box=%s
Rotation=%.4f
Name=X7_11D
Sky=4
Windows=1

[Shop.MiniMartDillimore]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=15,40
Clerk=159, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=13, %.0f
''' % (box, ANGLE % 360, node(0.0, 18.2), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))
# Two who are inside already: an old man with his coffee at the table, and a woman at the magazines.
# PED, SEAT_idle holds the body half a metre behind the point of the person.
CROWD = [(158, (CHAIR_W[0] + 0.5, CHAIR_W[1]), 270, 'PED, SEAT_idle'),
         (198, (-7.6, 13.35), 180, 'COP_AMBIENT, Copbrowse_loop')]
p.ini += '\n[Crowd.MiniMartDillimore]\nRadius=45\nCenter=%s\n' % node(0.0, 18.2) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- what must work
p.street = local(-12.0, DOOR_Y, 0.4)
p.opening((-9.27, DOOR[0], F), (X0, DOOR[1], DOOR[2]), axis=0)
p.opening((-9.27, DOOR[0], TRANSOM[0]), (X0, DOOR[1], TRANSOM[1]), axis=0)
for a, b in WEST_WINDOWS:
    p.opening((-9.40, a, SILL), (X0, b, HEAD), axis=0)
p.opening((NORTH_WINDOW[0], Y1, SILL), (NORTH_WINDOW[1], 24.16, HEAD))
p.explain('sw_wind05 is still painted glass', 'the glass above the green panels is cut out; the green panels and the frame stay')
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'inside the door': (-8.0, DOOR_Y), 'in front of the seller': PAY, 'behind the counter': CLERK, 'magazines': (-7.6, 13.4),
    'tackle': (-6.2, 22.8), 'freezers': (-0.1, 22.4), 'coffee table': (1.4, 20.4), 'sofa': (6.4, 22.4), 'coolers': (7.4, 20.0),
    'drinks machine': (7.9, 23.0), 'arcade': (7.9, 19.6), 'tool wall': (3.9, 14.0), 'stock room': (7.0, 15.2)}.items()}
EYES = [local(*q) for q in ((-8.3, DOOR_Y, 1.7), (-5.9, 15.0, 1.7), (-5.9, 22.0, 1.7), (-1.6, 15.2, 1.7), (-1.6, 18.8, 1.7),
                            (1.7, 14.8, 1.7), (1.3, 21.9, 1.7), (7.6, 22.0, 1.7), (7.6, 19.3, 1.7), (4.4, 15.5, 1.7),
                            (7.0, 15.5, 1.7), (-1.6, 13.2, 1.7), (-8.3, 22.5, 1.7), (-8.3, 14.0, 1.7))]


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    """The street front, and the room from above and from inside."""
    path = os.path.join(p.save(), 'progress.png')
    out = Image.new('RGB', (1600, 900))
    out.paste(look((-24.0, 10.0, 3.2), (-9.0, 18.4, 1.6), (800, 450), 55), (0, 0))
    out.paste(look((0.3, 7.0, 16.0), (0.3, 17.8, 0.0), (800, 450), 68, cut=B.position[2] + 2.7), (800, 0))
    out.paste(look((-8.6, 18.9, 1.75), (0.0, 17.0, 1.0), (800, 450), 90), (0, 450))
    out.paste(look((-1.6, 18.4, 1.75), (3.6, 20.6, 0.9), (800, 450), 90), (800, 450))
    out.save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet():
    views = [look((-24.0, 10.0, 3.2), (-9.0, 18.4, 1.6), fov=55), look((2.0, 40.0, 3.0), (1.0, 24.0, 1.6), fov=55),
             look((-8.7, 18.4, 1.75), (-2.0, 14.0, 1.0), fov=85), look((-1.6, 18.0, 1.75), (-2.0, 12.6, 1.1), fov=85),
             look((0.0, 15.6, 1.75), (4.5, 12.6, 1.1), fov=85), look((-4.0, 19.0, 1.75), (-8.0, 23.5, 0.9), fov=85),
             look((-6.5, 19.5, 1.75), (-7.5, 14.0, 0.9), fov=85), look((-3.0, 19.0, 1.75), (1.0, 23.8, 1.0), fov=85),
             look((0.0, 18.8, 1.75), (4.0, 20.5, 0.8), fov=85), look((5.0, 18.8, 1.75), (9.5, 21.5, 1.0), fov=85),
             look((4.0, 23.0, 1.75), (6.5, 23.5, 0.8), fov=85), look((3.5, 17.0, 1.75), (5.6, 15.0, 1.4), fov=85),
             look((6.1, 16.8, 1.75), (9.5, 13.5, 0.8), fov=85), look((-6.0, 17.0, 1.75), (-9.2, 18.4, 1.4), fov=85),
             look((6.5, 22.0, 1.75), (7.3, 18.6, 1.0), fov=85), look((-8.5, 21.8, 1.75), (-3.0, 17.0, 1.0), fov=85),
             look((0.3, 17.5, 22.0), (0.3, 18.2, 0.0), fov=55, cut=B.position[2] + 2.7),
             look((0.3, 17.5, 22.0), (0.3, 18.2, 0.0), fov=55, cut=B.position[2] + 1.3, collision=True)]
    out = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, v in enumerate(views):
        out.paste(v, (800 * (i % 2), 500 * (i // 2)))
    out.save(os.path.join(p.save(), 'views.png'))
    for name, view in (('back_above', look((7.7, 15.35, 13.0), (7.7, 15.36, 0.0), (1600, 1000), 34, cut=B.position[2] + 2.7)),
                       ('back_south', look((8.0, 17.6, 2.3), (6.7, 12.9, 0.3), (1600, 1000), 88)),
                       ('back_north', look((8.3, 13.0, 2.3), (6.4, 17.8, 0.4), (1600, 1000), 88))):
        view.save(os.path.join(p.save(), name + '.png'))


if __name__ == '__main__':
    # Unpack every texture once before the checks, whose threads would otherwise unpack the same one twice.
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    print(p.save())
    progress()
    sheet()
