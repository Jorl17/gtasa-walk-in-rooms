"""Dusty desert family farmhouse in Bone County (`des_farmhouse1_`, ~301, 1147).

A plain, lived-in 1992 San Andreas desert farm family home: a kitchen and dining side on the north
(old grey fridge, wood-and-sage-formica sink counter with taps, cream enamel cooker with rings and knobs,
wooden pantry hutch, worn oak dining table with four ladderback chairs, cast-iron wood stove with stovepipe)
and a worn living room on the south facing the covered wooden porch (faded floral sofa, weathered rocking chair,
woodgrain dial TV, mismatched blue-grey reading armchair, pine bookshelf, faded floral rug, dusty curtains).

Both real doors (south covered-porch door and north yard door) and all five real windows match the painted
openings on the outside of `des_farmhouse1_`. The west shuttered opening and east patched slats stay closed.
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
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('FarmBoneCounty', 'des_farmhouse1_', (301, 1147), 102820, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_farmhouse1_ (rotated ~90 deg from world):
# Main house outer walls: x = -11.648 (W) to -3.430 (E), y = -6.164 (S, porch) to +2.969 (N, yard)
# Porch/foundation deck top: -3.164 (col box top -3.167). Dirt ground (se_bit_12) is flat at -3.719.
# Soffit under hipped tin roof: -0.430.
F = -3.12           # 4.4 cm above porch deck (-3.164) and 59.9 cm above dirt ground (-3.719)
H = -0.46           # 2.66 m ceiling height under the -0.430 soffit
X0, X1 = -11.46, -3.62   # inner faces of west and east walls (7.84 m wide)
Y0, Y1 = -5.97, 2.78     # inner faces of south and north walls (8.75 m long)
PART_Y = -1.35           # partition stub walls between living room (S) and kitchen/dining (N)
ARCH_X0, ARCH_X1 = -8.45, -5.65  # 2.80 m wide cased opening between rooms
ARCH_H = H - 0.34        # 2.32 m tall header opening

# Exact painted doors and windows from des_farmhouse1_
# South porch door (des_adobedoor1): x = -7.445..-6.430, y = -6.008, z = -3.164..-0.969
DOOR_S_RAW = (-7.445, -6.430, -0.969)
DOOR_S_C = -6.938
DOOR_S = (DOOR_S_C - 0.475, DOOR_S_C + 0.475, F + 2.10)   # 0.95 x 2.10 door leaf bounds
DOOR_S_OPEN = (DOOR_S[0] + 0.03, DOOR_S[1] - 0.03, DOOR_S[2] - 0.03)  # 0.89 x 2.07 opening (3 cm overlap!)

# North yard door (des_adobedoor3): x = -9.555..-8.477, y = +2.820, z = -3.164..-0.969
DOOR_N_RAW = (-9.555, -8.477, -0.969)
DOOR_N_C = -9.016
DOOR_N = (DOOR_N_C - 0.475, DOOR_N_C + 0.475, F + 2.10)   # 0.95 x 2.10 door leaf bounds
DOOR_N_OPEN = (DOOR_N[0] + 0.03, DOOR_N[1] - 0.03, DOOR_N[2] - 0.03)  # 0.89 x 2.07 opening (3 cm overlap!)

# Real windows (exact building-local bounds)
WIN_WN = (0.773, 1.562, -2.555, -0.984)     # west wall north (des_whitewin1)
WIN_WS = (-4.992, -3.672, -2.555, -0.984)   # west wall south (des_ntwnwin2)
WIN_EN = (-0.461, 0.859, -2.555, -0.984)    # east wall north (des_ntwnwin2)
WIN_ES = (-4.812, -3.492, -2.555, -0.984)   # east wall south (des_ntwnwin2)
WIN_SP = (-5.195, -4.398, -2.516, -0.945)   # south porch window (des_whitewin1)

# ---------------------------------------------------------------------------------------------------- textures
p.texture('ab_rug', like=('newcrak', 'ab_rug'))
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Dusty warm plaster paint (aged cream/adobe desert tint)
rng = np.random.RandomState(42)
plaster = np.zeros((128, 128, 3), dtype=float)
plaster[:, :] = (224, 212, 190)
# subtle blotches and dust gradient toward the bottom
yy, xx = np.mgrid[0:128, 0:128]
plaster += (np.sin(xx / 17.0) * np.cos(yy / 21.0))[:, :, None] * 6
plaster += rng.normal(0, 4, (128, 128, 1))
PLASTER_T = p.texture('fb_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Weathered wide-plank pine floorboards (living room)
f_arr = np.zeros((128, 128, 3), dtype=float)
f_arr[:, :] = (138, 106, 76)
for y in range(0, 128, 16):
    shade = rng.uniform(-12, 10)
    f_arr[y:y + 16, :] += shade
    f_arr[y:y + 1, :] -= 38
    # subtle wood grain lines
    for g in range(3):
        gy = y + rng.randint(2, 14)
        f_arr[gy:gy + 1, :] -= rng.uniform(5, 14)
f_arr += rng.normal(0, 5, (128, 128, 1))
FLOOR_WOOD = p.texture('fb_floor_wd', Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8)), plain=True)

# Faded ochre-and-cream checked vintage kitchen linoleum
lino = Image.new('RGB', (128, 128), (212, 198, 168))
dl = ImageDraw.Draw(lino)
for r in range(2):
    for c in range(2):
        if (r + c) % 2 == 1:
            dl.rectangle((c * 64, r * 64, c * 64 + 63, r * 64 + 63), fill=(166, 152, 122))
for g in (0, 63, 64, 127):
    dl.line((0, g, 127, g), fill=(138, 128, 106))
    dl.line((g, 0, g, 127), fill=(138, 128, 106))
l_arr = np.asarray(lino, float) + rng.normal(0, 6, (128, 128, 1))
FLOOR_LINO = p.texture('fb_lino', Image.fromarray(np.clip(l_arr, 0, 255).astype(np.uint8)), plain=True)

# Aged dark pine trim / wainscoting / ceiling beams
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (128, 96, 66)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += rng.uniform(-10, 10)
    oak_arr[:, x:x + 1] -= 34
oak_arr += rng.normal(0, 4, (128, 128, 1))
WOOD_T = p.texture('fb_wood', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Aged faded cream kitchen cabinet / painted trim texture
paint_arr = np.clip(np.random.RandomState(44).normal(232, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT_T = p.texture('fb_paint', Image.fromarray(paint_arr), plain=True)

# Checked faded red-and-cream oilcloth tablecloth
cloth = Image.new('RGB', (128, 128), (228, 218, 198))
dc = ImageDraw.Draw(cloth)
for i in range(0, 128, 32):
    dc.rectangle((i, 0, i + 15, 127), fill=(178, 98, 86))
for j in range(0, 128, 32):
    dc.rectangle((0, j, 127, j + 15), fill=(178, 98, 86))
for i in range(0, 128, 32):
    for j in range(0, 128, 32):
        dc.rectangle((i, j, i + 15, j + 15), fill=(142, 68, 58))
CLOTH_T = p.texture('fb_cloth', Image.fromarray(np.clip(np.asarray(cloth, float) + rng.normal(0, 5, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Faded sage ceramic backsplash tile
tile = Image.new('RGB', (128, 128), (192, 196, 178))
dt = ImageDraw.Draw(tile)
for g in range(0, 128, 32):
    dt.line((0, g, 127, g), fill=(146, 146, 134), width=2)
    dt.line((g, 0, g, 127), fill=(146, 146, 134), width=2)
TILE_T = p.texture('fb_tile', Image.fromarray(np.clip(np.asarray(tile, float) + rng.normal(0, 5, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Woven dusty coir doormat
mat = Image.new('RGB', (64, 64), (108, 86, 60))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 6):
    dm.rectangle((0, i, 63, i + 2), fill=(76, 58, 38))
MAT_T = p.texture('fb_mat', mat, plain=True)

# Simple weathered burlap flour sack
sack = Image.new('RGB', (128, 128), (186, 166, 128))
ds = ImageDraw.Draw(sack)
ds.rectangle((14, 28, 114, 100), outline=(98, 68, 44), width=3)
ds.text((64, 52), 'FEED', font=font(22, 'arialbd'), fill=(84, 56, 38), anchor='mm')
ds.text((64, 78), '50 LB', font=font(16, 'arialbd'), fill=(116, 52, 42), anchor='mm')
SACK_T = p.texture('fb_sack', Image.fromarray(np.clip(np.asarray(sack, float) + rng.normal(0, 7, (128, 128, 1)), 0, 255).astype(np.uint8)))

# 1992 Bone County wall calendar (August 1992 started on Saturday)
cal = Image.new('RGB', (256, 256), (236, 228, 210))
dcal = ImageDraw.Draw(cal)
dcal.rectangle((0, 0, 255, 70), fill=(116, 72, 52))
dcal.text((128, 28), 'BONE COUNTY', font=font(22, 'georgiab'), fill=(238, 228, 206), anchor='mm')
dcal.text((128, 52), 'AUGUST 1992', font=font(16, 'arialbd'), fill=(232, 206, 142), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dcal.text((22 + i * 35, 90), ch, font=font(14, 'arialbd'), fill=(140, 56, 44) if i == 0 else (68, 56, 46), anchor='mm')
dcal.line((10, 103, 246, 103), fill=(166, 158, 144), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 120 + r * 22
        if day == 12:
            dcal.ellipse((x - 10, y - 8, x + 10, y + 8), outline=(140, 56, 44), width=2)
        dcal.text((x, y), str(day), font=font(13, 'arialbd'), fill=(48, 40, 34), anchor='mm')
        day += 1
dcal.rectangle((2, 2, 253, 253), outline=(92, 68, 46), width=4)
CAL_T = p.texture('fb_calendar', cal)

# Simple vintage round kitchen wall clock
clk = Image.new('RGB', (128, 128), (232, 224, 204))
dclk = ImageDraw.Draw(clk)
dclk.ellipse((4, 4, 123, 123), fill=(238, 232, 214), outline=(74, 52, 36), width=8)
for h in range(12):
    ang = math.radians(h * 30 - 90)
    dclk.line((64 + 42 * math.cos(ang), 64 + 42 * math.sin(ang), 64 + 50 * math.cos(ang), 64 + 50 * math.sin(ang)), fill=(42, 34, 28), width=3)
dclk.line((64, 64, 64 + 26, 64 - 16), fill=(36, 30, 26), width=4)   # ~2 o'clock
dclk.line((64, 64, 64 - 14, 64 - 36), fill=(36, 30, 26), width=3)   # ~11 o'clock
dclk.ellipse((59, 59, 69, 69), fill=(116, 56, 42))
CLK_T = p.texture('fb_clock', clk)

# Colours
TRIM_COL = (112, 82, 56)       # worn medium-dark pine trim
CREAM_CAB = (218, 206, 180)    # aged cream painted cabinets
SAGE_TOP = (118, 134, 114)     # muted 1970s sage formica countertop
IRON_COL = (46, 44, 42)        # cast-iron stove
HEARTH_COL = (92, 80, 70)      # dusty stone hearth pad
FRAME_WOOD = (122, 92, 64)     # window frames
DRAPE_SAGE = (158, 162, 140)   # faded dusty sage cotton drapes
DRAPE_TAN = (182, 158, 128)    # faded dusty oatmeal cotton drapes
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), wainscot=False, backsplash=()):
    """axis 0 = x constant, 1 = y constant. holes = [(u0, u1, z0, z1)]."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2]), *(v for b in backsplash for v in b[:2])})
    bands = ((F, F + 0.94, WOOD_T, 1.15, (214, 196, 170)), (F + 0.94, H, PLASTER_T, 1.6, (242, 232, 212))) if wainscot \
        else ((F, H, PLASTER_T, 1.6, (242, 232, 212)),)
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
    # Sage tile backsplash over kitchen counter
    for bu0, bu1, bz0, bz1 in backsplash:
        pt = lambda u, h: (at + 0.008 * facing, u, h) if axis == 0 else (u, at + 0.008 * facing, h)
        m.face([pt(bu0, bz0), pt(bu1, bz0), pt(bu1, bz1), pt(bu0, bz1)], normal, TILE_T, (255, 255, 255), 0.75)
    # Skirting board, optional dado rail, cornice strip
    trims = [(F, F + 0.11, TRIM_COL, 0.022), (H - 0.07, H, (206, 194, 174), 0.022)]
    if wainscot:
        trims.append((F + 0.92, F + 0.97, TRIM_COL, 0.026))
    for z0, z1, col, thick in trims:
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


