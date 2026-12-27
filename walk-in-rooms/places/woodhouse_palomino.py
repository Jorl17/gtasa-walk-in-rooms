"""Blue clapboard country house on the corner lot of sw_woodhaus04 in Palomino Creek (1992).

A warm, lived-in wooden cottage home for Clara (retired seamstress), Earl (her husband), and Ruth (visiting neighbor):
- Living room (south): horizontal pine walls, painted beadboard ceiling with a spinning wooden ceiling fan, worn pine plank
  floors, a cast-iron wood stove on a brick hearth pad directly below the roof stovepipe, stacked firewood, worn sofa,
  wooden rocking chair, woven country rug, quilt chest, bookcase, small country TV, and framed Palomino landscape photo.
- Kitchen & dining (middle): vintage muted sage-and-cream sheet linoleum floor, enamel farmhouse sink with chrome tap
  beneath the high-sill west window, painted sage wood cabinets, vintage fridge, cast-iron/enamel cookstove, pine pantry
  hutch stacked with mason canning jars, sunny pine dining table with three wooden chairs, wall calendar, and green-enamel
  saucer pendant lamps.
- Bedroom & sewing corner (north): honey pine plank floor, custom double bed dressed in a hand-stitched patchwork quilt
  framed symmetrically between the two north windows, low pine nightstands with enamel lamp, chest of drawers, wooden
  quilt rack with a second patchwork quilt, and a vintage treadle sewing machine corner with fabric bolts and button jars.

Both real doors (front porch and back yard) and all twelve windows match the painted openings of sw_woodhaus04.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('WoodHousePalomino', 'sw_woodhaus04', (2441, -6), 101820, shared=True)
B = p.building


def local(*q):
    return np.asarray(p.world(q)[0], float)


# Frame of sw_woodhaus04 (rotated 90 deg CCW from world):
#   local +x = world +y (North)    local -x = world -y (South, front porch)
#   local +y = world -x (West)     local -y = world +x (East, side street)
# Blue house exterior shell: x = -4.852..10.148 (15.00 m), y = -7.797..-1.797 (6.00 m)
# Porch decks (front & back): z = -0.844; lawn/yard: z = -1.539..-2.039
F, H = -0.80, 1.58                 # 5.4 cm over the porch deck (-0.844); 2.37 m ceiling (roof at inner walls is 1.71 m)
X0, X1 = -4.67, 9.97               # inner faces of south (front porch) and north walls (14.64 m long)
Y0, Y1 = -7.62, -1.97              # inner faces of east (street) and west (back yard) walls (5.65 m wide)

# Interior partition x-coordinates (each 0.12 m thick)
P1_A, P1_B = 1.19, 1.31            # Living room <-> Kitchen (clears W_E2 end 1.148 and back door start 1.352)
P2_A, P2_B = 6.14, 6.26            # Kitchen <-> Bedroom & Sewing (solid wall between x=5.02 and x=7.37)

# Archways between rooms (generous clear openings: a0, a1, z0, z1)
ARCH1 = (-6.35, -4.95, F, F + 2.04)   # 1.40 m wide opening from living room into kitchen
ARCH2 = (-5.00, -3.70, F, F + 2.04)   # 1.30 m wide opening from kitchen into bedroom/sewing

# Exact painted door openings from sw_woodhaus04 (comptdoor2):
#   Front porch door: x = -4.75, y = -7.492..-6.492, z = -0.844..1.188
#   Back yard door:   y = -1.891, x = 1.352..2.352,  z = -0.844..1.188
# Note: front porch corner post collision box 16 covers y = -7.844..-7.444, so shift 0.95 m leaf inside raw opening!
DOOR_F_RAW = (-7.492, -6.492, -0.844, 1.188)
DOOR_F_LEAF = (-7.455, -6.505, -0.844, -0.844 + 1.92)   # panel_low 0.95 x 1.92, strictly inside raw opening

DOOR_B_RAW = (1.352, 2.352, -0.844, 1.188)
DOOR_B_LEAF = (1.377, 2.327, -0.844, -0.844 + 1.92)     # panel_low 0.95 x 1.92, centered

# Exact painted windows from sw_woodhaus04 (sw_wind09):
# (a0, a1, z0, z1) along the wall's tangential axis
FRONT_WINS = ((-6.250, -4.789, -0.172, 1.188), (-3.375, -2.688, -0.172, 1.188))   # x = -4.852
NORTH_WINS = ((-6.578, -5.922, -0.172, 1.188), (-3.836, -3.156, -0.172, 1.188))   # x = 10.148
EAST_WINS = (                                                                       # y = -7.797
    (-3.695, -2.031, -0.172, 1.188),
    (-0.617,  1.148, -0.172, 1.188),
    ( 4.266,  5.016, -0.172, 1.188),
    ( 7.367,  8.164, -0.172, 1.188),
)
WEST_WINS = (                                                                       # y = -1.797
    (-2.453, -1.773, -0.172, 1.188),
    (-0.922,  0.547, -0.172, 1.188),
    ( 4.266,  5.016,  0.320, 1.188),   # high sill above kitchen sink!
    ( 7.367,  8.164,  0.320, 1.188),   # high sill above sewing table!
)

# ---------------------------------------------------------------------------------------------------- textures
rng = np.random.RandomState(1992)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# 1. Warm matte tintable paint
paint_arr = np.clip(rng.normal(240, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT = p.texture('wh_paint', Image.fromarray(paint_arr), plain=True)

# 2. Horizontal knotty pine wall boards (warm honey-amber, worn patina, subtle knots & plank grooves)
pine = np.zeros((256, 256, 3), dtype=float)
r_pine = np.random.RandomState(201)
rows_per_board = 32
for bi in range(8):
    y0, y1 = bi * rows_per_board, (bi + 1) * rows_per_board
    base = np.array([186, 134, 80], float) + r_pine.uniform(-14, 14, 3)
    pine[y0:y1, :] = base
    # horizontal grain streaks
    for r in range(y0, y1):
        wave = math.sin(r * 0.45 + bi * 1.7) * 5.0 + r_pine.uniform(-3.0, 3.0)
        pine[r, :] += wave
    # subtle tongue-and-groove seam
    pine[y0:y0 + 2, :] -= 46
    pine[y0 + 2:y0 + 3, :] += 10
    # occasional dark pine knot
    for _ in range(r_pine.randint(1, 3)):
        kx, ky = r_pine.randint(18, 238), r_pine.randint(y0 + 8, y1 - 8)
        yy, xx = np.ogrid[y0:y1, 0:256]
        dist = np.sqrt(((xx - kx) * 0.7) ** 2 + ((yy - ky) * 1.6) ** 2)
        knot = np.clip(1.0 - dist / r_pine.uniform(5.0, 9.0), 0, 1)
        pine[y0:y1, :] -= knot[..., None] * np.array([58, 44, 28])
pine += r_pine.normal(0, 3.5, pine.shape)
PINE_T = p.texture('wh_pine', Image.fromarray(np.clip(pine, 0, 255).astype(np.uint8)), plain=True)

# 3. Painted buttermilk/cream beadboard ceiling planks
ceil = np.zeros((128, 128, 3), dtype=float)
r_ceil = np.random.RandomState(202)
for bi in range(8):
    y0, y1 = bi * 16, (bi + 1) * 16
    ceil[y0:y1, :] = np.array([228, 222, 206], float) + r_ceil.uniform(-4, 4)
    ceil[y0:y0 + 1, :] -= 30
    ceil[y0 + 1:y0 + 2, :] += 6
ceil += r_ceil.normal(0, 2.5, ceil.shape)
CEIL_T = p.texture('wh_ceil', Image.fromarray(np.clip(ceil, 0, 255).astype(np.uint8)), plain=True)

# 4. Worn honey-oak/pine wide plank floor (Living room & Bedroom/Sewing)
plank = np.zeros((256, 256, 3), dtype=float)
r_plk = np.random.RandomState(203)
for bi in range(8):
    x0, x1 = bi * 32, (bi + 1) * 32
    base = np.array([138, 96, 58], float) + np.array([r_plk.uniform(-16, 16), r_plk.uniform(-12, 12), r_plk.uniform(-8, 8)])
    plank[:, x0:x1] = base
    for c in range(x0, x1):
        plank[:, c] += math.sin(c * 0.5 + bi * 2.1) * 4.5 + r_plk.uniform(-2.5, 2.5)
    # end joints staggered
    jt = int((bi * 97 + 40) % 240)
    plank[jt:jt + 2, x0:x1] -= 36
    plank[:, x0:x0 + 2] -= 42
    # slight worn patina
plank += r_plk.normal(0, 4.0, plank.shape)
PLANK_T = p.texture('wh_plank', Image.fromarray(np.clip(plank, 0, 255).astype(np.uint8)), plain=True)

# 5. Vintage sage-and-cream speckled sheet linoleum (NOT checked!)
lino = np.zeros((256, 256, 3), dtype=float)
r_lino = np.random.RandomState(204)
lino[:, :] = (196, 192, 170)  # muted warm cream base
dl = ImageDraw.Draw(Image.fromarray(lino.astype(np.uint8)))
lino_img = Image.fromarray(lino.astype(np.uint8))
dl = ImageDraw.Draw(lino_img)
# Subtle woven linen / vintage medallion motif in dusty sage and warm ochre (no checkerboard!)
for gy in range(0, 256, 64):
    for gx in range(0, 256, 64):
        cx, cy = gx + 32, gy + 32
        dl.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), outline=(146, 158, 134), width=2)
        dl.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=(158, 166, 142))
        dl.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=(186, 156, 108))
lino_arr = np.asarray(lino_img, float)
# Fine terrazzo-like flecks
flecks = r_lino.rand(256, 256)
lino_arr[flecks > 0.94] -= np.array([28, 22, 24])
lino_arr[flecks < 0.05] += np.array([18, 18, 14])
lino_arr += r_lino.normal(0, 3.5, lino_arr.shape)
LINO_T = p.texture('wh_lino', Image.fromarray(np.clip(lino_arr, 0, 255).astype(np.uint8)), plain=True)

# 6. Hand-stitched patchwork quilts (warm faded barn-red, indigo, sage, cream & mustard)
def make_quilt(name, palette, seed):
    r_q = np.random.RandomState(seed)
    img = Image.new('RGB', (256, 256), palette[0])
    dq = ImageDraw.Draw(img)
    sz = 32
    for row in range(8):
        for col_i in range(8):
            c = palette[(row * 3 + col_i * 5 + (row ^ col_i)) % len(palette)]
            x0, y0 = col_i * sz, row * sz
            dq.rectangle((x0, y0, x0 + sz - 1, y0 + sz - 1), fill=c)
            # Inner diagonal diamond stitch or corner triangles for classic country quilt look
            c2 = palette[(row + col_i + 2) % len(palette)]
            if (row + col_i) % 2 == 0:
                dq.polygon([(x0 + 16, y0 + 5), (x0 + 27, y0 + 16), (x0 + 16, y0 + 27), (x0 + 5, y0 + 16)], fill=c2)
            # dashed stitch seams
            for t in range(2, sz, 6):
                dq.point((x0 + t, y0 + 1), fill=(238, 232, 214))
                dq.point((x0 + 1, y0 + t), fill=(238, 232, 214))
    arr = np.asarray(img, float) + r_q.normal(0, 5.0, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


QUILT_BED_T = make_quilt('wh_quilt', [
    (216, 206, 184),  # cream muslin
    (152, 66, 56),    # faded barn red
    (82, 108, 128),   # country indigo
    (112, 134, 104),  # sage green
    (194, 152, 82),   # warm mustard
], 205)

QUILT_RACK_T = make_quilt('wh_quilt2', [
    (68, 92, 122),    # faded denim blue
    (216, 206, 184),  # warm cream
    (152, 68, 56),    # faded barn red
    (102, 128, 96),   # sage green
    (184, 140, 74),   # warm ochre
], 206)

# 7. Woven country striped rug (faded indigo, cream, cranberry, sage — NOT dirt!)
rug = Image.new('RGB', (256, 256), (72, 92, 114))
dr = ImageDraw.Draw(rug)
stripes = [
    (0, 14, (148, 62, 54)), (14, 24, (218, 208, 186)), (24, 34, (72, 92, 114)),
    (34, 42, (112, 132, 106)), (42, 60, (214, 202, 178)), (60, 70, (148, 62, 54)),
    (70, 96, (72, 92, 114)), (96, 104, (192, 154, 92)), (104, 152, (212, 200, 176)),
    (152, 160, (192, 154, 92)), (160, 186, (72, 92, 114)), (186, 196, (148, 62, 54)),
    (196, 214, (214, 202, 178)), (214, 222, (112, 132, 106)), (222, 232, (72, 92, 114)),
    (232, 242, (218, 208, 186)), (242, 256, (148, 62, 54)),
]
for y0, y1, col_s in stripes:
    dr.rectangle((0, y0, 255, y1), fill=col_s)
dr.rectangle((6, 6, 249, 249), outline=(218, 208, 186), width=4)
rug_arr = np.asarray(rug, float)
# subtle woven texture
rug_arr[::2, :, :] -= 6
rug_arr[:, ::3, :] -= 5
rug_arr += np.random.RandomState(207).normal(0, 4.0, rug_arr.shape)
RUG_T = p.texture('wh_rug', Image.fromarray(np.clip(rug_arr, 0, 255).astype(np.uint8)), plain=True)

# 8. Hearth brick
brick = Image.new('RGB', (128, 128), (118, 110, 98))
db = ImageDraw.Draw(brick)
r_b = np.random.RandomState(208)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for c_i in range(-1, 5):
        x0 = c_i * 32 + off
        c = (int(128 + r_b.randint(-14, 14)), int(74 + r_b.randint(-10, 10)), int(56 + r_b.randint(-8, 8)))
        db.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
b_arr = np.asarray(brick, float) + r_b.normal(0, 5, (128, 128, 1))
BRICK_T = p.texture('wh_brick', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# 9. Soft woven cotton curtain fabric
curt = np.zeros((128, 128, 3), dtype=float)
curt[:, :] = (232, 224, 202)
curt[::4, :] -= 8
curt[:, ::4] -= 6
for x in range(0, 128, 32):
    curt[:, x:x + 2] = (176, 186, 174)
CURT_T = p.texture('wh_curtain', Image.fromarray(np.clip(curt, 0, 255).astype(np.uint8)), plain=True)

# 10. Ribbed woven doormat
mat = Image.new('RGB', (64, 64), (104, 82, 60))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(68, 52, 36))
MAT_T = p.texture('wh_mat', mat, plain=True)

# 11. Dedicated rich textures for dark walnut/oak, cast iron, green enamel, and cream enamel
def solid_tex(name, rgb, grain=0, seed=1):
    r_s = np.random.RandomState(seed)
    arr = np.full((64, 64, 3), rgb, dtype=float)
    if grain:
        for row in range(64):
            arr[row, :] += math.sin(row * 0.6) * grain + r_s.uniform(-grain * 0.4, grain * 0.4)
    arr += r_s.normal(0, 2.5, arr.shape)
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


OAK_T = solid_tex('wh_oak', (86, 56, 32), grain=6, seed=211)
IRON_T = solid_tex('wh_iron', (30, 32, 35), grain=1, seed=212)
ENAMEL_T = solid_tex('wh_enamel', (38, 86, 58), grain=0, seed=213)
CREAM_T = solid_tex('wh_cream', (224, 214, 192), grain=0, seed=214)

# 12. 1992 Palomino Creek wall calendar
cal = Image.new('RGB', (256, 256), (240, 234, 218))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=(72, 104, 86))
dc.text((128, 28), 'PALOMINO CREEK', font=font(20, 'georgiab'), fill=(242, 236, 218), anchor='mm')
dc.text((128, 54), 'OCTOBER 1992', font=font(17, 'arialbd'), fill=(236, 212, 134), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(14, 'arialbd'), fill=(156, 62, 50) if i == 0 else (64, 88, 72), anchor='mm')
dc.line((10, 106, 246, 106), fill=(180, 172, 156), width=2)
day = 1  # October 1992 started on Thursday (index 4)
for r in range(5):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 126 + r * 24
        if day == 17:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(156, 62, 50), width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=(48, 38, 30), anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=(92, 62, 38), width=4)
CAL_T = p.texture('wh_calendar', cal)

# Palette colours
TRIM = (224, 216, 196)          # painted buttermilk wood trim
OAK_DARK = (98, 66, 40)         # dark walnut/oak furniture
PINE_LIGHT = (214, 178, 128)    # light pine tabletops / shelves
SAGE_CAB = (118, 138, 114)      # worn country sage kitchen cabinets
SAGE_DARK = (86, 106, 84)
ENAMEL_GRN = (56, 98, 72)       # vintage forest-green enamel lamps
ENAMEL_CREAM = (232, 224, 204)  # speckled cream enamelware
IRON = (42, 44, 46)             # cast-iron stove & treadle
BRASS = (188, 150, 76)          # aged brass sockets & knobs
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- shell & walls
shell = sets.Set(p, 'shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def pine_wall(axis, at, a0, a1, facing, holes=(), trim_top=True, trim_bot=True):
    """Full-height horizontal pine board wall with buttermilk skirting and cornice trim."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, hh: (at, u, hh) if axis == 0 else (u, at, hh)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PINE_T, (244, 232, 214), 1.4)
            z = max(z, g1)
    # Skirting board and ceiling cornice trim
    bands = []
    if trim_bot:
        bands.append((F, F + 0.11, TRIM, 0.022))
    if trim_top:
        bands.append((H - 0.075, H, TRIM, 0.024))
    for z0, z1, col_t, thick in bands:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col_t)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.10):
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


