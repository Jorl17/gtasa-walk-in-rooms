"""Millstone Bakery in Dillimore: the west stone unit of sw_block09 (blue-and-white striped awnings, shaded courtyard).

A 1992 village bakery and coffee corner with checked slate-and-cream tiles, warm plaster walls with honey-oak wainscoting,
an oak counter with a glass-fronted pastry case, fresh bread shelves, a chalkboard menu, two sunny window-side cafe tables,
a brick wood-fired bread oven with glowing embers and firewood, a slate-and-steel prep and sink counter with wall shelf,
burlap flour sacks, and a baker's cooling island.

Both street doors (west main street and north tree courtyard) and all six tall windows are real and cut cleanly to match
the outside of sw_block09.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('VillageDillimore', 'sw_block09', (702, -508), 101220, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_block09 (aligned with world axes):
# West stone unit: outer x = -13.328 to -6.656, y = -8.328 to +2.781, flat roof at 4.0.
F, H = 0.02, 3.30                  # tiny 2 cm step from flat sidewalk 0.0; cozy 3.28 m ceiling under 4.0 roof
X0, X1 = -13.12, -6.78             # inner faces of west and east walls (6.34 m wide)
Y0, Y1 = -8.20, 2.56               # inner faces of south and north walls (10.76 m long)

# Exact painted door and window bounds measured from sw_block09 (sw_door18 and sw_wind13):
DOOR_W_RAW = (-3.312, -2.227, 2.102)
DOOR_W_C = -2.77
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

DOOR_N_RAW = (-10.672, -9.383, 2.234)
DOOR_N_C = -10.03
DOOR_N = (DOOR_N_C - 0.445, DOOR_N_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

SILL, HEAD = 0.547, 2.570
WEST_WINDOWS = ((-6.945, -6.039), (-5.367, -4.461), (-1.078, -0.172), (0.500, 1.406))
NORTH_WINDOWS = ((-12.508, -11.609), (-8.383, -7.477))
WEST_GLASS, NORTH_GLASS = -13.26, 2.71

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 234, 214)
INK = (42, 34, 28)
SLATE = (56, 86, 106)       # echoes the blue-and-white awnings outside
RUST = (144, 64, 44)
CHALK = (36, 42, 38)
CHALK_TXT = (238, 236, 224)
CHALK_YEL = (236, 210, 128)
OAK_DARK = (112, 76, 48)
FRAME_COL = (56, 80, 96)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Checked slate-blue and warm cream ceramic floor tile
tile = Image.new('RGB', (128, 128), (228, 222, 206))
d = ImageDraw.Draw(tile)
d.rectangle((0, 0, 63, 63), fill=(112, 140, 154))
d.rectangle((64, 64, 127, 127), fill=(112, 140, 154))
for g in (0, 63, 64, 127):
    d.line((0, g, 127, g), fill=(165, 162, 152))
    d.line((g, 0, g, 127), fill=(165, 162, 152))
noise = np.random.RandomState(11).normal(0, 5, (128, 128, 1))
FLOOR_T = p.texture('mb_tile', Image.fromarray(np.clip(np.asarray(tile) + noise, 0, 255).astype(np.uint8)), plain=True)

# Warm plaster paint
paint = np.random.RandomState(12).normal(238, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('mb_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Subtle plank wainscoting / oak texture
rng = np.random.RandomState(13)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (164, 120, 76)
for x in range(0, 128, 16):
    shade = rng.uniform(-10, 10)
    oak_arr[:, x:x + 16] += shade
    oak_arr[:, x:x + 1] -= 38
oak_arr += rng.normal(0, 4, (128, 128, 1))
WAINSCOT_T = p.texture('mb_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Rustic terracotta brick for the bread oven
brick = Image.new('RGB', (128, 128), (192, 184, 168))
db = ImageDraw.Draw(brick)
b_rng = np.random.RandomState(14)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = (int(156 + b_rng.randint(-16, 16)), int(82 + b_rng.randint(-12, 12)), int(58 + b_rng.randint(-10, 10)))
        db.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
b_arr = np.asarray(brick, float) + b_rng.normal(0, 6, (128, 128, 1))
BRICK_T = p.texture('mb_brick', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed doormat
mat = Image.new('RGB', (64, 64), (74, 58, 44))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(48, 36, 26))
MAT_T = p.texture('mb_mat', mat, plain=True)

# Burlap flour sack label
sack = Image.new('RGB', (256, 256), (206, 186, 148))
s_arr = np.asarray(sack, float) + np.random.RandomState(15).normal(0, 9, (256, 256, 1))
sack = Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8))
ds = ImageDraw.Draw(sack)
ds.rectangle((28, 56, 228, 200), outline=(112, 62, 42), width=5)
ds.text((128, 100), 'MILLSTONE', font=font(26, 'georgiab'), fill=(66, 52, 38), anchor='mm')
ds.text((128, 144), 'FLOUR', font=font(42, 'arialbd'), fill=(138, 46, 36), anchor='mm')
ds.text((128, 180), '50 LB', font=font(20, 'arialbd'), fill=(66, 52, 38), anchor='mm')
SACK_T = p.texture('mb_sack', sack)

# Hand-lettered bakery chalkboard menu
menu = Image.new('RGB', (512, 256), CHALK)
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=(138, 100, 62), width=6)
dmu.rectangle((16, 16, 495, 239), outline=(92, 118, 104), width=2)
dmu.text((256, 38), 'MILLSTONE BAKERY', font=font(28, 'georgiab'), fill=CHALK_YEL, anchor='mm')
dmu.line((44, 58, 468, 58), fill=CHALK_YEL, width=2)
items = [
    ('Country Sourdough', '$2.00'),
    ('Seeded Rye Loaf', '$2.25'),
    ('French Baguette', '$1.50'),
    ('Cinnamon Roll', '75c'),
    ('Apple or Berry Pie', '$4.50'),
    ('Fresh Coffee', '50c'),
]
for i, (label, price) in enumerate(items):
    y = 82 + i * 24
    dmu.text((48, y), label, font=font(19, 'arialbd'), fill=CHALK_TXT, anchor='lm')
    dmu.text((464, y), price, font=font(19, 'arialbd'), fill=CHALK_YEL, anchor='rm')
dmu.text((256, 224), 'Baked warm every morning  -  Day-old half price', font=font(14, 'arial'), fill=(198, 212, 198), anchor='mm')
MENU_T = p.texture('mb_menu', menu)

# Clean 1992 wall calendar (no game joke logos)
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=SLATE)
dc.text((128, 30), 'DILLIMORE', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'AUGUST 1992', font=font(18, 'arialbd'), fill=CHALK_YEL, anchor='mm')
days_hdr = ['S', 'M', 'T', 'W', 'T', 'F', 'S']
for i, ch in enumerate(days_hdr):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RUST if i == 0 else SLATE, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
# August 1992 started on Saturday (index 6)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 15:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('mb_calendar', cal)

# Signs
sign('mb_bread', (512, 128), SLATE, [(0.5, 'FRESH BREAD & PASTRIES', .48, CREAM)], border=CREAM, face='georgiab')
sign('mb_oven', (512, 128), RUST, [(0.5, 'WOOD-FIRED OVEN', .48, CREAM)], border=CREAM, face='georgiab')
sign('mb_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, SLATE),
    (0.42, 'Tue - Sat  6 - 5', .11, INK),
    (0.57, 'Sunday  7 - 1', .11, INK),
    (0.72, 'Monday  Closed', .10, RUST),
    (0.87, 'Warm bread at 7 am', .09, SLATE),
], border=SLATE, face='arialbd')
sign('mb_notice', (256, 256), (242, 236, 216), [
    (0.16, 'DILLIMORE', .15, SLATE),
    (0.35, 'Swap Meet - Sat', .11, INK),
    (0.51, '7 am at the hall', .10, INK),
    (0.70, 'Wanted: honey jars', .10, RUST),
    (0.85, 'Ask Edna inside', .10, INK),
], border=OAK_DARK, face='arialbd')
sign('mb_tip', (256, 128), CREAM, [
    (0.33, 'Fresh pies go fast.', .20, INK),
    (0.68, 'No peeking in oven.', .20, RUST),
], border=SLATE, face='arialbd')
sign('mb_ext_sign', (512, 128), SLATE, [(0.5, 'MILLSTONE BAKERY', .52, CREAM)], border=CREAM, face='georgiab')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = ((F, 1.05, WAINSCOT_T, 1.2, (232, 218, 196)), (1.05, H, PAINT, 1.0, (246, 238, 218)))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, texture, tile_sz, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
                z = max(z, g1)
    # Dado rail at 1.05 m, dark slate skirting board, and cream cornice
    for z0, z1, col, thick in ((1.03, 1.09, OAK_DARK, 0.025), (F, F + 0.11, FRAME_COL, 0.02), (H - 0.08, H, (226, 218, 202), 0.025)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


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


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.85)
# Doorway thresholds extended to the outer wall plane so zero slit shows between room floor and sidewalk
flat(-13.34, DOOR_W_RAW[0], X0, DOOR_W_RAW[1], F, True, FLOOR_T, 0.85)
flat(DOOR_N_RAW[0], Y1, DOOR_N_RAW[1], 2.80, F, True, FLOOR_T, 0.85)
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.2, light=1.18)
m.solid((X0 - 0.22, Y0, F - 0.12), (X1, Y1 + 0.24, F))

west_holes = [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
north_holes = [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2])] + [(a, b, SILL, HEAD) for a, b in NORTH_WINDOWS]
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1, north_holes)
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner):
    def box(u0, u1, w0, w1, deep=0.035, at=pane_at, colour=FRAME_COL):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, colour)

    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a1, z1 - 0.56, z1 - 0.52)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm oak interior windowsill
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.005]
    low[axis], high[axis] = sorted((inner, inner + (0.06 if axis == 0 else -0.06)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, WAINSCOT_T, (220, 196, 162))


for a, b in WEST_WINDOWS:
    build_window(0, a, b, SILL, HEAD, WEST_GLASS, X0)
for a, b in NORTH_WINDOWS:
    build_window(1, a, b, SILL, HEAD, NORTH_GLASS, Y1)

# Painted slate jamb panels filling the exact difference between sw_door18 and the 0.89 x 2.07 door openings
# Inset 2 cm into the wall reveal so their inner faces never z-fight with the interior plaster/wainscoting
frames.mesh.box((-13.33, DOOR_W_RAW[0], -0.01), (X0 - 0.02, DOOR_W[0], DOOR_W_RAW[2] + 0.01), PAINT, FRAME_COL, solid=True)
frames.mesh.box((-13.33, DOOR_W[1], -0.01), (X0 - 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01), PAINT, FRAME_COL, solid=True)
frames.mesh.box((-13.33, DOOR_W[0], DOOR_W[2]), (X0 - 0.02, DOOR_W[1], DOOR_W_RAW[2] + 0.01), PAINT, FRAME_COL, solid=True)

frames.mesh.box((DOOR_N_RAW[0] - 0.01, Y1 + 0.02, -0.01), (DOOR_N[0], 2.79, DOOR_N_RAW[2] + 0.015), PAINT, FRAME_COL, solid=True)
frames.mesh.box((DOOR_N[1], Y1 + 0.02, -0.01), (DOOR_N_RAW[1] + 0.01, 2.79, DOOR_N_RAW[2] + 0.015), PAINT, FRAME_COL, solid=True)
frames.mesh.box((DOOR_N[0], Y1 + 0.02, DOOR_N[2]), (DOOR_N[1], 2.79, DOOR_N_RAW[2] + 0.015), PAINT, FRAME_COL, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

west_door = p.door('shop_narrow', (-13.21, DOOR_W_C - 0.475, F), 90)
north_door = p.door('shop_narrow', (DOOR_N_C - 0.475, 2.66, F), 0)

# Exterior sign mounted cleanly on the west stone wall right above the main door
_sw, _sh, _sd = 1.44, 0.34, 0.03
_sv = np.array([
    [-_sd, -_sw / 2, 2.16], [-_sd, _sw / 2, 2.16], [-_sd, _sw / 2, 2.16 + _sh], [-_sd, -_sw / 2, 2.16 + _sh],
    [0.005, -_sw / 2, 2.16], [0.005, _sw / 2, 2.16], [0.005, _sw / 2, 2.16 + _sh], [0.005, -_sw / 2, 2.16 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('mb_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FRAME_COL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-13.33, DOOR_W_C, F))

# The two courtyard elmwee_hism trees stay in their planters outside; their wide transparent foliage cards overlap the wall plane slightly.
p.explain('elmwee_hism from outside is in the room',
          'the two courtyard trees sit in their planters outside the north wall; only transparent corners of their wide foliage cards overlap the wall plane')

# ---------------------------------------------------------------------------------------------------- cut sw_block09
# Visual cuts stay tight to the wall face so the courtyard ground slab (concretemanky at z=0) is untouched;
# collision cuts reach past sw_block09's thicker outer collision box (x = -13.526, y = 2.985).
parts = []
vis_holes = [
    ((-13.35, DOOR_W_RAW[0], 0.002), (X0 + 0.01, DOOR_W_RAW[1], DOOR_W_RAW[2])),
    ((DOOR_N_RAW[0], Y1 - 0.01, 0.002), (DOOR_N_RAW[1], 2.80, DOOR_N_RAW[2])),
]
vis_holes += [((-13.35, a, SILL), (X0 + 0.01, b, HEAD)) for a, b in WEST_WINDOWS]
vis_holes += [((a, Y1 - 0.01, SILL), (b, 2.80, HEAD)) for a, b in NORTH_WINDOWS]

col_holes = [
    ((-13.62, DOOR_W_RAW[0], -0.05), (X0 + 0.01, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01)),
    ((DOOR_N_RAW[0], Y1 - 0.01, -0.05), (DOOR_N_RAW[1], 3.06, DOOR_N_RAW[2] + 0.01)),
]
col_holes += [((-13.62, a, SILL), (X0 + 0.01, b, HEAD)) for a, b in WEST_WINDOWS]
col_holes += [((a, Y1 - 0.01, SILL), (b, 3.06, HEAD)) for a, b in NORTH_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, 0.005), (X1 + 0.02, Y1 + 0.02, 3.85))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
STONE_UV = 0.25
parts.append(cut.frame((-13.328, DOOR_W_RAW[0], -0.01), (X0, DOOR_W_RAW[1], DOOR_W_RAW[2]), 0, 'sw_wall03', uv=STONE_UV))
parts.append(cut.frame((DOOR_N_RAW[0], Y1, -0.01), (DOOR_N_RAW[1], 2.781, DOOR_N_RAW[2]), 1, 'sw_wall03', uv=STONE_UV))
for a, b in WEST_WINDOWS:
    parts.append(cut.frame((-13.328, a, SILL), (X0, b, HEAD), 0, 'sw_wall03', uv=STONE_UV))
for a, b in NORTH_WINDOWS:
    parts.append(cut.frame((a, Y1, SILL), (b, 2.781, HEAD), 1, 'sw_wall03', uv=STONE_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=705.073, -506.983, 14.6398')  # sw_block09 occluder would hide the room in the game

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bread_loaf(mesh, cx, cy, z, length=0.26, width=0.14, height=0.10, colour=(196, 132, 68)):
    """A rustic scored artisan loaf of bread."""
    mesh.box((cx - length / 2, cy - width / 2, z), (cx + length / 2, cy + width / 2, z + height * 0.65), PAINT, colour, skip='z')
    mesh.box((cx - length * 0.44, cy - width * 0.42, z + height * 0.65), (cx + length * 0.44, cy + width * 0.42, z + height), PAINT,
             tuple(min(255, c + 16) for c in colour), skip='z')
    for dx in (-0.055, 0.0, 0.055):
        mesh.box((cx + dx - 0.01, cy - width * 0.36, z + height), (cx + dx + 0.01, cy + width * 0.36, z + height + 0.006),
                 PAINT, tuple(max(0, c - 42) for c in colour), skip='z')


def pie(mesh, cx, cy, z, r=0.125, crust=(208, 160, 96), filling=(148, 52, 54)):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.042), r, STEEL, (192, 196, 200), sides=10, end_radius=r * 1.06)
    mesh.rod((cx, cy, z + 0.042), (cx, cy, z + 0.056), r * 1.02, PAINT, crust, sides=10)
    mesh.rod((cx, cy, z + 0.056), (cx, cy, z + 0.062), r * 0.78, PAINT, filling, sides=10)


def cake(mesh, cx, cy, z, r=0.13, icing=(244, 236, 224), trim_c=(212, 118, 132)):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.012), r * 1.15, PAINT, (238, 236, 228), sides=10)
    mesh.rod((cx, cy, z + 0.012), (cx, cy, z + 0.11), r, PAINT, icing, sides=10)
    mesh.rod((cx, cy, z + 0.11), (cx, cy, z + 0.125), r * 0.92, PAINT, trim_c, sides=10)


def cafe_table(cx, cy, seed=0):
    """A real-size oak cafe table (0.80 x 0.80 m, 0.74 m high) with two chairs facing each other along y."""
    s = sets.Set(p, 'cafe table %d' % seed, (cx, cy, F), 270, seed)
    tm = s.mesh
    tm.box((-0.40, -0.40, 0.705), (0.40, 0.40, 0.745), WAINSCOT_T, (226, 202, 166))
    tm.box((-0.34, -0.34, 0.65), (0.34, 0.34, 0.705), PAINT, OAK_DARK)
    tm.rod((0, 0, 0.03), (0, 0, 0.65), 0.042, STEEL, (46, 48, 52), sides=8)
    tm.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), STEEL, (46, 48, 52))
    tm.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), STEEL, (46, 48, 52))
    tm.rod((-0.14, 0.18, 0.745), (-0.14, 0.18, 0.758), 0.105, PAINT, (244, 240, 232), sides=10)
    tm.rod((0.12, -0.18, 0.745), (0.12, -0.18, 0.758), 0.105, PAINT, (244, 240, 232), sides=10)
    tm.rod((-0.14, 0.18, 0.758), (-0.14, 0.18, 0.79), 0.052, PAINT, (192, 128, 64), sides=8)
    tm.rod((0.12, -0.18, 0.758), (0.12, -0.18, 0.79), 0.052, PAINT, (206, 152, 82), sides=8)
    tm.rod((0.22, 0.14, 0.745), (0.22, 0.14, 0.805), 0.035, PAINT, (92, 126, 144), sides=8)
    tm.solid((-0.40, -0.40, 0), (0.40, 0.40, 0.745))
    s.occupies((-0.40, -0.40, 0), (0.40, 0.40, 0.85))
    tm.make()
    sets.cup(p, (cx + 0.06, cy + 0.22, F + 0.745), 0, (242, 236, 224), mug=True, seed=seed)
    sets.cup(p, (cx - 0.08, cy - 0.22, F + 0.745), 180, (108, 142, 158), mug=True, seed=seed + 1)
    # Two wooden cafe chairs (1720 rest_chair, front is -y): 0.72 m from center keeps clear of tabletop box (zero clash!)
    prop(1720, cx, cy + 0.72, 270)
    prop(1720, cx, cy - 0.72, 90)


# ---------------------------------------------------------------------------------------------------- main oak counter & glass pastry case
# Counter runs N-S from y = -3.70 to +0.30, customer front at x = -9.05 (west), baker side at x = -8.31 (east)
# With facing = 180: Set local -y is west (customer), +y is east (baker), +x is SOUTH, -x is NORTH.
CTR_X, CTR_Y = -8.68, -1.70
cs = sets.Set(p, 'bakery counter', (CTR_X, CTR_Y, F), 180, 20)
cm = cs.mesh
cm.box((-2.0, -0.37, 0.0), (2.0, 0.35, 0.88), WAINSCOT_T, (216, 188, 148))
cm.box((-2.0, -0.38, 0.0), (2.0, -0.36, 0.11), PAINT, FRAME_COL)
for u in (-1.65, -0.85, -0.05, 0.75, 1.50):
    cm.box((u - 0.32, -0.385, 0.17), (u + 0.32, -0.365, 0.79), WAINSCOT_T, (186, 146, 102))
cm.box((-2.04, -0.41, 0.88), (2.04, 0.39, 0.93), WAINSCOT_T, (236, 214, 178))

# Glass pastry display case on the SOUTH half (local x = -0.35 to 1.92 -> building y = -1.35 down to -3.62)
CASE_X0, CASE_X1 = -0.35, 1.92
cm.box((CASE_X0, -0.37, 0.93), (CASE_X0 + 0.035, 0.34, 1.38), PAINT, OAK_DARK)
cm.box((CASE_X1 - 0.035, -0.37, 0.93), (CASE_X1, 0.34, 1.38), PAINT, OAK_DARK)
cm.box((CASE_X0, -0.37, 1.35), (CASE_X1, 0.24, 1.385), WAINSCOT_T, (216, 184, 138))
# Slim top rail + metal trays
for sz in (0.945, 1.14):
    cm.box((CASE_X0 + 0.04, -0.33, sz), (CASE_X1 - 0.04, 0.26, sz + 0.015), STEEL, (196, 200, 204))
# Baked goods on LOWER tray (z = 0.96)
for i, lx in enumerate((0.02, 0.42, 0.82)):
    bread_loaf(cm, lx, -0.05, 0.96, length=0.30, width=0.17, height=0.11, colour=(192 + i * 8, 128 + i * 6, 62))
for i, lx in enumerate((1.24, 1.62)):
    pie(cm, lx, -0.06, 0.96, r=0.14, filling=((148, 52, 54), (82, 56, 118))[i])
# Baked goods on UPPER tray (z = 1.155)
cake(cm, 0.06, -0.06, 1.155, r=0.13, icing=(244, 236, 224), trim_c=(212, 118, 132))
cake(cm, 0.48, -0.06, 1.155, r=0.125, icing=(108, 72, 48), trim_c=(228, 198, 146))
for lx in (0.86, 1.04, 1.22, 1.40, 1.58, 1.74):
    cm.rod((lx, -0.08, 1.155), (lx, -0.08, 1.20), 0.058, PAINT, (196, 136, 72), sides=8)
    cm.rod((lx, -0.08, 1.20), (lx, -0.08, 1.212), 0.042, PAINT, (244, 234, 208), sides=8)

# Checkout items on NORTH half (local x = -1.95 to -0.45 -> building y = +0.25 down to -1.25): bell, bakery bags, tip sign
cm.rod((-0.62, -0.18, 0.93), (-0.62, -0.18, 0.985), 0.05, STEEL, (214, 176, 86), sides=10)
cm.rod((-0.62, -0.18, 0.985), (-0.62, -0.18, 1.00), 0.015, STEEL, (224, 190, 96), sides=8)
for i in range(3):
    cm.box((-1.36 + i * 0.02, -0.22, 0.93 + i * 0.025), (-1.12 + i * 0.02, 0.06, 0.953 + i * 0.025), PAINT, (226, 206, 168))
cm.box((-0.78, -0.32, 0.93), (-0.46, -0.295, 1.10), PAINT, FRAME_COL,
       faces={'y': dict(texture='mb_tip', colour=(255, 255, 255), fit=True)})

cs.mesh.solid((-2.02, -0.40, 0), (2.02, 0.38, 0.93))
cs.mesh.solid((CASE_X0, -0.37, 0.93), (CASE_X1, 0.24, 1.385))
cs.occupies((-2.02, -0.40, 0), (2.02, 0.38, 1.40))
cs.mesh.make()

# Vertical clear front glass only (solid oak top canopy avoids horizontal see-through-floor warning)
cglass = sets.Set(p, 'pastry glass', (CTR_X, CTR_Y, F), 180, 21)
cglass.mesh.face([(CASE_X0 + 0.035, -0.37, 0.93), (CASE_X1 - 0.035, -0.37, 0.93),
                  (CASE_X1 - 0.035, -0.37, 1.35), (CASE_X0 + 0.035, -0.37, 1.35)],
                 (0, -1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cglass.mesh.make(glass=True)

# Vintage till (2369 keys at +y in model space -> facing 180 puts keys toward +x east / baker!)
prop(2369, CTR_X + 0.06, CTR_Y + 0.92, 180, z=F + 0.93, collide=False)
# Coffee brewer on the north end of the counter + small cup stack
prop(2500, CTR_X - 0.02, CTR_Y + 1.66, 180, z=F + 0.93, collide=False)
for k in range(3):
    sets.cup(p, (CTR_X - 0.25, CTR_Y + 1.36 + k * 0.09, F + 0.93), 180, (242, 238, 226), seed=30 + k)

# ---------------------------------------------------------------------------------------------------- east wall behind counter
sets.shelves(p, (X1, -1.95, F), 180, units=3, levels=4, height=2.05, goods=('bread', 'preserves', 'sweets'),
             frame=WAINSCOT_T, colour=(204, 170, 124), seed=41)
prop(2147, X1 - 0.44, -5.45, 180)
prop(1355, X1 - 0.30, 0.85, 180)
prop(1355, X1 - 0.30, 0.85, 180, z=F + 0.40)

# ---------------------------------------------------------------------------------------------------- south bakehouse (clear of W1!)
# Brick bread oven with REAL open hearth cavity (glowing embers visible!) and open firewood recess
oven = sets.Set(p, 'brick oven', (-10.55, Y0, F), 90, 50)
om = oven.mesh
# Base built around a real recessed log alcove (local x = -0.58..0.58, y = -0.88..-0.12, z = 0.0..0.72)
om.box((-1.0, -0.88, 0.0), (-0.58, -0.01, 0.86), BRICK_T, (238, 226, 212))          # left base pier
om.box((0.58, -0.88, 0.0), (1.0, -0.01, 0.86), BRICK_T, (238, 226, 212))            # right base pier
om.box((-0.58, -0.12, 0.0), (0.58, -0.01, 0.86), PAINT, (38, 30, 26))               # dark alcove back
om.box((-0.58, -0.88, 0.72), (0.58, -0.01, 0.86), BRICK_T, (236, 224, 210))         # lintel above logs
om.box((-0.58, -0.86, 0.0), (0.58, -0.12, 0.08), BRICK_T, (206, 194, 180))          # alcove floor
for lx in (-0.42, -0.22, -0.02, 0.18, 0.38):
    om.rod((lx, -0.78, 0.14), (lx, -0.16, 0.14), 0.058, WAINSCOT_T, (152, 108, 68), sides=7)
for lx in (-0.32, -0.12, 0.08, 0.28):
    om.rod((lx, -0.76, 0.24), (lx, -0.18, 0.24), 0.055, WAINSCOT_T, (138, 96, 60), sides=7)
om.box((-1.04, -0.92, 0.86), (1.04, -0.01, 0.94), STEEL, (108, 112, 118))           # iron hearth ledge

# Upper oven chamber built AROUND a real recessed dark hearth (local x = -0.56..0.56, y = -0.84..-0.24, z = 0.94..1.58)
om.box((-0.96, -0.84, 0.94), (-0.56, -0.01, 2.02), BRICK_T, (242, 228, 214))        # left oven wall
om.box((0.56, -0.84, 0.94), (0.96, -0.01, 2.02), BRICK_T, (242, 228, 214))          # right oven wall
om.box((-0.56, -0.24, 0.94), (0.56, -0.01, 2.02), PAINT, (30, 22, 20))              # dark hearth back
om.box((-0.96, -0.84, 1.58), (0.96, -0.01, 2.02), BRICK_T, (242, 228, 214))         # upper breast above hearth
om.box((-0.56, -0.84, 0.94), (0.56, -0.24, 1.00), PAINT, (46, 38, 34))              # hearth deck floor
# Glowing charcoal / wood embers visibly sitting on the hearth floor inside!
for ex, ey, er, col in (
    (-0.22, -0.44, 0.14, (226, 98, 28)), (0.04, -0.40, 0.16, (242, 128, 38)),
    (0.28, -0.46, 0.13, (210, 82, 24)), (-0.08, -0.54, 0.10, (192, 68, 22)),
):
    om.box((ex - er, ey - er * 0.7, 1.00), (ex + er, ey + er * 0.7, 1.06), PAINT, col, light=1.6)
om.rod((-0.34, -0.42, 1.08), (0.26, -0.36, 1.12), 0.036, WAINSCOT_T, (72, 46, 30), sides=6)  # charred fire log
# Cast-iron hearth frame around the opening
om.box((-0.60, -0.86, 0.94), (0.60, -0.81, 1.00), STEEL, (62, 64, 68))
om.box((-0.60, -0.86, 1.54), (0.60, -0.81, 1.60), STEEL, (62, 64, 68))
om.box((-0.60, -0.86, 1.00), (-0.54, -0.81, 1.54), STEEL, (62, 64, 68))
om.box((0.54, -0.86, 1.00), (0.60, -0.81, 1.54), STEEL, (62, 64, 68))
# Tapered brick chimney rising to the ceiling
om.box((-0.56, -0.66, 2.02), (0.56, -0.01, 2.52), BRICK_T, (236, 222, 208))
om.box((-0.34, -0.52, 2.52), (0.34, -0.01, H - F), BRICK_T, (230, 216, 202))
# Wooden baker's peel leaning cleanly beside the oven (no clipping!)
om.box((1.06, -0.46, 0.02), (1.30, -0.42, 0.34), WAINSCOT_T, (214, 180, 134))
om.rod((1.18, -0.44, 0.34), (1.16, -0.22, 1.88), 0.022, WAINSCOT_T, (206, 170, 124), sides=6)
om.solid((-1.04, -0.92, 0), (1.04, 0, 2.05))
oven.occupies((-1.04, -0.92, 0), (1.04, 0, H - F))
om.make()

# Stainless steel & slate-cabinet prep and sink counter (x = -9.48 to -7.12, y = -8.20 to -7.42)
prep = sets.Set(p, 'prep counter', (-8.30, Y0, F), 90, 51)
pm = prep.mesh
pm.box((-1.15, -0.74, 0.0), (1.15, -0.02, 0.86), PAINT, (74, 102, 120))           # warm slate-blue base cabinet
pm.box((-1.16, -0.76, 0.0), (1.16, -0.73, 0.10), PAINT, FRAME_COL)                # kickplate
for dx in (-0.74, -0.02, 0.66):
    pm.box((dx - 0.30, -0.755, 0.16), (dx + 0.30, -0.735, 0.78), PAINT, (90, 120, 138))
    pm.box((dx + 0.18, -0.77, 0.44), (dx + 0.21, -0.75, 0.60), STEEL, (204, 208, 212))  # vertical chrome pull
pm.box((-1.18, -0.78, 0.86), (1.18, -0.02, 0.90), STEEL, (192, 196, 200))
pm.box((-1.18, -0.06, 0.90), (1.18, -0.02, 1.04), STEEL, (192, 196, 200))
# Visible sink basin with drain + dish sponge
pm.box((0.26, -0.60, 0.90), (0.86, -0.18, 0.912), STEEL, (98, 104, 112))
pm.rod((0.56, -0.39, 0.912), (0.56, -0.39, 0.918), 0.04, STEEL, (42, 44, 48), sides=8)
pm.box((0.92, -0.44, 0.90), (1.02, -0.34, 0.94), PAINT, (230, 198, 72))
# Cutting board, dough ball & mixing bowl on the left half
pm.box((-0.92, -0.62, 0.90), (-0.40, -0.24, 0.93), WAINSCOT_T, (218, 184, 136))
pm.rod((-0.66, -0.43, 0.93), (-0.66, -0.43, 0.99), 0.11, PAINT, (238, 224, 194), sides=8)
pm.vessel((-0.14, -0.40, 0.90), 0.14, 0.13, 0.015, 0.09, (226, 224, 214), (242, 238, 226))
# Wall shelf above the prep counter with jars, canisters & stacked pans
pm.box((-1.05, -0.30, 1.62), (1.05, -0.02, 1.66), WAINSCOT_T, (210, 174, 128))
for bx in (-0.82, 0.82):
    pm.box((bx - 0.03, -0.26, 1.48), (bx + 0.03, -0.02, 1.62), STEEL, (70, 74, 80))
for cx, h, col in ((-0.78, 0.20, (232, 226, 210)), (-0.52, 0.17, (198, 92, 68)), (-0.28, 0.22, (112, 146, 162))):
    pm.rod((cx, -0.15, 1.66), (cx, -0.15, 1.66 + h), 0.07, PAINT, col, sides=10)
    pm.rod((cx, -0.15, 1.66 + h), (cx, -0.15, 1.66 + h + 0.02), 0.075, STEEL, (196, 200, 204), sides=10)
for px in (0.18, 0.56):
    pm.box((px - 0.16, -0.25, 1.66), (px + 0.16, -0.06, 1.72), STEEL, (194, 198, 202))
pm.solid((-1.18, -0.78, 0), (1.18, 0, 0.90))
prep.occupies((-1.18, -0.78, 0), (1.18, 0, 1.90))
pm.make()
sets.tap(p, (-8.86, Y0 + 0.16, F + 0.90), 90, seed=52)

# Wooden pallet with stacked burlap flour sacks in south-west corner (clear of W1 at -6.945!)
sacks = sets.Set(p, 'flour sacks', (-12.32, Y0, F), 90, 53)
sm = sacks.mesh
sm.box((-0.68, -0.68, 0.0), (0.68, -0.04, 0.10), WAINSCOT_T, (176, 138, 96))
for row, z in enumerate((0.10, 0.34, 0.58)):
    for sx in (-0.34, 0.32):
        off = 0.04 if row % 2 else -0.02
        sm.box((sx - 0.28 + off, -0.62, z), (sx + 0.28 + off, -0.10, z + 0.23), SACK_T, (255, 255, 255), fit=True)
sm.solid((-0.68, -0.68, 0), (0.68, 0, 0.82))
sacks.occupies((-0.68, -0.68, 0), (0.68, 0, 0.90))
sm.make()

# Baker's oak work island (x = -9.45, y = -5.75; wide clear aisles all around!)
island = sets.Set(p, 'work island', (-9.45, -5.75, F), 270, 54)
im = island.mesh
im.box((-0.64, -0.36, 0.82), (0.64, 0.36, 0.88), WAINSCOT_T, (232, 208, 170))
for lx in (-0.58, 0.52):
    for ly in (-0.30, 0.24):
        im.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.82), PAINT, OAK_DARK)
im.box((-0.56, -0.28, 0.22), (0.56, 0.28, 0.25), WAINSCOT_T, (206, 174, 130))
im.box((-0.52, -0.22, 0.88), (0.14, 0.22, 0.90), STEEL, (164, 168, 174))
bread_loaf(im, -0.34, -0.08, 0.90, length=0.26, width=0.14, height=0.095)
bread_loaf(im, -0.34, 0.10, 0.90, length=0.26, width=0.14, height=0.095, colour=(184, 118, 54))
bread_loaf(im, -0.02, 0.0, 0.90, length=0.24, width=0.14, height=0.095, colour=(206, 146, 78))
im.rod((0.26, -0.14, 0.905), (0.26, 0.16, 0.905), 0.028, WAINSCOT_T, (218, 186, 138), sides=8)
im.rod((0.46, -0.16, 0.88), (0.46, -0.16, 1.04), 0.075, STEEL, (214, 218, 222), sides=10)
im.solid((-0.64, -0.36, 0), (0.64, 0.36, 0.88))
island.occupies((-0.64, -0.36, 0), (0.64, 0.36, 1.06))
im.make()

# ---------------------------------------------------------------------------------------------------- sunny cafe seating
TABLE_1 = (-11.78, 0.32)
cafe_table(*TABLE_1, seed=60)
TABLE_2 = (-11.78, -5.70)
cafe_table(*TABLE_2, seed=64)

prop(2253, -12.72, 2.15, 0)
prop(2253, -7.12, 2.15, 270)

# ---------------------------------------------------------------------------------------------------- signs, map, calendar, mats
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X1 - 0.005, -1.95, 2.66, 180, MENU_T, 1.48, 0.74, 'menu')
hang(X1 - 0.005, 0.85, 2.55, 180, 'mb_bread', 1.38, 0.34, 'bread_sign')
hang(-10.55, Y0 + 0.68, 2.30, 90, 'mb_oven', 0.96, 0.24, 'oven_sign')
hang(X0 + 0.005, -3.88, 1.62, 0, 'mb_hours', 0.44, 0.44, 'hours')
hang(X0 + 0.005, -1.65, 1.62, 0, 'mb_notice', 0.46, 0.46, 'notice', tilt=-2)
hang(X1 - 0.005, -4.35, 1.65, 180, CAL_T, 0.54, 0.54, 'calendar')
sets.picture(p, (X1, 0.85, F), 180, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=1.05, height=0.78, z=1.78, mount=0.035, frame=OAK_DARK)

mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(-13.06, DOOR_W_C - 0.52, F + 0.005), (-12.22, DOOR_W_C - 0.52, F + 0.005),
                (-12.22, DOOR_W_C + 0.52, F + 0.005), (-13.06, DOOR_W_C + 0.52, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_N_C - 0.52, 1.72, F + 0.005), (DOOR_N_C + 0.52, 1.72, F + 0.005),
                (DOOR_N_C + 0.52, 2.50, F + 0.005), (DOOR_N_C - 0.52, 2.50, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

sets.ceiling_lamps(p, (-10.10, -1.65, F), 270, H - F, rows=2, columns=2, spacing=(2.9, 3.6), style='shade', colour=(255, 240, 206))
sets.ceiling_lamps(p, (-10.10, -6.10, F), 270, H - F, rows=1, columns=2, spacing=(3.0, 2.2), style='shade', colour=(255, 236, 198))

# ---------------------------------------------------------------------------------------------------- people (3 locals)
CLERK = (-7.75, -0.78)
PAY = (-9.65, -0.78)
NODES = [
    (-14.9, DOOR_W_C), (-12.3, DOOR_W_C), (-10.5, DOOR_W_C), (-10.0, -0.78),
    (-10.0, 1.25), (DOOR_N_C, 1.70), (-10.5, -4.40), (-9.65, -0.78), (-9.85, -3.55),
]
LINKS = '1-2,2-3,3-4,4-5,5-6,3-7,4-8,3-9,9-7'
EXITS = [(-14.9, -15.5), (-14.9, -17.5)]
SPOTS = [(8, 270), (9, 270), (5, 0), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.VillageDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.VillageDillimore]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=196, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=8, %.0f
''' % (box, ANGLE % 360, node(-10.0, -2.5), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

CROWD = [
    (158, (TABLE_1[0], TABLE_1[1] + 0.72 - 0.50), 180, 'PED, SEAT_idle'),
    (198, (-9.65, -2.35), 270, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.VillageDillimore]\nRadius=45\nCenter=%s\n' % node(-10.0, -2.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-15.0, DOOR_W_C, 0.4)
p.opening((-13.328, DOOR_W[0], F), (X0, DOOR_W[1], DOOR_W[2]), axis=0)
p.opening((DOOR_N[0], Y1, F), (DOOR_N[1], 2.781, DOOR_N[2]), axis=1)
for a, b in WEST_WINDOWS:
    p.opening((-13.328, a, SILL), (X0, b, HEAD), axis=0)
for a, b in NORTH_WINDOWS:
    p.opening((a, Y1, SILL), (b, 2.781, HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'west door inside': (-12.3, DOOR_W_C),
    'north door inside': (DOOR_N_C, 1.65),
    'courtyard outside': (DOOR_N_C, 4.10),
    'counter checkout': PAY,
    'pastry case': (-9.75, -2.45),
    'behind counter': CLERK,
    'bread shelves': (-7.75, -2.20),
    'table 1': (-10.95, 0.32),
    'table 2': (-10.95, -5.70),
    'oven front': (-10.55, -6.70),
    'prep sink': (-8.30, -6.75),
    'flour sacks': (-11.90, -6.85),
    'work island': (-9.45, -4.70),
}.items()}

EYES = [local(*q) for q in (
    (-12.3, DOOR_W_C, 1.65), (DOOR_N_C, 1.65, 1.65), (-10.3, -1.8, 1.65), (-10.3, 0.8, 1.65),
    (-10.3, -4.4, 1.65), (-11.7, -3.5, 1.65), (-11.7, -6.5, 1.65), (-8.5, -6.5, 1.65),
    (-7.7, -1.6, 1.65), (-7.7, -3.8, 1.65), (-7.9, 1.3, 1.65), (-12.2, 1.3, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-25.5, -2.6, 2.2), (-13.0, -2.6, 1.8), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-9.95, -2.85, 16.5), (-9.95, -2.82, 0.0), (1280, 800), 50, cut=B.position[2] + 2.85)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-12.65, -2.65, 1.68), (-7.60, -1.40, 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-11.85, 2.15, 1.72), (-9.10, -5.80, 1.05), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    courtyard = look((-10.0, 12.0, 2.2), (-10.0, 2.7, 1.8), (1280, 800), 62)
    courtyard.save(os.path.join(folder, 'courtyard.png'))
    bakehouse = look((-11.8, -3.6, 1.65), (-9.5, -7.8, 1.15), (1280, 800), 78)
    bakehouse.save(os.path.join(folder, 'bakehouse.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    for thing in p.things():
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
    folder = p.save()
    print(folder)
    pictures_out()