# Floors: weathered pine planks in living room (south), worn checked linoleum in kitchen/dining (north)
flat(X0, Y0, X1, PART_Y, F, True, FLOOR_WOOD, 1.35)
flat(X0, PART_Y, X1, Y1, F, True, FLOOR_LINO, 1.15)
# Threshold strip across doorway between rooms
m.box((ARCH_X0, PART_Y - 0.06, F), (ARCH_X1, PART_Y + 0.06, F + 0.012), WOOD_T, (176, 146, 112))
# Doorway thresholds extended out to the outer wall plane so zero slit shows
flat(DOOR_S_RAW[0], -6.18, DOOR_S_RAW[1], Y0, F, True, FLOOR_WOOD, 1.15)
flat(DOOR_N_RAW[0], Y1, DOOR_N_RAW[1], 2.98, F, True, FLOOR_LINO, 1.15)
# Ceiling: rustic warm whitewashed plaster with exposed dark weathered timber beams running E-W
flat(X0, Y0, X1, Y1, H, False, PLASTER_T, 1.8, light=1.08, colour=(236, 228, 210))
for by in (-4.85, -3.15, -1.35, 0.35, 1.95):
    m.box((X0, by - 0.075, H - 0.13), (X1, by + 0.075, H), WOOD_T, (132, 98, 68))

# Solid floor slab under whole interior (reaches outer wall planes)
m.solid((X0 - 0.20, Y0 - 0.20, F - 0.12), (X1 + 0.20, Y1 + 0.20, F))

# Exterior wall openings (doors use 3 cm narrower/shorter opening so door leaf overlaps frame!)
west_holes = [WIN_WS, WIN_WN]
east_holes = [WIN_ES, WIN_EN]
south_holes = [(DOOR_S_OPEN[0], DOOR_S_OPEN[1], F, DOOR_S_OPEN[2]), WIN_SP]
north_holes = [(DOOR_N_OPEN[0], DOOR_N_OPEN[1], F, DOOR_N_OPEN[2])]

