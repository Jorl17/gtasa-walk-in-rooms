"""Arthur & Evelyn's House in Dillimore: the big L-shaped suburban bungalow sw_bigburb_03d at 750, -590.

A calm, warm, lived-in 1992 retired couple's family home with honey-oak plank floors, cream-and-sage checked tile,
warm cream plaster walls with sage wainscoting in the dining room, smooth matte cream ceilings, woven rugs, and brass lamps.

All eight rooms fill the full L-shaped footprint cleanly with wide clear doorways (>= 1.1 m) and swinging wood doors
for the front porch, back porch, bathroom, and master bedroom:
  - Living Room (front-west): brick fireplace with glowing embers, sofa, armchair, rocking chair, TV cabinet, bookcases
  - Dining Room (front-center): 4-seat oak dining table with lace runner, flowers, tea set, china hutch, state map
  - Reading & Sewing Study (front-east): writing desk, sewing table with cloth & spools, bookcase, reading armchair
  - Kitchen (middle-west): green-style fridge, sink with tap, cooker with rings & knobs, round breakfast table
  - Utility & Laundry Room (middle-east): washer, drying basket, linen shelves with folded towels
  - Bathroom (mid-north-east): tiled bath, toilet, basin with taps, towel, medicine cabinet mirror
  - Back Entry & Garden Nook (back-west): coat bench with pegs, potting table with terracotta pots & watering can, mat
  - Master Bedroom (back-east): double bed with nightstand & lamp, woven rug, dresser, wardrobe

Both porch doors and all 11 painted windows of sw_bigburb_03d are real, clear glass, and fitted with drapes or blinds.
Residents (Arthur, Evelyn, and their visiting neighbor) follow daily routines via life.Home.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('CoupleDillimore', 'sw_bigburb_03d', (750, -590), 101680, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- house geometry
# sw_bigburb_03d is an L-shaped ranch house on a 0.685 m foundation (porch decks at z=0.685).
# Local axes: +x = world south, -x = world north (garage/carport), +y = world east (back), -y = world west (street).
F = 0.72            # interior floor (3.5 cm step up from the 0.685 porch decks, clear of the z-fight check)
H = 3.25            # 2.53 m ceiling, safely beneath roof fascia at 3.34..3.51

# Outer wall faces measured directly from sw_bigburb_03d:
OX_W, OX_I, OX_E = -9.106, -1.799, 6.306
OY_F, OY_C, OY_B = -4.842, 2.158, 12.158

# Inner wall faces (0.20 m exterior wall thickness):
XW, XI, XE = -8.90, -1.60, 6.10
YF, YC, YB = -4.64, 1.96, 11.96

# Interior partition spine & cross-walls (0.14 m thick):
T_HALF = 0.07
PX1 = -1.60         # Living Room | Dining Room (+ outer courtyard wall for y > YC)
PX2 = 2.25          # Dining/Kitchen/BackEntry | Study/Laundry/Bath/Bedroom
PY_MID = 1.96       # Front wing | Back wing (+ outer courtyard wall for x < XI)
PY_LAUN = 4.65      # Utility/Laundry | Bathroom
PY_KITCH = 6.80     # Kitchen | Back Entry & Garden Nook
PY_BED = 8.15       # Bathroom | Master Bedroom

# Exact painted doors from sw_door13 (recessed 10 cm inside outer wall plane):
DOOR_F_RAW = (-3.620, -2.558, 0.685, 2.658)   # on y = OY_F (-4.842, recess at -4.742)
DOOR_F_C = -3.089
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F, F + 1.89)  # 0.89 x 1.89 opening for panel_low (0.95 x 1.92)

DOOR_B_RAW = (7.917, 8.978, 0.685, 2.658)     # on x = OX_I (-1.799, recess at -1.699)
DOOR_B_C = 8.448
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F, F + 1.89)

# Exact painted windows from sw_wind10: all share SILL=1.422, HEAD=2.658 (rel to F: 0.722, height 1.236)
SILL, HEAD = 1.422, 2.658
SILL_R, WIN_H = SILL - F, HEAD - SILL

# (name, wall_kind, a0, a1, panes, drapes, cloth_colour)
WINDOWS = [
    ('W_F1', 'F', -7.440, -4.304, 3, 'open', (232, 214, 194)),   # Living room triple porch window
    ('W_F2', 'F', -0.761,  1.216, 2, 'open', (206, 222, 204)),   # Dining room front window
    ('W_F3', 'F',  3.291,  5.268, 2, 'open', (224, 210, 196)),   # Study front window
    ('W_W1', 'W', -2.315, -0.339, 2, 'half', (232, 214, 194)),   # Living room carport window
    ('W_E1', 'E', -3.231, -1.254, 2, 'half', (224, 210, 196)),   # Study east window
    ('W_C1', 'C',  3.759,  5.736, 2, 'blind', (236, 232, 220)),  # Kitchen courtyard window
    ('W_C2', 'C',  9.448, 11.329, 2, 'half', (218, 228, 214)),   # Back entry courtyard window
    ('W_N1', 'N',  0.866,  1.718, 1, 'blind', (236, 232, 220)),  # Back entry north window
    ('W_N2', 'N',  2.912,  3.764, 1, 'half', (208, 186, 192)),   # Bedroom north window
    ('W_E2', 'E',  5.255,  6.117, 1, 'blind', (236, 232, 220)),  # Bathroom small window
    ('W_E3', 'E',  8.580, 10.557, 2, 'open', (208, 186, 192)),   # Bedroom east window
]

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (242, 236, 222)
SAGE = (118, 142, 120)
SAGE_DARK = (74, 96, 78)
BURGUNDY = (128, 56, 62)
DUSTY_ROSE = (176, 128, 132)
OAK_DARK = (108, 74, 44)
WALNUT = (88, 58, 36)
INK = (44, 36, 30)
STEEL = sets.STEEL
DARK = sets.DARK

# Honey-oak hardwood plank floor
rng = np.random.RandomState(21)
oak_fl = np.zeros((128, 128, 3), dtype=float)
oak_fl[:, :] = (168, 124, 78)
for row in range(8):
    y0, y1 = row * 16, (row + 1) * 16
    shade = rng.uniform(-14, 14)
    oak_fl[y0:y1, :] += shade
    oak_fl[y0:y0 + 1, :] -= 38
    seam = (row * 47 + 19) % 128
    oak_fl[y0:y1, seam:seam + 1] -= 32
oak_fl += rng.normal(0, 4, (128, 128, 1))
WOOD_FL = p.texture('rc_oakfl', Image.fromarray(np.clip(oak_fl, 0, 255).astype(np.uint8)), plain=True)

# Cream-and-sage ceramic tile (kitchen, laundry, bathroom, back entry)
tile = Image.new('RGB', (128, 128), (232, 228, 214))
dt = ImageDraw.Draw(tile)
dt.rectangle((0, 0, 63, 63), fill=(154, 178, 156))
dt.rectangle((64, 64, 127, 127), fill=(154, 178, 156))
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(192, 190, 178))
    dt.line((g, 0, g, 127), fill=(192, 190, 178))
tn = np.random.RandomState(22).normal(0, 4, (128, 128, 1))
TILE_FL = p.texture('rc_tile', Image.fromarray(np.clip(np.asarray(tile) + tn, 0, 255).astype(np.uint8)), plain=True)

# Smooth warm cream plaster paint (walls)
pn = np.random.RandomState(23).normal(238, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('rc_paint', Image.fromarray(np.clip(pn, 0, 255).astype(np.uint8)), plain=True)

# Clean matte warm-white residential ceiling plaster
cn = np.random.RandomState(30).normal(244, 2.0, (64, 64, 1)).repeat(3, 2)
CEIL_T = p.texture('rc_ceil', Image.fromarray(np.clip(cn, 0, 255).astype(np.uint8)), plain=True)

# Subtle painted sage-green plank wainscoting
wain = np.zeros((128, 128, 3), dtype=float)
wain[:, :] = (138, 160, 138)
for x in range(0, 128, 16):
    wain[:, x:x + 16] += np.random.RandomState(24 + x).uniform(-6, 6)
    wain[:, x:x + 1] -= 26
wain += np.random.RandomState(25).normal(0, 3, (128, 128, 1))
WAIN_T = p.texture('rc_wain', Image.fromarray(np.clip(wain, 0, 255).astype(np.uint8)), plain=True)

# Fireplace red-terracotta brick
brick = Image.new('RGB', (128, 128), (196, 188, 172))
db = ImageDraw.Draw(brick)
br = np.random.RandomState(26)
for r in range(8):
    y0 = r * 16
    off = 16 if r % 2 else 0
    for c in range(-1, 5):
        x0 = c * 32 + off
        col = (int(154 + br.randint(-15, 15)), int(78 + br.randint(-12, 12)), int(62 + br.randint(-10, 10)))
        db.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=col)
ba = np.asarray(brick, float) + br.normal(0, 5, (128, 128, 1))
BRICK_T = p.texture('rc_brick', Image.fromarray(np.clip(ba, 0, 255).astype(np.uint8)), plain=True)

# Rich vintage clothbound book-spines texture (saves >4,000 tris vs individual book boxes!)
books_im = Image.new('RGB', (256, 64), (58, 42, 30))
dbk = ImageDraw.Draw(books_im)
bkr = np.random.RandomState(31)
spine_cols = [(126, 48, 50), (54, 86, 68), (52, 74, 108), (164, 122, 62), (108, 72, 98), (194, 182, 154), (82, 56, 40)]
bx = 2
while bx < 252:
    bw = int(bkr.randint(7, 15))
    bh = int(bkr.randint(42, 58))
    if bx + bw > 254:
        bw = 254 - bx
    col = spine_cols[int(bkr.randint(0, len(spine_cols)))]
    dbk.rectangle((bx, 63 - bh, bx + bw - 1, 63), fill=col)
    dbk.line((bx + bw - 1, 63 - bh, bx + bw - 1, 63), fill=(36, 26, 20))
    # Subtle gold title bands
    dbk.line((bx + 2, 63 - bh + 9, bx + bw - 3, 63 - bh + 9), fill=(214, 188, 122))
    dbk.line((bx + 2, 63 - bh + 13, bx + bw - 3, 63 - bh + 13), fill=(214, 188, 122))
    dbk.line((bx + 2, 56, bx + bw - 3, 56), fill=(214, 188, 122))
    bx += bw + 1
BOOKS_T = p.texture('rc_books', books_im, plain=True)


def make_rug(name, main_col, border_col, accent_col, seed):
    im = Image.new('RGB', (256, 256), main_col)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 249, 249), outline=border_col, width=12)
    d.rectangle((22, 22, 233, 233), outline=accent_col, width=4)
    d.rectangle((34, 34, 221, 221), outline=CREAM, width=3)
    d.polygon([(128, 56), (192, 128), (128, 200), (64, 128)], fill=border_col, outline=CREAM, width=3)
    d.polygon([(128, 84), (164, 128), (128, 172), (92, 128)], fill=accent_col, outline=CREAM, width=2)
    d.ellipse((114, 114, 142, 142), fill=CREAM, outline=border_col, width=2)
    for cx, cy in ((50, 50), (206, 50), (50, 206), (206, 206)):
        d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=accent_col, outline=CREAM, width=2)
    arr = np.asarray(im, float) + np.random.RandomState(seed).normal(0, 4.5, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


RUG_LIV = make_rug('rc_rug_liv', (134, 58, 62), (218, 204, 178), (94, 122, 98), 27)
RUG_DIN = make_rug('rc_rug_din', (114, 138, 114), (228, 220, 198), (156, 86, 84), 28)
RUG_BED = make_rug('rc_rug_bed', (184, 148, 150), (232, 224, 208), (118, 140, 120), 29)

# Ribbed woven welcome mat (warm navy-slate, never looks like dirt)
mat = Image.new('RGB', (64, 64), (72, 86, 98))
dm = ImageDraw.Draw(mat)
for i in range(4, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(52, 62, 74))
dm.rectangle((2, 2, 61, 61), outline=(176, 168, 150), width=2)
MAT_T = p.texture('rc_mat', mat, plain=True)

# One gentle retired-couple cross-stitch plaque (the single joke in the house)
plaque = Image.new('RGB', (256, 128), (240, 232, 214))
dp = ImageDraw.Draw(plaque)
dp.rectangle((5, 5, 250, 122), outline=SAGE_DARK, width=5)
dp.rectangle((12, 12, 243, 115), outline=BURGUNDY, width=2)
dp.text((128, 42), 'RETIRED', font=font(30, 'georgiab'), fill=BURGUNDY, anchor='mm')
dp.text((128, 84), 'NO ALARM CLOCKS', font=font(20, 'georgiab'), fill=SAGE_DARK, anchor='mm')
PLAQUE_T = p.texture('rc_plaque', plaque)

# 1992 wall calendar (clean, period-accurate)
cal = Image.new('RGB', (256, 256), (244, 238, 224))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=SAGE_DARK)
dc.text((128, 28), 'RED COUNTY', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'JUNE 1992', font=font(18, 'arialbd'), fill=(236, 218, 154), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BURGUNDY if i == 0 else SAGE_DARK, anchor='mm')
dc.line((10, 105, 246, 105), fill=(182, 176, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 1:
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 21:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BURGUNDY, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('rc_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell & partitions
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def strip(axis, at, u0, u1, z0, z1, facing, col):
    """Single visible face strip for skirting / dado / cornice (low triangle count)."""
    n = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    pt = lambda u, z: (at + 0.012 * facing, u, z) if axis == 0 else (u, at + 0.012 * facing, z)
    m.face([pt(u0, z0), pt(u1, z0), pt(u1, z1), pt(u0, z1)], n, PAINT, col, 1.0)


def wall_face(axis, at, a0, a1, facing, holes=(), wainscot=False, wall_col=(244, 238, 224)):
    bands = ((F, F + 0.96, WAIN_T, 1.2, (236, 240, 232)), (F + 0.96, H, PAINT, 1.0, wall_col)) if wainscot else \
            ((F, H, PAINT, 1.0, wall_col),)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for low, high, texture, tile_sz, colour in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
            z = low
            for g0, g1 in gaps + [(high, high)]:
                z1 = min(g0, high)
                if z1 - z > 0.005:
                    pt = lambda u, hh: (at, u, hh) if axis == 0 else (u, at, hh)
                    m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
                z = max(z, g1)
    trims = [(F, F + 0.11, (226, 220, 206)), (H - 0.08, H, (232, 228, 218))]
    if wainscot:
        trims.append((F + 0.95, F + 1.01, (236, 232, 222)))
    for z0, z1, col in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                strip(axis, at, u0, u1, z0, z1, facing, col)


def solid_ext(axis, at, a0, a1, out, holes=()):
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


def partition(axis, center, a0, a1, openings=(), wainscot=(False, False), col_a=(244, 238, 224), col_b=(244, 238, 224)):
    p0, p1 = center - T_HALF, center + T_HALF
    holes = [(o[0], o[1], F, o[2]) for o in openings]
    wall_face(axis, p0, a0, a1, -1, holes, wainscot=wainscot[0], wall_col=col_a)
    wall_face(axis, p1, a0, a1, 1, holes, wainscot=wainscot[1], wall_col=col_b)
    cuts = sorted({a0, a1, *(v for o in openings for v in o[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        hit = next((o for o in openings if o[0] <= u0 + 1e-6 and o[1] >= u1 - 1e-6), None)
        if hit:
            if H - hit[2] > 0.005:
                low, high = ((p0, u0, hit[2]), (p1, u1, H)) if axis == 0 else ((u0, p0, hit[2]), (u1, p1, H))
                m.solid(low, high)
            # Clean doorway jamb faces (only visible inner reveal, no sticking-out casing!)
            for s_u, n_sgn in ((hit[0], 1), (hit[1], -1)):
                n = (0, n_sgn, 0) if axis == 0 else (n_sgn, 0, 0)
                pt = lambda v, z: (v, s_u, z) if axis == 0 else (s_u, v, z)
                m.face([pt(p0, F), pt(p1, F), pt(p1, hit[2]), pt(p0, hit[2])], n, PAINT, (236, 230, 218), 1.0)
            pt = lambda u, v: (v, u, hit[2]) if axis == 0 else (u, v, hit[2])
            m.face([pt(hit[0], p0), pt(hit[1], p0), pt(hit[1], p1), pt(hit[0], p1)], (0, 0, -1), PAINT, (214, 208, 196), 1.0)
        else:
            low, high = ((p0, u0, F), (p1, u1, H)) if axis == 0 else ((u0, p0, F), (u1, p1, H))
            m.solid(low, high)


# Floors
flat(XW, YF, XE, YC, F, True, WOOD_FL, 1.4)                        # Front wing: Living + Dining + Study
flat(XI, YC, PX2, YB, F, True, TILE_FL, 0.90)                      # Kitchen + Back Entry
flat(PX2, YC, XE, PY_BED, F, True, TILE_FL, 0.90)                  # Laundry + Bathroom
flat(PX2, PY_BED, XE, YB, F, True, WOOD_FL, 1.4)                   # Master Bedroom
# Doorway thresholds extended to the outer wall plane AND down to z=0.64 so zero slit shows to the porch decks
flat(DOOR_F_RAW[0] - 0.04, OY_F - 0.04, DOOR_F_RAW[1] + 0.04, YF, F, True, WOOD_FL, 1.4)
m.box((DOOR_F_RAW[0] - 0.04, OY_F - 0.04, 0.64), (DOOR_F_RAW[1] + 0.04, YF + 0.02, F), WOOD_FL, (176, 138, 96), solid=False)
flat(OX_I - 0.04, DOOR_B_RAW[0] - 0.04, XI, DOOR_B_RAW[1] + 0.04, F, True, TILE_FL, 0.90)
m.box((OX_I - 0.04, DOOR_B_RAW[0] - 0.04, 0.64), (XI + 0.02, DOOR_B_RAW[1] + 0.04, F), TILE_FL, (186, 198, 186), solid=False)
# Ceilings: Living (beams), Dining (plaster + rose), Kitchen (pressed tin) come from sets.ceiling below;
# remaining rooms keep smooth warm matte cream plaster.
flat(PX2 - T_HALF, YF, XE, YC, H, False, CEIL_T, 1.6, light=1.08)       # Study
flat(PX2 - T_HALF, YC, XE, YB, H, False, CEIL_T, 1.6, light=1.08)       # Laundry, Bathroom, Master Bedroom
flat(XI, PY_KITCH - T_HALF, PX2 + T_HALF, YB, H, False, CEIL_T, 1.6, light=1.08)  # Back Entry
sets.ceiling(p, (XW, YF), (PX1 - T_HALF, YC), H, style='beams', seed=1)
sets.ceiling(p, (PX1 + T_HALF, YF), (PX2 - T_HALF, PY_MID - T_HALF), H, style='plaster', seed=2)
sets.ceiling(p, (XI, PY_MID + T_HALF), (PX2 - T_HALF, PY_KITCH - T_HALF), H, style='tin', colour=(240, 234, 220), seed=3)
# Floor slab collision
m.solid((XW - 0.22, YF - 0.22, F - 0.14), (XE + 0.22, YC + 0.22, F))
m.solid((XI - 0.22, YC, F - 0.14), (XE + 0.22, YB + 0.22, F))


def win_holes(kind):
    return [(a0, a1, SILL, HEAD) for _, k, a0, a1, *_ in WINDOWS if k == kind]


f_holes = [(DOOR_F[0], DOOR_F[1], DOOR_F[2], DOOR_F[3])] + win_holes('F')
w_holes = win_holes('W')
e_holes = win_holes('E')
c_holes = [(DOOR_B[0], DOOR_B[1], DOOR_B[2], DOOR_B[3])] + win_holes('C')
n_holes = win_holes('N')

wall_face(1, YF, XW, XE, 1, f_holes)
wall_face(0, XW, YF, YC, 1, w_holes)
wall_face(0, XE, YF, YB, -1, e_holes)
wall_face(1, YC, XW, XI, -1, ())
wall_face(0, XI, YC, YB, 1, c_holes)
wall_face(1, YB, XI, XE, -1, n_holes)

solid_ext(1, YF, XW, XE, -1, f_holes)
solid_ext(0, XW, YF, YC, -1, w_holes)
solid_ext(0, XE, YF, YB, 1, e_holes)
solid_ext(1, YC, XW, XI, 1, ())
solid_ext(0, XI, YC, YB, -1, c_holes)
solid_ext(1, YB, XI, XE, 1, n_holes)

# Interior partition walls with generous openings (>= 1.1 m clear, 0.91 m for swinging panel_low doors)
ARCH_H = F + 2.15
DOOR_H = F + 1.90
BATH_DOOR = (7.05, 7.96, DOOR_H)       # on PX2 between Back Entry and Bathroom (0.91 m clear!)
BED_DOOR = (10.60, 11.51, DOOR_H)      # on PX2 between Back Entry and Master Bedroom (0.91 m clear!)

partition(0, PX1, YF, YC, openings=[(-2.40, -0.40, ARCH_H)], wainscot=(False, True))                  # Living | Dining
partition(0, PX2, YF, YC, openings=[(-0.35, 0.95, ARCH_H)], wainscot=(True, False))                   # Dining | Study
partition(1, PY_MID, XI, XE, openings=[(-0.80, 0.60, ARCH_H)], wainscot=(True, False))                # Dining | Kitchen (and Study | Laundry)
partition(0, PX2, YC, YB, openings=[(2.14, 3.24, ARCH_H), BATH_DOOR, BED_DOOR], wainscot=(False, False))
partition(1, PY_LAUN, PX2, XE, openings=(), wainscot=(False, False))                                  # Laundry | Bathroom
partition(1, PY_KITCH, XI, PX2, openings=[(-0.80, 0.60, ARCH_H)], wainscot=(False, False))            # Kitchen | Back Entry
partition(1, PY_BED, PX2, XE, openings=(), wainscot=(False, False))                                   # Bathroom | Master Bedroom

m.make()

# ---------------------------------------------------------------------------------------------------- exterior door jambs & swinging doors
jambs = sets.Set(p, 'door jambs', (0, 0, 0), 270, 1)
jm = jambs.mesh
# Narrow the 1.062 x 1.973 painted door holes cleanly to 0.89 x 1.89 for panel_low (0.95 x 1.92)
jm.box((DOOR_F_RAW[0] - 0.02, OY_F - 0.01, 0.67), (DOOR_F[0], YF, DOOR_F_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)
jm.box((DOOR_F[1], OY_F - 0.01, 0.67), (DOOR_F_RAW[1] + 0.02, YF, DOOR_F_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)
jm.box((DOOR_F[0], OY_F - 0.01, DOOR_F[3]), (DOOR_F[1], YF, DOOR_F_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)

jm.box((OX_I - 0.01, DOOR_B_RAW[0] - 0.02, 0.67), (XI, DOOR_B[0], DOOR_B_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)
jm.box((OX_I - 0.01, DOOR_B[1], 0.67), (XI, DOOR_B_RAW[1] + 0.02, DOOR_B_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)
jm.box((OX_I - 0.01, DOOR_B[0], DOOR_B[3]), (XI, DOOR_B[1], DOOR_B_RAW[3] + 0.02), PAINT, (226, 220, 206), solid=True)
jm.make()

front_door = p.door('panel_low', (DOOR_F[0] - 0.03, -4.74, F), 0)
back_door = p.door('panel_low', (-1.70, DOOR_B[0] - 0.03, F), 90)
bath_door = p.door('panel_low', (PX2, BATH_DOOR[0] - 0.02, F), 90)
bed_door = p.door('panel_low', (PX2, BED_DOOR[0] - 0.02, F), 90)

# ---------------------------------------------------------------------------------------------------- all 11 real windows
for idx, (wname, kind, a0, a1, panes, drapes, ccol) in enumerate(WINDOWS):
    mid, width = (a0 + a1) / 2, a1 - a0
    if kind == 'F':
        at, facing, wall_d = (mid, YF, F), 90, YF - OY_F
    elif kind == 'W':
        at, facing, wall_d = (XW, mid, F), 0, XW - OX_W
    elif kind == 'E':
        at, facing, wall_d = (XE, mid, F), 180, OX_E - XE
    elif kind == 'C':
        at, facing, wall_d = (XI, mid, F), 0, XI - OX_I
    else:  # 'N'
        at, facing, wall_d = (mid, YB, F), 270, OY_B - YB
    sets.window(p, at, facing, width=width, sill=SILL_R, height=WIN_H, wall=wall_d, panes=panes,
                frame=(238, 234, 224), drapes=drapes, cloth='ah_curtains1', cloth_colour=ccol,
                full_length=False, glass=True, opening=True, seed=10 + idx)

p.opening((DOOR_F[0], OY_F, F), (DOOR_F[1], YF, DOOR_F[3]), axis=1)
p.opening((OX_I, DOOR_B[0], F), (XI, DOOR_B[1], DOOR_B[3]), axis=0)

# ---------------------------------------------------------------------------------------------------- move overlapping dead tree & cut building + night windows
# elmdead_hi stands at the NE corner with branches over the bedroom and back entry; nudge it 7 m south into the side yard.
p.move('elmdead_hi', (766.47, -599.45), (0.0, -7.0, 0.0))

ROOM_FRONT = ((XW - 0.02, YF - 0.02, F - 0.02), (XE + 0.02, YC + 0.02, 3.45))
ROOM_BACK = ((XI - 0.02, YC - 0.02, F - 0.02), (XE + 0.02, YB + 0.02, 3.45))

vis_holes = [
    ((DOOR_F_RAW[0], OY_F - 0.04, 0.680), (DOOR_F_RAW[1], YF + 0.01, DOOR_F_RAW[3])),
    ((OX_I - 0.04, DOOR_B_RAW[0], 0.680), (XI + 0.01, DOOR_B_RAW[1], DOOR_B_RAW[3])),
]
col_holes = [
    ((DOOR_F_RAW[0], OY_F - 0.08, 0.680), (DOOR_F_RAW[1], YF + 0.02, DOOR_F_RAW[3] + 0.01)),
    ((OX_I - 0.08, DOOR_B_RAW[0], 0.680), (XI + 0.02, DOOR_B_RAW[1], DOOR_B_RAW[3] + 0.01)),
]
for _, kind, a0, a1, *_ in WINDOWS:
    if kind == 'F':
        vis_holes.append(((a0, OY_F - 0.04, SILL), (a1, YF + 0.01, HEAD)))
        col_holes.append(((a0, OY_F - 0.08, SILL), (a1, YF + 0.02, HEAD)))
    elif kind == 'W':
        vis_holes.append(((OX_W - 0.04, a0, SILL), (XW + 0.01, a1, HEAD)))
        col_holes.append(((OX_W - 0.08, a0, SILL), (XW + 0.02, a1, HEAD)))
    elif kind == 'E':
        vis_holes.append(((XE - 0.01, a0, SILL), (OX_E + 0.04, a1, HEAD)))
        col_holes.append(((XE - 0.02, a0, SILL), (OX_E + 0.08, a1, HEAD)))
    elif kind == 'C':
        vis_holes.append(((OX_I - 0.04, a0, SILL), (XI + 0.01, a1, HEAD)))
        col_holes.append(((OX_I - 0.08, a0, SILL), (XI + 0.02, a1, HEAD)))
    else:  # 'N'
        vis_holes.append(((a0, YB - 0.01, SILL), (a1, OY_B + 0.04, HEAD)))
        col_holes.append(((a0, YB - 0.02, SILL), (a1, OY_B + 0.08, HEAD)))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_FRONT, **p.in_building(B))
    q = cut.part(q, *ROOM_BACK, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

WOOD_UV = 0.25
parts.append(cut.frame((DOOR_F_RAW[0], OY_F, 0.680), (DOOR_F_RAW[1], YF, DOOR_F_RAW[3]), 1, 'ws_vic_wood1', uv=WOOD_UV))
parts.append(cut.frame((OX_I, DOOR_B_RAW[0], 0.680), (XI, DOOR_B_RAW[1], DOOR_B_RAW[3]), 0, 'ws_vic_wood1', uv=WOOD_UV))

solid = cut.collision(B.collision, *ROOM_FRONT, **p.in_building(B))
solid = cut.collision(solid, *ROOM_BACK, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building


# ---------------------------------------------------------------------------------------------------- helpers
# Reminder of sets.Set facing -> building axes:
#   facing=  0: model(+x)->+y, model(+y)->-x, model(-y)->+x
#   facing= 90: model(+x)->-x, model(+y)->-y, model(-y)->+y
#   facing=180: model(+x)->-y, model(+y)->+x, model(-y)->-x
#   facing=270: model(+x)->+x, model(+y)->+y, model(-y)->-y
def prop(number, x, y, facing, z=F, collide=True, spin=0, back=False, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, -0.03 if back else 0, 0, spin=spin, back=back, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, (-0.03 - thing.size[1] / 2) if back else 0)
        s.mesh.make()
    return thing


def rug(name, x0, y0, x1, y1, tex):
    rs = sets.Set(p, 'rug ' + name, (0, 0, 0), 270, 0)
    rs.mesh.face([(x0, y0, F + 0.014), (x1, y0, F + 0.014), (x1, y1, F + 0.014), (x0, y1, F + 0.014)],
                 (0, 0, 1), tex, fit=True)
    rs.mesh.make()


def bookcase(x, y, facing, width=1.40, height=2.05, seed=0):
    """A warm honey-oak bookcase with rich clothbound book-spine strips (very low triangle count!)."""
    s = sets.Set(p, 'bookcase %d' % seed, (x, y, F), facing, seed)
    bm = s.mesh
    w = width / 2
    bm.box((-w, -0.34, 0.0), (-w + 0.04, -0.01, height), WOOD_FL, (186, 148, 104))
    bm.box((w - 0.04, -0.34, 0.0), (w, -0.01, height), WOOD_FL, (186, 148, 104))
    bm.box((-w + 0.04, -0.04, 0.0), (w - 0.04, -0.01, height), PAINT, (72, 50, 34))
    bm.box((-w, -0.36, height - 0.05), (w, -0.01, height), WOOD_FL, (196, 156, 112))
    bm.box((-w, -0.35, 0.0), (w, -0.01, 0.09), WOOD_FL, (176, 138, 96))
    for lvl, sz in enumerate((0.46, 0.84, 1.22, 1.60)):
        bm.box((-w + 0.04, -0.33, sz), (w - 0.04, -0.04, sz + 0.03), WOOD_FL, (214, 184, 144))
        u0 = (lvl * 0.27 + seed * 0.13) % 1.0
        # Recessed book-row spine face + solid top strip for depth
        bm.face([(-w + 0.05, -0.26, sz + 0.03), (w - 0.05, -0.26, sz + 0.03),
                 (w - 0.05, -0.26, sz + 0.34), (-w + 0.05, -0.26, sz + 0.34)],
                (0, -1, 0), BOOKS_T, uv=[(u0, 1.0), (u0 + 1.1, 1.0), (u0 + 1.1, 0.0), (u0, 0.0)])
        bm.face([(-w + 0.05, -0.26, sz + 0.34), (w - 0.05, -0.26, sz + 0.34),
                 (w - 0.05, -0.04, sz + 0.34), (-w + 0.05, -0.04, sz + 0.34)],
                (0, 0, 1), PAINT, (96, 72, 54), 1.0)
    bm.solid((-w, -0.36, 0.0), (w, -0.01, height))
    s.occupies((-w, -0.36, 0.0), (w, -0.01, height))
    bm.make()


def mug(x, y, z, colour, facing=0, seed=0):
    """Lightweight ceramic mug (~28 tris vs 116 for sets.cup)."""
    s = sets.Set(p, 'mug %d' % seed, (x, y, z), facing, seed)
    mm = s.mesh
    mm.vessel((0, 0, 0.0), 0.095, 0.038, 0.041, 0.075, colour, (76, 48, 30), texture=PAINT, sides=6)
    mm.box((0.036, -0.007, 0.025), (0.056, 0.007, 0.075), PAINT, colour, skip='x')
    mm.make()


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 19)
    q = [(u, -0.02, z - F + w) for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2),
                                            (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- 1. LIVING ROOM (x=-8.90..-1.60, y=-4.64..+1.96)
fp = sets.Set(p, 'fireplace', (-4.50, YC - T_HALF, F), 270, 30)
fm = fp.mesh
fm.box((-1.05, -0.52, 0.0), (1.05, -0.01, 0.10), PAINT, (124, 118, 108))
fm.box((-0.88, -0.44, 0.10), (-0.42, -0.01, 1.18), BRICK_T, (240, 226, 212))
fm.box((0.42, -0.44, 0.10), (0.88, -0.01, 1.18), BRICK_T, (240, 226, 212))
fm.box((-0.42, -0.14, 0.10), (0.42, -0.01, 1.18), PAINT, (36, 28, 24))
fm.box((-0.88, -0.44, 0.88), (0.88, -0.01, 1.18), BRICK_T, (240, 226, 212))
fm.box((-0.46, -0.44, 1.18), (0.46, -0.01, H - F), BRICK_T, (232, 220, 206))
fm.box((-1.04, -0.50, 1.18), (1.04, -0.01, 1.25), WOOD_FL, (206, 170, 128))
for cx in (-0.74, 0.74):
    fm.rod((cx, -0.28, 1.25), (cx, -0.28, 1.44), 0.028, STEEL, (192, 156, 78), sides=4)
    fm.rod((cx, -0.28, 1.44), (cx, -0.28, 1.54), 0.015, PAINT, (246, 240, 224), sides=4)
fm.box((-0.14, -0.34, 1.25), (0.14, -0.20, 1.48), PAINT, WALNUT)
fm.rod((0.0, -0.345, 1.37), (0.0, -0.35, 1.37), 0.065, PAINT, (244, 238, 222), sides=6)
for ex, col in ((-0.16, (218, 92, 28)), (0.02, (240, 122, 36)), (0.18, (202, 76, 24))):
    fm.box((ex - 0.11, -0.32, 0.10), (ex + 0.11, -0.16, 0.15), PAINT, col, light=1.4)
fm.rod((-0.28, -0.26, 0.18), (0.28, -0.22, 0.22), 0.042, WOOD_FL, (92, 62, 38), sides=4)
fm.solid((-1.05, -0.52, 0.0), (1.05, 0.0, 1.25))
fp.occupies((-1.05, -0.52, 0.0), (1.05, 0.0, H - F))
fm.make()

sets.picture(p, (-4.50, YC - T_HALF - 0.44, F), 270,
             image=pictures.photo(local(-12.0, -24.0, 3.0), local(10.0, 6.0, 2.5)),
             width=0.84, height=0.58, z=1.96, mount=0.03, frame=OAK_DARK, seed=31)

# Rug, sofa (front -y -> facing=90 turns front to +y toward fireplace!), coffee table, armchair, rocking chair
rug('living', -6.30, -2.55, -2.40, 0.95, RUG_LIV)
sofa_s = sets.Set(p, 'living sofa', (-4.50, -1.65, F), 90, 31)
sofa_t = sofa_s.game(1706, 0, 0, 0)
sofa_s.solid_game(sofa_t, 0, 0)
sofa_s.mesh.make()

ct = sets.Set(p, 'coffee table', (-4.50, -0.22, F), 270, 32)
cm = ct.mesh
cm.box((-0.62, -0.34, 0.40), (0.62, 0.34, 0.45), WOOD_FL, (216, 184, 144))
for lx in (-0.56, 0.50):
    for ly in (-0.28, 0.22):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.40), PAINT, OAK_DARK)
cm.box((-0.48, -0.22, 0.14), (0.48, 0.22, 0.17), WOOD_FL, (198, 166, 128))
cm.box((-0.26, -0.18, 0.45), (0.20, 0.18, 0.468), PAINT, (124, 146, 126))
cm.vessel((-0.06, 0.02, 0.468), 0.14, 0.085, 0.012, 0.09, (240, 232, 214), (108, 68, 42), sides=6)
cm.box((0.26, -0.14, 0.45), (0.50, 0.12, 0.472), PAINT, (232, 224, 206))
cm.solid((-0.62, -0.34, 0.0), (0.62, 0.34, 0.45))
ct.occupies((-0.62, -0.34, 0.0), (0.62, 0.34, 0.60))
cm.make()
mug(-4.43, -0.05, F + 0.468, (242, 236, 224), 40, seed=33)
mug(-4.61, -0.35, F + 0.468, (176, 128, 132), 210, seed=34)

prop(1735, -2.70, 0.15, 135)          # floral armchair angled toward coffee table & fireplace
prop(2096, -6.95, -3.35, 125)         # wooden rocking chair near triple porch window
sets.standard_lamp(p, (-6.10, -1.55, F), 270, style='uplight', colour=(255, 236, 198), seed=35)

# TV cabinet flush against north wall (west of fireplace, 40 cm clear!), TV centered on top
tv_s = sets.Set(p, 'tv stand', (-7.15, YC - T_HALF, F), 270, 38)
tv_t = tv_s.game(2321, 0, -0.06, back=True)
tv_s.solid_game(tv_t, 0, -0.06 - tv_t.size[1] / 2)
tv_s.mesh.make()
tv_set = sets.Set(p, 'tv', (-7.15, YC - T_HALF - 0.50, F + 0.50), 270, 39)
tv_t2 = tv_set.game(2316, 0, 0, 0)
tv_set.mesh.solid((-0.44, -0.28, 0.0), (0.44, 0.28, 0.72))
tv_set.mesh.make()

# Bookcases flanking fireplace and west wall north of W_W1
bookcase(-2.45, YC - T_HALF, 270, width=1.40, height=2.05, seed=36)
bookcase(XW, 0.85, 0, width=1.40, height=2.05, seed=37)

# Welcome mat & corner potted plants (clear of bookcases and front door swing!)
rug('front_mat', DOOR_F_C - 0.52, -3.68, DOOR_F_C + 0.52, -2.98, MAT_T)
prop(2253, -8.35, -4.10, 0)
prop(2253, -2.10, -4.05, 220)

# ---------------------------------------------------------------------------------------------------- 2. DINING ROOM (x=-1.60..+2.25, y=-4.64..+1.96)
rug('dining', -0.95, -3.05, 1.60, 0.15, RUG_DIN)

dtbl = sets.Set(p, 'dining table', (0.32, -1.65, F), 270, 40)
dm2 = dtbl.mesh
dm2.box((-0.70, -0.45, 0.70), (0.70, 0.45, 0.745), WOOD_FL, (218, 186, 146))
dm2.box((-0.62, -0.37, 0.64), (0.62, 0.37, 0.70), PAINT, OAK_DARK)
for lx in (-0.60, 0.54):
    for ly in (-0.35, 0.29):
        dm2.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.64), PAINT, OAK_DARK)
dm2.box((-0.68, -0.16, 0.745), (0.68, 0.16, 0.752), PAINT, (244, 240, 228))
# Ceramic flower vase with cheerful rose & cream blossoms
dm2.vessel((0.0, 0.0, 0.752), 0.16, 0.062, 0.01, 0.11, (226, 228, 220), (88, 128, 86), sides=6)
for fx, fy, fz, fc in ((0.0, 0.0, 0.935, DUSTY_ROSE), (-0.042, 0.025, 0.915, (238, 228, 210)),
                       (0.042, -0.02, 0.915, BURGUNDY), (-0.015, -0.042, 0.908, (226, 178, 118))):
    dm2.box((fx - 0.022, fy - 0.022, fz - 0.02), (fx + 0.022, fy + 0.022, fz + 0.02), PAINT, fc)
for dx in (-0.34, 0.34):
    for dy in (-0.26, 0.26):
        dm2.face([(dx + 0.115 * math.cos(k * math.pi / 4), dy + 0.115 * math.sin(k * math.pi / 4), 0.754) for k in range(8)],
                 (0, 0, 1), PAINT, (246, 242, 232))
dm2.solid((-0.70, -0.45, 0.0), (0.70, 0.45, 0.745))
dtbl.occupies((-0.70, -0.45, 0.0), (0.70, 0.45, 0.90))
dm2.make()
mug(0.32 - 0.18, -1.65 + 0.28, F + 0.745, (242, 236, 224), 0, seed=41)
mug(0.32 + 0.18, -1.65 - 0.28, F + 0.745, (118, 142, 120), 180, seed=42)

# Four dining chairs (2310 front is -x!): 180 -> +y (north), 0 -> -y (south). Pulled out to ±0.88 for zero clash!
prop(2310, 0.32 - 0.34, -1.65 - 0.88, 180)
prop(2310, 0.32 + 0.34, -1.65 - 0.88, 180)
prop(2310, 0.32 - 0.34, -1.65 + 0.88, 0)
prop(2310, 0.32 + 0.34, -1.65 + 0.88, 0)

# China hutch along east wall of Dining Room (clear of Study doorway y=-0.35..+0.95)
hutch = sets.Set(p, 'china hutch', (PX2 - T_HALF, -2.55, F), 180, 43)
hm = hutch.mesh
hm.box((-0.78, -0.44, 0.0), (0.78, -0.01, 0.86), WOOD_FL, (206, 172, 128))
hm.box((-0.80, -0.46, 0.86), (0.80, -0.01, 0.90), WOOD_FL, (224, 194, 152))
hm.box((-0.74, -0.30, 0.90), (0.74, -0.01, 1.98), WOOD_FL, (198, 162, 118))
hm.box((-0.68, -0.29, 0.96), (0.68, -0.04, 1.92), PAINT, (74, 88, 76))
for sz in (1.28, 1.60):
    hm.box((-0.68, -0.28, sz), (0.68, -0.03, sz + 0.025), WOOD_FL, (218, 186, 146))
    for px in (-0.42, 0.0, 0.42):
        cz = sz + 0.025 + 0.11
        hm.face([(px + 0.095 * math.cos(k * math.pi / 4), -0.125, cz + 0.095 * math.sin(k * math.pi / 4)) for k in range(8)],
                (0, -1, 0), PAINT, (242, 238, 226))
hm.solid((-0.80, -0.46, 0.0), (0.80, 0.0, 1.98))
hutch.occupies((-0.80, -0.46, 0.0), (0.80, 0.0, 2.00))
hm.make()

# Olive damask wallpaper accent above wainscoting on north wall behind state map
sets.wall_finish(p, (1.40, PY_MID - T_HALF, F), 270, width=1.56, height=H - F - 0.08,
                 style='paper', pattern='damask', z0=0.96, seed=44)
sets.picture(p, (1.42, PY_MID - T_HALF - 0.02, F), 270,
             image=pictures.state_map((-200, -1200), (1600, 0), (512, 384)),
             width=0.92, height=0.68, z=1.72, mount=0.03, frame=OAK_DARK, seed=44)
hang(PX1 + T_HALF + 0.005, 0.55, 1.62, 0, PLAQUE_T, 0.54, 0.27, 'plaque')

# ---------------------------------------------------------------------------------------------------- 3. READING & SEWING STUDY (x=+2.25..+6.10, y=-4.64..+1.96)
sets.wall_finish(p, (4.21, PY_MID - T_HALF, F), 270, width=3.78, height=H - F - 0.08,
                 style='paper', pattern='stripe', z0=0.11, seed=45)
rug('study', 3.00, -3.10, 5.45, 0.40, RUG_DIN)
# Writing desk (2008, screen/user side -y) flush against north wall facing south (-y -> facing=270)
desk_s = sets.Set(p, 'writing desk', (4.35, PY_MID - T_HALF, F), 270, 45)
desk_t = desk_s.game(2008, 0, -0.05, back=True)
desk_s.solid_game(desk_t, 0, -0.05 - desk_t.size[1] / 2)
desk_s.mesh.make()
# Office chair (1806, front is +y) facing north (+y -> facing=270!) with explicit solid box
och_s = sets.Set(p, 'study chair', (4.35, PY_MID - T_HALF - 1.38, F), 270, 46)
och_t = och_s.game(1806, 0, 0, 0)
och_s.occupies((-0.28, -0.28, 0.0), (0.28, 0.28, 1.05))
och_s.mesh.solid((-0.28, -0.28, 0.0), (0.28, 0.28, 1.05))
och_s.mesh.make()
# Compact low-poly desk telephone on the writing desk
tel = sets.Set(p, 'desk phone', (4.85, PY_MID - T_HALF - 0.36, F + 0.75), 270, 46)
tm = tel.mesh
tm.box((-0.09, -0.10, 0.0), (0.09, 0.08, 0.075), PAINT, (68, 64, 58))
tm.box((-0.11, -0.04, 0.075), (0.11, 0.02, 0.11), PAINT, (58, 54, 50))
tm.make()

# Sewing table & thread spools on west wall
sew = sets.Set(p, 'sewing table', (PX2 + T_HALF, -2.55, F), 0, 47)
sm = sew.mesh
sm.box((-0.66, -0.52, 0.71), (0.66, -0.02, 0.75), WOOD_FL, (218, 188, 148))
for lx in (-0.60, 0.54):
    for ly in (-0.46, -0.08):
        sm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.71), PAINT, OAK_DARK)
sm.box((-0.24, -0.34, 0.75), (0.14, -0.18, 0.80), PAINT, (52, 58, 56))
sm.box((0.02, -0.32, 0.75), (0.14, -0.20, 0.98), PAINT, (52, 58, 56))
sm.box((-0.24, -0.30, 0.90), (0.14, -0.22, 0.98), PAINT, (52, 58, 56))
sm.box((0.26, -0.44, 0.75), (0.58, -0.14, 0.81), PAINT, DUSTY_ROSE)
sm.box((0.28, -0.42, 0.81), (0.56, -0.16, 0.86), PAINT, (216, 224, 212))
for i, col in enumerate((BURGUNDY, SAGE, (218, 186, 112))):
    sm.rod((-0.52 + i * 0.075, -0.18, 0.75), (-0.52 + i * 0.075, -0.18, 0.82), 0.022, PAINT, col, sides=6)
sm.solid((-0.66, -0.52, 0.0), (0.66, -0.02, 0.75))
sew.occupies((-0.66, -0.52, 0.0), (0.66, -0.02, 1.00))
sm.make()
# Sewing chair (1720 front is -y -> facing=180 points -y to -x west toward table!)
prop(1720, PX2 + T_HALF + 0.92, -2.55, 180)

bookcase(XE, 0.45, 180, width=1.40, height=2.05, seed=48)
prop(1735, 4.95, -2.10, 220)
# Compact iron torchere uplight in the Study corner (matches Living Room uplight)
sl = sets.Set(p, 'study uplight', (5.35, -3.55, F), 270, 49)
slm = sl.mesh
slm.rod((0, 0, 0), (0, 0, 0.04), 0.16, STEEL, (50, 52, 56), sides=6)
slm.rod((0, 0, 0.04), (0, 0, 1.64), 0.015, STEEL, (50, 52, 56), sides=5)
slm.rod((0, 0, 1.62), (0, 0, 1.77), 0.05, PAINT, (255, 236, 198), sides=8, caps=False, end_radius=0.19, inside=True)
slm.solid((-0.16, -0.16, 0), (0.16, 0.16, 1.77))
sl.occupies((-0.19, -0.19, 0), (0.19, 0.19, 1.77))
slm.make()

# ---------------------------------------------------------------------------------------------------- 4. KITCHEN (x=-1.60..+2.25, y=+1.96..+6.80)
sets.kitchen(p, (PX2 - T_HALF, 5.02, F), 180, units=('fridge', 'sink', 'cooker'), style='green',
             splash=None, wall_shelf=True, things=2, seed=50)
# Single clean backsplash face right against PX2 - T_HALF (avoids one-sided open box edge)
spl = sets.Set(p, 'kitchen backsplash', (PX2 - T_HALF - 0.015, 5.02, F), 180, 50)
spl.mesh.face([(-1.67, 0.0, 0.90), (1.67, 0.0, 0.90), (1.67, 0.0, 1.50), (-1.67, 0.0, 1.50)],
              (0, -1, 0), 'mp_gs_kitchwall', (236, 240, 232), 1.2)
spl.mesh.make()

kt = sets.Set(p, 'breakfast table', (-0.30, 4.75, F), 270, 51)
km = kt.mesh
km.rod((0, 0, 0.70), (0, 0, 0.745), 0.44, WOOD_FL, (224, 196, 156), sides=8)
km.rod((0, 0, 0.03), (0, 0, 0.70), 0.045, PAINT, OAK_DARK, sides=5)
km.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), PAINT, OAK_DARK)
km.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), PAINT, OAK_DARK)
km.vessel((0.02, -0.04, 0.745), 0.12, 0.07, 0.01, 0.08, (238, 232, 214), (108, 70, 42), sides=6)
km.solid((-0.44, -0.44, 0.0), (0.44, 0.44, 0.745))
kt.occupies((-0.44, -0.44, 0.0), (0.44, 0.44, 0.90))
km.make()
mug(-0.12, 4.92, F + 0.745, (242, 236, 224), 30, seed=52)
mug(-0.48, 4.58, F + 0.745, (118, 142, 120), 210, seed=53)
# Breakfast chairs (1720 front is -y): north chair facing south (-y -> 270), south chair facing north (+y -> 90)!
prop(1720, -0.30, 5.52, 270)
prop(1720, -0.30, 3.98, 90)

hang(XI + 0.005, 2.75, 1.65, 0, CAL_T, 0.48, 0.48, 'calendar')

# ---------------------------------------------------------------------------------------------------- 5. UTILITY & LAUNDRY ROOM (x=+2.25..+6.10, y=+1.96..+4.65)
sets.washers(p, (4.35, PY_LAUN - T_HALF, F), 270, count=2, dryers=False, colour=(242, 240, 232), baskets=1, seed=55)
ls = sets.Set(p, 'linen shelves', (XE, 3.30, F), 180, 56)
lsm = ls.mesh
for lx in (-0.64, 0.60):
    lsm.box((lx, -0.40, 0.0), (lx + 0.04, -0.02, 1.92), PAINT, (226, 220, 206))
for sz in (0.14, 0.62, 1.10, 1.58):
    lsm.box((-0.62, -0.39, sz), (0.62, -0.02, sz + 0.03), PAINT, (234, 228, 214))
for i, (sz, col) in enumerate(((0.65, CREAM), (0.65, SAGE), (1.13, DUSTY_ROSE), (1.61, (196, 208, 216)))):
    ox = -0.34 + (i % 2) * 0.56
    lsm.box((ox - 0.18, -0.34, sz), (ox + 0.18, -0.08, sz + 0.14), PAINT, col)
lsm.solid((-0.64, -0.40, 0.0), (0.64, -0.02, 1.92))
ls.occupies((-0.64, -0.40, 0.0), (0.64, -0.02, 1.92))
lsm.make()

# ---------------------------------------------------------------------------------------------------- 6. BATHROOM (x=+2.25..+6.10, y=+4.65..+8.15)
sets.bathroom(p, (4.18, PY_LAUN + T_HALF, F), 90, width=3.50, mirror='cabinet', basin=2523,
              tiles='mp_gs_kitchwall', tile_colour=(228, 236, 228), towel=(118, 146, 122), tub=True, seed=58)

# ---------------------------------------------------------------------------------------------------- 7. BACK ENTRY & GARDEN NOOK (x=-1.60..+2.25, y=+6.80..+11.96)
rug('back_mat', XI + 0.06, DOOR_B_C - 0.52, XI + 0.80, DOOR_B_C + 0.52, MAT_T)

# Vertical honey boards behind the coat bench between bath_door and bed_door
sets.wall_finish(p, (PX2 - T_HALF, 9.28, F), 180, width=2.64, height=H - F - 0.08,
                 style='boards', upright=True, colour=(228, 206, 178), z0=0.11, seed=60)
# Coat bench along east wall between bath_door (7.96) and bed_door (10.60), clear of ALL door swings!
bench = sets.Set(p, 'coat bench', (PX2 - T_HALF - 0.02, 9.25, F), 180, 60)
bnm = bench.mesh
bnm.box((-0.52, -0.38, 0.42), (0.52, -0.02, 0.46), WOOD_FL, (214, 180, 138))
bnm.box((-0.48, -0.36, 0.0), (-0.42, -0.04, 0.42), PAINT, OAK_DARK)
bnm.box((0.42, -0.36, 0.0), (0.48, -0.04, 0.42), PAINT, OAK_DARK)
bnm.box((-0.48, -0.32, 0.14), (0.48, -0.08, 0.17), WOOD_FL, (194, 162, 124))
bnm.box((-0.52, -0.06, 1.56), (0.52, -0.02, 1.66), WOOD_FL, (198, 164, 122))
for px in (-0.36, -0.12, 0.12, 0.36):
    bnm.rod((px, -0.06, 1.61), (px, -0.13, 1.63), 0.014, STEEL, (186, 152, 74), sides=4)
bnm.solid((-0.52, -0.38, 0.0), (0.52, -0.02, 0.46))
bench.occupies((-0.52, -0.38, 0.0), (0.52, -0.02, 1.70))
bnm.make()

# Garden potting table along north wall west of W_N1 (0.87..1.72), clear of corner plant (-1.10, 11.40)
pot = sets.Set(p, 'potting table', (0.10, YB, F), 270, 61)
ptm = pot.mesh
ptm.box((-0.46, -0.44, 0.72), (0.46, -0.02, 0.76), WOOD_FL, (210, 176, 134))
for lx in (-0.42, 0.36):
    for ly in (-0.40, -0.08):
        ptm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.72), PAINT, OAK_DARK)
for px, r, h in ((-0.26, 0.08, 0.14), (-0.04, 0.065, 0.11)):
    ptm.rod((px, -0.22, 0.76), (px, -0.22, 0.76 + h), r * 0.75, PAINT, (176, 98, 66), sides=6, end_radius=r)
    ptm.rod((px, -0.22, 0.76 + h), (px, -0.22, 0.76 + h + 0.02), r * 1.04, PAINT, (168, 92, 62), sides=6)
ptm.rod((0.24, -0.22, 0.76), (0.24, -0.22, 0.94), 0.075, STEEL, (88, 128, 96), sides=6)
ptm.rod((0.18, -0.22, 0.82), (0.06, -0.22, 0.96), 0.015, STEEL, (88, 128, 96), sides=4)
ptm.solid((-0.46, -0.44, 0.0), (0.46, -0.02, 0.76))
pot.occupies((-0.46, -0.44, 0.0), (0.46, -0.02, 1.00))
ptm.make()

prop(2253, -1.10, 11.40, 20)
sets.picture(p, (-0.15, YB, F), 270,
             image=pictures.photo(local(15.0, 22.0, 3.0), local(-4.0, 4.0, 2.0)),
             width=0.80, height=0.56, z=1.72, mount=0.03, frame=OAK_DARK, seed=62)

# ---------------------------------------------------------------------------------------------------- 8. MASTER BEDROOM (x=+2.25..+6.10, y=+8.15..+11.96)
# Dusty-rose floral wallpaper accent behind the headboard
sets.wall_finish(p, (4.21, PY_BED + T_HALF, F), 90, width=3.78, height=H - F - 0.08,
                 style='paper', pattern='floral', z0=0.11, seed=66)
# Bed centered at x=4.05 with 1 nightstand on east side (seed=66) — clear of W_E3 drapes, west dresser & wardrobe!
bed_s = sets.bed(p, (4.05, PY_BED + T_HALF - 0.03, F), 90, model=1794, stands=1, lamp=False, rug=RUG_BED, seed=66)
# Custom cream-linen & brass bedside lamp resting squarely on nightstand top (z=1.470, center x=5.39, y=8.61)
bl = sets.Set(p, 'bedside lamp', (5.39, 8.61, 1.470), 270, 66)
bl.mesh.rod((0, 0, 0.0), (0, 0, 0.03), 0.075, STEEL, (186, 152, 82), sides=6)
bl.mesh.rod((0, 0, 0.03), (0, 0, 0.22), 0.012, STEEL, (186, 152, 82), sides=5)
bl.mesh.rod((0, 0, 0.19), (0, 0, 0.37), 0.13, PAINT, (246, 232, 198), sides=8, caps=False, end_radius=0.08, inside=True)
bl.mesh.make()
# Custom honey-oak chest of drawers (1.12 x 0.44 m) flush against west wall south of bed_door
dr = sets.Set(p, 'bedroom dresser', (PX2 + T_HALF, 9.25, F), 0, 67)
drm = dr.mesh
drm.box((-0.56, -0.44, 0.0), (0.56, -0.01, 0.88), WOOD_FL, (204, 168, 124))
drm.box((-0.58, -0.46, 0.88), (0.58, -0.01, 0.92), WOOD_FL, (224, 192, 150))
for dz in (0.14, 0.38, 0.62):
    drm.box((-0.50, -0.455, dz), (0.50, -0.44, dz + 0.19), WOOD_FL, (186, 150, 108))
    for px in (-0.24, 0.24):
        drm.box((px - 0.04, -0.47, dz + 0.08), (px + 0.04, -0.455, dz + 0.11), STEEL, (192, 158, 78))
drm.solid((-0.58, -0.46, 0.0), (0.58, 0.0, 0.92))
dr.occupies((-0.58, -0.46, 0.0), (0.58, 0.0, 1.00))
drm.make()
# Wardrobe flush against north wall east of W_N2 (x=4.06..6.04, y=11.33..11.96 -> clear of bed free space!)
prop(2307, 5.05, YB, 270, back=True)

# ---------------------------------------------------------------------------------------------------- ceiling lamps (varied styles from SETS.md)
# Living room domes sit centered between the exposed timber ceiling beams (beams at -8.55, -6.92, -5.28, -3.65, -2.02).
sets.ceiling_lamps(p, (-4.47, -1.35, F), 270, H - F, rows=1, columns=2, spacing=(3.26, 2.0), style='dome', colour=(255, 240, 206), seed=70)
sets.ceiling_lamps(p, (0.32, -1.35, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='globe', colour=(255, 242, 212), seed=71)
sets.ceiling_lamps(p, (4.20, -1.35, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dish', colour=(162, 188, 160), seed=72)
sets.ceiling_lamps(p, (0.20, 4.40, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(255, 246, 224), seed=73)
sets.ceiling_lamps(p, (4.20, 3.30, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='tube', colour=(242, 250, 238), seed=74)
sets.ceiling_lamps(p, (4.20, 6.40, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='panel', colour=(244, 248, 242), seed=75)
sets.ceiling_lamps(p, (0.25, 9.40, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='lantern', colour=(255, 224, 168), seed=76)
sets.ceiling_lamps(p, (4.20, 10.10, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dome', colour=(255, 238, 204), seed=77)

# ---------------------------------------------------------------------------------------------------- people & daily life (retired couple + visiting neighbor)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(XW, YF, 0.2), *local(XE, YB, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)

p.ini = '''[Indoor.CoupleDillimore]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
h.point('street', -3.09, -9.20, -0.06)
h.point('porch', -3.09, -5.50, 0.685)
h.point('entry', -3.09, -3.50, F)
h.point('liv_mid', -2.75, -1.40, F)
h.point('liv_front_e', -3.00, -0.82, F)
h.point('liv_front', -4.50, -0.82, F)
h.point('liv_arm_c', -3.55, -0.15, F)
h.point('liv_arm_p', -3.45, 0.70, F)
h.point('liv_rock_w', -6.20, -2.45, F)
h.point('liv_rock_p', -7.25, -2.45, F)
h.point('din_arch', -1.60, -1.40, F)
h.point('din_w', -1.15, -1.40, F)
h.point('din_nw_c', -1.15, 0.25, F)
h.point('din_n', -0.10, 0.25, F)
h.point('din_e', 1.20, 0.25, F)
h.point('study_door', 2.25, 0.30, F)
h.point('study_mid', 3.30, 0.25, F)
h.point('study_desk_p', 3.30, 0.75, F)
h.point('study_rug', 3.95, -1.15, F)
h.point('study_s', 3.95, -2.90, F)
h.point('study_arm_p', 4.10, -2.95, F)
h.point('kitch_door', -0.10, 1.96, F)
h.point('kitch_mid', -0.10, 3.25, F)
h.point('kitch_e', 0.85, 3.25, F)
h.point('kitch_sink', 0.85, 4.95, F)
h.point('laundry_door', 2.25, 2.70, F)
h.point('laundry_mid', 3.60, 3.20, F)
h.point('back_arch', -0.10, 6.80, F)
h.point('back_mid', 0.30, 8.60, F)
h.point('back_pot', 0.10, 10.65, F)
h.point('bed_door', 2.25, 11.05, F)
h.point('bed_mid', 3.55, 11.05, F)

h.link('street', 'porch', 'entry', 'liv_mid', 'din_arch', 'din_w', 'din_nw_c', 'din_n', 'din_e', 'study_door', 'study_mid', 'study_desk_p')
h.link('liv_mid', 'liv_front_e', 'liv_front')
h.link('liv_front_e', 'liv_arm_c', 'liv_arm_p')
h.link('entry', 'liv_rock_w', 'liv_rock_p')
h.link('study_mid', 'study_rug', 'study_s', 'study_arm_p')
h.link('din_n', 'kitch_door', 'kitch_mid', 'kitch_e', 'kitch_sink')
h.link('kitch_e', 'laundry_door', 'laundry_mid')
h.link('kitch_sink', 'back_arch', 'back_mid', 'back_pot')
h.link('back_pot', 'bed_door', 'bed_mid')

h.away(-3.09, -20.0, -0.88)

# Spots (all clear, front-approached; animations never exceed life.c variant counts)
# For models with front -y: facing F points to (cos(F), sin(F)) in building frame.
h.spot('sofa', 'liv_front', (-4.50, -1.43), (0, 1), 'sit', F, up=0.05)
h.spot('armchair', 'liv_arm_p', (-2.70, 0.15), (-0.707, 0.707), 'sit', F, up=0.05)
h.spot('rocker', 'liv_rock_p', (-6.95, -3.35), (-0.574, 0.819), 'sit', F, up=0.05)
h.spot('study_desk', 'study_desk_p', (4.35, PY_MID - T_HALF - 1.38), (0, 1), 'at_table', F, up=0.05)
h.spot('study_chair', 'study_arm_p', (4.95, -2.10), (-0.766, -0.643), 'sit', F, up=0.05)
h.spot('kitch_sink', 'kitch_sink', (1.15, 5.02), (1, 0), 'wash', F)
h.spot('kitch_stand', 'kitch_mid', (-0.30, 3.25), (0, 1), 'stand', F)
h.spot('laundry', 'laundry_mid', (4.05, 3.45), (0, 1), 'look', F)
h.spot('garden', 'back_pot', (0.10, 10.95), (0, 1), 'look', F)
h.spot('bed_check', 'bed_mid', (3.55, 11.05), (1, -1), 'stand', F)
h.spot('din_host', 'din_n', (-0.10, 0.25), (0, -1), 'talk', F)
h.spot('back_chat', 'back_mid', (1.20, 9.25), (-1, 0), 'talk', F)
h.spot('liv_chat', 'liv_mid', (-2.95, -1.40), (-1, 0), 'talk', F)

# Retired couple (live here) + neighbor lady (visits 10:00-16:00)
h.person(32, 'man', {0: 'bed_check', 7: 'kitch_stand', 8: 'garden', 10: 'out', 12: 'study_desk', 14: 'sofa', 17: 'study_desk', 19: 'din_host', 21: 'sofa'})
h.person(31, 'woman', {0: 'sofa', 7: 'kitch_sink', 9: 'laundry', 11: 'kitch_sink', 12: 'din_host', 14: 'liv_chat', 16: 'out', 18: 'kitch_sink', 20: 'laundry'})
h.person(88, 'woman', {0: 'out', 10: 'back_chat', 12: 'rocker', 14: 'din_host', 16: 'out'})

# ---------------------------------------------------------------------------------------------------- goals & eyes
p.street = local(-3.09, -7.85, 0.4)
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'living entry': (DOOR_F_C, -3.20),
    'fireplace': (-4.50, 0.90),
    'dining table': (-0.95, -1.65),
    'study desk': (3.55, 0.15),
    'sewing corner': (3.65, -2.55),
    'kitchen': (-0.10, 3.25),
    'utility laundry': (3.60, 3.20),
    'bathroom': (3.60, 6.75),
    'back entry': (-0.30, 8.45),
    'bedroom': (3.55, 11.15),
}.items()}

EYES = [local(*q) for q in (
    (-3.09, -3.20, F + 1.60), (-5.80, -2.60, F + 1.60), (-4.20, 0.80, F + 1.60),
    (-0.20, -3.30, F + 1.60), (0.30, 0.80, F + 1.60),
    (3.70, -0.40, F + 1.60), (4.20, -3.40, F + 1.60),
    (-0.10, 3.10, F + 1.60), (0.60, 5.80, F + 1.60),
    (3.60, 3.10, F + 1.60), (3.60, 6.80, F + 1.60),
    (-0.20, 8.45, F + 1.60), (0.20, 10.60, F + 1.60),
    (3.55, 11.10, F + 1.60), (5.30, 11.10, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-3.0, -16.8, 2.3), (-3.0, -4.6, 1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-1.4, 3.6, 26.0), (-1.4, 3.62, 0.0), (1280, 800), 52, cut=B.position[2] + 2.85)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-2.50, -3.70, F + 1.62), (-5.35, 0.80, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.10, -3.20, F + 1.62), (0.85, 0.40, F + 1.10), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    kitchen = look((-0.90, 2.40, F + 1.62), (1.35, 5.40, F + 1.10), (1280, 800), 80)
    kitchen.save(os.path.join(folder, 'kitchen.png'))
    bedroom = look((2.95, 11.45, F + 1.62), (4.60, 8.60, F + 1.05), (1280, 800), 80)
    bedroom.save(os.path.join(folder, 'bedroom.png'))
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