# Floors: honey pine planks in living room & bedroom/sewing, vintage sage-cream linoleum in kitchen!
flat(X0, Y0, P1_A, Y1, F, True, PLANK_T, 1.3)       # Living room planks
flat(P1_A, Y0, P2_B, Y1, F, True, LINO_T, 1.1)      # Kitchen linoleum (extends cleanly under partitions)
flat(P2_B, Y0, X1, Y1, F, True, PLANK_T, 1.3)       # Bedroom & sewing planks
# Door threshold extensions out to the exterior wall face so zero gap/slit shows
flat(-4.94, DOOR_F_RAW[0], X0, DOOR_F_RAW[1], F, True, PLANK_T, 1.3)
flat(DOOR_B_RAW[0], Y1, DOOR_B_RAW[1], -1.78, F, True, LINO_T, 1.1)
# Solid wooden doorsill plates bridging porch deck (-0.844) and room floor (F=-0.82)
# Extended slightly outside the cut opening (-4.94) to seal the hairline seam under the front door
m.box((-4.94, DOOR_F_RAW[0], -0.855), (X0 + 0.01, DOOR_F_RAW[1], F - 0.002), OAK_T, (255, 255, 255))
m.box((DOOR_B_RAW[0], Y1 - 0.01, -0.855), (DOOR_B_RAW[1], -1.78, F - 0.002), OAK_T, (255, 255, 255))
# Solid floor slab below room
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.14), (X1 + 0.18, Y1 + 0.18, F))

# Painted buttermilk beadboard ceiling across the whole cottage + painted beam trim under partitions
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.4, light=1.18)
# Subtle painted ceiling beams across the living room for cottage warmth
for bx in (-3.15, -1.75, -0.35, 3.70, 8.10):
    m.box((bx - 0.055, Y0, H - 0.07), (bx + 0.055, Y1, H), CREAM_T, (240, 236, 224))

# Outer wall openings
front_holes = [(DOOR_F_RAW[0], DOOR_F_RAW[1], F, DOOR_F_RAW[3])] + list(FRONT_WINS)
north_holes = list(NORTH_WINS)
east_holes = list(EAST_WINS)
west_holes = [(DOOR_B_RAW[0], DOOR_B_RAW[1], F, DOOR_B_RAW[3])] + list(WEST_WINS)