wall(0, X0, Y0, PART_Y, 1, [WIN_WS], wainscot=True)
wall(0, X0, PART_Y, Y1, 1, [WIN_WN], wainscot=False)
wall(0, X1, Y0, PART_Y, -1, [WIN_ES], wainscot=True)
wall(0, X1, PART_Y, Y1, -1, [WIN_EN], wainscot=False)
wall(1, Y0, X0, X1, 1, south_holes, wainscot=True)
wall(1, Y1, X0, X1, -1, north_holes, wainscot=False, backsplash=((-7.80, -4.90, F + 0.88, F + 1.56),))

solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)

# Interior partition stub walls at y = PART_Y (-1.35) with 2.80 m cased archway (x = -8.45..-5.65)
PT0, PT1 = PART_Y - 0.08, PART_Y + 0.08
for sx0, sx1 in ((X0, ARCH_X0), (ARCH_X1, X1)):
    # South face (living room, wainscot)
    wall(1, PT0, sx0, sx1, -1, wainscot=True)
    # North face (kitchen, plain plaster)
    wall(1, PT1, sx0, sx1, 1, wainscot=False)
    # Solid core
    m.solid((sx0, PT0, F), (sx1, PT1, H))
# Header above archway
m.box((ARCH_X0, PT0, ARCH_H), (ARCH_X1, PT1, H), PLASTER_T, (242, 232, 212), solid=True)
# Wood casing jambs & lintel around the archway
for jx in (ARCH_X0, ARCH_X1):
    m.box((jx - 0.04, PT0 - 0.02, F), (jx + 0.04, PT1 + 0.02, ARCH_H + 0.04), WOOD_T, (176, 146, 112))
m.box((ARCH_X0 - 0.04, PT0 - 0.02, ARCH_H - 0.04), (ARCH_X1 + 0.04, PT1 + 0.02, ARCH_H + 0.05), WOOD_T, (176, 146, 112))

# Small interior lip under the raised floor edge at both outer doors (4.4 cm step from porch deck)
m.box((DOOR_S_RAW[0], -6.18, -3.164), (DOOR_S_RAW[1], Y0, F), WOOD_T, (150, 122, 92), solid=True)
m.box((DOOR_N_RAW[0], Y1, -3.164), (DOOR_N_RAW[1], 2.98, F), WOOD_T, (150, 122, 92), solid=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, drapes & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, facing, drape_col):
    def box(u0, u1, w0, w1, deep=0.03, at=pane_at, colour=FRAME_WOOD):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, colour)

    mid_z = (z0 + z1) / 2
    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a1, mid_z - 0.02, mid_z + 0.02)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    # Thin sash mullion down the center
    box((a0 + a1) / 2 - 0.014, (a0 + a1) / 2 + 0.014, z0, z1, deep=0.018)

    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    glass.mesh.face(q, normal, 'a51_glass', (214, 222, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Interior weathered wooden windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + 0.055 * facing))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, WOOD_T, (186, 158, 126))

    # Interior wood curtain rod + open faded cotton drapes hanging neatly outside the glass edges
    rod_at = inner + 0.075 * facing
    low, high = [0, 0, z1 + 0.06], [0, 0, z1 + 0.09]
    low[axis], high[axis] = rod_at - 0.015, rod_at + 0.015
    low[1 - axis], high[1 - axis] = a0 - 0.24, a1 + 0.24
    frames.mesh.box(low, high, PAINT_T, (86, 62, 44))
    dw = 0.21 if (a1 - a0) > 1.0 else 0.16
    for da0, da1 in ((a0 - dw + 0.03, a0 + 0.03), (a1 - 0.03, a1 + dw - 0.03)):
        low, high = [0, 0, z0 - 0.12], [0, 0, z1 + 0.07]
        low[axis], high[axis] = sorted((rod_at - 0.03, rod_at + 0.03))
        low[1 - axis], high[1 - axis] = da0, da1
        frames.mesh.box(low, high, PLASTER_T, drape_col)


build_window(0, *WIN_WS, -11.55, X0, 1, DRAPE_TAN)
build_window(0, *WIN_WN, -11.55, X0, 1, DRAPE_SAGE)
build_window(0, *WIN_ES, -3.52, X1, -1, DRAPE_TAN)
build_window(0, *WIN_EN, -3.52, X1, -1, DRAPE_SAGE)
build_window(1, *WIN_SP, -6.07, Y0, 1, DRAPE_TAN)

# Painted jamb panels fitting the exact gap between raw painted doors and our 0.89 x 2.07 clear openings
# South porch door jambs (white-grey to match des_greyslats outside!)
frames.mesh.box((DOOR_S_RAW[0] - 0.01, -6.17, F - 0.04), (DOOR_S_OPEN[0], Y0 - 0.01, DOOR_S_RAW[2] + 0.01), PAINT_T, (186, 182, 174), solid=True)
frames.mesh.box((DOOR_S_OPEN[1], -6.17, F - 0.04), (DOOR_S_RAW[1] + 0.01, Y0 - 0.01, DOOR_S_RAW[2] + 0.01), PAINT_T, (186, 182, 174), solid=True)
frames.mesh.box((DOOR_S_OPEN[0], -6.17, DOOR_S_OPEN[2]), (DOOR_S_OPEN[1], Y0 - 0.01, DOOR_S_RAW[2] + 0.01), PAINT_T, (186, 182, 174), solid=True)

