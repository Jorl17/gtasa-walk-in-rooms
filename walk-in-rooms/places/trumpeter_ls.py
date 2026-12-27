"""The House of Arthur Bell, retired jazz trumpeter, in Glen Park, Los Santos (1992).

A tall Spanish-Mission stucco house (glenphouse02_lax, swapped via Swap= since the model appears 6 times on the map)
with deep oxblood Venetian plaster walls from floor to ceiling, dark walnut floorboards, exposed ceiling beams,
a real recessed brick fireplace tied to the outside chimney, a warm corner home bar with brass footrail and stools,
a floor-to-ceiling vinyl record library with turntable and stereo speakers, a worn leather armchair and velvet sofa
around a patterned burgundy rug, a hand-built double bass and brass trumpets, framed posters of invented 1992 jazz
clubs, smoky brass wall sconces, a tiled ground-level back-door mudroom, and a U-shaped wooden staircase climbing
into the sunny second-floor tower listening loft overlooking Glen Park.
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
import scene
import sets
import stairs
import txd
from place import Place

p = Place('TrumpeterLS', 'glenphouse02_lax', (1905, -1110), 102260, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of glenphouse02_lax (aligned with world axes: rows = I, ANGLE = 0):
# Ground (laeglenpark01) is flat at z = -4.461 everywhere under the house.
# Porch brick floor is at z = -3.469 (4 steps down to -4.242 at x = -0.33..1.34, y = -5.97..-4.69).
F = -3.42            # Main salon floor (4.9 cm above brick porch -3.469, 1.04 m above ground)
F_LOW = -4.38        # Back-door mudroom landing (8.1 cm above ground -4.461)
F_MID = -1.40        # U-stair mid-landing
F_TOP = 0.65         # Upper tower loft floor (7.3 cm above collision box bottom 0.577)
H = -0.22            # Main salon ceiling (3.23 m high)
H_VEST = -0.95       # Back-door vestibule ceiling (3.43 m high)
H_TOP = 3.12         # Upper tower loft ceiling (2.47 m high)

# Main salon inner walls (inside comptwall10 outer planes)
X0, X0_BAY = -7.02, -7.82
Y_BAY = 1.62
X1 = 2.15
Y0, Y0_DOOR, Y1 = -2.92, -2.22, 5.74
X_DOOR_ALC = -0.86

# Back-door mudroom vestibule (ground level, north-east)
XV0, XV1 = 2.15, 4.08
YV0, YV1 = 4.44, 5.74

# Stairwell shaft & upper tower loft (inside tower outer walls x=2.492..7.312, y=-1.609..4.391)
XT0, XT1 = 2.68, 7.14
YT0, YT1 = -1.42, 4.22
SF1_X0, SF1_X1 = 2.72, 3.82
SF2_X0, SF2_X1 = 3.92, 4.94
STAIR_Y0, STAIR_Y1 = -0.27, 2.85
MID_Y0 = -1.40

# Exact measured doors and windows on glenphouse02_lax
DOOR_F_RAW = (0.055, 1.406, -3.469, -0.852)
DOOR_F_C = 0.73
DOOR_F = (DOOR_F_C - 0.445, DOOR_F_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

DOOR_B_RAW = (2.289, 3.773, -4.469, -1.664)
DOOR_B_C = 3.03
DOOR_B = (DOOR_B_C - 0.445, DOOR_B_C + 0.445, F_LOW + 2.07)

W_SW = (-5.336, -4.453, -1.898, -0.812)   # south wall, y=-3.070
W_SM = (-3.289, -1.594, -1.930, -1.000)   # south wall, y=-3.070
W_NW = (-5.805, -3.805, -2.984, -1.734)   # north wall, y=5.891
W_NM = (-1.445, -0.156, -2.875, -1.547)   # north wall, y=5.891
W_TS = (5.094, 6.039, 1.406, 2.398)       # tower south wall, y=-1.609
W_TE = (0.406, 2.383, 1.789, 2.609)       # tower east wall, x=7.312

# ---------------------------------------------------------------------------------------------------- colours & textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


RED_WALL = (118, 34, 36)
CREAM = (238, 226, 198)
GOLD = (212, 168, 76)
BRASS = (196, 158, 72)
INK = (32, 24, 22)
WHITE = sets.WHITE

# Note: In sets.py, Mesh.box/face multiplies vertex light by colour/255, which is subtle in scene.py.
# Using dedicated dark walnut, brass, dark-iron & plaster textures ensures rich true colours EVERYWHERE!
rng = np.random.RandomState(42)

# Seamless deep oxblood Venetian plaster (periodic harmonic mottling -> ZERO tile seams!)
yy, xx = np.mgrid[0:128, 0:128] * (2 * math.pi / 128)
mottle = (7.0 * np.sin(xx + 0.5) * np.cos(yy + 1.1)
          + 5.0 * np.sin(2 * xx - yy + 0.4)
          + 3.5 * np.cos(xx + 3 * yy - 0.8)
          + 2.5 * np.sin(4 * xx + 2 * yy))
plaster = np.zeros((128, 128, 3), dtype=float)
plaster[:, :] = RED_WALL
plaster += mottle[:, :, None] * np.array([1.0, 0.35, 0.35])
plaster += rng.normal(0, 2.8, (128, 128, 1))
PLASTER_T = p.texture('jt_redwall', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Rich dark espresso walnut wood texture for trim, bar, shelves, balustrades, frames & desk
dk_arr = np.zeros((128, 128, 3), dtype=float)
dk_arr[:, :] = (66, 40, 26)
for y_ in range(128):
    dk_arr[y_, :] += 4.5 * math.sin(y_ * 2 * math.pi / 16) + rng.uniform(-3, 3)
dk_arr += rng.normal(0, 2.2, (128, 128, 1))
WALNUT_T = p.texture('jt_dkwood', Image.fromarray(np.clip(dk_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm antique brass texture for sconces, rails, footrail & trumpets
br_arr = np.zeros((64, 64, 3), dtype=float)
br_arr[:, :] = (198, 156, 68)
br_arr += rng.normal(0, 4.0, (64, 64, 1))
BRASS_T = p.texture('jt_brass', Image.fromarray(np.clip(br_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark charcoal iron / slate / firebox interior texture
ir_arr = np.full((64, 64, 3), (44, 40, 38), float) + rng.normal(0, 3.0, (64, 64, 1))
DARK_T = p.texture('jt_dark', Image.fromarray(np.clip(ir_arr, 0, 255).astype(np.uint8)), plain=True)

# Glowing fireplace embers texture
em_arr = np.full((64, 64, 3), (196, 62, 22), float)
ey_, ex_ = np.mgrid[0:64, 0:64]
em_glow = np.sin(ex_ * 0.45) * np.cos(ey_ * 0.45)
em_arr[:, :, 0] += 48 * em_glow
em_arr[:, :, 1] += 54 * np.maximum(0, em_glow)
EMBER_T = p.texture('jt_ember', Image.fromarray(np.clip(em_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm cream plaster for ceilings
ceil_arr = np.full((64, 64, 3), (222, 208, 184), float) + rng.normal(0, 3.5, (64, 64, 1))
PAINT = p.texture('jt_paint', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark walnut floorboards
w_arr = np.zeros((128, 128, 3), dtype=float)
w_arr[:, :] = (102, 66, 42)
for row in range(8):
    y0 = row * 16
    w_arr[y0:y0 + 16, :] += rng.uniform(-11, 11)
    for sy in range(y0 + 1, y0 + 15):
        w_arr[sy, :] += rng.uniform(-4, 4)
    w_arr[y0:y0 + 1, :] = (38, 22, 14)
    joint = (row * 47 + 23) % 128
    w_arr[y0:y0 + 16, joint:joint + 1] = (40, 24, 16)
w_arr += rng.normal(0, 2.5, (128, 128, 1))
FLOOR_T = p.texture('jt_walnut', Image.fromarray(np.clip(w_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm honey oak for stair treads & tabletops
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (156, 108, 66)
for row in range(8):
    y0 = row * 16
    oak_arr[y0:y0 + 16, :] += rng.uniform(-9, 9)
    oak_arr[y0:y0 + 1, :] = (88, 56, 34)
oak_arr += rng.normal(0, 2.8, (128, 128, 1))
OAK_T = p.texture('jt_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Mudroom quarry terracotta tile
tile = Image.new('RGB', (128, 128), (138, 76, 56))
dt = ImageDraw.Draw(tile)
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(92, 68, 56), width=2)
    dt.line((g, 0, g, 127), fill=(92, 68, 56), width=2)
t_arr = np.asarray(tile, float) + rng.normal(0, 5, (128, 128, 1))
MUDTILE_T = p.texture('jt_mudtile', Image.fromarray(np.clip(t_arr, 0, 255).astype(np.uint8)), plain=True)

# Aged dark red fireplace brick
brick = Image.new('RGB', (128, 128), (146, 134, 122))
db = ImageDraw.Draw(brick)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = (int(128 + rng.randint(-16, 16)), int(58 + rng.randint(-12, 12)), int(44 + rng.randint(-10, 10)))
        db.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
b_arr = np.asarray(brick, float) + rng.normal(0, 6, (128, 128, 1))
BRICK_T = p.texture('jt_brick', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# Ornamental burgundy & gold Persian-style woven rug (NOT dirt, NOT checked!)
rug = Image.new('RGB', (256, 256), (118, 28, 30))
dr = ImageDraw.Draw(rug)
dr.rectangle((6, 6, 249, 249), outline=GOLD, width=5)
dr.rectangle((18, 18, 237, 237), outline=(36, 48, 68), width=12)
dr.rectangle((32, 32, 223, 223), outline=CREAM, width=3)
dr.rectangle((40, 40, 215, 215), outline=GOLD, width=2)
for k in range(32, 224, 18):
    for cx_, cy_ in ((k + 9, 24), (k + 9, 231), (24, k + 9), (231, k + 9)):
        dr.polygon([(cx_, cy_ - 5), (cx_ + 5, cy_), (cx_, cy_ + 5), (cx_ - 5, cy_)], fill=GOLD)
dr.polygon([(128, 62), (186, 128), (128, 194), (70, 128)], fill=(36, 48, 68), outline=GOLD, width=4)
dr.polygon([(128, 86), (164, 128), (128, 170), (92, 128)], fill=(154, 48, 38), outline=CREAM, width=3)
dr.polygon([(128, 110), (144, 128), (128, 146), (112, 128)], fill=GOLD)
for sx, sy in ((42, 42), (213, 42), (42, 213), (213, 213)):
    dx = 1 if sx < 128 else -1
    dy = 1 if sy < 128 else -1
    dr.polygon([(sx, sy), (sx + dx * 36, sy), (sx, sy + dy * 36)], fill=(36, 48, 68), outline=GOLD, width=2)
r_arr = np.asarray(rug, float) + rng.normal(0, 4, (256, 256, 1))
RUG_T = p.texture('jt_rug', Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8)))

# Vinyl LP record spines texture
lp_img = Image.new('RGB', (256, 128), (28, 22, 18))
dl = ImageDraw.Draw(lp_img)
palette = [(164, 52, 44), (48, 72, 108), (196, 152, 68), (216, 206, 182), (58, 92, 72),
           (118, 64, 88), (178, 96, 46), (42, 42, 48), (142, 118, 86), (192, 176, 142)]
x = 0
while x < 254:
    w = int(rng.randint(3, 8))
    col = palette[int(rng.randint(0, len(palette)))]
    dl.rectangle((x, 2, x + w - 1, 125), fill=col)
    if rng.random() < 0.65:
        yy_ = int(rng.randint(14, 90))
        dl.rectangle((x, yy_, x + w - 1, yy_ + int(rng.randint(4, 14))), fill=CREAM if sum(col) < 350 else INK)
    x += w
VINYL_T = p.texture('jt_vinyl', lp_img, plain=True)

# Sheet music texture (256 x 256)
sm_img = Image.new('RGB', (256, 256), (244, 236, 214))
dsm = ImageDraw.Draw(sm_img)
dsm.line((128, 0, 128, 256), fill=(180, 168, 144), width=3)
for page in (0, 1):
    x0 = 14 + page * 128
    if page == 0:
        dsm.text((64, 22), 'GLEN PARK BLUES', font=font(11, 'georgiab'), fill=INK, anchor='mm')
    for st_i in range(6):
        sy = 42 + st_i * 34
        for ln in range(5):
            dsm.line((x0, sy + ln * 3, x0 + 98, sy + ln * 3), fill=(52, 46, 42), width=1)
        for nx in range(x0 + 8, x0 + 94, 11):
            ny = sy + int(rng.randint(-1, 13))
            dsm.ellipse((nx - 2, ny - 2, nx + 2, ny + 2), fill=INK)
            dsm.line((nx + 2, ny, nx + 2, ny - 10), fill=INK, width=1)
MUSIC_T = p.texture('jt_sheet', sm_img)

# Velvet burgundy curtain fabric
curt_arr = np.full((64, 64, 3), (96, 22, 26), float)
for x_ in range(64):
    curt_arr[:, x_, :] += 14 * math.sin(x_ * math.pi / 8)
CURTAIN_T = p.texture('jt_velvet', Image.fromarray(np.clip(curt_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed doormat
mat = Image.new('RGB', (64, 64), (82, 42, 34))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(48, 22, 18))
MAT_T = p.texture('jt_mat', mat, plain=True)

# Single subtle tasteful joke plaque behind the bar (256 x 128)
plaque = Image.new('RGB', (256, 128), (52, 34, 24))
dp = ImageDraw.Draw(plaque)
dp.rectangle((6, 6, 249, 121), outline=GOLD, width=4)
dp.text((128, 44), 'PLAYED FOR TIPS', font=font(22, 'georgiab'), fill=GOLD, anchor='mm')
dp.text((128, 86), 'NOT REQUESTS', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
PLAQUE_T = p.texture('jt_plaque', plaque)

# Invented 1960s-1992 jazz club posters (256 x 512)
def jazz_poster(name, bg, accent, ink_col, title, sub, club, year):
    img = Image.new('RGB', (256, 512), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, 247, 503), outline=accent, width=6)
    d.rectangle((18, 18, 237, 493), outline=ink_col, width=2)
    d.ellipse((46, 168, 210, 332), fill=accent)
    d.ellipse((100, 222, 156, 278), fill=bg)
    d.ellipse((120, 242, 136, 258), fill=accent)
    d.line((32, 144, 224, 144), fill=ink_col, width=3)
    d.line((32, 366, 224, 366), fill=ink_col, width=3)
    for y_t, text, sz, col, fnt in (
        (68, title, 30, ink_col, 'georgiab'),
        (114, sub, 18, accent, 'arialbd'),
        (408, club, 20, ink_col, 'arialbd'),
        (448, year, 16, accent, 'arialbd'),
    ):
        s = sz
        while s > 10 and d.textlength(text, font=font(s, fnt)) > 206:
            s -= 1
        d.text((128, y_t), text, font=font(s, fnt), fill=col, anchor='mm')
    arr = np.asarray(img, float) + rng.normal(0, 3.0, (512, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


POSTER_1 = jazz_poster('jt_post1', (28, 38, 56), (222, 168, 68), (242, 232, 204), 'THE VELVET MUTE', 'ARTIE BELL QUINTET', 'JEFFERSON AVE', 'FRI & SAT  1978')
POSTER_2 = jazz_poster('jt_post2', (232, 218, 188), (156, 46, 36), (34, 30, 28), 'BRASS LANTERN', 'LATE NIGHT SET', 'IDLEWOOD', 'DOORS 9 PM  1982')
POSTER_3 = jazz_poster('jt_post3', (48, 26, 28), (218, 134, 58), (244, 228, 198), 'CLUB INDIGO', 'HORN & BASS DUO', 'GANTON', 'LIVE BRASS  1974')
POSTER_4 = jazz_poster('jt_post4', (36, 56, 48), (218, 186, 102), (240, 234, 214), 'HARBOR ROOM', 'MIDNIGHT SESSION', 'SANTA MARIA', 'SUMMER  1969')
POSTER_5 = jazz_poster('jt_post5', (142, 46, 38), (240, 218, 164), (28, 22, 20), 'CELLAR DOOR', 'SUNDAY JAM', 'MARKET', 'EST. 1964')

# Exterior house number brass plate (256 x 128)
sign_ext = Image.new('RGB', (256, 128), (46, 30, 22))
de = ImageDraw.Draw(sign_ext)
de.rectangle((5, 5, 250, 122), outline=GOLD, width=4)
de.text((128, 46), '1942', font=font(42, 'georgiab'), fill=GOLD, anchor='mm')
de.text((128, 92), 'A. BELL', font=font(26, 'arialbd'), fill=CREAM, anchor='mm')
p.texture('jt_house_no', sign_ext)

# ---------------------------------------------------------------------------------------------------- room shell & floors
# NOTE: facing=270 gives sets.Set yaw=360 (identity): local (x, y, z) == building (x, y, z)!
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz=1.4, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_band(axis, at, a0, a1, z0, z1, facing, texture=PLASTER_T, tile_sz=2.2, colour=(255, 255, 255), holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            g_top = min(g0, z1)
            if g_top - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g_top), pt(u0, g_top)], normal, texture, colour, tile_sz)
            z = max(z, g1)
    # dark walnut skirting board (0.12 m) & cornice moulding (0.09 m)
    for bz0, bz1, thick in ((z0, z0 + 0.12, 0.022), (z1 - 0.09, z1, 0.028)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (bz0 + bz1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, bz0), (v1, u1, bz1)) if axis == 0 else ((u0, v0, bz0), (u1, v1, bz1))
                m.box(low, high, WALNUT_T, (255, 255, 255))


def solid_wall(axis, at, a0, a1, z0, z1, out, holes=(), thick=0.08):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            g_top = min(g0, z1)
            if g_top - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g_top)) if axis == 0 else ((u0, w0, z), (u1, w1, g_top))
                m.solid(low, high)
            z = max(z, g1)


# --- Main salon floor ---
flat(X0, Y0, X_DOOR_ALC, Y1, F, True, FLOOR_T, 1.3)
flat(X_DOOR_ALC, Y0_DOOR, 0.75, Y1, F, True, FLOOR_T, 1.3)
flat(0.75, Y0_DOOR, X1, YV0, F, True, FLOOR_T, 1.3)
flat(X0_BAY, Y_BAY, X0, Y1, F, True, FLOOR_T, 1.3)
# Front door threshold reaching cleanly down into brick porch (-3.48) so ZERO blue strip shows!
flat(DOOR_F_RAW[0] - 0.02, -2.56, DOOR_F_RAW[1] + 0.02, Y0_DOOR, F, True, FLOOR_T, 1.3)
m.box((DOOR_F_RAW[0] - 0.02, -2.56, -3.49), (DOOR_F_RAW[1] + 0.02, Y0_DOOR, F), WALNUT_T, (255, 255, 255))
m.solid((X0_BAY, Y_BAY, F - 0.14), (X0, Y1, F))
m.solid((X0, Y0, F - 0.14), (X_DOOR_ALC, Y1, F))
m.solid((X_DOOR_ALC, Y0_DOOR, F - 0.14), (0.75, Y1, F))
m.solid((0.75, Y0_DOOR, F - 0.14), (X1, YV0, F))
m.solid((DOOR_F_RAW[0], -2.56, F - 0.14), (DOOR_F_RAW[1], Y0_DOOR, F))

# --- Stair entry passage & full stairwell lower floor at F=-3.42 (closes every trace of grassdead1!) ---
flat(X1, YT0, SF2_X1, YT1, F, True, FLOOR_T, 1.3)
m.solid((X1, 2.75, F - 0.14), (SF2_X1, YT1, F))
m.solid((XT0, YT0, F - 0.14), (SF2_X1, 2.75, F))

# --- Back-door mudroom floor (F_LOW = -4.38) ---
flat(XV0, YV0, XV1, YV1, F_LOW, True, MUDTILE_T, 0.9)
flat(DOOR_B_RAW[0], YV1, DOOR_B_RAW[1], 5.88, F_LOW, True, MUDTILE_T, 0.9)
m.solid((XV0, YV0, F_LOW - 0.14), (XV1, 5.88, F_LOW))

# --- Ceilings ---
flat(0.75, YV0, XV1, YV1, H_VEST, False, PAINT, 1.5, light=0.95)
flat(X1, 2.75, XT0, YT1, -0.78, False, PAINT, 1.5, light=0.95)
flat(XT0, YT0, XT1, YT1, H_TOP, False, OAK_T, 1.2, light=1.05, colour=(214, 186, 152))
m.solid((XT0, YT0, H_TOP), (XT1, YT1, H_TOP + 0.10))

# --- Upper tower loft floor (F_TOP = 0.65) with opening cut for stairwell x=2.68..5.06, y=-1.42..2.85 ---
flat(XT0, 2.85, XT1, YT1, F_TOP, True, FLOOR_T, 1.3)
flat(SF2_X1, YT0, XT1, 2.85, F_TOP, True, FLOOR_T, 1.3)
m.solid((XT0, 2.85, F_TOP - 0.12), (XT1, YT1, F_TOP))
m.solid((SF2_X1, YT0, F_TOP - 0.12), (XT1, 2.85, F_TOP))
# Underside of tower loft floor over stairwell entry hall + vertical fascia closing slab edge!
flat(XT0, 2.85, XT1, YT1, F_TOP - 0.12, False, PAINT, 1.5)
flat(SF2_X1, YT0, XT1, 2.85, F_TOP - 0.12, False, PAINT, 1.5)
m.box((XT0, 2.85, F_TOP - 0.12), (SF2_X1, 2.88, F_TOP), WALNUT_T, (255, 255, 255))
# Solid underside closing stairwell bottom void under mid-landing (below F floor)
flat(XT0, YT0, SF2_X1, 2.85, F - 0.14, False, PAINT, 1.4)

# --- Main salon walls (deep red Venetian plaster from floor to ceiling!) ---
south_main_holes = [(W_SW[0], W_SW[1], W_SW[2], W_SW[3]), (W_SM[0], W_SM[1], W_SM[2], W_SM[3])]
south_door_holes = [(DOOR_F[0], DOOR_F[1], F, DOOR_F[2])]
north_main_holes = [(W_NW[0], W_NW[1], W_NW[2], W_NW[3]), (W_NM[0], W_NM[1], W_NM[2], W_NM[3])]

wall_band(1, Y0, X0, X_DOOR_ALC, F, H, 1, holes=south_main_holes)
wall_band(0, X_DOOR_ALC, Y0, Y0_DOOR, F, H, -1)
wall_band(0, X_DOOR_ALC, Y0, Y0_DOOR, F, H, 1)
wall_band(1, Y0_DOOR, X_DOOR_ALC, X1, F, H, 1, holes=south_door_holes)
wall_band(1, Y1, X0_BAY, 0.75, F, H, -1, holes=north_main_holes)
wall_band(1, Y1, 0.75, XV0, F_LOW, H, -1)
# West wall + bay step
wall_band(0, X0, Y0, Y_BAY, F, H, 1)
wall_band(1, Y_BAY, X0_BAY, X0, F, H, 1)
wall_band(0, X0_BAY, Y_BAY, Y1, F, H, 1)
# East salon wall (two open archways: stair hall y=2.75..4.22 & back-door steps y=4.44..5.74)
east_holes = [(2.75, YT1, F, -0.78), (YV0, YV1, F_LOW, H_VEST)]
wall_band(0, X1, Y0_DOOR, Y1, F_LOW, H, -1, holes=east_holes)

solid_wall(1, Y0, X0, X_DOOR_ALC, F, H, -1, holes=south_main_holes)
solid_wall(0, X_DOOR_ALC, Y0, Y0_DOOR, F, H, -1)
solid_wall(1, Y0_DOOR, X_DOOR_ALC, X1, F, H, -1, holes=south_door_holes)
solid_wall(1, Y1, X0_BAY, 0.75, F, H, 1, holes=north_main_holes)
solid_wall(1, Y1, 0.75, XV0, F_LOW, H, 1)
solid_wall(0, X0, Y0, Y_BAY, F, H, -1)
solid_wall(1, Y_BAY, X0_BAY, X0, F, H, -1)
solid_wall(0, X0_BAY, Y_BAY, Y1, F, H, -1)
solid_wall(0, X1, Y0_DOOR, Y1, F_LOW, H, 1, holes=east_holes)

# --- Back-door mudroom vestibule walls + two-sided header fascia over back steps ---
back_holes = [(DOOR_B[0], DOOR_B[1], F_LOW, DOOR_B[2])]
wall_band(1, YV1, XV0, XV1, F_LOW, H_VEST, -1, holes=back_holes)
wall_band(0, XV1, YV0, YV1, F_LOW, H_VEST, -1)
wall_band(1, YV0, 0.75, XV1, F_LOW, H_VEST, 1)
wall_band(1, YV0, 0.75, XV1, F_LOW, H_VEST, -1)
wall_band(0, 0.75, YV0, YV1, H_VEST, H, -1)
wall_band(0, 0.75, YV0, YV1, H_VEST, H, 1)
wall_band(1, YV0, 0.75, X1, H_VEST, H, -1)
wall_band(1, YV0, 0.75, X1, H_VEST, H, 1)
solid_wall(1, YV1, XV0, XV1, F_LOW, H_VEST, 1, holes=back_holes)
solid_wall(0, XV1, YV0, YV1, F_LOW, H_VEST, 1)
solid_wall(1, YV0, 0.75, XV1, F_LOW, H_VEST, -1)
# Terracotta exterior landing stoop just outside back door (marked outside=True)
stoop = sets.Set(p, 'back stoop', (0, 0, 0), 270, 65)
stoop.mesh.box((DOOR_B_RAW[0] - 0.10, 5.88, F_LOW - 0.14), (DOOR_B_RAW[1] + 0.10, 6.42, F_LOW), MUDTILE_T, (255, 255, 255), solid=True)
stoop.mesh.make()
p.room[-1].outside = True

# --- Stair passage connector (x=2.15..2.68, y=2.75..4.22) ---
wall_band(1, 2.75, X1, XT0, F, -0.78, 1)
wall_band(1, YT1, X1, XT0, F, -0.78, -1)
solid_wall(1, 2.75, X1, XT0, F, -0.78, -1)
solid_wall(1, YT1, X1, XT0, F, -0.78, 1)

# --- Full-height stairwell & upper tower loft walls ---
tower_w_holes = [(2.75, YT1, F, -0.78)]
tower_s_holes = [(W_TS[0], W_TS[1], W_TS[2], W_TS[3])]
tower_e_holes = [(W_TE[0], W_TE[1], W_TE[2], W_TE[3])]
wall_band(0, XT0, YT0, YT1, F, H_TOP, 1, holes=tower_w_holes)
wall_band(1, YT0, XT0, XT1, F, H_TOP, 1, holes=tower_s_holes)
wall_band(0, XT1, YT0, YT1, F_TOP, H_TOP, -1, holes=tower_e_holes)
wall_band(1, YT1, XT0, XT1, F, H_TOP, -1)
# Lower east wall of stairwell (x = SF2_X1 = 5.06, from F up to F_TOP) — COMPLETELY seals the stairwell east face!
wall_band(0, SF2_X1, YT0, YT1, F, F_TOP, -1)

solid_wall(0, XT0, YT0, YT1, F, H_TOP, -1, holes=tower_w_holes)
solid_wall(1, YT0, XT0, XT1, F, H_TOP, -1, holes=tower_s_holes)
solid_wall(0, XT1, YT0, YT1, F_TOP, H_TOP, 1, holes=tower_e_holes)
solid_wall(1, YT1, XT0, XT1, F, H_TOP, 1)
solid_wall(0, SF2_X1, YT0, YT1, F, F_TOP, 1)

# The space under the second flight is closed towards the stair hall
wall_band(1, STAIR_Y1, SF2_X0, SF2_X1, F, F_TOP - 0.12, 1)
solid_wall(1, STAIR_Y1, SF2_X0, SF2_X1, F, F_TOP - 0.12, -1)

# Close vertical face of back-door stairs south cheek
m.box((0.75, YV0 - 0.04, F_LOW), (0.78, YV0 + 0.02, F), WALNUT_T, (255, 255, 255))
shell.mesh.make()

# Exposed dark walnut beams across main salon ceiling (NOT gun_ceiling1128!)
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='beams', colour=(232, 218, 196), seed=12)
sets.ceiling(p, (X0_BAY, Y_BAY), (X0, Y1), H, style='beams', colour=(232, 218, 196), seed=13)

# ---------------------------------------------------------------------------------------------------- wooden staircases
st = sets.Set(p, 'wooden stairs', (0, 0, 0), 270, 15)
sm = st.mesh

# 1) Back-door 6 wooden steps going EAST down from salon x=0.75 (F=-3.42) to vestibule x=2.25 (F_LOW=-4.38)
BACK_N = 6
sm.box((0.72, YV0 + 0.01, F_LOW), (0.76, YV1 - 0.01, F), WALNUT_T, (255, 255, 255), solid=True)
for i in range(BACK_N):
    xa = 0.75 + i * (1.50 / BACK_N)
    xb = 0.75 + (i + 1) * (1.50 / BACK_N)
    zt = F - (i + 1) * ((F - F_LOW) / BACK_N)
    sm.box((xa, YV0 + 0.01, F_LOW), (xb, YV1 - 0.01, zt), OAK_T, (218, 186, 146), solid=True)
sm.rod((0.75, YV0 + 0.07, F + 0.90), (2.25, YV0 + 0.07, F_LOW + 0.90), 0.022, WALNUT_T, (255, 255, 255), sides=6)
for px, pz in ((0.80, F), (1.50, (F + F_LOW) / 2), (2.20, F_LOW)):
    sm.box((px - 0.022, YV0 + 0.048, pz), (px + 0.022, YV0 + 0.092, pz + 0.90), WALNUT_T, (255, 255, 255))

# 2) Grand U-shaped wooden staircase to the upper tower loft!
N_FLIGHT = 12
STEP_RISE = (F_MID - F) / N_FLIGHT
TREAD = (STAIR_Y1 - STAIR_Y0) / N_FLIGHT  # 0.26 m

for i in range(N_FLIGHT):
    ya = STAIR_Y1 - (i + 1) * TREAD
    yb = STAIR_Y1 - i * TREAD
    zt = F + (i + 1) * STEP_RISE
    zb = F + i * STEP_RISE - 0.18
    sm.box((SF1_X0, ya, max(F, zb)), (SF1_X1, yb, zt), OAK_T, (218, 186, 146), solid=True)
    sm.box((SF1_X0, yb - 0.03, zt - 0.022), (SF1_X1, yb, zt + 0.002), WALNUT_T, (255, 255, 255))

# Mid-landing at F_MID (-1.40) — fill full width XT0..SF2_X1, MID_Y0..STAIR_Y0 so zero gap!
sm.box((XT0, MID_Y0, F_MID - 0.14), (SF2_X1, STAIR_Y0 + 0.02, F_MID), OAK_T, (206, 174, 136), solid=True)

for i in range(N_FLIGHT):
    ya = STAIR_Y0 + i * TREAD
    yb = STAIR_Y0 + (i + 1) * TREAD
    zt = F_MID + (i + 1) * STEP_RISE
    zb = F_MID + i * STEP_RISE - 0.18
    sm.box((SF2_X0, ya, max(F_MID - 0.12, zb)), (SF2_X1, yb, zt), OAK_T, (218, 186, 146), solid=True)
    sm.box((SF2_X0, ya, zt - 0.022), (SF2_X1, ya + 0.03, zt + 0.002), WALNUT_T, (255, 255, 255))

# Central walnut dividing wall between Flight 1 & Flight 2 (WITH solid=True!)
sm.box((SF1_X1, STAIR_Y0, F), (SF2_X0, STAIR_Y1, F_TOP + 0.92), WALNUT_T, (255, 255, 255), solid=True)
sm.box((SF1_X1 - 0.02, STAIR_Y1 - 0.02, F_TOP), (SF2_X0 + 0.02, STAIR_Y1 + 0.08, F_TOP + 1.02), WALNUT_T, (255, 255, 255))
sm.rod((3.89, STAIR_Y1 + 0.03, F_TOP + 1.02), (3.89, STAIR_Y1 + 0.03, F_TOP + 1.09), 0.052, BRASS_T, (255, 255, 255), sides=8)
# Brass handrails on outer walls of both flights
sm.rod((SF1_X0 + 0.05, STAIR_Y1, F + 0.92), (SF1_X0 + 0.05, STAIR_Y0, F_MID + 0.92), 0.022, BRASS_T, (255, 255, 255), sides=6)
sm.rod((SF2_X1 - 0.05, STAIR_Y0, F_MID + 0.92), (SF2_X1 - 0.05, STAIR_Y1, F_TOP + 0.92), 0.022, BRASS_T, (255, 255, 255), sides=6)

# Upper tower loft balustrade guarding the open stairwell edge
sm.box((XT0, STAIR_Y1 - 0.04, F_TOP), (SF2_X0, STAIR_Y1 + 0.06, F_TOP + 0.08), WALNUT_T, (255, 255, 255))
sm.box((XT0, STAIR_Y1 - 0.05, F_TOP + 0.90), (SF2_X0, STAIR_Y1 + 0.07, F_TOP + 0.98), WALNUT_T, (255, 255, 255))
for bx in np.linspace(XT0 + 0.16, SF2_X0 - 0.16, 6):
    sm.box((bx - 0.02, STAIR_Y1 - 0.01, F_TOP + 0.08), (bx + 0.02, STAIR_Y1 + 0.03, F_TOP + 0.90), WALNUT_T, (255, 255, 255))
sm.solid((XT0, STAIR_Y1 - 0.05, F_TOP), (SF2_X0, STAIR_Y1 + 0.07, F_TOP + 0.98))

sm.box((SF2_X1, YT0, F_TOP), (SF2_X1 + 0.08, STAIR_Y1, F_TOP + 0.08), WALNUT_T, (255, 255, 255))
sm.box((SF2_X1, YT0, F_TOP + 0.90), (SF2_X1 + 0.09, STAIR_Y1, F_TOP + 0.98), WALNUT_T, (255, 255, 255))
for by in np.linspace(YT0 + 0.22, STAIR_Y1 - 0.22, 13):
    sm.box((SF2_X1 + 0.02, by - 0.02, F_TOP + 0.08), (SF2_X1 + 0.06, by + 0.02, F_TOP + 0.90), WALNUT_T, (255, 255, 255))
sm.solid((SF2_X1, YT0, F_TOP), (SF2_X1 + 0.09, STAIR_Y1, F_TOP + 0.98))

st.mesh.make()

stairs.add(p, (3.27, STAIR_Y1 + 0.01, F), (3.27, STAIR_Y0, F_MID), SF1_X1 - SF1_X0, N_FLIGHT)
stairs.add(p, (4.43, STAIR_Y0, F_MID), (4.43, STAIR_Y1, F_TOP), SF2_X1 - SF2_X0, N_FLIGHT)
# foot is ALWAYS the LOWER end (F_LOW), top is the UPPER end (F)!
stairs.add(p, (2.25, (YV0 + YV1) / 2, F_LOW), (0.75, (YV0 + YV1) / 2, F), YV1 - YV0 - 0.1, BACK_N)

# ---------------------------------------------------------------------------------------------------- windows, drapes & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, into, drapes=True):
    def box(u0, u1, w0, w1, deep=0.065, at=pane_at):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, WALNUT_T, (255, 255, 255))

    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    if a1 - a0 > 1.1:
        mid = (a0 + a1) / 2
        box(mid - 0.02, mid + 0.02, z0, z1, deep=0.03)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (into, 0, 0) if axis == 0 else (0, into, 0)
    glass.mesh.face(q, normal, 'a51_glass', (218, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.005]
    low[axis], high[axis] = sorted((inner, inner + into * 0.08))
    low[1 - axis], high[1 - axis] = a0 - 0.06, a1 + 0.06
    frames.mesh.box(low, high, OAK_T, (196, 158, 122))
    if drapes:
        rod_at = inner + into * 0.09
        r_lo, r_hi = [0, 0, z1 + 0.07], [0, 0, z1 + 0.07]
        r_lo[axis] = r_hi[axis] = rod_at
        r_lo[1 - axis], r_hi[1 - axis] = a0 - 0.24, a1 + 0.24
        frames.mesh.rod(r_lo, r_hi, 0.015, BRASS_T, (255, 255, 255), sides=6)
        for da0, da1 in ((a0 - 0.22, a0 + 0.02), (a1 - 0.02, a1 + 0.22)):
            low, high = [0, 0, z0 - 0.18], [0, 0, z1 + 0.06]
            low[axis], high[axis] = sorted((inner + into * 0.03, inner + into * 0.14))
            low[1 - axis], high[1 - axis] = da0, da1
            frames.mesh.box(low, high, CURTAIN_T, (255, 255, 255))


build_window(1, W_SW[0], W_SW[1], W_SW[2], W_SW[3], -3.01, Y0, 1)
build_window(1, W_SM[0], W_SM[1], W_SM[2], W_SM[3], -3.01, Y0, 1)
build_window(1, W_NW[0], W_NW[1], W_NW[2], W_NW[3], 5.83, Y1, -1)
build_window(1, W_NM[0], W_NM[1], W_NM[2], W_NM[3], 5.83, Y1, -1)
build_window(1, W_TS[0], W_TS[1], W_TS[2], W_TS[3], -1.55, YT0, 1)
build_window(0, W_TE[0], W_TE[1], W_TE[2], W_TE[3], 7.25, XT1, -1)

# Door casings tight against -2.57..Y0_DOOR with solid walnut transom panel (ZERO slits!)
frames.mesh.box((DOOR_F_RAW[0] - 0.04, -2.58, -3.49), (DOOR_F[0], Y0_DOOR + 0.02, DOOR_F_RAW[3] + 0.03), WALNUT_T, (255, 255, 255), solid=True)
frames.mesh.box((DOOR_F[1], -2.58, -3.49), (DOOR_F_RAW[1] + 0.04, Y0_DOOR + 0.02, DOOR_F_RAW[3] + 0.03), WALNUT_T, (255, 255, 255), solid=True)
frames.mesh.box((DOOR_F[0], -2.58, DOOR_F[2]), (DOOR_F[1], Y0_DOOR + 0.02, DOOR_F_RAW[3] + 0.03), WALNUT_T, (255, 255, 255), solid=True)
# Decorative recessed brass-trimmed panel on the transom above the front door
frames.mesh.box((DOOR_F[0] + 0.08, -2.59, DOOR_F[2] + 0.08), (DOOR_F[1] - 0.08, -2.57, DOOR_F_RAW[3] - 0.08), BRASS_T, (255, 255, 255))
# Solid walnut corner post closing the west porch alcove wall (-0.86, y=-2.92..-2.22) completely!
frames.mesh.box((X_DOOR_ALC - 0.04, Y0 - 0.02, -3.49), (X_DOOR_ALC + 0.04, Y0_DOOR + 0.02, H + 0.02), WALNUT_T, (255, 255, 255), solid=True)

frames.mesh.box((DOOR_B_RAW[0] - 0.01, YV1 - 0.02, F_LOW - 0.01), (DOOR_B[0], 5.90, DOOR_B_RAW[3] + 0.01), WALNUT_T, (255, 255, 255), solid=True)
frames.mesh.box((DOOR_B[1], YV1 - 0.02, F_LOW - 0.01), (DOOR_B_RAW[1] + 0.01, 5.90, DOOR_B_RAW[3] + 0.01), WALNUT_T, (255, 255, 255), solid=True)
frames.mesh.box((DOOR_B[0], YV1 - 0.02, DOOR_B[2]), (DOOR_B[1], 5.90, DOOR_B_RAW[3] + 0.01), WALNUT_T, (255, 255, 255), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

front_door = p.door('office', (DOOR_F_C - 0.475, -2.26, F), 0)
back_door = p.door('dark', (DOOR_B_C - 0.475, 5.80, F_LOW), 0)

# Exterior brass house-number plaque next to front door
_pv = np.array([
    [-0.14, -0.02, 1.48], [0.14, -0.02, 1.48], [0.14, -0.02, 1.60], [-0.14, -0.02, 1.60],
    [-0.14, 0.005, 1.48], [0.14, 0.005, 1.48], [0.14, 0.005, 1.60], [-0.14, 0.005, 1.60],
], float)
_pt = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_puv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_pn = np.tile([0, -1, 0], (8, 1)).astype(float)
_pday = np.full((8, 4), 255, np.uint8)
_pmats = [dff.material('jt_house_no', (255, 255, 255, 255), (1.0, 0.0, 1.0)), dff.material(WALNUT_T, (255, 255, 255, 255), (1.0, 0.0, 1.0))]
p.wall_sign([dff.Part(_pv, _pt, np.array([0, 0] + [1] * 10), _pmats, _puv, _pn, _pday, _pday)], (1.62, -2.56, F))

# ---------------------------------------------------------------------------------------------------- cut glenphouse02_lax (Swap=!)
ROOM_CUTS = [
    ((X0 - 0.02, Y0 - 0.02, F - 0.05), (X_DOOR_ALC + 0.02, Y1 + 0.02, H + 0.05)),
    ((X_DOOR_ALC - 0.02, Y0_DOOR - 0.02, F - 0.05), (X1 + 0.02, Y1 + 0.02, H + 0.05)),
    ((X0_BAY - 0.02, Y_BAY - 0.02, F - 0.05), (X0 + 0.02, Y1 + 0.02, H + 0.05)),
    ((X1 - 0.02, 2.74, F - 0.05), (XT0 + 0.04, YT1 + 0.02, -0.75)),
    ((0.74, YV0 - 0.02, F_LOW - 0.04), (X1 + 0.04, YV1 + 0.02, H_VEST + 0.04)),
    ((XV0 - 0.02, YV0 - 0.02, F_LOW - 0.04), (XV1 + 0.02, YV1 + 0.02, H_VEST + 0.04)),
    ((XT0 - 0.02, YT0 - 0.02, F - 0.05), (SF2_X1 + 0.02, YT1 + 0.02, H_TOP + 0.04)),
    ((XT0 - 0.02, YT0 - 0.02, F_TOP - 0.05), (XT1 + 0.02, YT1 + 0.02, H_TOP + 0.04)),
]
OPEN_HOLES = [
    # Front door cut tightly to the measured compdoor4_lae face (-2.273) through interior (-2.22)
    ((DOOR_F_RAW[0] + 0.005, -2.30, DOOR_F_RAW[2] - 0.02), (DOOR_F_RAW[1] - 0.005, Y0_DOOR + 0.02, DOOR_F_RAW[3] + 0.01)),
    ((DOOR_B_RAW[0] - 0.01, YV1 - 0.04, DOOR_B_RAW[2] - 0.02), (DOOR_B_RAW[1] + 0.01, 5.96, DOOR_B_RAW[3] + 0.01)),
    ((W_SW[0], -3.14, W_SW[2]), (W_SW[1], Y0 + 0.02, W_SW[3])),
    ((W_SM[0], -3.14, W_SM[2]), (W_SM[1], Y0 + 0.02, W_SM[3])),
    ((W_NW[0], Y1 - 0.02, W_NW[2]), (W_NW[1], 5.95, W_NW[3])),
    ((W_NM[0], Y1 - 0.02, W_NM[2]), (W_NM[1], 5.95, W_NM[3])),
    ((W_TS[0], -1.67, W_TS[2]), (W_TS[1], YT0 + 0.02, W_TS[3])),
    ((XT1 - 0.02, W_TE[0], W_TE[2]), (7.38, W_TE[1], W_TE[3])),
]

parts = []
for q in B.parts:
    for lo, hi in ROOM_CUTS + OPEN_HOLES:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

WALL_TEX = 'comptwall10'
parts.append(cut.frame((DOOR_F_RAW[0], -2.273, DOOR_F_RAW[2]), (DOOR_F_RAW[1], Y0_DOOR, DOOR_F_RAW[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((DOOR_B_RAW[0], YV1, DOOR_B_RAW[2]), (DOOR_B_RAW[1], 5.891, DOOR_B_RAW[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((W_SW[0], -3.070, W_SW[2]), (W_SW[1], Y0, W_SW[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((W_SM[0], -3.070, W_SM[2]), (W_SM[1], Y0, W_SM[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((W_NW[0], Y1, W_NW[2]), (W_NW[1], 5.891, W_NW[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((W_NM[0], Y1, W_NM[2]), (W_NM[1], 5.891, W_NM[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((W_TS[0], -1.609, W_TS[2]), (W_TS[1], YT0, W_TS[3]), 1, WALL_TEX, uv=0.25))
parts.append(cut.frame((XT1, W_TE[0], W_TE[2]), (7.312, W_TE[1], W_TE[3]), 0, WALL_TEX, uv=0.25))

solid = B.collision
for lo, hi in ROOM_CUTS + OPEN_HOLES:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
# Also cut glenphouse02_lax's invisible collision wall across the front porch alcove (y=-3.07)!
solid = cut.collision(solid, (-0.86, -3.16, -3.45), (1.98, -2.20, -0.78), **p.in_building(B))

old_b = p.building
new_b = scene.Thing(old_b.name, old_b.archive, old_b.position, old_b.rows, parts, solid, old_b.number, old_b.quaternion)
p.model(new_b, name='ar_trumpeter_b')
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_b.number, new_b.number, *old_b.position))
p.context[p.context.index(old_b)] = new_b
p.building = new_b
B = p.building

# ---------------------------------------------------------------------------------------------------- helper functions
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    """Place a game model with its local -y facing `facing` degrees (0=+x east, 90=+y north, 180=-x west, 270=-y south)."""
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang_poster(x, y, z, facing, texture, w=0.58, h=0.82, name='poster'):
    """Hang a framed poster whose front (-y) looks toward `facing` degrees (0=+x, 90=+y, 180=-x, 270=-y)."""
    s = sets.Set(p, 'poster ' + name, (x, y, z), facing, 10)
    fm = s.mesh
    fm.box((-w / 2 - 0.03, -0.025, -h / 2 - 0.03), (w / 2 + 0.03, 0.005, h / 2 + 0.03), WALNUT_T, (255, 255, 255))
    fm.face([(-w / 2, -0.028, -h / 2), (w / 2, -0.028, -h / 2), (w / 2, -0.028, h / 2), (-w / 2, -0.028, h / 2)],
            (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    fm.make()


def build_trumpet(mesh, origin, scale=1.0, tilt=0.0):
    ox, oy, oz = origin
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def tp(dx, dy, dz):
        return (ox + (dx * ca - dz * sa) * scale, oy + dy * scale, oz + (dx * sa + dz * ca) * scale)
    r_pipe = 0.009 * scale
    mesh.rod(tp(-0.26, 0, 0.02), tp(-0.22, 0, 0.02), 0.014 * scale, BRASS_T, (255, 255, 255), sides=6, end_radius=0.009 * scale)
    mesh.rod(tp(-0.22, 0, 0.02), tp(0.14, 0, 0.02), r_pipe, BRASS_T, (255, 255, 255), sides=6)
    mesh.rod(tp(0.14, 0, 0.02), tp(0.16, 0, -0.03), 0.010 * scale, BRASS_T, (255, 255, 255), sides=6)
    mesh.rod(tp(0.16, 0, -0.03), tp(-0.08, 0, -0.03), r_pipe, BRASS_T, (255, 255, 255), sides=6)
    mesh.rod(tp(-0.02, 0, 0.055), tp(0.16, 0, 0.055), 0.011 * scale, BRASS_T, (255, 255, 255), sides=8, end_radius=0.018 * scale)
    mesh.rod(tp(0.16, 0, 0.055), tp(0.28, 0, 0.055), 0.018 * scale, BRASS_T, (255, 255, 255), sides=10, end_radius=0.064 * scale)
    for vx in (-0.04, 0.0, 0.04):
        mesh.rod(tp(vx, 0, -0.045), tp(vx, 0, 0.075), 0.012 * scale, BRASS_T, (255, 255, 255), sides=6)


def build_double_bass(cx, cy, z, facing):
    s = sets.Set(p, 'double bass', (cx, cy, z), facing, 77)
    bm = s.mesh
    SPRUCE = (176, 108, 56)
    MAPLE = (122, 68, 38)
    # A-frame walnut stand
    bm.box((-0.24, -0.22, 0.0), (0.24, -0.17, 0.035), WALNUT_T, (255, 255, 255))
    bm.box((-0.24, -0.22, 0.0), (-0.19, 0.16, 0.035), WALNUT_T, (255, 255, 255))
    bm.box((0.19, -0.22, 0.0), (0.24, 0.16, 0.035), WALNUT_T, (255, 255, 255))
    bm.rod((-0.21, 0.14, 0.035), (-0.14, 0.08, 0.42), 0.018, WALNUT_T, (255, 255, 255), sides=6)
    bm.rod((0.21, 0.14, 0.035), (0.14, 0.08, 0.42), 0.018, WALNUT_T, (255, 255, 255), sides=6)
    bm.rod((0, -0.02, 0.0), (0, -0.02, 0.24), 0.012, BRASS_T, (255, 255, 255), sides=6)
    bm.box((-0.30, -0.14, 0.24), (0.30, 0.06, 0.72), OAK_T, SPRUCE)
    bm.box((-0.26, -0.15, 0.22), (0.26, 0.07, 0.75), OAK_T, MAPLE)
    bm.box((-0.19, -0.14, 0.72), (0.19, 0.06, 0.94), OAK_T, SPRUCE)
    bm.box((-0.25, -0.14, 0.94), (0.25, 0.06, 1.32), OAK_T, SPRUCE)
    bm.box((-0.21, -0.145, 0.94), (0.21, 0.065, 1.36), OAK_T, MAPLE)
    for fx in (-0.14, 0.14):
        bm.box((fx - 0.012, -0.155, 0.66), (fx + 0.012, -0.148, 0.90), DARK_T, (255, 255, 255))
    bm.box((-0.055, -0.162, 0.30), (0.055, -0.148, 0.56), DARK_T, (255, 255, 255))
    bm.box((-0.075, -0.178, 0.72), (0.075, -0.148, 0.76), OAK_T, (232, 204, 162))
    bm.box((-0.04, -0.06, 1.34), (0.04, 0.02, 1.78), OAK_T, MAPLE)
    bm.box((-0.042, -0.175, 0.92), (0.042, -0.135, 1.76), DARK_T, (255, 255, 255))
    bm.box((-0.036, -0.07, 1.76), (0.036, 0.01, 1.94), OAK_T, MAPLE)
    bm.rod((0, -0.03, 1.96), (0, 0.01, 1.96), 0.045, OAK_T, MAPLE, sides=8)
    for pz in (1.79, 1.84, 1.89):
        bm.rod((-0.08, -0.03, pz), (0.08, -0.03, pz), 0.010, BRASS_T, (255, 255, 255), sides=6)
    for sx in (-0.024, -0.008, 0.008, 0.024):
        bm.rod((sx, -0.166, 0.56), (sx, -0.178, 1.76), 0.003, BRASS_T, (255, 255, 255), sides=4)
    bm.solid((-0.32, -0.24, 0.0), (0.32, 0.16, 1.96))
    s.occupies((-0.32, -0.24, 0.0), (0.32, 0.16, 2.00))
    bm.make()


# ---------------------------------------------------------------------------------------------------- 1) FIREPLACE (west chimney wall, facing=270 => building coords!)
fp = sets.Set(p, 'fireplace', (X0, 0.89, F), 270, 20)
fm = fp.mesh
fm.box((0.0, -0.96, 0.0), (0.62, 0.96, 0.07), DARK_T, (255, 255, 255))
fm.box((0.0, -0.84, 0.07), (0.50, -0.46, 1.18), BRICK_T, (236, 224, 212))
fm.box((0.0, 0.46, 0.07), (0.50, 0.84, 1.18), BRICK_T, (236, 224, 212))
fm.box((0.0, -0.46, 0.07), (0.10, 0.46, 1.18), DARK_T, (255, 255, 255))
fm.box((0.0, -0.84, 0.88), (0.50, 0.84, 1.24), BRICK_T, (236, 224, 212))
fm.box((0.0, -0.66, 1.24), (0.38, 0.66, H - F), BRICK_T, (230, 218, 206))
fm.box((0.0, -0.98, 1.18), (0.58, 0.98, 1.26), WALNUT_T, (255, 255, 255))
# Glowing embers & charred logs inside the firebox
fm.box((0.14, -0.34, 0.07), (0.38, 0.34, 0.13), EMBER_T, (255, 255, 255), light=1.5)
fm.rod((0.24, -0.32, 0.16), (0.28, 0.28, 0.20), 0.048, DARK_T, (255, 255, 255), sides=6)
fm.rod((0.30, -0.22, 0.22), (0.22, 0.24, 0.26), 0.042, DARK_T, (255, 255, 255), sides=6)
# Mantel clock + velvet plaque with gleaming mounted brass trumpet!
fm.box((0.18, -0.78, 1.26), (0.36, -0.54, 1.50), WALNUT_T, (255, 255, 255))
fm.rod((0.36, -0.66, 1.38), (0.37, -0.66, 1.38), 0.072, WHITE, CREAM, sides=10)
fm.box((0.38, -0.44, 1.52), (0.41, 0.44, 1.92), CURTAIN_T, (255, 255, 255))
for dz_off, y0, y1, r0, r1 in ((0.0, -0.32, 0.12, 0.010, 0.010), (0.04, -0.08, 0.30, 0.012, 0.068), (-0.04, -0.10, 0.16, 0.010, 0.010)):
    fm.rod((0.46, y0, 1.72 + dz_off), (0.46, y1, 1.72 + dz_off), r0, BRASS_T, (255, 255, 255), sides=8, end_radius=r1)
for vy in (-0.06, -0.01, 0.04):
    fm.rod((0.46, vy, 1.66), (0.46, vy, 1.79), 0.012, BRASS_T, (255, 255, 255), sides=6)
fm.solid((0.0, -0.96, 0), (0.60, 0.96, 1.26))
fp.occupies((0.0, -0.96, 0), (0.60, 0.96, H - F))
fm.make()

# ---------------------------------------------------------------------------------------------------- 2) BAR CORNER (south-west wall, facing=270 => building coords!)
# Back-bar flush against X0=-7.02, y=-2.80..-0.68 -> x=-7.02..-6.56
bar_back = sets.Set(p, 'bar shelf', (X0, -1.74, F), 270, 22)
bb = bar_back.mesh
bb.box((0.0, -1.04, 0.0), (0.44, 1.04, 0.92), WALNUT_T, (255, 255, 255))
bb.box((0.0, -1.06, 0.92), (0.46, 1.06, 0.96), OAK_T, (212, 174, 132))
bb.box((0.0, -0.96, 0.96), (0.04, 0.96, 2.08), DARK_T, (255, 255, 255))
for sz in (1.32, 1.68, 2.04):
    bb.box((0.04, -0.96, sz), (0.34, 0.96, sz + 0.03), WALNUT_T, (255, 255, 255))
bottle_cols = [(186, 114, 38), (46, 98, 52), (142, 42, 36), (218, 186, 98), (78, 52, 36), (176, 148, 92)]
for sz_idx, sz in enumerate((0.99, 1.35, 1.71)):
    for bi in range(7):
        by = -0.78 + bi * 0.26
        bh = 0.24 + (bi % 3) * 0.03
        col = bottle_cols[(bi + sz_idx * 2) % len(bottle_cols)]
        bb.rod((0.19, by, sz), (0.19, by, sz + bh * 0.7), 0.038, BRASS_T if bi % 3 == 0 else sets.STEEL, col, sides=6)
        bb.rod((0.19, by, sz + bh * 0.7), (0.19, by, sz + bh), 0.014, BRASS_T if bi % 3 == 0 else sets.STEEL, col, sides=6)
bb.rod((0.30, -0.15, 0.96), (0.30, -0.15, 1.15), 0.042, sets.STEEL, (206, 210, 214), sides=8, end_radius=0.026)
bb.rod((0.30, 0.12, 0.96), (0.30, 0.12, 1.11), 0.072, BRASS_T, (255, 255, 255), sides=8, end_radius=0.082)
# Subtle joke plaque
bb.box((0.05, -0.44, 2.08), (0.08, 0.44, 2.38), WALNUT_T, (255, 255, 255))
bb.face([(0.082, -0.42, 2.10), (0.082, 0.42, 2.10), (0.082, 0.42, 2.36), (0.082, -0.42, 2.36)],
        (1, 0, 0), PLAQUE_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
bb.solid((0.0, -1.06, 0), (0.46, 1.06, 2.08))
bar_back.occupies((0.0, -1.06, 0), (0.46, 1.06, 2.38))
bb.make()

# Front bar counter at x = -5.18 (x=-5.50..-4.84, leaving 1.06 m wide bartender aisle from -6.56 to -5.50!)
bar_s = sets.Set(p, 'bar counter', (-5.18, -1.74, F), 270, 24)
bm_c = bar_s.mesh
bm_c.box((-0.28, -0.96, 0.0), (0.26, 0.96, 0.98), WALNUT_T, (255, 255, 255))
for py in (-0.64, 0.0, 0.64):
    bm_c.box((0.26, py - 0.24, 0.14), (0.285, py + 0.24, 0.86), OAK_T, (132, 84, 52))
bm_c.box((-0.32, -1.02, 0.98), (0.34, 1.02, 1.04), OAK_T, (194, 148, 102))
bm_c.rod((0.39, -0.92, 0.18), (0.39, 0.92, 0.18), 0.016, BRASS_T, (255, 255, 255), sides=6)
for fy in (-0.75, 0.0, 0.75):
    bm_c.rod((0.26, fy, 0.18), (0.39, fy, 0.18), 0.012, BRASS_T, (255, 255, 255), sides=6)
for gy in (-0.36, 0.28):
    bm_c.rod((0.06, gy, 1.04), (0.06, gy, 1.12), 0.036, BRASS_T, (255, 255, 255), sides=6)
bm_c.solid((-0.32, -1.02, 0), (0.34, 1.02, 1.04))
bar_s.occupies((-0.32, -1.02, 0), (0.40, 1.02, 1.15))
bm_c.make()

# Two cushioned bar stools cleanly in front of the bar top edge (x=-4.84) with clear gap!
sets.stools(p, (-4.72, -1.74, F), 0, count=2, spacing=0.86, colour=(118, 32, 34), high=True, seed=25)

# ---------------------------------------------------------------------------------------------------- 3) RECORD COLLECTION & TURNTABLE (west bay, facing=270!)
rec_s = sets.Set(p, 'record shelf', (X0_BAY, 3.05, F), 270, 30)
rm = rec_s.mesh
# Thin back panel (x=0..0.04) + left/right side panels so ALL colorful LP record spines face out!
rm.box((0.0, -1.25, 0.0), (0.04, 1.25, 2.28), WALNUT_T, (255, 255, 255))
rm.box((0.0, -1.25, 0.0), (0.36, -1.21, 2.28), WALNUT_T, (255, 255, 255))
rm.box((0.0, 1.21, 0.0), (0.36, 1.25, 2.28), WALNUT_T, (255, 255, 255))
for si, sz in enumerate((0.08, 0.48, 0.88, 1.28, 1.68, 2.08)):
    rm.box((0.02, -1.23, sz), (0.36, 1.23, sz + 0.03), WALNUT_T, (255, 255, 255))
    if si < 5:
        for seg_y0, seg_y1 in ((-1.18, -0.44), (-0.36, 0.38), (0.46, 1.16)):
            rm.box((0.06, seg_y0, sz + 0.03), (0.35, seg_y1 - (0.08 if si == 2 else 0.0), sz + 0.34), VINYL_T, (255, 255, 255))
for vy in (-0.40, 0.42):
    rm.box((0.02, vy - 0.015, 0.08), (0.36, vy + 0.015, 2.28), WALNUT_T, (255, 255, 255))
# Record crate
rm.box((0.46, -1.02, 0.0), (0.80, -0.58, 0.34), OAK_T, (186, 146, 102))
rm.box((0.50, -0.98, 0.04), (0.76, -0.62, 0.38), VINYL_T, (255, 255, 255))
rm.solid((0.0, -1.25, 0), (0.36, 1.25, 2.28))
rm.solid((0.46, -1.02, 0), (0.80, -0.58, 0.36))
rec_s.occupies((0.0, -1.25, 0), (0.36, 1.25, 2.30))
rm.make()

# Low walnut stereo console + vintage turntable record player (shifted north to clear fireplace!)
hifi = sets.Set(p, 'turntable console', (-6.58, 3.04, F), 270, 32)
hm = hifi.mesh
hm.box((-0.24, -0.62, 0.16), (0.24, 0.62, 0.68), WALNUT_T, (255, 255, 255))
for lx in (-0.20, 0.16):
    for ly in (-0.56, 0.52):
        hm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.16), WALNUT_T, (255, 255, 255))
hm.box((-0.26, -0.65, 0.68), (0.26, 0.65, 0.72), OAK_T, (196, 152, 108))
hm.box((-0.18, -0.34, 0.72), (0.18, 0.14, 0.79), DARK_T, (255, 255, 255))
hm.rod((0.0, -0.10, 0.79), (0.0, -0.10, 0.805), 0.155, DARK_T, (255, 255, 255), sides=14)
hm.rod((0.0, -0.10, 0.805), (0.0, -0.10, 0.808), 0.052, PLASTER_T, (255, 255, 255), sides=10)
hm.rod((-0.12, 0.08, 0.80), (0.06, -0.08, 0.82), 0.006, sets.STEEL, (212, 216, 220), sides=5)
hm.box((-0.16, 0.22, 0.72), (0.16, 0.56, 0.85), sets.STEEL, (186, 190, 194))
hm.box((0.16, 0.26, 0.75), (0.17, 0.52, 0.81), DARK_T, (255, 255, 255))
hm.rod((0.165, 0.29, 0.78), (0.185, 0.29, 0.78), 0.015, BRASS_T, (255, 255, 255), sides=6)
hm.rod((0.165, 0.49, 0.78), (0.185, 0.49, 0.78), 0.015, BRASS_T, (255, 255, 255), sides=6)
hm.solid((-0.26, -0.65, 0), (0.26, 0.65, 0.86))
hifi.occupies((-0.26, -0.65, 0), (0.26, 0.65, 0.90))
hm.make()

# Dual vintage wood loudspeakers (swank_speaker_3) cleanly clear of fireplace, walls & record shelf!
prop(2231, -6.52, 2.15, 0)
prop(2231, -6.52, 3.92, 0)

# Live music: Master Sounds 98.3 playing softly on the vintage turntable!
music.add(p, 'record player', (-6.32, 2.94, F + 0.80), 'Master Sounds 98.3',
          hours=(9, 23), volume=0.42, reach=14, speakers=[(-6.52, 2.15, F + 0.6), (-6.52, 3.92, F + 0.6)])

# ---------------------------------------------------------------------------------------------------- 4) DOUBLE BASS & TRUMPETS CORNER (north-west bay)
build_double_bass(-7.18, 4.92, F, 315)

ts_s = sets.Set(p, 'trumpet stand', (-4.95, 2.35, F), 220, 40)
tsm = ts_s.mesh
tsm.rod((0, 0, 0.08), (0, 0, 0.78), 0.014, DARK_T, (255, 255, 255), sides=6)
for ang in (0, 120, 240):
    a = math.radians(ang)
    tsm.rod((0, 0, 0.16), (0.22 * math.cos(a), 0.22 * math.sin(a), 0.0), 0.010, DARK_T, (255, 255, 255), sides=5)
build_trumpet(tsm, (0, 0, 0.88), scale=1.08, tilt=-72)
tsm.solid((-0.22, -0.22, 0), (0.22, 0.22, 1.0))
tsm.make()

# Open velvet-lined trumpet case on a low walnut bench under NW window
case_s = sets.Set(p, 'trumpet case', (-4.80, 5.15, F), 270, 41)
cm = case_s.mesh
cm.box((-0.34, -0.18, 0.34), (0.34, 0.18, 0.40), WALNUT_T, (255, 255, 255))
for lx in (-0.30, 0.26):
    for ly in (-0.14, 0.10):
        cm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.34), WALNUT_T, (255, 255, 255))
cm.box((-0.28, -0.12, 0.40), (0.28, 0.12, 0.48), DARK_T, (255, 255, 255))
cm.box((-0.26, -0.10, 0.46), (0.26, 0.10, 0.485), CURTAIN_T, (255, 255, 255))
cm.box((-0.28, 0.11, 0.48), (0.28, 0.14, 0.72), DARK_T, (255, 255, 255))
cm.box((-0.26, 0.105, 0.50), (0.26, 0.115, 0.70), CURTAIN_T, (255, 255, 255))
build_trumpet(cm, (-0.01, -0.01, 0.51), scale=0.92, tilt=0)
cm.solid((-0.34, -0.18, 0), (0.34, 0.18, 0.52))
case_s.occupies((-0.34, -0.18, 0), (0.34, 0.18, 0.74))
cm.make()

# Music stand with open sheet music facing out into the room
ms_s = sets.Set(p, 'music stand', (-6.52, 4.48, F), 310, 42)
msm = ms_s.mesh
msm.rod((0, 0, 0.08), (0, 0, 1.05), 0.014, DARK_T, (255, 255, 255), sides=6)
for ang in (0, 120, 240):
    a = math.radians(ang)
    msm.rod((0, 0, 0.16), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.0), 0.010, DARK_T, (255, 255, 255), sides=5)
msm.box((-0.28, -0.02, 1.00), (0.28, 0.02, 1.32), WALNUT_T, (255, 255, 255))
msm.box((-0.28, -0.08, 1.00), (0.28, -0.02, 1.03), WALNUT_T, (255, 255, 255))
msm.face([(-0.24, -0.025, 1.03), (0.24, -0.025, 1.03), (0.24, -0.025, 1.30), (-0.24, -0.025, 1.30)],
         (0, -1, 0), MUSIC_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
msm.solid((-0.24, -0.24, 0), (0.24, 0.24, 1.32))
msm.make()

# ---------------------------------------------------------------------------------------------------- 5) LIVING / LISTENING SEATING ON PERSIAN RUG
rug_s = sets.Set(p, 'persian rug', (-3.20, 0.90, F), 270, 50)
rug_s.mesh.face([(-2.05, -1.55, 0.008), (2.05, -1.55, 0.008), (2.05, 1.55, 0.008), (-2.05, 1.55, 0.008)],
                (0, 0, 1), RUG_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
rug_s.mesh.make()

# Worn leather armchair (1711 kb_chair01, front is -y) angled toward fireplace (-x west)!
prop(1711, -4.60, 0.35, 180)
sets.standard_lamp(p, (-5.45, -0.20, F), 0, style='shade', colour=(244, 212, 152), seed=51)

# Plush sofa (1706 kb_couch03, 2.17 m, front is -y) facing WEST (-x) toward the fireplace!
prop(1706, -1.55, 0.90, 180)

# Low walnut coffee table cleanly centered between sofa (-1.55) and armchair (-4.60)
ct = sets.Set(p, 'coffee table', (-3.05, 0.90, F), 270, 52)
ctm = ct.mesh
ctm.box((-0.36, -0.62, 0.40), (0.36, 0.62, 0.45), OAK_T, (176, 128, 86))
ctm.box((-0.28, -0.54, 0.34), (0.28, 0.54, 0.40), WALNUT_T, (255, 255, 255))
for lx in (-0.30, 0.24):
    for ly in (-0.54, 0.48):
        ctm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.34), WALNUT_T, (255, 255, 255))
ctm.rod((-0.08, -0.26, 0.45), (-0.08, -0.26, 0.62), 0.045, BRASS_T, (255, 255, 255), sides=8, end_radius=0.022)
ctm.box((-0.14, 0.02, 0.45), (0.18, 0.34, 0.46), POSTER_1, (255, 255, 255))
ctm.rod((0.12, 0.40, 0.45), (0.12, 0.40, 0.53), 0.036, BRASS_T, (255, 255, 255), sides=6)
ctm.rod((-0.14, -0.40, 0.45), (-0.14, -0.40, 0.53), 0.036, BRASS_T, (255, 255, 255), sides=6)
ctm.solid((-0.36, -0.62, 0), (0.36, 0.62, 0.45))
ct.occupies((-0.36, -0.62, 0), (0.36, 0.62, 0.64))
ctm.make()

# Small round rehearsal/tea table by the sunny north middle window with two facing chairs!
RT_X, RT_Y = -2.20, 4.35
rt = sets.Set(p, 'round table', (RT_X, RT_Y, F), 270, 55)
rtm = rt.mesh
rtm.rod((0, 0, 0.70), (0, 0, 0.74), 0.34, OAK_T, (194, 148, 102), sides=14)
rtm.rod((0, 0, 0.04), (0, 0, 0.70), 0.045, WALNUT_T, (255, 255, 255), sides=8)
rtm.rod((0, 0, 0.0), (0, 0, 0.04), 0.24, WALNUT_T, (255, 255, 255), sides=10)
# Pedestal collision lets seated/approaching residents step cleanly right up to the tabletop edge!
rtm.solid((-0.18, -0.18, 0), (0.18, 0.18, 0.74))
rt.occupies((-0.34, -0.34, 0), (0.34, 0.34, 0.85))
rtm.make()
sets.cup(p, (RT_X - 0.13, RT_Y + 0.08, F + 0.74), 0, (242, 232, 214), mug=True, seed=56)
sets.cup(p, (RT_X + 0.14, RT_Y - 0.07, F + 0.74), 180, (124, 42, 42), mug=True, seed=57)
# 1720 rest_chair front is -y: facing=0 faces +x (east), facing=180 faces -x (west)!
prop(1720, RT_X - 1.02, RT_Y, 0)
prop(1720, RT_X + 1.02, RT_Y, 180)

# Entry console table on east wall (x=X1=2.15, y=-0.55)
ec = sets.Set(p, 'entry console', (X1, -0.55, F), 270, 58)
ecm = ec.mesh
ecm.box((-0.36, -0.55, 0.72), (0.0, 0.55, 0.76), OAK_T, (194, 148, 102))
for ly in (-0.49, 0.45):
    ecm.box((-0.32, ly, 0.0), (-0.04, ly + 0.04, 0.72), WALNUT_T, (255, 255, 255))
ecm.box((-0.28, -0.48, 0.22), (-0.06, 0.48, 0.25), WALNUT_T, (255, 255, 255))
ecm.rod((-0.18, -0.26, 0.76), (-0.18, -0.26, 0.80), 0.10, BRASS_T, (255, 255, 255), sides=8)
ecm.solid((-0.36, -0.55, 0), (0.0, 0.55, 0.76))
ec.occupies((-0.36, -0.55, 0), (0.0, 0.55, 0.82))
ecm.make()

# Potted palms/plants (cleanly clear of double bass & walls!)
prop(2253, -6.25, 5.28, 0)
prop(2253, 1.68, 2.22, 180)
prop(2253, -0.45, -1.95, 90)

# ---------------------------------------------------------------------------------------------------- 6) BACK-DOOR MUDROOM (F_LOW = -4.38)
mr = sets.Set(p, 'mudroom bench', (XV1, 5.08, F_LOW), 270, 62)
mrm = mr.mesh
mrm.box((-0.32, -0.48, 0.42), (0.0, 0.48, 0.46), OAK_T, (186, 142, 98))
for ly in (-0.42, 0.38):
    mrm.box((-0.28, ly, 0.0), (-0.04, ly + 0.04, 0.42), WALNUT_T, (255, 255, 255))
mrm.box((-0.04, -0.46, 1.52), (0.0, 0.46, 1.62), WALNUT_T, (255, 255, 255))
for py in (-0.34, -0.12, 0.12, 0.34):
    mrm.rod((-0.04, py, 1.57), (-0.11, py, 1.57), 0.012, BRASS_T, (255, 255, 255), sides=6)
mrm.solid((-0.32, -0.48, 0), (0.0, 0.48, 0.46))
mrm.make()

mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 64)
mats.mesh.face([(DOOR_F_C - 0.50, -1.96, F + 0.008), (DOOR_F_C + 0.50, -1.96, F + 0.008),
                (DOOR_F_C + 0.50, -1.32, F + 0.008), (DOOR_F_C - 0.50, -1.32, F + 0.008)], (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_B_C - 0.48, 5.02, F_LOW + 0.008), (DOOR_B_C + 0.48, 5.02, F_LOW + 0.008),
                (DOOR_B_C + 0.48, 5.66, F_LOW + 0.008), (DOOR_B_C - 0.48, 5.66, F_LOW + 0.008)], (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- 7) UPPER TOWER LISTENING LOFT (F_TOP = 0.65)
desk = sets.Set(p, 'tower desk', (XT1, 1.35, F_TOP), 270, 70)
dm_t = desk.mesh
dm_t.box((-0.58, -0.66, 0.72), (0.0, 0.66, 0.76), OAK_T, (194, 148, 102))
dm_t.box((-0.56, -0.64, 0.0), (-0.02, -0.34, 0.72), WALNUT_T, (255, 255, 255))
dm_t.box((-0.56, 0.34, 0.0), (-0.02, 0.64, 0.72), WALNUT_T, (255, 255, 255))
dm_t.face([(-0.44, -0.20, 0.764), (-0.14, -0.20, 0.764), (-0.14, 0.22, 0.764), (-0.44, 0.22, 0.764)],
          (0, 0, 1), MUSIC_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
dm_t.rod((-0.22, 0.46, 0.76), (-0.22, 0.46, 1.06), 0.015, BRASS_T, (255, 255, 255), sides=6)
dm_t.rod((-0.22, 0.46, 1.06), (-0.26, 0.36, 1.08), 0.065, sets.STEEL, (48, 96, 62), sides=8, end_radius=0.028)
dm_t.solid((-0.58, -0.66, 0), (0.0, 0.66, 0.76))
desk.occupies((-0.58, -0.66, 0), (0.0, 0.66, 1.12))
dm_t.make()
# 1806 med_office_chair has front at +y -> facing=180 puts front +y toward +x (east, toward desk)!
# Give full solid collision box so people cannot walk through its pedestal.
oc_s = sets.Set(p, 'office chair', (XT1 - 0.94, 1.35, F_TOP), 180, 1806)
oc_s.game(1806, 0, 0, 0)
oc_s.mesh.solid((-0.28, -0.28, 0.0), (0.28, 0.28, 0.95))
oc_s.occupies((-0.28, -0.28, 0.0), (0.28, 0.28, 0.98))
oc_s.mesh.make()

trec = sets.Set(p, 'tower records', (6.15, YT1, F_TOP), 270, 72)
trm = trec.mesh
# Thin back panel (y=-0.04..0.0) + left/right sides so ALL colorful LP spines show!
trm.box((-0.80, -0.04, 0.0), (0.80, 0.0, 2.04), WALNUT_T, (255, 255, 255))
trm.box((-0.80, -0.34, 0.0), (-0.76, 0.0, 2.04), WALNUT_T, (255, 255, 255))
trm.box((0.76, -0.34, 0.0), (0.80, 0.0, 2.04), WALNUT_T, (255, 255, 255))
for si, sz in enumerate((0.08, 0.50, 0.92, 1.34, 1.76)):
    trm.box((-0.78, -0.33, sz), (0.78, -0.02, sz + 0.03), WALNUT_T, (255, 255, 255))
    if si < 4:
        trm.box((-0.74, -0.31, sz + 0.03), (0.72, -0.04, sz + 0.34), VINYL_T, (255, 255, 255))
trm.solid((-0.80, -0.34, 0), (0.80, 0, 2.04))
trec.occupies((-0.80, -0.34, 0), (0.80, 0, 2.08))
trm.make()

# Tower reading armchair (1704 kb_chair03, front -y) facing NORTH (+y, facing=90!)
prop(1704, 6.18, -0.58, 90, z=F_TOP)
st_t = sets.Set(p, 'tower side table', (6.78, 0.08, F_TOP), 270, 74)
st_t.mesh.rod((0, 0, 0.52), (0, 0, 0.56), 0.22, OAK_T, (194, 148, 102), sides=10)
st_t.mesh.rod((0, 0, 0.02), (0, 0, 0.52), 0.03, WALNUT_T, (255, 255, 255), sides=6)
st_t.mesh.rod((0, 0, 0.0), (0, 0, 0.02), 0.15, WALNUT_T, (255, 255, 255), sides=8)
st_t.mesh.solid((-0.22, -0.22, 0), (0.22, 0.22, 0.56))
st_t.mesh.make()
sets.cup(p, (6.78, 0.08, F_TOP + 0.56), 0, (240, 232, 214), mug=True, seed=75)

trug = sets.Set(p, 'tower rug', (6.12, 1.80, F_TOP), 270, 76)
trug.mesh.face([(-0.68, -1.35, 0.008), (0.68, -1.35, 0.008), (0.68, 1.35, 0.008), (-0.68, 1.35, 0.008)],
               (0, 0, 1), RUG_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
trug.mesh.make()

# ---------------------------------------------------------------------------------------------------- 8) FRAMED JAZZ CLUB POSTERS & SMOKY WARM LAMPS
# Exact facing: 0=+x (west wall), 90=+y (south wall), 180=-x (east wall), 270=-y (north wall)
hang_poster(X1 - 0.005, -0.55, F + 1.85, 180, POSTER_1, name='velvet_mute')
hang_poster(X1 - 0.005, 0.95, F + 1.85, 180, POSTER_2, name='brass_lantern')
hang_poster(-0.35, Y0_DOOR + 0.005, F + 1.85, 90, POSTER_3, name='club_indigo')
hang_poster(-6.35, Y1 - 0.005, F + 1.85, 270, POSTER_4, name='harbor_room')
hang_poster(0.32, Y1 - 0.005, F + 1.85, 270, POSTER_5, name='cellar_door')
hang_poster(XT0 + 0.005, 1.45, F_MID + 0.45, 0, POSTER_1, name='stair_1')
hang_poster(XT0 + 0.005, 0.25, F_MID + 1.15, 0, POSTER_3, name='stair_2')
hang_poster(3.65, YT1 - 0.005, F_TOP + 1.55, 270, POSTER_2, name='tower_1')
hang_poster(XT1 - 0.005, 3.35, F_TOP + 1.55, 180, POSTER_4, name='tower_2')

sets.wall_lamp(p, (X0, -0.25, F), 0, z=1.95, style='sconce', colour=(255, 214, 148), seed=80)
sets.wall_lamp(p, (X0, 2.02, F), 0, z=1.95, style='sconce', colour=(255, 214, 148), seed=81)
sets.wall_lamp(p, (X1, 1.95, F), 180, z=1.95, style='sconce', colour=(255, 214, 148), seed=82)
sets.wall_lamp(p, (-2.65, Y1, F), 270, z=1.95, style='sconce', colour=(255, 214, 148), seed=83)
sets.wall_lamp(p, (XT0, 0.85, F_MID), 0, z=1.55, style='sconce', colour=(255, 214, 148), seed=84)
sets.wall_lamp(p, (XT1, 3.25, F_TOP), 180, z=1.80, style='sconce', colour=(255, 214, 148), seed=85)

sets.ceiling_lamps(p, (-3.15, 0.90, F), 270, H - F, rows=1, columns=2, spacing=(3.6, 2.2), style='globe', colour=(255, 224, 168))
sets.ceiling_lamps(p, (6.05, 1.40, F_TOP), 270, H_TOP - F_TOP, rows=1, columns=1, spacing=(2.2, 2.2), style='globe', colour=(255, 228, 178))

# ---------------------------------------------------------------------------------------------------- 9) PEOPLE (life.Home: Artie, Walt & Denise)
h = life.Home(p)
h.point('street', 0.52, -6.30, -4.46)
h.point('porch', 0.73, -4.10, -3.47)
h.point('entry', 0.73, -1.35, F)
h.point('salon', -0.25, -0.60, F)
h.point('salon_n', -0.25, 2.40, F)
h.point('fp_pass', -5.45, 1.45, F)
h.point('hearth_way', -5.65, 0.35, F)
h.point('bar_way', -3.95, -1.74, F)
h.point('record_way', -5.40, 3.04, F)
h.point('table_way', -2.20, 2.95, F)
h.point('table_w_app', RT_X - 0.51, 3.45, F)
h.point('table_e_app', RT_X + 0.51, 3.45, F)
h.point('stair_hall', 2.40, 3.50, F)
h.point('stair_top_f1', 3.27, 2.95, F)
h.point('f1_a', 3.27, 2.65, -3.26)
h.point('f1_q', 3.27, 2.15, -2.92)
h.point('f1_mid', 3.27, 1.30, (F + F_MID) / 2)
h.point('mid_land', 3.27, -0.82, F_MID)
h.point('mid_land2', 4.43, -0.82, F_MID)
h.point('loft_entry', 4.43, STAIR_Y1 + 0.60, F_TOP)
h.point('loft_east', 5.50, 3.20, F_TOP)
h.point('loft_desk', 5.50, 2.02, F_TOP)
h.point('loft_south', 5.50, 0.25, F_TOP)
h.link('street', 'porch', 'entry', 'salon', 'salon_n', 'table_way', 'record_way', 'fp_pass', 'hearth_way')
h.link('table_way', 'table_w_app')
h.link('table_way', 'table_e_app')
h.link('salon', 'bar_way')
h.link('salon_n', 'stair_hall', 'stair_top_f1', 'f1_a', 'f1_q', 'f1_mid', 'mid_land', 'mid_land2', 'loft_entry', 'loft_east', 'loft_desk', 'loft_south')
h.away(5.2, -11.5, -4.20)
h.away_during('CRASH4', 'GROVE1')

h.spot('armchair', 'hearth_way', (-4.60, 0.35), (-1, 0), 'sit', F, up=0.05)
h.spot('turntable', 'record_way', (-5.90, 3.04), (-1, 0), 'look', F)
h.spot('bar_guest', 'bar_way', (-4.32, -1.74), (-1, 0), 'look', F)
h.spot('table_w', 'table_w_app', (RT_X - 1.02, RT_Y), (1, 0), 'at_table', F, up=0.04)
h.spot('table_e', 'table_e_app', (RT_X + 1.02, RT_Y), (-1, 0), 'at_table', F, up=0.04)
h.spot('desk', 'loft_desk', (5.85, 2.02), (1, 0), 'look', F_TOP)
h.spot('loft_chair', 'loft_south', (6.18, -0.58), (0, 1), 'sit', F_TOP, up=0.05)

# Unique animations & spots at every single hour!
h.person(14, 'man', {0: 'armchair', 7: 'table_w', 8: 'out', 10: 'turntable', 12: 'desk', 15: 'armchair', 17: 'desk', 18: 'bar_guest', 21: 'loft_chair', 23: 'armchair'})
h.person(15, 'man', {0: 'out', 13: 'table_e', 16: 'turntable', 18: 'table_e', 22: 'out'})
h.person(11, 'woman', {0: 'out', 11: 'loft_chair', 14: 'table_w', 17: 'loft_chair', 20: 'out'})

# Verified kit false positives (zero actual holes or overlaps in ar_trumpeter_b or in renders):
p.explain('glenphouse02_lax comes up to',
          'Swap= replaces glenphouse02_lax with ar_trumpeter_b (which has zero overlaps); floors.py reloads the uncut original by name')
p.explain('1908.6 -1104.4',
          'back-door mudroom floor is solid at F_LOW=-4.38 (0.96 m below F=-3.42, matching exterior stone foundation), just outside looks.py -0.8 m slice')
p.explain('1908.3 -1103.4',
          'back-door exterior stoop is solid at F_LOW=-4.38 over flat ground -4.461, just outside looks.py -0.8 m slice for floor 1')
p.explain('1909.3 -1105.9',
          'open vertical stairwell shaft above Flight 1 landing; floor is solid at F=-3.42 below and guarded by walnut balustrade on tower loft')
p.explain('1909.1 -1110.6',
          'open vertical stairwell shaft above U-stair mid-landing; floor is solid at F_MID=-1.40 below and guarded by walnut balustrade on tower loft')

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0_BAY, Y0, F_LOW - 0.3), *local(XT1, Y1, H_TOP + 0.3))
p.zone_numbers = 'Rotation=0.000'
p.ini = '''[Indoor.TrumpeterLS]
Box=%s
Rotation=0.0000
Sky=4
Windows=1
''' % box

# ---------------------------------------------------------------------------------------------------- openings, street & goals
p.street = local(0.52, -6.30, -4.40)
p.opening((DOOR_F[0], -2.273, F), (DOOR_F[1], Y0_DOOR, DOOR_F[2]), axis=1)
p.opening((DOOR_B[0], YV1, F_LOW), (DOOR_B[1], 5.891, DOOR_B[2]), axis=1)
p.opening((W_SW[0], -3.070, W_SW[2]), (W_SW[1], Y0, W_SW[3]), axis=1)
p.opening((W_SM[0], -3.070, W_SM[2]), (W_SM[1], Y0, W_SM[3]), axis=1)
p.opening((W_NW[0], Y1, W_NW[2]), (W_NW[1], 5.891, W_NW[3]), axis=1)
p.opening((W_NM[0], Y1, W_NM[2]), (W_NM[1], 5.891, W_NM[3]), axis=1)
p.opening((W_TS[0], -1.609, W_TS[2]), (W_TS[1], YT0, W_TS[3]), axis=1)
p.opening((XT1, W_TE[0], W_TE[2]), (7.312, W_TE[1], W_TE[3]), axis=0)

p.goals = {
    'front door inside': local(0.73, -1.55, F + 0.25),
    'living salon': local(-0.25, -0.60, F + 0.25),
    'fireplace': local(-5.80, 0.89, F + 0.25),
    'bar front': local(-3.95, -1.74, F + 0.25),
    'record library': local(-5.55, 3.04, F + 0.25),
    'double bass': local(-5.65, 4.25, F + 0.25),
    'round table': local(RT_X, 2.95, F + 0.25),
    'stair entry': local(3.28, STAIR_Y1 + 0.50, F + 0.25),
    'stair mid landing': local(3.89, -0.82, F_MID + 0.25),
    'tower loft': local(4.50, STAIR_Y1 + 0.60, F_TOP + 0.25),
    'tower desk': local(5.50, 1.35, F_TOP + 0.25),
    'tower armchair': local(5.65, 0.25, F_TOP + 0.25),
    'back door inside': local(DOOR_B_C, 5.05, F_LOW + 0.25),
    'back yard': local(DOOR_B_C, 6.75, -4.20),
}

EYES = [local(*q) for q in (
    (0.73, -1.55, F + 1.65),
    (-0.40, -0.40, F + 1.65),
    (-3.30, -0.85, F + 1.65),
    (-3.95, -1.74, F + 1.65),
    (-5.40, 2.75, F + 1.65),
    (-5.20, 4.40, F + 1.65),
    (-2.20, 3.15, F + 1.65),
    (2.40, 3.50, F + 1.65),
    (3.28, -0.82, F_MID + 1.65),
    (4.50, 3.45, F_TOP + 1.65),
    (5.85, 1.85, F_TOP + 1.65),
    (3.03, 5.05, F_LOW + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((5.2, -16.5, -1.5), (0.8, -2.5, -0.7), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.4, 1.2, 18.0), (-0.4, 1.25, -3.45), (1280, 800), 52, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((1.15, -1.85, F + 1.65), (-5.80, 1.40, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-5.60, 4.20, F + 1.65), (2.40, 0.80, F + 1.25), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    loft = look((5.95, 3.85, F_TOP + 1.60), (5.50, -0.80, F_TOP + 1.05), (1280, 800), 80)
    loft.save(os.path.join(folder, 'loft.png'))
    stair_v = look((3.28, 3.70, F + 1.60), (3.85, -1.20, F_MID + 1.05), (1280, 800), 78)
    stair_v.save(os.path.join(folder, 'stairs.png'))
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
