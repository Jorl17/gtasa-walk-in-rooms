"""Bayside Seaside Cottage (VillaBayside): the coastal L-shaped bungalow villa_sfn_chris_01.

A lived-in 1992 Northern California house by the sea with crisp white stucco, navy-blue window trims,
a red-brick front porch and matching rear garden stoop, warm honey-pine plank floors, white beadboard
wainscoting, a bright bay-window living room centered around a real stone fireplace matching the exterior
chimney, a sunny oak dining area, a coastal slate-blue kitchen with butcher-block island, a full master
bedroom, a tiled bathroom with walk-in glass shower, and a rear mudroom.

Both exterior doors (front porch and rear garden stoop) and all eight painted windows are real and cut
cleanly to match the outside of villa_sfn_chris_01.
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

p = Place('VillaBayside', 'villa_sfn_chris_01', (-2553, 2262), 101600, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of villa_sfn_chris_01 (rotated -25.346 deg):
# Main wing outer: x = -3.05..+5.74, y = -4.53..+3.89
# East wing outer: x = +5.74..+11.09, y = -4.54..+9.24
# Front brick terrace top = -2.164, mid step = -2.375, concrete patio/driveway = -2.578
# Outer roof eave = +0.422
F, H = -2.13, 0.36                  # 5 cm over the brick terrace, 2.50 m clear ceiling

# Inner wall planes (0.14-0.15 m walls)
X_W, X_EW, X_EE = -2.90, 5.88, 10.94
Y_S, Y_N, Y_EN, Y_ES = -4.38, 3.74, 9.09, -4.38

# Interior partition planes (0.12 m thick)
SPINE_X0, SPINE_X1 = 5.74, 5.88     # separates main wing from east wing
CROSS_Y0, CROSS_Y1 = 0.86, 0.98     # separates living room (north) from bedroom (south)
BATH_X0, BATH_X1 = -1.08, -0.96     # east wall of bathroom (west wall is X_W=-2.90 -> 1.82 m wide)
BATH_Y0, BATH_Y1 = -2.32, -2.20     # south wall of bathroom
BATH_Y2, BATH_Y3 = 1.45, 1.57       # north wall of bathroom (3.65 m long)

# Exact painted door bounds measured from villa_sfn_chris_01 (sl_presdoor01)
DOOR_F_RAW = (-1.461, -0.281, -2.164, -0.078)
DOOR_F_C = -0.871
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F, F + 2.07)

DOOR_B_RAW = (-0.906, 0.266, -2.578, -0.492)
DOOR_B_C = -0.320
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F, F + 2.07)

# Interior door openings & archway
ARCH_LR = (1.40, 3.10, F, F + 2.18)          # wide open archway between dining and living room
DOOR_BED = (-0.45, 0.44, F, F + 2.07)       # bedroom doorway in spine wall (clears bed & cross wall!)
DOOR_BATH = (-0.50, 0.39, F, F + 2.07)       # bathroom doorway in bath east wall

# Exact painted window bounds measured from villa_sfn_chris_01
WIN_F1 = (0.578, 1.570, -1.031, 0.102)       # main front +y=3.89 (newindow10)
WIN_F2 = (2.914, 3.898, -1.031, 0.102)
WIN_B1 = (1.477, 2.469, -1.078, 0.055)       # main back -y=-4.53 (newindow10)
WIN_B2 = (3.812, 4.805, -1.078, 0.055)

WIN_EN = (7.672, 9.180, -1.805, 0.125)       # east wing front +y=9.24 (newindow6)
WIN_EW = (5.539, 8.273, -1.805, 0.125)       # east wing courtyard -x=5.74 (newindow6)
WIN_EE = (-2.641, -1.133, -1.852, 0.086)     # east wing east +x=11.09 (newindow6)
WIN_ES = (7.578, 9.086, -1.883, 0.055)       # east wing south -y=-4.54 (newindow6)

# ---------------------------------------------------------------------------------------------------- textures
# Warm smooth cottage plaster ceiling (replaces office drop-ceiling grid!)
ceil_arr = np.random.RandomState(20).normal(244, 2.5, (64, 64, 1)).repeat(3, 2)
CEIL_T = p.texture('vb_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)
BRICK_EXT = p.texture('vb_brick', like=('sfn_apart02sfn', 'sjmhoodlawn9s'), plain=True)
STONE_EXT = 'roughmotwall1'
STUCCO_EXT = 'sl_preswallbot01'


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Palette matching the coastal cottage exterior
CREAM = (244, 240, 230)
SAND = (236, 228, 212)
NAVY = (44, 68, 108)        # echoes exterior blue window frames
SLATE_BLUE = (78, 114, 138)
SEA_GLASS = (164, 194, 196)
OAK_DARK = (114, 78, 48)
OAK_MID = (166, 124, 82)
WHITE_TRIM = (246, 244, 238)
CHALK = (34, 42, 46)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Warm honey-pine plank floor
rng = np.random.RandomState(21)
pine = np.zeros((128, 128, 3), dtype=float)
pine[:, :] = (178, 136, 92)
for y in range(0, 128, 16):
    shade = rng.uniform(-11, 11)
    pine[y:y + 16, :] += shade
    pine[y:y + 1, :] -= 38
    jx = int(rng.randint(8, 120))
    pine[y:y + 16, jx:jx + 1] -= 28
pine += rng.normal(0, 3.5, (128, 128, 1))
FLOOR_WOOD = p.texture('vb_floor', Image.fromarray(np.clip(pine, 0, 255).astype(np.uint8)), plain=True)

# Cream & sea-slate ceramic tile (kitchen & bathroom floors)
tile = Image.new('RGB', (128, 128), (232, 230, 222))
dt = ImageDraw.Draw(tile)
dt.rectangle((0, 0, 63, 63), fill=(154, 180, 186))
dt.rectangle((64, 64, 127, 127), fill=(154, 180, 186))
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(186, 186, 180))
    dt.line((g, 0, g, 127), fill=(186, 186, 180))
t_arr = np.asarray(tile, float) + np.random.RandomState(22).normal(0, 4, (128, 128, 1))
FLOOR_TILE = p.texture('vb_tile', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# White beadboard wainscoting
bb = np.zeros((128, 128, 3), dtype=float)
bb[:, :] = (238, 236, 228)
for x in range(0, 128, 16):
    bb[:, x:x + 1] -= 24
    bb[:, x + 1:x + 2] += 6
bb += np.random.RandomState(23).normal(0, 2.5, (128, 128, 1))
WAINSCOT_T = p.texture('vb_bead', Image.fromarray(np.clip(bb, 0, 255).astype(np.uint8)), plain=True)

# Warm sand-cream interior plaster
plaster = np.random.RandomState(24).normal(240, 3, (64, 64, 1)).repeat(3, 2)
PAINT_T = p.texture('vb_paint', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Bathroom sea-glass subway tile
sub = Image.new('RGB', (128, 128), (222, 228, 226))
ds = ImageDraw.Draw(sub)
srng = np.random.RandomState(25)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = (int(196 + srng.randint(-8, 8)), int(218 + srng.randint(-8, 8)), int(220 + srng.randint(-8, 8)))
        ds.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=c)
BATH_WALL_T = p.texture('vb_btile', sub, plain=True)

# Coastal fieldstone for fireplace (echoes exterior chimney roughmotwall1)
st = Image.new('RGB', (128, 128), (156, 152, 142))
dst = ImageDraw.Draw(st)
frng = np.random.RandomState(26)
for row in range(6):
    y0 = row * 21
    x = -int(frng.randint(0, 18))
    while x < 128:
        w = int(frng.randint(24, 46))
        base = int(frng.randint(146, 194))
        c = (base + int(frng.randint(-6, 10)), base + int(frng.randint(-6, 6)), base - int(frng.randint(2, 12)))
        dst.rectangle((x + 2, y0 + 2, x + w - 2, y0 + 19), fill=c)
        x += w
st_arr = np.asarray(st, float) + frng.normal(0, 6, (128, 128, 1))
STONE_T = p.texture('vb_stone', Image.fromarray(np.clip(st_arr, 0, 255).astype(np.uint8)), plain=True)

# Coastal woven navy-and-cream rug (clearly patterned, never looks like dirt)
rug = Image.new('RGB', (256, 128), (228, 222, 206))
dr = ImageDraw.Draw(rug)
dr.rectangle((6, 6, 249, 121), outline=NAVY, width=8)
dr.rectangle((20, 20, 235, 107), fill=(86, 118, 146))
dr.rectangle((30, 30, 225, 97), outline=CREAM, width=3)
for x in range(44, 205, 24):
    dr.polygon([(x, 64), (x + 12, 42), (x + 24, 64), (x + 12, 86)], fill=CREAM, outline=NAVY)
    dr.polygon([(x + 6, 64), (x + 12, 52), (x + 18, 64), (x + 12, 76)], fill=(176, 98, 72))
RUG_T = p.texture('vb_rug', rug, plain=True)

# Ribbed woven doormat
mat = Image.new('RGB', (64, 64), (104, 84, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(66, 52, 38))
MAT_T = p.texture('vb_mat', mat, plain=True)

# Small coastal kitchen chalkboard (one gentle joke)
tide = Image.new('RGB', (512, 256), CHALK)
dti = ImageDraw.Draw(tide)
dti.rectangle((8, 8, 503, 247), outline=(146, 112, 74), width=8)
dti.text((256, 46), 'BAYSIDE TIDES', font=font(36, 'georgiab'), fill=(238, 218, 146), anchor='mm')
dti.line((54, 74, 458, 74), fill=(182, 204, 214), width=3)
dti.text((256, 112), 'High:  7:14 AM  /  7:42 PM', font=font(26, 'arialbd'), fill=CREAM, anchor='mm')
dti.text((256, 150), 'Low:   1:05 PM', font=font(26, 'arialbd'), fill=CREAM, anchor='mm')
dti.line((88, 180, 424, 180), fill=(116, 140, 152), width=2)
dti.text((256, 214), 'If fish do not bite, soup is at 6.', font=font(22, 'arialbd'), fill=(214, 224, 228), anchor='mm')
TIDE_T = p.texture('vb_tide', tide)

# 1992 August calendar
cal = Image.new('RGB', (256, 256), (244, 240, 230))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=NAVY)
dc.text((128, 28), 'BAYSIDE', font=font(24, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 52), 'AUGUST 1992', font=font(17, 'arialbd'), fill=(236, 210, 128), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(14, 'arialbd'), fill=(168, 64, 52) if i == 0 else NAVY, anchor='mm')
dc.line((10, 102, 246, 102), fill=(182, 178, 168), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 120 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(168, 64, 52), width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=(42, 38, 34), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('vb_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), bands=None, trim=True):
    if bands is None:
        bands = ((F, F + 0.98, WAINSCOT_T, 1.0, (244, 242, 236)), (F + 0.98, H, PAINT_T, 1.1, (242, 234, 218)))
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
    if trim:
        # Dado rail, white baseboard, crisp cornice
        for z0, z1, col, thick in ((F + 0.96, F + 1.01, OAK_MID, 0.022), (F, F + 0.10, WHITE_TRIM, 0.018), (H - 0.06, H, WHITE_TRIM, 0.022)):
            for u0, u1 in zip(cuts, cuts[1:]):
                if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                    v0, v1 = sorted((at, at + thick * facing))
                    low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                    m.box(low, high, PAINT_T, col)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.08):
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


# Floors: warm pine planks in living/dining/hall/bedroom; tile in kitchen & bathroom
flat(X_W, Y_S, BATH_X0, BATH_Y0, F, True, FLOOR_WOOD, 1.0)         # mudroom
flat(X_W, BATH_Y0, BATH_X0, BATH_Y3, F, True, FLOOR_TILE, 0.65)    # bathroom
flat(X_W, BATH_Y3, BATH_X0, Y_N, F, True, FLOOR_WOOD, 1.0)         # foyer west
flat(BATH_X0, Y_S, 0.85, Y_N, F, True, FLOOR_WOOD, 1.0)            # central hall
flat(0.85, Y_S, SPINE_X1, -0.50, F, True, FLOOR_TILE, 0.65)        # kitchen
flat(0.85, -0.50, SPINE_X1, Y_N, F, True, FLOOR_WOOD, 1.0)         # dining
flat(SPINE_X1, Y_S, X_EE, Y_EN, F, True, FLOOR_WOOD, 1.0)          # east wing (living + bedroom)
# Doorway thresholds extended neatly to outer wall face without overlapping porch slab
flat(DOOR_F_RAW[0], Y_N, DOOR_F_RAW[1], 3.85, F, True, FLOOR_WOOD, 1.0)
flat(DOOR_B_RAW[0], -4.52, DOOR_B_RAW[1], Y_S, F, True, FLOOR_WOOD, 1.0)
# Ceilings (warm smooth coastal plaster)
flat(X_W, Y_S, SPINE_X1, Y_N, H, False, CEIL_T, 1.6, light=1.08)
flat(SPINE_X1, Y_S, X_EE, Y_EN, H, False, CEIL_T, 1.6, light=1.08)
# Floor slab collision
m.solid((X_W - 0.2, Y_S - 0.2, F - 0.14), (SPINE_X1 + 0.1, Y_N + 0.2, F))
m.solid((SPINE_X1 - 0.1, Y_S - 0.2, F - 0.14), (X_EE + 0.2, Y_EN + 0.2, F))

# Outer interior walls & holes
main_n_holes = [(DOOR_F[0], DOOR_F[1], DOOR_F[2], DOOR_F[3]), WIN_F1, WIN_F2]
main_s_holes = [(DOOR_B[0], DOOR_B[1], DOOR_B[2], DOOR_B[3]), WIN_B1, WIN_B2]
east_n_holes = [WIN_EN]
east_w_holes = [WIN_EW]
east_e_holes = [WIN_EE]
east_s_holes = [WIN_ES]

BATH_BANDS = ((F, F + 1.42, BATH_WALL_T, 0.9, (240, 246, 246)), (F + 1.42, H, PAINT_T, 1.1, (238, 242, 238)))
KITCH_BANDS = ((F, F + 0.96, WAINSCOT_T, 1.0, (242, 240, 234)), (F + 0.96, H, PAINT_T, 1.1, (236, 240, 238)))

# Main wing outer walls (split bathroom segment so bathroom has sea-glass subway tiles)
wall(0, X_W, Y_S, BATH_Y0, 1)
wall(0, X_W, BATH_Y0, BATH_Y3, 1, bands=BATH_BANDS, trim=False)
wall(0, X_W, BATH_Y3, Y_N, 1)
wall(1, Y_N, X_W, SPINE_X0, -1, main_n_holes)
wall(1, Y_S, X_W, 0.85, 1, [(DOOR_B[0], DOOR_B[1], DOOR_B[2], DOOR_B[3])])
wall(1, Y_S, 0.85, SPINE_X0, 1, [WIN_B1, WIN_B2], bands=KITCH_BANDS, trim=False)

# East wing outer walls
wall(1, Y_EN, X_EW, X_EE, -1, east_n_holes)
wall(0, X_EW, Y_N, Y_EN, 1, east_w_holes)
wall(0, X_EE, Y_S, Y_EN, -1, east_e_holes)
wall(1, Y_ES, X_EW, X_EE, 1, east_s_holes)

# Spine partition (x = SPINE_X0..SPINE_X1, y = Y_S..Y_N) with Living Room archway & Bedroom doorway
spine_holes = [ARCH_LR, DOOR_BED]
wall(0, SPINE_X0, Y_S, Y_N, -1, spine_holes)
wall(0, SPINE_X1, Y_S, Y_N, 1, spine_holes)
solid_wall(0, SPINE_X0, Y_S, Y_N, 1, spine_holes, thick=SPINE_X1 - SPINE_X0)
# Reveals for archway & bedroom door
for h0, h1, z0, z1 in spine_holes:
    m.box((SPINE_X0, h0 - 0.04, z0), (SPINE_X1, h0, z1), PAINT_T, WHITE_TRIM)
    m.box((SPINE_X0, h1, z0), (SPINE_X1, h1 + 0.04, z1), PAINT_T, WHITE_TRIM)
    m.box((SPINE_X0, h0, z1), (SPINE_X1, h1, z1 + 0.04), PAINT_T, WHITE_TRIM)

# Cross wall between Living Room & Bedroom (y = CROSS_Y0..CROSS_Y1, x = X_EW..X_EE)
wall(1, CROSS_Y0, X_EW, X_EE, -1)
wall(1, CROSS_Y1, X_EW, X_EE, 1)
solid_wall(1, CROSS_Y0, X_EW, X_EE, 1, thick=CROSS_Y1 - CROSS_Y0)

# Bathroom enclosure (x = X_W..BATH_X0, y = BATH_Y0..BATH_Y3)
bath_holes = [DOOR_BATH]
wall(0, BATH_X0, BATH_Y0, BATH_Y3, -1, bath_holes, bands=BATH_BANDS, trim=False)
wall(0, BATH_X1, BATH_Y0 - 0.12, BATH_Y3 + 0.12, 1, bath_holes)
solid_wall(0, BATH_X0, BATH_Y0, BATH_Y3, 1, bath_holes, thick=BATH_X1 - BATH_X0)
# Bath south wall
wall(1, BATH_Y0, X_W, BATH_X0, 1, bands=BATH_BANDS, trim=False)
wall(1, BATH_Y0 - 0.12, X_W, BATH_X1, -1)
solid_wall(1, BATH_Y0 - 0.12, X_W, BATH_X1, 1, thick=0.12)
# Bath north wall
wall(1, BATH_Y3, X_W, BATH_X0, -1, bands=BATH_BANDS, trim=False)
wall(1, BATH_Y3 + 0.12, X_W, BATH_X1, 1)
solid_wall(1, BATH_Y3, X_W, BATH_X1, 1, thick=0.12)
# Doorway reveal for bath
m.box((BATH_X0, DOOR_BATH[0] - 0.04, F), (BATH_X1, DOOR_BATH[0], DOOR_BATH[3]), PAINT_T, WHITE_TRIM)
m.box((BATH_X0, DOOR_BATH[1], F), (BATH_X1, DOOR_BATH[1] + 0.04, DOOR_BATH[3]), PAINT_T, WHITE_TRIM)
m.box((BATH_X0, DOOR_BATH[0], DOOR_BATH[3]), (BATH_X1, DOOR_BATH[1], DOOR_BATH[3] + 0.04), PAINT_T, WHITE_TRIM)

# Outer wall collision
solid_wall(0, X_W, Y_S, Y_N, -1)
solid_wall(1, Y_N, X_W, SPINE_X0, 1, main_n_holes)
solid_wall(1, Y_S, X_W, SPINE_X0, -1, main_s_holes)
solid_wall(1, Y_EN, X_EW, X_EE, 1, east_n_holes)
solid_wall(0, X_EW, Y_N, Y_EN, -1, east_w_holes)
solid_wall(0, X_EE, Y_S, Y_EN, 1, east_e_holes)
solid_wall(1, Y_ES, X_EW, X_EE, -1, east_s_holes)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, in_dir, tall=False):
    def box(u0, u1, w0, w1, deep=0.035, at=pane_at, colour=NAVY):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, colour)

    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    # Center vertical mullion & transom bar matching newindow6 / newindow10
    mid = (a0 + a1) / 2
    box(mid - 0.02, mid + 0.02, z0, z1, deep=0.028)
    tz = z1 - (0.48 if tall else 0.34)
    box(a0, a1, tz - 0.02, tz + 0.02, deep=0.028)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (in_dir, 0, 0) if axis == 0 else (0, in_dir, 0)
    glass.mesh.face([pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)], normal, 'a51_glass', (212, 224, 232),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # White coastal interior windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.008]
    low[axis], high[axis] = sorted((inner, inner + 0.055 * in_dir))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, PAINT_T, WHITE_TRIM)


build_window(1, *WIN_F1, 3.84, Y_N, -1)
build_window(1, *WIN_F2, 3.84, Y_N, -1)
build_window(1, *WIN_B1, -4.48, Y_S, 1)
build_window(1, *WIN_B2, -4.48, Y_S, 1)
build_window(1, *WIN_EN, 9.19, Y_EN, -1, tall=True)
build_window(0, *WIN_EW, 5.79, X_EW, 1, tall=True)
build_window(0, *WIN_EE, 11.04, X_EE, -1, tall=True)
build_window(1, *WIN_ES, -4.49, Y_ES, 1, tall=True)

# Front & back exterior door casing jambs (fill exact gap between raw painted sl_presdoor01 and 0.89 x 2.07 leaf opening)
frames.mesh.box((DOOR_F_RAW[0] - 0.01, Y_N + 0.02, F - 0.01), (DOOR_F[0], 3.90, DOOR_F_RAW[3] + 0.01), PAINT_T, NAVY, solid=True)
frames.mesh.box((DOOR_F[1], Y_N + 0.02, F - 0.01), (DOOR_F_RAW[1] + 0.01, 3.90, DOOR_F_RAW[3] + 0.01), PAINT_T, NAVY, solid=True)
frames.mesh.box((DOOR_F[0], Y_N + 0.02, DOOR_F[3]), (DOOR_F[1], 3.90, DOOR_F_RAW[3] + 0.01), PAINT_T, NAVY, solid=True)

frames.mesh.box((DOOR_B_RAW[0] - 0.01, -4.55, F - 0.01), (DOOR_B[0], Y_S - 0.02, DOOR_B[3] + 0.05), PAINT_T, NAVY, solid=True)
frames.mesh.box((DOOR_B[1], -4.55, F - 0.01), (DOOR_B_RAW[1] + 0.01, Y_S - 0.02, DOOR_B[3] + 0.05), PAINT_T, NAVY, solid=True)
frames.mesh.box((DOOR_B[0], -4.55, DOOR_B[3]), (DOOR_B[1], Y_S - 0.02, DOOR_B[3] + 0.05), PAINT_T, NAVY, solid=True)

# Back door exterior brick stoop is attached to the building model below (so zero points of ar_villabayside0 sit outside).
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (0.95 x 2.10 leaves with handles on both sides)
front_door = p.door('portal', (DOOR_F_C - 0.475, 3.81, F), 0)
back_door = p.door('portal', (DOOR_B_C - 0.475, -4.45, F), 0)
bed_door = p.door('panel', (5.81, DOOR_BED[0] - 0.03, F), 90)
bath_door = p.door('panel', (-1.02, DOOR_BATH[0] - 0.03, F), 90)

# ---------------------------------------------------------------------------------------------------- cut villa_sfn_chris_01
vis_holes = [
    ((DOOR_F_RAW[0], Y_N - 0.02, DOOR_F_RAW[2]), (DOOR_F_RAW[1], 3.94, DOOR_F_RAW[3])),
    ((DOOR_B_RAW[0], -4.60, F), (DOOR_B_RAW[1], Y_S + 0.02, DOOR_B[3] + 0.05)),
    ((WIN_F1[0], Y_N - 0.02, WIN_F1[2]), (WIN_F1[1], 3.94, WIN_F1[3])),
    ((WIN_F2[0], Y_N - 0.02, WIN_F2[2]), (WIN_F2[1], 3.94, WIN_F2[3])),
    ((WIN_B1[0], -4.60, WIN_B1[2]), (WIN_B1[1], Y_S + 0.02, WIN_B1[3])),
    ((WIN_B2[0], -4.60, WIN_B2[2]), (WIN_B2[1], Y_S + 0.02, WIN_B2[3])),
    ((WIN_EN[0], Y_EN - 0.02, WIN_EN[2]), (WIN_EN[1], 9.30, WIN_EN[3])),
    ((5.68, WIN_EW[0], WIN_EW[2]), (X_EW + 0.02, WIN_EW[1], WIN_EW[3])),
    ((X_EE - 0.02, WIN_EE[0], WIN_EE[2]), (11.16, WIN_EE[1], WIN_EE[3])),
    ((WIN_ES[0], -4.62, WIN_ES[2]), (WIN_ES[1], Y_ES + 0.02, WIN_ES[3])),
]

ROOM_MAIN = ((X_W - 0.02, Y_S - 0.02, F - 0.02), (SPINE_X0 + 0.02, Y_N + 0.02, H + 0.04))
ROOM_EAST = ((X_EW - 0.02, Y_ES - 0.02, F - 0.02), (X_EE + 0.02, Y_EN + 0.02, H + 0.04))

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_EAST, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Add stucco reveals for every cut opening
UV_STUCCO = 0.25
parts.append(cut.frame((DOOR_F_RAW[0], Y_N, DOOR_F_RAW[2]), (DOOR_F_RAW[1], 3.89, DOOR_F_RAW[3]), 1, STUCCO_EXT, uv=UV_STUCCO))
parts.append(cut.frame((DOOR_B_RAW[0], -4.53, F), (DOOR_B_RAW[1], Y_S, DOOR_B[3] + 0.05), 1, STUCCO_EXT, uv=UV_STUCCO))
for w in (WIN_F1, WIN_F2):
    parts.append(cut.frame((w[0], Y_N, w[2]), (w[1], 3.89, w[3]), 1, STUCCO_EXT, uv=UV_STUCCO))
for w in (WIN_B1, WIN_B2):
    parts.append(cut.frame((w[0], -4.53, w[2]), (w[1], Y_S, w[3]), 1, STUCCO_EXT, uv=UV_STUCCO))
parts.append(cut.frame((WIN_EN[0], Y_EN, WIN_EN[2]), (WIN_EN[1], 9.24, WIN_EN[3]), 1, STUCCO_EXT, uv=UV_STUCCO))
parts.append(cut.frame((5.74, WIN_EW[0], WIN_EW[2]), (X_EW, WIN_EW[1], WIN_EW[3]), 0, STUCCO_EXT, uv=UV_STUCCO))
parts.append(cut.frame((X_EE, WIN_EE[0], WIN_EE[2]), (11.09, WIN_EE[1], WIN_EE[3]), 0, STUCCO_EXT, uv=UV_STUCCO))
parts.append(cut.frame((WIN_ES[0], -4.54, WIN_ES[2]), (WIN_ES[1], Y_ES, WIN_ES[3]), 1, STUCCO_EXT, uv=UV_STUCCO))

# Exterior red-brick stoop at the back door using the building's own sjmhoodlawn9s texture (keeps step <= 0.21 m)
import dff as _dff


def _brick_box(low, high):
    x0, y0, z0 = low
    x1, y1, z1 = high
    verts = np.array([
        [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
        [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
    ], float)
    quads = [
        ([4, 5, 6, 7], (0, 0, 1)),
        ([0, 3, 2, 1], (0, 0, -1)),
        ([0, 1, 5, 4], (0, -1, 0)),
        ([2, 3, 7, 6], (0, 1, 0)),
        ([3, 0, 4, 7], (-1, 0, 0)),
        ([1, 2, 6, 5], (1, 0, 0)),
    ]
    vs, ts, uvs, ns = [], [], [], []
    for idxs, nrm in quads:
        base = len(vs)
        q = verts[idxs]
        vs.extend(q)
        ns.extend([nrm] * 4)
        if abs(nrm[2]) > 0.5:
            uvs.extend(q[:, :2] / 1.2)
        elif abs(nrm[1]) > 0.5:
            uvs.extend(q[:, [0, 2]] / 1.2)
        else:
            uvs.extend(q[:, [1, 2]] / 1.2)
        ts.extend([[base, base + 1, base + 2], [base, base + 2, base + 3]])
    vs, ts, uvs, ns = np.array(vs), np.array(ts), np.array(uvs), np.array(ns)
    day = np.full((len(vs), 4), 220, np.uint8)
    day[:, 3] = 255
    return _dff.Part(vs, ts, np.zeros(len(ts), int), [_dff.material(B.parts[0].materials[3]['texture'])], uvs, ns, day, day)


parts.append(_brick_box((-1.32, -5.62, -2.58), (0.68, -4.52, -2.164)))
parts.append(_brick_box((-1.32, -6.04, -2.58), (0.68, -5.62, -2.372)))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_EAST, **p.in_building(B))
for low, high in vis_holes:
    # extend slightly past collision boxes (which extend out to 11.31, 9.45, -4.89, 4.24)
    l2 = (low[0] - 0.15, low[1] - 0.36, low[2])
    h2 = (high[0] + 0.22, high[1] + 0.36, high[2])
    solid = cut.collision(solid, l2, h2, **p.in_building(B))
solid.add_box((-1.32, -5.62, -2.58), (0.68, -4.52, -2.164)) if hasattr(solid, 'add_box') else solid.boxes.append((-1.32, -5.62, -2.58, 0.68, -4.52, -2.164, 0, 0, 187, 0))
solid.add_box((-1.32, -6.04, -2.58), (0.68, -5.62, -2.372)) if hasattr(solid, 'add_box') else solid.boxes.append((-1.32, -6.04, -2.58, 0.68, -5.62, -2.372, 0, 0, 187, 0))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- prop helper
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, back=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first, back=back)
    if collide:
        s.solid_game(thing, 0, 0 if not back else -thing.size[1] / 2)
        s.mesh.make()
    return thing


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 18)
    q = [(-width / 2, -0.025, z - F - height / 2), (width / 2, -0.025, z - F - height / 2),
         (width / 2, -0.025, z - F + height / 2), (-width / 2, -0.025, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- 1. LIVING ROOM (east wing north)
# Fieldstone fireplace centered at y = 4.85 on east wall (matches exterior chimney roughmotwall1 at y=3.63..6.08!)
fp = sets.Set(p, 'fireplace', (X_EE, 4.85, F), 180, 10)
fm = fp.mesh
fm.box((-1.08, -0.56, 0.0), (1.08, -0.01, 0.14), STONE_T, (218, 212, 200))          # raised stone hearth slab
fm.box((-1.02, -0.50, 0.14), (-0.54, -0.01, 1.48), STONE_T, (232, 226, 216))        # left stone cheek
fm.box((0.54, -0.50, 0.14), (1.02, -0.01, 1.48), STONE_T, (232, 226, 216))          # right stone cheek
fm.box((-0.54, -0.14, 0.14), (0.54, -0.01, 1.48), PAINT_T, (32, 26, 24))            # soot-darkened firebox back
fm.box((-1.02, -0.50, 1.12), (1.02, -0.01, 1.48), STONE_T, (232, 226, 216))         # breast above firebox
fm.box((-0.82, -0.44, 1.48), (0.82, -0.01, H - F), STONE_T, (226, 220, 210))        # stone chimney breast to ceiling
# Thick oak mantel shelf
fm.box((-1.14, -0.60, 1.38), (1.14, -0.01, 1.48), FLOOR_WOOD, (216, 182, 138))
# Logs, iron grate & bright glowing embers inside firebox (clearly visible at seated/standing eye height!)
fm.box((-0.56, -0.50, 0.14), (0.56, -0.47, 0.18), STEEL, (42, 44, 48))
fm.box((-0.56, -0.50, 1.08), (0.56, -0.47, 1.13), STEEL, (42, 44, 48))
fm.box((-0.56, -0.50, 0.18), (-0.51, -0.47, 1.08), STEEL, (42, 44, 48))
fm.box((0.51, -0.50, 0.18), (0.56, -0.47, 1.08), STEEL, (42, 44, 48))
# Dark recessed firebox interior panels + raised glowing fire bed
fm.box((-0.54, -0.18, 0.14), (0.54, -0.01, 1.12), PAINT_T, (18, 14, 14))
for gx in (-0.36, -0.12, 0.12, 0.36):
    fm.box((gx - 0.015, -0.42, 0.14), (gx + 0.015, -0.22, 0.26), STEEL, (34, 34, 38))
fm.box((-0.40, -0.42, 0.24), (0.40, -0.22, 0.27), STEEL, (34, 34, 38))
for lx, ly, col in ((-0.20, -0.32, (238, 108, 28)), (0.04, -0.30, (252, 168, 48)), (0.24, -0.33, (226, 92, 24))):
    fm.box((lx - 0.14, ly - 0.09, 0.26), (lx + 0.14, ly + 0.09, 0.36), PAINT_T, col, light=1.85)
for lx, h_f, col in ((-0.12, 0.56, (252, 134, 36)), (0.08, 0.62, (255, 198, 72)), (0.20, 0.52, (238, 102, 28))):
    fm.rod((lx, -0.31, 0.34), (lx + 0.02, -0.31, h_f), 0.06, PAINT_T, col, sides=6, end_radius=0.01)
fm.rod((-0.36, -0.36, 0.32), (0.32, -0.26, 0.42), 0.052, FLOOR_WOOD, (76, 46, 28), sides=7)
fm.rod((-0.26, -0.24, 0.36), (0.22, -0.38, 0.46), 0.048, FLOOR_WOOD, (64, 38, 22), sides=7)
# Brass mantel candlesticks & small stacked books
for cx in (-0.86, 0.86):
    fm.rod((cx, -0.32, 1.48), (cx, -0.32, 1.51), 0.055, STEEL, (212, 178, 86), sides=8)
    fm.rod((cx, -0.32, 1.51), (cx, -0.32, 1.66), 0.016, STEEL, (212, 178, 86), sides=8)
    fm.rod((cx, -0.32, 1.66), (cx, -0.32, 1.78), 0.014, PAINT_T, CREAM, sides=8)
for k, col in enumerate(((64, 96, 128), (154, 72, 56), (92, 124, 92))):
    fm.box((-0.44 + k * 0.02, -0.38, 1.48 + k * 0.036), (-0.18 + k * 0.02, -0.20, 1.514 + k * 0.036), PAINT_T, col)
fm.solid((-1.10, -0.58, 0), (1.10, 0, 1.48))
fp.occupies((-1.10, -0.58, 0), (1.10, 0, H - F))
fm.make()

# Framed Bayside coastal map hanging on the stone chimney breast above the mantel
sets.picture(p, (X_EE - 0.44, 4.85, F), 180, image=pictures.state_map((-2900, 1800), (-1800, 2750), (512, 384)),
             width=1.02, height=0.72, z=1.94, mount=0.03, frame=OAK_DARK)

# Woven coastal rug centered before the fireplace
lrug = sets.Set(p, 'living rug', (8.75, 4.85, F), 270, 11)
lrug.mesh.face([(-1.75, -1.35, 0.006), (1.75, -1.35, 0.006), (1.75, 1.35, 0.006), (-1.75, 1.35, 0.006)],
               (0, 0, 1), RUG_T, fit=True)
lrug.mesh.make()

# Sofa (1763 low_couch_1, front -y -> facing 0 makes front face +x straight toward the fireplace!)
prop(1763, 7.22, 4.85 - 0.62, 0, back=False)
# Oak coffee table centered between sofa & fireplace, oriented PARALLEL to sofa & fireplace (facing=0!)
ct = sets.Set(p, 'coffee table', (8.88, 4.85, F), 0, 12)
cm = ct.mesh
cm.box((-0.62, -0.34, 0.40), (0.62, 0.34, 0.45), FLOOR_WOOD, (218, 184, 140))
for lx in (-0.54, 0.48):
    for ly in (-0.27, 0.21):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.40), PAINT_T, OAK_DARK)
cm.box((-0.50, -0.22, 0.14), (0.50, 0.22, 0.17), FLOOR_WOOD, (196, 162, 120))
# Magazines / coastal book & shell bowl
cm.box((-0.34, -0.14, 0.45), (-0.06, 0.10, 0.485), PAINT_T, NAVY)
cm.vessel((0.18, 0.04, 0.45), 0.08, 0.07, 0.11, 0.05, (238, 232, 218), (186, 152, 108))
cm.solid((-0.62, -0.34, 0), (0.62, 0.34, 0.45))
ct.occupies((-0.62, -0.34, 0), (0.62, 0.34, 0.56))
cm.make()
sets.cup(p, (8.76, 4.50, F + 0.45), 0, (244, 240, 230), mug=True, seed=13)
sets.cup(p, (9.02, 5.20, F + 0.45), 180, (78, 114, 138), mug=True, seed=14)

# Matching armchair (1755 med_single_2, front -y) facing south toward sofa/fireplace (clear of north & west windows!)
prop(1755, 8.75, 6.88, 270, back=False)
# Rocking chair (2096, front -y) angled north-east toward fireplace
prop(2096, 8.85, 2.75, 45, back=False)

# Tall wood bookshelf (1742) on east wall south of fireplace (clear of chimney y=3.63..6.08, back against wall facing west=180!)
prop(1742, X_EE - 0.04, 2.25, 180, back=True)

# Low coastal sideboard on south wall of living room (y = CROSS_Y1 = 0.98, facing +y=90!)
sb = sets.Set(p, 'sideboard', (8.10, CROSS_Y1, F), 90, 15)
sbm = sb.mesh
sbm.box((-0.82, -0.44, 0.0), (0.82, -0.02, 0.78), PAINT_T, (236, 232, 222))
sbm.box((-0.86, -0.47, 0.78), (0.86, -0.02, 0.82), FLOOR_WOOD, (214, 178, 132))
for dx in (-0.42, 0.42):
    sbm.box((dx - 0.34, -0.455, 0.12), (dx + 0.34, -0.435, 0.68), PAINT_T, (96, 126, 148))
    sbm.rod((dx + (0.22 if dx < 0 else -0.22), -0.47, 0.42), (dx + (0.22 if dx < 0 else -0.22), -0.47, 0.50), 0.014, STEEL, (206, 174, 88), sides=6)
# Vintage tabletop wooden radio
sbm.box((-0.56, -0.34, 0.82), (-0.18, -0.14, 1.02), FLOOR_WOOD, (146, 98, 58))
sbm.box((-0.52, -0.345, 0.86), (-0.30, -0.34, 0.98), PAINT_T, (226, 214, 184))
sbm.rod((-0.24, -0.348, 0.90), (-0.24, -0.342, 0.90), 0.02, STEEL, (42, 42, 46), sides=8)
# Table lamp
sbm.rod((0.46, -0.24, 0.82), (0.46, -0.24, 1.06), 0.065, PAINT_T, (84, 118, 138), sides=10, end_radius=0.04)
sbm.rod((0.46, -0.24, 1.06), (0.46, -0.24, 1.24), 0.14, PAINT_T, (246, 238, 214), sides=10, end_radius=0.085, inside=True)
sbm.solid((-0.86, -0.47, 0), (0.86, 0, 0.82))
sb.occupies((-0.86, -0.47, 0), (0.86, 0, 1.26))
sbm.make()

# Framed Bayside sea view above the sideboard + lighthouse/bay view north of fireplace
sets.picture(p, (8.10, CROSS_Y1, F), 90, image=pictures.photo((-2400, 2240, 14.0), (-2600, 2120, 4.0), (512, 256)),
             width=0.92, height=0.62, z=1.78, mount=0.03, frame=OAK_DARK)
sets.picture(p, (X_EE, 7.35, F), 180, image=pictures.photo((-2605, 2260, 12.0), (-2480, 2200, 4.0), (512, 256)),
             width=0.96, height=0.64, z=1.78, mount=0.03, frame=OAK_DARK)

# Floor lamp & potted plants in sunny corners of living room
fl = sets.Set(p, 'floor lamp', (10.30, 8.40, F), 270, 16)
fl.mesh.rod((0, 0, 0), (0, 0, 0.04), 0.16, STEEL, (186, 152, 74), sides=10)
fl.mesh.rod((0, 0, 0.04), (0, 0, 1.48), 0.02, STEEL, (186, 152, 74), sides=8)
fl.mesh.rod((0, 0, 1.38), (0, 0, 1.66), 0.22, PAINT_T, (248, 238, 212), sides=10, end_radius=0.14, inside=True)
fl.mesh.solid((-0.16, -0.16, 0), (0.16, 0.16, 1.66))
fl.occupies((-0.16, -0.16, 0), (0.16, 0.16, 1.68))
fl.mesh.make()
prop(2253, 6.48, 8.45, 0)

# ---------------------------------------------------------------------------------------------------- 2. MASTER BEDROOM (east wing south)
# Bed centered at y=-2.80 with our crisp woven coastal rug & custom slim nightstands (clears bedroom doorway y=-0.45..0.44 completely!)
sets.bed(p, (X_EW, -2.80, F), 0, model=1794, stands=0, lamp=False, rug=None, shade=(238, 212, 164), seed=31)
brug = sets.Set(p, 'bedroom rug', (7.55, -2.80, F), 270, 35)
brug.mesh.face([(-1.35, -1.15, 0.006), (1.35, -1.15, 0.006), (1.35, 1.15, 0.006), (-1.35, 1.15, 0.006)],
               (0, 0, 1), RUG_T, fit=True)
brug.mesh.make()
ns = sets.Set(p, 'nightstands', (0, 0, 0), 270, 34)
nsm = ns.mesh
for ny in (-4.04, -1.56):
    nsm.box((X_EW + 0.03, ny - 0.24, F), (X_EW + 0.50, ny + 0.24, F + 0.58), PAINT_T, (238, 236, 228), solid=True)
    nsm.box((X_EW + 0.03, ny - 0.26, F + 0.58), (X_EW + 0.52, ny + 0.26, F + 0.62), FLOOR_WOOD, (214, 178, 134))
    nsm.box((X_EW + 0.50, ny - 0.18, F + 0.34), (X_EW + 0.515, ny + 0.18, F + 0.52), PAINT_T, (108, 134, 152))
    nsm.rod((X_EW + 0.52, ny, F + 0.43), (X_EW + 0.535, ny, F + 0.43), 0.015, STEEL, (212, 178, 88), sides=6)
    nsm.rod((X_EW + 0.26, ny, F + 0.62), (X_EW + 0.26, ny, F + 0.80), 0.055, PAINT_T, (84, 118, 138), sides=8, end_radius=0.035)
    nsm.rod((X_EW + 0.26, ny, F + 0.80), (X_EW + 0.26, ny, F + 0.96), 0.12, PAINT_T, (246, 238, 214), sides=8, end_radius=0.075, inside=True)
ns.occupies((X_EW + 0.02, -4.30, F), (X_EW + 0.54, -3.76, F + 0.98))
ns.occupies((X_EW + 0.02, -1.84, F), (X_EW + 0.54, -1.30, F + 0.98))
nsm.make()

# Painted dresser against north wall (y = CROSS_Y0 = 0.86, facing -y=270!)
dr = sets.Set(p, 'dresser', (8.35, CROSS_Y0, F), 270, 32)
drm = dr.mesh
drm.box((-0.68, -0.46, 0.0), (0.68, -0.02, 0.92), PAINT_T, (238, 236, 228))
drm.box((-0.72, -0.49, 0.92), (0.72, -0.02, 0.96), FLOOR_WOOD, (214, 178, 134))
for rz in (0.14, 0.39, 0.64):
    drm.box((-0.60, -0.475, rz), (0.60, -0.455, rz + 0.21), PAINT_T, (108, 134, 152))
    for kx in (-0.28, 0.28):
        drm.rod((kx, -0.49, rz + 0.10), (kx, -0.47, rz + 0.10), 0.018, STEEL, (212, 178, 88), sides=6)
# Bedside/dresser alarm clock & folded towel
drm.box((-0.44, -0.32, 0.96), (-0.28, -0.22, 1.07), PAINT_T, NAVY)
drm.box((0.18, -0.36, 0.96), (0.50, -0.14, 1.05), PAINT_T, SEA_GLASS)
drm.solid((-0.72, -0.49, 0), (0.72, 0, 0.96))
dr.occupies((-0.72, -0.49, 0), (0.72, 0, 1.10))
drm.make()

# Painted coastal wardrobe on east wall north of window WIN_EE (y=-2.64..-1.13)
wr = sets.Set(p, 'wardrobe', (X_EE, -0.18, F), 180, 33)
wrm = wr.mesh
wrm.box((-0.58, -0.56, 0.0), (0.58, -0.02, 1.98), PAINT_T, (238, 236, 228))
wrm.box((-0.61, -0.59, 1.98), (0.61, -0.02, 2.04), FLOOR_WOOD, (210, 174, 130))
for dx in (-0.28, 0.28):
    wrm.box((dx - 0.25, -0.575, 0.14), (dx + 0.25, -0.555, 1.88), PAINT_T, (226, 228, 224))
wrm.rod((-0.06, -0.59, 0.96), (-0.06, -0.57, 1.12), 0.014, STEEL, (212, 178, 88), sides=6)
wrm.rod((0.06, -0.59, 0.96), (0.06, -0.57, 1.12), 0.014, STEEL, (212, 178, 88), sides=6)
wrm.solid((-0.61, -0.59, 0), (0.61, 0, 2.04))
wr.occupies((-0.61, -0.59, 0), (0.61, 0, 2.06))
wrm.make()

# Sunny reading armchair in south-east corner of bedroom (clear of both tall windows, facing NW into room!)
prop(1755, 9.85, -3.35, 135, back=False)

# ---------------------------------------------------------------------------------------------------- 3. FOYER & DINING ROOM (main wing north)
# Oak dining table (1.60 x 0.90 x 0.74 m) centered under the two front windows
DT_X, DT_Y = 2.24, 1.90
dtbl = sets.Set(p, 'dining table', (DT_X, DT_Y, F), 270, 40)
dm = dtbl.mesh
dm.box((-0.80, -0.45, 0.70), (0.80, 0.45, 0.745), FLOOR_WOOD, (224, 194, 150))
dm.box((-0.72, -0.37, 0.64), (0.72, 0.37, 0.70), PAINT_T, OAK_DARK)
for lx in (-0.70, 0.64):
    for ly in (-0.36, 0.30):
        dm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.64), PAINT_T, OAK_DARK)
# Centerpiece ceramic bowl & wildflower vase + 2 plates
dm.vessel((0.0, 0.0, 0.745), 0.09, 0.08, 0.13, 0.06, (242, 236, 224), (192, 128, 62))
dm.rod((-0.24, 0.06, 0.745), (-0.24, 0.06, 0.90), 0.052, PAINT_T, SLATE_BLUE, sides=8, end_radius=0.036)
for px, py in ((-0.46, -0.24), (0.44, 0.24)):
    dm.rod((px, py, 0.745), (px, py, 0.76), 0.12, PAINT_T, (246, 242, 234), sides=10)
dm.solid((-0.80, -0.45, 0), (0.80, 0.45, 0.745))
dtbl.occupies((-0.80, -0.45, 0), (0.80, 0.45, 0.92))
dm.make()
sets.cup(p, (DT_X - 0.30, DT_Y - 0.28, F + 0.745), 0, (244, 240, 230), mug=True, seed=41)
sets.cup(p, (DT_X + 0.28, DT_Y + 0.28, F + 0.745), 180, (78, 114, 138), mug=True, seed=42)

# 4 wooden dining chairs (1720 rest_chair, front -y) facing inward toward table!
for cx in (DT_X - 0.44, DT_X + 0.44):
    prop(1720, cx, DT_Y + 0.78, 270)   # north side -> faces -y (south toward table!)
    prop(1720, cx, DT_Y - 0.78, 90)    # south side -> faces +y (north toward table!)

# Foyer console table against bathroom north wall (y = BATH_Y3 + 0.12 = 1.57, facing +y=90 into foyer!)
fc = sets.Set(p, 'foyer console', (-1.99, BATH_Y3 + 0.12, F), 90, 43)
fcm = fc.mesh
fcm.box((-0.62, -0.36, 0.74), (0.62, -0.02, 0.78), FLOOR_WOOD, (218, 186, 142))
for lx in (-0.56, 0.50):
    for ly in (-0.32, -0.08):
        fcm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.74), PAINT_T, (238, 236, 228))
fcm.box((-0.52, -0.30, 0.20), (0.52, -0.06, 0.23), PAINT_T, (238, 236, 228))
fcm.vessel((0.30, -0.18, 0.78), 0.06, 0.06, 0.10, 0.04, (198, 168, 86), (138, 114, 54))
fcm.solid((-0.62, -0.36, 0), (0.62, 0, 0.78))
fc.occupies((-0.62, -0.36, 0), (0.62, 0, 0.90))
fcm.make()
sets.telephone(p, (-2.24, BATH_Y3 + 0.30, F + 0.78), 90, colour=(52, 82, 118), seed=44)

# Doormats inside front & back doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 45)
mats.mesh.face([(DOOR_F_C - 0.48, Y_N - 0.78, F + 0.005), (DOOR_F_C + 0.48, Y_N - 0.78, F + 0.005),
                (DOOR_F_C + 0.48, Y_N - 0.06, F + 0.005), (DOOR_F_C - 0.48, Y_N - 0.06, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_B_C - 0.48, Y_S + 0.06, F + 0.005), (DOOR_B_C + 0.48, Y_S + 0.06, F + 0.005),
                (DOOR_B_C + 0.48, Y_S + 0.78, F + 0.005), (DOOR_B_C - 0.48, Y_S + 0.78, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Coat peg rail on west foyer wall (x = X_W, y = 2.65)
pegs = sets.Set(p, 'coat pegs', (X_W, 2.65, F), 0, 46)
pegs.mesh.box((-0.56, -0.04, 1.56), (0.56, 0.0, 1.66), FLOOR_WOOD, (192, 152, 108))
for px in (-0.42, -0.14, 0.14, 0.42):
    pegs.mesh.rod((px, -0.04, 1.61), (px, -0.10, 1.61), 0.015, STEEL, (206, 174, 88), sides=6)
pegs.mesh.box((-0.24, -0.12, 1.02), (-0.04, -0.06, 1.58), PAINT_T, (64, 92, 128))   # rain jacket
pegs.mesh.box((0.06, -0.12, 1.08), (0.24, -0.06, 1.58), PAINT_T, (186, 148, 86))    # windbreaker
pegs.mesh.make()
prop(2253, -2.45, 3.30, 0)

# ---------------------------------------------------------------------------------------------------- 4. COASTAL KITCHEN (main wing south)
# Rebuild kitchen south counter with simple explicit world coordinates inside a Set at (0,0,0), facing=270
kc = sets.Set(p, 'kitchen south', (0, 0, 0), 270, 50)
km = kc.mesh
# Set at (0,0,0), facing=270 means local (x, y, z) == building (x, y, z)!
# Counter stops at x = 4.82 so it sits cleanly beside the fridge (x = 4.88..5.72) with zero overlap!
km.box((1.00, Y_S, F), (4.82, Y_S + 0.68, F + 0.86), PAINT_T, SLATE_BLUE)
km.box((1.00, Y_S + 0.67, F), (4.82, Y_S + 0.70, F + 0.09), PAINT_T, NAVY)
for cx in (1.36, 2.00, 2.64, 3.28, 3.92, 4.50):
    km.box((cx - 0.26, Y_S + 0.675, F + 0.14), (cx + 0.26, Y_S + 0.695, F + 0.78), PAINT_T, (94, 130, 154))
    km.box((cx + 0.15, Y_S + 0.69, F + 0.48), (cx + 0.18, Y_S + 0.71, F + 0.64), STEEL, (206, 210, 214))
km.box((0.98, Y_S, F + 0.86), (4.84, Y_S + 0.72, F + 0.90), PAINT_T, (238, 236, 228))
# Sink bowl centered under WIN_B1 (x = 1.97)
km.box((1.65, Y_S + 0.16, F + 0.90), (2.29, Y_S + 0.56, F + 0.914), STEEL, (98, 106, 114))
km.rod((1.97, Y_S + 0.36, F + 0.914), (1.97, Y_S + 0.36, F + 0.92), 0.04, STEEL, (40, 42, 46), sides=8)
# Dish sponge & soap bottle
km.box((2.34, Y_S + 0.28, F + 0.90), (2.44, Y_S + 0.38, F + 0.94), PAINT_T, (232, 198, 72))
# Cutting board & kettle in middle prep section (x = 2.65..3.55)
km.box((2.74, Y_S + 0.20, F + 0.90), (3.26, Y_S + 0.54, F + 0.93), FLOOR_WOOD, (216, 182, 134))
km.rod((3.44, Y_S + 0.30, F + 0.90), (3.44, Y_S + 0.30, F + 1.07), 0.09, STEEL, (196, 200, 206), sides=10, end_radius=0.065)
# Coffee canisters under WIN_B2
for cx, col in ((4.04, (238, 234, 224)), (4.24, (78, 114, 138)), (4.44, (192, 96, 68))):
    km.rod((cx, Y_S + 0.20, F + 0.90), (cx, Y_S + 0.20, F + 1.08), 0.065, PAINT_T, col, sides=10)
    km.rod((cx, Y_S + 0.20, F + 1.08), (cx, Y_S + 0.20, F + 1.10), 0.068, STEEL, (198, 202, 206), sides=10)
# Open wall shelf above sink-free space between windows (x = 2.68..3.62)
km.box((2.68, Y_S, F + 1.56), (3.62, Y_S + 0.28, F + 1.60), FLOOR_WOOD, (212, 178, 132))
for px in (2.90, 3.16, 3.42):
    km.rod((px, Y_S + 0.14, F + 1.60), (px, Y_S + 0.14, F + 1.68), 0.10, PAINT_T, (242, 240, 232), sides=10)
# Range hood above east-wall cooker (cooker at x=5.74, y=-2.50)
km.box((5.10, -2.86, F + 1.68), (5.74, -2.14, F + 1.88), STEEL, (186, 190, 196))
km.box((5.42, -2.72, F + 1.88), (5.74, -2.28, H), STEEL, (176, 180, 186))
km.solid((0.98, Y_S, F), (4.84, Y_S + 0.72, F + 0.90))
kc.occupies((0.98, Y_S, F), (4.84, Y_S + 0.72, F + 0.96))
km.make()
sets.tap(p, (1.97, Y_S + 0.14, F + 0.90), 90, seed=51)
sets.cooker(p, (SPINE_X0, -2.50, F), 180, colour=(240, 238, 230), width=0.68, deep=0.64, seed=52)
prop(2147, SPINE_X0 - 0.02, -3.52, 180, back=True)

# Butcher-block kitchen island with 2 barstools on the north (dining) side
isl = sets.Set(p, 'kitchen island', (2.95, -1.68, F), 270, 53)
ilm = isl.mesh
ilm.box((-0.90, -0.37, 0.84), (0.90, 0.37, 0.90), FLOOR_WOOD, (226, 196, 152))
ilm.box((-0.82, -0.30, 0.0), (0.82, 0.24, 0.84), PAINT_T, (238, 236, 228))
ilm.vessel((-0.44, 0.02, 0.90), 0.12, 0.11, 0.15, 0.08, (238, 232, 220), (196, 118, 62))
ilm.box((0.20, -0.14, 0.90), (0.64, 0.12, 1.00), FLOOR_WOOD, (194, 132, 72))  # loaf of bread
ilm.solid((-0.90, -0.37, 0), (0.90, 0.37, 0.90))
isl.occupies((-0.90, -0.37, 0), (0.90, 0.37, 1.04))
ilm.make()
# Barstools on north side (facing south = 270 into island? sets.stools faces -y of set -> facing=90 puts front toward +y, behind counter at y=-1.31)
sets.stools(p, (2.95, -1.31, F), 90, count=2, spacing=0.76, colour=NAVY, high=True, seed=54)

# Kitchen tide chalkboard (one gentle seaside joke) & calendar on spine wall (clear of bedroom door y=-0.45..0.44!)
hang(SPINE_X0 - 0.005, -1.78, F + 1.62, 180, TIDE_T, 0.96, 0.48, 'tide')
hang(SPINE_X0 - 0.005, -0.92, F + 1.62, 180, CAL_T, 0.48, 0.48, 'cal')

# ---------------------------------------------------------------------------------------------------- 5. BATHROOM (west wing middle)
# Toilet, basin with taps, mirror cabinet, towel & light bar on south wall (width=1.82 m)
sets.bathroom(p, (-1.99, BATH_Y0, F), 90, width=1.82, mirror='cabinet', tiles=None, towel=SLATE_BLUE, tub=False, seed=60)

# Built-in tiled walk-in shower at north end of bathroom (y = 0.62..1.45, x = -2.90..-1.08)
sh = sets.Set(p, 'shower', (0, 0, 0), 270, 61)
shm = sh.mesh
shm.box((X_W, 0.62, F), (BATH_X0, 0.72, F + 0.12), PAINT_T, (238, 240, 238), solid=True)      # low curb
shm.box((X_W, 0.72, F), (BATH_X0, BATH_Y3, F + 0.04), FLOOR_TILE, (236, 240, 240))            # shower tray
shm.rod((-1.99, 1.08, F + 0.04), (-1.99, 1.08, F + 0.048), 0.05, STEEL, (48, 52, 56), sides=8)
# Chrome shower riser & showerhead on west wall
shm.rod((X_W + 0.06, 1.08, F + 1.08), (X_W + 0.06, 1.08, F + 2.02), 0.016, STEEL, (206, 210, 214), sides=8)
shm.rod((X_W + 0.06, 1.08, F + 2.02), (X_W + 0.34, 1.08, F + 1.98), 0.014, STEEL, (206, 210, 214), sides=8)
shm.rod((X_W + 0.34, 1.08, F + 1.98), (X_W + 0.34, 1.08, F + 1.93), 0.09, STEEL, (206, 210, 214), sides=10)
# Hot/cold mixer handles
for dy, col in ((-0.12, (214, 92, 82)), (0.12, (82, 132, 206))):
    shm.rod((X_W, 1.08 + dy, F + 1.08), (X_W + 0.08, 1.08 + dy, F + 1.08), 0.022, STEEL, col, sides=6)
# Wooden duckboard bath mat outside shower curb
shm.box((-2.28, 0.16, F), (-1.66, 0.54, F + 0.025), FLOOR_WOOD, (214, 178, 134))
shm.make()
# Clear frameless glass shower screen covering west half of shower opening (east half stays open!)
sgl = sets.Set(p, 'shower glass', (0, 0, 0), 270, 62)
sgl.mesh.face([(X_W, 0.67, F + 0.12), (-1.94, 0.67, F + 0.12), (-1.94, 0.67, F + 1.98), (X_W, 0.67, F + 1.98)],
              (0, -1, 0), 'a51_glass', (214, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
sgl.mesh.solid((X_W, 0.65, F + 0.12), (-1.94, 0.69, F + 1.98))
sgl.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- 6. REAR MUDROOM (main wing south-west)
mb = sets.Set(p, 'mudroom bench', (X_W, -3.32, F), 0, 70)
mbm = mb.mesh
mbm.box((-0.68, -0.40, 0.42), (0.68, -0.02, 0.46), FLOOR_WOOD, (218, 184, 138))
mbm.box((-0.64, -0.36, 0.0), (-0.56, -0.06, 0.42), PAINT_T, NAVY)
mbm.box((0.56, -0.36, 0.0), (0.64, -0.06, 0.42), PAINT_T, NAVY)
mbm.box((-0.34, -0.34, 0.0), (0.34, -0.08, 0.28), FLOOR_WOOD, (164, 128, 86))   # woven basket
mbm.solid((-0.68, -0.40, 0), (0.68, 0, 0.46))
mb.occupies((-0.68, -0.40, 0), (0.68, 0, 0.60))
mbm.make()

# Ceiling lamps across every room
sets.ceiling_lamps(p, (8.40, 5.10, F), 270, H - F, rows=2, columns=1, spacing=(2.2, 3.8), style='shade', colour=(255, 240, 206))
sets.ceiling_lamps(p, (8.40, -1.75, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='shade', colour=(255, 238, 202))
sets.ceiling_lamps(p, (2.25, 1.80, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='shade', colour=(255, 242, 210))
sets.ceiling_lamps(p, (3.20, -2.55, F), 270, H - F, rows=1, columns=2, spacing=(2.2, 2.2), style='panel', colour=(255, 244, 218))
sets.ceiling_lamps(p, (-1.99, -0.35, F), 270, H - F, rows=1, columns=1, spacing=(2.2, 2.2), style='panel', colour=(255, 248, 232))

# ---------------------------------------------------------------------------------------------------- people (3 residents, life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_W, Y_S, F - 0.3), *local(X_EE, Y_EN, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.VillaBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
# Outside approach along the front brick walkway to the concrete sidewalk (stays outside all hedges)
h.point('street', DOOR_F_C, 12.0, -2.65)
h.point('walk', DOOR_F_C, 6.20, -2.55)
h.point('porch', DOOR_F_C, 5.35, F)
# Foyer & dining room (routes cleanly around dining table & tucked chairs)
h.point('foyer', DOOR_F_C, 2.85, F)
h.point('dining_nw_c', 0.45, 3.35, F)
h.point('dining_n', 2.24, 3.35, F)
h.point('dining_ne_c', 4.40, 3.35, F)
h.point('dining_w', 0.45, 1.90, F)
h.point('dining_sw_c', 0.45, 0.20, F)
h.point('dining_s', 2.24, 0.20, F)
h.point('dining_se', 4.40, 0.20, F)
h.point('dining_e', 4.40, 1.90, F)
# Living room (routes cleanly around sofa, rocking chair & armchair)
h.point('arch', 5.80, 2.25, F)
h.point('living_sw', 6.45, 1.90, F)
h.point('living_se', 9.75, 1.90, F)
h.point('living_r', 9.75, 3.35, F)
h.point('living_w', 6.45, 6.10, F)
h.point('living_n', 8.75, 5.80, F)
h.point('living_fire_n', 8.00, 5.80, F)
h.point('living_fire', 8.00, 4.23, F)
# Kitchen & mudroom
h.point('hall_mid', 0.05, -0.05, F)
h.point('hall_s', 0.05, -2.50, F)
h.point('kitchen_w', 1.25, -2.50, F)
h.point('kitchen_sink', 1.97, -3.10, F)
h.point('kitchen_stove', 4.35, -2.50, F)
h.point('mudroom', -1.80, -3.20, F)
# Bathroom
h.point('bath_out', -0.30, -0.05, F)
h.point('bath_in', -1.99, -0.05, F)
# Master bedroom
h.point('bed_out', 4.95, 0.00, F)
h.point('bed_in', 6.55, 0.00, F)
h.point('bed_mid', 8.85, -0.60, F)
h.point('bed_e', 8.85, -2.30, F)

h.link('street', 'walk', 'porch', 'foyer', 'dining_w', 'dining_sw_c', 'dining_s', 'dining_se', 'dining_e', 'arch', 'living_sw', 'living_w', 'living_n', 'living_fire_n', 'living_fire')
h.link('foyer', 'dining_nw_c', 'dining_n', 'dining_ne_c', 'dining_e')
h.link('living_sw', 'living_se', 'living_r')
h.link('dining_w', 'hall_mid', 'hall_s', 'kitchen_w', 'kitchen_sink')
h.link('kitchen_w', 'kitchen_stove')
h.link('hall_s', 'mudroom')
h.link('hall_mid', 'bath_out', 'bath_in')
h.link('dining_se', 'bed_out', 'bed_in', 'bed_mid', 'bed_e')

# Away points along the Bayside concrete sidewalk (12-15 m from street, out of sight of all windows & doors)
h.away(-12.0, 16.5, -2.65)
h.away(14.0, 14.0, -2.65)

# Living room spots (seats: 1755/1763 = 0.50 m, 2096 = 0.46 m)
h.spot('living_chair', 'living_n', (8.75, 6.88), (0, -1), 'sit', F, up=0.13)
h.spot('sofa', 'living_fire', (7.22, 4.23), (1, 0), 'sit', F, up=0.13)
h.spot('rocker', 'living_r', (8.85, 2.75), (1, 1), 'sit', F, up=0.09)
h.spot('sideboard', 'living_sw', (8.10, 1.90), (0, -1), 'look', F)
h.spot('bookshelf', 'living_se', (10.10, 1.90), (1, 0), 'look', F)
# Dining room spots (standing beside table; chairs stay tucked against the table)
h.spot('dining_n', 'dining_n', (2.24, 3.35), (0, -1), 'look', F)
h.spot('dining_e', 'dining_e', (4.40, 1.90), (-1, 0), 'stand', F)
# Kitchen, bathroom, foyer & front porch spots
h.spot('kitchen_sink', 'kitchen_sink', (1.97, -3.20), (0, -1), 'wash', F)
h.spot('kitchen_stove', 'kitchen_stove', (4.45, -2.50), (1, 0), 'look', F)
h.spot('kitchen_island', 'kitchen_w', (2.95, -2.50), (0, 1), 'stand', F)
h.spot('bath_basin', 'bath_in', (-2.44, -1.10), (0, -1), 'wash', F)
h.spot('foyer_talk', 'foyer', (-1.20, 2.55), (-1, -1), 'talk', F)
h.spot('porch_look', 'porch', (DOOR_F_C, 5.35), (0, 1), 'look', F)
# Bedroom spots (bed 1794 top = 0.70-0.71 m, head at west wall x=5.91)
h.spot('sleep_n', 'bed_mid', (7.10, -2.40), (0, 1), 'sleep_left', F, up=0.0)
h.spot('bed_chair', 'bed_e', (9.85, -3.35), (-1, 1), 'sit', F, up=0.13)
h.spot('dresser', 'bed_mid', (8.35, -0.05), (0, 1), 'look', F)

# 3 residents with distinct daily routines
h.person(158, 'man', {
    0: 'out',
    7: ('kitchen_stove', 'dining_n'),
    9: 'out',
    17: ('sofa', 'bookshelf'),
    19: ('dining_n', 'sideboard'),
    21: ('living_chair', 'porch_look'),
    23: 'out',
})
h.person(196, 'woman', {
    0: 'sleep_n',
    6: 'kitchen_sink',
    7: ('dining_e', 'kitchen_island'),
    9: 'out',
    14: ('kitchen_island', 'kitchen_stove'),
    18: 'kitchen_stove',
    19: ('dining_e', 'kitchen_sink'),
    21: ('dresser', 'bed_chair'),
    23: 'sleep_n',
})
h.person(198, 'woman', {
    0: 'out',
    9: ('dining_n', 'foyer_talk'),
    12: ('sideboard', 'bath_basin'),
    15: 'out',
    18: ('rocker', 'dining_e'),
    20: 'out',
})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_F_C, 8.5, -2.4)
p.opening((DOOR_F[0], Y_N, F), (DOOR_F[1], 3.89, DOOR_F[3]), axis=1)
p.opening((DOOR_B[0], -4.53, F), (DOOR_B[1], Y_S, DOOR_B[3]), axis=1)
for w in (WIN_F1, WIN_F2):
    p.opening((w[0], Y_N, w[2]), (w[1], 3.89, w[3]), axis=1)
for w in (WIN_B1, WIN_B2):
    p.opening((w[0], -4.53, w[2]), (w[1], Y_S, w[3]), axis=1)
p.opening((WIN_EN[0], Y_EN, WIN_EN[2]), (WIN_EN[1], 9.24, WIN_EN[3]), axis=1)
p.opening((5.74, WIN_EW[0], WIN_EW[2]), (X_EW, WIN_EW[1], WIN_EW[3]), axis=0)
p.opening((X_EE, WIN_EE[0], WIN_EE[2]), (11.09, WIN_EE[1], WIN_EE[3]), axis=0)
p.opening((WIN_ES[0], -4.54, WIN_ES[2]), (WIN_ES[1], Y_ES, WIN_ES[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_F_C, 2.85),
    'back door inside': (DOOR_B_C, -3.50),
    'back stoop outside': (DOOR_B_C, -5.20),
    'foyer console': (-1.85, 2.35),
    'dining table': (2.24, 0.70),
    'living archway': (5.80, 2.25),
    'living fireplace': (9.75, 4.85),
    'living sideboard': (8.10, 1.95),
    'living bay window': (7.20, 7.60),
    'bedroom door': (5.10, 0.0),
    'bedroom center': (8.80, -1.60),
    'bedroom dresser': (8.35, -0.15),
    'kitchen sink': (1.97, -3.10),
    'kitchen cooker': (4.55, -2.50),
    'bathroom door': (-0.30, -0.05),
    'bathroom center': (-1.99, -0.45),
    'mudroom bench': (-1.80, -3.30),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_F_C, 2.85, F + 1.60),
    (DOOR_B_C, -3.50, F + 1.60),
    (2.24, 3.00, F + 1.60),
    (2.95, -0.35, F + 1.60),
    (2.95, -2.95, F + 1.60),
    (4.30, -2.50, F + 1.60),
    (8.60, 2.20, F + 1.60),
    (9.50, 4.85, F + 1.60),
    (7.80, 7.60, F + 1.60),
    (9.00, -1.60, F + 1.60),
    (7.80, -0.10, F + 1.60),
    (-1.99, -0.50, F + 1.60),
    (-1.80, -3.30, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.2, 14.5, 0.0), (2.2, 3.8, -0.7), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((4.0, 2.35, 19.5), (4.0, 2.38, -2.0), (1280, 800), 56, cut=B.position[2] + 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((6.45, 8.15, F + 1.55), (9.95, 4.35, F + 0.85), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.45, 3.05, F + 1.58), (4.85, -1.85, F + 0.95), (1280, 800), 84)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    bedroom = look((10.35, -3.65, F + 1.55), (6.50, -1.45, F + 0.95), (1280, 800), 80)
    bedroom.save(os.path.join(folder, 'bedroom.png'))
    bath = look((-1.40, -1.55, F + 1.55), (-2.10, 1.35, F + 0.90), (1280, 800), 82)
    bath.save(os.path.join(folder, 'bath.png'))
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