# North yard door jambs (weathered brown wood to match des_woodslats1 outside!)
frames.mesh.box((DOOR_N_RAW[0] - 0.01, Y1 + 0.01, F - 0.04), (DOOR_N_OPEN[0], 2.975, DOOR_N_RAW[2] + 0.01), WOOD_T, (162, 134, 102), solid=True)
frames.mesh.box((DOOR_N_OPEN[1], Y1 + 0.01, F - 0.04), (DOOR_N_RAW[1] + 0.01, 2.975, DOOR_N_RAW[2] + 0.01), WOOD_T, (162, 134, 102), solid=True)
frames.mesh.box((DOOR_N_OPEN[0], Y1 + 0.01, DOOR_N_OPEN[2]), (DOOR_N_OPEN[1], 2.975, DOOR_N_RAW[2] + 0.01), WOOD_T, (162, 134, 102), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (0.95 x 2.10 m leaf overlapping 0.89 x 2.07 clear opening by 3 cm!)
south_door = p.door('worn', (DOOR_S[0], -6.06, F), 0)
north_door = p.door('dark', (DOOR_N[0], 2.88, F), 0)

# Sturdy weathered wooden back stoop landing + 2 steps outside the north door (so the swinging door opens over a flat landing!)
stoop = sets.Set(p, 'north stoop', (DOOR_N_C, 2.97, -3.72), 270, 8)
spm = stoop.mesh
# Flat landing deck (1.36 m wide x 0.96 m deep, top flush with threshold at -3.165 -> height 0.555)
spm.box((-0.68, 0.0, 0.0), (0.68, 0.96, 0.555), WOOD_T, (132, 108, 82), solid=True)
# Two broad matching steps descending north to dirt ground
spm.box((-0.68, 0.96, 0.0), (0.68, 1.24, 0.37), WOOD_T, (124, 100, 76), solid=True)
spm.box((-0.68, 1.24, 0.0), (0.68, 1.52, 0.185), WOOD_T, (118, 94, 70), solid=True)
stoop_t = p.make([spm.part()], (DOOR_N_C, 2.97, -3.72), spm.collision,
                 rows=p.world(np.eye(3)) - p.world((0, 0, 0)))
stoop_t.outside = True

# The closed lean-to pantry/shed attached to the south-west corner is not part of the walk-in room.
p.explain('des_whitewin1 is still painted glass',
          'small window on the west exterior wall of the closed dark-wood lean-to shed outside the room')

# ---------------------------------------------------------------------------------------------------- cut des_farmhouse1_
# Cut the main farmhouse volume and every door/window opening cleanly (leaving porch, shed, barn, water tower untouched!)
ROOM = ((X0 - 0.02, Y0 - 0.02, -3.165), (X1 + 0.02, Y1 + 0.02, H + 0.01))
vis_holes = [
    ((DOOR_S_RAW[0], -6.18, -3.166), (DOOR_S_RAW[1], Y0 + 0.02, DOOR_S_RAW[2])),
    ((DOOR_N_RAW[0], Y1 - 0.02, -3.166), (DOOR_N_RAW[1], 2.99, DOOR_N_RAW[2])),
    ((-11.68, WIN_WS[0], WIN_WS[2]), (X0 + 0.02, WIN_WS[1], WIN_WS[3])),
    ((-11.68, WIN_WN[0], WIN_WN[2]), (X0 + 0.02, WIN_WN[1], WIN_WN[3])),
    ((X1 - 0.02, WIN_ES[0], WIN_ES[2]), (-3.40, WIN_ES[1], WIN_ES[3])),
    ((X1 - 0.02, WIN_EN[0], WIN_EN[2]), (-3.40, WIN_EN[1], WIN_EN[3])),
    ((WIN_SP[0], -6.18, WIN_SP[2]), (WIN_SP[1], Y0 + 0.02, WIN_SP[3])),
]
col_holes = [
    ((DOOR_S_RAW[0], -6.22, -3.166), (DOOR_S_RAW[1], Y0 + 0.02, DOOR_S_RAW[2] + 0.01)),
    ((DOOR_N_RAW[0], Y1 - 0.02, -3.166), (DOOR_N_RAW[1], 3.04, DOOR_N_RAW[2] + 0.01)),
    ((-11.72, WIN_WS[0], WIN_WS[2]), (X0 + 0.02, WIN_WS[1], WIN_WS[3])),
    ((-11.72, WIN_WN[0], WIN_WN[2]), (X0 + 0.02, WIN_WN[1], WIN_WN[3])),
    ((X1 - 0.02, WIN_ES[0], WIN_ES[2]), (-3.36, WIN_ES[1], WIN_ES[3])),
    ((X1 - 0.02, WIN_EN[0], WIN_EN[2]), (-3.36, WIN_EN[1], WIN_EN[3])),
    ((WIN_SP[0], -6.22, WIN_SP[2]), (WIN_SP[1], Y0 + 0.02, WIN_SP[3])),
]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Add exterior reveal frames using building's own textures so walls have real thickness
parts.append(cut.frame((DOOR_S_RAW[0], -6.164, -3.165), (DOOR_S_RAW[1], Y0, DOOR_S_RAW[2]), 1, 'des_greyslats', uv=0.5))
parts.append(cut.frame((DOOR_N_RAW[0], Y1, -3.165), (DOOR_N_RAW[1], 2.969, DOOR_N_RAW[2]), 1, 'des_woodslats1', uv=0.5))
parts.append(cut.frame((-11.648, WIN_WS[0], WIN_WS[2]), (X0, WIN_WS[1], WIN_WS[3]), 0, 'des_woodslats1', uv=0.5))
parts.append(cut.frame((-11.648, WIN_WN[0], WIN_WN[2]), (X0, WIN_WN[1], WIN_WN[3]), 0, 'des_woodslats1', uv=0.5))
parts.append(cut.frame((X1, WIN_ES[0], WIN_ES[2]), (-3.430, WIN_ES[1], WIN_ES[3]), 0, 'des_woodslats1', uv=0.5))
parts.append(cut.frame((X1, WIN_EN[0], WIN_EN[2]), (-3.430, WIN_EN[1], WIN_EN[3]), 0, 'des_woodslats1', uv=0.5))
parts.append(cut.frame((WIN_SP[0], -6.164, WIN_SP[2]), (WIN_SP[1], Y0, WIN_SP[3]), 1, 'des_greyslats', uv=0.5))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True):
    """Place a game model cleanly using sets.Set (already centers footprint and drops bottom to z!).
    Remember sets.Set convention: facing = where model's local -y points (270=south, 90=north, 0=east, 180=west)."""
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, drop_first=False)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def plate_and_mug(mesh, cx, cy, z, plate_col=(238, 234, 224), food=None):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.014), 0.125, PAINT_T, plate_col, sides=12)
    mesh.rod((cx, cy, z + 0.014), (cx, cy, z + 0.020), 0.085, PAINT_T, tuple(max(0, c - 14) for c in plate_col), sides=10)
    if food:
        mesh.rod((cx, cy, z + 0.020), (cx, cy, z + 0.036), 0.055, PAINT_T, food, sides=8)


# ==================================================================================================== A. KITCHEN & DINING (NORTH)
# 1. Beat-up grey fridge (2147, front -y -> facing 270 faces south into kitchen!) at NE corner
prop(2147, -4.35, 2.34, 270, z=F)

# 2. Custom weathered pine & dusty-sage formica sink counter along north wall (x = -7.02..-4.92, y = 2.12..2.77)
kit = sets.Set(p, 'kitchen counter', (-5.97, Y1, F), 270, 10)
km = kit.mesh
# With facing=270: local +x is NORTH? Wait: check Sets facing convention!
# Facing 270 points local -y toward -y (south)! Wait: let's verify:
# sets.py transforms local (x, y, z) by rotating (0, -1) to facing -> at facing 270, (0, -1) -> (0, -1), (1, 0) -> (1, 0)!
# So local x = world-local x - (-5.97), local y = world-local y - Y1 (negative into room!).
km.box((-1.05, -0.66, 0.0), (1.05, -0.02, 0.88), WOOD_T, (186, 152, 114))
km.box((-1.06, -0.68, 0.0), (1.06, -0.64, 0.10), PAINT_T, (94, 72, 52))
for dx in (-0.68, 0.0, 0.68):
    km.box((dx - 0.30, -0.675, 0.15), (dx + 0.30, -0.655, 0.78), WOOD_T, (204, 170, 130))
    km.box((dx + 0.18, -0.69, 0.44), (dx + 0.21, -0.67, 0.56), STEEL, (186, 168, 112))