pine_wall(0, X0, Y0, Y1, 1, front_holes)
pine_wall(0, X1, Y0, Y1, -1, north_holes)
pine_wall(1, Y0, X0, X1, 1, east_holes)
pine_wall(1, Y1, X0, X1, -1, west_holes)

solid_wall(0, X0, Y0, Y1, -1, front_holes, thick=0.14)
solid_wall(0, X1, Y0, Y1, 1, north_holes, thick=0.14)
solid_wall(1, Y0, X0, X1, -1, east_holes, thick=0.14)
solid_wall(1, Y1, X0, X1, 1, west_holes, thick=0.14)

# Interior partition 1 (Living room <-> Kitchen at x = 1.19..1.31) with wide cased archway ARCH1
pine_wall(0, P1_A, Y0, Y1, -1, [ARCH1])
pine_wall(0, P1_B, Y0, Y1, 1, [ARCH1])
# Archway jamb & header casing
m.box((P1_A - 0.015, ARCH1[0] - 0.04, F), (P1_B + 0.015, ARCH1[0] + 0.02, ARCH1[3] + 0.05), PAINT, TRIM, solid=True)
m.box((P1_A - 0.015, ARCH1[1] - 0.02, F), (P1_B + 0.015, ARCH1[1] + 0.04, ARCH1[3] + 0.05), PAINT, TRIM, solid=True)
m.box((P1_A - 0.015, ARCH1[0] - 0.04, ARCH1[3]), (P1_B + 0.015, ARCH1[1] + 0.04, ARCH1[3] + 0.055), PAINT, TRIM, solid=True)
# Solid partition pieces around ARCH1
m.solid((P1_A, Y0, F), (P1_B, ARCH1[0], H))
m.solid((P1_A, ARCH1[1], F), (P1_B, Y1, H))
m.solid((P1_A, ARCH1[0], ARCH1[3]), (P1_B, ARCH1[1], H))

# Interior partition 2 (Kitchen <-> Bedroom & Sewing at x = 6.14..6.26) with wide cased archway ARCH2
pine_wall(0, P2_A, Y0, Y1, -1, [ARCH2])
pine_wall(0, P2_B, Y0, Y1, 1, [ARCH2])
m.box((P2_A - 0.015, ARCH2[0] - 0.04, F), (P2_B + 0.015, ARCH2[0] + 0.02, ARCH2[3] + 0.05), PAINT, TRIM, solid=True)
m.box((P2_A - 0.015, ARCH2[1] - 0.02, F), (P2_B + 0.015, ARCH2[1] + 0.04, ARCH2[3] + 0.05), PAINT, TRIM, solid=True)
m.box((P2_A - 0.015, ARCH2[0] - 0.04, ARCH2[3]), (P2_B + 0.015, ARCH2[1] + 0.04, ARCH2[3] + 0.055), PAINT, TRIM, solid=True)
m.solid((P2_A, Y0, F), (P2_B, ARCH2[0], H))
m.solid((P2_A, ARCH2[1], F), (P2_B, Y1, H))
m.solid((P2_A, ARCH2[0], ARCH2[3]), (P2_B, ARCH2[1], H))

# Floor transition threshold strips between plank and linoleum under archways
m.box((P1_A, ARCH1[0], F), (P1_B, ARCH1[1], F + 0.010), PAINT, OAK_DARK)
m.box((P2_A, ARCH2[0], F), (P2_B, ARCH2[1], F + 0.010), PAINT, OAK_DARK)

shell.mesh.make()

