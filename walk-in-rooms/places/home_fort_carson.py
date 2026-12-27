"""The Miller Family Bungalow (HomeFortCarson): des_bighus03 at -253, 1051 in Fort Carson, Bone County.

A lived-in 1992 desert ranch home with a covered wooden front porch, American flags, and gravel side driveway.
des_bighus03 (model 3303) appears 6 times on the map, so we give our modified building its own model number
(101540, ar_hfc_bighus) and swap only this instance via [Map] Swap=.

Layout (inner floor 14.60 m x 5.60 m, floor F=-0.82, ceiling H=1.48):
- Living & Dining Room (west, x=-4.64..3.00): sofa, armchair, coffee table, TV stand, woven Southwest rug,
  oak bookshelf, family dining table with 4 chairs, wooden sideboard, front porch door D1 and north driveway door D0.
- Kitchen & Pantry/Breakfast Nook (center, x=3.12..6.48): cased archway from dining room, green steel-and-enamel
  kitchen run aligned with high north window W8 (fridge, sink right under W8, cooker with rings & knobs),
  pantry shelves, compact washer, small breakfast table for two near W4, and the 1992 Fort Carson Rain Gauge Log.
- Master Bedroom (east, x=6.60..9.96): swinging panel door, double bed centered on the solid east pier between
  W10 and W11 with nightstands and lamps, dresser/cabinet, reading chair by W5.
- En-Suite Bathroom (north-east, x=6.60..8.80, y=-3.90..-2.00): swinging panel door, sage-and-cream ceramic tile,
  pedestal basin with taps and framed mirror west of high window W9, toilet, towel bar and cotton bath mat.

All 2 exterior doors (panel_low, 0.95 x 1.92) and all 12 painted windows are real and cut cleanly to match des_bighus03.
Three residents have daily schedules via life.Home (Ed, Martha and Carla, coming and going by the north driveway door). No music (silent home).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('HomeFortCarson', 'des_bighus03', (-253, 1051), 101540, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Building frame (des_bighus03 is aligned with world axes, ANGLE = 0.0 deg):
# Outer walls: x = -4.844 (west porch) to 10.156 (east gable), y = -7.797 (south yard) to -1.797 (north driveway).
# Porch & north landing floor: z = -0.836. Eaves: z = 1.516. Roof ridge at y=-4.797: z = 2.883.
F = -0.79                          # 4.6 cm over the wood porch and the north landing (-0.836)
H = 1.48                           # 2.30 m flat ceiling (clears 2.03 m doors and stays under 1.516 eaves)
X0, X1 = -4.64, 9.96               # inner west & east walls (14.60 m long, 0.20 m wall thickness)
Y0, Y1 = -7.60, -2.00              # inner south & north walls (5.60 m wide, 0.20 m wall thickness)

# Partition walls (0.12 m thick)
PA0, PA1 = 3.00, 3.12              # Living/Dining | Kitchen (x = 3.00..3.12)
ARCH_Y0, ARCH_Y1 = -4.90, -3.70    # 1.20 m wide open archway
ARCH_Z1 = F + 2.08                 # 1.26 m world-local height

PB0, PB1 = 6.48, 6.60              # Kitchen | Bedroom (x = 6.48..6.60)
DOOR_BED_C = -5.85                 # swinging panel door (0.95 x 2.10, clear opening 0.89 x 2.07), south of bed
DOOR_BED = (DOOR_BED_C - 0.445, DOOR_BED_C + 0.445, F + 2.07)

# En-suite Bathroom inside east end: x = 6.60..8.80, y = -3.90..-2.00 (2.20 x 1.90 m)
BX1, BY0 = 8.80, -3.90
BWT = 0.10                         # bathroom interior wall thickness (wall spans y=-4.00..-3.90, x=8.80..8.90)
DOOR_BATH_C = 7.18                 # swinging panel door on west end of bathroom south wall (clear of bed!)
DOOR_BATH = (DOOR_BATH_C - 0.445, DOOR_BATH_C + 0.445, F + 2.07)

# Exact exterior painted doors measured from des_bighus03 (des_adobedoor1, 1.00 x 2.031 m):
# Both use panel_low (0.95 x 1.92 m) -> clear opening 0.89 x 1.89 m with painted wood casing filling the trim gap.
DOOR_W_RAW = (-7.500, -6.500, -0.836, 1.195)
DOOR_W_C = -7.000
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 1.89)

DOOR_N_RAW = (1.359, 2.359, -0.836, 1.195)
DOOR_N_C = 1.859
DOOR_N = (DOOR_N_C - 0.445, DOOR_N_C + 0.445, F + 1.89)

# Exact exterior painted windows measured from des_bighus03 (sw_wind09):
# (a0, a1, z0, z1) in building local frame
WIN_W = ((-6.258, -4.789, -0.164, 1.195), (-3.375, -2.695, -0.164, 1.195))           # W0, W1
WIN_S = ((-3.688, -2.023, -0.164, 1.195), (-0.609, 1.148, -0.164, 1.195),             # W2, W3
         (4.273, 5.023, -0.164, 1.195), (7.375, 8.172, -0.164, 1.195))                # W4, W5
WIN_N = ((-2.445, -1.766, -0.164, 1.195), (-0.914, 0.555, -0.164, 1.195),             # W6, W7
         (4.273, 5.023, 0.328, 1.195), (7.375, 8.172, 0.328, 1.195))                  # W8, W9 (high sill!)
WIN_E = ((-6.586, -5.930, -0.164, 1.195), (-3.844, -3.164, -0.164, 1.195))            # W10, W11

# ---------------------------------------------------------------------------------------------------- textures
# Hand-troweled warm desert adobe clay plaster (floor-to-ceiling living/dining walls)
CLAY_WALL = p.texture('hfc_clay', sets._clay_image(), plain=True)
# Vintage tan stripe wallpaper (floor-to-ceiling bedroom walls)
BED_PAPER = p.texture('ah_wpaper13', like=('contachou1_lae2', 'ah_wpaper13'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (242, 234, 214)
PLASTER_COL = (240, 230, 208)
KITCH_COL = (232, 238, 224)
INK = (44, 36, 28)
TERRA = (162, 82, 54)
SAGE = (104, 128, 112)
NAVY = (48, 72, 94)
OAK_DARK = (106, 70, 44)
OAK_MID = (158, 112, 72)
TRIM_COL = (234, 226, 210)
FRAME_COL = (86, 62, 44)
STEEL = sets.STEEL

# Warm honey-oak floorboards (living/dining/bedroom)
rng = np.random.RandomState(21)
plank = np.zeros((128, 128, 3), dtype=float)
plank[:, :] = (162, 118, 76)
for row in range(8):
    y0 = row * 16
    plank[y0:y0 + 16, :] += rng.uniform(-12, 12)
    plank[y0:y0 + 1, :] -= 40
    joint = (row * 47 + 19) % 128
    plank[y0:y0 + 16, joint:joint + 1] -= 34
plank += rng.normal(0, 4, (128, 128, 1))
WOOD_FLOOR = p.texture('hfc_plank', Image.fromarray(np.clip(plank, 0, 255).astype(np.uint8)), plain=True)

# Warm plaster wall texture
plaster = np.random.RandomState(22).normal(236, 4, (64, 64, 1)).repeat(3, 2)
PLASTER = p.texture('hfc_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Pine wainscoting
rng_w = np.random.RandomState(23)
wain = np.zeros((128, 128, 3), dtype=float)
wain[:, :] = (176, 134, 90)
for x in range(0, 128, 16):
    wain[:, x:x + 16] += rng_w.uniform(-10, 10)
    wain[:, x:x + 1] -= 36
wain += rng_w.normal(0, 4, (128, 128, 1))
WAINSCOT = p.texture('hfc_wain', Image.fromarray(np.clip(wain, 0, 255).astype(np.uint8)), plain=True)

# Kitchen cream & sage checked vinyl floor tile
kt = Image.new('RGB', (128, 128), (228, 222, 204))
dkt = ImageDraw.Draw(kt)
dkt.rectangle((0, 0, 63, 63), fill=(154, 174, 152))
dkt.rectangle((64, 64, 127, 127), fill=(154, 174, 152))
for g in (0, 63, 64, 127):
    dkt.line((0, g, 127, g), fill=(176, 172, 160))
    dkt.line((g, 0, g, 127), fill=(176, 172, 160))
KITCH_TILE = p.texture('hfc_ktile', Image.fromarray(np.clip(np.asarray(kt, float) + rng.normal(0, 4, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Bathroom pale blue-sage ceramic tile (floor & wainscot)
bt = Image.new('RGB', (128, 128), (218, 228, 224))
dbt = ImageDraw.Draw(bt)
for r in range(4):
    for c in range(4):
        col = (196, 214, 210) if (r + c) % 2 else (228, 234, 230)
        dbt.rectangle((c * 32 + 1, r * 32 + 1, c * 32 + 30, r * 32 + 30), fill=col)
BATH_TILE = p.texture('hfc_btile', Image.fromarray(np.clip(np.asarray(bt, float) + rng.normal(0, 3, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Woven Southwest living-room rug (cream, terracotta, navy & sage — clearly woven, never dirt-like!)
rug = Image.new('RGB', (256, 256), (232, 220, 194))
dr = ImageDraw.Draw(rug)
dr.rectangle((8, 8, 247, 247), outline=TERRA, width=10)
dr.rectangle((24, 24, 231, 231), outline=NAVY, width=6)
dr.rectangle((38, 38, 217, 217), outline=SAGE, width=4)
for k in range(3):
    cx, cy = 128, 68 + k * 60
    dr.polygon([(cx, cy - 22), (cx + 42, cy), (cx, cy + 22), (cx - 42, cy)], fill=TERRA if k != 1 else NAVY)
    dr.polygon([(cx, cy - 12), (cx + 22, cy), (cx, cy + 12), (cx - 22, cy)], fill=(238, 228, 204))
    dr.polygon([(cx, cy - 5), (cx + 9, cy), (cx, cy + 5), (cx - 9, cy)], fill=SAGE)
for y in range(28, 230, 16):
    dr.rectangle((14, y, 22, y + 6), fill=NAVY)
    dr.rectangle((233, y, 241, y + 6), fill=NAVY)
RUG_T = p.texture('hfc_rug', rug, plain=True)

# Welcome mat (clean woven navy-and-cream stripe)
mat = Image.new('RGB', (128, 64), (102, 74, 52))
dm = ImageDraw.Draw(mat)
for i in range(4, 64, 8):
    dm.rectangle((0, i, 127, i + 3), fill=(68, 48, 34))
dm.rectangle((8, 8, 119, 55), outline=(224, 206, 172), width=3)
dm.text((64, 32), 'WELCOME', font=font(18, 'arialbd'), fill=(234, 222, 196), anchor='mm')
MAT_T = p.texture('hfc_mat', mat)

# Subtle 1992 joke: Fort Carson Rain Gauge Log pinned in the kitchen
rlog = Image.new('RGB', (256, 256), (246, 242, 228))
drl = ImageDraw.Draw(rlog)
drl.rectangle((4, 4, 251, 251), outline=OAK_DARK, width=5)
drl.rectangle((10, 10, 245, 56), fill=SAGE)
drl.text((128, 24), 'FORT CARSON', font=font(18, 'georgiab'), fill=CREAM, anchor='mm')
drl.text((128, 44), 'RAIN LOG  1992', font=font(14, 'arialbd'), fill=(242, 226, 152), anchor='mm')
months = [
    ('Jan', '0.0 in'), ('Feb', 'trace'), ('Mar', '0.0 in'), ('Apr', '0.0 in'),
    ('May', '0.0 in'), ('Jun', '0.0 in'), ('Jul', '0.0 in'), ('Aug', 'maybe?'),
]
for i, (mo, val) in enumerate(months):
    yy = 74 + i * 20
    drl.text((34, yy), mo, font=font(15, 'arialbd'), fill=INK, anchor='lm')
    drl.text((222, yy), val, font=font(15, 'arialbd'), fill=TERRA if 'maybe' in val else NAVY, anchor='rm')
    drl.line((28, yy + 10, 228, yy + 10), fill=(210, 204, 188), width=1)
drl.text((128, 236), 'Bucket checked daily - Ed', font=font(12, 'arial'), fill=OAK_DARK, anchor='mm')
RAINLOG_T = p.texture('hfc_rainlog', rlog)

# Framed 1992 August calendar (Bone County)
cal = Image.new('RGB', (256, 256), (244, 238, 224))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=NAVY)
dc.text((128, 28), 'BONE COUNTY', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 53), 'AUGUST 1992', font=font(17, 'arialbd'), fill=(238, 214, 134), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 88), ch, font=font(15, 'arialbd'), fill=TERRA if i == 0 else NAVY, anchor='mm')
dc.line((10, 100, 246, 100), fill=(182, 176, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 118 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=TERRA, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('hfc_cal', cal)

# Clean mirror texture for bathroom (subtle silver-blue glass sheen)
mir = Image.new('RGB', (128, 128), (192, 212, 222))
dmir = ImageDraw.Draw(mir)
for i in range(-128, 256, 36):
    dmir.line((i, 0, i - 128, 128), fill=(214, 228, 236), width=12)
MIRROR_T = p.texture('hfc_mirror', mir, plain=True)

# Soft woven bath mat (teal/sage)
bmat = Image.new('RGB', (64, 64), (92, 146, 142))
dbm = ImageDraw.Draw(bmat)
dbm.rectangle((5, 5, 58, 58), outline=(146, 192, 186), width=3)
BATHMAT_T = p.texture('hfc_bmat', bmat, plain=True)

# Table runner (cream & terracotta stripe)
run = Image.new('RGB', (128, 64), (232, 222, 198))
drun = ImageDraw.Draw(run)
for yy in (4, 12, 48, 56):
    drun.rectangle((0, yy, 127, yy + 4), fill=TERRA)
drun.rectangle((0, 28, 127, 36), fill=SAGE)
RUNNER_T = p.texture('hfc_runner', run, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell & partitions
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), bands=None, skirt_col=FRAME_COL):
    if bands is None:
        bands = ((F, H, CLAY_WALL, 1.8, (238, 218, 192)),)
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
    # Skirting, optional dado rail, and cream cornice
    rails = [(F, F + 0.09, skirt_col, 0.018), (H - 0.06, H, TRIM_COL, 0.020)]
    if len(bands) > 1:
        rails.append((bands[0][1] - 0.02, bands[0][1] + 0.025, OAK_DARK, 0.020))
    for z0, z1, col, thick in rails:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PLASTER, col)


def solid_wall(axis, at, a0, a1, out, thick=0.08, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floors by room
flat(X0, Y0, PA0, Y1, F, True, WOOD_FLOOR, 1.1)          # Living & Dining
flat(PA0, Y0, PB0, Y1, F, True, KITCH_TILE, 0.72)         # Kitchen & Pantry
flat(PB0, Y0, X1, BY0, F, True, WOOD_FLOOR, 1.1)          # Master Bedroom (south)
flat(BX1, BY0, X1, Y1, F, True, WOOD_FLOOR, 1.1)          # Master Bedroom (east alcove by W11)
flat(PB0, BY0, BX1, Y1, F, True, BATH_TILE, 0.56)         # En-Suite Bathroom
# Threshold extensions under exterior doors so no seam shows from outside
flat(-4.85, DOOR_W_RAW[0], X0, DOOR_W_RAW[1], F, True, WOOD_FLOOR, 1.1)
flat(DOOR_N_RAW[0], Y1, DOOR_N_RAW[1], -1.78, F, True, WOOD_FLOOR, 1.1)
# Continuous floor slab underneath
m.solid((X0 - 0.22, Y0 - 0.20, F - 0.14), (X1 + 0.20, Y1 + 0.22, F))

# Ceilings (warm timber plank ceiling with cross-battens via sets.ceiling)
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='boards', colour=(244, 234, 214), seed=10)

# Exterior walls (holes for all 12 windows + 2 exterior doors)
west_holes = [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])] + list(WIN_W)
north_holes = [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2])] + list(WIN_N)
south_holes = list(WIN_S)
east_holes = list(WIN_E)

KITCH_BAND = ((F, H, PLASTER, 1.0, KITCH_COL),)
BATH_BAND = ((F, H, BATH_TILE, 0.56, (238, 244, 242)),)
BED_BAND = ((F, H, BED_PAPER, 1.4, (248, 242, 230)),)

# West wall (Living)
wall(0, X0, Y0, Y1, 1, west_holes)
# South wall split by room finish
wall(1, Y0, X0, PA0, 1, WIN_S[:2])
wall(1, Y0, PA0, PB0, 1, WIN_S[2:3], bands=KITCH_BAND, skirt_col=SAGE)
wall(1, Y0, PB0, X1, 1, WIN_S[3:], bands=BED_BAND)
# North wall split by room finish
wall(1, Y1, X0, PA0, -1, [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2])] + list(WIN_N[:2]))
wall(1, Y1, PA0, PB0, -1, WIN_N[2:3], bands=KITCH_BAND, skirt_col=SAGE)
wall(1, Y1, PB0, BX1, -1, WIN_N[3:], bands=BATH_BAND, skirt_col=(130, 152, 148))
wall(1, Y1, BX1, X1, -1, (), bands=BED_BAND)
# East wall (Bedroom)
wall(0, X1, Y0, Y1, -1, east_holes, bands=BED_BAND)

# Solid backing for outer walls
solid_wall(0, X0, Y0, Y1, -1, holes=west_holes)
solid_wall(1, Y0, X0, X1, -1, holes=south_holes)
solid_wall(1, Y1, X0, X1, 1, holes=north_holes)
solid_wall(0, X1, Y0, Y1, 1, holes=east_holes)

# Partition A: Living/Dining | Kitchen (x = 3.00..3.12, open cased archway y = -4.90..-3.70)
arch_hole = [(ARCH_Y0, ARCH_Y1, F, ARCH_Z1)]
wall(0, PA0, Y0, Y1, -1, arch_hole)
wall(0, PA1, Y0, Y1, 1, arch_hole, bands=KITCH_BAND, skirt_col=SAGE)
solid_wall(0, PA0, Y0, Y1, 1, thick=PA1 - PA0, holes=arch_hole)
# Archway wooden jamb & header casing
m.box((PA0 - 0.015, ARCH_Y0 - 0.06, F), (PA1 + 0.015, ARCH_Y0, ARCH_Z1 + 0.05), WAINSCOT, (148, 104, 68))
m.box((PA0 - 0.015, ARCH_Y1, F), (PA1 + 0.015, ARCH_Y1 + 0.06, ARCH_Z1 + 0.05), WAINSCOT, (148, 104, 68))
m.box((PA0 - 0.015, ARCH_Y0 - 0.06, ARCH_Z1), (PA1 + 0.015, ARCH_Y1 + 0.06, ARCH_Z1 + 0.05), WAINSCOT, (148, 104, 68))

# Partition B: Kitchen | Bedroom+Bathroom (x = 6.48..6.60, swinging panel door at DOOR_BED)
bed_door_hole = [(DOOR_BED[0], DOOR_BED[1], F, DOOR_BED[2])]
wall(0, PB0, Y0, Y1, -1, bed_door_hole, bands=KITCH_BAND, skirt_col=SAGE)
wall(0, PB1, Y0, BY0, 1, bed_door_hole, bands=BED_BAND)
wall(0, PB1, BY0, Y1, 1, (), bands=BATH_BAND, skirt_col=(130, 152, 148))
solid_wall(0, PB0, Y0, Y1, 1, thick=PB1 - PB0, holes=bed_door_hole)
# Casing on bedroom doorway
m.box((PB0 - 0.012, DOOR_BED[0] - 0.05, F), (PB1 + 0.012, DOOR_BED[0], DOOR_BED[2] + 0.04), PLASTER, TRIM_COL)
m.box((PB0 - 0.012, DOOR_BED[1], F), (PB1 + 0.012, DOOR_BED[1] + 0.05, DOOR_BED[2] + 0.04), PLASTER, TRIM_COL)
m.box((PB0 - 0.012, DOOR_BED[0] - 0.05, DOOR_BED[2]), (PB1 + 0.012, DOOR_BED[1] + 0.05, DOOR_BED[2] + 0.04), PLASTER, TRIM_COL)

# Bathroom interior walls (south y = -4.00..-3.90, east x = 8.80..8.90)
bath_door_hole = [(DOOR_BATH[0], DOOR_BATH[1], F, DOOR_BATH[2])]
wall(1, BY0, PB1, BX1, 1, bath_door_hole, bands=BATH_BAND, skirt_col=(130, 152, 148))
wall(1, BY0 - BWT, PB1, BX1 + BWT, -1, bath_door_hole, bands=BED_BAND)
solid_wall(1, BY0 - BWT, PB1, BX1 + BWT, 1, thick=BWT, holes=bath_door_hole)
# Bathroom east wall
wall(0, BX1, BY0, Y1, -1, (), bands=BATH_BAND, skirt_col=(130, 152, 148))
wall(0, BX1 + BWT, BY0 - BWT, Y1, 1, (), bands=BED_BAND)
solid_wall(0, BX1, BY0 - BWT, Y1, 1, thick=BWT)
# Casing on bathroom doorway
m.box((DOOR_BATH[0] - 0.05, BY0 - BWT - 0.012, F), (DOOR_BATH[0], BY0 + 0.012, DOOR_BATH[2] + 0.04), PLASTER, TRIM_COL)
m.box((DOOR_BATH[1], BY0 - BWT - 0.012, F), (DOOR_BATH[1] + 0.05, BY0 + 0.012, DOOR_BATH[2] + 0.04), PLASTER, TRIM_COL)
m.box((DOOR_BATH[0] - 0.05, BY0 - BWT - 0.012, DOOR_BATH[2]), (DOOR_BATH[1] + 0.05, BY0 + 0.012, DOOR_BATH[2] + 0.04), PLASTER, TRIM_COL)

m.make()

# ---------------------------------------------------------------------------------------------------- doors & windows
# Exterior door casing panels filling the exact difference between des_adobedoor1 (1.00 x 2.031) and panel_low (0.89 x 1.89 clear)
jambs = sets.Set(p, 'door jambs', (0, 0, 0), 270, 1)
jm = jambs.mesh
# West front door jambs (x = -4.844..-4.655)
jm.box((-4.844, DOOR_W_RAW[0], -0.836), (X0 - 0.015, DOOR_W[0], DOOR_W_RAW[3]), PLASTER, FRAME_COL, solid=True)
jm.box((-4.844, DOOR_W[1], -0.836), (X0 - 0.015, DOOR_W_RAW[1], DOOR_W_RAW[3]), PLASTER, FRAME_COL, solid=True)
jm.box((-4.844, DOOR_W[0], DOOR_W[2]), (X0 - 0.015, DOOR_W[1], DOOR_W_RAW[3]), PLASTER, FRAME_COL, solid=True)
# North side door jambs (y = -1.985..-1.797)
jm.box((DOOR_N_RAW[0], Y1 + 0.015, -0.836), (DOOR_N[0], -1.797, DOOR_N_RAW[3]), PLASTER, FRAME_COL, solid=True)
jm.box((DOOR_N[1], Y1 + 0.015, -0.836), (DOOR_N_RAW[1], -1.797, DOOR_N_RAW[3]), PLASTER, FRAME_COL, solid=True)
jm.box((DOOR_N[0], Y1 + 0.015, DOOR_N[2]), (DOOR_N[1], -1.797, DOOR_N_RAW[3]), PLASTER, FRAME_COL, solid=True)
jm.make()

# Four real swinging doors (all open ±90°!)
front_door = p.door('panel_low', (-4.75, DOOR_W_C - 0.475, F), 90)
back_door = p.door('panel_low', (DOOR_N_C - 0.475, -1.90, F), 0)
bed_door = p.door('panel', (PB0 + 0.06, DOOR_BED_C - 0.475, F), 90)
bath_door = p.door('panel', (DOOR_BATH_C - 0.475, BY0 - BWT / 2, F), 0)

# Real windows with tailored drapes/blinds matching every painted window of des_bighus03
for i, (a, b, z0, z1) in enumerate(WIN_W):
    sets.window(p, (X0, (a + b) / 2, F), 0, width=b - a, sill=z0 - F, height=z1 - z0, wall=X0 - (-4.844),
                panes=2 if (b - a) > 1.0 else 1, frame=TRIM_COL, drapes='open', cloth_colour=(218, 178, 146), seed=100 + i)
for i, (a, b, z0, z1) in enumerate(WIN_S):
    drapes = 'blind' if i == 2 else 'open'
    col = (218, 178, 146) if i < 2 else (196, 210, 198)
    sets.window(p, ((a + b) / 2, Y0, F), 90, width=b - a, sill=z0 - F, height=z1 - z0, wall=Y0 - (-7.797),
                panes=2 if (b - a) > 1.0 else 1, frame=TRIM_COL, drapes=drapes, cloth_colour=col, seed=110 + i)
for i, (a, b, z0, z1) in enumerate(WIN_N[:2]):
    sets.window(p, ((a + b) / 2, Y1, F), 270, width=b - a, sill=z0 - F, height=z1 - z0, wall=-1.797 - Y1,
                panes=2 if (b - a) > 1.0 else 1, frame=TRIM_COL, drapes='open', cloth_colour=(218, 178, 146), seed=120 + i)
for i, (a, b, z0, z1) in enumerate(WIN_E):
    sets.window(p, (X1, (a + b) / 2, F), 180, width=b - a, sill=z0 - F, height=z1 - z0, wall=10.156 - X1,
                panes=1, frame=TRIM_COL, drapes='open', cloth_colour=(192, 206, 214), seed=130 + i)

# High transom windows W8 (above kitchen sink) and W9 (above bathroom toilet): framed clear glass + half slat blind
# Built without floor keeps_free so the sink/toilet cleanly sit beneath the 1.15 m high sill.
sets.glass(p)
hw_frames = sets.Set(p, 'high windows', (0, 0, 0), 270, 125)
hw_glass = sets.Set(p, 'high window glass', (0, 0, 0), 270, 126)
for a, b, z0, z1 in WIN_N[2:]:
    w_out = -1.797
    pane_y = w_out - 0.08
    lining = 0.035
    hw_frames.mesh.box((a, Y1, z0), (a + lining, w_out + 0.006, z1), PLASTER, TRIM_COL)
    hw_frames.mesh.box((b - lining, Y1, z0), (b, w_out + 0.006, z1), PLASTER, TRIM_COL)
    hw_frames.mesh.box((a + lining, Y1, z0), (b - lining, w_out + 0.006, z0 + lining), PLASTER, TRIM_COL)
    hw_frames.mesh.box((a + lining, Y1, z1 - lining), (b - lining, w_out + 0.006, z1), PLASTER, TRIM_COL)
    # Interior casing & sill
    hw_frames.mesh.box((a - 0.05, Y1 - 0.025, z0), (a + 0.03, Y1, z1 + 0.05), PLASTER, TRIM_COL)
    hw_frames.mesh.box((b - 0.03, Y1 - 0.025, z0), (b + 0.05, Y1, z1 + 0.05), PLASTER, TRIM_COL)
    hw_frames.mesh.box((a - 0.05, Y1 - 0.025, z1 - 0.03), (b + 0.05, Y1, z1 + 0.05), PLASTER, TRIM_COL)
    hw_frames.mesh.box((a - 0.08, Y1 - 0.08, z0 - 0.02), (b + 0.08, Y1, z0 + 0.04), PLASTER, TRIM_COL)
    # Upper Venetian blind (top 40% of opening)
    hw_frames.mesh.box((a + 0.01, Y1 - 0.06, z1 - 0.055), (b - 0.01, Y1 - 0.015, z1 - 0.005), STEEL, (200, 204, 208))
    for sz in np.arange(z1 - 0.34, z1 - 0.055, 0.058):
        slat = [(a + 0.03, Y1 - 0.055, sz), (b - 0.03, Y1 - 0.055, sz), (b - 0.03, Y1 - 0.025, sz + 0.035), (a + 0.03, Y1 - 0.025, sz + 0.035)]
        hw_frames.mesh.face(slat, (0, -0.7, 0.7), PLASTER, (230, 226, 212))
        hw_frames.mesh.face(slat[::-1], (0, 0.7, -0.7), PLASTER, (230, 226, 212))
    # Clear glass pane
    hw_glass.mesh.face([(a + lining, pane_y, z0 + lining), (b - lining, pane_y, z0 + lining),
                        (b - lining, pane_y, z1 - lining), (a + lining, pane_y, z1 - lining)],
                       (0, -1, 0), 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    hw_glass.mesh.solid((a, pane_y - 0.02, z0), (b, pane_y + 0.02, z1))
    p.opening((a, Y1, z0), (b, -1.797, z1), axis=1)
hw_frames.mesh.make()
hw_glass.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- cut des_bighus03 (unique model swap!)
vis_holes = [
    ((-4.86, DOOR_W_RAW[0], -0.834), (X0 + 0.01, DOOR_W_RAW[1], DOOR_W_RAW[3])),
    ((DOOR_N_RAW[0], Y1 - 0.01, -0.834), (DOOR_N_RAW[1], -1.78, DOOR_N_RAW[3])),
]
vis_holes += [((-4.86, a, z0), (X0 + 0.01, b, z1)) for a, b, z0, z1 in WIN_W]
vis_holes += [((a, -7.82, z0), (b, Y0 + 0.01, z1)) for a, b, z0, z1 in WIN_S]
vis_holes += [((a, Y1 - 0.01, z0), (b, -1.78, z1)) for a, b, z0, z1 in WIN_N]
vis_holes += [((X1 - 0.01, a, z0), (10.18, b, z1)) for a, b, z0, z1 in WIN_E]

col_holes = [
    ((-5.02, DOOR_W_RAW[0], -0.84), (X0 + 0.01, DOOR_W_RAW[1], DOOR_W_RAW[3] + 0.01)),
    ((DOOR_N_RAW[0], Y1 - 0.01, -0.84), (DOOR_N_RAW[1], -1.62, DOOR_N_RAW[3] + 0.01)),
]
col_holes += [((-5.02, a, z0), (X0 + 0.01, b, z1)) for a, b, z0, z1 in WIN_W]
col_holes += [((a, -7.96, z0), (b, Y0 + 0.01, z1)) for a, b, z0, z1 in WIN_S]
col_holes += [((a, Y1 - 0.01, z0), (b, -1.62, z1)) for a, b, z0, z1 in WIN_N]
col_holes += [((X1 - 0.01, a, z0), (10.32, b, z1)) for a, b, z0, z1 in WIN_E]

ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, -0.83), (X1 + 0.02, Y1 + 0.02, 1.50))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

WALL_UV = 0.35
parts.append(cut.frame((-4.844, DOOR_W_RAW[0], -0.836), (X0, DOOR_W_RAW[1], DOOR_W_RAW[3]), 0, 'block2bb', uv=WALL_UV))
parts.append(cut.frame((DOOR_N_RAW[0], Y1, -0.836), (DOOR_N_RAW[1], -1.797, DOOR_N_RAW[3]), 1, 'block2bb', uv=WALL_UV))
for a, b, z0, z1 in WIN_W:
    parts.append(cut.frame((-4.844, a, z0), (X0, b, z1), 0, 'block2bb', uv=WALL_UV))
for a, b, z0, z1 in WIN_S:
    parts.append(cut.frame((a, -7.797, z0), (b, Y0, z1), 1, 'block2bb', uv=WALL_UV))
for a, b, z0, z1 in WIN_N:
    parts.append(cut.frame((a, Y1, z0), (b, -1.797, z1), 1, 'block2bb', uv=WALL_UV))
for a, b, z0, z1 in WIN_E:
    parts.append(cut.frame((X1, a, z0), (10.156, b, z1), 0, 'block2bb', uv=WALL_UV))

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# des_bighus03 (3303) is placed 6 times on the map -> give ours its own model number and Swap= only this one
B_new = p.model(scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion), 'ar_hfc_bighus')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, B_new.number, *B.position))
p.context[p.context.index(B)] = B_new
p.building = B_new
B = B_new

# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- 1. Living Room (west)
# Woven Southwest rug under sitting group
rugs = sets.Set(p, 'rugs', (0, 0, 0), 270, 30)
rugs.mesh.face([(-4.05, -5.20, F + 0.008), (-1.45, -5.20, F + 0.008),
                (-1.45, -2.55, F + 0.008), (-4.05, -2.55, F + 0.008)], (0, 0, 1), RUG_T, fit=True)
# Welcome mat just inside front door D1 (reads WELCOME left-to-right stepping inside!) and north door D0
rugs.mesh.face([(-4.52, DOOR_W_C - 0.45, F + 0.007), (-3.84, DOOR_W_C - 0.45, F + 0.007),
                (-3.84, DOOR_W_C + 0.45, F + 0.007), (-4.52, DOOR_W_C + 0.45, F + 0.007)], (0, 0, 1), MAT_T,
               uv=[(1, 1), (1, 0), (0, 0), (0, 1)])
rugs.mesh.face([(DOOR_N_C - 0.45, -2.68, F + 0.007), (DOOR_N_C + 0.45, -2.68, F + 0.007),
                (DOOR_N_C + 0.45, -2.06, F + 0.007), (DOOR_N_C - 0.45, -2.06, F + 0.007)], (0, 0, 1), MAT_T, fit=True)
# Bath mat centered on open bathroom floor (clear of 2523 basin's built-in mat)
rugs.mesh.face([(7.18, -3.62, F + 0.008), (7.88, -3.62, F + 0.008),
                (7.88, -3.10, F + 0.008), (7.18, -3.10, F + 0.008)], (0, 0, 1), BATHMAT_T, fit=True)
# Soft woven bedroom rug beside & in front of the queen bed (strictly inside bedroom!)
rugs.mesh.face([(7.55, -6.12, F + 0.008), (9.55, -6.12, F + 0.008),
                (9.55, -4.18, F + 0.008), (7.55, -4.18, F + 0.008)], (0, 0, 1), RUG_T, fit=True)
rugs.mesh.make()

# Low oak TV credenza + CRT television against the solid north-west wall pier (x = -4.64..-2.45, clear of W1 & W6)
tv_s = sets.Set(p, 'tv stand', (-3.50, Y1, F), 270, 31)
tm = tv_s.mesh
tm.box((-0.58, -0.44, 0.0), (0.58, -0.02, 0.50), WAINSCOT, (196, 152, 108))
tm.box((-0.60, -0.46, 0.48), (0.60, -0.01, 0.52), WAINSCOT, (214, 172, 126))
tm.box((-0.50, -0.42, 0.08), (-0.02, -0.06, 0.44), PLASTER, OAK_DARK)
tm.box((0.02, -0.42, 0.08), (0.50, -0.06, 0.44), PLASTER, OAK_DARK)
tm.solid((-0.60, -0.46, 0), (0.60, 0, 0.52))
tv_s.occupies((-0.60, -0.46, 0), (0.60, 0, 1.25))
tm.make()
# TV 1752 (swank_tv_3, front is -y -> facing 270 points screen south toward the sofa!)
prop(1752, -3.50, Y1 - 0.28, 270, z=F + 0.52, collide=False)

# 2-seat family sofa (1702, front -y -> facing 90 looks north at the TV)
prop(1702, -3.15, -4.76, 90)
# Coffee table (2083, 0.96 x 0.70 x 0.50) turned parallel to sofa for generous 0.80 m legroom
prop(2083, -3.15, -3.12, 90)
sets.cup(p, (-3.32, -3.10, F + 0.50), 20, (242, 236, 224), mug=True, seed=32)
# Cozy armchair (1735, front -y -> facing 215 looks west-southwest toward coffee table & sofa, clear of walkway!)
prop(1735, -0.85, -3.20, 215)
# Iron torchere uplight floor lamp centered on the solid pier between W6 and W7
sets.standard_lamp(p, (-1.34, -2.26, F), 0, style='uplight', colour=(255, 234, 192), seed=34)

# Small corner side table next to sofa + custom ceramic table lamp (no bleed-through glow!)
lamp_s = sets.Set(p, 'side table', (-4.24, -2.42, F), 0, 33)
lm = lamp_s.mesh
lm.box((-0.24, -0.24, 0.52), (0.24, 0.24, 0.56), WAINSCOT, (206, 164, 118))
for lx in (-0.20, 0.16):
    for ly in (-0.20, 0.16):
        lm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.52), PLASTER, OAK_DARK)
# Ceramic base & linen shade
lm.rod((0, 0, 0.56), (0, 0, 0.60), 0.09, STEEL, (166, 134, 78), sides=10)
lm.rod((0, 0, 0.60), (0, 0, 0.80), 0.075, PLASTER, (194, 108, 72), sides=10, end_radius=0.04)
lm.rod((0, 0, 0.80), (0, 0, 0.86), 0.015, STEEL, (166, 134, 78), sides=6)
lm.rod((0, 0, 0.82), (0, 0, 1.04), 0.16, PLASTER, (244, 232, 204), sides=12, caps=False, end_radius=0.10, inside=True)
lm.solid((-0.24, -0.24, 0), (0.24, 0.24, 0.56))
lm.make()

# Potted desert plant near W0/entry corner (away from door swing!)
prop(2253, -4.25, -5.85, 0)

# Framed desert map & landscape photos on solid living room walls (WORLD coordinates for pictures.photo!)
sets.picture(p, (-3.50, Y1, F), 270, image=pictures.state_map((-600, 600), (400, 1450), (512, 384)),
             width=0.92, height=0.66, z=1.62, mount=0.03, frame=OAK_DARK)
sets.picture(p, (X0, -4.08, F), 0, image=pictures.photo((-260, 1020, 26), (-160, 1160, 24)),
             width=0.78, height=0.56, z=1.58, mount=0.025, frame=OAK_DARK)
hang(-1.32, Y0 + 0.005, F + 1.50, 90, CAL_T, 0.46, 0.46, 'calendar')

# ---------------------------------------------------------------------------------------------------- 2. Dining Area (center-west)
# Custom oak family dining table (1.64 x 0.88 x 0.745 m, facing=270 so long 1.64 m sides run east-west!)
DT_X, DT_Y = 0.45, -5.75
dt = sets.Set(p, 'dining table', (DT_X, DT_Y, F), 270, 40)
dm2 = dt.mesh
dm2.box((-0.82, -0.44, 0.705), (0.82, 0.44, 0.745), WAINSCOT, (218, 184, 140))
dm2.box((-0.74, -0.37, 0.64), (0.74, 0.37, 0.705), PLASTER, OAK_DARK)
for lx in (-0.72, 0.66):
    for ly in (-0.35, 0.29):
        dm2.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.64), PLASTER, OAK_DARK)
# Woven cream-and-terracotta runner
dm2.face([(-0.78, -0.16, 0.749), (0.78, -0.16, 0.749), (0.78, 0.16, 0.749), (-0.78, 0.16, 0.749)], (0, 0, 1), RUNNER_T, fit=True)
# Two ceramic dinner settings + low white bowl with bright oranges
for px, py in ((-0.42, 0.26), (0.42, -0.26)):
    dm2.rod((px, py, 0.745), (px, py, 0.76), 0.115, PLASTER, (244, 240, 232), sides=10)
    dm2.rod((px, py, 0.76), (px, py, 0.768), 0.085, PLASTER, (232, 224, 208), sides=10)
dm2.rod((0.0, 0.0, 0.749), (0.0, 0.0, 0.79), 0.085, PLASTER, (242, 238, 228), sides=12, end_radius=0.13)
for ox, oy in ((-0.035, 0.02), (0.038, 0.015), (0.0, -0.04)):
    dm2.rod((ox, oy, 0.785), (ox, oy, 0.835), 0.036, PLASTER, (232, 132, 34), sides=8, end_radius=0.028)
dm2.solid((-0.82, -0.44, 0), (0.82, 0.44, 0.745))
dt.occupies((-0.82, -0.44, 0), (0.82, 0.44, 0.85))
dm2.make()
sets.cup(p, (DT_X - 0.58, DT_Y + 0.20, F + 0.745), 0, (112, 146, 152), mug=True, seed=41)
sets.cup(p, (DT_X + 0.58, DT_Y - 0.20, F + 0.745), 180, (236, 228, 212), mug=True, seed=42)
# 4 wooden dining chairs (1720 rest_chair, front is -y! 0.82 m from center keeps clear of table box & seats.py angle)
for cx in (DT_X - 0.42, DT_X + 0.42):
    prop(1720, cx, DT_Y + 0.82, 270)   # north side, facing south (-y)
    prop(1720, cx, DT_Y - 0.82, 90)    # south side, facing north (+y)

# Wooden sideboard / buffet cabinet on west face of partition A (clear of archway y=-4.90..-3.70)
sb = sets.Set(p, 'sideboard', (PA0, -6.20, F), 180, 44)
sbm = sb.mesh
sbm.box((-0.68, -0.44, 0.0), (0.68, -0.02, 0.86), WAINSCOT, (194, 150, 106))
sbm.box((-0.72, -0.47, 0.86), (0.72, -0.01, 0.90), WAINSCOT, (216, 174, 128))
for u in (-0.34, 0.34):
    sbm.box((u - 0.28, -0.455, 0.14), (u + 0.28, -0.435, 0.76), PLASTER, OAK_MID)
    sbm.box((u + (0.18 if u < 0 else -0.21), -0.475, 0.42), (u + (0.21 if u < 0 else -0.18), -0.455, 0.56), STEEL, (198, 170, 96))
# Smooth glazed terracotta vase with rim
sbm.rod((-0.30, -0.22, 0.90), (-0.30, -0.22, 1.04), 0.075, PLASTER, (168, 86, 56), sides=10, end_radius=0.088)
sbm.rod((-0.30, -0.22, 1.04), (-0.30, -0.22, 1.11), 0.088, PLASTER, (186, 98, 66), sides=10, end_radius=0.048)
sbm.rod((-0.30, -0.22, 1.11), (-0.30, -0.22, 1.135), 0.056, PLASTER, (152, 76, 48), sides=10)
sbm.solid((-0.72, -0.47, 0), (0.72, 0, 0.90))
sb.occupies((-0.72, -0.47, 0), (0.72, 0, 1.15))
sb.mesh.make()
sets.picture(p, (PA0, -6.20, F), 180, image=pictures.photo((-235, 1020, 26), (-145, 1180, 22)),
             width=0.72, height=0.52, z=1.55, mount=0.025, frame=OAK_DARK)

# Coat hooks / small key shelf on solid east side of north wall near D0 (x=2.36..3.00)
hang(2.68, Y1 - 0.005, F + 1.50, 270, CAL_T, 0.40, 0.40, 'entry_cal')

# ---------------------------------------------------------------------------------------------------- 3. Kitchen & Pantry (center, x=3.12..6.48)
# Green vintage kitchen run along north wall right under high window W8 (x=4.27..5.02, sill 1.15 m above floor)
# splash=None so no backsplash ever crosses W8 window; we add a low tile strip that stops cleanly below W8 sill (0.31).
sets.kitchen(p, (4.80, Y1, F), 270, units=('cooker', 'sink', 'fridge'), style='green',
             splash=None, wall_shelf=False, things=0, seed=50)
sp_s = sets.Set(p, 'kitchen backsplash', (4.80, Y1, F), 270, 51)
sp_s.mesh.box((-1.67, -0.02, 0.90), (0.69, 0.0, 1.12), BATH_TILE, (232, 236, 226))
sp_s.mesh.make()

# Our one small desert joke: Fort Carson Rain Gauge Log 1992 on the east kitchen wall beside the fridge (eye level!)
hang(PB0 - 0.005, -3.55, F + 1.48, 180, RAINLOG_T, 0.42, 0.42, 'rainlog')
# Framed Fort Carson desert vista on east kitchen wall between doorway and bathroom
sets.picture(p, (PB0, -4.65, F), 180, image=pictures.photo((-275, 1020, 34), (-140, 1240, 26)),
             width=0.68, height=0.48, z=1.52, mount=0.025, frame=OAK_DARK)

# Slim 1-unit pantry shelving against west wall of kitchen (south-west corner, clear of breakfast table!)
sets.shelves(p, (PA1, -6.95, F), 0, units=1, levels=4, height=1.88, goods=('preserves', 'soup', 'paper', 'cleaning'),
             frame=WAINSCOT, colour=(204, 170, 128), seed=52)

# Compact washing machine (1208, 0.68 x 0.66 x 0.92) with explicit solid collision box
ws = sets.Set(p, 'washer', (5.95, Y0 + 0.36, F), 90, 53)
ws.game(1208, 0, 0, 0)
ws.mesh.solid((-0.34, -0.33, 0), (0.34, 0.33, 0.92))
ws.mesh.make()

# Cozy small wooden breakfast table & 2 chairs near sunny south window W4 (clear of pantry & window!)
BT_X, BT_Y = 4.92, -6.12
bt_s = sets.Set(p, 'breakfast table', (BT_X, BT_Y, F), 0, 54)
btm = bt_s.mesh
btm.rod((0, 0, 0.705), (0, 0, 0.745), 0.46, WAINSCOT, (218, 184, 140), sides=12)
btm.rod((0, 0, 0.03), (0, 0, 0.705), 0.045, PLASTER, OAK_DARK, sides=8)
btm.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), PLASTER, OAK_DARK)
btm.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), PLASTER, OAK_DARK)
btm.rod((-0.14, 0.14, 0.745), (-0.14, 0.14, 0.758), 0.10, PLASTER, (244, 240, 232), sides=10)
btm.solid((-0.44, -0.44, 0), (0.44, 0.44, 0.745))
bt_s.occupies((-0.44, -0.44, 0), (0.44, 0.44, 0.85))
btm.make()
sets.cup(p, (BT_X + 0.16, BT_Y - 0.12, F + 0.745), 140, (236, 228, 212), mug=True, seed=55)
prop(1720, BT_X, BT_Y + 0.80, 270)   # north chair looking south at table
prop(1720, BT_X, BT_Y - 0.80, 90)    # south chair looking north at table

# ---------------------------------------------------------------------------------------------------- 4. Master Bedroom (east)
# Real-size queen bed (1.56 x 2.00 m) centered on the solid east pier between W10 (-6.59..-5.93) and W11 (-3.84..-3.16)!
# Foot sits at x = 7.96 -> leaves 1.36 m clear floor to bedroom wall & clear swing for BOTH bedroom & bathroom doors!
bed_s = sets.Set(p, 'queen bed', (X1, -4.90, F), 180, 60)
bm = bed_s.mesh
# Oak bed frame, headboard & low footboard
bm.box((-0.78, -2.00, 0.14), (0.78, -0.02, 0.38), WAINSCOT, (176, 132, 88))
bm.box((-0.82, -0.10, 0.0), (0.82, -0.02, 1.02), WAINSCOT, (162, 118, 76))       # headboard against east wall
bm.box((-0.80, -2.04, 0.0), (0.80, -1.96, 0.54), WAINSCOT, (162, 118, 76))       # low footboard
for lx in (-0.78, 0.72):
    bm.box((lx, -0.12, 0.0), (lx + 0.06, -0.02, 0.14), PLASTER, OAK_DARK)
# Crisp cream mattress + folded sage/ochre quilt
bm.box((-0.74, -1.96, 0.38), (0.74, -0.10, 0.58), PLASTER, (244, 240, 232))
bm.box((-0.76, -1.98, 0.44), (0.76, -0.56, 0.61), RUNNER_T, (226, 214, 192))
bm.box((-0.76, -0.60, 0.44), (0.76, -0.48, 0.625), PLASTER, (96, 128, 114))     # folded sage throw band
# Two plump white pillows
for px in (-0.36, 0.36):
    bm.box((px - 0.30, -0.48, 0.58), (px + 0.30, -0.13, 0.72), PLASTER, (246, 244, 238))
# Two slim low nightstands (0.42 x 0.38 x 0.48 m — below the 0.66 m window sills!) + warm bedside lamps
for side in (-1, 1):
    nx = side * 1.04
    bm.box((nx - 0.21, -0.40, 0.0), (nx + 0.21, -0.02, 0.48), WAINSCOT, (186, 142, 98))
    bm.box((nx - 0.22, -0.42, 0.48), (nx + 0.22, -0.01, 0.51), WAINSCOT, (212, 170, 124))
    bm.rod((nx, -0.21, 0.51), (nx, -0.21, 0.54), 0.075, STEEL, (166, 134, 78), sides=8)
    bm.rod((nx, -0.21, 0.54), (nx, -0.21, 0.73), 0.014, STEEL, (166, 134, 78), sides=6)
    bm.rod((nx, -0.21, 0.69), (nx, -0.21, 0.88), 0.13, PLASTER, (242, 224, 184), sides=10, caps=False, end_radius=0.085, inside=True)
bm.solid((-0.82, -2.04, 0), (0.82, 0, 0.61))
bed_s.occupies((-0.82, -2.04, 0), (0.82, 0, 1.02))
bm.make()

# Wooden chest of drawers on south-east solid bedroom wall (x = 8.42..9.72, clear of W5 ending at 8.17!)
drw = sets.Set(p, 'dresser', (9.07, Y0, F), 90, 62)
dwm = drw.mesh
dwm.box((-0.62, -0.46, 0.0), (0.62, -0.02, 0.92), WAINSCOT, (192, 148, 104))
dwm.box((-0.65, -0.49, 0.92), (0.65, -0.01, 0.96), WAINSCOT, (216, 174, 128))
for dz in (0.14, 0.40, 0.66):
    dwm.box((-0.54, -0.475, dz), (0.54, -0.455, dz + 0.20), PLASTER, OAK_MID)
    dwm.box((-0.18, -0.495, dz + 0.08), (-0.12, -0.475, dz + 0.12), STEEL, (206, 180, 104))
    dwm.box((0.12, -0.495, dz + 0.08), (0.18, -0.475, dz + 0.12), STEEL, (206, 180, 104))
dwm.solid((-0.65, -0.49, 0), (0.65, 0, 0.96))
drw.occupies((-0.65, -0.49, 0), (0.65, 0, 1.10))
dwm.make()
sets.picture(p, (X1, -4.90, F), 180, image=pictures.photo((-210, 1010, 36), (-100, 1280, 26)),
             width=0.78, height=0.52, z=1.55, mount=0.025, frame=OAK_DARK)

# Small potted plant in north-east window nook by W11
prop(2253, 9.48, -2.42, 0)

# ---------------------------------------------------------------------------------------------------- 5. En-Suite Bathroom (NE corner)
# Pedestal basin WITH taps (2523) on north wall west of high window W9 (x=7.37..8.17)
prop(2523, 7.00, Y1 - 0.30, 270)
# Framed bathroom mirror right above basin
mir_s = sets.Set(p, 'bath mirror', (7.00, Y1, F), 270, 70)
mrm = mir_s.mesh
mrm.box((-0.30, -0.04, 1.22), (0.30, -0.01, 1.88), PLASTER, FRAME_COL)
mrm.face([(-0.26, -0.045, 1.26), (0.26, -0.045, 1.26), (0.26, -0.045, 1.84), (-0.26, -0.045, 1.84)],
         (0, -1, 0), MIRROR_T, light=1.05)
mrm.make()

# Porcelain toilet (2514) centered under high window W9 (tank 0.94 m < sill 1.15 m!)
prop(2514, 7.77, Y1 - 0.31, 270)

# Towel bar with folded teal bath towel + small waste bin on east bathroom wall
tb = sets.Set(p, 'towel bar', (BX1, -2.92, F), 180, 72)
tbm = tb.mesh
tbm.rod((-0.30, -0.08, 1.18), (0.30, -0.08, 1.18), 0.014, STEEL, (206, 210, 214), sides=8)
for sx in (-0.30, 0.30):
    tbm.rod((sx, -0.08, 1.18), (sx, -0.01, 1.18), 0.016, STEEL, (198, 202, 206), sides=6)
tbm.box((-0.24, -0.10, 0.72), (0.24, -0.055, 1.19), PLASTER, (92, 146, 142))
tbm.rod((0.18, -0.18, 0.0), (0.18, -0.18, 0.30), 0.11, STEEL, (206, 210, 214), sides=10)
tbm.make()

# ---------------------------------------------------------------------------------------------------- lighting
sets.ceiling_lamps(p, (-2.30, -4.80, F), 270, H - F, rows=1, columns=2, spacing=(3.1, 2.2), style='dome', colour=(255, 242, 206))
sets.ceiling_lamps(p, (1.15, -4.80, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dome', colour=(255, 242, 206))
sets.ceiling_lamps(p, (4.80, -4.80, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='tube', colour=(246, 250, 238))
sets.ceiling_lamps(p, (8.28, -5.65, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dome', colour=(255, 240, 202))
sets.ceiling_lamps(p, (7.70, -2.95, F), 270, H - F, rows=1, columns=1, spacing=(1.6, 1.6), style='dome', colour=(242, 248, 248))

# ---------------------------------------------------------------------------------------------------- residents ([Indoor.] + life.Home)
def wpt(x, y, z):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


p.ini = '''[Indoor.HomeFortCarson]
Box=%s, %s
Sky=4
Windows=1
''' % (wpt(X0, Y0, F - 0.4), wpt(X1, Y1, H + 0.2))

h = life.Home(p)
# Exterior route out the north driveway door (D0) down the steps onto the concrete sidewalk
h.point('street', DOOR_N_C, 1.50, -1.70)
h.point('north_steps', DOOR_N_C, 0.25, -1.40)
h.point('north_landing', DOOR_N_C, -1.20, -0.90)
h.point('entry_n', DOOR_N_C, -2.65, F)
h.away(-14.0, 2.50, -2.10)

# Interior hallway & room nodes
h.point('hall_n', DOOR_N_C, -4.25, F)
h.point('living_east', -0.45, -4.25, F)
h.point('living_gap', -0.45, -4.35, F)
h.point('living_turn', -1.80, -4.35, F)
h.point('living_front', -1.85, -3.92, F)
h.point('sofa_pt', -3.15, -3.92, F)
h.point('arm_pt', -1.55, -3.70, F)
h.point('dining_side', 1.85, -5.75, F)
h.point('arch_w', 2.60, -4.25, F)
h.point('arch_e', 3.60, -4.25, F)
h.point('kitchen_mid', 4.75, -4.25, F)
h.point('cooker_pt', 3.95, -3.20, F)
h.point('sink_pt', 4.75, -3.20, F)
h.point('rainlog_pt', 5.75, -3.55, F)
h.point('kitch_w', 4.05, -4.25, F)
h.point('breakfast_pt', 4.05, -5.95, F)
h.point('kitch_e', 5.75, -4.25, F)
h.point('kitch_bed', 5.75, -5.85, F)
h.point('bed_entry', 7.20, -5.85, F)
h.point('bed_side', 8.90, -6.50, F)
h.point('bath_entry', 7.18, -4.60, F)
h.point('bath_mid', 7.18, -3.20, F)

h.link('street', 'north_steps', 'north_landing', 'entry_n', 'hall_n')
h.link('hall_n', 'living_east', 'living_gap', 'living_turn', 'living_front', 'sofa_pt')
h.link('living_front', 'arm_pt')
h.link('hall_n', 'dining_side')
h.link('hall_n', 'arch_w', 'arch_e', 'kitchen_mid')
h.link('kitchen_mid', 'cooker_pt')
h.link('kitchen_mid', 'sink_pt')
h.link('kitchen_mid', 'rainlog_pt')
h.link('kitchen_mid', 'kitch_w', 'breakfast_pt')
h.link('kitchen_mid', 'kitch_e', 'kitch_bed', 'bed_entry', 'bed_side')
h.link('bed_entry', 'bath_entry', 'bath_mid')

# Spots (matching furniture seats, counters, rain log & bed; every approach path stays clear)
h.spot('sofa', 'sofa_pt', (-3.15, -4.76), (0, 1), 'sit', F, up=0.0)
h.spot('armchair', 'arm_pt', (-0.85, -3.20), (-0.819, -0.574), 'sit', F, up=0.0)
h.spot('dining_stand', 'dining_side', (1.75, -5.65), (-1, 0), 'stand', F)
h.spot('sideboard', 'dining_side', (1.92, -6.18), (1, 0), 'look', F)
h.spot('cooker', 'cooker_pt', (3.95, -3.08), (0, 1), 'look', F)
h.spot('sink', 'sink_pt', (4.75, -2.92), (0, 1), 'wash', F)
h.spot('rainlog', 'rainlog_pt', (5.92, -3.55), (1, 0), 'look', F)
h.spot('breakfast_stand', 'breakfast_pt', (4.08, -6.00), (1, 0), 'stand', F)
h.spot('sleep_ed', 'bed_side', (8.90, -5.32), (0, -1), 'sleep_left', F, up=0.0)
h.spot('bath_sink', 'bath_mid', (7.00, -2.72), (0, 1), 'wash', F)

# Daily schedules for the three residents (no two share the same spot or exceed animation variants)
h.person(158, 'man', {0: 'sleep_ed', 7: 'cooker', 8: 'out', 16: 'rainlog', 18: 'sofa', 22: 'sleep_ed'})
h.person(196, 'woman', {0: 'out', 6: 'sink', 9: 'out', 12: 'breakfast_stand', 14: 'sideboard', 17: 'sink', 19: 'dining_stand', 22: 'out'})
h.person(198, 'woman', {0: 'out', 7: 'sideboard', 9: 'armchair', 12: 'out', 16: 'bath_sink', 17: 'dining_stand', 19: 'breakfast_stand', 21: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-8.0, -8.5, -1.27)
p.opening((-4.844, DOOR_W[0], F), (X0, DOOR_W[1], DOOR_W[2]), axis=0)
p.opening((DOOR_N[0], Y1, F), (DOOR_N[1], -1.797, DOOR_N[2]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front entry': (-3.9, DOOR_W_C),
    'north back door': (DOOR_N_C, -2.75),
    'living sofa': (-2.05, -4.55),
    'dining room': (0.45, -4.45),
    'kitchen': (4.75, -4.30),
    'kitchen sink': (4.75, -3.15),
    'breakfast table': (4.92, -5.05),
    'bedroom': (7.25, -5.85),
    'bedroom foot': (7.30, -4.65),
    'bathroom': (7.20, -3.20),
    'bath basin': (7.00, -3.05),
}.items()}

EYES = [local(*q) for q in (
    (-3.9, DOOR_W_C, F + 1.60), (-2.2, -4.8, F + 1.60), (-3.1, -3.1, F + 1.60),
    (0.45, -4.3, F + 1.60), (1.85, -3.1, F + 1.60), (0.45, -6.8, F + 1.60),
    (4.65, -4.2, F + 1.60), (4.65, -3.2, F + 1.60), (4.65, -5.0, F + 1.60),
    (7.25, -5.85, F + 1.60), (7.60, -6.50, F + 1.60), (9.20, -3.10, F + 1.60),
    (7.20, -3.10, F + 1.60), (7.05, -3.05, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-19.5, -6.5, 1.5), (-4.8, -5.0, 0.2), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((2.65, -4.80, 17.5), (2.65, -4.78, -0.8), (1280, 800), 56, cut=B.position[2] + 1.32)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.15, -6.45, F + 1.58), (-0.45, -4.00, F + 0.90), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((2.35, -4.30, F + 1.55), (6.50, -4.80, F + 0.95), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    kitchen = look((3.70, -5.20, F + 1.55), (5.00, -2.25, F + 0.95), (1280, 800), 78)
    kitchen.save(os.path.join(folder, 'kitchen.png'))
    bedroom = look((6.85, -6.45, F + 1.55), (9.45, -4.65, F + 0.90), (1280, 800), 80)
    bedroom.save(os.path.join(folder, 'bedroom.png'))
    bath = look((8.35, -3.55, F + 1.52), (7.10, -2.05, F + 1.00), (1280, 800), 82)
    bath.save(os.path.join(folder, 'bath.png'))
    rear = look((1.85, 8.5, 1.2), (1.85, -1.8, 0.2), (1280, 800), 60)
    rear.save(os.path.join(folder, 'rear.png'))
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