km.box((-1.08, -0.70, 0.88), (1.08, -0.02, 0.92), PAINT_T, SAGE_TOP)
# Recessed stainless sink basin + drain + sponge + dish towel
km.box((-0.34, -0.54, 0.92), (0.34, -0.14, 0.932), STEEL, (96, 102, 108))
km.rod((0.0, -0.34, 0.932), (0.0, -0.34, 0.938), 0.04, STEEL, (42, 44, 48), sides=8)
km.box((0.40, -0.44, 0.92), (0.50, -0.34, 0.96), PAINT_T, (224, 192, 82))
# Cutting board & ceramic canisters on left side of counter
km.box((-0.94, -0.56, 0.92), (-0.50, -0.22, 0.945), WOOD_T, (216, 184, 138))
km.rod((-0.82, -0.14, 0.92), (-0.82, -0.14, 1.11), 0.068, PAINT_T, (226, 218, 200), sides=10)
km.rod((-0.62, -0.14, 0.92), (-0.62, -0.14, 1.07), 0.06, PAINT_T, (172, 92, 72), sides=10)
# Small vintage portable AM radio on right end of counter (facing south toward room!)
km.box((0.64, -0.38, 0.92), (0.94, -0.20, 1.08), PAINT_T, (124, 78, 52))
km.box((0.66, -0.39, 0.94), (0.82, -0.38, 1.05), PAINT_T, (58, 52, 46))   # speaker grille
km.box((0.84, -0.39, 1.00), (0.92, -0.38, 1.05), PAINT_T, (214, 206, 182)) # dial
km.rod((0.90, -0.28, 1.08), (0.98, -0.28, 1.38), 0.006, STEEL, (196, 200, 204), sides=6)  # aerial
# Upper cream-painted wooden cabinets above the counter (left & right of the sink area)
km.box((-1.05, -0.34, 1.54), (-0.36, -0.02, 2.24), PAINT_T, CREAM_CAB)
km.box((0.36, -0.34, 1.54), (1.05, -0.02, 2.24), PAINT_T, CREAM_CAB)
for cx in (-0.70, 0.70):
    km.box((cx - 0.30, -0.355, 1.59), (cx - 0.02, -0.335, 2.18), PAINT_T, (230, 218, 194))
    km.box((cx + 0.02, -0.355, 1.59), (cx + 0.30, -0.335, 2.18), PAINT_T, (230, 218, 194))
    km.box((cx - 0.06, -0.37, 1.68), (cx - 0.03, -0.35, 1.78), STEEL, (186, 168, 112))
    km.box((cx + 0.03, -0.37, 1.68), (cx + 0.06, -0.35, 1.78), STEEL, (186, 168, 112))
# Small shelf across sink between cabinets with plates & jar
km.box((-0.36, -0.24, 1.74), (0.36, -0.02, 1.77), WOOD_T, (188, 156, 120))
for i in range(3):
    km.rod((-0.14, -0.14, 1.77 + i * 0.02), (-0.14, -0.14, 1.79 + i * 0.02), 0.11, PAINT_T, (236, 232, 222), sides=10)
km.rod((0.16, -0.14, 1.77), (0.16, -0.14, 1.92), 0.065, PAINT_T, (148, 162, 138), sides=10)
# Small dish towel hanging from front pull
km.box((-0.18, -0.71, 0.42), (0.04, -0.68, 0.78), PLASTER_T, (194, 146, 132))
km.solid((-1.08, -0.70, 0), (1.08, 0, 0.92))
kit.occupies((-1.08, -0.70, 0), (1.08, 0, 2.25))
km.make()
# Real chrome tap on the sink rim!
sets.tap(p, (-5.97, Y1 - 0.12, F + 0.92), 270, seed=11)

# 3. Cream aged enamel cooker with rings, knobs & oven door (x = -7.42, y = Y1, facing 270 -> south!)
# Note: clear of north door swing (-9.49..-8.54, y=1.93..2.88)! Distance from -8.54 to -7.75 = 0.79 m!
sets.cooker(p, (-7.42, Y1, F), 270, (222, 212, 188), splash=True, width=0.66)
# Cast-iron skillet & kettle sitting on cooker rings
stove_top = sets.Set(p, 'cooker pots', (-7.42, Y1, F), 270, 12)
stm = stove_top.mesh
stm.rod((-0.15, -0.24, 0.92), (-0.15, -0.24, 0.96), 0.12, STEEL, IRON_COL, sides=10)
stm.box((-0.18, -0.52, 0.94), (-0.12, -0.35, 0.96), STEEL, IRON_COL)
stm.rod((0.15, -0.44, 0.92), (0.15, -0.44, 1.07), 0.095, STEEL, (148, 66, 52), sides=10, end_radius=0.075)
stm.rod((0.15, -0.44, 1.07), (0.15, -0.44, 1.11), 0.025, STEEL, IRON_COL, sides=8)
stm.make()

# 4. Rustic wooden pantry cupboard / hutch along NW wall (x = -10.55, y = Y1, facing 270 -> south)
pantry = sets.Set(p, 'pantry hutch', (-10.55, Y1, F), 270, 13)
pam = pantry.mesh
pam.box((-0.62, -0.44, 0.0), (0.62, -0.02, 0.86), WOOD_T, (172, 136, 98))
pam.box((-0.64, -0.46, 0.86), (0.64, -0.02, 0.90), WOOD_T, (196, 162, 122))
pam.box((-0.58, -0.30, 0.90), (0.58, -0.02, 1.98), WOOD_T, (162, 128, 92))
# Open recessed shelves inside upper hutch
for sz in (1.22, 1.56, 1.88):
    pam.box((-0.54, -0.31, sz), (0.54, -0.04, sz + 0.03), WOOD_T, (196, 162, 122))
# Canned goods & preserve jars on shelves
for jx, col, h in ((-0.40, (168, 72, 58), 0.14), (-0.22, (124, 146, 114), 0.16), (0.0, (198, 152, 74), 0.15),
                   (0.20, (218, 210, 192), 0.17), (0.38, (148, 86, 62), 0.13)):
    pam.rod((jx, -0.18, 1.25), (jx, -0.18, 1.25 + h), 0.052, PAINT_T, col, sides=8)
for jx, col, h in ((-0.36, (218, 212, 196), 0.18), (-0.10, (152, 118, 78), 0.16), (0.18, (112, 134, 142), 0.19), (0.38, (186, 98, 74), 0.14)):
    pam.rod((jx, -0.18, 1.59), (jx, -0.18, 1.59 + h), 0.058, PAINT_T, col, sides=8)
pam.solid((-0.64, -0.46, 0), (0.64, 0, 1.98))
pantry.occupies((-0.64, -0.46, 0), (0.64, 0, 2.00))
pam.make()
# Burlap feed sack tucked neatly beside pantry
sacks = sets.Set(p, 'feed sacks', (-11.12, 1.98, F), 270, 14)
sacks.mesh.box((-0.24, -0.22, 0.0), (0.24, 0.22, 0.36), SACK_T, (255, 255, 255), fit=True)
sacks.mesh.solid((-0.24, -0.22, 0.0), (0.24, 0.22, 0.36))
sacks.occupies((-0.24, -0.22, 0.0), (0.24, 0.22, 0.40))
sacks.mesh.make()

