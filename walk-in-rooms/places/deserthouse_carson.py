"""1974 Desert Ranch House in Fort Carson (des_bighus01 at -248, 996).

A lived-in, untouched-since-1974 desert home: warm sand-cream painted plaster walls, one bold feature wall of retro
orange, mustard and chocolate concentric-circle & daisy wallpaper, a low stippled plaster ceiling (2.27 m), plush warm
brown shag carpet, a sunken-looking L-shaped conversation pit in burnt orange and mustard, a staggered amber/orange/
mustard/walnut wooden bead curtain framing the dining & bar nook, frosted globe lamps (pendants, tripod floor lamp and
mustard table lamp), a two-tier brass-and-smoked-glass bar trolley, terracotta and mustard cactus pots (saguaro and
prickly pear), a walnut hi-fi stereo console with vinyl records, a vintage CRT TV on a pier between the backyard windows,
and a round walnut dining table with two chairs.

Both exterior doors (west porch and south front steps) and all six windows in this living/dining wing are real and cut
cleanly to match the exterior of des_bighus01. Since des_bighus01 appears 6 times on the map, only this instance is
swapped to our cut model (ar_desbighus01) via [Map] Swap=.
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

p = Place('DesertHouseCarson', 'des_bighus01', (-248, 996), 101840, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- dimensions
# Frame of des_bighus01 (rotated 90 deg CCW to world):
#   Main house outer walls: x = -4.844 (road/porch) to +10.156 (back fence), y = -4.977 (front steps) to +1.023 (backyard/garage).
#   Porch deck & front steps top: z = -1.732. Ground everywhere under house: z <= -2.430.
#   Eaves: z = 0.618. Roof shingles: z = 0.672..2.219.
# We furnish the west/front wing (living + dining + bar) and close it cleanly before the far-east high windows (x=4.273).
F = -1.68                           # 5 cm above the landing of the porch (-1.732)
H = 0.56                            # low 1974 plaster ceiling (2.27 m clear height, safely under eaves at 0.618)
CEIL_H = H - F                      # 2.27 m
X0, X1 = -4.70, 3.85                # 8.55 m long interior
Y0, Y1 = -4.82, 0.88                # 5.70 m deep interior

# Exact outer door openings (comptdoor2, 1.00 x 2.031 m)
DOOR_W_RAW = (-0.273, 0.727, 0.297) # west/porch door at x = -4.742 (outer wall -4.844)
DOOR_W_C = 0.227
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 1.89)   # 0.89 x 1.89 m clear opening for panel_low (0.95 x 1.92)

DOOR_S_RAW = (1.359, 2.359, 0.297)  # south/steps door at y = -4.875 (outer wall -4.977)
DOOR_S_C = 1.859
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, F + 1.89)   # 0.89 x 1.89 m clear opening for panel_low (0.95 x 1.92)

# Exact outer window openings (sw_wind09) in our living/dining wing
SILL, HEAD = -1.062, 0.297          # 0.648 m to 2.007 m above floor
WEST_WINDOWS = ((-4.078, -3.398), (-1.984, -0.516))
SOUTH_WINDOWS = ((-2.445, -1.766), (-0.914, 0.555))
NORTH_WINDOWS = ((-3.688, -2.023), (-0.609, 1.148))
WEST_GLASS, SOUTH_GLASS, NORTH_GLASS = -4.79, -4.92, 0.97

# Walnut archway divider with bead curtain (clears north window at 1.148 and south door at 1.359)
DIV_X = 1.30
DIV_Y0, DIV_Y1 = -1.15, Y1
ARCH_Y0, ARCH_Y1 = -0.82, 0.68      # 1.50 m wide walkthrough draped with wooden bead curtain
ARCH_HEAD = F + 1.98                # 0.27 m

# ---------------------------------------------------------------------------------------------------- palette & textures
ORANGE = (204, 92, 40)
ORANGE_SOFT = (222, 126, 62)
MUSTARD = (202, 156, 48)
MUSTARD_LIGHT = (226, 188, 86)
BROWN = (104, 68, 42)
BROWN_DEEP = (72, 46, 28)
WALNUT = (96, 62, 38)
WALNUT_DARK = (64, 40, 24)
CREAM = (238, 226, 200)
PLASTER_WALL = (232, 214, 182)      # warm sandy-cream painted wall
PLASTER_CEIL = (238, 230, 212)      # warm off-white low stippled plaster ceiling
BRASS = (198, 162, 76)
CHROME = (196, 200, 204)
TERRA = (176, 94, 60)
SAGE = (96, 128, 78)
SAGE_DARK = (72, 102, 58)
INK = (48, 34, 24)
STEEL = sets.STEEL


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def make_noise(seed, shape, sigma):
    return np.random.RandomState(seed).normal(0, sigma, shape)


# 1. Bold 1974 concentric-circle & mod-flower feature wallpaper (east wall ONLY!)
wp = Image.new('RGB', (256, 256), (232, 212, 174))
dw = ImageDraw.Draw(wp)
# Grid of large mod concentric circles + daisy petals
centers = [(64, 64), (192, 64), (64, 192), (192, 192)]
for i, (cx, cy) in enumerate(centers):
    if i in (0, 3):
        # Concentric retro circles in brown, orange, mustard, cream
        for r, col in ((60, BROWN), (48, ORANGE), (34, MUSTARD), (20, (236, 220, 186)), (9, BROWN_DEEP)):
            dw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    else:
        # 8-petal 1974 mod daisy flower
        dw.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=MUSTARD_LIGHT)
        for k in range(8):
            a = k * math.pi / 4.0
            px, py = cx + math.cos(a) * 28, cy + math.sin(a) * 28
            col = ORANGE if k % 2 == 0 else BROWN
            dw.ellipse((px - 19, py - 19, px + 19, py + 19), fill=col)
        dw.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(238, 224, 188))
        dw.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=MUSTARD)
# Subtle vertical paper seams & soft aging
wp_arr = np.asarray(wp, float) + make_noise(101, (256, 256, 1), 3.5)
wp_arr[:, ::128] -= 10
WALLPAPER_T = p.texture('dh_wallpaper', Image.fromarray(np.clip(wp_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Hand-troweled adobe clay plaster wall from sets.py ('More variety' wall_finish style='clay')
WALL_T = p.texture(sets.CLAY, sets._clay_image(), plain=True)
WALL_COLOUR = (238, 222, 194)

# 3. Low warm plaster ceiling (tint used on small trim details)
ceil_arr = np.full((128, 128, 3), PLASTER_CEIL, float) + make_noise(103, (128, 128, 1), 5.5)
CEIL_T = p.texture('dh_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Warm brown 1974 shag carpet (distinctive plush woven loops, NOT dirt!)
rng = np.random.RandomState(104)
carp = np.zeros((128, 128, 3), float)
carp[:, :] = (132, 92, 58)
# Subtle parallel tufted shag bands + tiny warm amber/mocha flecks
for y in range(0, 128, 4):
    carp[y:y + 2, :] += rng.uniform(-9, 9)
fleck = rng.normal(0, 10, (128, 128, 1))
warm_tuft = rng.choice([0, 1], size=(128, 128), p=[0.86, 0.14])
carp += fleck
carp[warm_tuft == 1] += np.array([18, 12, 4])
CARPET_T = p.texture('dh_carpet', Image.fromarray(np.clip(carp, 0, 255).astype(np.uint8)), plain=True)

# 5. Deep chocolate conversation-pit rug (woven border pattern so it reads as plush rug, never dirt)
pit_img = Image.new('RGB', (128, 128), (94, 58, 36))
dp = ImageDraw.Draw(pit_img)
dp.rectangle((6, 6, 121, 121), outline=MUSTARD, width=3)
dp.rectangle((14, 14, 113, 113), outline=ORANGE, width=2)
pit_arr = np.asarray(pit_img, float) + rng.normal(0, 7, (128, 128, 1))
PIT_RUG_T = p.texture('dh_pitrug', Image.fromarray(np.clip(pit_arr, 0, 255).astype(np.uint8)), plain=True)

# 6. Rich 1974 walnut wood grain
wal = np.zeros((128, 128, 3), float)
wal[:, :] = (114, 72, 42)
for x in range(128):
    wal[:, x] += 10 * math.sin(x * 0.22) + rng.uniform(-3, 3)
for y in range(128):
    wal[y, :] += 5 * math.sin(y * 0.08)
wal += rng.normal(0, 2.5, (128, 128, 1))
WALNUT_T = p.texture('dh_walnut', Image.fromarray(np.clip(wal, 0, 255).astype(np.uint8)), plain=True)

# 7. Burnt-orange corduroy upholstery (fine vertical wales)
cord = np.full((64, 64, 3), ORANGE, float)
for x in range(0, 64, 2):
    cord[:, x] += 11
    cord[:, x + 1] -= 9
cord += make_noise(105, (64, 64, 1), 3.0)
CORD_T = p.texture('dh_cord', Image.fromarray(np.clip(cord, 0, 255).astype(np.uint8)), plain=True)

# 8. Striped 1974 woven welcome mat (brown, orange, mustard stripes)
mat = Image.new('RGB', (128, 128), (116, 76, 46))
dm = ImageDraw.Draw(mat)
for i, col in enumerate((ORANGE, MUSTARD, BROWN_DEEP, (186, 134, 76))):
    for y in range(i * 12, 128, 48):
        dm.rectangle((0, y, 127, y + 7), fill=col)
mat_arr = np.asarray(mat, float) + make_noise(106, (128, 128, 1), 4.0)
MAT_T = p.texture('dh_mat', Image.fromarray(np.clip(mat_arr, 0, 255).astype(np.uint8)), plain=True)

# 9. Retro 1974 linen drape cloth (mustard/orange/brown woven stripe)
drp = Image.new('RGB', (128, 128), (222, 198, 152))
dd = ImageDraw.Draw(drp)
for x in range(0, 128, 32):
    dd.rectangle((x, 0, x + 10, 127), fill=(196, 142, 52))
    dd.rectangle((x + 14, 0, x + 19, 127), fill=(184, 86, 38))
    dd.rectangle((x + 23, 0, x + 25, 127), fill=(114, 72, 42))
drp_arr = np.asarray(drp, float) + make_noise(107, (128, 128, 1), 3.0)
DRAPE_T = p.texture('dh_drape', Image.fromarray(np.clip(drp_arr, 0, 255).astype(np.uint8)), plain=True)

# 10. Retro 1974 starburst wall clock face (round face drawn inside circular walnut bezel + brass rays!)
clk = Image.new('RGB', (256, 256), (242, 232, 204))
dc = ImageDraw.Draw(clk)
dc.ellipse((4, 4, 251, 251), fill=(242, 232, 204), outline=WALNUT_DARK, width=8)
dc.ellipse((24, 24, 231, 231), outline=MUSTARD, width=3)
for k in range(12):
    a = k * math.pi / 6.0 - math.pi / 2.0
    r0 = 84 if k % 3 == 0 else 94
    dc.line((128 + r0 * math.cos(a), 128 + r0 * math.sin(a),
             128 + 108 * math.cos(a), 128 + 108 * math.sin(a)),
            fill=ORANGE if k % 3 == 0 else BROWN, width=7 if k % 3 == 0 else 4)
dc.line((128, 128, 86, 94), fill=INK, width=9)   # hour hand (~10:10)
dc.line((128, 128, 182, 82), fill=INK, width=6)   # minute hand
dc.ellipse((118, 118, 138, 138), fill=BRASS, outline=WALNUT_DARK, width=2)
CLOCK_T = p.texture('dh_clock', clk)

# 11. Subtle 1974 framed card (one tiny lived-in joke/story)
card = Image.new('RGB', (256, 256), (240, 228, 194))
dk = ImageDraw.Draw(card)
dk.rectangle((8, 8, 247, 247), outline=ORANGE, width=8)
dk.rectangle((18, 18, 237, 237), outline=BROWN, width=3)
dk.text((128, 52), 'FORT CARSON', font=font(24, 'georgiab'), fill=BROWN, anchor='mm')
dk.text((128, 92), 'LANES - 1974', font=font(22, 'arialbd'), fill=ORANGE, anchor='mm')
dk.line((38, 118, 218, 118), fill=MUSTARD, width=4)
dk.text((128, 148), 'HIGH SERIES: 584', font=font(18, 'arialbd'), fill=INK, anchor='mm')
dk.text((128, 182), 'DON\'T TOUCH THE', font=font(15, 'arialbd'), fill=BROWN, anchor='mm')
dk.text((128, 206), 'WALLPAPER', font=font(18, 'arialbd'), fill=ORANGE, anchor='mm')
CARD_T = p.texture('dh_card', card)

# 12. Vintage 1974 desert sunset graphic print (framed above the dining nook)
art = Image.new('RGB', (512, 256), (236, 204, 132))
da = ImageDraw.Draw(art)
# Warm banded retro sky + big orange sun + layered desert mesas + saguaro silhouette
for y0, y1, col in ((0, 44, (214, 116, 46)), (44, 92, (228, 148, 56)), (92, 144, (238, 186, 84)), (144, 255, (232, 206, 152))):
    da.rectangle((0, y0, 511, y1), fill=col)
da.ellipse((196, 60, 316, 180), fill=(214, 82, 34))
da.polygon([(0, 174), (72, 142), (168, 142), (212, 174), (308, 174), (348, 128), (434, 128), (476, 160), (511, 160), (511, 255), (0, 255)], fill=(122, 68, 38))
da.polygon([(0, 204), (140, 186), (290, 208), (420, 180), (511, 194), (511, 255), (0, 255)], fill=(74, 42, 26))
# Tiny saguaro silhouette
da.rectangle((92, 156, 104, 224), fill=(48, 30, 18))
da.rectangle((74, 174, 92, 185), fill=(48, 30, 18))
da.rectangle((74, 160, 84, 185), fill=(48, 30, 18))
da.rectangle((104, 182, 122, 193), fill=(48, 30, 18))
da.rectangle((112, 166, 122, 193), fill=(48, 30, 18))
ART_T = p.texture('dh_desertart', art)

# 13. Glowing amber stereo receiver faceplate
hifi = Image.new('RGB', (256, 64), (42, 34, 28))
dh = ImageDraw.Draw(hifi)
dh.rectangle((4, 4, 251, 59), outline=CHROME, width=3)
dh.rectangle((18, 16, 164, 34), fill=(214, 148, 42))
for x in range(28, 158, 14):
    dh.line((x, 18, x, 32), fill=(52, 36, 20), width=1)
dh.line((96, 16, 96, 34), fill=(226, 62, 34), width=3)
for kx in (188, 212, 236):
    dh.ellipse((kx - 8, 22, kx + 8, 38), fill=CHROME, outline=(96, 98, 102), width=1)
for bx in range(24, 156, 18):
    dh.rectangle((bx, 42, bx + 10, 50), fill=CHROME)
HIFI_T = p.texture('dh_hifi', hifi)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, texture=WALL_T, tile_sz=1.8, colour=(255, 255, 255), holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g0), pt(u0, g0)], normal, texture, colour, tile_sz)
            z = max(z, g1)
    # Walnut skirting board (perimeter cornice comes from sets.ceiling style='plaster'; NO dado rail / NO wood panel wainscot!)
    for z0, z1, tex, col, thick in ((F, F + 0.09, WALNUT_T, (226, 204, 178), 0.022),):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tex, col)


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


# Warm brown shag carpet floor + doorway threshold strips reaching the outer door planes
flat(X0, Y0, X1, Y1, F, True, CARPET_T, 0.90)
flat(-4.85, DOOR_W_RAW[0], X0, DOOR_W_RAW[1], F, True, WALNUT_T, 0.80)
flat(DOOR_S_RAW[0], Y0 - 0.16, DOOR_S_RAW[1], Y0, F, True, WALNUT_T, 0.80)
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.12), (X1 + 0.12, Y1 + 0.18, F))

west_holes = [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])] + [(a, b, SILL, HEAD) for a, b in WEST_WINDOWS]
south_holes = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2])] + [(a, b, SILL, HEAD) for a, b in SOUTH_WINDOWS]
north_holes = [(a, b, SILL, HEAD) for a, b in NORTH_WINDOWS]

wall(0, X0, Y0, Y1, 1, WALL_T, 1.8, WALL_COLOUR, holes=west_holes)
wall(1, Y0, X0, X1, 1, WALL_T, 1.8, WALL_COLOUR, holes=south_holes)
wall(1, Y1, X0, X1, -1, WALL_T, 1.8, WALL_COLOUR, holes=north_holes)
# HERO 1974 flower-and-circle wallpaper on the ONE east feature wall!
wall(0, X1, Y0, Y1, -1, WALLPAPER_T, 1.15)

solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# Low moulded plaster ceiling from sets.py ('More variety' ceiling style='plaster')
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='plaster', colour=(236, 224, 200), seed=90)

# ---------------------------------------------------------------------------------------------------- windows, drapes & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, sign_in, drapes='open'):
    """Walnut-trimmed window matching des_bighus01 openings, with clear glass and fitted 1974 drapes or mustard blind."""
    def box(u0, u1, w0, w1, deep=0.035, at=pane_at, tex=WALNUT_T, colour=(220, 196, 168)):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, tex, colour)

    box(a0, a1, z0, z0 + 0.04)
    box(a0, a1, z1 - 0.04, z1)
    box(a0, a0 + 0.04, z0, z1)
    box(a1 - 0.04, a1, z0, z1)
    if a1 - a0 > 1.0:
        mid = (a0 + a1) / 2
        box(mid - 0.02, mid + 0.02, z0, z1, deep=0.028)
    box(a0, a1, z0 + 0.56 * (z1 - z0), z0 + 0.56 * (z1 - z0) + 0.03, deep=0.025)

    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (sign_in, 0, 0) if axis == 0 else (0, sign_in, 0)
    if (axis == 0 and sign_in < 0) or (axis == 1 and sign_in > 0):
        q = q[::-1]
    glass.mesh.face(q, normal, 'a51_glass', (224, 228, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Interior walnut windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.008]
    low[axis], high[axis] = sorted((inner, inner + 0.065 * sign_in))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, WALNUT_T, (214, 186, 152))

    # Curtain rod + 1974 striped linen drapes (open sides) or warm mustard Venetian blind (small windows)
    d_at = inner + 0.055 * sign_in
    if drapes == 'open':
        rod_lo, rod_hi = [0, 0, z1 + 0.07], [0, 0, z1 + 0.095]
        rod_lo[axis], rod_hi[axis] = sorted((inner + 0.02 * sign_in, inner + 0.08 * sign_in))
        rod_lo[1 - axis], rod_hi[1 - axis] = a0 - 0.24, a1 + 0.24
        frames.mesh.box(rod_lo, rod_hi, WALL_T, BRASS)
        for u0, u1 in ((a0 - 0.20, a0 + 0.08), (a1 - 0.08, a1 + 0.20)):
            # Pleated pair of cloth strips beside the glass
            for k in range(2):
                pu0 = u0 + k * (u1 - u0) / 2
                pu1 = pu0 + (u1 - u0) / 2 - 0.005
                c_lo, c_hi = [0, 0, z0 - 0.22], [0, 0, z1 + 0.08]
                c_lo[axis], c_hi[axis] = sorted((d_at - 0.025 + k * 0.012, d_at + 0.025 + k * 0.012))
                c_lo[1 - axis], c_hi[1 - axis] = pu0, pu1
                frames.mesh.box(c_lo, c_hi, DRAPE_T, (244, 232, 206))
    elif drapes == 'blind':
        # Partial warm mustard slatted blind near the top third of the small window
        for sz in np.linspace(z1 - 0.36, z1 - 0.05, 6):
            b_lo, b_hi = [0, 0, float(sz)], [0, 0, float(sz) + 0.018]
            b_lo[axis], b_hi[axis] = sorted((inner + 0.015 * sign_in, inner + 0.045 * sign_in))
            b_lo[1 - axis], b_hi[1 - axis] = a0 + 0.02, a1 - 0.02
            frames.mesh.box(b_lo, b_hi, WALL_T, MUSTARD_LIGHT)
        # Top wooden pelmet
        b_lo, b_hi = [0, 0, z1 - 0.02], [0, 0, z1 + 0.05]
        b_lo[axis], b_hi[axis] = sorted((inner, inner + 0.06 * sign_in))
        b_lo[1 - axis], b_hi[1 - axis] = a0 - 0.03, a1 + 0.03
        frames.mesh.box(b_lo, b_hi, WALNUT_T, (210, 178, 138))


build_window(0, *WEST_WINDOWS[0], SILL, HEAD, WEST_GLASS, X0, 1, drapes='blind')
build_window(0, *WEST_WINDOWS[1], SILL, HEAD, WEST_GLASS, X0, 1, drapes='open')
build_window(1, *SOUTH_WINDOWS[0], SILL, HEAD, SOUTH_GLASS, Y0, 1, drapes='blind')
build_window(1, *SOUTH_WINDOWS[1], SILL, HEAD, SOUTH_GLASS, Y0, 1, drapes='open')
build_window(1, *NORTH_WINDOWS[0], SILL, HEAD, NORTH_GLASS, Y1, -1, drapes='open')
build_window(1, *NORTH_WINDOWS[1], SILL, HEAD, NORTH_GLASS, Y1, -1, drapes='open')

# Dark walnut door jambs filling the exact gap between comptdoor2 (1.00 x 2.031) and our 0.89 x 1.89 clear openings
# Inset 1 cm from inner plaster face so they never z-fight with the wall!
frames.mesh.box((-4.85, DOOR_W_RAW[0], F - 0.02), (X0 - 0.015, DOOR_W[0], DOOR_W_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)
frames.mesh.box((-4.85, DOOR_W[1], F - 0.02), (X0 - 0.015, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)
frames.mesh.box((-4.85, DOOR_W[0], DOOR_W[2]), (X0 - 0.015, DOOR_W[1], DOOR_W_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)

frames.mesh.box((DOOR_S_RAW[0] - 0.01, -4.98, F - 0.02), (DOOR_S[0], Y0 - 0.015, DOOR_S_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)
frames.mesh.box((DOOR_S[1], -4.98, F - 0.02), (DOOR_S_RAW[1] + 0.01, Y0 - 0.015, DOOR_S_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)
frames.mesh.box((DOOR_S[0], -4.98, DOOR_S[2]), (DOOR_S[1], Y0 - 0.015, DOOR_S_RAW[2] + 0.01), WALNUT_T, (186, 152, 118), solid=True)

# Subtle exterior wood casings on the door openings
frames.mesh.make()
glass.mesh.make(glass=True)

# Two real swinging brown paneled wood doors (panel_low = 0.95 x 1.92 m, opens 90 deg both ways!)
porch_door = p.door('panel_low', (-4.77, DOOR_W_C - 0.475, F), 90)
front_door = p.door('panel_low', (DOOR_S_C - 0.475, -4.90, F), 0)

# ---------------------------------------------------------------------------------------------------- cut des_bighus01 (own swapped model!)
vis_holes = [
    ((-4.87, DOOR_W_RAW[0], F - 0.02), (X0 + 0.01, DOOR_W_RAW[1], DOOR_W_RAW[2])),
    ((DOOR_S_RAW[0], Y0 - 0.01, F - 0.02), (DOOR_S_RAW[1], -5.00, DOOR_S_RAW[2])),
]
vis_holes += [((-4.87, a, SILL), (X0 + 0.01, b, HEAD)) for a, b in WEST_WINDOWS]
vis_holes += [((a, Y0 - 0.01, SILL), (b, -5.00, HEAD)) for a, b in SOUTH_WINDOWS]
vis_holes += [((a, Y1 - 0.01, SILL), (b, 1.05, HEAD)) for a, b in NORTH_WINDOWS]

col_holes = [
    ((-4.95, DOOR_W_RAW[0], F - 0.03), (X0 + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01)),
    ((DOOR_S_RAW[0], -5.06, F - 0.03), (DOOR_S_RAW[1], Y0 + 0.02, DOOR_S_RAW[2] + 0.01)),
]
col_holes += [((-4.95, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in WEST_WINDOWS]
col_holes += [((a, -5.06, SILL), (b, Y0 + 0.02, HEAD)) for a, b in SOUTH_WINDOWS]
col_holes += [((a, Y1 - 0.02, SILL), (b, 1.12, HEAD)) for a, b in NORTH_WINDOWS]

ROOM_CUT = ((X0 - 0.01, Y0 - 0.01, F - 0.02), (X1 + 0.01, Y1 + 0.01, H + 0.02))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        lo, hi = np.minimum(low, high), np.maximum(low, high)
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Wall reveal frames matching des_bighus01's pale siding
# Door bottoms sit at F - 0.05 (5 cm under our floor thresholds) so they never flicker against the floor.
SIDING_UV = 0.25
parts.append(cut.frame((-4.844, DOOR_W_RAW[0], F - 0.05), (X0, DOOR_W_RAW[1], DOOR_W_RAW[2]), 0, 'des_sherrifwall1', uv=SIDING_UV))
parts.append(cut.frame((DOOR_S_RAW[0], -4.977, F - 0.05), (DOOR_S_RAW[1], Y0, DOOR_S_RAW[2]), 1, 'des_sherrifwall1', uv=SIDING_UV))
for a, b in WEST_WINDOWS:
    parts.append(cut.frame((-4.844, a, SILL), (X0, b, HEAD), 0, 'des_sherrifwall1', uv=SIDING_UV))
for a, b in SOUTH_WINDOWS:
    parts.append(cut.frame((a, -4.977, SILL), (b, Y0, HEAD), 1, 'des_sherrifwall1', uv=SIDING_UV))
for a, b in NORTH_WINDOWS:
    parts.append(cut.frame((a, Y1, SILL), (b, 1.023, HEAD), 1, 'des_sherrifwall1', uv=SIDING_UV))

# Fix the 2 untextured garage-threshold triangles in the original des_bighus01 so plain check is spotless
for q in parts:
    for m_info in q.materials:
        if not m_info['texture']:
            m_info['texture'] = 'des_dirt2track'

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    lo, hi = np.minimum(low, high), np.maximum(low, high)
    solid = cut.collision(solid, lo, hi, **p.in_building(B))

# des_bighus01 stands 6 times on the map! Give ours its own model number & Swap= line so only THIS house opens up.
old_number = B.number
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(new_b, 'ar_desbighus01')
p.context[p.context.index(B)] = new_b
p.building = new_b
B = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_number, new_b.number, *B.position))
p.explain('sw_wind09 is still painted glass',
          'the painted windows at x=4.27..5.02 belong to the closed east bedroom wing behind our feature wallpaper wall; all 6 windows inside our room are real and cut cleanly')
p.explain('people walk through ar_deserthousec0',
          'the non-solid vertical surface in the archway at x=1.30 is the hanging wooden bead curtain; kept non-solid so CJ and residents can walk straight through it')

# ---------------------------------------------------------------------------------------------------- hero 1974 furnishings

def cactus_pot(cx, cy, z=F, pot_col=TERRA, kind='saguaro', scale=1.0, facing=270, seed=0):
    """Terracotta or mustard glazed pot with soil pebbles and a sculpted desert cactus (saguaro or prickly pear)."""
    s = sets.Set(p, 'cactus %d' % seed, (cx, cy, z), facing, seed)
    cm = s.mesh
    r0, r1, ph = 0.14 * scale, 0.20 * scale, 0.34 * scale
    cm.rod((0, 0, 0), (0, 0, ph * 0.85), r0, WALL_T, pot_col, sides=10, end_radius=r1)
    cm.rod((0, 0, ph * 0.85), (0, 0, ph), r1 * 1.06, WALL_T, tuple(max(0, c - 14) for c in pot_col), sides=10, end_radius=r1 * 1.08)
    cm.rod((0, 0, ph - 0.03), (0, 0, ph - 0.01), r1 * 0.96, WALL_T, (112, 84, 58), sides=10)
    if kind == 'saguaro':
        h = 0.96 * scale
        cm.rod((0, 0, ph - 0.01), (0, 0, ph + h), 0.072 * scale, WALL_T, SAGE, sides=8, end_radius=0.062 * scale)
        # Left arm
        cm.rod((-0.05 * scale, 0, ph + 0.36 * scale), (-0.19 * scale, 0, ph + 0.36 * scale), 0.044 * scale, WALL_T, SAGE_DARK, sides=7)
        cm.rod((-0.19 * scale, 0, ph + 0.36 * scale), (-0.19 * scale, 0, ph + 0.68 * scale), 0.046 * scale, WALL_T, SAGE, sides=7, end_radius=0.040 * scale)
        # Right arm (higher)
        cm.rod((0.05 * scale, 0, ph + 0.50 * scale), (0.18 * scale, 0, ph + 0.50 * scale), 0.042 * scale, WALL_T, SAGE_DARK, sides=7)
        cm.rod((0.18 * scale, 0, ph + 0.50 * scale), (0.18 * scale, 0, ph + 0.78 * scale), 0.044 * scale, WALL_T, SAGE, sides=7, end_radius=0.038 * scale)
        cm.solid((-r1, -r1, 0), (r1, r1, ph + h))
        s.occupies((-r1 - 0.04, -r1 - 0.04, 0), (r1 + 0.04, r1 + 0.04, ph + h))
    else:
        # Clustered prickly-pear pads angled naturally
        pads = [
            (0.0, 0.0, ph + 0.14 * scale, 0.12 * scale, 0.16 * scale, SAGE),
            (-0.11 * scale, 0.03 * scale, ph + 0.32 * scale, 0.10 * scale, 0.14 * scale, SAGE_DARK),
            (0.11 * scale, -0.02 * scale, ph + 0.30 * scale, 0.095 * scale, 0.13 * scale, SAGE),
            (0.02 * scale, 0.05 * scale, ph + 0.48 * scale, 0.08 * scale, 0.11 * scale, (112, 144, 86)),
        ]
        for px, py, pz, pw, pht, col in pads:
            cm.box((px - pw, py - 0.026 * scale, pz - pht), (px + pw, py + 0.026 * scale, pz + pht), WALL_T, col)
        # Tiny terracotta flower buds on top pad
        cm.rod((0.02 * scale, 0.05 * scale, ph + 0.59 * scale), (0.02 * scale, 0.05 * scale, ph + 0.64 * scale), 0.032 * scale, WALL_T, ORANGE_SOFT, sides=6)
        cm.solid((-r1, -r1, 0), (r1, r1, ph + 0.60 * scale))
        s.occupies((-r1 - 0.02, -r1 - 0.02, 0), (r1 + 0.02, r1 + 0.02, ph + 0.64 * scale))
    cm.make()


def globe_lamp_head(mesh, x, y, z, r=0.13, col=(255, 240, 204)):
    """A soft frosted spherical globe lamp (octagonal stacked rings, NO cone shade!)."""
    rings = [(-1.0, 0.35), (-0.72, 0.72), (-0.30, 0.96), (0.30, 0.96), (0.72, 0.72), (1.0, 0.35)]
    for (za, ra), (zb, rb) in zip(rings, rings[1:]):
        mesh.rod((x, y, z + za * r), (x, y, z + zb * r), ra * r, CEIL_T, col, sides=10, end_radius=rb * r)


# 1. SUNKEN-LOOKING CONVERSATION CORNER (south-west living zone)
# Flush deep-chocolate shag rug inside a low beveled walnut-and-brass "pit rim" (zero tripping, clear 1974 sunken pit look!)
pit = sets.Set(p, 'sunken sofa corner', (-2.45, -2.95, F), 270, 1)
pm = pit.mesh
# Deep pit rug & low stepped walnut border rim (open on the north-east corner so you step straight into the pit!)
pm.box((-1.95, -1.70, 0.0), (1.85, 1.55, 0.012), PIT_RUG_T, (242, 232, 218), fit=True)
# South & West low step-down walnut pit ledges (4.2 cm tall, neat mitered corners, subtle sunken illusion!)
pm.box((-2.02, -1.76, 0.0), (1.92, -1.66, 0.042), WALNUT_T, (218, 186, 148))
pm.box((-2.02, -1.66, 0.0), (-1.92, 1.60, 0.042), WALNUT_T, (218, 186, 148))
pm.box((-1.92, 1.52, 0.0), (-0.30, 1.60, 0.036), WALNUT_T, (218, 186, 148))
pm.box((1.82, -1.66, 0.0), (1.92, -0.35, 0.036), WALNUT_T, (218, 186, 148))
# Thin brass edge trim along the rim
pm.box((-1.92, -1.66, 0.042), (1.85, -1.63, 0.049), WALL_T, BRASS)
pm.box((-1.92, -1.63, 0.042), (-1.89, 1.52, 0.049), WALL_T, BRASS)
pit.mesh.make()

# Low-slung L-shaped 1974 burnt-orange corduroy sofas (back height = 0.62 m <= 0.65 m window sill -> ZERO window crossing!)
def modular_sofa(cx, cy, facing, width, seed, pillows=()):
    s = sets.Set(p, 'orange sofa %d' % seed, (cx, cy, F), facing, seed)
    sm = s.mesh
    # Local frame: seat looks toward -y, back is at +y (same convention as game sofas!)
    hw = width / 2
    sm.box((-hw, -0.36, 0.0), (hw, 0.36, 0.12), WALNUT_T, (176, 134, 96))          # recessed walnut plinth
    sm.box((-hw - 0.02, -0.40, 0.12), (hw + 0.02, 0.38, 0.34), CORD_T, (232, 200, 168))   # lower base
    # Separate plump seat cushions with tiny gaps
    n_cush = max(2, round(width / 0.72))
    cw = width / n_cush
    for i in range(n_cush):
        u0 = -hw + i * cw + 0.015
        u1 = -hw + (i + 1) * cw - 0.015
        sm.box((u0, -0.41, 0.33), (u1, 0.18, 0.42), CORD_T, (248, 224, 194))
        sm.box((u0, 0.15, 0.38), (u1, 0.36, 0.62), CORD_T, (240, 214, 184))       # low slanted-look backrest <= 0.62 m!
    # Low chunky rounded-look armrests
    sm.box((-hw - 0.08, -0.38, 0.12), (-hw + 0.02, 0.38, 0.56), CORD_T, (226, 194, 162))
    sm.box((hw - 0.02, -0.38, 0.12), (hw + 0.08, 0.38, 0.56), CORD_T, (226, 194, 162))
    # Mustard & brown velvet throw pillows tucked snugly against the backrest
    for px, col in pillows:
        sm.box((px - 0.19, 0.04, 0.42), (px + 0.19, 0.16, 0.65), WALL_T, col)
    sm.solid((-hw - 0.08, -0.41, 0), (hw + 0.08, 0.38, 0.62))
    s.occupies((-hw - 0.08, -0.41, 0), (hw + 0.08, 0.38, 0.66))
    sm.make()


# Sofa A: along south edge of pit, facing NORTH (+y -> facing=180 in Set? Wait: Set local -y maps to facing+270? Let's verify!)
# Convention in sets.py: Set(p, ..., facing) rotates local +x to (cos(facing), sin(facing))? Let's check sets.Set directly:
#   In village_dillimore.py: facing=180 puts local -y toward WEST (-x). Facing=90 puts local -y toward SOUTH (-y)? No, local +y is north!
#   Wait: in village_dillimore.py: oven at (-10.55, Y0) facing=90 has oven mouth facing +y (local -y maps to +y? Wait: in oven, front is at y=-0.88!).
#   So Set(..., facing) maps local -y to direction `facing`!
#   Therefore:
#     facing = 90  -> local -y faces +y (NORTH)!
#     facing = 0   -> local -y faces +x (EAST)!
#     facing = 270 -> local -y faces -y (SOUTH)!
#     facing = 180 -> local -y faces -x (WEST)!
SOFA_A_POS = (-1.95, -4.05)   # faces NORTH (+y) straight across coffee table toward the CRT TV!
modular_sofa(*SOFA_A_POS, 90, width=2.24, seed=2, pillows=[(-0.82, MUSTARD), (0.82, MUSTARD_LIGHT)])

SOFA_B_POS = (-3.85, -2.55)   # faces EAST (+x) straight across coffee table toward bead curtain & feature wallpaper!
modular_sofa(*SOFA_B_POS, 0, width=1.82, seed=3, pillows=[(-0.62, MUSTARD_LIGHT), (0.62, BROWN)])

# Low 1974 walnut & smoked-amber-glass coffee table centered cleanly in front of BOTH sofas
CT_X, CT_Y = -2.05, -2.55
ct = sets.Set(p, 'coffee table', (CT_X, CT_Y, F), 270, 4)
cm = ct.mesh
cm.box((-0.56, -0.40, 0.31), (0.56, 0.40, 0.35), WALNUT_T, (214, 178, 140))        # walnut apron frame
cm.box((-0.46, -0.30, 0.345), (0.46, 0.30, 0.36), WALL_T, (132, 92, 52))           # smoked-amber glass inlay
for lx in (-0.48, 0.42):
    for ly in (-0.32, 0.26):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.31), WALNUT_T, (164, 126, 88))
# Lived-in coffee-table props: amber glass ashtray, retro magazines, mustard ceramic bowl, two mugs
cm.rod((-0.24, 0.10, 0.36), (-0.24, 0.10, 0.40), 0.085, WALL_T, ORANGE_SOFT, sides=10)
cm.rod((-0.24, 0.10, 0.39), (-0.24, 0.10, 0.405), 0.06, WALL_T, (92, 46, 22), sides=10)
cm.box((0.08, -0.20, 0.36), (0.36, 0.02, 0.376), WALL_T, CREAM)
cm.box((0.12, -0.16, 0.376), (0.38, 0.06, 0.390), WALL_T, MUSTARD_LIGHT)
cm.vessel((0.14, 0.18, 0.36), 0.09, 0.10, 0.012, 0.055, MUSTARD, (214, 118, 44))
cm.solid((-0.56, -0.40, 0), (0.56, 0.40, 0.36))
ct.occupies((-0.56, -0.40, 0), (0.56, 0.40, 0.48))
cm.make()
sets.cup(p, (CT_X - 0.18, CT_Y - 0.16, F + 0.36), 25, CREAM, mug=True, seed=5)
sets.cup(p, (CT_X - 0.36, CT_Y - 0.06, F + 0.36), 140, MUSTARD, mug=True, seed=6)

# Cozy round mustard velvet pouf/ottoman on the open edge of the sunken conversation pit
pouf = sets.Set(p, 'mustard pouf', (-1.00, -1.62, F), 270, 6)
pfm = pouf.mesh
pfm.rod((0, 0, 0.0), (0, 0, 0.04), 0.25, WALNUT_T, (172, 132, 92), sides=12)
pfm.rod((0, 0, 0.04), (0, 0, 0.34), 0.27, WALL_T, MUSTARD, sides=12, end_radius=0.28)
pfm.rod((0, 0, 0.34), (0, 0, 0.37), 0.28, WALL_T, MUSTARD_LIGHT, sides=12, end_radius=0.22)
pfm.solid((-0.26, -0.26, 0), (0.26, 0.26, 0.37))
pouf.occupies((-0.28, -0.28, 0), (0.28, 0.28, 0.40))
pfm.make()

# Mid-century brass tripod floor globe lamp beside Sofa A's east end (clear of cactus 42!)
flamp = sets.Set(p, 'floor globe lamp', (-0.56, -4.30, F), 270, 7)
fm = flamp.mesh
for k in range(3):
    a = k * 2 * math.pi / 3.0 + 0.4
    fm.rod((0.20 * math.cos(a), 0.20 * math.sin(a), 0.0), (0, 0, 0.56), 0.014, WALL_T, BRASS, sides=6)
fm.rod((0, 0, 0.50), (0, 0, 1.38), 0.016, WALL_T, BRASS, sides=8)
globe_lamp_head(fm, 0, 0, 1.50, r=0.145, col=(255, 224, 162))
fm.solid((-0.18, -0.18, 0), (0.18, 0.18, 1.64))
flamp.occupies((-0.20, -0.20, 0), (0.20, 0.20, 1.66))
fm.make()

# 2. WALNUT TV CREDENZA on the exact solid north-wall pier between the two backyard windows (-2.023 to -0.609)
TV_X, TV_Y = -1.32, Y1 - 0.28
cred = sets.Set(p, 'tv credenza', (TV_X, TV_Y, F), 270, 10)
crm = cred.mesh
crm.box((-0.62, -0.24, 0.14), (0.62, 0.24, 0.56), WALNUT_T, (214, 178, 140))
for u in (-0.30, 0.30):
    crm.box((u - 0.26, -0.255, 0.19), (u + 0.26, -0.24, 0.51), WALNUT_T, (182, 140, 100))
    crm.rod((u, -0.27, 0.35), (u + 0.01, -0.27, 0.35), 0.022, WALL_T, BRASS, sides=6)
for lx in (-0.54, 0.50):
    for ly in (-0.18, 0.14):
        crm.rod((lx + 0.02, ly + 0.02, 0.0), (lx + 0.02, ly + 0.02, 0.14), 0.022, WALNUT_T, (148, 110, 74), sides=6)
crm.solid((-0.62, -0.25, 0), (0.62, 0.25, 0.56))
cred.occupies((-0.62, -0.25, 0), (0.62, 0.25, 0.55))
crm.make()
# Vintage wood-grain CRT TV (1752 swank_tv_3, screen at -y -> facing 270 faces SOUTH directly toward Sofa A!)
tv_s = sets.Set(p, 'tv set', (TV_X, TV_Y, F + 0.56), 270, 11)
tv = tv_s.game(1752, 0, 0, 0)
tv_s.solid_game(tv, 0, 0)
tv_s.mesh.make()

# 3. TWO-TIER BRASS & SMOKED-GLASS BAR TROLLEY (right beside the sunken conversation corner & facing the room!)
BAR_X, BAR_Y = -0.05, -2.95
bar = sets.Set(p, 'bar trolley', (BAR_X, BAR_Y, F), 180, 15)
bm = bar.mesh
# Caster wheels + slender brass corner posts
for lx in (-0.36, 0.36):
    for ly in (-0.21, 0.21):
        bm.rod((lx, ly - 0.015, 0.035), (lx, ly + 0.015, 0.035), 0.035, WALL_T, (44, 38, 34), sides=8)
        bm.rod((lx, ly, 0.06), (lx, ly, 0.80), 0.012, WALL_T, BRASS, sides=6)
# Lower & upper brass frames + smoked-glass shelves
for sz in (0.20, 0.72):
    bm.box((-0.38, -0.23, sz), (0.38, 0.23, sz + 0.02), WALNUT_T, (198, 162, 124))
    bm.box((-0.34, -0.19, sz + 0.02), (0.34, 0.19, sz + 0.03), WALL_T, (124, 90, 56))
# Brass bottle guard rails around upper & lower shelves
for sz in (0.29, 0.80):
    bm.rod((-0.36, -0.21, sz), (0.36, -0.21, sz), 0.008, WALL_T, BRASS, sides=6)
    bm.rod((-0.36, 0.21, sz), (0.36, 0.21, sz), 0.008, WALL_T, BRASS, sides=6)
    bm.rod((-0.36, -0.21, sz), (-0.36, 0.21, sz), 0.008, WALL_T, BRASS, sides=6)
    bm.rod((0.36, -0.21, sz), (0.36, 0.21, sz), 0.008, WALL_T, BRASS, sides=6)
# Push handle on one end
bm.rod((-0.38, -0.21, 0.80), (-0.46, -0.21, 0.86), 0.012, WALL_T, BRASS, sides=6)
bm.rod((-0.38, 0.21, 0.80), (-0.46, 0.21, 0.86), 0.012, WALL_T, BRASS, sides=6)
bm.rod((-0.46, -0.21, 0.86), (-0.46, 0.21, 0.86), 0.014, WALNUT_T, (168, 126, 86), sides=8)
# Upper deck bottles, decanter, soda syphon, ice bucket, tumblers
bm.box((-0.24, -0.06, 0.75), (-0.12, 0.06, 0.90), WALL_T, (196, 114, 34))       # square amber whisky decanter
bm.rod((-0.18, 0.0, 0.90), (-0.18, 0.0, 0.97), 0.026, WALL_T, (218, 146, 54), sides=8)
bm.rod((-0.02, -0.08, 0.75), (-0.02, -0.08, 0.94), 0.042, WALL_T, (72, 112, 56), sides=8)   # green bottle
bm.rod((-0.02, -0.08, 0.94), (-0.02, -0.08, 1.01), 0.016, WALL_T, (72, 112, 56), sides=8)
bm.rod((0.11, -0.05, 0.75), (0.11, -0.05, 0.93), 0.038, WALL_T, (108, 62, 32), sides=8)     # brown bottle
bm.rod((0.11, -0.05, 0.93), (0.11, -0.05, 1.00), 0.015, WALL_T, (108, 62, 32), sides=8)
bm.rod((0.24, 0.04, 0.75), (0.24, 0.04, 0.90), 0.068, WALL_T, CHROME, sides=10)             # chrome ice bucket
# Four amber-tinted lowball glasses
for gx, gy in ((0.06, 0.12), (0.16, 0.12), (0.26, -0.10), (-0.06, 0.12)):
    bm.rod((gx, gy, 0.75), (gx, gy, 0.83), 0.032, WALL_T, (232, 198, 134), sides=8)
# Lower deck spare bottles & stack of coasters
bm.rod((-0.18, 0.02, 0.23), (-0.18, 0.02, 0.44), 0.044, WALL_T, (64, 96, 52), sides=8)
bm.rod((0.02, -0.04, 0.23), (0.02, -0.04, 0.42), 0.042, WALL_T, (186, 98, 36), sides=8)
bm.rod((0.22, 0.04, 0.23), (0.22, 0.04, 0.28), 0.06, WALL_T, MUSTARD, sides=8)
bm.solid((-0.44, -0.23, 0), (0.38, 0.23, 0.88))
bar.occupies((-0.46, -0.23, 0), (0.38, 0.23, 1.02))
bm.make()

# 4. WALNUT ARCHWAY & 1974 WOODEN BEAD CURTAIN (runs N-S at x = 1.30; facing=270 keeps local Y = building Y!)
arch = sets.Set(p, 'bead curtain arch', (DIV_X, (DIV_Y0 + DIV_Y1) / 2, F), 270, 20)
am = arch.mesh
_ym = (DIV_Y0 + DIV_Y1) / 2
am.box((-0.07, DIV_Y0 - _ym, 0.0), (0.07, ARCH_Y0 - _ym, CEIL_H), WALNUT_T, (192, 152, 114))
am.box((-0.07, ARCH_Y1 - _ym, 0.0), (0.07, DIV_Y1 - _ym, CEIL_H), WALNUT_T, (192, 152, 114))
am.box((-0.08, DIV_Y0 - _ym, ARCH_HEAD - F), (0.08, DIV_Y1 - _ym, CEIL_H), WALNUT_T, (186, 146, 108))
am.box((-0.085, ARCH_Y0 - _ym, ARCH_HEAD - F - 0.015), (0.085, ARCH_Y1 - _ym, ARCH_HEAD - F + 0.005), WALL_T, BRASS)
am.solid((-0.07, DIV_Y0 - _ym, 0), (0.07, ARCH_Y0 - _ym, CEIL_H))
am.solid((-0.07, ARCH_Y1 - _ym, 0), (0.07, DIV_Y1 - _ym, CEIL_H))
am.make()

# Visual-only hanging strands of wooden beads (zero collision so CJ & NPCs walk right through!)
beads = sets.Set(p, 'bead curtain', (DIV_X, (ARCH_Y0 + ARCH_Y1) / 2, F), 270, 21)
bdm = beads.mesh
span = ARCH_Y1 - ARCH_Y0 - 0.04
n_strands = 22
palette = (ORANGE, MUSTARD, BROWN, (226, 174, 82), (176, 82, 34), WALNUT)
# Brass curtain bar
bdm.rod((0, -span / 2 - 0.02, ARCH_HEAD - F - 0.025), (0, span / 2 + 0.02, ARCH_HEAD - F - 0.025), 0.014, WALL_T, BRASS, sides=6)
for i in range(n_strands):
    u = -span / 2 + (i + 0.5) * (span / n_strands)
    edge_drop = 1.0 - abs(u) / (span / 2)
    strand_len = 0.72 + 0.90 * (1.0 - 0.42 * edge_drop)   # sculpted arch opening inviting you right through!
    z_top = ARCH_HEAD - F - 0.05
    z_cur = z_top
    k = 0
    while z_cur > z_top - strand_len:
        col = palette[(i + k) % len(palette)]
        big = (k % 3 == 0)
        r = 0.020 if big else 0.013
        bh = 0.046 if big else 0.032
        bdm.box((-r, u - r, z_cur - bh), (r, u + r, z_cur), WALL_T, col)
        z_cur -= bh + 0.044
        k += 1
bdm.make()

# 5. ROUND 1974 WALNUT TULIP DINING TABLE & TWO CHAIRS (east dining nook framed by the feature wallpaper!)
DT_X, DT_Y = 2.78, -0.95
dt = sets.Set(p, 'dining table', (DT_X, DT_Y, F), 270, 25)
dtm = dt.mesh
dtm.rod((0, 0, 0.705), (0, 0, 0.745), 0.46, WALNUT_T, (220, 186, 148), sides=12)     # round walnut tabletop
dtm.rod((0, 0, 0.66), (0, 0, 0.705), 0.40, WALNUT_T, (176, 138, 98), sides=12)
dtm.rod((0, 0, 0.04), (0, 0, 0.66), 0.048, WALL_T, BRASS, sides=8)                  # slim brushed brass pedestal
dtm.rod((0, 0, 0.0), (0, 0, 0.045), 0.28, WALL_T, BRASS, sides=12, end_radius=0.14)
# Mustard ceramic centerpiece + two orange stoneware plates
dtm.vessel((0, 0, 0.745), 0.10, 0.12, 0.015, 0.06, MUSTARD, (218, 128, 48))
dtm.rod((-0.02, 0.26, 0.745), (-0.02, 0.26, 0.758), 0.105, WALL_T, ORANGE_SOFT, sides=10)
dtm.rod((0.02, -0.26, 0.745), (0.02, -0.26, 0.758), 0.105, WALL_T, ORANGE_SOFT, sides=10)
dtm.solid((-0.40, -0.40, 0), (0.40, 0.40, 0.745))
dt.occupies((-0.46, -0.46, 0), (0.46, 0.46, 0.86))
dtm.make()
sets.cup(p, (DT_X + 0.16, DT_Y + 0.22, F + 0.745), 20, CREAM, mug=True, seed=26)
sets.cup(p, (DT_X - 0.16, DT_Y - 0.22, F + 0.745), 190, MUSTARD_LIGHT, mug=True, seed=27)

# Two rest_chair (1720, front is -y!) facing the dining table cleanly along Y
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing

# 1720 rest_chair front is -y: facing=270 points -y to SOUTH (-y); facing=90 points -y to NORTH (+y)!
CHAIR_N = (DT_X, DT_Y + 0.82)   # faces SOUTH toward table (clear of table box!)
CHAIR_S = (DT_X, DT_Y - 0.82)   # faces NORTH toward table (clear of table box!)
prop(1720, *CHAIR_N, 270)
prop(1720, *CHAIR_S, 90)

# 6. WALNUT HI-FI STEREO CONSOLE & MUSTARD GLOBE TABLE LAMP (against east wallpaper wall, south of dining nook!)
HIFI_X, HIFI_Y = X1 - 0.28, -3.25
hf = sets.Set(p, 'hifi console', (HIFI_X, HIFI_Y, F), 180, 30)
hfm = hf.mesh
hfm.box((-0.78, -0.24, 0.16), (0.78, 0.24, 0.66), WALNUT_T, (216, 180, 142))
for u in (-0.42, 0.42):
    hfm.box((u - 0.30, -0.255, 0.22), (u + 0.30, -0.24, 0.60), WALNUT_T, (182, 140, 100))
for lx in (-0.70, 0.66):
    for ly in (-0.18, 0.14):
        hfm.rod((lx + 0.02, ly + 0.02, 0.0), (lx + 0.02, ly + 0.02, 0.16), 0.022, WALNUT_T, (148, 110, 74), sides=6)
# Vintage receiver (with glowing amber tuning dial) + turntable platter + leaning vinyl LP sleeves
hfm.box((-0.24, -0.18, 0.66), (0.28, 0.16, 0.79), WALNUT_T, (164, 124, 86),
        faces={'y': dict(texture=HIFI_T, colour=(255, 255, 255), fit=True)})
hfm.box((-0.70, -0.16, 0.66), (-0.30, 0.16, 0.72), WALNUT_T, (176, 134, 94))
hfm.rod((-0.50, 0.0, 0.72), (-0.50, 0.0, 0.735), 0.14, WALL_T, (38, 34, 30), sides=12)   # vinyl record
hfm.rod((-0.50, 0.0, 0.735), (-0.50, 0.0, 0.74), 0.048, WALL_T, ORANGE, sides=8)
# Crate of leaning vinyl LPs on the right end
for i, col in enumerate((ORANGE, MUSTARD, BROWN, CREAM, (182, 82, 34))):
    hfm.box((0.36 + i * 0.028, -0.14, 0.66), (0.376 + i * 0.028, 0.16, 0.96), WALL_T, col)
# Small mustard-ceramic globe table lamp on the north end of the credenza
hfm.rod((-0.62, -0.02, 0.66), (-0.62, -0.02, 0.84), 0.085, WALL_T, MUSTARD, sides=10, end_radius=0.055)
globe_lamp_head(hfm, -0.62, -0.02, 0.93, r=0.105, col=(255, 232, 178))
hfm.solid((-0.78, -0.25, 0), (0.78, 0.25, 0.79))
hf.occupies((-0.78, -0.25, 0), (0.78, 0.25, 1.06))
hfm.make()

# 7. CACTUS POTS (terracotta & mustard glazed pots with saguaro & prickly pear, arms facing cleanly into the room!)
cactus_pot(X1 - 0.38, 0.42, pot_col=TERRA, kind='saguaro', scale=1.10, facing=180, seed=40)       # tall saguaro in NE corner
cactus_pot(X1 - 0.42, -4.38, pot_col=MUSTARD, kind='prickly', scale=0.98, facing=180, seed=41)    # prickly pear in SE corner
cactus_pot(-4.22, -4.40, pot_col=TERRA, kind='prickly', scale=0.92, facing=0, seed=42)            # prickly pear in SW corner
cactus_pot(-3.32, 0.50, pot_col=MUSTARD, kind='saguaro', scale=0.88, facing=270, seed=43)         # saguaro outside porch door swing!

# 8. OPAL GLOBE PENDANTS, FLUSH ENTRY DOME & BRASS WALL SCONCES from sets.py ('More variety')
sets.ceiling_lamps(p, (CT_X - 0.26, CT_Y + 0.06, F), 270, CEIL_H, rows=1, columns=1, style='globe', colour=(255, 236, 194), seed=50)
sets.ceiling_lamps(p, (CT_X + 0.26, CT_Y - 0.08, F), 270, CEIL_H, rows=1, columns=1, style='globe', colour=(255, 224, 166), seed=51)
sets.ceiling_lamps(p, (DT_X, DT_Y, F), 270, CEIL_H, rows=1, columns=1, style='globe', colour=(255, 236, 192), seed=52)
sets.ceiling_lamps(p, (-2.85, 0.15, F), 270, CEIL_H, rows=1, columns=1, style='dome', colour=(255, 240, 206), seed=53)
sets.wall_lamp(p, (2.45, Y1, F), 270, z=1.55, style='sconce', colour=(255, 226, 174), seed=55)
sets.wall_lamp(p, (3.10, Y0, F), 90, z=1.55, style='sconce', colour=(255, 226, 174), seed=56)

# 9. WALL DECOR: starburst clock on feature wallpaper wall, desert sunset art, tiny 1974 bowling card, striped welcome mats
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'wall ' + name, (x, y, F), facing, 60)
    q = [(-width / 2, -0.02, z - F - height / 2), (width / 2, -0.02, z - F - height / 2),
         (width / 2, -0.02, z - F + height / 2), (-width / 2, -0.02, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Real 3D circular 1974 brass-sunburst wall clock on the east wallpaper wall (ZERO white square corners!)
clk_s = sets.Set(p, 'sunburst clock', (X1 - 0.015, HIFI_Y, F + 1.56), 180, 61)
clm = clk_s.mesh
# 12 alternating long/short brass sunburst rays + walnut tips radiating outward
for k in range(12):
    a = k * math.pi / 6.0
    r1 = 0.31 if k % 2 == 0 else 0.25
    clm.rod((0.16 * math.cos(a), 0.01, 0.16 * math.sin(a)), (r1 * math.cos(a), 0.01, r1 * math.sin(a)), 0.008, WALL_T, BRASS, sides=5)
    if k % 2 == 0:
        clm.rod((r1 * math.cos(a), 0.01, r1 * math.sin(a)), ((r1 + 0.04) * math.cos(a), 0.01, (r1 + 0.04) * math.sin(a)), 0.018, WALNUT_T, (186, 138, 92), sides=6, end_radius=0.006)
# Circular walnut drum bezel
clm.rod((0, 0.02, 0), (0, -0.02, 0), 0.175, WALNUT_T, (164, 120, 80), sides=16)
# Circular clock face polygon mapped cleanly to dh_clock (0..1)
_r = 0.155
_n = 16
for i in range(_n):
    a0, a1 = 2 * math.pi * i / _n, 2 * math.pi * (i + 1) / _n
    clm.face(
        [(0, -0.024, 0), (_r * math.cos(a1), -0.024, _r * math.sin(a1)), (_r * math.cos(a0), -0.024, _r * math.sin(a0))],
        (0, -1, 0), CLOCK_T,
        uv=[(0.5, 0.5), (0.5 + 0.48 * math.cos(a1), 0.5 - 0.48 * math.sin(a1)), (0.5 + 0.48 * math.cos(a0), 0.5 - 0.48 * math.sin(a0))],
        light=1.05,
    )
clm.make()
# Framed desert sunset print on the south painted wall between front door and south big window (0.555..1.359 -> wait 0.8m wide!)
# Actually hang it on the walnut north wall pier? No, TV is there! Hang on the east wallpaper wall above dining table!
sets.picture(p, (X1, DT_Y, F), 180, image=art, width=1.12, height=0.64, z=1.42, frame=WALNUT_DARK, mount=0.04)
# Tiny lived-in story card beside the porch door (x = -4.70, y = -2.69 solid pier between the two west windows!)
hang(X0 + 0.01, -2.69, F + 1.44, 0, CARD_T, 0.34, 0.34, 'card')

# Striped woven brown-orange-mustard welcome mats inside both doors
mats = sets.Set(p, 'welcome mats', (0, 0, 0), 270, 70)
mats.mesh.face([(-4.60, DOOR_W_C - 0.44, F + 0.006), (-3.92, DOOR_W_C - 0.44, F + 0.006),
                (-3.92, DOOR_W_C + 0.44, F + 0.006), (-4.60, DOOR_W_C + 0.44, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_S_C - 0.44, -4.74, F + 0.006), (DOOR_S_C + 0.44, -4.74, F + 0.006),
                (DOOR_S_C + 0.44, -4.08, F + 0.006), (DOOR_S_C - 0.44, -4.08, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (life.Home: 3 locals with moving day plans!)
h = life.Home(p, radius=45)
# Street entry via the SOUTH front steps (guaranteed smooth 20 cm steps from z=-1.71 down to -2.43!)
h.point('street', DOOR_S_C, -7.85, -2.43)
h.point('steps_top', DOOR_S_C, -5.60, -1.73)
h.point('foyer_s', DOOR_S_C, -3.55, F)
h.point('mid_e', 1.85, -2.20, F)
h.point('mid_n', 1.85, -0.05, F)        # right inside the bead-curtained archway!
h.point('dining_w', 1.98, -0.95, F)
h.point('dining_n_pt', 1.92, -0.02, F)
h.point('dining_s_pt', 1.92, -1.88, F)
h.point('hifi_pt', 2.55, -3.25, F)
h.point('bar_pt', 0.85, -2.95, F)
h.point('pit_entry', -0.25, -1.05, F)
h.point('pit_mid', -1.95, -1.05, F)
h.point('pit_nw', -3.05, -1.05, F)
h.point('pit_sw', -3.05, -3.30, F)
h.point('hall_w', -2.65, 0.15, F)
h.point('sofa_a_pt', -1.95, -3.30, F)
h.point('sofa_b_pt', -3.05, -2.55, F)
h.point('tv_pt', -1.32, -0.35, F)
h.point('cactus_pt', 2.08, 0.45, F)

h.link('street', 'steps_top', 'foyer_s', 'mid_e', 'mid_n', 'hall_w')
h.link('mid_e', 'hifi_pt')
h.link('mid_n', 'dining_w', 'dining_n_pt')
h.link('dining_w', 'dining_s_pt')
h.link('mid_n', 'cactus_pt')
h.link('mid_e', 'bar_pt')
h.link('mid_n', 'pit_entry', 'pit_mid', 'hall_w')
h.link('pit_mid', 'tv_pt')
h.link('pit_mid', 'pit_nw', 'sofa_b_pt', 'pit_sw', 'sofa_a_pt')

# Spots (matching seat heights: sofas=0.42 m -> up=0.05, dining chairs=0.45 m -> up=0.08)
h.spot('sofa_a', 'sofa_a_pt', (SOFA_A_POS[0], SOFA_A_POS[1] + 0.08), (0, 1), 'sit', F, up=0.05)
h.spot('sofa_b', 'sofa_b_pt', (SOFA_B_POS[0] + 0.08, SOFA_B_POS[1]), (1, 0), 'sit', F, up=0.05)
# Approach chairs from side-clear spots so the standing point clears the round tabletop cleanly
h.spot('dining_n', 'dining_n_pt', (CHAIR_N[0] - 0.04, CHAIR_N[1] + 0.02), (0, -1), 'at_table', F, up=0.08)
h.spot('dining_s', 'dining_s_pt', (CHAIR_S[0] - 0.04, CHAIR_S[1] - 0.02), (0, 1), 'at_table', F, up=0.08)
h.spot('bar_look', 'bar_pt', (0.62, -2.95), (-1, 0), 'look', F)
h.spot('hifi_look', 'hifi_pt', (2.82, -3.25), (1, 0), 'look', F)
h.spot('tv_look', 'tv_pt', (-1.32, -0.35), (0, 1), 'look', F)
h.spot('cactus_look', 'cactus_pt', (2.68, 0.45), (1, 0), 'look', F)

# Away points down the concrete sidewalk out of sight around the house corners
h.away(11.0, -7.85, -2.43)
h.away(-10.5, -7.85, -2.85)

# 3 locals with varied, lively day plans (no two share a single-spot hour or exceed action animations!)
h.person(158, 'man', {
    0: 'out',
    7: 'dining_n',
    9: 'out',
    12: ('dining_n', 'tv_look'),
    15: ('sofa_a', 'bar_look'),
    18: ('sofa_a', 'dining_n'),
    21: 'tv_look',
    23: 'out',
})
h.person(196, 'woman', {
    0: 'out',
    8: ('dining_s', 'cactus_look'),
    11: ('sofa_b', 'hifi_look'),
    13: 'out',
    16: ('dining_s', 'sofa_b'),
    19: ('sofa_b', 'dining_s'),
    22: 'out',
})
h.person(182, 'man', {
    0: 'out',
    10: 'bar_look',
    14: 'out',
    17: ('hifi_look', 'bar_look'),
    20: 'out',
})

# Vintage 1974 walnut hi-fi stereo (by hand; proposed station Master Sounds 98.3 — not yet in BRIEF.md table, distinct from Fort Carson's K-Rose & K-DST)
music.add(p, 'stereo', (HIFI_X - 0.20, HIFI_Y, F + 0.72), 'Master Sounds 98.3', hours=(0, 0), volume=0.45, reach=12)

# ---------------------------------------------------------------------------------------------------- zone, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.DesertHouseCarson]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(DOOR_S_C, -8.0, -2.1)
p.opening((-4.844, DOOR_W[0], F), (X0, DOOR_W[1], DOOR_W[2]), axis=0)
p.opening((DOOR_S[0], -4.977, F), (DOOR_S[1], Y0, DOOR_S[2]), axis=1)
for a, b in WEST_WINDOWS:
    p.opening((-4.844, a, SILL), (X0, b, HEAD), axis=0)
for a, b in SOUTH_WINDOWS:
    p.opening((a, -4.977, SILL), (b, Y0, HEAD), axis=1)
for a, b in NORTH_WINDOWS:
    p.opening((a, Y1, SILL), (b, 1.023, HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'porch door inside': (-3.65, DOOR_W_C),
    'front door inside': (DOOR_S_C, -3.55),
    'porch outside': (-5.80, DOOR_W_C),
    'steps outside': (DOOR_S_C, -7.80),
    'sofa corner': (-1.95, -3.30),
    'coffee table': (-0.95, -2.55),
    'bar trolley': (0.85, -2.95),
    'bead curtain': (DIV_X, -0.05),
    'dining table': (2.00, -0.95),
    'hifi console': (2.60, -3.25),
    'tv credenza': (-1.32, -0.30),
}.items()}

EYES = [local(*q) for q in (
    (-3.65, DOOR_W_C, F + 1.55),
    (DOOR_S_C, -3.55, F + 1.55),
    (-1.95, -1.25, F + 1.55),
    (-0.45, -1.20, F + 1.55),
    (1.85, -0.10, F + 1.55),
    (1.85, -2.20, F + 1.55),
    (2.55, -3.25, F + 1.55),
    (0.85, -2.95, F + 1.55),
    (-1.32, -0.35, F + 1.55),
    (2.00, -0.95, F + 1.55),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((1.85, -16.5, F + 1.45), (0.85, -4.8, F + 1.15), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    porch = look((-12.5, -1.2, F + 1.25), (-4.7, -0.8, F + 1.10), (1280, 800), 60)
    porch.save(os.path.join(folder, 'porch.png'))
    above = look((-0.42, -1.95, 13.5), (-0.42, -1.92, F), (1280, 800), 50, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.15, 0.35, F + 1.48), (1.85, -2.45, F + 0.85), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((3.30, -4.25, F + 1.45), (-2.35, -1.85, F + 0.82), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra shot looking straight through the bead curtain toward the feature wallpaper wall & dining nook
    curtain = look((-0.45, -0.05, F + 1.40), (3.55, -0.45, F + 0.96), (1280, 800), 76)
    curtain.save(os.path.join(folder, 'curtain.png'))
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
