"""TaxiFlatLS: ground-floor flat of two Los Santos taxi drivers who share one bed in shifts.

Unit in `smallprosjmt_las` at (2284.7, -1915.9, 15.18) in East Los Santos (5 identical blocks on the map,
so this single instance is swapped to its own model number via `[Map] Swap=`).

Entered up the concrete north stoop through the barred entrance bay (swapped to a worn real swinging door
between matching cream-steel barred glazed sidelights) and flanked by both real horizontal sliding windows.
Mint-green rough plaster floor-to-ceiling, faded retro small-flower vinyl linoleum, bare textured plaster
ceiling, naked hanging bulbs, an oak-laminate kitchen table buried in Los Santos road maps and coffee cups,
a CRT television with a bent coat-hanger and tin-foil aerial, a coat rail with two of everything, a shared
double bed with a deadpan row of six staggered alarm clocks on the shelf behind it, a washing line strung
diagonally across the room, and a small tiled wash nook in the south-east corner.

Two real taxi driver peds (261 WMYCD1 day shift, 262 BMOCD night shift) live here via `life.Home` and
share the single bed on alternating shifts.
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
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TaxiFlatLS', 'smallprosjmt_las', (2285, -1916), 102500, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of smallprosjmt_las (rotation = 0.0, aligned with world axes):
# Stoop landing top is at z = -1.250; ground sidewalk/alley under building is at z = -2.633.
# Red concrete ribs on north facade: x = -3.381, -0.008, +3.364; z = -1.394, -0.089, +1.215.
# Entrance bay (lasmulap5): x = -0.969..+0.977, y = 8.523..8.531, z = -1.250..1.055.
F, H = -1.20, 1.20                 # 5 cm above stoop (-1.250), 2.40 m ceiling (under +1.215 slab rib)
X0, X1 = -3.38, 3.36               # inner faces of west and east walls (6.74 m wide)
Y0, Y1 = 1.92, 8.52                # inner faces of south and north walls (6.60 m deep)
OUT_Y = 8.922                      # outer north concrete wall plane (bows slightly to 8.961)

# Exact front door opening (centered inside the barred entrance bay)
DOOR_X0, DOOR_X1 = -0.445, 0.445   # 0.89 m wide opening for 0.95 m 'worn' leaf
DOOR_H = F + 2.07                  # 0.87 (2.07 m clear opening, 0.185 m below canopy at 1.055)
BAY_X0, BAY_X1, BAY_Z1 = -0.969, 0.977, 1.055

# Exact painted sliding windows flanking the door on floor 1 (measured from ctdoon1_las)
WIN_SILL, WIN_HEAD = 0.258, 1.073
WIN_W = (-3.12, -0.99)             # stops 2 cm short of door recess wall at -0.969
WIN_E = (0.99, 3.08)               # starts 1 cm clear of door recess wall at +0.977
PANE_Y = 8.83                      # window glass plane recessed slightly from outer wall

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# 1. Mint-green rough plaster (floor-to-ceiling, subtle troweled variation, scuffs low down)
rng = np.random.RandomState(19921)
pw, ph = 256, 256
yy, xx = np.mgrid[0:ph, 0:pw].astype(float)
wave = (
    np.sin(2 * np.pi * xx / 256 + 0.5) * np.cos(2 * np.pi * yy / 256 - 0.3) * 7.0
    + np.sin(2 * np.pi * (xx * 2 + yy) / 256) * 4.5
    + np.cos(2 * np.pi * (xx - yy * 3) / 256) * 3.5
)
fine = rng.normal(0, 5.2, (ph, pw))
# Trowel streaks
streaks = np.convolve(rng.normal(0, 4.0, pw * ph), np.ones(7) / 7, mode='same').reshape(ph, pw)
base_mint = np.array([154.0, 184.0, 162.0])
mint_arr = base_mint[None, None, :] + (wave + fine + streaks)[:, :, None] * np.array([0.85, 1.0, 0.90])
# Faint darker plaster pits
pits = rng.random((ph, pw)) < 0.015
mint_arr[pits] -= 20.0
MINT_T = p.texture('tf_mint', Image.fromarray(np.clip(mint_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Retro small-flower vinyl linoleum floor (cream base with tiny sage/ochre/terracotta 4-petal flowers)
lino = Image.new('RGB', (256, 256), (218, 210, 188))
dl = ImageDraw.Draw(lino)
# Faint faded grid seams of old square lino tiles (64px)
for g in (0, 64, 128, 192):
    dl.line((0, g, 255, g), fill=(196, 187, 164), width=1)
    dl.line((g, 0, g, 255), fill=(196, 187, 164), width=1)
# Tiny staggered repeating floral sprigs
for gy in range(16, 256, 32):
    for gx in range(16, 256, 32):
        ox = gx + (8 if (gy // 32) % 2 else -4)
        oy = gy
        # 2 tiny sage leaves
        dl.ellipse((ox - 9, oy + 1, ox - 2, oy + 7), fill=(122, 148, 118))
        dl.ellipse((ox + 2, oy + 1, ox + 9, oy + 7), fill=(122, 148, 118))
        # Alternate dusty terracotta / muted ochre small 4-petal flower
        if ((gx + gy) // 32) % 2 == 0:
            petal = (182, 116, 92)
            center = (224, 196, 116)
        else:
            petal = (192, 160, 96)
            center = (146, 98, 72)
        for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
            dl.ellipse((ox + dx - 3, oy + dy - 3, ox + dx + 3, oy + dy + 3), fill=petal)
        dl.ellipse((ox - 2, oy - 2, ox + 2, oy + 2), fill=center)
        # Tiny geometric diamond dot between sprigs
        dx2, dy2 = (ox + 16) % 256, (oy + 16) % 256
        dl.polygon([(dx2, dy2 - 3), (dx2 + 3, dy2), (dx2, dy2 + 3), (dx2 - 3, dy2)], fill=(156, 166, 142))
lrng = np.random.RandomState(19922)
lino_arr = np.asarray(lino, float) + lrng.normal(0, 4.5, (256, 256, 1))
# Slight scuffing blotches
scuff = np.sin(2 * np.pi * xx / 256) * np.sin(2 * np.pi * yy / 256) * 6.0
lino_arr += scuff[:, :, None]
LINO_T = p.texture('tf_lino', Image.fromarray(np.clip(lino_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Bare textured off-white ceiling plaster (NOT gun_ceiling1128!)
crng = np.random.RandomState(19923)
yyc, xxc = np.mgrid[0:128, 0:128].astype(float)
cwave = np.sin(2 * np.pi * xxc / 128 + 1.0) * np.cos(2 * np.pi * yyc / 128) * 6.0
ceil_arr = np.array([218.0, 214.0, 202.0])[None, None, :] + (cwave + crng.normal(0, 4.8, (128, 128)))[:, :, None]
CEIL_T = p.texture('tf_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Warm scuffed wood (oak laminate, coat rail, shelves, TV stand)
wrng = np.random.RandomState(19924)
wood_arr = np.zeros((128, 128, 3), float)
wood_arr[:, :] = (148, 108, 70)
for y in range(128):
    wood_arr[y, :] += math.sin(y * 0.25) * 6.0 + wrng.uniform(-4, 4)
wood_arr += wrng.normal(0, 3.5, (128, 128, 1))
WOOD_T = p.texture('tf_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Pale seafoam-cream aged washroom wall tile
tile = Image.new('RGB', (128, 128), (192, 188, 174))
dt = ImageDraw.Draw(tile)
trng = np.random.RandomState(19925)
for row in range(4):
    for col in range(4):
        shade = int(trng.randint(-8, 8))
        c = (182 + shade, 202 + shade, 192 + shade)
        dt.rectangle((col * 32 + 2, row * 32 + 2, col * 32 + 29, row * 32 + 29), fill=c)
TILE_T = p.texture('tf_tile', Image.fromarray(np.clip(np.asarray(tile, float) + trng.normal(0, 3, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# 6. Colorful striped woven cotton rag rug (NOT looking like dirt!)
rug = Image.new('RGB', (128, 128), (212, 198, 168))
dr = ImageDraw.Draw(rug)
stripes = [
    (0, 14, (148, 74, 56)), (14, 24, (220, 208, 180)), (24, 38, (76, 114, 102)),
    (38, 48, (198, 152, 74)), (48, 64, (216, 206, 180)), (64, 80, (148, 74, 56)),
    (80, 92, (218, 204, 174)), (92, 106, (82, 118, 112)), (106, 116, (196, 148, 70)),
    (116, 128, (148, 74, 56)),
]
for y0, y1, col in stripes:
    dr.rectangle((0, y0, 127, y1), fill=col)
for x in range(0, 128, 4):
    dr.line((x, 0, x, 127), fill=(255, 255, 255) if x % 8 == 0 else (40, 34, 28), width=1)
rug_arr = np.asarray(rug, float) * 0.85 + np.asarray(Image.new('RGB', (128, 128), (186, 174, 148)), float) * 0.15
RUG_T = p.texture('tf_rug', Image.fromarray(np.clip(rug_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Flat paint base texture for small props/trim
paint_arr = np.random.RandomState(19926).normal(238, 2.5, (64, 64, 1)).repeat(3, 2)
PAINT_T = p.texture('tf_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# 8. Los Santos road map spread on the kitchen table (real game map with fold creases & route circles!)
ls_map = pictures.state_map((1650, -2250), (2750, -1450), (512, 256)).convert('RGB')
dmap = ImageDraw.Draw(ls_map)
# Fold creases
for fx in (128, 256, 384):
    dmap.line((fx, 0, fx, 255), fill=(190, 180, 155), width=2)
dmap.line((0, 128, 511, 128), fill=(190, 180, 155), width=2)
# Handwritten red grease-pencil fare circles & shortcut route
dmap.ellipse((205, 110, 285, 170), outline=(176, 48, 38), width=4)
dmap.line((250, 138, 340, 88, 415, 78), fill=(176, 48, 38), width=3)
dmap.ellipse((392, 60, 438, 98), outline=(44, 86, 156), width=3)
dmap.rectangle((4, 4, 507, 251), outline=(228, 222, 200), width=6)
MAP_T = p.texture('tf_lsmap', ls_map)

# 9. Alarm clock faces (analog & red LED digital)
def analog_face(name, hour, minute, bg=(242, 238, 222)):
    im = Image.new('RGB', (128, 128), bg)
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 122, 122), outline=(42, 40, 38), width=5)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        r0 = 44 if k % 3 == 0 else 48
        d.line((64 + r0 * math.cos(a), 64 + r0 * math.sin(a), 64 + 54 * math.cos(a), 64 + 54 * math.sin(a)),
               fill=(36, 34, 32), width=4 if k % 3 == 0 else 2)
    # Alarm hand (red thin)
    aa = math.radians((hour + minute / 60.0) * 30 - 90)
    d.line((64, 64, 64 + 34 * math.cos(aa), 64 + 34 * math.sin(aa)), fill=(192, 46, 38), width=3)
    # Hour & minute hands
    ha = math.radians((hour + minute / 60.0) * 30 - 90)
    ma = math.radians(minute * 6 - 90)
    d.line((64, 64, 64 + 28 * math.cos(ha), 64 + 28 * math.sin(ha)), fill=(28, 28, 30), width=6)
    d.line((64, 64, 64 + 42 * math.cos(ma), 64 + 42 * math.sin(ma)), fill=(28, 28, 30), width=4)
    d.ellipse((59, 59, 69, 69), fill=(180, 142, 62))
    return p.texture(name, im)


def digital_face(name, time_str, led=(245, 58, 42)):
    im = Image.new('RGB', (128, 64), (20, 18, 20))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 124, 60), outline=(66, 64, 68), width=3)
    d.text((64, 34), time_str, font=font(34, 'arialbd'), fill=led, anchor='mm')
    return p.texture(name, im)


CLK_T1 = analog_face('tf_clk1', 4, 30)
CLK_T2 = digital_face('tf_clk2', '04:45', (245, 56, 40))
CLK_T3 = analog_face('tf_clk3', 5, 0, bg=(224, 234, 222))
CLK_T4 = digital_face('tf_clk4', '15:15', (92, 232, 128))
CLK_T5 = analog_face('tf_clk5', 3, 30, bg=(242, 234, 212))
CLK_T6 = digital_face('tf_clk6', '15:45', (245, 56, 40))

# 10. Shift rota whiteboard beside the coat hooks
rota = Image.new('RGB', (512, 256), (238, 236, 226))
drt = ImageDraw.Draw(rota)
drt.rectangle((0, 0, 511, 44), fill=(52, 78, 68))
drt.text((256, 22), 'CAB #14 - SHIFT ROTA', font=font(24, 'arialbd'), fill=(242, 238, 218), anchor='mm')
drt.line((20, 84, 492, 84), fill=(152, 164, 152), width=2)
drt.text((28, 66), 'EDDIE (DAY)', font=font(20, 'arialbd'), fill=(42, 74, 118), anchor='lm')
drt.text((484, 66), '07:00 - 17:00', font=font(20, 'arialbd'), fill=(38, 38, 38), anchor='rm')
drt.line((20, 122, 492, 122), fill=(152, 164, 152), width=2)
drt.text((28, 104), 'RAY (NIGHT)', font=font(20, 'arialbd'), fill=(148, 52, 42), anchor='lm')
drt.text((484, 104), '19:00 - 07:00', font=font(20, 'arialbd'), fill=(38, 38, 38), anchor='rm')
drt.text((28, 152), 'RULES:', font=font(18, 'arialbd'), fill=(52, 78, 68), anchor='lm')
drt.text((28, 180), '- Full tank at handover!', font=font(17, 'arial'), fill=(44, 44, 42), anchor='lm')
drt.text((28, 206), '- Do NOT wake Ray before 15:00', font=font(17, 'arial'), fill=(148, 52, 42), anchor='lm')
drt.text((28, 232), '- Coffee pot stays ON', font=font(17, 'arial'), fill=(44, 44, 42), anchor='lm')
drt.rectangle((2, 2, 509, 253), outline=(92, 72, 52), width=5)
ROTA_T = p.texture('tf_rota', rota)

# 11. 1992 Calendar on wall near kitchen table
cal = Image.new('RGB', (256, 256), (242, 238, 224))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=(166, 98, 58))
dc.text((128, 26), 'EAST LOS SANTOS', font=font(18, 'arialbd'), fill=(248, 240, 212), anchor='mm')
dc.text((128, 52), 'AUGUST 1992', font=font(19, 'arialbd'), fill=(252, 232, 162), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=(166, 56, 46) if i == 0 else (56, 62, 58), anchor='mm')
dc.line((10, 104, 246, 104), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day < 14:
            dc.line((x - 9, y - 7, x + 9, y + 7), fill=(166, 56, 46), width=2)
        if day == 1:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(166, 56, 46), width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=(42, 42, 40), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=(96, 72, 52), width=4)
CAL_T = p.texture('tf_cal', cal)

# 12. Coir doormat texture
mat = Image.new('RGB', (64, 64), (118, 92, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 6):
    dm.line((0, i, 63, i), fill=(86, 66, 44), width=2)
MAT_T = p.texture('tf_mat', mat, plain=True)

# 13. Taxi licence / dispatch sticker for beside the door outside
lic = Image.new('RGB', (256, 128), (228, 198, 72))
dlic = ImageDraw.Draw(lic)
dlic.rectangle((6, 6, 249, 121), outline=(32, 32, 30), width=6)
dlic.text((128, 44), 'FLAT 2B', font=font(44, 'arialbd'), fill=(30, 30, 28), anchor='mm')
dlic.text((128, 92), 'CAB 14 CREW', font=font(28, 'arialbd'), fill=(42, 42, 38), anchor='mm')
SIGN_T = p.texture('tf_apt', lic)

# 14. Soft woven cloth texture with subtle vertical drape folds for washing line
cl_y, cl_x = np.mgrid[0:128, 0:128].astype(float)
fold = np.sin(2 * np.pi * cl_x / 32.0 + 0.4) * 14.0 + np.sin(2 * np.pi * cl_x / 17.0) * 6.0
weave = np.sin(2 * np.pi * cl_x / 4.0) * 2.5 + np.cos(2 * np.pi * cl_y / 4.0) * 2.5
damp_grad = (cl_y / 128.0) * -14.0   # slightly darker damp hem at the bottom
cloth_arr = 224.0 + fold + weave + damp_grad + np.random.RandomState(19927).normal(0, 3.0, (128, 128))
CLOTH_T = p.texture('tf_cloth', Image.fromarray(np.clip(cloth_arr[:, :, None].repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Colours
STEEL = sets.STEEL
DARK = (46, 46, 48)
CREAM = (232, 226, 206)
TRIM_COL = (224, 218, 198)
BAR_COL = (196, 180, 128)         # matches the existing beige-gold bars on smallprosjmt_las
MINT_CAB = (146, 174, 152)
BROWN_WOOD = (128, 92, 62)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    if up:
        m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), texture, colour, tile_sz, light=light)
    else:
        m.face([(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], (0, 0, -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Full floor-to-ceiling mint-green rough plaster (NO wainscoting!), with simple chipped off-white skirting."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, MINT_T, (255, 255, 255), 1.4)
            z = max(z, g1)
    # Simple 9 cm off-white skirting board
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.045 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.018 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.09)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.09))
            m.box(low, high, PAINT_T, TRIM_COL)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.12 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floor (small flower lino) and ceiling (bare plaster)
flat(X0, Y0, X1, Y1, F, True, LINO_T, 0.90)
# Doorway step lip extending across the front door bay to outer stoop at -1.250 (full collision bridge to y=9.05!)
flat(BAY_X0, Y1, BAY_X1, 8.60, F, True, PAINT_T, 0.5, colour=(162, 158, 150))
m.box((BAY_X0, 8.52, -1.252), (BAY_X1, 8.60, F), PAINT_T, (132, 128, 122), skip='z')
m.solid((BAY_X0 - 0.10, Y1 - 0.05, -1.42), (BAY_X1 + 0.10, 9.08, -1.248))
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.35, light=1.08)
m.solid((X0 - 0.15, Y0 - 0.15, F - 0.16), (X1 + 0.15, Y1 + 0.10, F))
m.solid((X0 - 0.15, Y0 - 0.15, H), (X1 + 0.15, Y1 + 0.15, H + 0.15))

north_holes = [
    (BAY_X0, BAY_X1, F, BAY_Z1),
    (WIN_W[0], WIN_W[1], WIN_SILL, WIN_HEAD),
    (WIN_E[0], WIN_E[1], WIN_SILL, WIN_HEAD),
]
wall(1, Y1, X0, X1, -1, north_holes)
wall(1, Y0, X0, X1, 1)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)

# Solid jamb returns behind the recessed front door jambs (2 cm clear of original jamb planes so zero flicker)
m.solid((BAY_X0 - 0.04, 8.50, -1.26), (BAY_X0 - 0.005, 8.92, BAY_Z1 + 0.02))
m.solid((BAY_X1 + 0.005, 8.50, -1.26), (BAY_X1 + 0.04, 8.92, BAY_Z1 + 0.02))
m.box((BAY_X0 - 0.042, 8.54, -1.26), (BAY_X0 - 0.020, 8.90, BAY_Z1 + 0.01), PAINT_T, (152, 148, 142))
m.box((BAY_X1 + 0.020, 8.54, -1.26), (BAY_X1 + 0.042, 8.90, BAY_Z1 + 0.01), PAINT_T, (152, 148, 142))
# Subtle partial wash-nook partition wall on south-east corner (leaves open doorway at y = 3.65..4.60)
PART_X, PART_Y1 = 1.62, 3.65
m.box((PART_X - 0.04, Y0, F), (PART_X + 0.04, PART_Y1, H), MINT_T, (248, 250, 246), skip='zZ')
m.box((PART_X - 0.045, Y0, F), (PART_X + 0.045, PART_Y1, F + 0.09), PAINT_T, TRIM_COL)
# Aged seafoam tile wainscoting ONLY inside the wash nook (east & south walls up to F+1.35)
m.face([(X1 - 0.005, Y0, F + 0.09), (X1 - 0.005, 3.65, F + 0.09), (X1 - 0.005, 3.65, F + 1.38), (X1 - 0.005, Y0, F + 1.38)],
       (-1, 0, 0), TILE_T, (255, 255, 255), 0.72)
m.face([(PART_X + 0.04, Y0 + 0.005, F + 0.09), (X1, Y0 + 0.005, F + 0.09), (X1, Y0 + 0.005, F + 1.38), (PART_X + 0.04, Y0 + 0.005, F + 1.38)],
       (0, 1, 0), TILE_T, (255, 255, 255), 0.72)
m.solid((PART_X - 0.04, Y0, F), (PART_X + 0.04, PART_Y1, H))
m.make()

# ---------------------------------------------------------------------------------------------------- windows, sidelights, door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
fm = frames.mesh
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
gm = glass.mesh


def sliding_window(x0, x1):
    """Real horizontal sliding aluminum window matching ctdoon1_las, with slightly crooked cream blind."""
    mid = (x0 + x1) / 2
    # Outer aluminum frame (extends 3 cm into reveal edges to seal any oblique seam)
    fm.box((x0 - 0.03, PANE_Y - 0.035, WIN_SILL - 0.025), (x1 + 0.03, PANE_Y + 0.035, WIN_SILL + 0.035), STEEL, (168, 174, 176))
    fm.box((x0 - 0.03, PANE_Y - 0.035, WIN_HEAD - 0.035), (x1 + 0.03, PANE_Y + 0.035, WIN_HEAD + 0.02), STEEL, (168, 174, 176))
    fm.box((x0 - 0.03, PANE_Y - 0.035, WIN_SILL - 0.025), (x0 + 0.035, PANE_Y + 0.035, WIN_HEAD + 0.02), STEEL, (168, 174, 176))
    fm.box((x1 - 0.035, PANE_Y - 0.035, WIN_SILL - 0.025), (x1 + 0.03, PANE_Y + 0.035, WIN_HEAD + 0.02), STEEL, (168, 174, 176))
    # Central vertical sliding mullion
    fm.box((mid - 0.02, PANE_Y - 0.03, WIN_SILL + 0.03), (mid + 0.02, PANE_Y + 0.03, WIN_HEAD - 0.03), STEEL, (176, 182, 184))
    # Deep painted concrete interior sill ledge (kept 1 cm clear of cut.frame reveal planes)
    fm.box((x0 + 0.01, Y1 - 0.07, WIN_SILL + 0.005), (x1 - 0.01, OUT_Y - 0.03, WIN_SILL + 0.032), PAINT_T, TRIM_COL)
    # Half-pulled venetian blind slats near the top (leaves most of window open to look in and out!)
    for i in range(4):
        sz = WIN_HEAD - 0.07 - i * 0.055
        fm.box((x0 + 0.05, PANE_Y - 0.09, sz), (x1 - 0.05, PANE_Y - 0.05, sz + 0.012), PAINT_T, (226, 220, 196))
    # Clear glass pane (front faces south into room + back seen from street)
    gm.face([(x0 + 0.035, PANE_Y, WIN_SILL + 0.035), (x1 - 0.035, PANE_Y, WIN_SILL + 0.035),
             (x1 - 0.035, PANE_Y, WIN_HEAD - 0.035), (x0 + 0.035, PANE_Y, WIN_HEAD - 0.035)],
            (0, -1, 0), 'a51_glass', (214, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((x0, PANE_Y - 0.02, WIN_SILL), (x1, PANE_Y + 0.02, WIN_HEAD))


sliding_window(*WIN_W)
sliding_window(*WIN_E)

# Entrance bay: matching cream-gold security bars + clear glass sidelights flanking the real door
# Door clear opening is DOOR_X0..DOOR_X1 (-0.445..+0.445), F..DOOR_H (-1.20..0.87)
DOOR_Y = 8.545
# Vertical jambs separating door from sidelights + outer jambs
for jx in (BAY_X0, DOOR_X0 - 0.03, DOOR_X1, BAY_X1 - 0.03):
    fm.box((jx, DOOR_Y - 0.04, F), (jx + 0.035, DOOR_Y + 0.04, BAY_Z1), PAINT_T, BAR_COL, solid=True)
# Horizontal header bar over door + top bar under canopy
fm.box((BAY_X0, DOOR_Y - 0.04, DOOR_H), (BAY_X1, DOOR_Y + 0.04, DOOR_H + 0.04), PAINT_T, BAR_COL, solid=True)
fm.box((BAY_X0, DOOR_Y - 0.04, BAY_Z1 - 0.035), (BAY_X1, DOOR_Y + 0.04, BAY_Z1), PAINT_T, BAR_COL, solid=True)
# Sidelight bottom rails + mid-rails + vertical security bars matching smallprosjmt_las
for sx0, sx1 in ((BAY_X0 + 0.035, DOOR_X0 - 0.03), (DOOR_X1 + 0.035, BAY_X1 - 0.03)):
    fm.box((sx0, DOOR_Y - 0.03, F), (sx1, DOOR_Y + 0.03, F + 0.05), PAINT_T, BAR_COL, solid=True)
    fm.box((sx0, DOOR_Y - 0.02, F + 0.96), (sx1, DOOR_Y + 0.02, F + 0.99), PAINT_T, BAR_COL)
    for bx in np.linspace(sx0 + 0.11, sx1 - 0.11, 3):
        fm.box((bx - 0.012, DOOR_Y - 0.015, F + 0.05), (bx + 0.012, DOOR_Y + 0.015, BAY_Z1 - 0.035), PAINT_T, BAR_COL)
    gm.face([(sx0, DOOR_Y, F + 0.05), (sx1, DOOR_Y, F + 0.05), (sx1, DOOR_Y, BAY_Z1 - 0.035), (sx0, DOOR_Y, BAY_Z1 - 0.035)],
            (0, -1, 0), 'a51_glass', (208, 218, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((sx0, DOOR_Y - 0.02, F), (sx1, DOOR_Y + 0.02, BAY_Z1))
# Clear transom pane over door
gm.face([(DOOR_X0, DOOR_Y, DOOR_H + 0.04), (DOOR_X1, DOOR_Y, DOOR_H + 0.04), (DOOR_X1, DOOR_Y, BAY_Z1 - 0.035), (DOOR_X0, DOOR_Y, BAY_Z1 - 0.035)],
        (0, -1, 0), 'a51_glass', (208, 218, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])

# Subtle exterior flat number plate mounted on the north canopy edge
fm.box((-0.18, 9.39, 1.12), (0.18, 9.40, 1.30), PAINT_T, (232, 200, 72))

# Small concrete corner stops tucked >2 cm clear of original jamb planes (eliminates oblique slits)
fm.box((BAY_X0 - 0.04, 8.55, -1.27), (BAY_X0 - 0.02, 8.95, BAY_Z1 + 0.02), PAINT_T, (112, 108, 104))
fm.box((BAY_X0 - 0.04, 8.55, -1.28), (BAY_X0 + 0.03, 8.95, -1.252), PAINT_T, (112, 108, 104))
fm.box((BAY_X1 + 0.02, 8.90, -1.27), (BAY_X1 + 0.055, 8.95, BAY_Z1 + 0.02), PAINT_T, (112, 108, 104))
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging 'worn' white painted wooden door (hinge on east side +0.475, leaf extends west to -0.475)
front_door = p.door('worn', (0.475, DOOR_Y, F), 180)

# Exterior yellow "FLAT 2B - CAB 14 CREW" plaque above entrance bay
_sv = np.array([
    [0.22, 0.015, 1.11], [-0.22, 0.015, 1.11], [-0.22, 0.015, 1.33], [0.22, 0.015, 1.33],
    [0.22, -0.005, 1.11], [-0.22, -0.005, 1.11], [-0.22, -0.005, 1.33], [0.22, -0.005, 1.33],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(SIGN_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT_T, (52, 50, 46, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (0.0, 9.395, 0.0))

# ---------------------------------------------------------------------------------------------------- cut smallprosjmt_las (unique swapped copy!)
parts = []
vis_holes = [
    ((BAY_X0 + 0.005, 8.50, -1.244), (BAY_X1 - 0.005, 8.99, BAY_Z1 - 0.005)),
    ((WIN_W[0], 8.50, WIN_SILL), (WIN_W[1], 8.99, WIN_HEAD)),
    ((WIN_E[0], 8.50, WIN_SILL), (WIN_E[1], 8.99, WIN_HEAD)),
]
col_holes = [
    ((BAY_X0 + 0.005, 8.48, -1.245), (BAY_X1 - 0.005, 9.02, BAY_Z1 - 0.005)),
    ((WIN_W[0], 8.48, WIN_SILL), (WIN_W[1], 9.02, WIN_HEAD)),
    ((WIN_E[0], 8.48, WIN_SILL), (WIN_E[1], 9.02, WIN_HEAD)),
]
ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, F - 0.01), (X1 + 0.02, Y1 + 0.02, H + 0.02))

for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Add concrete reveal frames around both north windows & door bay opening (tight to Y1+2mm, extending across the 3.9 cm bow to 8.965)
parts.append(cut.frame((WIN_W[0], Y1 + 0.002, WIN_SILL), (WIN_W[1], 8.965, WIN_HEAD), 1, 'snpedflatt2', uv=0.3))
parts.append(cut.frame((WIN_E[0], Y1 + 0.002, WIN_SILL), (WIN_E[1], 8.965, WIN_HEAD), 1, 'snpedflatt2', uv=0.3))
parts.append(cut.frame((BAY_X0, Y1 + 0.002, F), (BAY_X1, 8.57, BAY_Z1), 1, 'sjmcargr', uv=0.3))

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# Give our single modified block its own model number and swap ONLY this instance on the map
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(new_b, 'ar_taxiflat_bldg')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, new_b.number, *B.position))
p.context[p.context.index(B)] = new_b
p.building = new_b
B = new_b

# ---------------------------------------------------------------------------------------------------- helper
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, back=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first, back=back)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# ---------------------------------------------------------------------------------------------------- hero 1: KITCHEN TABLE with road maps & coffee cups
TX, TY = 1.02, 5.55
tbl = sets.Set(p, 'kitchen table', (TX, TY, F), 270, 10)
tm = tbl.mesh
# 1980s Formica table (0.82 E-W x 1.24 N-S, 0.74 m high) with chrome edge band & tapered steel legs
tm.box((-0.41, -0.62, 0.705), (0.41, 0.62, 0.74), WOOD_T, (226, 206, 174))
tm.box((-0.42, -0.63, 0.70), (0.42, 0.63, 0.715), STEEL, (186, 190, 194))
for lx in (-0.34, 0.34):
    for ly in (-0.54, 0.54):
        tm.rod((lx, ly, 0.0), (lx * 0.94, ly * 0.94, 0.705), 0.022, STEEL, (112, 114, 118), sides=6)
# Big spread-out Los Santos road map right across the center of the table
tm.box((-0.30, -0.36, 0.74), (0.30, 0.22, 0.744), MAP_T, (255, 255, 255), faces={'Z': dict(texture=MAP_T, colour=(255, 255, 255), fit=True)})
# Second folded street atlas / spare map sheet overlapping at the corner
tm.box((0.06, 0.20, 0.744), (0.34, 0.46, 0.749), MAP_T, (242, 238, 224))
# Fare logbook & stubby yellow pencil
tm.box((-0.34, 0.30, 0.74), (-0.14, 0.52, 0.758), PAINT_T, (218, 186, 78))
tm.rod((-0.10, 0.34, 0.748), (-0.06, 0.50, 0.748), 0.005, PAINT_T, (232, 192, 54), sides=5)
# Ceramic mugs with dark coffee visible inside, thermos flask, sugar bowl & saucer ashtray
# (vessel(at, height, bottom_radius, top_rim_radius, filling_level, colour, filling_colour))
tm.vessel((-0.24, -0.44, 0.74), 0.095, 0.041, 0.044, 0.068, (236, 230, 212), (56, 36, 24), texture=PAINT_T)
tm.vessel((0.26, -0.42, 0.74), 0.095, 0.041, 0.044, 0.032, (88, 134, 148), (52, 34, 22), texture=PAINT_T)
tm.vessel((0.18, 0.02, 0.74), 0.092, 0.040, 0.043, 0.055, (198, 148, 66), (48, 30, 20), texture=PAINT_T)
# Battered green thermos flask
tm.rod((-0.28, 0.14, 0.74), (-0.28, 0.14, 0.99), 0.048, PAINT_T, (72, 108, 86), sides=8)
tm.rod((-0.28, 0.14, 0.99), (-0.28, 0.14, 1.045), 0.052, STEEL, (192, 196, 200), sides=8)
# Tin ashtray & sugar jar
tm.rod((0.02, -0.18, 0.74), (0.02, -0.18, 0.762), 0.058, STEEL, (124, 126, 130), sides=10)
tm.rod((-0.02, 0.42, 0.74), (-0.02, 0.42, 0.84), 0.046, PAINT_T, (238, 232, 218), sides=8)
tm.solid((-0.42, -0.63, 0), (0.42, 0.63, 0.74))
tbl.occupies((-0.42, -0.63, 0), (0.42, 0.63, 1.05))
tm.make()

# Extra takeaway paper coffee cups with lids scattered on the table (clear of yellow logbook!)
sets.cup(p, (TX - 0.16, TY - 0.08, F + 0.74), 25, (218, 196, 148), seed=11)
sets.cup(p, (TX + 0.24, TY + 0.34, F + 0.74), 130, (198, 92, 64), seed=12)
sets.cup(p, (TX + 0.06, TY + 0.26, F + 0.74), 210, (236, 232, 218), mug=True, seed=13)

# Two mismatched dining chairs facing the table (both 1720 & 1810 have front = -y!)
# North chair faces south (-y -> facing 270); South chair faces north (+y -> facing 90)
prop(1720, TX, TY + 0.96, 270)
prop(1810, TX, TY - 0.96, 90)

# ---------------------------------------------------------------------------------------------------- hero 2: TWO OF EVERYTHING ON HOOKS (west entry wall)
hooks = sets.Set(p, 'coat hooks', (X0, 6.95, F), 270, 20)
hm = hooks.mesh
# Scuffed wooden peg rail mounted against west wall (local x = 0.0..0.06, facing +x east)
hm.box((0.0, -0.82, 1.50), (0.04, 0.82, 1.66), WOOD_T, (142, 102, 66))
for py in (-0.68, -0.40, -0.12, 0.16, 0.44, 0.70):
    hm.rod((0.04, py, 1.58), (0.12, py, 1.595), 0.012, STEEL, (196, 168, 92), sides=6)
# TWO hanging jackets (faded olive field jacket + worn brown vinyl jacket)
for jy, jcol, trim in ((-0.54, (92, 104, 78), (68, 76, 58)), (0.30, (116, 78, 52), (88, 58, 38))):
    hm.box((0.06, jy - 0.16, 0.90), (0.16, jy + 0.16, 1.56), PAINT_T, jcol)      # torso
    hm.box((0.07, jy - 0.22, 0.98), (0.15, jy - 0.15, 1.50), PAINT_T, trim)      # left sleeve
    hm.box((0.07, jy + 0.15, 0.98), (0.15, jy + 0.22, 1.50), PAINT_T, trim)      # right sleeve
    hm.box((0.06, jy - 0.08, 1.54), (0.14, jy + 0.08, 1.60), PAINT_T, trim)      # collar
# TWO flat taxi driver caps hanging on adjacent pegs
for cy, ccol in ((-0.12, (46, 58, 84)), (0.70, (146, 128, 96))):
    hm.rod((0.08, cy, 1.58), (0.19, cy, 1.52), 0.115, PAINT_T, ccol, sides=10)
    hm.box((0.10, cy - 0.08, 1.40), (0.20, cy + 0.08, 1.48), PAINT_T, (38, 38, 40))  # peak/visor
# TWO canvas fare satchels on remaining pegs
for by, bcol in ((-0.40, (162, 148, 114)), (0.44, (132, 138, 126))):
    hm.box((0.06, by - 0.09, 1.04), (0.14, by + 0.09, 1.28), PAINT_T, bcol)
    hm.box((0.05, by - 0.015, 1.28), (0.09, by + 0.015, 1.58), PAINT_T, (72, 62, 50))
# TWO pairs of work shoes/boots lined neatly on the floor below the rail
for pair_y, scol in ((-0.42, (62, 46, 36)), (0.36, (44, 44, 48))):
    for dy in (-0.11, 0.11):
        hm.box((0.12, pair_y + dy - 0.055, 0.0), (0.38, pair_y + dy + 0.055, 0.11), PAINT_T, scol)
        hm.box((0.12, pair_y + dy - 0.052, 0.11), (0.23, pair_y + dy + 0.052, 0.21), PAINT_T, scol)
hm.solid((0.0, -0.82, 0.0), (0.38, 0.82, 0.22))
hooks.occupies((0.0, -0.82, 0.0), (0.38, 0.82, 1.70))
hm.make()

# Low boot/shift bench under the west north window (stays ~1.0 m BELOW window sill!)
bench = sets.Set(p, 'shift bench', (-2.05, Y1 - 0.22, F), 270, 21)
bm = bench.mesh
bm.box((-0.90, -0.20, 0.42), (0.90, 0.20, 0.47), WOOD_T, (186, 152, 112))
for lx in (-0.82, 0.82):
    bm.box((lx - 0.03, -0.17, 0.0), (lx + 0.03, 0.17, 0.42), PAINT_T, (96, 74, 54))
# Two matching insulated lunchboxes + two yellow cab logbooks sitting neatly on the bench
bm.box((-0.68, -0.12, 0.47), (-0.42, 0.10, 0.65), PAINT_T, (72, 108, 128))
bm.box((-0.34, -0.12, 0.47), (-0.08, 0.10, 0.65), PAINT_T, (158, 76, 62))
bm.box((0.28, -0.14, 0.47), (0.56, 0.12, 0.51), PAINT_T, (220, 188, 74))
bm.box((0.30, -0.12, 0.51), (0.54, 0.10, 0.55), PAINT_T, (228, 198, 86))
bm.solid((-0.90, -0.20, 0), (0.90, 0.20, 0.65))
bench.occupies((-0.90, -0.20, 0), (0.90, 0.20, 0.68))
bm.make()

# Framed shift rota whiteboard beside the coat hooks
rota_s = sets.Set(p, 'shift rota', (X0 + 0.008, 5.72, F), 270, 22)
rota_s.mesh.face([(0.015, -0.44, 1.38), (0.015, 0.44, 1.38), (0.015, 0.44, 1.96), (0.015, -0.44, 1.96)],
                 (1, 0, 0), ROTA_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
rota_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- hero 3: TV with COAT-HANGER AERIAL
TV_Y = 5.08
tvs = sets.Set(p, 'tv stand', (X0, TV_Y, F), 270, 30)
tvm = tvs.mesh
# 1980s wood-grain TV cabinet (0.48 deep x 0.96 wide x 0.56 high) against west wall
tvm.box((0.0, -0.48, 0.0), (0.48, 0.48, 0.56), WOOD_T, (158, 114, 76))
tvm.box((0.46, -0.44, 0.08), (0.49, 0.44, 0.26), PAINT_T, (52, 42, 34))    # dark VHS cubby recess
# Stack of VHS tapes inside cubby
for i, vcol in enumerate(((42, 42, 46), (142, 54, 48), (58, 86, 128), (44, 44, 48))):
    tvm.box((0.44, -0.34 + i * 0.06, 0.085), (0.51, -0.29 + i * 0.06, 0.22), PAINT_T, vcol)
tvm.solid((0.0, -0.48, 0.0), (0.48, 0.48, 0.56))
tvs.occupies((0.0, -0.48, 0.0), (0.48, 0.48, 1.35))
tvm.make()

# CRT TV (1748 low_tv_3, height 0.47 m, front -y -> facing 0 faces +x east!)
tv_thing = prop(1748, X0 + 0.30, TV_Y, 0, z=F + 0.56, collide=False)

# Bent WIRE COAT-HANGER AERIAL wrapped in crinkled tin foil on top of the TV!
aer = sets.Set(p, 'coat hanger aerial', (X0 + 0.30, TV_Y, F + 0.99), 270, 31)
am = aer.mesh
# Strip of black electrical tape anchoring the hanger stem
am.box((-0.055, -0.045, -0.01), (0.055, 0.045, 0.025), PAINT_T, (28, 28, 30))
# Vertical twisted stem + angled coat-hanger diamond arms
am.rod((0.0, 0.0, 0.01), (0.0, 0.0, 0.12), 0.007, STEEL, (162, 166, 170), sides=5)
am.rod((0.0, 0.0, 0.12), (0.0, -0.20, 0.25), 0.006, STEEL, (182, 186, 190), sides=5)
am.rod((0.0, 0.0, 0.12), (0.0, 0.20, 0.25), 0.006, STEEL, (182, 186, 190), sides=5)
am.rod((0.0, -0.20, 0.25), (0.0, 0.0, 0.38), 0.006, STEEL, (182, 186, 190), sides=5)
am.rod((0.0, 0.20, 0.25), (0.0, 0.0, 0.38), 0.006, STEEL, (182, 186, 190), sides=5)
am.rod((0.0, -0.20, 0.25), (0.0, 0.20, 0.25), 0.005, STEEL, (176, 180, 184), sides=5)
# Crinkled aluminum tin-foil wraps twisted around the tips
am.box((-0.018, -0.04, 0.34), (0.018, 0.04, 0.40), STEEL, (224, 228, 232))
am.box((-0.015, 0.16, 0.22), (0.015, 0.23, 0.28), STEEL, (216, 220, 224))
am.make()

# Comfy battered armchair facing west toward the TV (1735 front is -y -> facing 180 faces -x west!)
ARM_X, ARM_Y = -0.92, TV_Y
prop(1735, ARM_X, ARM_Y, 180)

# Colorful woven striped cotton rag rug between armchair & TV (NOT looking like dirt!)
rugs = sets.Set(p, 'rag rug', (0, 0, 0), 270, 32)
rugs.mesh.face([(-2.65, 3.92, F + 0.006), (-1.42, 3.92, F + 0.006), (-1.42, 5.42, F + 0.006), (-2.65, 5.42, F + 0.006)],
               (0, 0, 1), RUG_T, fit=True)
rugs.mesh.make()

# ---------------------------------------------------------------------------------------------------- hero 4: SHARED BED + ROW OF 6 ALARM CLOCKS
# Bed 1794 (low_bed_3, 1.88 x 2.35 m) placed with headboard & pillows against WEST wall (x=-3.38) in SW corner
bs = sets.Set(p, 'shared bed', (X0 + 0.04, 2.95, F), 270, 40)
# Align 1794 so headboard touches west wall (spin=90 puts pillows at -x west under the alarm clocks!)
bed_thing = bs.game(1794, 0, 0, 0, spin=90, back=False)
_bv = np.vstack([bed_thing.world(q.v) for q in bed_thing.parts])
_bl = B.local(_bv)
_shift_x = float((X0 + 0.05) - _bl[:, 0].min())
_shift_y = float((Y0 + 0.12) - _bl[:, 1].min())
bed_thing.position = bed_thing.position + (np.array([_shift_x, _shift_y, 0.0]) @ B.rows)
_bv = np.vstack([bed_thing.world(q.v) for q in bed_thing.parts])
_bl = B.local(_bv)
bs.mesh.solid(_bl.min(0) - np.array([X0 + 0.04, 2.95, F]), _bl.max(0) - np.array([X0 + 0.04, 2.95, F]))
bs.occupies(_bl.min(0) - np.array([X0 + 0.04, 2.95, F]), _bl.max(0) - np.array([X0 + 0.04, 2.95, F]))
bs.mesh.make()

# Row of SIX mismatched alarm clocks on a shelf along the west wall right above the shared pillows!
cshelf = sets.Set(p, 'alarm clock shelf', (X0, 2.96, F), 270, 41)
csm = cshelf.mesh
csm.box((0.0, -0.92, 1.22), (0.24, 0.92, 1.26), WOOD_T, (152, 112, 74))
for by in (-0.72, 0.72):
    csm.box((0.0, by - 0.02, 1.11), (0.20, by + 0.02, 1.22), STEEL, (74, 76, 80))

clocks = [
    (-0.74, 'analog', (186, 54, 46), CLK_T1, 0.15),
    (-0.44, 'digital', (46, 44, 48), CLK_T2, 0.10),
    (-0.14, 'analog', (124, 168, 138), CLK_T3, 0.16),
    (0.16, 'digital', (168, 162, 146), CLK_T4, 0.10),
    (0.46, 'analog', (214, 178, 72), CLK_T5, 0.15),
    (0.74, 'digital', (58, 78, 98), CLK_T6, 0.11),
]
for cy, kind, col, face_t, h_clk in clocks:
    z0 = 1.26
    if kind == 'analog':
        # Twin-bell round wind-up clock facing +x east
        csm.box((0.05, cy - 0.075, z0), (0.17, cy + 0.075, z0 + h_clk), PAINT_T, col)
        for dy in (-0.05, 0.05):
            csm.rod((0.09, cy + dy, z0 + h_clk), (0.13, cy + dy, z0 + h_clk + 0.04), 0.032, STEEL, (206, 178, 92), sides=8)
        csm.face([(0.172, cy - 0.062, z0 + 0.015), (0.172, cy + 0.062, z0 + 0.015),
                  (0.172, cy + 0.062, z0 + h_clk - 0.015), (0.172, cy - 0.062, z0 + h_clk - 0.015)],
                 (1, 0, 0), face_t, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)
    else:
        # Boxy 1980s glowing LED digital alarm clock
        csm.box((0.05, cy - 0.105, z0), (0.19, cy + 0.105, z0 + h_clk), PAINT_T, col)
        csm.face([(0.192, cy - 0.09, z0 + 0.016), (0.192, cy + 0.09, z0 + 0.016),
                  (0.192, cy + 0.09, z0 + h_clk - 0.016), (0.192, cy - 0.09, z0 + h_clk - 0.016)],
                 (1, 0, 0), face_t, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.45)
cshelf.occupies((0.0, -0.92, 1.11), (0.24, 0.92, 1.48))
csm.make()

# Small nightstand beside the bed with the 7th backup brass twin-bell clock!
ns = sets.Set(p, 'nightstand', (-0.42, 2.22, F), 270, 42)
nsm = ns.mesh
nsm.box((-0.24, -0.22, 0.0), (0.24, 0.22, 0.56), WOOD_T, (148, 108, 72))
nsm.box((-0.18, 0.22, 0.30), (0.18, 0.235, 0.50), PAINT_T, (176, 138, 96))
# 7th brass alarm clock facing north (+y, UV reversed left-to-right so digits read cleanly!)
nsm.box((-0.07, -0.05, 0.56), (0.07, 0.05, 0.70), STEEL, (206, 174, 88))
nsm.face([(0.055, 0.052, 0.575), (-0.055, 0.052, 0.575), (-0.055, 0.052, 0.685), (0.055, 0.052, 0.685)],
         (0, 1, 0), CLK_T1, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)
nsm.solid((-0.24, -0.22, 0.0), (0.24, 0.22, 0.56))
ns.occupies((-0.24, -0.22, 0.0), (0.24, 0.22, 0.72))
nsm.make()

# ---------------------------------------------------------------------------------------------------- hero 5: WASHING LINE across the room!
wl = sets.Set(p, 'washing line', (0, 0, 0), 270, 50)
wlm = wl.mesh
P_A = np.array([X0 + 0.02, 5.45, F + 2.12])
P_B = np.array([X1 - 0.02, 4.18, F + 2.12])
N_SEG = 10


def line_pt(t):
    base = P_A * (1 - t) + P_B * t
    sag = 4 * t * (1 - t) * 0.16
    return base - np.array([0, 0, sag])


for i in range(N_SEG):
    wlm.rod(line_pt(i / N_SEG), line_pt((i + 1) / N_SEG), 0.005, PAINT_T, (222, 214, 192), sides=4)
# Hanging garments perpendicular to the line direction
ldir = P_B - P_A
ldir[2] = 0
ldir = ldir / np.linalg.norm(ldir)
lnorm = np.array([-ldir[1], ldir[0], 0])


def hang_item(t, w, h, col, sleeves=False):
    c = line_pt(t)
    # 2 wooden clothespins
    for s in (-w * 0.34, w * 0.34):
        pin = c + ldir * s
        wlm.box((pin[0] - 0.012, pin[1] - 0.012, pin[2] - 0.02), (pin[0] + 0.012, pin[1] + 0.012, pin[2] + 0.04), WOOD_T, (206, 174, 126))
    # Double-sided draped cloth quad using folded fabric texture
    p0 = c - ldir * (w / 2)
    p1 = c + ldir * (w / 2)
    p2 = p1 - np.array([0, 0, h])
    p3 = p0 - np.array([0, 0, h])
    wlm.face([p0, p1, p2, p3], lnorm, CLOTH_T, col, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    wlm.face([p1, p0, p3, p2], -lnorm, CLOTH_T, col, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    if sleeves:
        for side in (-1, 1):
            sp0 = c + ldir * (side * w / 2) - np.array([0, 0, 0.03])
            sp1 = sp0 + ldir * (side * 0.13) - np.array([0, 0, 0.12])
            sp2 = sp1 - np.array([0, 0, 0.14])
            sp3 = sp0 - np.array([0, 0, 0.15])
            wlm.face([sp0, sp1, sp2, sp3], lnorm, CLOTH_T, col, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            wlm.face([sp1, sp0, sp3, sp2], -lnorm, CLOTH_T, col, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


hang_item(0.14, 0.42, 0.44, (222, 218, 206), sleeves=True)     # off-white cabbie shirt 1
hang_item(0.30, 0.09, 0.24, (58, 66, 78))                     # dark sock
hang_item(0.34, 0.09, 0.23, (58, 66, 78))                     # dark sock
hang_item(0.46, 0.34, 0.38, (108, 138, 152))                  # faded blue dish towel
hang_item(0.62, 0.42, 0.42, (206, 200, 186), sleeves=True)    # cream cabbie shirt 2
hang_item(0.76, 0.28, 0.34, (186, 148, 78))                   # ochre hand towel
hang_item(0.86, 0.09, 0.22, (124, 72, 62))                    # spare sock
hang_item(0.90, 0.09, 0.24, (124, 72, 62))                    # spare sock
wlm.make()

# ---------------------------------------------------------------------------------------------------- KITCHENETTE (NE corner & east wall)
# Low counter & sink under EAST NORTH window (height 0.88 m = z -0.32 -> 0.58 m BELOW window sill!)
kctr = sets.Set(p, 'kitchen counter', (2.10, Y1, F), 270, 60)
km = kctr.mesh
km.box((-1.05, -0.60, 0.0), (1.05, -0.02, 0.85), PAINT_T, MINT_CAB)
km.box((-1.06, -0.62, 0.0), (1.06, -0.59, 0.09), PAINT_T, (96, 114, 102))
for dx in (-0.54, 0.54):
    km.box((dx - 0.34, -0.615, 0.14), (dx + 0.34, -0.595, 0.78), PAINT_T, (162, 188, 168))
    km.box((dx + 0.22, -0.63, 0.50), (dx + 0.25, -0.61, 0.64), STEEL, (196, 200, 204))
km.box((-1.08, -0.64, 0.85), (1.08, -0.02, 0.89), WOOD_T, (226, 218, 198))
# Stainless sink basin + drain + yellow sponge + dish rack with 2 plates
km.box((-0.36, -0.50, 0.89), (0.34, -0.14, 0.904), STEEL, (108, 114, 120))
km.rod((-0.01, -0.32, 0.904), (-0.01, -0.32, 0.910), 0.036, STEEL, (42, 44, 48), sides=8)
km.box((0.40, -0.46, 0.89), (0.50, -0.36, 0.93), PAINT_T, (232, 198, 72))
# Dish rack & two stacked plates
km.box((-0.94, -0.50, 0.89), (-0.52, -0.16, 0.91), STEEL, (186, 190, 194))
for px in (-0.82, -0.66):
    km.rod((px, -0.33, 0.91), (px, -0.33, 0.93), 0.11, PAINT_T, (238, 236, 224), sides=10)
km.solid((-1.08, -0.64, 0.0), (1.08, 0.0, 0.89))
kctr.occupies((-1.08, -0.64, 0.0), (1.08, 0.0, 1.05))
km.make()
sets.tap(p, (2.10, Y1 - 0.12, F + 0.89), 270, seed=61)

# Old fridge on east wall (2147 cj_kitch1_fridge, clear of north window!)
fr_s = sets.Set(p, 'fridge', (X1 - 0.44, 6.85, F), 270, 62)
fr_thing = fr_s.game(2147, 0, 0, 0, spin=270)
fr_s.solid_game(fr_thing, 0, 0)
fr_s.mesh.make()

# Old cream 4-ring cooker on east wall south of fridge
sets.cooker(p, (X1, 5.55, F), 180, colour=(228, 224, 206), splash=True, width=0.66, deep=0.62, seed=63)

# Wall shelf above cooker with coffee tin, oatmeal box, kettle & two bowls
kshelf = sets.Set(p, 'kitchen shelf', (X1, 5.55, F), 180, 64)
ksm = kshelf.mesh
ksm.box((-0.56, -0.26, 1.56), (0.56, -0.01, 1.60), WOOD_T, (158, 122, 82))
for bx in (-0.42, 0.42):
    ksm.box((bx - 0.02, -0.22, 1.44), (bx + 0.02, -0.01, 1.56), STEEL, (74, 76, 80))
for cx, ch, ccol in ((-0.38, 0.18, (186, 68, 52)), (-0.16, 0.21, (226, 214, 178)), (0.10, 0.16, (88, 128, 112))):
    ksm.rod((cx, -0.13, 1.60), (cx, -0.13, 1.60 + ch), 0.058, PAINT_T, ccol, sides=8)
ksm.vessel((0.36, -0.13, 1.60), 0.085, 0.055, 0.072, 0.045, (232, 228, 214), (210, 198, 178), texture=PAINT_T)
kshelf.occupies((-0.56, -0.26, 1.44), (0.56, 0.0, 1.84))
ksm.make()

# Small kitchen pedal bin
kbin = sets.Set(p, 'pedal bin', (X1 - 0.28, 4.78, F), 270, 65)
kbin.mesh.rod((0, 0, 0), (0, 0, 0.44), 0.15, STEEL, (162, 166, 162), sides=10)
kbin.mesh.rod((0, 0, 0.44), (0, 0, 0.48), 0.155, STEEL, (88, 92, 90), sides=10)
kbin.mesh.solid((-0.15, -0.15, 0), (0.15, 0.15, 0.48))
kbin.occupies((-0.15, -0.15, 0), (0.15, 0.15, 0.48))
kbin.mesh.make()

# 1992 Calendar on east wall above bin / beside cooker
cal_s = sets.Set(p, 'calendar', (X1 - 0.008, 4.65, F), 180, 66)
cal_s.mesh.face([(-0.24, -0.015, 1.38), (0.24, -0.015, 1.38), (0.24, -0.015, 1.86), (-0.24, -0.015, 1.86)],
                (0, -1, 0), CAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
cal_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- SE wash nook (basin w/ taps, mirror, 2 towels, toilet)
sets.bathroom(p, (X1, 2.78, F), 180, width=1.68 if False else 1.80, mirror='cabinet', basin=2523, tiles=None, towel=(108, 146, 134), seed=70)

# ---------------------------------------------------------------------------------------------------- doormat & NAKED BULBS!
dm_s = sets.Set(p, 'doormat', (0, 0, 0), 270, 80)
dm_s.mesh.face([(-0.46, 7.66, F + 0.006), (0.46, 7.66, F + 0.006), (0.46, 8.32, F + 0.006), (-0.46, 8.32, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
dm_s.mesh.make()

# Two naked hanging bulbs (real game bulb model 2074 with glow cone — zero kb_lightshade!)
sets.ceiling_lamps(p, (0.65, 5.45, F), 270, H - F, rows=1, columns=1, style='bulb', seed=90)
sets.ceiling_lamps(p, (-1.65, 3.05, F), 270, H - F, rows=1, columns=1, style='bulb', seed=91)

# ---------------------------------------------------------------------------------------------------- TV audio (proposed WCTR, by hand)
pass  # the television is silent

# ---------------------------------------------------------------------------------------------------- life.Home: TWO taxi drivers sharing one bed in shifts!
h = life.Home(p)
h.point('street', 5.80, 11.40, -2.63)          # bottom of east stoop stairs before pavement
h.point('stairs_bot', 5.20, 9.80, -2.63)
h.point('stairs_top', 2.40, 9.80, -1.25)
h.point('stoop', 0.00, 9.80, -1.25)
h.point('door_in', 0.00, 7.80, F)
h.point('hall', 0.05, 6.20, F)
h.point('hall_n', 0.05, 7.28, F)
h.point('table_w', 0.16, TY, F)
h.point('table_e', 1.88, TY, F)
h.point('center', 0.05, 4.28, F)
h.point('center_s', 0.05, 3.96, F)
h.point('tv_wait', -1.80, TV_Y, F)
h.point('bed_side', -1.80, 4.28, F)
h.point('kitchen', 1.95, 5.55, F)
h.point('sink', 1.95, 7.25, F)
h.point('kitch_s', 1.95, 3.96, F)

h.link('street', 'stairs_bot', 'stairs_top', 'stoop', 'door_in', 'hall_n', 'hall', 'table_w', 'center', 'bed_side', 'tv_wait')
h.link('center', 'center_s', 'kitch_s', 'kitchen', 'table_e')
h.link('kitchen', 'sink')

# Spots for the two shift-sharing taxi drivers
h.spot('bed', 'bed_side', (-1.85, 3.15), (0, 1), 'sleep_left', F, up=0.02)
h.spot('coffee_w', 'table_w', (0.28, TY), (1, 0), 'stand', F)
h.spot('map_e', 'table_e', (1.74, TY), (-1, 0), 'talk', F)
h.spot('tv', 'tv_wait', (ARM_X + 0.02, ARM_Y), (-1, 0), 'lounge', F, up=0.06)
h.spot('wash', 'sink', (2.10, 7.45), (0, 1), 'wash', F)
h.spot('cook', 'kitchen', (2.35, 5.55), (1, 0), 'stand', F)

# Out of sight around the east side of the building
h.away(9.40, 11.40, -2.63)
h.away_during('FINALEC')

# Driver 1 (261 WMYCD1): day shift 07:00-17:00
h.person(261, 'man', {0: 'bed', 6: 'coffee_w', 7: 'out', 17: 'coffee_w', 18: 'wash', 19: 'tv', 22: 'bed'})
# Driver 2 (262 BMOCD): night shift 19:00-07:00 (sleeps in the SAME bed 08:00-15:00!)
h.person(262, 'man', {0: 'out', 7: 'map_e', 8: 'bed', 15: 'wash', 16: 'tv', 17: 'map_e', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- openings, goals & zone
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.2), *local(X1, Y1, H + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TaxiFlatLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(0.0, 10.6, -1.25)
# Exact door leaf opening separated by the 3.5 cm solid steel mullions from sidelights & transom
# Depth spans 8.50..8.574 so the 5 cm door leaf sits inside its opening AND within 5 cm of recessed door plane (8.526)
p.opening((DOOR_X0, 8.50, F), (DOOR_X1, 8.574, DOOR_H), axis=1)
p.opening((BAY_X0, 8.50, F), (DOOR_X0 - 0.035, 8.574, BAY_Z1), axis=1)
p.opening((DOOR_X1 + 0.035, 8.50, F), (BAY_X1, 8.574, BAY_Z1), axis=1)
p.opening((DOOR_X0, 8.50, DOOR_H + 0.04), (DOOR_X1, 8.574, BAY_Z1), axis=1)
p.opening((WIN_W[0], Y1, WIN_SILL), (WIN_W[1], 8.961, WIN_HEAD), axis=1)
p.opening((WIN_E[0], Y1, WIN_SILL), (WIN_E[1], 8.961, WIN_HEAD), axis=1)

# Both north windows terminate flush with the outer facade (y = 8.922); frame_ends hits the
# building's recessed entrance plane (lasmulap5 at y = 8.526, 39.6 cm inward) within its 0.4 m side margin.
p.explain('ends 39.6 cm from the outer wall',
          'both north windows end flush at the outer facade (y=8.922); the 39.6 cm plane is the building\'s own recessed entrance door (y=8.526) within the 0.4 m side margin')

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (0.0, 7.60),
    'coat hooks': (-2.60, 6.85),
    'shift bench': (-2.05, 7.55),
    'kitchen table north': (TX, TY + 1.50),
    'kitchen table west': (0.05, TY),
    'kitchen sink': (2.10, 7.30),
    'cooker': (2.25, 5.55),
    'tv armchair': (-0.05, TV_Y),
    'shared bed': (-1.80, 4.30),
    'alarm clocks': (-2.45, 4.35),
    'wash nook': (2.25, 3.65),
}.items()}

EYES = [local(*q) for q in (
    (0.0, 7.45, F + 1.65), (0.0, 5.55, F + 1.65), (-2.1, 6.6, F + 1.65),
    (2.1, 6.7, F + 1.65), (2.2, 4.6, F + 1.65), (-1.4, 4.2, F + 1.65),
    (-0.2, 2.9, F + 1.65), (2.3, 3.2, F + 1.65), (0.9, 3.4, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.0, 19.5, 0.2), (0.0, 8.6, 0.0), (1280, 800), 56)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 5.2, 11.8), (0.0, 5.18, F), (1280, 800), 52, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((0.15, 7.95, F + 1.62), (-0.45, 3.25, F + 0.92), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.35, 2.35, F + 1.62), (0.55, 6.95, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    clocks_img = look((-1.35, 3.65, F + 1.48), (-3.32, 2.96, F + 1.24), (1280, 800), 60)
    clocks_img.save(os.path.join(folder, 'clocks.png'))
    table_img = look((0.05, 6.60, F + 1.52), (1.02, 5.55, F + 0.78), (1280, 800), 58)
    table_img.save(os.path.join(folder, 'table.png'))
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