# ---------------------------------------------------------------------------------------------------- windows, curtains & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, facing, curtains=True):
    def box(u0, u1, w0, w1, deep=0.032, at=pane_at, colour=TRIM):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, colour)

    box(a0, a1, z0, z0 + 0.04)
    box(a0, a1, z1 - 0.04, z1)
    box(a0, a0 + 0.04, z0, z1)
    box(a1 - 0.04, a1, z0, z1)
    # horizontal meeting rail like sw_wind09 outside
    mid_z = z1 - 0.36 * (z1 - z0)
    box(a0, a1, mid_z - 0.02, mid_z + 0.02, deep=0.025)
    if a1 - a0 > 1.1:
        mid_u = (a0 + a1) / 2
        box(mid_u - 0.02, mid_u + 0.02, z0, z1, deep=0.025)

    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    glass.mesh.face(q, normal, 'a51_glass', (218, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Interior wooden windowsill + side trim casing
    s_lo, s_hi = [0, 0, z0 - 0.035], [0, 0, z0 + 0.012]
    s_lo[axis], s_hi[axis] = sorted((inner, inner + 0.08 * facing))
    s_lo[1 - axis], s_hi[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(s_lo, s_hi, PAINT, TRIM)

    # Simple fitted cotton valance and narrow side drapes (never blocking the view!)
    if curtains:
        c_at = inner + 0.065 * facing
        # wooden curtain rod
        r_lo, r_hi = [0, 0, z1 + 0.06], [0, 0, z1 + 0.085]
        r_lo[axis], r_hi[axis] = sorted((c_at - 0.012, c_at + 0.012))
        r_lo[1 - axis], r_hi[1 - axis] = a0 - 0.14, a1 + 0.14
        frames.mesh.box(r_lo, r_hi, PAINT, OAK_DARK)
        # valance across top
        v_lo, v_hi = [0, 0, z1 - 0.18], [0, 0, z1 + 0.06]
        v_lo[axis], v_hi[axis] = sorted((c_at - 0.018, c_at + 0.018))
        v_lo[1 - axis], v_hi[1 - axis] = a0 - 0.08, a1 + 0.08
        frames.mesh.box(v_lo, v_hi, CURT_T, (245, 240, 228))
        # narrow side panels only on wide windows
        if a1 - a0 > 1.0:
            pw = 0.20
            for u0, u1 in ((a0 - 0.10, a0 + pw - 0.06), (a1 - pw + 0.06, a1 + 0.10)):
                p_lo, p_hi = [0, 0, z0 - 0.04], [0, 0, z1 - 0.16]
                p_lo[axis], p_hi[axis] = sorted((c_at - 0.016, c_at + 0.016))
                p_lo[1 - axis], p_hi[1 - axis] = u0, u1
                frames.mesh.box(p_lo, p_hi, CURT_T, (240, 234, 220))


for a0, a1, z0, z1 in FRONT_WINS:
    build_window(0, a0, a1, z0, z1, -4.77, X0, 1)
for a0, a1, z0, z1 in NORTH_WINS:
    build_window(0, a0, a1, z0, z1, 10.07, X1, -1)
for a0, a1, z0, z1 in EAST_WINS:
    build_window(1, a0, a1, z0, z1, -7.72, Y0, 1)
for a0, a1, z0, z1 in WEST_WINS:
    build_window(1, a0, a1, z0, z1, -1.87, Y1, -1, curtains=(z0 < 0.1))

# Painted wooden jambs & transom head trim fitting panel_low (0.95 x 1.92) tightly inside comptdoor2 (1.00 x 2.032)
# Inset 1.5 cm from exterior/interior wall planes (zero z-fight) and overlapping the door leaf edges cleanly!
frames.mesh.box((-4.835, DOOR_F_RAW[0], -0.844), (X0 - 0.015, DOOR_F_LEAF[0] + 0.028, DOOR_F_RAW[3]), CREAM_T, (248, 244, 234), solid=True)
frames.mesh.box((-4.835, DOOR_F_LEAF[1] - 0.028, -0.844), (X0 - 0.015, DOOR_F_RAW[1], DOOR_F_RAW[3]), CREAM_T, (248, 244, 234), solid=True)
frames.mesh.box((-4.835, DOOR_F_RAW[0], DOOR_F_LEAF[3] - 0.028), (X0 - 0.015, DOOR_F_RAW[1], DOOR_F_RAW[3]), CREAM_T, (248, 244, 234), solid=True)
# Back yard door (leaf x = 1.377..2.327, z = -0.844..1.076)
frames.mesh.box((DOOR_B_RAW[0], Y1 + 0.015, -0.844), (DOOR_B_LEAF[0] + 0.028, -1.815, DOOR_B_RAW[3]), CREAM_T, (248, 244, 234), solid=True)
frames.mesh.box((DOOR_B_LEAF[1] - 0.028, Y1 + 0.015, -0.844), (DOOR_B_RAW[1], -1.815, DOOR_B_RAW[3]), CREAM_T, (248, 244, 234), solid=True)
frames.mesh.box((DOOR_B_RAW[0], Y1 + 0.015, DOOR_B_LEAF[3] - 0.028), (DOOR_B_RAW[1], -1.815, DOOR_B_RAW[3]), CREAM_T, (248, 244, 234), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging wooden doors (panel_low: 0.95 x 1.92, warm 4-panel brown wood, handles both sides)
# Front door: hinge at north edge (-6.49)? Leaf runs along +x rotated 90 -> +y, so hinge at (-4.75, -7.44) -> leaf -7.44..-6.49!
front_door = p.door('panel_low', (-4.75, DOOR_F_LEAF[0], -0.844), 90)
back_door = p.door('panel_low', (DOOR_B_LEAF[0], -1.891, -0.844), 0)

# ---------------------------------------------------------------------------------------------------- cut sw_woodhaus04
# Cut out the interior volume of the blue house and all 14 openings (2 doors + 12 windows).
ROOM_VIS = ((X0 - 0.02, Y0 - 0.02, F - 0.05), (X1 + 0.02, Y1 + 0.02, 1.56))
ROOM_COL = ((X0 - 0.02, Y0 - 0.02, -1.53), (X1 + 0.02, Y1 + 0.02, 1.56))

vis_holes = [
    ((-4.90, DOOR_F_RAW[0], DOOR_F_RAW[2]), (X0 + 0.02, DOOR_F_RAW[1], DOOR_F_RAW[3])),
    ((DOOR_B_RAW[0], Y1 - 0.02, DOOR_B_RAW[2]), (DOOR_B_RAW[1], -1.75, DOOR_B_RAW[3])),
]
vis_holes += [((-4.90, a0, z0), (X0 + 0.02, a1, z1)) for a0, a1, z0, z1 in FRONT_WINS]
vis_holes += [((X1 - 0.02, a0, z0), (10.20, a1, z1)) for a0, a1, z0, z1 in NORTH_WINS]
vis_holes += [((a0, -7.85, z0), (a1, Y0 + 0.02, z1)) for a0, a1, z0, z1 in EAST_WINS]
vis_holes += [((a0, Y1 - 0.02, z0), (a1, -1.75, z1)) for a0, a1, z0, z1 in WEST_WINS]

col_holes = [
    ((-4.95, DOOR_F_RAW[0], DOOR_F_RAW[2] - 0.02), (X0 + 0.02, DOOR_F_RAW[1], DOOR_F_RAW[3] + 0.02)),
    ((DOOR_B_RAW[0], Y1 - 0.02, DOOR_B_RAW[2] - 0.02), (DOOR_B_RAW[1], -1.72, DOOR_B_RAW[3] + 0.02)),
] + vis_holes[2:]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_VIS, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Add solid reveals inside every cut opening with properly oriented UVs (no mirrored faces!)
def reveal_frame(low, high, depth_axis, texture='sw_barnwoodblu', uv=0.25):
    low, high = np.asarray(low, float), np.asarray(high, float)
    side = 1 - depth_axis
    v, t, uvs, nrm = [], [], [], []
    for axis, value, sign in ((side, low[side], 1), (side, high[side], -1), (2, high[2], -1), (2, low[2], 1)):
        others = [a for a in range(3) if a != axis]
        c = []
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
            q = np.empty(3)
            q[axis] = value
            q[others[0]], q[others[1]] = (low, high)[a][others[0]], (low, high)[b][others[1]]
            c.append(q)
        normal = np.zeros(3)
        normal[axis] = sign
        if np.cross(c[1] - c[0], c[2] - c[0])[axis] * sign < 0:
            c = c[::-1]
        base = len(v)
        v += c
        nrm += [normal] * 4
        # Ensure consistent UV winding (right-handed seen from face front)
        p_uv = [(q[others[0]] * uv, -q[others[1]] * uv) for q in c]
        du = np.array(p_uv[1]) - np.array(p_uv[0])
        dv = np.array(p_uv[2]) - np.array(p_uv[0])
        if du[0] * dv[1] - du[1] * dv[0] > 0:
            p_uv = [(-u, w) for u, w in p_uv]
        uvs += p_uv
        t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    v = np.array(v, float)
    day = np.full((len(v), 4), 210, np.uint8)
    night = np.full((len(v), 4), 160, np.uint8)
    day[:, 3] = night[:, 3] = 255
    return dff.Part(v, np.array(t), np.zeros(len(t), int), [dff.material(texture)],
                    np.array(uvs, float), np.array(nrm, float), day, night)


SIDING_TEX = 'sw_barnwoodblu'
parts.append(reveal_frame((-4.852, DOOR_F_RAW[0], DOOR_F_RAW[2]), (X0, DOOR_F_RAW[1], DOOR_F_RAW[3]), 0, SIDING_TEX))
parts.append(reveal_frame((DOOR_B_RAW[0], Y1, DOOR_B_RAW[2]), (DOOR_B_RAW[1], -1.797, DOOR_B_RAW[3]), 1, SIDING_TEX))
for a0, a1, z0, z1 in FRONT_WINS:
    parts.append(reveal_frame((-4.852, a0, z0), (X0, a1, z1), 0, SIDING_TEX))
for a0, a1, z0, z1 in NORTH_WINS:
    parts.append(reveal_frame((X1, a0, z0), (10.148, a1, z1), 0, SIDING_TEX))
for a0, a1, z0, z1 in EAST_WINS:
    parts.append(reveal_frame((a0, -7.797, z0), (a1, Y0, z1), 1, SIDING_TEX))
for a0, a1, z0, z1 in WEST_WINS:
    parts.append(reveal_frame((a0, Y1, z0), (a1, -1.797, z1), 1, SIDING_TEX))

solid = cut.collision(B.collision, *ROOM_COL, **p.in_building(B))
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
# sw_woodhaus04 appears 7 times on the map -> give our modified copy its own model number and Swap= line!
old_bldg = p.building
new_bldg = scene.Thing(old_bldg.name, old_bldg.archive, old_bldg.position, old_bldg.rows, parts, solid, old_bldg.number, old_bldg.quaternion)
p.model(new_bldg, name='ar_whp_haus')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_bldg.number, new_bldg.number, *old_bldg.position))
p.context[p.context.index(old_bldg)] = new_bldg
p.building = new_bldg
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def enamel_pendant(name, x, y, drop=0.42, shade_col=ENAMEL_GRN):
    """Flat-brimmed vintage enamel saucer pendant lamp (NOT cone-shaped!), brass socket & glowing bulb."""
    s = sets.Set(p, 'lamp ' + name, (x, y, H), 0, 1)
    lm = s.mesh
    lm.rod((0, 0, 0.0), (0, 0, -0.025), 0.06, PAINT, BRASS, sides=10)         # ceiling canopy
    lm.rod((0, 0, -0.025), (0, 0, -drop + 0.06), 0.010, IRON_T, (255, 255, 255), sides=6) # dark braided cord
    lm.rod((0, 0, -drop + 0.06), (0, 0, -drop + 0.02), 0.032, PAINT, BRASS, sides=8)  # brass socket
    # Wide flat saucer enamel brim (rich forest-green top, bright cream underside)
    lm.rod((0, 0, -drop + 0.02), (0, 0, -drop - 0.01), 0.21, ENAMEL_T, (255, 255, 255), sides=12, end_radius=0.22)
    lm.rod((0, 0, -drop - 0.012), (0, 0, -drop - 0.016), 0.20, CREAM_T, (255, 255, 255), sides=12)
    # Warm glowing bulb tucked under saucer
    lm.rod((0, 0, -drop - 0.016), (0, 0, -drop - 0.068), 0.036, PAINT, (255, 242, 188), sides=8)
    lm.make()


def enamel_table_lamp(name, x, y, z, shade_col=ENAMEL_GRN):
    """Warm vintage desk/table enamel lamp with brass stem & saucer dome."""
    s = sets.Set(p, 'tlamp ' + name, (x, y, z), 0, 2)
    lm = s.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.028), 0.075, PAINT, BRASS, sides=10)
    lm.rod((0, 0, 0.028), (0, 0, 0.28), 0.016, PAINT, BRASS, sides=8)
    lm.rod((0, 0, 0.26), (0, 0, 0.30), 0.135, ENAMEL_T, (255, 255, 255), sides=12, end_radius=0.145)
    lm.rod((0, 0, 0.24), (0, 0, 0.26), 0.030, PAINT, (255, 242, 190), sides=8)
    lm.make()


def mason_jar(mesh, cx, cy, z, h=0.15, r=0.044, fill=(198, 128, 48)):
    """A glass-like canning jar with tinted contents and a zinc lid."""
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.80), r, PAINT, fill, sides=8)
    mesh.rod((cx, cy, z + h * 0.80), (cx, cy, z + h * 0.90), r * 0.88, PAINT, (226, 230, 224), sides=8)
    mesh.rod((cx, cy, z + h * 0.90), (cx, cy, z + h), r * 0.78, STEEL, (186, 190, 186), sides=8)


# ---------------------------------------------------------------------------------------------------- spinning wooden ceiling fan
# Origin MUST be directly on the z rotation axis for moving.turn()
fan_s = sets.Set(p, 'fan blades', (0, 0, 0), 0, 0)
fm = fan_s.mesh
fm.rod((0, 0, -0.10), (0, 0, 0.02), 0.145, PAINT, OAK_DARK, sides=12)            # walnut motor housing
fm.rod((0, 0, -0.13), (0, 0, -0.10), 0.095, PAINT, BRASS, sides=10)             # brass collar
fm.rod((0, 0, -0.22), (0, 0, -0.13), 0.088, PAINT, (255, 242, 198), sides=10)  # warm glass light globe
for i in range(4):
    a = math.radians(i * 90)
    ca, sa = math.cos(a), math.sin(a)
    # brass blade bracket + beveled warm pine wood blade
    p_in, p_out = 0.13, 0.68
    hw = 0.072
    pts = [
        (p_in * ca - hw * 0.65 * sa, p_in * sa + hw * 0.65 * ca, -0.05),
        (p_out * ca - hw * sa,       p_out * sa + hw * ca,       -0.05),
        (p_out * ca + hw * sa,       p_out * sa - hw * ca,       -0.05),
        (p_in * ca + hw * 0.65 * sa, p_in * sa - hw * 0.65 * ca, -0.05),
    ]
    pts_top = [(px, py, pz + 0.018) for px, py, pz in pts]
    fm.face(pts_top, (0, 0, 1), PINE_T, (186, 134, 80), 0.8)
    fm.face(list(reversed(pts)), (0, 0, -1), PINE_T, (168, 118, 68), 0.8)
    for k in range(4):
        k2 = (k + 1) % 4
        fm.face([pts[k], pts[k2], pts_top[k2], pts_top[k]], (0, 0, 0), PAINT, OAK_DARK, 1.0)
    fm.rod((0.12 * ca, 0.12 * sa, -0.04), (0.24 * ca, 0.24 * sa, -0.04), 0.014, PAINT, BRASS, sides=6)

fan_parts = [fm.part()]
fan_thing = p.make(fan_parts, (-1.75, -4.60, H - 0.16), name='ar_whp_fan')
moving.turn(p, fan_thing, 'z', 150, hours=(7, 23))