# 5. Farmhouse dining table & 4 worn ladderback chairs (east-north corner, sunny East-North window!)
# Table centered at (-5.35, 0.22), long axis N-S (0.86 wide in x, 1.48 long in y -> x = -5.78..-4.92, y = -0.52..+0.96)
# Clearance to East wall (-3.62) = 1.30 m; to kitchen counter (y=2.08) = 1.12 m; to archway walkway = >1.1 m!
TX, TY = -5.35, 0.22
tbl = sets.Set(p, 'dining table', (TX, TY, F), 270, 15)
tm = tbl.mesh
tm.box((-0.43, -0.74, 0.71), (0.43, 0.74, 0.755), WOOD_T, (194, 158, 118))
tm.box((-0.37, -0.68, 0.64), (0.37, 0.68, 0.71), WOOD_T, (152, 118, 84))
for lx in (-0.36, 0.30):
    for ly in (-0.66, 0.60):
        tm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.66), WOOD_T, (148, 114, 80))
# Faded checked oilcloth runner across the middle
tm.box((-0.44, -0.26, 0.755), (0.44, 0.26, 0.761), CLOTH_T, (255, 255, 255), fit=True)
tm.box((-0.445, -0.26, 0.62), (-0.435, 0.26, 0.76), CLOTH_T, (255, 255, 255), fit=True)
tm.box((0.435, -0.26, 0.62), (0.445, 0.26, 0.76), CLOTH_T, (255, 255, 255), fit=True)
# Enamel plates, sugar bowl, ketchup bottle, salt & pepper + ceramic mugs
plate_and_mug(tm, -0.20, 0.42, 0.755, food=(168, 128, 72))
plate_and_mug(tm, 0.18, -0.44, 0.755)
tm.rod((0.02, 0.04, 0.761), (0.02, 0.04, 0.85), 0.055, PAINT_T, (232, 226, 214), sides=10)   # sugar bowl
tm.rod((-0.09, -0.06, 0.761), (-0.09, -0.06, 0.90), 0.032, PAINT_T, (162, 52, 44), sides=8)   # ketchup
tm.rod((0.10, -0.08, 0.761), (0.10, -0.08, 0.83), 0.022, PAINT_T, (228, 222, 206), sides=8)   # salt
tm.rod((0.15, -0.04, 0.761), (0.15, -0.04, 0.83), 0.022, PAINT_T, (186, 178, 166), sides=8)   # pepper
tm.solid((-0.43, -0.74, 0), (0.43, 0.74, 0.76))
tbl.occupies((-0.43, -0.74, 0), (0.43, 0.74, 0.92))
tm.make()
sets.cup(p, (TX - 0.03, TY + 0.47, F + 0.755), 210, (232, 228, 216), mug=True, seed=15)
sets.cup(p, (TX + 0.35, TY - 0.39, F + 0.755), 35, (142, 162, 148), mug=True, seed=16)

# 4 worn wooden chairs (1720 rest_chair, true 1.0 m scale, FRONT IS -y!)
# West chairs at x = TX - 0.72 (-6.07), facing EAST (+x -> facing = 0!)
# East chairs at x = TX + 0.72 (-4.63), facing WEST (-x -> facing = 180!)
prop(1720, TX - 0.72, TY + 0.36, 0, z=F)
prop(1720, TX - 0.72, TY - 0.36, 0, z=F)
prop(1720, TX + 0.72, TY + 0.36, 180, z=F)
prop(1720, TX + 0.72, TY - 0.36, 180, z=F)

# 6. Cast-iron wood-burning stove on stone hearth pad along west partition wall (x = -10.05, y = PART_Y + 0.08)
# Connects with black iron stovepipe rising straight up through the ceiling!
st = sets.Set(p, 'wood stove', (-10.05, PART_Y + 0.08, F), 270, 16)
sm = st.mesh
# Here facing=270 -> local +y is +y (north, into kitchen), local +x is +x (east)!
sm.box((-0.56, 0.0, 0.0), (0.56, 0.86, 0.05), PAINT_T, HEARTH_COL)      # stone hearth pad
# Legs + cast-iron firebox body + oven door with small glowing crack + latch
for lx in (-0.28, 0.22):
    for ly in (0.16, 0.58):
        sm.box((lx, ly, 0.05), (lx + 0.06, ly + 0.06, 0.22), STEEL, IRON_COL)
sm.box((-0.32, 0.14, 0.22), (0.32, 0.68, 0.78), STEEL, IRON_COL)
sm.box((-0.34, 0.12, 0.78), (0.34, 0.70, 0.82), STEEL, (56, 54, 52))
# Door front facing north (+y)
sm.box((-0.22, 0.68, 0.34), (0.22, 0.71, 0.68), STEEL, (64, 60, 58))
sm.box((-0.14, 0.71, 0.48), (0.14, 0.718, 0.52), PAINT_T, (214, 96, 32), light=1.35)  # faint ember vent
sm.box((0.18, 0.71, 0.46), (0.21, 0.74, 0.54), STEEL, (168, 148, 108))
# Black iron stovepipe rising up to the ceiling
sm.rod((0.0, 0.30, 0.82), (0.0, 0.30, H - F), 0.085, STEEL, (38, 36, 34), sides=10)
sm.rod((0.0, 0.30, H - F - 0.04), (0.0, 0.30, H - F), 0.16, STEEL, (62, 58, 56), sides=12)  # ceiling collar
# Stack of split firewood logs beside the stove
for i, (lx, lz) in enumerate(((0.46, 0.12), (0.60, 0.12), (0.53, 0.23), (0.67, 0.23))):
    sm.rod((lx, 0.18, lz), (lx, 0.64, lz), 0.06, WOOD_T, (132 - i * 6, 94 - i * 4, 60), sides=7)
sm.solid((-0.56, 0.0, 0), (0.74, 0.86, 1.05))
sm.solid((-0.12, 0.18, 0.82), (0.12, 0.42, H - F))
st.occupies((-0.56, 0.0, 0), (0.74, 0.86, 1.80))
sm.make()

# Small kitchen broom leaning near north door west jamb
broom = sets.Set(p, 'broom', (-11.30, 1.98, F), 270, 17)
bm = broom.mesh
bm.box((-0.09, -0.05, 0.0), (0.09, 0.05, 0.26), PLASTER_T, (186, 154, 96))
bm.rod((0.0, 0.0, 0.26), (-0.06, 0.08, 1.38), 0.016, WOOD_T, (182, 146, 102), sides=6)
bm.make()

# ==================================================================================================== B. LIVING ROOM (SOUTH)
# Worn faded maroon floral rug (ab_rug) centered between sofa and TV
rug = sets.Set(p, 'living rug', (-9.65, -3.72, F), 270, 20)
rug.mesh.face([(-1.25, -1.45, 0.006), (1.25, -1.45, 0.006), (1.25, 1.45, 0.006), (-1.25, 1.45, 0.006)],
              (0, 0, 1), 'ab_rug', (224, 214, 204), fit=True)
rug.mesh.make()

# 1. Faded floral sofa (1763 low_couch_1, front is -y -> facing 90 points NORTH +y toward TV!)
# Against south-west solid wall at (-9.60, -5.52), width 2.19 m -> x = -10.70..-8.50 (1.09 m clear of south door hinge!)
prop(1763, -9.60, -5.52, 90, z=F)

# 2. Woodgrain dial CRT TV (1748 low_tv_3, front -y) on low wood TV table (2313 cj_tv_table1, 2.32 x 0.95 x 0.50 m)
# Against west partition stub wall at (-9.95, -1.94) facing SOUTH (-y -> facing 270!)
prop(2313, -9.95, -1.94, 270, z=F)
prop(1748, -9.95, -1.94, 270, z=F + 0.50, collide=False)

