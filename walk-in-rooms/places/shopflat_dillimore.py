"""Dillimore Tailor & Press: the middle grey-brick unit of sw_shopflat06 on the main street (665, -638).

A 1992 small-town tailor, alterations workshop, and dry cleaners with warm strip parquet floors, ivory plaster walls
with deep forest-green beadboard wainscoting, a 4.55 m picture window with a low walnut display plinth and dress form,
a paneled walnut service counter with vintage cash register, claim tickets, kraft parcels, and a desk phone,
two wall-mounted garment rails packed with pressed shirts, jackets, and dry-cleaning bags, rolled wool & plaid fabric
bolt shelving, a tailor's cutting table with pinned cloth and pattern sheets, a sewing desk with a sewing machine and
thread spool rack, an ironing board with steam iron, a curtained fitting nook with a real full-length mirror and
wooden stool, and a quiet north waiting corner with two chairs and magazines.

The street door and the wide four-pane picture window are real and cut cleanly to match the outside of sw_shopflat06.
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

p = Place('ShopFlatDillimore', 'sw_shopflat06', (665, -638), 101240, shared=True)
B = p.building


def local(*q):
    return p.world(np.atleast_2d(q))[0]


# Frame of sw_shopflat06 (aligned with world axes, angle = 0.0):
# Middle grey-brick unit (sw_brewbrick01): outer wall at x = 6.453, piers y = -3.992 to 4.625.
# Flat concrete sidewalk outside is at local z = -4.500 (world z = 15.336).
# Concrete overhang canopy is at z = -0.500..-0.258 (extends to x = 8.805).
# Room inner faces slightly clear of cut box so zero z-fighting with sw_shopflat06 brick piers
F, H = -4.48, -1.16                  # 2 cm step from sidewalk -4.50; 3.32 m ceiling under canopy -0.50
X0, X1 = -0.22, 6.16                 # 6.38 m deep room (closed back well before west apartment wall)
Y0, Y1 = -3.96, 4.58                 # 8.54 m wide room inside the two brick piers

# Exact painted door and window bounds measured from sw_shopflat06:
DOOR_RAW = (2.344, 3.562, -2.102)    # sw_door18 at x = 5.953, outer reveal from 5.953 to 6.453
DOOR_C = (DOOR_RAW[0] + DOOR_RAW[1]) / 2.0  # 2.953
DOOR = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

WIN_Y0, WIN_Y1 = -2.961, 1.586       # sw_wind15: 4.547 m wide four-pane street window at x = 6.258
SILL, HEAD = -3.898, -1.508          # sill 0.582 m above floor, height 2.390 m
WIN_GLASS = 6.32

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
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 220)
GOLD = (228, 194, 118)
INK = (36, 32, 28)
FOREST = (42, 78, 62)                # heritage tailor shop green
FOREST_LIGHT = (68, 108, 88)
FOREST_DARK = (30, 56, 44)
WALNUT = (118, 78, 46)
WALNUT_LIGHT = (162, 116, 72)
BURGUNDY = (128, 44, 48)
NAVY = (42, 56, 86)
BRASS = (196, 158, 74)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Warm honey-walnut strip parquet floor (clearly wood, never looks like dirt)
rng = np.random.RandomState(21)
fl_arr = np.zeros((128, 128, 3), dtype=float)
for row in range(8):
    y0, y1 = row * 16, row * 16 + 16
    off = (row % 2) * 32
    for col in range(-1, 3):
        x0 = max(0, col * 64 + off)
        x1 = min(128, col * 64 + off + 64)
        if x1 <= x0:
            continue
        base = np.array([172, 130, 86], dtype=float) + rng.uniform(-12, 12)
        base[0] += rng.uniform(-4, 6)
        fl_arr[y0:y1, x0:x1] = base
        fl_arr[y0:y0 + 1, x0:x1] -= 32
        if x0 > 0:
            fl_arr[y0:y1, x0:x0 + 1] -= 28
fl_arr += rng.normal(0, 3.2, (128, 128, 1))
FLOOR_T = p.texture('dt_parquet', Image.fromarray(np.clip(fl_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm ivory plaster paint
paint = np.random.RandomState(22).normal(239, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('dt_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Forest-green painted beadboard wainscoting
rng_w = np.random.RandomState(23)
wb = np.zeros((128, 128, 3), dtype=float)
wb[:, :] = (66, 102, 84)
for x in range(0, 128, 16):
    wb[:, x:x + 16] += rng_w.uniform(-4, 4)
    wb[:, x:x + 1] -= 24
    wb[:, x + 1:x + 2] += 10
wb += rng_w.normal(0, 2.2, (128, 128, 1))
WAINSCOT_T = p.texture('dt_beadbd', Image.fromarray(np.clip(wb, 0, 255).astype(np.uint8)), plain=True)

# Warm walnut woodgrain for counters, shelves, tables, and display plinth
rng_o = np.random.RandomState(24)
oak = np.zeros((128, 128, 3), dtype=float)
oak[:, :] = (146, 100, 62)
for y in range(128):
    oak[y, :] += math.sin(y * 0.28) * 6 + rng_o.uniform(-4, 4)
oak += rng_o.normal(0, 3, (128, 128, 1))
WALNUT_T = p.texture('dt_walnut', Image.fromarray(np.clip(oak, 0, 255).astype(np.uint8)), plain=True)

# Classic tartan / plaid wool cloth texture for cutting table
plaid = Image.new('RGB', (128, 128), (44, 64, 92))
dp = ImageDraw.Draw(plaid)
for k in range(0, 128, 32):
    dp.rectangle((k, 0, k + 10, 127), fill=(68, 96, 122))
    dp.rectangle((0, k, 127, k + 10), fill=(68, 96, 122))
    dp.line((k + 22, 0, k + 22, 127), fill=(198, 62, 56), width=2)
    dp.line((0, k + 22, 127, k + 22), fill=(198, 62, 56), width=2)
    dp.line((k + 5, 0, k + 5, 127), fill=(228, 214, 178), width=1)
    dp.line((0, k + 5, 127, k + 5), fill=(228, 214, 178), width=1)
PLAID_T = p.texture('dt_plaid', plaid, plain=True)

# Ribbed dark forest-green doormat
mat = Image.new('RGB', (64, 64), (42, 66, 54))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(28, 44, 36))
MAT_T = p.texture('dt_mat', mat, plain=True)

# Classic cream & navy tailor price board
menu = Image.new('RGB', (512, 256), FOREST_DARK)
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=GOLD, width=5)
dmu.rectangle((16, 16, 495, 239), outline=(112, 148, 128), width=2)
dmu.text((256, 38), 'PRESSING & ALTERATIONS', font=font(24, 'georgiab'), fill=GOLD, anchor='mm')
dmu.line((44, 58, 468, 58), fill=GOLD, width=2)
price_rows = [
    ('Laundered Dress Shirt', '$2.00'),
    ('Pressed Trousers / Slacks', '$3.50'),
    ('Two-Piece Suit', '$7.50'),
    ('Overcoat or Jacket', '$9.00'),
    ('Hem Trousers or Skirt', '$5.00'),
    ('Patch, Zip or Take-In', '$4.00+'),
]
for i, (label, price) in enumerate(price_rows):
    y = 82 + i * 24
    dmu.text((48, y), label, font=font(19, 'arialbd'), fill=CREAM, anchor='lm')
    dmu.text((464, y), price, font=font(19, 'arialbd'), fill=GOLD, anchor='rm')
dmu.text((256, 224), 'Ready next afternoon  -  Same-day pressing on request', font=font(13, 'arial'), fill=(200, 214, 204), anchor='mm')
PRICE_T = p.texture('dt_prices', menu)

# Clean September 1992 wall calendar (September 1, 1992 was a Tuesday -> index 2)
cal = Image.new('RGB', (256, 256), (242, 238, 228))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=FOREST)
dc.text((128, 30), 'DILLIMORE', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'SEPTEMBER 1992', font=font(17, 'arialbd'), fill=GOLD, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BURGUNDY if i == 0 else FOREST, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 2:
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BURGUNDY, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=WALNUT, width=4)
CAL_T = p.texture('dt_calendar', cal)

# Exterior & interior signs
sign('dt_ext_sign', (1024, 256), FOREST_DARK, [
    (0.39, 'DILLIMORE TAILOR & PRESS', .36, CREAM),
    (0.76, 'DRY CLEANING  -  ALTERATIONS  -  FINE MENDING', .20, GOLD),
], border=GOLD, face='arialbd')
sign('dt_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, FOREST),
    (0.42, 'Tue - Fri  8 - 6', .11, INK),
    (0.57, 'Saturday  9 - 3', .11, INK),
    (0.72, 'Sun - Mon  Closed', .10, BURGUNDY),
    (0.87, 'Drop box at rear', .09, FOREST),
], border=FOREST, face='arialbd')
sign('dt_display', (512, 128), CREAM, [
    (0.36, 'ALTERATIONS & PRESSING', .28, FOREST_DARK),
    (0.70, 'Measured while you wait', .20, WALNUT),
], border=FOREST, face='georgiab')
# The ONE small joke in the whole shop:
sign('dt_sock', (256, 128), CREAM, [
    (0.24, 'LOST & FOUND', .20, BURGUNDY),
    (0.52, 'One left argyle sock.', .14, INK),
    (0.76, '"The good one." - Ask Margie', .12, FOREST_DARK),
], border=WALNUT, face='arialbd')
sign('dt_fitting', (256, 128), FOREST, [(0.5, 'FITTING ROOM', .42, CREAM)], border=GOLD, face='georgiab')
sign('dt_fabrics', (512, 128), FOREST_DARK, [(0.5, 'WOOLS, COTTON & NOTIONS', .42, GOLD)], border=GOLD, face='georgiab')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = ((F, F + 1.05, WAINSCOT_T, 1.2, (238, 240, 236)), (F + 1.05, H, PAINT, 1.0, (246, 242, 230)))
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
    # Walnut dado rail, deep forest skirting board, and warm cream cornice
    for z0, z1, col, thick in (
        (F + 1.03, F + 1.09, WALNUT, 0.025),
        (F, F + 0.11, FOREST_DARK, 0.022),
        (H - 0.08, H, (226, 222, 210), 0.025),
    ):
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


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.05)
# Doorway threshold out to the outer wall plane so zero slit shows between floor and sidewalk
flat(X1, DOOR_RAW[0], 6.46, DOOR_RAW[1], F, True, FLOOR_T, 1.05)
flat(X0, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.2, light=1.18)
m.solid((X0 - 0.12, Y0 - 0.12, F - 0.14), (6.46, Y1 + 0.12, F))

east_holes = [(DOOR[0], DOOR[1], F, DOOR[2]), (WIN_Y0, WIN_Y1, SILL, HEAD)]
wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, Y1, 1)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_shop_window(y0, y1, z0, z1, pane_x, inner_x, panes=4):
    def box(u0, u1, w0, w1, deep=0.036, at=pane_x, colour=FOREST_DARK):
        frames.mesh.box((at - deep, u0, w0), (at + deep, u1, w1), PAINT, colour)

    # Inset slightly inside sw_shopflat06's cut brick frame so zero faces lie in the same plane
    iy0, iy1, iz0, iz1 = y0 + 0.012, y1 - 0.012, z0 + 0.012, z1 - 0.012
    box(iy0, iy1, iz0, iz0 + 0.048)
    box(iy0, iy1, iz1 - 0.048, iz1)
    box(iy0, iy0 + 0.048, iz0, iz1)
    box(iy1 - 0.048, iy1, iz0, iz1)
    step = (iy1 - iy0) / panes
    for i in range(1, panes):
        my = iy0 + i * step
        box(my - 0.024, my + 0.024, iz0, iz1, deep=0.032)
    q = [(pane_x, iy0, iz0), (pane_x, iy1, iz0), (pane_x, iy1, iz1), (pane_x, iy0, iz1)]
    glass.mesh.face(q, (-1, 0, 0), 'a51_glass', (214, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((pane_x - 0.02, iy0, iz0), (pane_x + 0.02, iy1, iz1))
    # Warm walnut interior windowsill capping the wall reveal
    frames.mesh.box((inner_x - 0.04, y0 - 0.03, z0 - 0.04), (pane_x + 0.035, y1 + 0.03, z0 + 0.016), WALNUT_T, (226, 204, 174))


build_shop_window(WIN_Y0, WIN_Y1, SILL, HEAD, WIN_GLASS, X1, panes=4)

# Painted deep forest-green door jamb panels filling the exact difference between sw_door18 (1.218 x 2.398) and the 0.89 x 2.07 door leaf
# Starts inside the room wall reveal (X1 - 0.02) and runs cleanly to outer reveal (6.45) to seal all slits
JAMB_COL = (28, 56, 42)
frames.mesh.box((X1 - 0.02, DOOR_RAW[0] - 0.02, -4.50), (6.445, DOOR[0], DOOR_RAW[2] + 0.03), PAINT, JAMB_COL, solid=True)
frames.mesh.box((X1 - 0.02, DOOR[1], -4.50), (6.445, DOOR_RAW[1] + 0.02, DOOR_RAW[2] + 0.03), PAINT, JAMB_COL, solid=True)
frames.mesh.box((X1 - 0.02, DOOR[0] - 0.02, DOOR[2]), (6.445, DOOR[1] + 0.02, DOOR_RAW[2] + 0.03), PAINT, JAMB_COL, solid=True)
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging glass shop door (hinge at south jamb y = DOOR_C - 0.475, runs along +y toward north jamb)
street_door = p.door('shop_narrow', (6.31, DOOR_C - 0.475, F), 90)

# Exterior fascia signboard mounted on the grey brick wall under the canopy overhang (z = -1.35..-0.65)
_sw, _sh, _sd = 5.80, 0.72, 0.04
_sv = np.array([
    [_sd, -_sw / 2, -_sh / 2], [_sd, _sw / 2, -_sh / 2], [_sd, _sw / 2, _sh / 2], [_sd, -_sw / 2, _sh / 2],
    [-0.005, -_sw / 2, -_sh / 2], [-0.005, _sw / 2, -_sh / 2], [-0.005, _sw / 2, _sh / 2], [-0.005, -_sw / 2, _sh / 2],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('dt_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FOREST_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (6.46, 0.45, -1.02))

# ---------------------------------------------------------------------------------------------------- cut sw_shopflat06
parts = []
vis_holes = [
    ((5.93, DOOR_RAW[0], -4.505), (6.48, DOOR_RAW[1], DOOR_RAW[2] + 0.005)),
    ((6.16, WIN_Y0, SILL), (6.48, WIN_Y1, HEAD)),
]
col_holes = [
    ((5.85, DOOR_RAW[0], -4.55), (6.68, DOOR_RAW[1], DOOR_RAW[2] + 0.01)),
    ((6.10, WIN_Y0, SILL), (6.68, WIN_Y1, HEAD)),
]
ROOM = ((X0 - 0.04, Y0 - 0.04, -4.495), (X1 + 0.04, Y1 + 0.04, -0.60))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
BRICK_UV = 0.25
parts.append(cut.frame((5.953, DOOR_RAW[0], -4.50), (6.453, DOOR_RAW[1], DOOR_RAW[2]), 0, 'sw_brewbrick01', uv=BRICK_UV))
parts.append(cut.frame((6.258, WIN_Y0, SILL), (6.453, WIN_Y1, HEAD), 0, 'sw_brewbrick01', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=664.979, -637.796, 14.6398')  # occluLA.ipl occluder covers sw_shopflat06

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def folded_stack(mesh, cx, cy, z, width=0.28, depth=0.22, colours=((240, 238, 232), (126, 166, 198), (196, 206, 188))):
    """A neat stack of folded dress shirts/sweaters."""
    hz = z
    for i, col in enumerate(colours):
        dx = (i % 2) * 0.008 - 0.004
        mesh.box((cx - width / 2 + dx, cy - depth / 2, hz), (cx + width / 2 + dx, cy + depth / 2, hz + 0.045), PAINT, col)
        hz += 0.045
    return hz


def hanging_garment(mesh, x, y, rod_z, colour, length=0.72, width=0.44, bagged=False):
    """A shirt/jacket/coat hanging from a chrome pipe rail running along local x."""
    # Wire hanger hook + sloped shoulders
    mesh.rod((x, y, rod_z + 0.01), (x, y, rod_z - 0.09), 0.006, STEEL, (196, 200, 204), sides=6)
    mesh.rod((x - width * 0.36, y, rod_z - 0.14), (x, y, rod_z - 0.08), 0.008, STEEL, (196, 200, 204), sides=6)
    mesh.rod((x + width * 0.36, y, rod_z - 0.14), (x, y, rod_z - 0.08), 0.008, STEEL, (196, 200, 204), sides=6)
    # Garment torso (slightly tapered thin volume, crisp folded silhouette)
    if bagged:
        bag_col = tuple(min(255, int(c * 0.55 + 232 * 0.45)) for c in colour)
        mesh.box((x - width * 0.50, y - 0.032, rod_z - 0.14 - length), (x + width * 0.50, y + 0.032, rod_z - 0.11), PAINT, bag_col)
        # Small cream paper claim ticket at the collar
        mesh.box((x - 0.025, y - 0.042, rod_z - 0.22), (x + 0.025, y - 0.032, rod_z - 0.14), PAINT, (242, 232, 198))
    else:
        mesh.box((x - width * 0.48, y - 0.034, rod_z - 0.14 - length), (x + width * 0.48, y + 0.034, rod_z - 0.13), PAINT, colour)
        mesh.box((x - width * 0.16, y - 0.038, rod_z - 0.18), (x + width * 0.16, y + 0.038, rod_z - 0.12), PAINT,
                 tuple(max(0, c - 30) for c in colour))


# ---------------------------------------------------------------------------------------------------- 1. Window display plinth (low, keeps glass completely clear!)
# Building y = -2.75..+1.35 (4.10 m long), x = 5.48..6.16 (0.68 m deep), height = 0.36 m (well below sill 0.582 m)
# In sets.Set, local -y goes INTO the room (west here for facing=180).
plinth = sets.Set(p, 'window display plinth', (X1, -0.70, F), 180, 10)
wpm = plinth.mesh
wpm.box((-2.05, -0.68, 0.0), (2.05, -0.01, 0.32), WALNUT_T, (216, 192, 158))
wpm.box((-2.06, -0.69, 0.0), (2.06, 0.0, 0.07), PAINT, FOREST_DARK)
wpm.box((-2.08, -0.70, 0.32), (2.08, 0.0, 0.36), WALNUT_T, (238, 218, 186))
# Folded shirt & knit stacks along the sunlit plinth (all low so view straight into the shop is wide open!)
folded_stack(wpm, -1.25, -0.34, 0.36, colours=((240, 238, 232), (104, 144, 178), (226, 212, 186)))
folded_stack(wpm, -0.72, -0.38, 0.36, colours=((138, 52, 56), (232, 224, 206), (62, 86, 74)))
folded_stack(wpm, 0.25, -0.34, 0.36, colours=((68, 92, 128), (192, 182, 162), (242, 240, 234)))
folded_stack(wpm, 0.85, -0.36, 0.36, colours=((186, 146, 92), (76, 96, 82), (236, 230, 214)))
# Wooden display sign card visible from the street (+x outside -> add face directly facing +y in this set!)
wpm.box((-0.44, -0.22, 0.36), (0.04, -0.19, 0.56), PAINT, FOREST_DARK)
wpm.face([(-0.44, -0.188, 0.36), (0.04, -0.188, 0.36), (0.04, -0.188, 0.56), (-0.44, -0.188, 0.56)],
         (0, 1, 0), 'dt_display', (255, 255, 255), uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
wpm.face([(0.04, -0.222, 0.36), (-0.44, -0.222, 0.36), (-0.44, -0.222, 0.56), (0.04, -0.222, 0.56)],
         (0, -1, 0), 'dt_display', (255, 255, 255), uv=[(1, 1), (0, 1), (0, 0), (1, 0)])
# Two wooden hat stands with classic felt fedoras
for hx, band_col in ((-0.28, BURGUNDY), (1.28, FOREST)):
    wpm.rod((hx, -0.36, 0.36), (hx, -0.36, 0.56), 0.016, WALNUT_T, (206, 170, 128), sides=8)
    wpm.rod((hx, -0.36, 0.56), (hx, -0.36, 0.58), 0.145, PAINT, (84, 72, 60), sides=12)   # brim
    wpm.rod((hx, -0.36, 0.58), (hx, -0.36, 0.61), 0.092, PAINT, band_col, sides=12)       # ribbon band
    wpm.rod((hx, -0.36, 0.61), (hx, -0.36, 0.70), 0.088, PAINT, (92, 78, 66), sides=12)   # crown
# Tailor's dress form at the south end (local +x -> building south y = -2.35, clear of central sightline)
dfx, dfy = 1.66, -0.34
wpm.rod((dfx, dfy, 0.36), (dfx, dfy, 0.40), 0.16, STEEL, (68, 70, 74), sides=10)        # cast-iron base
wpm.rod((dfx, dfy, 0.40), (dfx, dfy, 1.02), 0.022, STEEL, (192, 196, 200), sides=8)     # stand pole
wpm.box((dfx - 0.16, dfy - 0.10, 1.02), (dfx + 0.16, dfy + 0.10, 1.50), PAINT, NAVY)    # tailored navy jacket torso
wpm.box((dfx - 0.05, dfy - 0.105, 1.06), (dfx + 0.05, dfy + 0.105, 1.50), PAINT, (242, 238, 228))  # crisp white shirt front
wpm.rod((dfx, dfy, 1.50), (dfx, dfy, 1.58), 0.055, PAINT, (218, 198, 168), sides=10)    # linen neck cap
# Bright yellow tailor's measuring tape draped around the neck
wpm.box((dfx - 0.08, dfy - 0.112, 1.24), (dfx - 0.055, dfy + 0.112, 1.51), PAINT, (236, 204, 64))
wpm.solid((-2.06, -0.69, 0.0), (2.06, 0.0, 0.36))
wpm.solid((dfx - 0.18, dfy - 0.14, 0.36), (dfx + 0.18, dfy + 0.14, 1.58))
plinth.occupies((-2.06, -0.70, 0.0), (2.06, 0.0, 1.60))
wpm.make()

# ---------------------------------------------------------------------------------------------------- 2. Main service counter
# Centered at (3.05, 0.25), facing = 0 -> customer front (-y) faces EAST (+x), clerk side (+y) faces WEST (-x)
# Local +x points SOUTH, local -x points NORTH. Length 3.30 m (building y = -1.40..+1.90), depth 0.76 m (x = 2.67..3.43).
CTR_X, CTR_Y = 3.05, 0.25
cs = sets.Set(p, 'service counter', (CTR_X, CTR_Y, F), 0, 20)
cm = cs.mesh
cm.box((-1.65, -0.36, 0.0), (1.65, 0.36, 0.88), WALNUT_T, (210, 180, 140))
cm.box((-1.66, -0.37, 0.0), (1.66, -0.35, 0.11), PAINT, FOREST_DARK)
# Raised forest-green front decorative panels
for u in (-1.22, -0.42, 0.38, 1.18):
    cm.box((u - 0.32, -0.375, 0.18), (u + 0.32, -0.355, 0.78), WAINSCOT_T, (220, 232, 224))
    cm.box((u - 0.34, -0.382, 0.16), (u + 0.34, -0.362, 0.19), PAINT, WALNUT)
    cm.box((u - 0.34, -0.382, 0.77), (u + 0.34, -0.362, 0.80), PAINT, WALNUT)
cm.box((-1.69, -0.40, 0.88), (1.69, 0.40, 0.93), WALNUT_T, (238, 218, 184))

# Brass counter call bell (customer side)
cm.rod((-0.38, -0.22, 0.93), (-0.38, -0.22, 0.985), 0.048, STEEL, BRASS, sides=10)
cm.rod((-0.38, -0.22, 0.985), (-0.38, -0.22, 1.00), 0.014, STEEL, BRASS, sides=8)
# Claim-ticket wooden slip box + red pin cushion + brass tailor's shears
cm.box((-0.14, -0.10, 0.93), (0.18, 0.12, 1.06), WALNUT_T, (206, 174, 134))
for tx in (-0.06, 0.02, 0.10):
    cm.box((tx - 0.025, -0.11, 0.95), (tx + 0.025, -0.09, 1.04), PAINT, (242, 232, 198))
cm.rod((0.36, -0.16, 0.93), (0.36, -0.16, 0.975), 0.05, PAINT, BURGUNDY, sides=10)  # pin cushion
# Wrapped brown kraft garment parcels tied with cream twine (placed clearly on the south half of the counter!)
for i in range(3):
    pz = 0.93 + i * 0.052
    cm.box((-1.34 + i * 0.02, -0.18, pz), (-0.94 + i * 0.02, 0.14, pz + 0.048), PAINT, (198, 168, 126))
    cm.box((-1.14 + i * 0.02, -0.182, pz), (-1.125 + i * 0.02, 0.142, pz + 0.050), PAINT, CREAM)
# Small joke sign card on the front customer edge
cm.box((1.16, -0.34, 0.93), (1.50, -0.315, 1.11), PAINT, WALNUT,
       faces={'y': dict(texture='dt_sock', colour=(255, 255, 255), fit=True)})
cs.mesh.solid((-1.69, -0.40, 0.0), (1.69, 0.40, 0.93))
cs.occupies((-1.69, -0.40, 0.0), (1.69, 0.40, 1.12))
cs.mesh.make()

# Vintage cash register (2369 keys at +y in model space -> facing = 0 puts keys toward WEST clerk at x=2.15!)
prop(2369, CTR_X - 0.02, CTR_Y + 0.96, 0, z=F + 0.93, collide=False)
# Desk telephone & ceramic coffee mug for the seamstress
sets.telephone(p, (CTR_X + 0.05, CTR_Y + 1.44, F + 0.93), 180, (44, 62, 52), seed=25)
sets.cup(p, (CTR_X - 0.18, CTR_Y + 0.42, F + 0.93), 180, CREAM, mug=True, seed=26)

# ---------------------------------------------------------------------------------------------------- 3. Back wall: fabric bolt shelves & dry-cleaning rail
# Fabric bolt & notion shelving along back wall X0 = -0.22, y = -0.50..+1.90 (2.40 m wide, 0.44 m deep)
# local -y goes EAST (+x) into the shop!
fsh = sets.Set(p, 'fabric shelving', (X0, 0.70, F), 0, 30)
fm = fsh.mesh
# Thin walnut backboard at the wall (NOT a solid block!) so all fabric bolts, jars & boxes show openly
fm.box((-1.20, -0.05, 0.0), (1.20, -0.01, 2.04), WALNUT_T, (176, 142, 104))
fm.box((-1.22, -0.46, 2.04), (1.22, 0.0, 2.10), WALNUT_T, (216, 184, 144))
for ux in (-1.18, -0.40, 0.40, 1.18):
    fm.box((ux - 0.025, -0.45, 0.0), (ux + 0.025, 0.0, 2.04), WALNUT_T, (198, 164, 124))
for sz in (0.10, 0.56, 1.02, 1.48, 1.92):
    fm.box((-1.18, -0.44, sz), (1.18, -0.02, sz + 0.03), WALNUT_T, (218, 190, 152))
# Rolled cloth bolts on middle and lower shelves
bolt_colours = [
    (NAVY, (128, 44, 48), (68, 96, 82), (222, 210, 184)),
    ((148, 112, 76), (62, 72, 92), (176, 162, 138), (92, 54, 48)),
]
for bay_x, cols in ((-0.79, bolt_colours[0]), (0.0, bolt_colours[1])):
    for i, c in enumerate(cols):
        by = -0.24
        bx = bay_x - 0.25 + i * 0.165
        fm.rod((bx, by, 0.59), (bx, by, 0.99), 0.068, PAINT, c, sides=10)
        fm.rod((bx, by, 0.59), (bx, by, 0.995), 0.018, PAINT, (214, 196, 162), sides=6)
# Plaid bolt standing upright in the south bay
fm.rod((0.62, -0.24, 0.59), (0.62, -0.24, 0.99), 0.072, PLAID_T, (255, 255, 255), sides=10)
fm.rod((0.84, -0.24, 0.59), (0.84, -0.24, 0.99), 0.068, PAINT, (206, 194, 170), sides=10)
fm.rod((1.02, -0.24, 0.59), (1.02, -0.24, 0.99), 0.068, PAINT, (84, 112, 136), sides=10)
# Kraft shirt boxes on bottom shelf (z = 0.13) and top shelf (z = 1.51)
for sx in (-0.92, -0.60, -0.18, 0.14, 0.62, 0.94):
    fm.box((sx - 0.13, -0.39, 0.13), (sx + 0.13, -0.08, 0.44), PAINT, (204, 174, 132))
    fm.box((sx - 0.135, -0.39, 0.39), (sx + 0.135, -0.08, 0.445), PAINT, (186, 152, 110))
for sx, col in ((-0.92, (238, 230, 212)), (-0.64, (196, 152, 108)), (-0.18, (112, 146, 128)), (0.14, (226, 214, 190)), (0.62, (162, 178, 192)), (0.92, (232, 224, 206))):
    fm.box((sx - 0.12, -0.38, 1.51), (sx + 0.12, -0.10, 1.72), PAINT, col)
# Jars of buttons & bright spool boxes on level z = 1.05
for bx, col in ((-0.98, BURGUNDY), (-0.78, (224, 188, 68)), (-0.58, NAVY), (-0.18, FOREST_LIGHT), (0.04, (232, 224, 206)), (0.24, (168, 86, 62))):
    fm.rod((bx, -0.22, 1.05), (bx, -0.22, 1.24), 0.056, PAINT, col, sides=8)
    fm.rod((bx, -0.22, 1.24), (bx, -0.22, 1.265), 0.060, STEEL, (196, 200, 204), sides=8)
for sx, col in ((0.56, (218, 92, 76)), (0.78, (76, 128, 172)), (1.00, (228, 196, 78))):
    fm.box((sx - 0.09, -0.34, 1.05), (sx + 0.09, -0.12, 1.22), PAINT, col)
fm.solid((-1.22, -0.46, 0.0), (1.22, 0.0, 2.10))
fsh.occupies((-1.22, -0.46, 0.0), (1.22, 0.0, 2.12))
fm.make()

# Long wall-mounted chrome garment rail along NW back wall (x = -0.14..0.34, y = 2.07..4.37)
rail = sets.Set(p, 'garment rail NW', (X0, 3.22, F), 0, 32)
rm = rail.mesh
for ux in (-1.14, 0.0, 1.14):
    rm.box((ux - 0.025, -0.35, 0.0), (ux + 0.025, -0.30, 1.92), STEEL, (172, 176, 182))
    rm.box((ux - 0.06, -0.56, 0.0), (ux + 0.06, -0.10, 0.04), STEEL, (72, 76, 82))
rm.rod((-1.16, -0.32, 1.88), (1.16, -0.32, 1.88), 0.022, STEEL, (206, 210, 214), sides=8)
g_specs = [
    (-1.02, (238, 236, 230), 0.68, True),
    (-0.88, (112, 148, 182), 0.68, True),
    (-0.74, (226, 222, 212), 0.72, True),
    (-0.56, NAVY, 0.84, False),
    (-0.42, (62, 76, 68), 0.86, False),
    (-0.26, (124, 52, 54), 0.74, False),
    (-0.12, (198, 184, 158), 0.82, True),
    (0.14, (234, 226, 212), 0.70, True),
    (0.28, (92, 122, 148), 0.72, True),
    (0.42, (186, 152, 114), 0.86, False),
    (0.56, (54, 58, 72), 0.92, False),
    (0.72, (148, 66, 62), 0.76, False),
    (0.86, (224, 232, 226), 0.70, True),
    (1.00, (82, 92, 112), 0.84, False),
]
for gx, col, ln, bagged in g_specs:
    if bagged:
        bag_col = tuple(min(255, int(c * 0.55 + 232 * 0.45)) for c in col)
        rm.box((gx - 0.032, -0.53, 1.74 - ln), (gx + 0.032, -0.11, 1.77), PAINT, bag_col)
        rm.box((gx - 0.036, -0.36, 1.66), (gx + 0.036, -0.28, 1.75), PAINT, (242, 232, 198))
    else:
        rm.box((gx - 0.030, -0.52, 1.74 - ln), (gx + 0.030, -0.12, 1.75), PAINT, col)
    rm.rod((gx, -0.32, 1.89), (gx, -0.32, 1.76), 0.006, STEEL, (206, 210, 214), sides=6)
rm.solid((-1.18, -0.56, 0.0), (1.18, -0.08, 1.92))
rail.occupies((-1.18, -0.58, 0.0), (1.18, -0.06, 1.96))
rm.make()

# ---------------------------------------------------------------------------------------------------- 4. Fitting nook (SW corner, real mirror!)
# x = -0.22..1.48, y = -3.96..-2.28 (1.70 x 1.68 m, open on EAST face x = 1.48 toward cutting table)
# For facing=0: local +x is NORTH (+y), local -x is SOUTH (-y), local -y is EAST (+x).
nook = sets.Set(p, 'fitting nook', (X0, -3.13, F), 0, 35)
nm = nook.mesh
# Green partition wall along NORTH edge (local x = +0.79..+0.87 -> building y = -2.34..-2.26, flush behind sewing desk!)
nm.box((0.79, -1.70, 0.0), (0.87, 0.0, 2.28), WAINSCOT_T, (226, 234, 228))
nm.box((0.78, -1.71, 2.24), (0.88, 0.0, 2.31), WALNUT_T, (198, 164, 124))
# Brass curtain rod across the east entry (local y = -1.66) + half-drawn velvet curtain on south half
nm.rod((-0.82, -1.66, 2.18), (0.83, -1.66, 2.18), 0.018, STEEL, BRASS, sides=8)
for cx in (-0.70, -0.58, -0.46, -0.34):
    nm.box((cx - 0.062, -1.70, 0.08), (cx + 0.062, -1.62, 2.16), PAINT, FOREST if cx in (-0.70, -0.46) else FOREST_LIGHT)
# Low round wooden fitting pedestal / stool inside
nm.rod((0.05, -0.86, 0.0), (0.05, -0.86, 0.22), 0.24, WALNUT_T, (206, 174, 134), sides=12)
nm.rod((0.05, -0.86, 0.22), (0.05, -0.86, 0.24), 0.21, PAINT, FOREST_DARK, sides=12)
# Wooden frame for the real full-length mirror on the west wall (local y = -0.06..-0.01)
nm.box((-0.48, -0.06, 0.10), (-0.42, -0.01, 2.00), WALNUT_T, (198, 164, 124))
nm.box((0.42, -0.06, 0.10), (0.48, -0.01, 2.00), WALNUT_T, (198, 164, 124))
nm.box((-0.48, -0.06, 0.10), (0.48, -0.01, 0.16), WALNUT_T, (198, 164, 124))
nm.box((-0.48, -0.06, 1.94), (0.48, -0.01, 2.00), WALNUT_T, (198, 164, 124))
# Brass coat hooks on the inner north partition wall
for hy in (-0.55, -0.90, -1.25):
    nm.rod((0.79, hy, 1.62), (0.70, hy, 1.62), 0.014, STEEL, BRASS, sides=6)
nm.solid((0.79, -1.70, 0.0), (0.87, 0.0, 2.31))
nm.solid((-0.76, -1.70, 0.0), (-0.28, -1.62, 2.16))
nm.solid((-0.19, -1.10, 0.0), (0.29, -0.62, 0.24))
nook.occupies((-0.83, -1.70, 0.0), (0.87, 0.0, 2.32))
nm.make()

# Real full-length dressing mirror inside fitting nook (facing EAST +x)
p.mirror('fitting_mirror', [
    local(-0.16, -3.55, F + 0.16),
    local(-0.16, -2.71, F + 0.16),
    local(-0.16, -2.71, F + 1.94),
    local(-0.16, -3.55, F + 1.94),
])

# ---------------------------------------------------------------------------------------------------- 5. Sewing desk & chair (against north outer face of fitting nook)
# Desk at y = -2.26..-1.66 (0.60 m deep), x = 0.04..1.24 (1.20 m wide), facing = 90 (local -y faces NORTH +y!)
sew = sets.Set(p, 'sewing desk', (0.64, -2.26, F), 90, 40)
sm = sew.mesh
sm.box((-0.60, -0.62, 0.70), (0.60, -0.02, 0.745), WALNUT_T, (226, 200, 162))
for lx in (-0.56, 0.50):
    sm.box((lx, -0.58, 0.0), (lx + 0.055, -0.06, 0.70), WALNUT_T, (192, 154, 114))
sm.box((-0.54, -0.56, 0.34), (-0.20, -0.08, 0.70), WALNUT_T, (192, 154, 114))
sm.box((-0.41, -0.58, 0.50), (-0.33, -0.56, 0.53), STEEL, BRASS)
# Classic 1992 compact cream-and-mint sewing machine
sm.box((-0.14, -0.44, 0.745), (0.28, -0.22, 0.79), PAINT, (232, 228, 214))
sm.box((0.14, -0.42, 0.79), (0.27, -0.24, 1.02), PAINT, (232, 228, 214))
sm.box((-0.12, -0.40, 0.94), (0.26, -0.26, 1.03), PAINT, (124, 158, 142))
sm.rod((-0.09, -0.33, 0.79), (-0.09, -0.33, 0.94), 0.008, STEEL, (206, 210, 214), sides=6)
sm.rod((0.28, -0.33, 0.94), (0.31, -0.33, 0.94), 0.048, STEEL, (196, 200, 204), sides=10)
# Wooden thread spool rack with colorful spools
sm.box((0.36, -0.36, 0.745), (0.56, -0.14, 0.77), WALNUT_T, (198, 162, 122))
for i, col in enumerate((BURGUNDY, NAVY, (228, 198, 76), FOREST_LIGHT, CREAM, (162, 92, 68))):
    sx = 0.40 + (i % 3) * 0.06
    sy = -0.29 + (i // 3) * 0.09
    sm.rod((sx, sy, 0.77), (sx, sy, 0.85), 0.022, PAINT, col, sides=8)
sm.solid((-0.60, -0.62, 0.0), (0.60, -0.02, 0.75))
sew.occupies((-0.60, -0.62, 0.0), (0.60, -0.02, 1.05))
sm.make()
# Tailor's chair (1720 front is -y -> facing = 270 looks SOUTH toward the sewing desk!)
prop(1720, 0.64, -1.24, 270)

# ---------------------------------------------------------------------------------------------------- 6. Cutting table & ironing station (south wall, clear of window!)
# Cutting table: building x = 2.08..4.18 (2.10 m long), y = -3.96..-3.02 (0.94 m deep), height = 0.86 m
cut_tbl = sets.Set(p, 'cutting table', (3.13, Y0, F), 90, 45)
ctm = cut_tbl.mesh
ctm.box((-1.05, -0.94, 0.81), (1.05, -0.02, 0.86), WALNUT_T, (232, 210, 174))
for lx in (-0.98, 0.92):
    for ly in (-0.90, -0.12):
        ctm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.81), WALNUT_T, (192, 154, 114))
ctm.box((-0.94, -0.82, 0.22), (0.94, -0.14, 0.26), WALNUT_T, (206, 174, 134))
ctm.rod((-0.78, -0.76, 0.34), (-0.78, -0.40, 0.34), 0.08, PAINT, (124, 148, 172), sides=10)
ctm.rod((-0.56, -0.76, 0.34), (-0.56, -0.40, 0.34), 0.08, PAINT, (196, 184, 162), sides=10)
ctm.rod((-0.34, -0.76, 0.34), (-0.34, -0.40, 0.34), 0.08, PAINT, BURGUNDY, sides=10)
ctm.box((-0.86, -0.84, 0.86), (0.34, -0.22, 0.872), PLAID_T, (255, 255, 255), fit=True)
ctm.rod((-0.86, -0.86, 0.91), (-0.86, -0.53, 0.91), 0.052, PLAID_T, (255, 255, 255), sides=10)
ctm.box((-0.44, -0.72, 0.872), (0.12, -0.30, 0.878), PAINT, (242, 236, 218))
ctm.box((0.44, -0.48, 0.86), (0.86, -0.44, 0.87), PAINT, (236, 204, 64))
ctm.box((0.52, -0.27, 0.86), (0.72, -0.22, 0.875), STEEL, (196, 200, 204))
ctm.solid((-1.05, -0.94, 0.0), (1.05, -0.02, 0.86))
cut_tbl.occupies((-1.05, -0.94, 0.0), (1.05, -0.02, 0.98))
ctm.make()

# Vintage wooden ironing board & steam iron along south wall east of cutting table (x = 4.38..5.34, y = -3.82..-3.42)
iron = sets.Set(p, 'ironing station', (4.86, -3.62, F), 90, 48)
irm = iron.mesh
irm.box((-0.48, -0.18, 0.78), (0.48, 0.18, 0.83), PAINT, (236, 232, 220))
irm.box((-0.50, -0.20, 0.77), (0.50, 0.20, 0.79), PAINT, (148, 174, 158))
irm.rod((-0.32, 0.0, 0.0), (0.32, 0.0, 0.77), 0.018, STEEL, (152, 156, 162), sides=6)
irm.rod((0.32, 0.0, 0.0), (-0.32, 0.0, 0.77), 0.018, STEEL, (152, 156, 162), sides=6)
irm.box((0.24, -0.07, 0.83), (0.44, 0.07, 0.86), STEEL, (196, 200, 204))
irm.box((0.26, -0.04, 0.86), (0.42, 0.04, 0.93), PAINT, (52, 56, 62))
irm.box((-0.24, -0.15, 0.0), (0.20, 0.15, 0.22), WALNUT_T, (186, 148, 102))
irm.box((-0.20, -0.12, 0.22), (0.16, 0.12, 0.30), PAINT, CREAM)
irm.solid((-0.50, -0.20, 0.0), (0.50, 0.20, 0.84))
iron.occupies((-0.50, -0.20, 0.0), (0.50, 0.20, 0.95))
irm.make()

# ---------------------------------------------------------------------------------------------------- 7. North customer waiting corner & corner plants
# Two classic wooden chairs (1720 front is -y -> facing = 270 looks SOUTH into the shop!)
prop(1720, 2.38, 4.10, 270)
prop(1720, 3.68, 4.10, 270)
# Low walnut side table between the two chairs with folded magazines
stbl = sets.Set(p, 'waiting table', (3.03, 4.12, F), 270, 52)
stm = stbl.mesh
stm.box((-0.24, -0.22, 0.44), (0.24, 0.22, 0.48), WALNUT_T, (226, 200, 162))
for lx in (-0.20, 0.16):
    for ly in (-0.18, 0.14):
        stm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.44), PAINT, WALNUT)
stm.box((-0.14, -0.12, 0.48), (0.08, 0.12, 0.50), PAINT, (124, 152, 178))
stm.box((-0.08, -0.08, 0.50), (0.14, 0.14, 0.52), PAINT, (214, 178, 128))
stm.solid((-0.24, -0.22, 0.0), (0.24, 0.22, 0.52))
stbl.occupies((-0.24, -0.22, 0.0), (0.24, 0.22, 0.54))
stm.make()

# Potted fern plants flanking the far corners (clear of door swing, window, and ironing board!)
prop(2253, 5.72, 4.14, 180)
prop(2253, 5.76, -3.56, 90)

# ---------------------------------------------------------------------------------------------------- 8. Wall signs, pictures, calendar, doormat, lamps
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 60)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X0 + 0.005, 0.70, F + 2.82, 0, PRICE_T, 1.72, 0.78, 'price_board')
hang(X0 + 0.005, 0.70, F + 2.24, 0, 'dt_fabrics', 1.44, 0.24, 'fabrics_sign')
hang(X0 + 0.005, -3.13, F + 2.74, 0, 'dt_fitting', 0.88, 0.32, 'fitting_sign')
hang(X1 - 0.005, 1.98, F + 1.62, 180, 'dt_hours', 0.44, 0.44, 'hours')
hang(3.13, Y0 + 0.005, F + 1.72, 90, CAL_T, 0.56, 0.56, 'calendar')
# Framed regional Red County map on the south wall beside the calendar
sets.picture(p, (4.70, Y0, F), 90, image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=0.96, height=0.72, z=1.78, mount=0.032, frame=WALNUT)
# Framed sunlit village photo on the north wall above the waiting chairs
sets.picture(p, (3.03, Y1, F), 270, image=pictures.photo(local(18.0, 6.0, 2.0), local(65.0, -40.0, 2.0)),
             width=0.92, height=0.64, z=1.82, mount=0.032, frame=WALNUT)

mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 70)
mats.mesh.face([(5.18, DOOR_C - 0.52, F + 0.005), (6.08, DOOR_C - 0.52, F + 0.005),
                (6.08, DOOR_C + 0.52, F + 0.005), (5.18, DOOR_C + 0.52, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Warm brass & cream pendant shade lamps evenly lighting both front showroom and back tailor bench
sets.ceiling_lamps(p, (3.10, 0.35, F), 270, H - F, rows=2, columns=2, spacing=(3.1, 3.6), style='shade', colour=(255, 240, 206))

# ---------------------------------------------------------------------------------------------------- 9. People (3 fitting locals + walking customers)
# GTA SA ped heading: 0 = +y (north), 90 = -x (west), 180 = -y (south), 270 = +x (east)
CLERK = (2.15, 0.72)
PAY = (4.05, 0.72)
NODES = [
    (7.45, DOOR_C), (5.30, DOOR_C), (4.45, DOOR_C), (4.25, 2.55),
    (4.05, 0.72), (4.45, -1.05), (3.45, -2.18), (1.75, 2.75),
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,4-8'
# Exits straight along the sidewalk north and south, clear of the lamppost (x=8.32) and hidden behind the brick piers from inside
EXITS = [(7.45, 16.5), (7.45, -16.5)]
SPOTS = [(5, 90), (6, 270), (7, 180), (8, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ShopFlatDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.ShopFlatDillimore]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=224, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(3.2, 0.3), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

# Two locals inside: a suited customer inspecting the shirts & a regular seated on the waiting chair
CROWD = [
    (17, (4.92, -1.65), 270, 'COP_AMBIENT, Copbrowse_loop'),
    (157, (2.38, 4.10 - 0.50), 180, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.ShopFlatDillimore]\nRadius=45\nCenter=%s\n' % node(3.2, 0.3) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(8.6, DOOR_C, F + 0.4)
p.opening((X1, DOOR[0], F), (6.453, DOOR[1], DOOR[2]), axis=0)
p.opening((X1, WIN_Y0, SILL), (6.453, WIN_Y1, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (4.90, DOOR_C),
    'service counter': PAY,
    'behind counter': CLERK,
    'window display': (4.70, -0.70),
    'waiting chairs': (3.03, 3.15),
    'garment rail': (1.35, 3.10),
    'fabric shelves': (1.25, 0.70),
    'sewing desk': (0.64, -0.92),
    'fitting nook': (0.62, -3.10),
    'cutting table': (3.13, -2.25),
    'ironing board': (5.05, -2.55),
}.items()}

EYES = [local(*q) for q in (
    (4.90, DOOR_C, F + 1.65), (4.40, 0.70, F + 1.65), (4.40, -1.60, F + 1.65),
    (3.10, 2.75, F + 1.65), (1.60, 2.75, F + 1.65), (1.60, 0.60, F + 1.65),
    (1.85, -1.75, F + 1.65), (3.60, -2.25, F + 1.65), (0.65, -3.10, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.5, 0.4, -2.1), (6.3, 0.4, -2.2), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((3.10, 0.30, 14.5), (3.10, 0.28, -4.48), (1280, 800), 48, cut=B.position[2] - 1.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((5.35, 2.85, F + 1.68), (1.65, -0.55, F + 1.20), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((4.40, -2.65, F + 1.68), (0.65, 1.55, F + 1.25), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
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
