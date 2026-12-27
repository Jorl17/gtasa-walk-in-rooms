"""House of Miss Mae, a church-going grandmother in Idlewood (compbigho2_lae at 1976, -1719).

A warm, lived-in 1992 Los Santos family home with:
- Dusty rose floral wallpaper, cream plaster ceiling with decorative moulding, warm oak floorboards and patterned rugs
- Front parlour with the good rose-damask sofa and matching armchair under clear plastic slipcovers and white lace antimacassars
- Coffee table with a white lace doily, porcelain tea service, candy dish, and family Bible; soft yellow standard lamps
- An old walnut parlour organ with two manuals, stop tabs, brass pedals, open hymnal, and padded velvet bench
- Family photographs (real vintage-tinted scenes of Los Santos and Idlewood) on every wall, plus one framed Sunday reminder
- Formal dining room with a six-seat table under a white lace tablecloth, china sideboard, and open pass-through to the kitchen
- A big country kitchen where something is always cooking: cast-iron pot of greens, red enamel saucepan, whistling copper kettle,
  cream retro fridge with church bulletins, sink under the backyard window, oak island with cooling peach pie and cornbread
- Wrap-around front and side porch with a painted porch bench seat, iced-tea side table, potted ferns, and rocking chair
- life.Home schedule: Grandmother Mae, her neighbour Miss Evelyn, and church neighbour Mr. Walter come and go by day.

compbigho2_lae appears twice on the map, so we give ours model number 102220 (granny_house) and Swap= only this instance.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

import cut
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('GrannyLS', 'compbigho2_lae', (1976, -1719), 102220, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of compbigho2_lae:
#   local +x -> world -y (south), local +y -> world +x (east, toward the front street)
# Ground-floor porch (heliconcrete) sits at z = -3.289; steps descend to yard z = -4.438 at y = 8.25.
# Main body outer walls: x = -3.789..5.508, y = -7.680..4.523; front bay: x = 0.901..5.508, y = 4.523..6.320.
F = -3.24          # 4.9 cm above the -3.289 porch floor (small threshold step, passes floor clearance check cleanly)
H = -0.50          # 2.74 m interior ceiling height; clears tall bay windows (-1.045) by 54.5 cm
PORCH_Z = -3.289

X0, X1 = -3.62, 5.34      # inner faces of north (-x) and south (+x) walls (8.96 m wide)
Y0, YP = -7.51, 4.35      # inner faces of back (-y) and front-porch (+y) walls (11.86 m deep)
XB, YB = 1.07, 6.18       # inner faces of front bay left (-x) and front (+y) walls

# Exact exterior painted door & window openings measured from compbigho2_lae:
DOOR_F_RAW = (-0.625, 0.477, -1.141)       # comptdoor1 on +y porch wall (y = 4.375..4.523)
DOOR_F_C = -0.074
# 0.89 x 2.07 clear opening -> 0.95 x 2.10 panel door overlaps left, right, and top by 3.0 cm!
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F + 2.07)

DOOR_S_RAW = (-6.750, -5.758, -1.234)      # comptdoor2 on -x side porch wall (x = -3.789..-3.689)
DOOR_S_C = -6.254
# 0.89 x 1.89 clear opening -> 0.95 x 1.92 panel_low door overlaps left, right, and top by 3.0 cm!
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, F + 1.89)

# Windows: (low_u, high_u, z0, z1)
# Bay openings sit above a 16 cm cream wood plinth (F + 0.16 = -3.08) so looks._is_window recognizes them as glazed windows!
BAY_CUT_Z0 = -3.174
BAY_Z0, BAY_Z1 = -3.08, -1.045
BAY_FRONT_WINS = ((1.163, 2.382), (2.616, 3.741), (3.990, 5.247))   # y = 6.18..6.344
BAY_SOUTH_WIN = (5.247, 6.155)                                       # x = 5.34..5.508 (kept 2.5 cm inside YB)
PORCH_FRONT_WIN = (-2.391, -1.602, -2.250, -1.195)                  # +y wall at YP
SIDE_WINS = ((0.930, 1.727, -2.297, -1.234), (-1.781, -0.992, -2.297, -1.234))  # -x wall at X0
BACK_WINS = ((-2.680, -1.883, -2.297, -1.234), (0.039, 0.828, -2.297, -1.234))  # -y wall at Y0

# Interior partition y positions
WALL_PARLOUR = 0.15       # separates front parlour from dining room
WALL_KITCHEN = -3.55      # separates dining room from big country kitchen
ARCH_X0, ARCH_X1 = -0.90, 0.70   # 1.60 m wide archway aligned straight from the front door!
ARCH_TOP = F + 2.24

# ---------------------------------------------------------------------------------------------------- colours & textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


CREAM = (242, 234, 218)
WALNUT = (76, 48, 32)
WALNUT_MID = (108, 70, 44)
ROSE_TINT = (248, 224, 224)
SAGE_CAB = (146, 166, 144)
SAGE_DARK = (106, 126, 104)
BRASS = (206, 174, 96)
BURGUNDY = (118, 42, 52)
IVORY = (244, 238, 224)
INK = (44, 34, 28)
STEEL = sets.STEEL
DARK = sets.DARK

rng = np.random.RandomState(42)

# Custom white scalloped lace texture (plain=True so no mirror issues)
lace = Image.new('RGB', (128, 128), (242, 238, 228))
dl = ImageDraw.Draw(lace)
for gy in range(0, 128, 16):
    for gx in range(0, 128, 16):
        cx, cy = gx + 8, gy + 8
        dl.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=(202, 194, 178), width=1)
        dl.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(224, 218, 206))
        dl.point((cx, cy), fill=(252, 248, 240))
for i in range(0, 128, 32):
    dl.line((i, 0, i, 127), fill=(214, 206, 192), width=1)
    dl.line((0, i, 127, i), fill=(214, 206, 192), width=1)
LACE_T = p.texture('gr_lace', lace, plain=True)

# Warm dusty-rose damask upholstery for the good sofa and matching armchair
dam = Image.new('RGB', (128, 128), (154, 86, 94))
dd = ImageDraw.Draw(dam)
for gy in range(0, 128, 32):
    for gx in range(0, 128, 32):
        off = 16 if (gy // 32) % 2 else 0
        cx, cy = (gx + off) % 128, gy + 16
        dd.polygon([(cx, cy - 10), (cx + 8, cy), (cx, cy + 10), (cx - 8, cy)], outline=(182, 118, 124), width=2)
        dd.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(192, 130, 134))
dam_arr = np.asarray(dam, float) + rng.normal(0, 4, (128, 128, 1))
SOFA_T = p.texture('gr_sofa', Image.fromarray(np.clip(dam_arr, 0, 255).astype(np.uint8)), plain=True)

# Clear glossy plastic slipcover texture (crisp diagonal light streaks + stitched seams!)
plast = Image.new('RGBA', (128, 128), (235, 242, 248, 76))
dp = ImageDraw.Draw(plast)
dp.line((14, 0, 44, 127), fill=(255, 255, 255, 165), width=5)
dp.line((64, 0, 96, 127), fill=(255, 255, 255, 132), width=4)
dp.line((104, 0, 120, 127), fill=(255, 255, 255, 108), width=2)
dp.rectangle((2, 2, 125, 125), outline=(228, 236, 244, 175), width=3)
PLAST_T = p.texture('gr_plast', plast, plain=True)

# Warm terracotta-and-cream speckled linoleum for the kitchen (low contrast, worn 1992 clay look)
kf = Image.new('RGB', (128, 128), (218, 198, 170))
dkf = ImageDraw.Draw(kf)
for r in range(4):
    for c in range(4):
        x0, y0 = c * 32, r * 32
        col = (206, 176, 142) if (r + c) % 2 else (222, 206, 182)
        dkf.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 30), fill=col, outline=(172, 148, 122))
kf_arr = np.asarray(kf, float) + rng.normal(0, 7, (128, 128, 1))
KFLOOR_T = p.texture('gr_kfloor', Image.fromarray(np.clip(kf_arr, 0, 255).astype(np.uint8)), plain=True)

# Soft butter-cream painted kitchen plaster wall
kp = np.clip(rng.normal(0, 3.5, (64, 64, 1)) + np.array([236, 224, 196]), 0, 255).astype(np.uint8)
KPAINT_T = p.texture('gr_kpaint', Image.fromarray(kp), plain=True)

# Warm cream-rose ceiling plaster / trim paint
pl = np.clip(rng.normal(0, 3, (64, 64, 1)) + np.array([242, 236, 224]), 0, 255).astype(np.uint8)
PAINT_T = p.texture('gr_paint', Image.fromarray(pl), plain=True)

# Open hymnal page for the old organ
hymn = Image.new('RGB', (256, 128), (242, 232, 206))
dh = ImageDraw.Draw(hymn)
dh.line((128, 0, 128, 127), fill=(154, 134, 108), width=4)
for side in (0, 128):
    dh.text((side + 64, 16), 'AMAZING GRACE' if side == 0 else 'NO. 214', font=font(11, 'georgiab'), fill=(64, 48, 36), anchor='mm')
    for sy in (34, 54, 74, 94):
        for l in range(5):
            dh.line((side + 12, sy + l * 2, side + 116, sy + l * 2), fill=(96, 82, 68), width=1)
        for nx in range(side + 18, side + 112, 11):
            ny = sy + int(rng.randint(0, 9))
            dh.ellipse((nx - 2, ny - 1, nx + 2, ny + 2), fill=(48, 38, 30))
HYMN_T = p.texture('gr_hymn', hymn)

# Small tasteful cross-stitch (the one subtle joke/story of the house!)
cross = Image.new('RGB', (256, 128), (238, 226, 202))
dcr = ImageDraw.Draw(cross)
dcr.rectangle((6, 6, 249, 121), outline=(146, 62, 74), width=4)
dcr.rectangle((13, 13, 242, 114), outline=(92, 118, 92), width=2)
dcr.text((128, 46), 'SAVE THE GOOD SOFA', font=font(19, 'georgiab'), fill=(122, 42, 54), anchor='mm')
dcr.text((128, 80), 'FOR SUNDAY', font=font(22, 'georgiab'), fill=(68, 96, 68), anchor='mm')
for cx in (24, 232):
    for cy in (24, 104):
        dcr.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(176, 86, 98))
CROSS_T = p.texture('gr_cross', cross)

# Sunday church bulletin / calendar (1992)
bull = Image.new('RGB', (256, 256), (242, 236, 220))
dbu = ImageDraw.Draw(bull)
dbu.rectangle((0, 0, 255, 68), fill=(92, 52, 62))
dbu.text((128, 26), 'MT. ZION BAPTIST', font=font(20, 'georgiab'), fill=CREAM, anchor='mm')
dbu.text((128, 50), 'SUNDAY SERVICES - 1992', font=font(13, 'arialbd'), fill=(238, 212, 152), anchor='mm')
dbu.rectangle((12, 82, 243, 242), outline=(126, 96, 76), width=2)
for y, line, col in (
    (106, 'Sunday School   9:30 am', INK),
    (132, 'Morning Worship 10:30 am', BURGUNDY),
    (158, 'Choir Practice  Thu 6 pm', INK),
    (184, 'Potluck Dinner  1st Sun', INK),
    (216, 'Pastor: Rev. H. Brooks', (84, 72, 64)),
):
    dbu.text((128, y), line, font=font(15, 'arialbd'), fill=col, anchor='mm')
BULL_T = p.texture('gr_bull', bull)

# Warm doormat
mat = Image.new('RGB', (64, 64), (116, 84, 58))
dm = ImageDraw.Draw(mat)
for i in range(4, 64, 10):
    dm.line((0, i, 63, i), fill=(86, 60, 40), width=3)
MAT_T = p.texture('gr_mat', mat, plain=True)

# Floral cushion texture for porch seat
pcush = Image.new('RGB', (128, 128), (118, 146, 118))
dpc = ImageDraw.Draw(pcush)
for gy in range(8, 128, 24):
    for gx in range(8, 128, 24):
        dpc.ellipse((gx, gy, gx + 10, gy + 10), fill=(214, 138, 146))
        dpc.ellipse((gx + 3, gy + 3, gx + 7, gy + 7), fill=(242, 214, 152))
PCUSH_T = p.texture('gr_pcush', pcush, plain=True)

# Gingham table runner / tea towel texture
ging = Image.new('RGB', (64, 64), (242, 236, 224))
dg = ImageDraw.Draw(ging)
for i in range(0, 64, 16):
    dg.rectangle((i, 0, i + 7, 63), fill=(214, 162, 162))
for j in range(0, 64, 16):
    dg.rectangle((0, j, 63, j + 7), fill=(204, 138, 138))
GING_T = p.texture('gr_ging', ging, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), tex='cj_floral', col=ROSE_TINT, tile_sz=1.35, skirt_col=WALNUT, z0=F, z1=H):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            top = min(g0, z1)
            if top - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, top), pt(u0, top)], normal, tex, col, tile_sz)
            z = max(z, g1)
    # Skirting board and cream cornice moulding
    for bz0, bz1, bc, thick in ((z0, z0 + 0.11, skirt_col, 0.022), (z1 - 0.08, z1, (236, 228, 214), 0.028)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (bz0 + bz1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, bz0), (v1, u1, bz1)) if axis == 0 else ((u0, v0, bz0), (u1, v1, bz1))
                m.box(low, high, PAINT_T, bc)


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


# Floors: warm honey-oak planks in parlour, front bay & dining room; warm terracotta-cream linoleum in kitchen
flat(X0, WALL_KITCHEN, X1, YP, F, True, 'ah_yelplnks', 1.6, colour=(224, 200, 168))
flat(XB, YP, X1, YB, F, True, 'ah_yelplnks', 1.6, colour=(224, 200, 168))
flat(X0, Y0, X1, WALL_KITCHEN, F, True, KFLOOR_T, 1.0, colour=(244, 236, 224))
# Threshold strips meeting exterior wall planes cleanly (no slit at doors)
flat(DOOR_F_RAW[0], YP, DOOR_F_RAW[1], 4.53, F, True, 'ah_yelplnks', 1.2, colour=(214, 190, 158))
flat(-3.80, DOOR_S_RAW[0], X0, DOOR_S_RAW[1], F, True, KFLOOR_T, 1.0, colour=(236, 226, 212))
# Solid floor slabs covering whole footprint
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.10), (X1 + 0.18, YP + 0.18, F))
m.solid((XB - 0.18, YP, F - 0.10), (X1 + 0.18, YB + 0.18, F))

# Exterior walls
north_parlour_h = [(a, b, z0, z1) for a, b, z0, z1 in SIDE_WINS]
north_kitch_h = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2])]
front_porch_h = [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2]), PORCH_FRONT_WIN]
bay_front_h = [(a, b, BAY_Z0, BAY_Z1) for a, b in BAY_FRONT_WINS]
bay_south_h = [(BAY_SOUTH_WIN[0], BAY_SOUTH_WIN[1], BAY_Z0, BAY_Z1)]
back_h = [(a, b, z0, z1) for a, b, z0, z1 in BACK_WINS]

wall(0, X0, WALL_KITCHEN, YP, 1, north_parlour_h, 'cj_floral', ROSE_TINT, 1.35)
wall(0, X0, Y0, WALL_KITCHEN, 1, north_kitch_h, KPAINT_T, (248, 238, 214), 1.4, skirt_col=SAGE_DARK)
solid_wall(0, X0, Y0, YP, -1, north_parlour_h + north_kitch_h)

wall(0, X1, WALL_KITCHEN, YB, -1, bay_south_h, 'cj_floral', ROSE_TINT, 1.35)
wall(0, X1, Y0, WALL_KITCHEN, -1, (), KPAINT_T, (248, 238, 214), 1.4, skirt_col=SAGE_DARK)
solid_wall(0, X1, Y0, YB, 1, bay_south_h)

wall(1, Y0, X0, X1, 1, back_h, KPAINT_T, (248, 238, 214), 1.4, skirt_col=SAGE_DARK)
solid_wall(1, Y0, X0, X1, -1, back_h)

wall(1, YP, X0, XB, -1, front_porch_h, 'cj_floral', ROSE_TINT, 1.35)
solid_wall(1, YP, X0, XB, 1, front_porch_h)

wall(0, XB, YP, YB, 1, (), 'cj_floral', ROSE_TINT, 1.35)
solid_wall(0, XB, YP, YB, -1)
wall(1, YB, XB, X1, -1, bay_front_h, 'cj_floral', ROSE_TINT, 1.35)
solid_wall(1, YB, XB, X1, 1, bay_front_h)

# Interior partition 1: Parlour <-> Dining Room at y = WALL_PARLOUR
PT = 0.06
wall(1, WALL_PARLOUR + PT, X0, X1, 1, [(ARCH_X0, ARCH_X1, F, ARCH_TOP)], 'cj_floral', ROSE_TINT, 1.35)
wall(1, WALL_PARLOUR - PT, X0, X1, -1, [(ARCH_X0, ARCH_X1, F, ARCH_TOP)], 'cj_floral', (242, 224, 216), 1.35)
for lo_x, hi_x in ((X0, ARCH_X0), (ARCH_X1, X1)):
    m.solid((lo_x, WALL_PARLOUR - PT, F), (hi_x, WALL_PARLOUR + PT, H))
m.box((ARCH_X0 - 0.04, WALL_PARLOUR - PT - 0.015, F), (ARCH_X0 + 0.02, WALL_PARLOUR + PT + 0.015, ARCH_TOP + 0.04), PAINT_T, WALNUT)
m.box((ARCH_X1 - 0.02, WALL_PARLOUR - PT - 0.015, F), (ARCH_X1 + 0.04, WALL_PARLOUR + PT + 0.015, ARCH_TOP + 0.04), PAINT_T, WALNUT)
m.box((ARCH_X0 - 0.04, WALL_PARLOUR - PT - 0.015, ARCH_TOP - 0.02), (ARCH_X1 + 0.04, WALL_PARLOUR + PT + 0.015, ARCH_TOP + 0.05), PAINT_T, WALNUT)

# Interior partition 2: Dining Room <-> Kitchen at y = WALL_KITCHEN
PASS_X0, PASS_X1 = 1.35, 4.35
PASS_Z0, PASS_Z1 = F + 0.96, F + 2.15
kitch_holes = [(ARCH_X0, ARCH_X1, F, ARCH_TOP), (PASS_X0, PASS_X1, PASS_Z0, PASS_Z1)]
wall(1, WALL_KITCHEN + PT, X0, X1, 1, kitch_holes, 'cj_floral', (242, 224, 216), 1.35)
wall(1, WALL_KITCHEN - PT, X0, X1, -1, kitch_holes, KPAINT_T, (248, 238, 214), 1.4, skirt_col=SAGE_DARK)
m.solid((X0, WALL_KITCHEN - PT, F), (ARCH_X0, WALL_KITCHEN + PT, H))
m.solid((ARCH_X1, WALL_KITCHEN - PT, F), (PASS_X0, WALL_KITCHEN + PT, H))
m.solid((PASS_X0, WALL_KITCHEN - PT, F), (PASS_X1, WALL_KITCHEN + PT, PASS_Z0))
m.solid((PASS_X1, WALL_KITCHEN - PT, F), (X1, WALL_KITCHEN + PT, H))
m.box((ARCH_X0 - 0.04, WALL_KITCHEN - PT - 0.015, F), (ARCH_X0 + 0.02, WALL_KITCHEN + PT + 0.015, ARCH_TOP + 0.04), PAINT_T, WALNUT)
m.box((ARCH_X1 - 0.02, WALL_KITCHEN - PT - 0.015, F), (ARCH_X1 + 0.04, WALL_KITCHEN + PT + 0.015, ARCH_TOP + 0.04), PAINT_T, WALNUT)
m.box((ARCH_X0 - 0.04, WALL_KITCHEN - PT - 0.015, ARCH_TOP - 0.02), (ARCH_X1 + 0.04, WALL_KITCHEN + PT + 0.015, ARCH_TOP + 0.05), PAINT_T, WALNUT)
m.box((PASS_X0 - 0.04, WALL_KITCHEN - 0.16, PASS_Z0 - 0.04), (PASS_X1 + 0.04, WALL_KITCHEN + 0.16, PASS_Z0 + 0.02), 'ah_yelplnks', (216, 186, 146))
m.box((PASS_X0 - 0.04, WALL_KITCHEN - PT - 0.015, PASS_Z0), (PASS_X0 + 0.02, WALL_KITCHEN + PT + 0.015, PASS_Z1 + 0.04), PAINT_T, WALNUT)
m.box((PASS_X1 - 0.02, WALL_KITCHEN - PT - 0.015, PASS_Z0), (PASS_X1 + 0.04, WALL_KITCHEN + PT + 0.015, PASS_Z1 + 0.04), PAINT_T, WALNUT)
m.box((PASS_X0 - 0.04, WALL_KITCHEN - PT - 0.015, PASS_Z1 - 0.02), (PASS_X1 + 0.04, WALL_KITCHEN + PT + 0.015, PASS_Z1 + 0.04), PAINT_T, WALNUT)
for a, b in BAY_FRONT_WINS:
    m.box((a - 0.02, YB, F), (b + 0.02, 6.32, BAY_Z0), PAINT_T, (236, 228, 214), solid=True)
m.box((X1, BAY_SOUTH_WIN[0] - 0.02, F), (5.508, BAY_SOUTH_WIN[1] + 0.02, BAY_Z0), PAINT_T, (236, 228, 214), solid=True)
m.make()

# Ceilings: clean cream plaster ceiling in all rooms with thin cornice trim
ceil_s = sets.Set(p, 'ceilings', (0, 0, 0), 270, 1)
cm_c = ceil_s.mesh
cm_c.face([(X0, WALL_KITCHEN, H), (X1, WALL_KITCHEN, H), (X1, YP, H), (X0, YP, H)], (0, 0, -1), 'whiteceil_int', (246, 240, 228), 1.8, light=1.08)
cm_c.face([(XB, YP, H), (X1, YP, H), (X1, YB, H), (XB, YB, H)], (0, 0, -1), 'whiteceil_int', (246, 240, 228), 1.8, light=1.08)
cm_c.face([(X0, Y0, H), (X1, Y0, H), (X1, WALL_KITCHEN, H), (X0, WALL_KITCHEN, H)], (0, 0, -1), PAINT_T, (246, 240, 226), 1.6, light=1.12)
cm_c.solid((X0, Y0, H), (X1, YP, H + 0.1))
cm_c.solid((XB, YP, H), (X1, YB, H + 0.1))
# Simple moulded plaster ceiling medallions over the parlour & dining domes
for lx, ly in ((2.90, 3.00), (-1.80, 2.40), (2.85, -1.75), (1.80, -5.50)):
    cm_c.rod((lx, ly, H - 0.02), (lx, ly, H), 0.24, PAINT_T, (238, 230, 214), sides=8)
    cm_c.rod((lx, ly, H - 0.04), (lx, ly, H - 0.02), 0.16, 'ab_goldpipe', BRASS, sides=8)
    cm_c.rod((lx, ly, H - 0.14), (lx, ly, H - 0.04), 0.12, PAINT_T, (255, 242, 200), sides=8, end_radius=0.16)
cm_c.make()

# ---------------------------------------------------------------------------------------------------- windows, curtains & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def drape_strip(mesh, axis, plane, u0, u1, z0, z1, facing, tex, col, folds=2):
    """Softly pleated double-sided curtain panel (low-poly, clean silhouette)."""
    a, b = sorted((u0, u1))
    us = np.linspace(a, b, folds * 2 + 1)
    for i in range(len(us) - 1):
        d0 = 0.055 if i % 2 else 0.028
        d1 = 0.028 if i % 2 else 0.055
        if axis == 0:
            ring = [(plane + facing * d0, us[i], z0), (plane + facing * d1, us[i + 1], z0),
                    (plane + facing * d1, us[i + 1], z1), (plane + facing * d0, us[i], z1)]
            n = (facing, 0, 0)
        else:
            ring = [(us[i], plane + facing * d0, z0), (us[i + 1], plane + facing * d1, z0),
                    (us[i + 1], plane + facing * d1, z1), (us[i], plane + facing * d0, z1)]
            n = (0, facing, 0)
        shade = 1.05 if i % 2 else 0.88
        mesh.face(ring, n, tex, col, 0.55, light=shade)
        mesh.face(list(reversed(ring)), tuple(-v for v in n), tex, col, 0.55, light=shade)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, facing, deep=0.055, lace_sides=True, cafe_curtain=False):
    def box(u0, u1, w0, w1, d=deep, at=pane_at, colour=(236, 228, 214)):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - d, at + d
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, colour)

    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a1, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    # Interior wood casing and sill
    s_lo, s_hi = sorted((inner, inner + 0.075 * facing))
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.015]
    low[axis], high[axis] = s_lo, s_hi
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, PAINT_T, (232, 222, 206))
    # Clear glass + collision
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    glass.mesh.face([pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)], normal, 'a51_glass', (222, 230, 232),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gl_lo, gl_hi = [0, 0, z0], [0, 0, z1]
    gl_lo[axis], gl_hi[axis] = pane_at - 0.02, pane_at + 0.02
    gl_lo[1 - axis], gl_hi[1 - axis] = a0, a1
    glass.mesh.solid(gl_lo, gl_hi)
    # Lace curtains or gingham café valance
    if lace_sides:
        w = a1 - a0
        side_w = min(0.24, w * 0.22)
        c0 = max(F + 0.04, z0 - 0.05) if z0 < F + 0.3 else z0 - 0.08
        rod_z = z1 + 0.06
        r_lo, r_hi = [0, 0, rod_z], [0, 0, rod_z + 0.02]
        r_lo[axis], r_hi[axis] = sorted((inner + 0.04 * facing, inner + 0.06 * facing))
        r_lo[1 - axis], r_hi[1 - axis] = a0 - 0.10, a1 + 0.10
        frames.mesh.box(r_lo, r_hi, PAINT_T, WALNUT)
        drape_strip(frames.mesh, axis, inner, a0 - 0.06, a0 + side_w, c0, rod_z, facing, LACE_T, (248, 244, 234), folds=2)
        drape_strip(frames.mesh, axis, inner, a1 - side_w, a1 + 0.06, c0, rod_z, facing, LACE_T, (248, 244, 234), folds=2)
        drape_strip(frames.mesh, axis, inner, a0 - 0.06, a1 + 0.06, z1 - 0.16, rod_z, facing, LACE_T, (248, 244, 234), folds=3)
    elif cafe_curtain:
        rod_z = z1 + 0.05
        r_lo, r_hi = [0, 0, rod_z], [0, 0, rod_z + 0.02]
        r_lo[axis], r_hi[axis] = sorted((inner + 0.04 * facing, inner + 0.06 * facing))
        r_lo[1 - axis], r_hi[1 - axis] = a0 - 0.08, a1 + 0.08
        frames.mesh.box(r_lo, r_hi, PAINT_T, WALNUT)
        drape_strip(frames.mesh, axis, inner, a0 - 0.04, a1 + 0.04, z1 - 0.22, rod_z, facing, GING_T, (250, 242, 236), folds=3)


for a, b in BAY_FRONT_WINS:
    build_window(1, a, b, BAY_Z0, BAY_Z1, 6.26, YB, -1, deep=0.085, lace_sides=True)
build_window(0, BAY_SOUTH_WIN[0], BAY_SOUTH_WIN[1], BAY_Z0, BAY_Z1, 5.42, X1, -1, deep=0.085, lace_sides=True)
build_window(1, PORCH_FRONT_WIN[0], PORCH_FRONT_WIN[1], PORCH_FRONT_WIN[2], PORCH_FRONT_WIN[3], 4.44, YP, -1, lace_sides=True)
for a, b, z0, z1 in SIDE_WINS:
    build_window(0, a, b, z0, z1, -3.70, X0, 1, lace_sides=True)
for a, b, z0, z1 in BACK_WINS:
    build_window(1, a, b, z0, z1, -7.60, Y0, 1, lace_sides=False, cafe_curtain=True)

# Walnut door jamb fills between raw exterior openings and our real-size doors (inset 2 cm from inner wall face)
frames.mesh.box((DOOR_F_RAW[0], YP + 0.02, PORCH_Z), (DOOR_F[0], 4.525, DOOR_F_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)
frames.mesh.box((DOOR_F[1], YP + 0.02, PORCH_Z), (DOOR_F_RAW[1], 4.525, DOOR_F_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)
frames.mesh.box((DOOR_F[0], YP + 0.02, DOOR_F[2]), (DOOR_F[1], 4.525, DOOR_F_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)

frames.mesh.box((-3.79, DOOR_S_RAW[0], PORCH_Z), (X0 - 0.02, DOOR_S[0], DOOR_S_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)
frames.mesh.box((-3.79, DOOR_S[1], PORCH_Z), (X0 - 0.02, DOOR_S_RAW[1], DOOR_S_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)
frames.mesh.box((-3.79, DOOR_S[0], DOOR_S[2]), (X0 - 0.02, DOOR_S[1], DOOR_S_RAW[2] + 0.01), PAINT_T, WALNUT, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging wooden doors (0.95 x 2.10 front, 0.95 x 1.92 side porch; overlap 3 cm on left, right, and top!)
front_door = p.door('panel', (DOOR_F_C - 0.475, 4.44, F), 0)
side_door = p.door('panel_low', (-3.70, DOOR_S_C - 0.475, F), 90)

# ---------------------------------------------------------------------------------------------------- cut compbigho2_lae & Swap=
ROOM_MAIN = ((X0 - 0.02, Y0 - 0.02, -3.28), (X1 + 0.02, YP + 0.02, H + 0.02))
ROOM_BAY = ((XB - 0.02, YP - 0.02, -3.28), (X1 + 0.02, YB + 0.02, H + 0.02))
vis_holes = [
    ((DOOR_F_RAW[0], YP - 0.01, -3.285), (DOOR_F_RAW[1], 4.54, DOOR_F_RAW[2])),
    ((-3.80, DOOR_S_RAW[0], -3.285), (X0 + 0.01, DOOR_S_RAW[1], DOOR_S_RAW[2])),
    ((PORCH_FRONT_WIN[0], YP - 0.01, PORCH_FRONT_WIN[2]), (PORCH_FRONT_WIN[1], 4.54, PORCH_FRONT_WIN[3])),
    ((X1 - 0.01, BAY_SOUTH_WIN[0], BAY_CUT_Z0), (5.53, BAY_SOUTH_WIN[1], BAY_Z1)),
]
vis_holes += [((a, YB - 0.01, BAY_CUT_Z0), (b, 6.36, BAY_Z1)) for a, b in BAY_FRONT_WINS]
vis_holes += [((-3.80, a, z0), (X0 + 0.01, b, z1)) for a, b, z0, z1 in SIDE_WINS]
vis_holes += [((a, -7.70, z0), (b, Y0 + 0.01, z1)) for a, b, z0, z1 in BACK_WINS]

col_holes = [
    ((DOOR_F_RAW[0], YP - 0.02, -3.32), (DOOR_F_RAW[1], 4.62, DOOR_F_RAW[2] + 0.02)),
    ((-3.88, DOOR_S_RAW[0], -3.32), (X0 + 0.02, DOOR_S_RAW[1], DOOR_S_RAW[2] + 0.02)),
    ((PORCH_FRONT_WIN[0], YP - 0.02, PORCH_FRONT_WIN[2]), (PORCH_FRONT_WIN[1], 4.62, PORCH_FRONT_WIN[3])),
    ((X1 - 0.02, BAY_SOUTH_WIN[0], BAY_CUT_Z0), (5.60, BAY_SOUTH_WIN[1], BAY_Z1)),
]
col_holes += [((a, YB - 0.02, BAY_CUT_Z0), (b, 6.42, BAY_Z1)) for a, b in BAY_FRONT_WINS]
col_holes += [((-3.88, a, z0), (X0 + 0.02, b, z1)) for a, b, z0, z1 in SIDE_WINS]
col_holes += [((a, -7.76, z0), (b, Y0 + 0.02, z1)) for a, b, z0, z1 in BACK_WINS]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_BAY, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Match reveal frames with the non-directional cream porch trim texture (avoids mirrored siding UVs)
TRIM_TEX = 'tancolum1_sunrise'
TRIM_UV = 0.25
parts.append(cut.frame((DOOR_F_RAW[0], YP, PORCH_Z), (DOOR_F_RAW[1], 4.523, DOOR_F_RAW[2]), 1, TRIM_TEX, uv=TRIM_UV))
parts.append(cut.frame((-3.789, DOOR_S_RAW[0], PORCH_Z), (X0, DOOR_S_RAW[1], DOOR_S_RAW[2]), 0, TRIM_TEX, uv=TRIM_UV))
parts.append(cut.frame((PORCH_FRONT_WIN[0], YP, PORCH_FRONT_WIN[2]), (PORCH_FRONT_WIN[1], 4.523, PORCH_FRONT_WIN[3]), 1, TRIM_TEX, uv=TRIM_UV))
parts.append(cut.frame((X1, BAY_SOUTH_WIN[0], BAY_CUT_Z0), (5.508, BAY_SOUTH_WIN[1], BAY_Z1), 0, TRIM_TEX, uv=TRIM_UV))
for a, b in BAY_FRONT_WINS:
    parts.append(cut.frame((a, YB, BAY_CUT_Z0), (b, 6.320, BAY_Z1), 1, TRIM_TEX, uv=TRIM_UV))
for a, b, z0, z1 in SIDE_WINS:
    parts.append(cut.frame((-3.789, a, z0), (X0, b, z1), 0, TRIM_TEX, uv=TRIM_UV))
for a, b, z0, z1 in BACK_WINS:
    parts.append(cut.frame((a, -7.680, z0), (b, Y0, z1), 1, TRIM_TEX, uv=TRIM_UV))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_BAY, **p.in_building(B))
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))

# compbigho2_lae stands twice on the map (our house and the house next door at 1976.1, -1683.0),
# so give ours its own model number & name and Swap= only this instance!
orig_num = B.number
orig_pos = B.position.copy()
p.change_building(parts, solid)
new_b = p.model(p.building, 'granny_house')
p.changed.pop(p.original.name, None)
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (orig_num, new_b.number, *orig_pos))
B = p.building

# The three tall front bay windows and south bay window panes are completely cut out and see-through;
# only the original grey outer window casing/mullion framing strips still carry the pierwin01_law texture.
p.explain('window: pierwin01_law is still painted glass',
          'all four ground-floor bay window openings are completely cut out with real glass and frames; only the outer wood casing strips retain the pierwin01_law texture')

# ---------------------------------------------------------------------------------------------------- furniture helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def lace_doily(mesh, cx, cy, z, rx, ry):
    mesh.face([(cx - rx, cy - ry, z + 0.004), (cx + rx, cy - ry, z + 0.004),
               (cx + rx, cy + ry, z + 0.004), (cx - rx, cy + ry, z + 0.004)],
              (0, 0, 1), LACE_T, (252, 248, 240), 0.35)


def cook_pot(mesh, cx, cy, z, r=0.13, h=0.15, wall_col=(46, 46, 50), fill_col=(74, 108, 56), handles=True):
    """Crisp flat-walled cylindrical pot/skillet showing simmering contents inside."""
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, STEEL, wall_col, sides=8, caps=True)
    mesh.face([(cx + (r - 0.014) * math.cos(a), cy + (r - 0.014) * math.sin(a), z + h + 0.002) for a in np.arange(8) * math.pi / 4],
              (0, 0, 1), PAINT_T, fill_col, 0.5)
    if handles:
        for sgn in (-1, 1):
            mesh.box((cx + sgn * r - 0.015, cy - 0.025, z + h * 0.65), (cx + sgn * (r + 0.035), cy + 0.025, z + h * 0.82), STEEL, wall_col)


def plastic_sofa(cx, cy, facing, seats=3, seed=10):
    """Grandma's good rose-damask sofa (seats=3) or matching armchair (seats=1), wrapped in glossy clear plastic
    slipcovers with white lace antimacassars draped across the backrests and armrests."""
    w = 2.04 if seats == 3 else 1.12
    hw = w / 2
    s = sets.Set(p, 'good sofa %d' % seats, (cx, cy, F), facing, seed)
    sm = s.mesh
    for lx in (-hw + 0.08, hw - 0.14):
        for ly in (-0.38, 0.28):
            sm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.10), 'cj_wood_dark', WALNUT)
    sm.box((-hw, -0.40, 0.10), (hw, 0.36, 0.28), SOFA_T, (242, 224, 224), 0.7)
    sm.box((-hw, 0.16, 0.28), (hw, 0.38, 0.86), SOFA_T, (236, 214, 216), 0.7)
    sm.box((-hw, -0.40, 0.28), (-hw + 0.16, 0.36, 0.62), SOFA_T, (232, 208, 210), 0.65)
    sm.box((hw - 0.16, -0.40, 0.28), (hw, 0.36, 0.62), SOFA_T, (232, 208, 210), 0.65)
    inner = w - 0.32
    cw = inner / seats
    for i in range(seats):
        c0 = -hw + 0.16 + i * cw + 0.012
        c1 = c0 + cw - 0.024
        sm.box((c0, -0.41, 0.28), (c1, 0.16, 0.42), SOFA_T, (250, 232, 232), 0.65)
        sm.box((c0, 0.08, 0.42), (c1, 0.20, 0.82), SOFA_T, (246, 226, 228), 0.65)
        lace_doily(sm, (c0 + c1) / 2, 0.22, 0.86, cw * 0.34, 0.13)
        sm.face([(c0 + cw * 0.16, 0.072, 0.62), (c1 - cw * 0.16, 0.072, 0.62),
                 (c1 - cw * 0.16, 0.072, 0.82), (c0 + cw * 0.16, 0.072, 0.82)],
                (0, -1, 0), LACE_T, (252, 248, 240), 0.35)
    for ax0, ax1 in ((-hw + 0.01, -hw + 0.16), (hw - 0.16, hw - 0.01)):
        lace_doily(sm, (ax0 + ax1) / 2, -0.10, 0.622, 0.075, 0.18)
    sm.solid((-hw, -0.42, 0.0), (hw, 0.38, 0.86))
    s.occupies((-hw, -0.42, 0.0), (hw, 0.38, 0.88))
    sm.make()

    # Glossy clear plastic slipcover layer wrapped around front, back, arms & cushion front edges
    # (keeps upward-facing flat area < 0.90 m2 to satisfy thin_floors while staying unmistakably shiny!)
    pm = sets.Set(p, 'plastic cover %d' % seats, (cx, cy, F), facing, seed + 1).mesh
    off = 0.008
    # Vertical front of seat cushions
    pm.face([(-hw + 0.15, -0.415 - off, 0.27), (hw - 0.15, -0.415 - off, 0.27),
             (hw - 0.15, -0.415 - off, 0.425 + off), (-hw + 0.15, -0.415 - off, 0.425 + off)], (0, -1, 0), PLAST_T, (255, 255, 255), 0.85, light=1.18)
    # Front sheen band along front half of seat cushion (keeps horizontal area low!)
    pm.face([(-hw + 0.15, -0.415 - off, 0.425 + off), (hw - 0.15, -0.415 - off, 0.425 + off),
             (hw - 0.15, -0.22, 0.425 + off), (-hw + 0.15, -0.22, 0.425 + off)], (0, 0, 1), PLAST_T, (255, 255, 255), 0.85, light=1.22)
    # Front of backrest cushions
    pm.face([(-hw + 0.15, 0.068 - off, 0.425), (hw - 0.15, 0.068 - off, 0.425),
             (hw - 0.15, 0.068 - off, 0.86 + off), (-hw + 0.15, 0.068 - off, 0.86 + off)], (0, -1, 0), PLAST_T, (255, 255, 255), 0.85, light=1.20)
    # Outer rear face of backrest (clearly visible walking in from front door!)
    pm.face([(hw, 0.38 + off, 0.28), (-hw, 0.38 + off, 0.28),
             (-hw, 0.38 + off, 0.86 + off), (hw, 0.38 + off, 0.86 + off)], (0, 1, 0), PLAST_T, (255, 255, 255), 0.90, light=1.18)
    # Front & side vertical faces of armrests
    for ax0, ax1 in ((-hw - off, -hw + 0.165), (hw - 0.165, hw + off)):
        pm.face([(ax0, -0.41 - off, 0.28), (ax1, -0.41 - off, 0.28),
                 (ax1, -0.41 - off, 0.625 + off), (ax0, -0.41 - off, 0.625 + off)], (0, -1, 0), PLAST_T, (255, 255, 255), 0.75, light=1.18)
    pm.make(glass=True)


def parlour_organ(cx, cy, facing):
    """Grandma's old walnut home organ with two stepped ivory/ebony manuals, stop tabs, brass foot pedals,
    music desk with open hymnal, brass candlesticks, and padded burgundy velvet bench."""
    s = sets.Set(p, 'old organ', (cx, cy, F), facing, 25)
    om = s.mesh
    om.box((-0.74, -0.30, 0.0), (0.74, 0.34, 0.72), 'cj_wood_dark', WALNUT)
    om.box((-0.74, -0.60, 0.0), (-0.64, 0.34, 1.06), 'cj_wood_dark', WALNUT_MID)
    om.box((0.64, -0.60, 0.0), (0.74, 0.34, 1.06), 'cj_wood_dark', WALNUT_MID)
    om.box((-0.58, -0.34, 0.08), (0.58, -0.28, 0.68), 'cj_wood_dark', (62, 38, 26))
    for i, px in enumerate(np.linspace(-0.46, 0.20, 7)):
        om.box((px - 0.018, -0.58, 0.02), (px + 0.018, -0.30, 0.055), 'cj_wood_dark', (196, 166, 98) if i % 2 == 0 else WALNUT)
    om.box((0.30, -0.54, 0.04), (0.48, -0.30, 0.09), 'cj_black_metal', (188, 158, 86))
    om.box((-0.66, -0.62, 0.72), (0.66, 0.34, 0.78), 'cj_wood_dark', WALNUT_MID)
    # Lower & upper manuals
    om.box((-0.58, -0.59, 0.78), (0.58, -0.36, 0.815), PAINT_T, IVORY)
    for bx in np.linspace(-0.50, 0.48, 10):
        om.box((bx - 0.013, -0.49, 0.815), (bx + 0.013, -0.36, 0.835), PAINT_T, (32, 30, 32))
    om.box((-0.58, -0.44, 0.84), (0.58, -0.22, 0.875), PAINT_T, IVORY)
    for bx in np.linspace(-0.50, 0.48, 10):
        om.box((bx - 0.013, -0.35, 0.875), (bx + 0.013, -0.22, 0.895), PAINT_T, (32, 30, 32))
    # Stop rail
    om.box((-0.64, -0.22, 0.88), (0.64, 0.34, 1.06), 'cj_wood_dark', WALNUT)
    for i, tx in enumerate(np.linspace(-0.48, 0.48, 9)):
        tc = (196, 56, 52) if i < 2 else (228, 198, 108) if i > 6 else IVORY
        om.box((tx - 0.025, -0.26, 0.94), (tx + 0.025, -0.20, 0.98), PAINT_T, tc)
    om.box((-0.76, -0.08, 1.06), (0.76, 0.36, 1.12), 'cj_wood_dark', WALNUT_MID)
    om.box((-0.34, -0.06, 1.12), (0.34, 0.02, 1.40), 'cj_wood_dark', WALNUT)
    om.face([(-0.26, -0.07, 1.14), (0.26, -0.07, 1.14), (0.26, -0.07, 1.38), (-0.26, -0.07, 1.38)],
            (0, -1, 0), HYMN_T, (255, 255, 255), fit=True, light=1.0)
    lace_doily(om, -0.54, 0.14, 1.12, 0.14, 0.12)
    for sx in (-0.54, 0.54):
        om.rod((sx, 0.14, 1.125), (sx, 0.14, 1.24), 0.032, 'ab_goldpipe', BRASS, sides=6, end_radius=0.015)
        om.rod((sx, 0.14, 1.24), (sx, 0.14, 1.34), 0.012, PAINT_T, IVORY, sides=5)
    # Padded burgundy velvet organ bench
    om.box((-0.44, -1.04, 0.44), (0.44, -0.70, 0.50), SOFA_T, (132, 46, 56))
    for lx in (-0.40, 0.36):
        for ly in (-1.00, -0.74):
            om.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.44), 'cj_wood_dark', WALNUT)
    om.solid((-0.76, -0.62, 0.0), (0.76, 0.36, 1.40))
    om.solid((-0.44, -1.04, 0.0), (0.44, -0.70, 0.50))
    s.occupies((-0.76, -1.04, 0.0), (0.76, 0.36, 1.40))
    om.make()


# ---------------------------------------------------------------------------------------------------- FRONT PARLOUR
p_rug = sets.Set(p, 'parlour rug', (3.10, 3.10, F), 270, 12)
p_rug.mesh.face([(-1.75, -1.55, 0.008), (1.75, -1.55, 0.008), (1.75, 1.55, 0.008), (-1.75, 1.55, 0.008)],
                (0, 0, 1), 'ab_rug', (255, 248, 244), fit=True)
p_rug.mesh.make()

# Good rose-damask 3-seater sofa under plastic slipcover, facing +x (0 deg) toward the TV on the south wall
plastic_sofa(2.15, 3.10, 0, seats=3, seed=10)
# Matching plastic-covered armchair placed clear near the sunny bay window, facing -y (270 deg) toward the coffee table
plastic_sofa(2.75, 4.78, 270, seats=1, seed=14)
# Classic wooden rocking chair (2096, front is -y -> facing 225 deg toward coffee table & room)
prop(2096, 4.45, 5.05, 225)

# Walnut coffee table in front of the sofa with white lace doily, porcelain teapot, two cups, candy dish & Bible
ct = sets.Set(p, 'coffee table', (3.25, 3.10, F), 270, 16)
cm = ct.mesh
cm.box((-0.44, -0.62, 0.42), (0.44, 0.62, 0.46), 'cj_wood_dark', WALNUT_MID)
cm.box((-0.38, -0.56, 0.38), (0.38, 0.56, 0.42), 'cj_wood_dark', WALNUT)
for lx in (-0.38, 0.32):
    for ly in (-0.56, 0.50):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.38), 'cj_wood_dark', WALNUT)
lace_doily(cm, 0.0, 0.0, 0.46, 0.34, 0.50)
cm.rod((-0.05, -0.18, 0.464), (-0.05, -0.18, 0.478), 0.16, STEEL, (214, 214, 208), sides=8)
cm.rod((-0.05, -0.22, 0.478), (-0.05, -0.22, 0.59), 0.075, PAINT_T, (246, 240, 232), sides=8, end_radius=0.055)
cm.rod((-0.05, -0.22, 0.59), (-0.05, -0.22, 0.61), 0.02, 'ab_goldpipe', BRASS, sides=6)
cm.rod((0.18, 0.24, 0.464), (0.18, 0.24, 0.52), 0.068, PAINT_T, (238, 224, 228), sides=8, end_radius=0.08)
cm.rod((0.18, 0.24, 0.52), (0.18, 0.24, 0.538), 0.055, PAINT_T, (214, 96, 108), sides=6)
cm.box((-0.24, 0.22, 0.464), (0.02, 0.44, 0.515), 'cj_wood_dark', (58, 34, 34))
cm.box((-0.22, 0.23, 0.468), (0.00, 0.43, 0.511), PAINT_T, (238, 226, 198))
cm.solid((-0.44, -0.62, 0.0), (0.44, 0.62, 0.46))
ct.occupies((-0.44, -0.62, 0.0), (0.44, 0.62, 0.62))
cm.make()
sets.cup(p, (3.22, 3.04, F + 0.478), 0, (246, 240, 232), mug=True, seed=17)
sets.cup(p, (3.12, 2.84, F + 0.478), 40, (246, 240, 232), mug=True, seed=18)

# Low walnut TV console against the solid south wall (x=5.34, y=3.10), facing -x (180 deg) toward the sofa
tvs = sets.Set(p, 'tv stand', (X1, 3.10, F), 180, 19)
tvs.mesh.box((-0.62, -0.46, 0.0), (0.62, -0.02, 0.54), 'cj_wood_dark', WALNUT)
tvs.mesh.box((-0.66, -0.50, 0.54), (0.66, -0.02, 0.58), 'cj_wood_dark', WALNUT_MID)
lace_doily(tvs.mesh, 0.0, -0.26, 0.58, 0.42, 0.16)
tvs.mesh.solid((-0.66, -0.50, 0.0), (0.66, 0.0, 0.58))
tvs.occupies((-0.66, -0.50, 0.0), (0.66, 0.0, 0.60))
tvs.mesh.make()
prop(1750, X1 - 0.28, 3.10, 180, z=F + 0.58, collide=False)

# Grandma's OLD WOODEN PARLOUR ORGAN on the parlour divider wall (x=3.15, y=WALL_PARLOUR+PT+0.36), facing +y (90 deg)
parlour_organ(3.15, WALL_PARLOUR + PT + 0.36, 90)

# Soft yellow standard lamps (requested explicitly!)
sets.standard_lamp(p, (1.58, 1.05, F), 0, style='shade', colour=(255, 224, 148), seed=21)
sets.standard_lamp(p, (4.88, 4.15, F), 0, style='shade', colour=(255, 226, 152), seed=22)
sets.standard_lamp(p, (-3.15, 3.85, F), 0, style='shade', colour=(255, 222, 146), seed=23)

# Entryway doormat & hall table with lace runner, telephone & lamp
em = sets.Set(p, 'entry mat', (DOOR_F_C, 3.72, F), 270, 26)
em.mesh.face([(-0.56, -0.36, 0.005), (0.56, -0.36, 0.005), (0.56, 0.36, 0.005), (-0.56, 0.36, 0.005)],
             (0, 0, 1), MAT_T, fit=True)
em.mesh.make()

ht = sets.Set(p, 'hall table', (-2.10, WALL_PARLOUR + PT, F), 90, 27)
hm = ht.mesh
hm.box((-0.68, -0.40, 0.72), (0.68, -0.02, 0.76), 'cj_wood_dark', WALNUT_MID)
hm.box((-0.64, -0.38, 0.62), (0.64, -0.04, 0.72), 'cj_wood_dark', WALNUT)
for lx in (-0.62, 0.56):
    for ly in (-0.36, -0.08):
        hm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.62), 'cj_wood_dark', WALNUT)
lace_doily(hm, 0.0, -0.20, 0.76, 0.44, 0.14)
hm.rod((0.40, -0.20, 0.76), (0.40, -0.20, 0.90), 0.045, PAINT_T, (186, 138, 128), sides=7, end_radius=0.065)
hm.rod((0.40, -0.20, 0.90), (0.40, -0.20, 1.06), 0.025, 'cj_wood_dark', (72, 108, 72), sides=7, end_radius=0.09)
hm.solid((-0.68, -0.40, 0.0), (0.68, 0.0, 0.76))
ht.occupies((-0.68, -0.40, 0.0), (0.68, 0.0, 1.06))
hm.make()
sets.telephone(p, (-2.30, WALL_PARLOUR + PT + 0.22, F + 0.76), 90, (226, 214, 188), seed=28)

# Cozy visitor tea table in the parlour west side (chairs pushed cleanly back to ±0.80 m!)
TEA_X, TEA_Y = -2.25, 2.75
tt = sets.Set(p, 'tea table', (TEA_X, TEA_Y, F), 270, 29)
tt.mesh.rod((0, 0, 0.70), (0, 0, 0.74), 0.44, 'cj_wood_dark', WALNUT_MID, sides=10)
tt.mesh.rod((0, 0, 0.74), (0, 0, 0.746), 0.36, LACE_T, (252, 248, 240), sides=10)
tt.mesh.rod((0, 0, 0.04), (0, 0, 0.70), 0.045, 'cj_wood_dark', WALNUT, sides=6)
tt.mesh.box((-0.24, -0.04, 0.0), (0.24, 0.04, 0.045), 'cj_wood_dark', WALNUT)
tt.mesh.box((-0.04, -0.24, 0.0), (0.04, 0.24, 0.045), 'cj_wood_dark', WALNUT)
tt.mesh.solid((-0.44, -0.44, 0.0), (0.44, 0.44, 0.745))
tt.occupies((-0.44, -0.44, 0.0), (0.44, 0.44, 0.85))
tt.mesh.make()
sets.cup(p, (TEA_X - 0.14, TEA_Y + 0.10, F + 0.746), 0, (246, 240, 232), mug=True, seed=30)
sets.cup(p, (TEA_X + 0.14, TEA_Y - 0.10, F + 0.746), 180, (246, 240, 232), mug=True, seed=31)
prop(1720, TEA_X, TEA_Y - 0.80, 90)
prop(1720, TEA_X, TEA_Y + 0.80, 270)

# Natural green potted plants in wooden planters/baskets (no bright red ball pots!)
prop(2244, 1.50, 5.65, 0)
prop(2244, 4.92, 5.80, 90)
prop(2253, -3.22, -0.55, 45)

# ---------------------------------------------------------------------------------------------------- DINING ROOM
d_rug = sets.Set(p, 'dining rug', (2.85, -1.75, F), 270, 35)
d_rug.mesh.face([(-1.75, -1.25, 0.008), (1.75, -1.25, 0.008), (1.75, 1.25, 0.008), (-1.75, 1.25, 0.008)],
                (0, 0, 1), 'ah_bantisto', (244, 238, 224), fit=True)
d_rug.mesh.make()

DIN_X, DIN_Y = 2.85, -1.65
dt = sets.Set(p, 'dining table', (DIN_X, DIN_Y, F), 270, 36)
dm = dt.mesh
dm.box((-0.96, -0.40, 0.70), (0.96, 0.40, 0.74), 'cj_wood_dark', WALNUT)
dm.box((-1.00, -0.44, 0.74), (1.00, 0.44, 0.752), LACE_T, (252, 248, 240), 0.55)
dm.box((-1.00, -0.44, 0.58), (1.00, -0.43, 0.74), LACE_T, (246, 242, 232), 0.55)
dm.box((-1.00, 0.43, 0.58), (1.00, 0.44, 0.74), LACE_T, (246, 242, 232), 0.55)
dm.box((-1.00, -0.44, 0.58), (-0.99, 0.44, 0.74), LACE_T, (242, 238, 228), 0.55)
dm.box((0.99, -0.44, 0.58), (1.00, 0.44, 0.74), LACE_T, (242, 238, 228), 0.55)
for lx in (-0.88, 0.80):
    for ly in (-0.34, 0.26):
        dm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.70), 'cj_wood_dark', WALNUT)
for px in (-0.56, 0.56):
    for py in (-0.24, 0.24):
        dm.rod((px, py, 0.752), (px, py, 0.764), 0.125, PAINT_T, (246, 242, 234), sides=8)
        dm.rod((px, py, 0.764), (px, py, 0.770), 0.088, PAINT_T, (222, 198, 196), sides=8)
dm.rod((0.0, 0.0, 0.752), (0.0, 0.0, 0.81), 0.16, PAINT_T, (228, 214, 196), sides=8)
dm.rod((0.0, 0.0, 0.81), (0.0, 0.0, 0.84), 0.12, PAINT_T, (168, 102, 58), sides=8)
for cx in (-0.28, 0.28):
    dm.rod((cx, 0.0, 0.752), (cx, 0.0, 0.84), 0.025, 'ab_goldpipe', BRASS, sides=6, end_radius=0.012)
    dm.rod((cx, 0.0, 0.84), (cx, 0.0, 0.93), 0.010, PAINT_T, IVORY, sides=5)
dm.solid((-1.00, -0.44, 0.0), (1.00, 0.44, 0.75))
dt.occupies((-1.00, -0.44, 0.0), (1.00, 0.44, 0.94))
dt.mesh.make()
# Six wooden dining chairs cleanly clear of the tabletop box (at ±0.78 m!)
for dx in (-0.62, 0.0, 0.62):
    prop(1720, DIN_X + dx, DIN_Y + 0.78, 270)
    prop(1720, DIN_X + dx, DIN_Y - 0.78, 90)

prop(2020, X1 - 0.28, -1.75, 180)
prop(1742, X0 + 0.22, -2.75, 0)
sets.standard_lamp(p, (4.86, -0.50, F), 0, style='shade', colour=(255, 224, 150), seed=38)
prop(2021, -2.10, WALL_KITCHEN + PT + 0.28, 90)

# ---------------------------------------------------------------------------------------------------- BIG COUNTRY KITCHEN
ks = sets.Set(p, 'kitchen stove run', (X1, -5.55, F), 180, 40)
km = ks.mesh
for c0, c1 in ((-1.78, -0.46), (0.46, 1.78)):
    km.box((c0, -0.64, 0.0), (c1, -0.02, 0.88), PAINT_T, SAGE_CAB)
    km.box((c0, -0.66, 0.0), (c1, -0.62, 0.10), PAINT_T, SAGE_DARK)
    km.box((c0 - 0.02, -0.68, 0.88), (c1 + 0.02, -0.02, 0.92), 'ah_yelplnks', (224, 198, 162))
    mid = (c0 + c1) / 2
    for d0, d1 in ((c0 + 0.06, mid - 0.03), (mid + 0.03, c1 - 0.06)):
        km.box((d0, -0.655, 0.14), (d1, -0.635, 0.82), PAINT_T, (162, 182, 158))
        km.rod(((d0 + d1) / 2, -0.675, 0.68), ((d0 + d1) / 2, -0.65, 0.68), 0.015, 'ab_goldpipe', BRASS, sides=5)
km.box((-1.78, -0.04, 0.92), (1.78, -0.01, 1.56), 'mp_gs_kitchwall', (248, 244, 234), 0.85)
for u0, u1 in ((-1.76, -0.56), (0.56, 1.76)):
    km.box((u0, -0.34, 1.56), (u1, -0.02, 2.26), PAINT_T, (238, 232, 214))
    km.box((u0 + 0.04, -0.355, 1.62), (u1 - 0.04, -0.335, 2.20), PAINT_T, (162, 182, 158))
km.box((-0.48, -0.50, 1.72), (0.48, -0.02, 1.98), STEEL, (214, 210, 200))
km.box((-0.24, -0.30, 1.98), (0.24, -0.02, H - F), STEEL, (206, 202, 194))

# VINTAGE CREAM 4-BURNER COOKER
km.box((-0.44, -0.68, 0.0), (0.44, -0.02, 0.90), PAINT_T, (242, 236, 222))
km.box((-0.45, -0.70, 0.0), (0.45, -0.66, 0.10), STEEL, (70, 72, 76))
km.box((-0.36, -0.695, 0.18), (0.36, -0.675, 0.68), PAINT_T, (232, 226, 212))
km.box((-0.24, -0.705, 0.30), (0.24, -0.69, 0.56), 'cj_black_metal', (42, 40, 44))
km.box((-0.30, -0.74, 0.62), (0.30, -0.72, 0.645), STEEL, (196, 200, 204))
for kx in (-0.32, -0.16, 0.0, 0.16, 0.32):
    km.rod((kx, -0.715, 0.80), (kx, -0.68, 0.80), 0.024, 'cj_black_metal', (46, 44, 46), sides=6)
for bx, by, glow in ((-0.22, -0.22, True), (0.22, -0.22, False), (-0.22, -0.50, False), (0.22, -0.50, True)):
    km.rod((bx, by, 0.90), (bx, by, 0.916), 0.105, 'cj_black_metal', (42, 42, 46), sides=8)
    if glow:
        km.face([(bx + 0.088 * math.cos(a), by + 0.088 * math.sin(a), 0.917) for a in np.arange(8) * math.pi / 4],
                (0, 0, 1), PAINT_T, (238, 108, 38), light=1.45)

# Realistic cylindrical cookware (no pointed cones!)
cook_pot(km, -0.22, -0.22, 0.916, r=0.135, h=0.15, wall_col=(46, 46, 50), fill_col=(74, 108, 56), handles=True)   # cast-iron pot of greens!
cook_pot(km, 0.22, -0.50, 0.916, r=0.105, h=0.11, wall_col=(176, 52, 48), fill_col=(146, 86, 44), handles=False)   # red enamel saucepan!
km.box((0.22, -0.66, 0.99), (0.245, -0.59, 1.01), 'cj_black_metal', (38, 38, 42))                                   # saucepan handle
# Copper whistling kettle
km.rod((0.22, -0.22, 0.916), (0.22, -0.22, 1.03), 0.095, 'ab_goldpipe', (206, 126, 78), sides=8, end_radius=0.075)
km.rod((0.22, -0.22, 1.03), (0.22, -0.22, 1.055), 0.025, 'cj_black_metal', (36, 36, 40), sides=6)
km.box((0.18, -0.23, 1.055), (0.26, -0.21, 1.09), 'cj_black_metal', (36, 36, 40))                                   # kettle handle
# Counter canisters & batter bowl
for cx, h, col in ((-1.20, 0.22, (238, 232, 218)), (-0.98, 0.18, (196, 86, 72)), (-0.78, 0.15, (146, 174, 148))):
    km.rod((cx, -0.26, 0.92), (cx, -0.26, 0.92 + h), 0.072, PAINT_T, col, sides=7)
    km.rod((cx, -0.26, 0.92 + h), (cx, -0.26, 0.92 + h + 0.02), 0.078, 'ab_goldpipe', BRASS, sides=7)
cook_pot(km, 1.05, -0.34, 0.92, r=0.11, h=0.09, wall_col=(238, 232, 218), fill_col=(224, 198, 134), handles=False)
km.solid((-1.78, -0.68, 0.0), (1.78, 0.0, 0.92))
km.solid((-1.78, -0.34, 1.56), (1.78, 0.0, 2.26))
ks.occupies((-1.78, -0.68, 0.0), (1.78, 0.0, 2.26))
km.make()

# Back wall kitchen sink & counter UNDER BACK WINDOW K2
sink_s = sets.Set(p, 'kitchen sink counter', (0.95, Y0, F), 90, 42)
skm = sink_s.mesh
skm.box((-2.15, -0.64, 0.0), (2.15, -0.02, 0.86), PAINT_T, SAGE_CAB)
skm.box((-2.15, -0.66, 0.0), (2.15, -0.62, 0.10), PAINT_T, SAGE_DARK)
skm.box((-2.16, -0.68, 0.86), (2.16, -0.02, 0.90), 'ah_yelplnks', (224, 198, 162))
for dx in np.linspace(-1.72, 1.72, 5):
    skm.box((dx - 0.34, -0.655, 0.14), (dx + 0.34, -0.635, 0.80), PAINT_T, (162, 182, 158))
    skm.rod((dx, -0.675, 0.68), (dx, -0.65, 0.68), 0.014, 'ab_goldpipe', BRASS, sides=5)
skm.box((0.12, -0.56, 0.90), (0.92, -0.14, 0.914), STEEL, (108, 114, 118))
skm.box((0.50, -0.56, 0.90), (0.54, -0.14, 0.922), STEEL, (186, 190, 194))
# Sleek dish drying mat with round ceramic plates stacked neatly!
skm.box((-0.62, -0.50, 0.90), (-0.08, -0.20, 0.916), GING_T, (248, 240, 232))
for i in range(4):
    skm.rod((-0.36, -0.35, 0.916 + i * 0.018), (-0.36, -0.35, 0.930 + i * 0.018), 0.12, PAINT_T, (246, 242, 236), sides=8)
skm.solid((-2.16, -0.68, 0.0), (2.16, 0.0, 0.90))
sink_s.occupies((-2.16, -0.68, 0.0), (2.16, 0.0, 1.08))
skm.make()
sets.tap(p, (0.43, Y0 + 0.10, F + 0.90), 90, reach=0.14, high=0.15, seed=43)

# Retro cream fridge against the back wall east corner
fr = sets.Set(p, 'fridge', (4.20, Y0, F), 90, 44)
fm = fr.mesh
fm.box((-0.44, -0.70, 0.0), (0.44, -0.02, 1.78), PAINT_T, (240, 234, 214))
fm.box((-0.42, -0.72, 1.24), (0.42, -0.69, 1.74), PAINT_T, (246, 240, 222))
fm.box((-0.42, -0.72, 0.08), (0.42, -0.69, 1.20), PAINT_T, (246, 240, 222))
fm.box((0.26, -0.76, 1.38), (0.30, -0.72, 1.62), STEEL, (206, 208, 210))
fm.box((0.26, -0.76, 0.88), (0.30, -0.72, 1.14), STEEL, (206, 208, 210))
for mx, mz, col in ((-0.18, 1.54, (238, 232, 216)), (0.04, 1.48, (216, 128, 134)), (-0.22, 1.04, (146, 186, 146)),
                    (0.02, 0.98, (242, 214, 124)), (-0.08, 0.80, (238, 232, 216))):
    fm.box((mx - 0.06, -0.726, mz - 0.07), (mx + 0.06, -0.718, mz + 0.07), PAINT_T, col)
fm.solid((-0.44, -0.72, 0.0), (0.44, 0.0, 1.78))
fr.occupies((-0.44, -0.72, 0.0), (0.44, 0.0, 1.80))
fm.make()

# Oak kitchen island / prep table
isl = sets.Set(p, 'kitchen island', (2.25, -5.50, F), 270, 45)
im = isl.mesh
im.box((-0.78, -0.44, 0.82), (0.78, 0.44, 0.88), 'ah_yelplnks', (224, 198, 160))
im.box((-0.70, -0.36, 0.22), (0.70, 0.36, 0.26), 'ah_yelplnks', (206, 178, 142))
for lx in (-0.72, 0.64):
    for ly in (-0.38, 0.30):
        im.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.82), PAINT_T, SAGE_CAB)
# Cooling peach pie & flat cast-iron cornbread skillet with handle & wooden spoon!
im.rod((-0.34, 0.02, 0.88), (-0.34, 0.02, 0.93), 0.145, STEEL, (192, 196, 200), sides=8)
im.rod((-0.34, 0.02, 0.93), (-0.34, 0.02, 0.945), 0.14, PAINT_T, (206, 152, 82), sides=8)
im.rod((-0.34, 0.02, 0.945), (-0.34, 0.02, 0.952), 0.105, PAINT_T, (218, 128, 52), sides=8)
cook_pot(im, 0.18, -0.06, 0.88, r=0.13, h=0.06, wall_col=(48, 48, 52), fill_col=(222, 184, 88), handles=False)
im.box((0.02, -0.08, 0.92), (0.06, -0.04, 0.94), 'cj_black_metal', (48, 48, 52))
im.box((0.20, -0.22, 0.945), (0.23, 0.04, 0.958), 'ah_yelplnks', (188, 148, 96))  # wooden spoon
im.box((0.44, -0.32, 0.88), (0.70, 0.28, 0.892), GING_T, (250, 244, 238), 0.4)
im.solid((-0.78, -0.44, 0.0), (0.78, 0.44, 0.88))
isl.occupies((-0.78, -0.44, 0.0), (0.78, 0.44, 0.98))
im.make()

sets.shelves(p, (X0, -4.60, F), 0, units=2, levels=4, height=1.95, goods=('soup', 'preserves', 'paper'),
             frame='ah_yelplnks', colour=(206, 178, 142), seed=46)
km2 = sets.Set(p, 'side mat', (X0 + 0.44, DOOR_S_C, F), 0, 47)
km2.mesh.face([(-0.48, -0.34, 0.005), (0.48, -0.34, 0.005), (0.48, 0.34, 0.005), (-0.48, 0.34, 0.005)],
              (0, 0, 1), MAT_T, fit=True)
km2.mesh.make()

# ---------------------------------------------------------------------------------------------------- FAMILY PHOTOGRAPHS ON EVERY WALL!
def photo_frame(x, y, facing, width, height, z, eye, tgt, tint='sepia', mount=0.03, frame_col=WALNUT, seed=0):
    img = pictures.photo(eye, tgt, (256, 192))
    if tint == 'sepia':
        g = ImageOps.grayscale(img)
        img = ImageOps.colorize(g, (44, 30, 20), (242, 224, 192))
    elif tint == 'bw':
        g = ImageOps.grayscale(img)
        img = ImageEnhance.Contrast(g).enhance(1.15).convert('RGB')
    else:
        img = ImageEnhance.Color(img).enhance(0.75)
        img = ImageEnhance.Brightness(img).enhance(1.06)
    sets.picture(p, (x, y, F), facing, image=img, width=width, height=height, z=z,
                 frame=frame_col, border=0.035, mount=mount, seed=seed)


# Warm, scenic real San Andreas family/church/neighbourhood photos (NO shop signage!)
SC_HOUSE = (local(-1.0, 18.0, -1.6), local(0.0, 5.0, -1.5))       # own house front porch
SC_STREET = ((2000.0, -1726.0, 16.5), (1968.0, -1690.0, 17.5))    # Idlewood homes & palm trees
SC_CHURCH = ((2255.0, -35.0, 29.0), (2260.0, -68.0, 29.5))        # Palomino church
SC_BEACH = ((360.0, -2060.0, 12.0), (240.0, -1980.0, 6.0))        # beach picnic
SC_PARK = ((1940.0, -1220.0, 24.0), (1985.0, -1200.0, 21.0))      # Glen Park lake
SC_PORCH2 = (local(-5.0, 15.0, -1.5), local(-1.0, 4.5, -1.8))     # porch & garden view

# Parlour south wall
photo_frame(X1, 3.10, 180, 0.78, 0.58, 1.66, *SC_CHURCH, tint='sepia', seed=60)
photo_frame(X1, 2.02, 180, 0.44, 0.36, 1.62, *SC_HOUSE, tint='warm', frame_col=BRASS, seed=61)
photo_frame(X1, 4.18, 180, 0.44, 0.36, 1.62, *SC_STREET, tint='bw', seed=62)
# Parlour divider wall (above old organ & above hall table)
photo_frame(3.15, WALL_PARLOUR + PT, 90, 0.70, 0.52, 1.88, *SC_PARK, tint='sepia', seed=63)
photo_frame(2.10, WALL_PARLOUR + PT, 90, 0.42, 0.34, 1.66, *SC_PORCH2, tint='warm', frame_col=BRASS, seed=64)
photo_frame(-2.10, WALL_PARLOUR + PT, 90, 0.68, 0.50, 1.62, *SC_HOUSE, tint='sepia', seed=65)
# Parlour front porch wall & north wall
photo_frame(-1.12, YP, 270, 0.44, 0.52, 1.60, *SC_CHURCH, tint='bw', seed=66)
photo_frame(X0, 2.95, 0, 0.62, 0.46, 1.60, *SC_BEACH, tint='warm', seed=67)
# Subtle framed cross-stitch near the good plastic-covered sofa!
sets.picture(p, (X1, 1.15, F), 180, image=Image.fromarray(np.array(cross)), width=0.58, height=0.30, z=1.56, frame=WALNUT, border=0.025, seed=68)
# Dining room walls (clean church/house/park photos!)
photo_frame(X1, -1.75, 180, 0.80, 0.58, 1.82, *SC_HOUSE, tint='sepia', seed=69)
photo_frame(2.85, WALL_PARLOUR - PT, 270, 0.72, 0.52, 1.66, *SC_CHURCH, tint='warm', seed=70)
photo_frame(2.05, WALL_PARLOUR - PT, 270, 0.42, 0.34, 1.66, *SC_PARK, tint='bw', frame_col=BRASS, seed=71)
photo_frame(X0, -0.45, 0, 0.46, 0.36, 1.62, *SC_STREET, tint='sepia', seed=72)
# Kitchen church bulletin + warm framed photos on blank back wall!
sets.picture(p, (-1.28, Y0, F), 90, image=Image.fromarray(np.array(bull)), width=0.48, height=0.48, z=1.60, frame=WALNUT, border=0.02, seed=73)
photo_frame(2.25, Y0, 90, 0.62, 0.46, 1.62, *SC_PARK, tint='warm', frame_col=WALNUT, seed=74)
photo_frame(X0, -7.08, 0, 0.40, 0.32, 1.60, *SC_PORCH2, tint='warm', frame_col=BRASS, seed=75)

# Brass wall sconces flanking the rooms
sets.wall_lamp(p, (X1, 1.55, F), 180, z=1.80, style='sconce', colour=(255, 228, 162), seed=84)
sets.wall_lamp(p, (X1, -0.82, F), 180, z=1.80, style='sconce', colour=(255, 228, 162), seed=85)

# ---------------------------------------------------------------------------------------------------- FRONT PORCH SEAT & PROPS
ps = sets.Set(p, 'porch seat', (-2.68, 4.80, PORCH_Z), 90, 90)
psm = ps.mesh
psm.box((-0.78, -0.32, 0.42), (0.78, 0.24, 0.47), PAINT_T, (238, 232, 220))
psm.box((-0.72, -0.28, 0.47), (0.72, 0.20, 0.54), PCUSH_T, (248, 244, 236), 0.5)
psm.box((-0.78, 0.20, 0.42), (0.78, 0.26, 0.88), PAINT_T, (238, 232, 220))
psm.box((-0.78, -0.32, 0.62), (-0.70, 0.26, 0.68), PAINT_T, (238, 232, 220))
psm.box((0.70, -0.32, 0.62), (0.78, 0.26, 0.68), PAINT_T, (238, 232, 220))
for lx in (-0.76, 0.70):
    for ly in (-0.30, 0.18):
        psm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.42), PAINT_T, (226, 220, 208))
psm.solid((-0.78, -0.32, 0.0), (0.78, 0.26, 0.88))
ps.occupies((-0.78, -0.32, 0.0), (0.78, 0.26, 0.90))
psm.make()

# Small porch side table neatly beside the bench with iced tea pitcher & glass
ptbl = sets.Set(p, 'porch side table', (-3.82, 4.82, PORCH_Z), 90, 91)
ptbl.mesh.box((-0.24, -0.24, 0.52), (0.24, 0.24, 0.56), PAINT_T, (238, 232, 220))
for lx in (-0.21, 0.17):
    for ly in (-0.21, 0.17):
        ptbl.mesh.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.52), PAINT_T, (226, 220, 208))
ptbl.mesh.rod((-0.05, 0.0, 0.56), (-0.05, 0.0, 0.78), 0.07, PAINT_T, (186, 128, 62), sides=7, end_radius=0.055)
ptbl.mesh.rod((0.12, -0.06, 0.56), (0.12, -0.06, 0.67), 0.032, PAINT_T, (216, 158, 86), sides=6)
ptbl.mesh.solid((-0.24, -0.24, 0.0), (0.24, 0.24, 0.56))
ptbl.occupies((-0.24, -0.24, 0.0), (0.24, 0.24, 0.78))
ptbl.mesh.make()

# Rocking chair on wraparound porch overlooking the street & potted ferns clear of the outer porch wall
prop(2096, -4.55, 3.65, 270, z=PORCH_Z)
prop(2244, -1.15, 4.96, 0, z=PORCH_Z)
prop(2244, 0.52, 5.02, 90, z=PORCH_Z)

# ---------------------------------------------------------------------------------------------------- openings & interior goals
p.street = local(-0.074, 10.5, -4.4)
p.opening((DOOR_F[0], YP, F), (DOOR_F[1], 4.523, DOOR_F[2]), axis=1)
p.opening((-3.789, DOOR_S[0], F), (X0, DOOR_S[1], DOOR_S[2]), axis=0)
p.opening((PORCH_FRONT_WIN[0], YP, PORCH_FRONT_WIN[2]), (PORCH_FRONT_WIN[1], 4.523, PORCH_FRONT_WIN[3]), axis=1)
p.opening((X1, BAY_SOUTH_WIN[0], BAY_Z0), (5.508, BAY_SOUTH_WIN[1], BAY_Z1), axis=0)
for a, b in BAY_FRONT_WINS:
    p.opening((a, YB, BAY_Z0), (b, 6.320, BAY_Z1), axis=1)
for a, b, z0, z1 in SIDE_WINS:
    p.opening((-3.789, a, z0), (X0, b, z1), axis=0)
for a, b, z0, z1 in BACK_WINS:
    p.opening((a, -7.680, z0), (b, Y0, z1), axis=1)

# Interior goals only (so Inside() flood-fill never leaks onto the open porch!)
p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front entry': (-0.07, 3.35),
    'parlour sofa': (1.15, 3.10),
    'old organ': (2.05, 1.80),
    'tea table': (-1.35, 2.55),
    'bay window': (1.80, 4.65),
    'dining table': (1.40, -1.75),
    'sideboard': (4.20, -1.75),
    'kitchen arch': (-0.10, -4.35),
    'stove': (4.10, -5.55),
    'kitchen sink': (0.43, -6.30),
    'kitchen island': (1.05, -5.50),
    'side door inside': (-2.75, -6.25),
    'pantry': (-2.70, -4.60),
}.items()}

# ---------------------------------------------------------------------------------------------------- zone & life.Home
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, YB, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.GrannyLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
h.away_during('BCOUR')
h.point('street', -0.07, 8.95, -4.55)
h.point('porch_top', -0.07, 5.65, PORCH_Z)
h.point('porch_bench', -2.68, 5.65, PORCH_Z)
h.point('entry', -0.07, 3.35, F)
h.point('parlour_mid', 0.45, 1.65, F)
h.point('organ_pt', 2.05, 1.65, F)
h.point('sofa_pt', 1.15, 3.10, F)
h.point('tea_pt', -1.25, 1.35, F)
h.point('tea_in', -2.25, 1.35, F)
h.point('dining_arch', -0.10, -1.75, F)
h.point('dining_n', 1.05, -1.75, F)
h.point('dining_top', 0.25, -0.25, F)
h.point('dining_side', 2.85, -0.25, F)
h.point('dining_bot', 0.25, -3.12, F)
h.point('dining_back', 2.85, -3.12, F)
h.point('kitch_arch', -0.10, -4.35, F)
h.point('kitch_mid', 0.70, -5.50, F)
h.point('kitch_n', 2.25, -4.40, F)
h.point('kitch_ne', 3.95, -4.40, F)
h.point('stove_pt', 3.95, -5.55, F)
h.point('sink_pt', 0.43, -6.25, F)

h.link('street', 'porch_top', 'porch_bench')
h.link('porch_top', 'entry', 'parlour_mid', 'organ_pt')
h.link('parlour_mid', 'sofa_pt')
h.link('entry', 'tea_pt', 'tea_in')
h.link('entry', 'dining_arch', 'dining_n')
h.link('dining_arch', 'dining_top', 'dining_side')
h.link('dining_arch', 'dining_bot', 'dining_back')
h.link('dining_arch', 'kitch_arch', 'kitch_mid', 'sink_pt')
h.link('kitch_arch', 'kitch_n', 'kitch_ne', 'stove_pt')

# Spots with clear standing approaches
h.spot('porch', 'porch_bench', (-2.68, 4.92), (0, 1), 'sit', PORCH_Z, up=0.08)
h.spot('cook', 'stove_pt', (4.42, -5.55), (1, 0), 'wash', F)
h.spot('sink', 'sink_pt', (0.43, -6.70), (0, -1), 'look', F)
h.spot('organ', 'organ_pt', (2.15, 1.55), (1, -1), 'look', F)
h.spot('dine_n1', 'dining_side', (2.85, -0.25), (0, -1), 'look', F)
h.spot('dine_s1', 'dining_back', (2.85, -3.12), (0, 1), 'talk', F)
h.spot('tea_s', 'tea_in', (-2.25, 1.35), (0, 1), 'talk', F)
h.spot('parlour_talk', 'sofa_pt', (1.15, 2.75), (1, 0), 'talk', F)
h.spot('sofa_look', 'sofa_pt', (1.15, 3.45), (1, 0), 'stand', F)

# Clear open yard/sidewalk points east of the front steps
h.away(-0.07, 13.5, -4.55)
h.away(-3.00, 11.5, -4.55)

# Three residents/neighbours with non-overlapping single-spot schedules!
h.person(9, 'woman', {0: 'cook', 9: 'sink', 11: 'porch', 14: 'organ', 16: 'cook', 18: 'dine_n1', 21: 'sink'})
h.person(10, 'woman', {0: 'out', 10: 'tea_s', 13: 'parlour_talk', 15: 'porch', 18: 'dine_s1', 20: 'out'})
h.person(14, 'man', {0: 'out', 13: 'sofa_look', 16: 'parlour_talk', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- checks & pictures
EYES = [local(*q) for q in (
    (-0.07, 3.50, F + 1.65), (1.00, 3.10, F + 1.65), (3.15, 2.20, F + 1.65), (3.20, 4.90, F + 1.65),
    (-2.25, 3.20, F + 1.65), (-0.10, -1.75, F + 1.65), (1.60, -1.75, F + 1.65), (4.20, -1.75, F + 1.65),
    (-0.10, -4.35, F + 1.65), (0.80, -5.50, F + 1.65), (3.85, -5.50, F + 1.65), (-2.60, -6.25, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-0.4, 21.5, -1.8), (0.3, 4.5, -1.6), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.5, -0.7, 17.5), (0.5, -0.68, F), (1280, 800), 54, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    # Front-angled parlour view showing plastic-covered good sofa cushions, lace, organ, TV & photos!
    inside_1 = look((3.75, 5.75, F + 1.56), (2.45, 1.85, F + 0.85), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-0.85, -4.15, F + 1.62), (3.75, -6.05, F + 0.95), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    dining = look((-1.80, -0.30, F + 1.62), (3.60, -2.00, F + 0.95), (1280, 800), 78)
    dining.save(os.path.join(folder, 'dining.png'))
    porch = look((-4.5, 9.8, -1.9), (-2.2, 4.7, -2.4), (1280, 800), 60)
    porch.save(os.path.join(folder, 'porch.png'))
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