# Static downrod & ceiling canopy connecting ceiling H to fan motor
rod_s = sets.Set(p, 'fan mount', (-1.75, -4.60, H), 0, 0)
rod_s.mesh.rod((0, 0, 0.0), (0, 0, -0.03), 0.075, PAINT, BRASS, sides=10)
rod_s.mesh.rod((0, 0, -0.03), (0, 0, -0.17), 0.018, PAINT, BRASS, sides=8)
rod_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- LIVING ROOM (x = -4.67..1.19)
# Woven country rug
rugs = sets.Set(p, 'rugs', (0, 0, 0), 270, 0)
rugs.mesh.face([(-3.25, -5.25, F + 0.006), (-0.45, -5.25, F + 0.006),
                (-0.45, -2.55, F + 0.006), (-3.25, -2.55, F + 0.006)],
               (0, 0, 1), RUG_T, fit=True)
# Bedroom braided rug flanking the bed
rugs.mesh.face([(7.25, -6.30, F + 0.006), (9.45, -6.30, F + 0.006),
                (9.45, -3.55, F + 0.006), (7.25, -3.55, F + 0.006)],
               (0, 0, 1), RUG_T, fit=True)
# Entry doormats (front porch door & back yard door)
rugs.mesh.face([(-4.60, -7.38, F + 0.006), (-3.95, -7.38, F + 0.006),
                (-3.95, -6.54, F + 0.006), (-4.60, -6.54, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.face([(1.42, -2.55, F + 0.006), (2.28, -2.55, F + 0.006),
                (2.28, -2.02, F + 0.006), (1.42, -2.02, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.make()

# Cast-iron wood stove on raised brick hearth pad, directly aligned with roof stovepipe (y = -4.47)!
stove = sets.Set(p, 'parlor stove', (0, 0, 0), 270, 10)
sm = stove.mesh
# Brick hearth pad (x = 0.22..1.18, y = -5.06..-3.88, h = 0.05)
sm.box((0.22, -5.06, F), (1.18, -3.88, F + 0.05), BRICK_T, (226, 212, 198))
sm.box((0.20, -5.08, F), (1.18, -5.06, F + 0.055), IRON_T, (255, 255, 255))
sm.box((0.20, -3.88, F), (1.18, -3.86, F + 0.055), IRON_T, (255, 255, 255))
sm.box((0.20, -5.08, F), (0.22, -3.86, F + 0.055), IRON_T, (255, 255, 255))
# Cast-iron parlor stove body (x = 0.42..0.98, y = -4.82..-4.12)
SZ = F + 0.05
for lx in (0.46, 0.92):
    for ly in (-4.78, -4.16):
        sm.box((lx - 0.03, ly - 0.03, SZ), (lx + 0.03, ly + 0.03, SZ + 0.16), IRON_T, (255, 255, 255))  # cabriole legs
sm.box((0.36, -4.88, SZ + 0.16), (1.02, -4.06, SZ + 0.21), IRON_T, (255, 255, 255))                    # bottom lip
sm.box((0.40, -4.84, SZ + 0.21), (0.98, -4.10, SZ + 0.80), IRON_T, (240, 240, 240))                    # firebox
sm.box((0.36, -4.88, SZ + 0.80), (1.02, -4.06, SZ + 0.85), IRON_T, (255, 255, 255))                    # top plate
# Cast-iron front firebox doors facing South (-x) with glowing ember glass slit & brass handle
sm.box((0.38, -4.76, SZ + 0.30), (0.40, -4.18, SZ + 0.72), IRON_T, (210, 210, 210))
sm.box((0.37, -4.64, SZ + 0.42), (0.385, -4.30, SZ + 0.62), PAINT, (238, 122, 34), light=1.7)
sm.box((0.365, -4.48, SZ + 0.42), (0.388, -4.46, SZ + 0.62), IRON_T, (255, 255, 255))                  # mullion
sm.rod((0.35, -4.22, SZ + 0.52), (0.38, -4.22, SZ + 0.52), 0.015, PAINT, BRASS, sides=6)
# Copper tea kettle & cast-iron skillet resting on top of stove
sm.rod((0.58, -4.62, SZ + 0.85), (0.58, -4.62, SZ + 0.99), 0.088, PAINT, (186, 112, 62), sides=10, end_radius=0.068)
sm.rod((0.58, -4.62, SZ + 0.99), (0.58, -4.62, SZ + 1.02), 0.03, PAINT, (148, 84, 46), sides=8)
sm.rod((0.72, -4.28, SZ + 0.85), (0.72, -4.28, SZ + 0.895), 0.11, IRON_T, (255, 255, 255), sides=10)
sm.rod((0.61, -4.28, SZ + 0.88), (0.44, -4.28, SZ + 0.89), 0.012, IRON_T, (255, 255, 255), sides=6)
# Black iron flue stovepipe rising straight up through ceiling collar (angled slightly toward chimney line x=0.15)
sm.rod((0.84, -4.47, SZ + 0.85), (0.84, -4.47, SZ + 1.38), 0.075, IRON_T, (255, 255, 255), sides=10)
sm.rod((0.84, -4.47, SZ + 1.36), (0.28, -4.47, H - 0.02), 0.075, IRON_T, (255, 255, 255), sides=10)
sm.rod((0.28, -4.47, H - 0.04), (0.28, -4.47, H), 0.14, IRON_T, (255, 255, 255), sides=10)
# Firewood box stacked with split logs beside the hearth (west side, clear of bookcase 1742 at y=-3.41!)
sm.box((0.58, -3.84, F), (1.16, -3.46, F + 0.36), PINE_T, (152, 108, 66))
for ly, lz in ((-3.74, 0.14), (-3.57, 0.14), (-3.65, 0.27)):
    sm.rod((0.62, ly, F + lz), (1.12, ly, F + lz), 0.056, PINE_T, (132, 92, 56), sides=7)
# Subtle heat-shield sheet on wall behind stove
sm.box((P1_A - 0.02, -5.02, F + 0.05), (P1_A, -3.92, F + 1.32), STEEL, (92, 94, 96))
sm.solid((0.22, -5.06, F), (1.18, -3.88, F + 0.90))
sm.solid((0.58, -3.84, F), (1.16, -3.46, F + 0.40))
stove.occupies((0.22, -5.06, F), (1.18, -3.46, F + 1.32))
sm.make()

# Worn country sofa (1702 kb_couch06, 2.10 x 0.98, front -y -> facing=0 puts front at +x North toward the stove!)
prop(1702, -3.22, -3.85, 0)
# Wooden rocking chair (2096 cj_rockingchair, front -y -> facing=307 faces stove/coffee table!)
prop(2096, -0.75, -2.72, 307)
# Custom worn pine coffee table in front of sofa (with folded quilt throw, mug, open book & enamel pitcher)
ct = sets.Set(p, 'coffee table', (-1.75, -3.85, F), 270, 12)
cm = ct.mesh
cm.box((-0.55, -0.32, 0.41), (0.55, 0.32, 0.45), PINE_T, (206, 166, 118))
cm.box((-0.49, -0.26, 0.36), (0.49, 0.26, 0.41), OAK_T, (255, 255, 255))
for lx in (-0.49, 0.44):
    for ly in (-0.26, 0.21):
        cm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.41), OAK_T, (255, 255, 255))
# Folded quilt corner, teapot, stoneware book
cm.box((-0.42, -0.20, 0.45), (-0.08, 0.14, 0.515), QUILT_BED_T, (240, 232, 222), fit=True)
cm.box((0.08, -0.14, 0.45), (0.34, 0.06, 0.48), PAINT, (72, 102, 122))
cm.rod((0.28, 0.16, 0.45), (0.28, 0.16, 0.57), 0.062, CREAM_T, (255, 255, 255), sides=10, end_radius=0.05)
cm.solid((-0.55, -0.32, 0.0), (0.55, 0.32, 0.45))
ct.occupies((-0.55, -0.32, 0.0), (0.55, 0.32, 0.60))
cm.make()
sets.cup(p, (-1.62, -3.65, F + 0.45), 40, (148, 66, 54), mug=True, seed=3)

# Low pine quilt chest & enamel lamp under the south pier between W_F1 and W_F2 (below window sills!)
chest = sets.Set(p, 'quilt chest', (-4.38, -4.08, F), 270, 14)
chm = chest.mesh
chm.box((-0.24, -0.58, 0.0), (0.24, 0.58, 0.56), PINE_T, (186, 138, 86))
chm.box((-0.26, -0.60, 0.56), (0.26, 0.60, 0.60), PINE_T, (206, 158, 102))
chm.box((-0.25, -0.12, 0.46), (-0.23, 0.12, 0.52), PAINT, BRASS)  # brass clasp
# Neatly folded quilts stacked on top of chest
chm.box((-0.18, -0.44, 0.60), (0.18, -0.02, 0.71), QUILT_RACK_T, (242, 236, 224), fit=True)
chm.solid((-0.26, -0.60, 0.0), (0.26, 0.60, 0.60))
chest.occupies((-0.26, -0.60, 0.0), (0.26, 0.60, 0.75))
chm.make()
enamel_table_lamp('living_chest', -4.38, -3.72, F + 0.60, ENAMEL_GRN)

# Wooden bookcase (1742, 1.44 x 0.37 x 2.03, front -y) against solid west end of partition wall -> facing=180 faces -x South!
prop(1742, P1_A - 0.21, -2.69, 180)

# Corner wooden TV stand & vintage small TV (1748 low_tv_3, screen at -y) in south-west corner (clear of W_F2 & W_W1)
tvs = sets.Set(p, 'tv stand', (-4.28, -2.35, F), 270, 16)
tvm = tvs.mesh
tvm.box((-0.34, -0.34, 0.0), (0.34, 0.34, 0.56), PINE_T, (152, 108, 66))
tvm.box((-0.36, -0.36, 0.56), (0.36, 0.36, 0.60), PINE_T, (172, 126, 78))
tvm.solid((-0.36, -0.36, 0.0), (0.36, 0.36, 0.60))
tvs.occupies((-0.36, -0.36, 0.0), (0.36, 0.36, 0.65))
tvm.make()
# Front of 1748 is -y -> facing 304 turns -y toward sofa (+x, -y)!
prop(1748, -4.28, -2.35, 304, z=F + 0.60, collide=False)

# Potted houseplant in sunny living-room corner
prop(2253, -3.95, -5.85, 0)

# Framed countryside photo of Palomino trees & street on the bedroom partition wall (clear of stovepipe!)
sets.picture(p, (P2_B + 0.01, -6.20, F), 0,
             image=pictures.photo(local(10.0, 2.0, 2.5), local(28.0, 16.0, 1.5), (384, 256)),
             width=0.92, height=0.62, z=1.62, mount=0.03, frame=OAK_DARK)

# ---------------------------------------------------------------------------------------------------- KITCHEN & DINING (x = 1.31..6.14)
# Vintage fridge (2147 cj_kitch1_fridge, 0.97 x 0.84 x 1.80, front -y) along west wall -> facing=270 faces -y East!
prop(2147, 3.18, Y1 - 0.44, 270)

# Painted sage-green sink & prep cabinets along west wall (x = 3.78..6.04, y = -2.62..-1.97)
kcab = sets.Set(p, 'kitchen counter', (0, 0, 0), 270, 20)
km = kcab.mesh
# Base cabinet body + kickplate
km.box((3.78, -2.62, F + 0.08), (6.04, Y1, F + 0.86), PAINT, SAGE_CAB)
km.box((3.78, -2.60, F), (6.04, Y1, F + 0.08), PAINT, SAGE_DARK)
# Raised cabinet doors & brass knobs facing East (-y)
for dx in (4.06, 4.64, 5.20, 5.76):
    km.box((dx - 0.24, -2.635, F + 0.14), (dx + 0.24, -2.615, F + 0.79), PAINT, (132, 152, 128))
    km.rod((dx + 0.16, -2.65, F + 0.66), (dx + 0.16, -2.63, F + 0.66), 0.014, PAINT, BRASS, sides=6)
# Butcher-block pine countertop (leaves hole/recess for farmhouse sink right under W_W3 x=4.27..5.02!)
km.box((3.75, -2.66, F + 0.86), (6.06, Y1, F + 0.90), PINE_T, (216, 180, 130))
km.box((3.75, -2.04, F + 0.90), (6.06, Y1, F + 1.04), PINE_T, (206, 168, 118))  # low wood backsplash
# White enamel farmhouse sink bowl + drain right under window W_W3
km.box((4.34, -2.54, F + 0.895), (4.94, -2.10, F + 0.915), PAINT, (238, 236, 228))
km.box((4.40, -2.48, F + 0.912), (4.88, -2.16, F + 0.922), PAINT, (186, 190, 188))
km.rod((4.64, -2.32, F + 0.920), (4.64, -2.32, F + 0.926), 0.032, STEEL, (58, 60, 62), sides=8)
# Dish drainer, enamel pitcher & cutting board
km.box((5.10, -2.52, F + 0.90), (5.54, -2.14, F + 0.93), PAINT, (232, 228, 218))
km.box((3.84, -2.50, F + 0.90), (4.20, -2.14, F + 0.925), PINE_T, (194, 150, 98))
# Open pine wall shelf beside W_W3 (x = 5.10..6.04) stocked with mason canning jars!
km.box((5.10, -2.26, F + 1.48), (6.04, Y1, F + 1.52), PINE_T, (198, 156, 106))
km.box((5.10, -2.26, F + 1.84), (6.04, Y1, F + 1.88), PINE_T, (198, 156, 106))
for bx in (5.20, 5.94):
    km.box((bx - 0.02, -2.22, F + 1.38), (bx + 0.02, Y1, F + 1.48), PAINT, IRON)
    km.box((bx - 0.02, -2.22, F + 1.74), (bx + 0.02, Y1, F + 1.84), PAINT, IRON)
jar_colours = [(198, 134, 48), (156, 52, 46), (116, 146, 74), (192, 92, 54), (218, 186, 104), (96, 62, 108)]
for i, jx in enumerate((5.22, 5.38, 5.54, 5.70, 5.88)):
    mason_jar(km, jx, -2.12, F + 1.52, h=0.16, r=0.045, fill=jar_colours[i % len(jar_colours)])
    mason_jar(km, jx, -2.12, F + 1.88, h=0.14, r=0.042, fill=jar_colours[(i + 2) % len(jar_colours)])
# Two little mason jars on the high kitchen windowsill W_W3 (z = 0.32 + 0.012 = 0.332)
mason_jar(km, 4.44, -1.96, 0.332, h=0.13, r=0.038, fill=(198, 134, 48))
mason_jar(km, 4.86, -1.96, 0.332, h=0.12, r=0.036, fill=(116, 146, 74))

km.solid((3.75, -2.66, F), (6.06, Y1, F + 0.90))
kcab.occupies((3.75, -2.66, F), (6.06, Y1, F + 2.05))
km.make()
# Real chrome faucet pointing East (-y = 270) over the enamel sink
sets.tap(p, (4.64, -2.06, F + 0.90), 270, seed=21)

# Vintage cream-and-iron country cookstove on solid East wall (x = 2.00..2.84, y = -7.62..-6.94)
cook = sets.Set(p, 'cookstove', (0, 0, 0), 270, 22)
ck = cook.mesh
ck.box((2.00, Y0, F + 0.08), (2.84, -6.96, F + 0.88), CREAM_T, (255, 255, 255))
ck.box((2.00, Y0, F), (2.84, -6.96, F + 0.08), IRON_T, (255, 255, 255))
ck.box((1.98, Y0, F + 0.88), (2.86, -6.92, F + 0.92), IRON_T, (255, 255, 255))
# Raised enamel backguard with knobs and clock
ck.box((2.00, Y0, F + 0.92), (2.84, Y0 + 0.09, F + 1.18), CREAM_T, (255, 255, 255))
ck.box((2.32, Y0 + 0.09, F + 1.00), (2.52, Y0 + 0.11, F + 1.12), PAINT, (214, 210, 198))
for kx in (2.08, 2.18, 2.66, 2.76):
    ck.rod((kx, Y0 + 0.09, F + 1.05), (kx, Y0 + 0.13, F + 1.05), 0.022, IRON_T, (255, 255, 255), sides=8)
# 4 cast-iron burner rings
for bx, by in ((2.22, -7.14), (2.62, -7.14), (2.22, -7.38), (2.62, -7.38)):
    ck.rod((bx, by, F + 0.92), (bx, by, F + 0.935), 0.105, IRON_T, (210, 210, 210), sides=10)
# Oven door & towel rail facing West (+y)
ck.box((2.08, -6.96, F + 0.16), (2.76, -6.935, F + 0.72), CREAM_T, (255, 250, 240))
ck.box((2.16, -6.935, F + 0.42), (2.68, -6.915, F + 0.62), IRON_T, (255, 255, 255))
ck.rod((2.14, -6.88, F + 0.76), (2.70, -6.88, F + 0.76), 0.014, STEEL, (192, 196, 198), sides=6)
# Red dish towel draped over the oven bar
ck.box((2.24, -6.90, F + 0.46), (2.44, -6.86, F + 0.77), PAINT, (162, 68, 56))
# Blue enamel coffee pot & cast-iron skillet on top burners
ck.rod((2.22, -7.14, F + 0.935), (2.22, -7.14, F + 1.08), 0.068, PAINT, (58, 88, 128), sides=10, end_radius=0.056)
ck.rod((2.62, -7.38, F + 0.935), (2.62, -7.38, F + 0.98), 0.11, IRON_T, (255, 255, 255), sides=10)
ck.solid((1.98, Y0, F), (2.86, -6.90, F + 0.92))
cook.occupies((1.98, Y0, F), (2.86, -6.90, F + 1.20))
ck.make()

# Antique pine pantry hutch full of mason canning jars (against kitchen side of partition x=1.31, y=-4.58..-3.38)
hutch = sets.Set(p, 'pantry hutch', (0, 0, 0), 270, 24)
hm = hutch.mesh
hm.box((P1_B, -4.58, F), (P1_B + 0.46, -3.38, F + 0.84), PINE_T, (172, 126, 78))
hm.box((P1_B, -4.60, F + 0.84), (P1_B + 0.48, -3.36, F + 0.88), PINE_T, (196, 152, 100))
# Upper open jar hutch (back panel + sides + 3 shelves)
hm.box((P1_B, -4.58, F + 0.88), (P1_B + 0.03, -3.38, F + 1.98), PINE_T, (148, 104, 62))
hm.box((P1_B, -4.58, F + 0.88), (P1_B + 0.28, -4.54, F + 1.98), PINE_T, (172, 126, 78))
hm.box((P1_B, -3.42, F + 0.88), (P1_B + 0.28, -3.38, F + 1.98), PINE_T, (172, 126, 78))
hm.box((P1_B, -4.60, F + 1.96), (P1_B + 0.30, -3.36, F + 2.02), PINE_T, (186, 140, 88))
for sz in (F + 1.20, F + 1.54):
    hm.box((P1_B + 0.03, -4.54, sz), (P1_B + 0.26, -3.42, sz + 0.03), PINE_T, (186, 140, 88))
# Rows of colorful mason jars on every shelf!
for si, sz in enumerate((F + 0.88, F + 1.23, F + 1.57)):
    for ji, jy in enumerate((-4.42, -4.22, -4.02, -3.82, -3.62)):
        mason_jar(hm, P1_B + 0.16, jy, sz, h=0.14 + (ji % 2) * 0.03, r=0.044,
                  fill=jar_colours[(ji + si * 2) % len(jar_colours)])
# Old wooden tabletop radio sitting on lower counter edge (silent decor)
hm.box((P1_B + 0.24, -3.72, F + 0.88), (P1_B + 0.42, -3.44, F + 1.03), PAINT, OAK_DARK)
hm.box((P1_B + 0.42, -3.69, F + 0.90), (P1_B + 0.43, -3.53, F + 1.00), PAINT, (188, 178, 152))
hm.solid((P1_B, -4.60, F), (P1_B + 0.48, -3.36, F + 2.02))
hutch.occupies((P1_B, -4.60, F), (P1_B + 0.48, -3.36, F + 2.05))
hm.make()

# Country pine dining table (x = 4.48, y = -6.12; right beside East window W_E3) + 3 chairs facing the table!
DT_X, DT_Y = 4.48, -6.12
dt = sets.Set(p, 'dining table', (DT_X, DT_Y, F), 270, 26)
dm = dt.mesh
dm.box((-0.62, -0.42, 0.70), (0.62, 0.42, 0.745), PINE_T, (212, 172, 120))
dm.box((-0.54, -0.34, 0.64), (0.54, 0.34, 0.70), OAK_T, (255, 255, 255))
for lx in (-0.54, 0.48):
    for ly in (-0.34, 0.28):
        dm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.68), OAK_T, (255, 255, 255))
# Enamel plates, pitcher & jar centerpiece
for px, py in ((-0.36, 0.0), (0.36, 0.0), (0.0, 0.22)):
    dm.rod((px, py, 0.745), (px, py, 0.76), 0.115, CREAM_T, (255, 255, 255), sides=10)
dm.rod((0.0, -0.14, 0.745), (0.0, -0.14, 0.88), 0.065, PAINT, (72, 108, 134), sides=10, end_radius=0.05)
dm.solid((-0.62, -0.42, 0.0), (0.62, 0.42, 0.745))
dt.occupies((-0.62, -0.42, 0.0), (0.62, 0.42, 0.90))
dm.make()
# 3 wooden chairs (1720 rest_chair, front -y) using Set convention (facing = yaw - 90):
prop(1720, 3.16, -6.12, 0)      # south end facing +x (North toward table)
prop(1720, 5.80, -6.12, 180)    # north end facing -x (South toward table, clears P2_A=6.14!)
prop(1720, 4.48, -4.98, 270)    # west side facing -y (East toward table)

# Calendar hanging flat against East wall (Y0) facing +y West (facing=270 keeps normal (0, 1, 0)!)
cal_s = sets.Set(p, 'calendar', (3.55, Y0 + 0.02, F), 270, 28)
cal_s.mesh.face([(-0.26, 0.0, 1.38), (0.26, 0.0, 1.38), (0.26, 0.0, 1.90), (-0.26, 0.0, 1.90)],
                (0, 1, 0), CAL_T, uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.0)
cal_s.mesh.make()

# Braided kitchen runner rug in front of sink & prep counter
run_s = sets.Set(p, 'kitchen runner', (0, 0, 0), 270, 29)
run_s.mesh.face([(3.90, -3.38, F + 0.006), (5.85, -3.38, F + 0.006),
                 (5.85, -2.72, F + 0.006), (3.90, -2.72, F + 0.006)],
                (0, 0, 1), RUG_T, fit=True)
run_s.mesh.make()

# Green-enamel saucer pendant lamps over dining table & kitchen prep counter
enamel_pendant('dining', DT_X, DT_Y, drop=0.46, shade_col=ENAMEL_GRN)
enamel_pendant('kitchen_prep', 4.85, -2.95, drop=0.42, shade_col=ENAMEL_GRN)

# ---------------------------------------------------------------------------------------------------- BEDROOM & SEWING CORNER (x = 6.26..9.97)
# Custom double country bed symmetrically between W_N1 (-6.58..-5.92) and W_N2 (-3.84..-3.16)!
# Headboard against North wall (x = 9.97), centered at y = -4.88 (y = -5.66..-4.10, x = 7.95..9.97)
bed = sets.Set(p, 'country bed', (0, 0, 0), 270, 30)
bm = bed.mesh
bm.box((7.96, -5.66, F + 0.14), (9.95, -4.10, F + 0.34), PINE_T, (164, 118, 72))         # frame rails
bm.box((9.84, -5.68, F), (X1 - 0.01, -4.08, F + 1.06), PINE_T, (152, 108, 66))          # headboard
bm.box((9.82, -5.70, F + 1.04), (X1 - 0.01, -4.06, F + 1.11), OAK_T, (255, 255, 255))   # headboard cap
bm.box((7.94, -5.68, F), (8.02, -4.08, F + 0.66), PINE_T, (152, 108, 66))               # footboard
bm.box((7.92, -5.70, F + 0.64), (8.04, -4.06, F + 0.70), OAK_T, (255, 255, 255))
# Mattress + hand-stitched patchwork quilt draped over mattress!
bm.box((8.02, -5.62, F + 0.34), (9.84, -4.14, F + 0.56), QUILT_BED_T, (242, 236, 224), fit=True)
# Folded extra quilt throw across foot of bed
bm.box((8.04, -5.64, F + 0.56), (8.46, -4.12, F + 0.62), QUILT_RACK_T, (238, 230, 218), fit=True)
# Two plump cream pillows
bm.box((9.36, -5.52, F + 0.56), (9.78, -4.92, F + 0.72), PAINT, (236, 230, 214))
bm.box((9.36, -4.84, F + 0.56), (9.78, -4.24, F + 0.72), PAINT, (236, 230, 214))
bm.solid((7.92, -5.70, F), (X1, -4.06, F + 0.72))
bed.occupies((7.92, -5.70, F), (X1, -4.06, F + 1.12))
bm.make()

# Two low pine nightstands under W_N1 & W_N2 (stay cleanly below window sills!)
for ns_name, ns_y in (('ns_east', -6.25), ('ns_west', -3.50)):
    ns = sets.Set(p, ns_name, (0, 0, 0), 270, 31)
    nm = ns.mesh
    nm.box((9.42, ns_y - 0.25, F), (X1 - 0.02, ns_y + 0.25, F + 0.52), PINE_T, (176, 130, 82))
    nm.box((9.40, ns_y - 0.27, F + 0.52), (X1 - 0.02, ns_y + 0.27, F + 0.56), PINE_T, (198, 154, 102))
    nm.rod((9.40, ns_y, F + 0.36), (9.38, ns_y, F + 0.36), 0.015, PAINT, BRASS, sides=6)
    nm.solid((9.40, ns_y - 0.27, F), (X1, ns_y + 0.27, F + 0.56))
    ns.occupies((9.40, ns_y - 0.27, F), (X1, ns_y + 0.27, F + 0.60))
    nm.make()
enamel_table_lamp('bedside', 9.68, -6.25, F + 0.56, ENAMEL_GRN)

# Pine chest of drawers against solid East wall (x = 8.40..9.60, y = -7.62..-7.12, clears W_E4 7.37..8.16!)
drw = sets.Set(p, 'dresser', (0, 0, 0), 270, 32)
dw = drw.mesh
dw.box((8.40, Y0, F), (9.60, -7.12, F + 0.90), PINE_T, (172, 126, 78))
dw.box((8.38, Y0, F + 0.90), (9.62, -7.10, F + 0.95), PINE_T, (198, 152, 100))
for dz in (F + 0.14, F + 0.40, F + 0.66):
    dw.box((8.48, -7.115, dz), (9.52, -7.095, dz + 0.19), PINE_T, (188, 142, 92))
    for kx in (8.74, 9.26):
        dw.rod((kx, -7.09, dz + 0.09), (kx, -7.06, dz + 0.09), 0.015, PAINT, BRASS, sides=6)
# Enamel wash pitcher & folded linen on top
dw.rod((8.72, -7.36, F + 0.95), (8.72, -7.36, F + 1.12), 0.072, PAINT, ENAMEL_CREAM, sides=10, end_radius=0.052)
dw.box((9.12, -7.52, F + 0.95), (9.46, -7.24, F + 1.04), PAINT, (236, 228, 212))
dw.solid((8.38, Y0, F), (9.62, -7.10, F + 0.95))
drw.occupies((8.38, Y0, F), (9.62, -7.10, F + 1.14))
dw.make()

# SEWING CORNER (West side under high-sill window W_W4 x=7.37..8.16!)
sew = sets.Set(p, 'sewing corner', (0, 0, 0), 270, 34)
sw = sew.mesh
# Vintage treadle sewing table (x = 7.05..8.25, y = -2.55..-1.97)
sw.box((7.05, -2.55, F + 0.72), (8.25, Y1, F + 0.76), PINE_T, (158, 112, 66))
# Cast-iron side frames, crossbar & foot treadle
for lx in (7.14, 8.16):
    sw.box((lx - 0.025, -2.48, F), (lx + 0.025, -2.04, F + 0.72), IRON_T, (255, 255, 255))
sw.box((7.42, -2.42, F + 0.08), (7.88, -2.12, F + 0.12), IRON_T, (255, 255, 255))     # treadle plate
sw.rod((7.96, -2.26, F + 0.28), (7.96, -2.24, F + 0.28), 0.16, IRON_T, (255, 255, 255), sides=12)  # flywheel
# Classic black-and-gold vintage sewing machine sitting on the table
sw.box((7.46, -2.38, F + 0.76), (7.88, -2.14, F + 0.79), IRON_T, (255, 255, 255))
sw.box((7.78, -2.32, F + 0.79), (7.88, -2.20, F + 1.00), IRON_T, (255, 255, 255))     # column
sw.box((7.48, -2.31, F + 0.94), (7.86, -2.21, F + 1.01), IRON_T, (255, 255, 255))     # arm
sw.box((7.48, -2.30, F + 0.85), (7.54, -2.22, F + 0.94), IRON_T, (255, 255, 255))     # needle head
sw.rod((7.88, -2.26, F + 0.97), (7.93, -2.26, F + 0.97), 0.055, PAINT, BRASS, sides=10)  # handwheel
sw.rod((7.72, -2.26, F + 1.01), (7.72, -2.26, F + 1.08), 0.014, PAINT, (168, 48, 42), sides=8)  # red thread spool
# Patchwork cloth piece under needle + red pincushion
sw.box((7.36, -2.42, F + 0.762), (7.56, -2.20, F + 0.775), QUILT_BED_T, (240, 232, 220), fit=True)
sw.rod((7.24, -2.22, F + 0.76), (7.24, -2.22, F + 0.805), 0.036, PAINT, (176, 48, 46), sides=8)
# Wall shelf beside W_W4 (x = 8.40..9.28) with button/thread mason jars & folded fabric bolts
sw.box((8.40, -2.24, F + 1.18), (9.28, Y1, F + 1.22), PINE_T, (192, 148, 98))
sw.box((8.40, -2.24, F + 1.54), (9.28, Y1, F + 1.58), PINE_T, (192, 148, 98))
for bx in (8.50, 9.18):
    sw.box((bx - 0.02, -2.20, F + 1.08), (bx + 0.02, Y1, F + 1.18), IRON_T, (255, 255, 255))
    sw.box((bx - 0.02, -2.20, F + 1.44), (bx + 0.02, Y1, F + 1.54), IRON_T, (255, 255, 255))
for i, jx in enumerate((8.56, 8.76, 8.96, 9.14)):
    mason_jar(sw, jx, -2.10, F + 1.22, h=0.13, r=0.042, fill=jar_colours[(i + 1) % len(jar_colours)])
# Folded fabric bolts stacked on upper shelf
for i, (cx0, col_f) in enumerate(((8.48, (72, 96, 126)), (8.74, (162, 72, 62)), (8.98, (116, 136, 108)))):
    sw.box((cx0, -2.20, F + 1.58), (cx0 + 0.22, -2.00, F + 1.72), PAINT, col_f)
# Wooden quilt rack standing in the north-west corner (x = 9.52..9.88, y = -2.92..-2.12, solid north wall!)
sw.box((9.56, -2.86, F), (9.62, -2.80, F + 0.88), OAK_T, (255, 255, 255))
sw.box((9.56, -2.22, F), (9.62, -2.16, F + 0.88), OAK_T, (255, 255, 255))
sw.box((9.56, -2.88, F), (9.80, -2.80, F + 0.04), OAK_T, (255, 255, 255))
sw.box((9.56, -2.22, F), (9.80, -2.14, F + 0.04), OAK_T, (255, 255, 255))
sw.box((9.58, -2.82, F + 0.84), (9.60, -2.20, F + 0.87), OAK_T, (255, 255, 255))
# Draped second patchwork quilt over rack bar
sw.box((9.54, -2.76, F + 0.28), (9.64, -2.26, F + 0.89), QUILT_RACK_T, (242, 236, 224), fit=True)
sw.solid((7.05, -2.55, F), (8.25, Y1, F + 0.80))
sw.solid((9.52, -2.88, F), (9.84, -2.14, F + 0.90))
sew.occupies((7.05, -2.55, F), (8.25, Y1, F + 1.05))
sew.occupies((9.52, -2.88, F), (9.84, -2.14, F + 0.92))
sw.make()
enamel_table_lamp('sewing', 7.16, -2.14, F + 0.76, ENAMEL_GRN)

# Wooden sewing chair (1720 rest_chair, front -y) facing West (+y -> facing=90!) at the sewing table!
prop(1720, 7.65, -3.08, 90)

# Bedroom enamel saucer pendant lamp
enamel_pendant('bedroom', 7.35, -4.88, drop=0.42, shade_col=ENAMEL_GRN)

# ---------------------------------------------------------------------------------------------------- openings & zone
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.1), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.WoodHousePalomino]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(-6.50, 1.50, -1.65)
p.opening((-4.852, DOOR_F_LEAF[0] + 0.03, DOOR_F_LEAF[2]), (X0, DOOR_F_LEAF[1] - 0.03, DOOR_F_LEAF[3] - 0.03), axis=0)
p.opening((DOOR_B_LEAF[0] + 0.03, Y1, DOOR_B_LEAF[2]), (DOOR_B_LEAF[1] - 0.03, -1.797, DOOR_B_LEAF[3] - 0.03), axis=1)
for a0, a1, z0, z1 in FRONT_WINS:
    p.opening((-4.852, a0, z0), (X0, a1, z1), axis=0)