# 3. Low worn square wooden coffee table (1816 coffee_low_3) centered between sofa and TV
prop(1816, -9.60, -3.72, 270, z=F)
# Small clutter on coffee table: magazines & terracotta ceramic mug
ct = sets.Set(p, 'coffee items', (-9.60, -3.72, F + 0.505), 270, 21)
ct.mesh.box((-0.24, -0.14, 0.0), (0.04, 0.08, 0.018), PAINT_T, (186, 174, 148))
ct.mesh.box((-0.18, -0.10, 0.018), (0.08, 0.12, 0.032), PAINT_T, (134, 148, 128))
ct.mesh.make()
sets.cup(p, (-9.42, -3.66, F + 0.505), 240, (192, 108, 82), mug=True, seed=21)

# 4. Weathered wooden rocking chair (2096 cj_rockingchair, front is -y -> facing 330 points ESE toward coffee table/TV!)
prop(2096, -10.85, -3.15, 330, z=F)

# 5. Tall pine bookshelf (1742 med_bookshelf, front -y) against east partition stub wall (-4.64, -1.64), facing SOUTH (-y -> facing 270!)
prop(1742, -4.64, -1.64, 270, z=F)

# 6. Mismatched faded blue-grey reading armchair (1769 low_single_3, front is -y -> facing 150 points WNW toward TV/room!)
prop(1769, -5.25, -4.25, 150, z=F)

# 7. Rustic pine sideboard / chest along east wall between the two windows (x = X1, y = -2.60, facing WEST)
sb = sets.Set(p, 'sideboard', (X1, -2.60, F), 270, 22)
sbm = sb.mesh
# facing=270 -> local x is east-west, local y is north-south; west face is local x = -0.46!
sbm.box((-0.44, -0.68, 0.0), (-0.02, 0.68, 0.80), WOOD_T, (166, 130, 92))
sbm.box((-0.47, -0.71, 0.80), (-0.02, 0.71, 0.84), WOOD_T, (194, 158, 118))
for dy in (-0.34, 0.34):
    sbm.box((-0.46, dy - 0.28, 0.56), (-0.44, dy + 0.28, 0.74), WOOD_T, (188, 152, 112))
    sbm.box((-0.46, dy - 0.28, 0.14), (-0.44, dy + 0.28, 0.50), WOOD_T, (188, 152, 112))
    sbm.box((-0.475, dy - 0.06, 0.64), (-0.46, dy + 0.06, 0.67), STEEL, (182, 162, 108))
    sbm.box((-0.475, dy + 0.18, 0.32), (-0.46, dy + 0.21, 0.42), STEEL, (182, 162, 108))
# Ceramic pitcher & brass kerosene lantern on top
sbm.rod((-0.24, 0.28, 0.84), (-0.24, 0.28, 1.06), 0.08, PAINT_T, (218, 210, 194), sides=10, end_radius=0.055)
sbm.rod((-0.22, -0.26, 0.84), (-0.22, -0.26, 0.90), 0.075, STEEL, (176, 146, 86), sides=10)
sbm.rod((-0.22, -0.26, 0.90), (-0.22, -0.26, 1.06), 0.048, PAINT_T, (236, 224, 186), sides=8)
sbm.rod((-0.22, -0.26, 1.06), (-0.22, -0.26, 1.11), 0.062, STEEL, (176, 146, 86), sides=10)
sbm.solid((-0.47, -0.71, 0), (0.0, 0.71, 0.84))
sb.occupies((-0.47, -0.71, 0), (0.0, 0.71, 1.12))
sbm.make()

# Small potted desert plant in the sunny SE corner (clear of armchair!)
prop(2253, -3.92, -5.62, 40, z=F)

# Floor lamp beside the sofa in the SW corner (clear of sofa arm & window drape!)
sets.standard_lamp(p, (-11.12, -5.50, F), 270, style='shade', colour=(236, 218, 178))

# Wooden coat-and-hat pegs on south wall just west of porch door
pegs = sets.Set(p, 'coat pegs', (-8.05, Y0 + 0.02, F), 270, 23)
pgm = pegs.mesh
pgm.box((-0.34, 0.0, 1.56), (0.34, 0.035, 1.68), WOOD_T, (132, 98, 66))
for px in (-0.24, 0.0, 0.24):
    pgm.rod((px, 0.035, 1.62), (px, 0.11, 1.65), 0.015, WOOD_T, (168, 132, 96), sides=6)
# Hanging dusty flannel jacket & straw hat
pgm.box((-0.32, 0.05, 0.96), (-0.14, 0.14, 1.60), PLASTER_T, (134, 78, 62))
pgm.rod((0.24, 0.12, 1.54), (0.24, 0.12, 1.57), 0.16, PLASTER_T, (206, 182, 132), sides=10)
pgm.rod((0.24, 0.12, 1.57), (0.24, 0.12, 1.65), 0.09, PLASTER_T, (194, 168, 118), sides=10)
pgm.make()