for a0, a1, z0, z1 in NORTH_WINS:
    p.opening((X1, a0, z0), (10.148, a1, z1), axis=0)
for a0, a1, z0, z1 in EAST_WINS:
    p.opening((a0, -7.797, z0), (a1, Y0, z1), axis=1)
for a0, a1, z0, z1 in WEST_WINS:
    p.opening((a0, Y1, z0), (a1, -1.797, z1), axis=1)

# ---------------------------------------------------------------------------------------------------- household life.Home (3 residents moving!)
h = life.Home(p)
h.away_during('DESERT6')
# Concrete sidewalk entry path -> back yard steps -> back door -> kitchen -> living room & bedroom
h.point('street',    -13.80,  1.50, -2.04)
h.point('walk_w',     -5.00,  1.50, -1.77)
h.point('walk_b',      1.85,  1.50, -1.65)
h.point('back_land',   1.85, -1.00, -0.84)
h.point('kitchen_in',  1.85, -2.80, F)
h.point('kitchen_mid', 3.45, -4.35, F)
h.point('kitchen_din', 3.30, -5.20, F)
h.point('din_south',   3.55, -5.20, F)
h.point('din_west',    5.30, -5.30, F)
h.point('din_north',   5.75, -5.05, F)
h.point('arch1_e',     1.95, -5.65, F)
h.point('arch1_w',     0.45, -5.65, F)
h.point('liv_mid',    -1.20, -5.45, F)
h.point('liv_front',  -3.65, -6.50, F)
h.point('liv_sofa',   -2.40, -5.35, F)
h.point('liv_rock',   -0.25, -3.55, F)
h.point('arch2_w',     5.40, -4.35, F)
h.point('arch2_e',     7.10, -4.35, F)
h.point('bed_foot',    7.20, -4.88, F)
h.point('bed_west',    6.75, -2.85, F)
h.point('bed_side_w',  7.60, -3.55, F)
h.point('bed_east',    7.60, -6.20, F)