# Woven coir doormats inside both exterior doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 24)
mats.mesh.face([(DOOR_S_C - 0.50, Y0 + 0.05, F + 0.006), (DOOR_S_C + 0.50, Y0 + 0.05, F + 0.006),
                (DOOR_S_C + 0.50, Y0 + 0.72, F + 0.006), (DOOR_S_C - 0.50, Y0 + 0.72, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_N_C - 0.50, Y1 - 0.72, F + 0.006), (DOOR_N_C + 0.50, Y1 - 0.72, F + 0.006),
                (DOOR_N_C + 0.50, Y1 - 0.05, F + 0.006), (DOOR_N_C - 0.50, Y1 - 0.05, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Ceiling lamps: plain warm enamel shade pendants in kitchen & living room
sets.ceiling_lamps(p, (-7.45, 0.75, F), 270, H - F, rows=1, columns=2, spacing=(3.2, 2.0), style='shade', colour=(255, 238, 202))
sets.ceiling_lamps(p, (-7.60, -3.75, F), 270, H - F, rows=1, columns=2, spacing=(3.6, 2.0), style='shade', colour=(255, 234, 194))

# Framed pictures, 1992 wall calendar, and vintage wall clock
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'wall ' + name, (x, y, F), facing, 25)
    s.mesh.face([(-width / 2, -0.02, z - F - height / 2), (width / 2, -0.02, z - F - height / 2),
                 (width / 2, -0.02, z - F + height / 2), (-width / 2, -0.02, z - F + height / 2)],
                (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(-8.12, Y1 - 0.005, F + 1.66, 270, CAL_T, 0.44, 0.44, 'calendar')
# Round 3D kitchen wall clock on east wall (no square border!)
clk_s = sets.Set(p, 'wall clock', (X1 - 0.005, 1.52, F + 1.88), 270, 26)
clk_s.mesh.rod((0.0, 0.0, 0.0), (-0.04, 0.0, 0.0), 0.19, WOOD_T, (108, 76, 48), sides=16)
clk_s.mesh.rod((-0.04, 0.0, 0.0), (-0.048, 0.0, 0.0), 0.16, PAINT_T, (238, 232, 214), sides=16)
# Hour & minute hands (~2:10) + center pin
clk_s.mesh.rod((-0.052, 0.0, 0.0), (-0.052, 0.075, 0.045), 0.009, STEEL, (36, 30, 26), sides=6)
clk_s.mesh.rod((-0.052, 0.0, 0.0), (-0.052, -0.052, 0.095), 0.007, STEEL, (36, 30, 26), sides=6)
clk_s.mesh.rod((-0.052, 0.0, 0.0), (-0.058, 0.0, 0.0), 0.015, PAINT_T, (132, 58, 44), sides=8)
clk_s.mesh.make()

# Framed Bone County desert landscape photo (from the actual game world!) over the sideboard
sets.picture(p, (X1, -2.60, F), 180, image=pictures.photo((310, 1180, 14), (360, 1340, 22), (512, 384)),
             width=0.92, height=0.62, z=1.68, mount=0.03, frame=(112, 82, 56))
# Small framed desert hills photo above the TV on the west partition wall
sets.picture(p, (-9.95, PT0, F), 270, image=pictures.photo((285, 1175, 12), (245, 1300, 18), (512, 384)),
             width=0.82, height=0.54, z=1.66, mount=0.025, frame=(112, 82, 56))
# Small framed San Andreas road map on the west wall above the boarded window
sets.picture(p, (X0, -2.22, F), 0, image=pictures.state_map((-800, 400), (1200, 2200), (512, 384)),
             width=0.84, height=0.60, z=1.62, mount=0.025, frame=(112, 82, 56))

# Small dusty AM radio on the kitchen counter (silent until CJ switches it on; proposed for Bone County: K-Rose)
music.add(p, 'radio', (-5.18, Y1 - 0.38, F + 0.98), 'K-Rose', hours=(0, 0), volume=0.45, reach=11)

# ---------------------------------------------------------------------------------------------------- INI & living family (life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.FarmBoneCounty]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

# 3 Bone County desert farm family members with a daily routine (no [Crowd.] duplicate!)
h = life.Home(p)
h.away_during('SWEET1B')
h.point('street', DOOR_S_C, -9.60, -3.72)       # on flat dirt yard straight south of porch steps
h.point('porch', DOOR_S_C, -7.25, F)            # on the covered wooden porch
h.point('entry', DOOR_S_C, -4.90, F)            # inside south porch door
h.point('hall', -7.20, -2.95, F)                # central living room floor
h.point('arch', -7.05, -1.25, F)                # central archway between rooms
h.point('kitchen', -7.05, 0.70, F)              # middle of kitchen/dining room
h.point('sink_pt', -5.97, 1.38, F)              # in front of kitchen sink
h.point('stove_pt', -7.42, 1.38, F)             # in front of kitchen cooker
h.point('sofa_way', -8.05, -4.68, F)            # clear aisle south of coffee table
h.point('sofa_pt', -9.60, -4.68, F)             # clear approach north of sofa (between sofa and coffee table)
h.point('rock_pt', -9.95, -3.15, F)             # clear approach east of rocking chair
h.point('arm_pt', -6.15, -3.90, F)              # clear approach west-north of reading armchair
h.link('street', 'porch', 'entry', 'hall', 'arch', 'kitchen')
h.link('kitchen', 'sink_pt')
h.link('kitchen', 'stove_pt')
h.link('hall', 'sofa_way', 'sofa_pt')
h.link('hall', 'rock_pt')
h.link('hall', 'arm_pt')
h.away(-6.94, -15.5, -3.72)                     # behind corner of white barn / dirt yard, out of sight

# Spots (exact local coordinates + headings matching model fronts!)
h.spot('sofa', 'sofa_pt', (-9.60, -5.52), (0, 1), 'lounge', F, up=0.05)
h.spot('rocker', 'rock_pt', (-10.85, -3.15), (0.866, -0.5), 'sit', F, up=0.08)
h.spot('armchair', 'arm_pt', (-5.25, -4.25), (-0.866, 0.5), 'sit', F, up=0.08)
h.spot('cook', 'stove_pt', (-7.42, 1.48), (0, 1), 'look', F, up=0.0)
h.spot('sink', 'sink_pt', (-5.97, Y1 - 0.96), (0, 1), 'wash', F, up=0.0)
h.spot('porch_look', 'porch', (DOOR_S_C + 0.65, -7.25), (0, -1), 'look', F, up=0.0)

# 132 = older desert farmer (DNMOLC1)
h.person(132, 'man', {6: 'cook', 8: 'out', 17: 'rocker', 19: 'sofa', 23: 'out'})
# 129 = desert farm wife (DNFOLC1)
h.person(129, 'woman', {6: 'sink', 10: 'rocker', 12: 'cook', 16: 'sink', 20: 'armchair', 23: 'out'})
# 161 = young farmer son (CWMYFR)
h.person(161, 'man', {7: 'porch_look', 8: 'out', 18: 'porch_look', 21: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_S_C, -9.60, -3.70)
p.opening((DOOR_S_OPEN[0], -6.164, F), (DOOR_S_OPEN[1], Y0, DOOR_S_OPEN[2]), axis=1)
p.opening((DOOR_N_OPEN[0], Y1, F), (DOOR_N_OPEN[1], 2.969, DOOR_N_OPEN[2]), axis=1)
for u0, u1, z0, z1 in (WIN_WS, WIN_WN):
    p.opening((-11.648, u0, z0), (X0, u1, z1), axis=0)
for u0, u1, z0, z1 in (WIN_ES, WIN_EN):
    p.opening((X1, u0, z0), (-3.430, u1, z1), axis=0)
p.opening((WIN_SP[0], -6.164, WIN_SP[2]), (WIN_SP[1], Y0, WIN_SP[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'south porch door inside': (DOOR_S_C, -4.75),
    'north yard door inside': (DOOR_N_C, 1.55),
    'north yard outside': (DOOR_N_C, 4.35),
    'archway': (-7.05, -1.25),
    'kitchen sink': (-5.97, 1.40),
    'cooker': (-7.42, 1.45),
    'fridge': (-4.35, 1.40),
    'dining table west': (TX - 1.55, TY),
    'pantry hutch': (-10.55, 1.65),
    'wood stove': (-10.05, 0.20),
    'sofa': (-9.25, -4.55),
    'tv': (-9.25, -2.90),
    'rocking chair': (-9.90, -2.92),
    'bookshelf': (-4.68, -2.55),
    'reading armchair': (-6.15, -3.90),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_S_C, -4.6, F + 1.62), (DOOR_N_C, 1.5, F + 1.62), (-7.05, -1.25, F + 1.62),
    (-7.05, 0.70, F + 1.62), (-5.97, 1.25, F + 1.62), (-9.65, -3.55, F + 1.62),
    (-9.65, -2.85, F + 1.62), (-5.45, -3.85, F + 1.62), (-8.5, 0.7, F + 1.62),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((DOOR_S_C - 1.0, -15.2, -1.3), (-7.5, -5.8, -1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-7.54, -1.60, 12.2), (-7.54, -1.58, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-6.65, -5.15, F + 1.62), (-8.90, -2.20, F + 1.02), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-8.95, 1.75, F + 1.62), (-5.35, -0.35, F + 0.95), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    north_door_pic = look((DOOR_N_C - 2.6, 8.2, -1.5), (DOOR_N_C, 3.0, -2.2), (1280, 800), 62)
    north_door_pic.save(os.path.join(folder, 'north_door.png'))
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