h.link('street', 'walk_w', 'walk_b', 'back_land', 'kitchen_in', 'kitchen_mid', 'arch2_w', 'arch2_e', 'bed_foot')
h.link('kitchen_mid', 'kitchen_din', 'din_south', 'arch1_e', 'arch1_w', 'liv_mid', 'liv_front')
h.link('arch2_w', 'din_west')
h.link('arch2_w', 'din_north')
h.link('liv_mid', 'liv_sofa')
h.link('liv_mid', 'liv_rock')
h.link('arch2_e', 'bed_west')
h.link('arch2_e', 'bed_side_w')
h.link('bed_foot', 'bed_east')

# Out-of-sight away points down the sidewalk
h.away(-14.20, 14.00, -2.04)
h.away(-14.20, -14.00, -2.04)

# Daily spots (where the body sits/stands/sleeps, and which way it looks in building frame)
h.spot('sink',     'kitchen_mid', (4.64, -3.10), (0, 1),   'wash',        F)
h.spot('jars',     'kitchen_in',  (2.15, -3.98), (-1, 0),  'look',        F)
h.spot('tbl_s',    'din_south',   (3.16, -6.12), (1, 0),   'eat',         F, up=0.08)
h.spot('tbl_n',    'din_north',   (5.80, -6.12), (-1, 0),  'eat',         F, up=0.08)
h.spot('tbl_w',    'din_west',    (4.48, -4.98), (0, -1),  'at_table',    F, up=0.08)
h.spot('stove',    'liv_mid',     (-0.20, -4.47), (1, 0),  'stand',       F)
h.spot('sofa',     'liv_sofa',    (-3.22, -3.85), (1, 0),  'lounge',      F, up=0.06)
h.spot('rocker',   'liv_rock',    (-0.75, -2.72), (0.6, -0.8), 'sit',     F, up=0.06)
h.spot('books',    'liv_rock',    (-0.05, -2.95), (1, 0),  'look',        F)
h.spot('sewing',   'bed_west',    (7.65, -3.08), (0, 1),   'sit',         F, up=0.08)
h.spot('sleep_l',  'bed_side_w',  (8.95, -4.52), (-1, 0),  'sleep_left',  F, up=-0.10)
h.spot('sleep_r',  'bed_east',    (8.95, -5.24), (-1, 0),  'sleep_right', F, up=-0.10)

# Clara (older country woman & seamstress; 10 schedule entries max!)
h.person(196, 'woman', {
    0: 'sleep_l', 6: 'sink', 7: 'tbl_s', 9: 'sewing', 12: 'out',
    14: 'sofa', 16: 'jars', 18: 'tbl_s', 20: 'rocker', 22: 'sleep_l',
})
# Earl (her husband)
h.person(158, 'man', {
    0: 'sleep_r', 7: 'stove', 8: 'tbl_n', 10: 'out',
    17: 'sofa', 18: 'tbl_n', 20: 'books', 22: 'sleep_r',
})
# Ruth (visiting neighbor)
h.person(198, 'woman', {
    0: 'out', 11: 'tbl_w', 13: 'out', 18: 'tbl_w', 20: 'out',
})

# ---------------------------------------------------------------------------------------------------- goals & eyes
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (-3.90, -6.95),
    'back door inside':  (1.85, -2.75),
    'living room':       (-1.55, -5.40),
    'cast iron stove':   (-0.20, -4.47),
    'kitchen':           (3.45, -4.35),
    'dining table':      (3.45, -5.45),
    'bedroom':           (7.15, -4.88),
    'sewing corner':     (7.65, -3.55),
}.items()}

EYES = [local(*q) for q in (
    (-3.90, -6.95, F + 1.60), (-1.50, -5.50, F + 1.60), (-0.40, -5.60, F + 1.60),
    (1.85, -2.85, F + 1.60), (3.45, -4.35, F + 1.60), (4.65, -4.20, F + 1.60),
    (5.55, -4.35, F + 1.60), (7.10, -4.35, F + 1.60), (7.25, -5.20, F + 1.60),
    (7.60, -3.45, F + 1.60), (9.00, -6.20, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-15.0, -11.2, 0.6), (-1.2, -5.2, 0.2), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((2.65, -4.80, 19.5), (2.65, -4.77, F), (1280, 800), 48, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.35, -6.95, F + 1.55), (0.85, -3.95, F + 0.92), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((2.10, -3.20, F + 1.55), (4.65, -6.12, F + 0.85), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    bedroom = look((6.40, -4.45, F + 1.55), (8.95, -4.15, F + 0.72), (1280, 800), 82)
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
