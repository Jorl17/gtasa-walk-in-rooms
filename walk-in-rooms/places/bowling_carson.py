"""The Bowled Spot in Fort Carson: des_stwnbowl at (-98.2, 1180.1, 18.7).

A small-town 1992 desert bowling alley that has seen better days: four lanes of polished maple with pin decks, gutters,
and a classic 7-10 split left on lane 3; two fiberglass ball returns with swirled balls; clusters of burnt-orange
molded plastic seats with scoring pedestals; a painted desert sunset mural over the pins; a low wood-panelled ceiling
with hanging opal bubble lamps; a wall of forty rental-shoe cubbies behind the check-in desk; a recessed snack hatch
looking into a lit little kitchen; felt league banners hanging overhead; and a broken wooden high-score board with one
slat hanging crooked.

The north entrance replaces the painted four-door staddoors1 panel with a real pair of aluminium-framed clear glass
doors flanked by real storefront sidelights, matching the exterior corrugated metal and navy transom.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('BowlingCarson', 'des_stwnbowl', (-94, 1175), 102640, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_stwnbowl (Rotation = 0.0, aligned with world axes):
# Main hall col box 8: x = -7.346..10.053, y = -13.885..8.006, flat roof top = 3.752.
# Ground/sidewalk (s_bit_06, s_bit_03) is dead flat at z = 0.0078 under the whole footprint.
F = 0.06          # 5.2 cm above ground 0.0078 everywhere
H = 3.20          # low cozy wood-panelled ceiling (3.14 m clear) beneath the 3.75 m flat roof

# Public room walls (L-shaped around the closed-off snack kitchen / pinsetter room in the south-east):
#   West lane hall:   x = -7.15..1.85,  y = -13.60..7.95
#   East lobby/conc.: x =  1.85..9.85,  y =   0.00..7.95
#   Snack backroom:   x =  2.15..5.05,  y =  -1.65..0.00 (visible through the open snack hatch!)
X_W = -7.15
X_M = 1.85        # east wall of the 4-lane hall (south of y=0)
X_E = 9.85
Y_S = -13.60      # south back wall behind pin decks
Y_P = 0.00        # east-west partition wall facing the front door (rental counter + snack hatch)
Y_N = 7.95        # inner face of north entrance facade (outer face = 8.306, inner facade plane = 8.006)

# Entrance cutout matching exact staddoors1 painted panel:
#   x = 2.946..8.509, y = 8.006, z = 0.006..2.506
ENT_X0, ENT_X1 = 2.946, 8.509
ENT_TOP = 2.506
ENT_C = (ENT_X0 + ENT_X1) / 2.0      # 5.7275
DOOR_L_HINGE = ENT_C - 0.96          # 4.7675 (leaf goes +x to 5.7175)
DOOR_R_HINGE = ENT_C + 0.96          # 6.6875 (leaf goes -x to 5.7375, 2 cm center gap)
DOOR_TOP = F + 2.10                  # 2.16 (matches shop_narrow height + fits below navy transom bar)
ENT_Y = 7.985                        # hinge/pane plane flush inside 7.95..8.01 so door stays inside opening

# Four bowling lanes (west hall, running north-south):
LANE_XS = (-5.70, -4.00, -1.60, 0.10)
LANE_W = 1.10
GUT_W = 0.25
Y_PIN_BACK = -13.45
Y_PIN_HEAD = -12.35
Y_LANE_START = -2.10    # foul line
Y_APPROACH_END = 1.10   # back edge of approach planks

# Snack hatch opening in partition wall at y = Y_P (0.00)
HATCH_X0, HATCH_X1 = 2.35, 5.05
HATCH_Z0, HATCH_Z1 = F + 0.96, F + 2.04

# ---------------------------------------------------------------------------------------------------- colours & fonts
CREAM = (238, 228, 204)
WARM_WHITE = (242, 236, 220)
NAVY = (28, 40, 68)
RUST = (164, 58, 42)
MUSTARD = (212, 162, 62)
TEAL = (48, 96, 108)
ORANGE_SEAT = (214, 92, 34)
ORANGE_DARK = (162, 62, 22)
WALNUT = (86, 56, 36)
WALNUT_DARK = (54, 34, 22)
INK = (34, 28, 24)
ALUM = (134, 140, 146)
CHROME = (206, 210, 214)
STEEL = sets.STEEL
PAINT_COL = (240, 232, 214)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- custom textures
# 1. Warm vertical walnut wood wall panelling (used floor-to-ceiling — authentic 1960s/1992 bowling alley)
rng = np.random.RandomState(41)
panel_arr = np.zeros((128, 128, 3), dtype=float)
panel_arr[:, :] = (138, 92, 58)
for x in range(0, 128, 16):
    shade = rng.uniform(-14, 14)
    panel_arr[:, x:x + 16] += shade
    # subtle vertical wood grain lines
    for gx in range(2, 15, 3):
        panel_arr[:, x + gx] += rng.uniform(-6, 6, 128)[:, None]
    panel_arr[:, x:x + 1] -= 52
    panel_arr[:, x + 15:x + 16] -= 18
panel_arr += rng.normal(0, 3.5, (128, 128, 1))
PANEL_T = p.texture('bc_panel', Image.fromarray(np.clip(panel_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Low wood-panelled acoustic ceiling (honey-cedar planks running crosswise, distinct from walls)
rng = np.random.RandomState(42)
ceil_arr = np.zeros((128, 128, 3), dtype=float)
ceil_arr[:, :] = (164, 126, 86)
for y in range(0, 128, 16):
    ceil_arr[y:y + 16, :] += rng.uniform(-10, 10)
    ceil_arr[y:y + 1, :] -= 46
ceil_arr += rng.normal(0, 4.0, (128, 128, 1))
CEIL_T = p.texture('bc_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Worn retro bowling-alley concourse carpet (deep teal-slate with muted amber/rust/cream flecks — NOT checked!)
rng = np.random.RandomState(43)
carp_arr = np.full((128, 128, 3), (46, 72, 82), dtype=float)
carp_arr += rng.normal(0, 7.0, (128, 128, 1))
carp_img = Image.fromarray(np.clip(carp_arr, 0, 255).astype(np.uint8))
dc = ImageDraw.Draw(carp_img)
fleck_cols = [(186, 106, 52), (206, 168, 78), (74, 114, 124), (138, 62, 54), (32, 48, 56)]
for _ in range(180):
    fx, fy = int(rng.randint(0, 128)), int(rng.randint(0, 128))
    c = fleck_cols[int(rng.randint(0, len(fleck_cols)))]
    s = int(rng.randint(2, 5))
    dc.rectangle((fx, fy, fx + s, fy + 1), fill=c)
# Subtle faint boomerang arcs like 1960s/70s worn carpet
for bx, by in ((24, 30), (92, 84)):
    dc.arc((bx - 12, by - 6, bx + 12, by + 6), 200, 340, fill=(68, 102, 112), width=1)
CARPET_T = p.texture('bc_carpet', carp_img, plain=True)

# 4. Polished maple bowling lane strips (warm narrow amber boards running along Y!)
rng = np.random.RandomState(44)
maple_arr = np.zeros((128, 128, 3), dtype=float)
maple_arr[:, :] = (210, 166, 102)
for x in range(0, 128, 4):
    maple_arr[:, x:x + 4] += rng.uniform(-16, 16)
    # darker joints sporadically along board length
    jy = int(rng.randint(8, 120))
    maple_arr[jy:jy + 1, x:x + 4] -= 34
maple_arr += rng.normal(0, 3.0, (128, 128, 1))
# Slight sheen variation across lane width (oiled center wear)
xs_n = np.linspace(-1, 1, 128)[None, :, None]
maple_arr += (1.0 - xs_n ** 2) * 14.0
MAPLE_T = p.texture('bc_maple', Image.fromarray(np.clip(maple_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Plain subtle painted surface for solid colored trims, frames, seats, metal
rng = np.random.RandomState(45)
paint_arr = np.clip(rng.normal(236, 3.0, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT_T = p.texture('bc_paint', Image.fromarray(paint_arr), plain=True)

# 6. Aged cream ceramic wall tile for the snack kitchen back wall
tile_img = Image.new('RGB', (128, 128), (222, 212, 188))
dt = ImageDraw.Draw(tile_img)
for g in range(0, 128, 16):
    dt.line((0, g, 127, g), fill=(156, 146, 128), width=1)
    dt.line((g, 0, g, 127), fill=(156, 146, 128), width=1)
tile_arr = np.clip(np.asarray(tile_img, float) + np.random.RandomState(46).normal(0, 4, (128, 128, 1)), 0, 255)
TILE_T = p.texture('bc_tile', Image.fromarray(tile_arr.astype(np.uint8)), plain=True)

# 7. Ribbed entrance doormat
mat_img = Image.new('RGB', (64, 64), (54, 58, 64))
dm = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(32, 36, 40))
MAT_T = p.texture('bc_mat', mat_img, plain=True)

# 8. Painted desert sunset mural over the four pins (1024 x 256)
sunset = Image.new('RGB', (1024, 256), (222, 108, 48))
ds = ImageDraw.Draw(sunset)
sky_bands = [
    (0, 32, (62, 42, 74)),
    (32, 64, (108, 52, 82)),
    (64, 96, (164, 66, 66)),
    (96, 130, (206, 94, 52)),
    (130, 166, (232, 136, 56)),
    (166, 204, (242, 182, 78)),
    (204, 256, (246, 214, 126)),
]
for y0, y1, col in sky_bands:
    ds.rectangle((0, y0, 1024, y1), fill=col)
# Soft feathered horizontal stripes like a 1970s painted mural
for y in (32, 64, 96, 130, 166, 204):
    ds.rectangle((0, y - 3, 1024, y + 3), fill=None)
# Big warm setting sun disk behind the center mesas
ds.ellipse((410, 88, 614, 292), fill=(252, 232, 164))
ds.ellipse((430, 108, 594, 272), fill=(255, 244, 198))
# Distant purple-brown desert mesas (Bone County silhouette!)
far_mesa = [(0, 256), (0, 196), (95, 196), (130, 174), (245, 174), (275, 198), (390, 198),
            (415, 184), (470, 184), (495, 206), (620, 206), (655, 168), (790, 168), (828, 196),
            (920, 196), (950, 180), (1024, 180), (1024, 256)]
ds.polygon(far_mesa, fill=(118, 60, 56))
# Foreground darker ridges + tiny saguaro cacti silhouettes
near_mesa = [(0, 256), (0, 218), (185, 218), (225, 204), (350, 204), (400, 224),
             (615, 224), (665, 206), (860, 206), (915, 222), (1024, 222), (1024, 256)]
ds.polygon(near_mesa, fill=(68, 36, 38))
for cx, cy, ch in ((128, 220, 42), (310, 206, 30), (740, 208, 36), (915, 224, 34)):
    ds.rectangle((cx - 3, cy - ch, cx + 3, cy + 4), fill=(52, 26, 28))
    ds.rectangle((cx - 12, cy - ch + 10, cx - 3, cy - ch + 15), fill=(52, 26, 28))
    ds.rectangle((cx - 12, cy - ch + 2, cx - 8, cy - ch + 14), fill=(52, 26, 28))
    ds.rectangle((cx + 3, cy - ch + 16, cx + 11, cy - ch + 20), fill=(52, 26, 28))
    ds.rectangle((cx + 7, cy - ch + 7, cx + 11, cy - ch + 19), fill=(52, 26, 28))
# Retro painted pin & sunburst star accents at edges (like faded hand-painted alley art)
for sx in (68, 956):
    ds.polygon([(sx, 42), (sx + 10, 68), (sx + 34, 72), (sx + 14, 86), (sx + 20, 112),
                (sx, 96), (sx - 20, 112), (sx - 14, 86), (sx - 34, 72), (sx - 10, 68)], fill=(246, 222, 146))
ds.text((512, 34), 'THE BOWLED SPOT  -  FORT CARSON', font=font(24, 'georgiab'), fill=(248, 228, 178), anchor='mm')
# Subtle age/fade grain
s_arr = np.asarray(sunset, float) * 0.90 + np.random.RandomState(47).normal(0, 5.5, (256, 1024, 1))
SUNSET_T = p.texture('bc_sunset', Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8)))

# 9. Broken high-score board (512 x 256)
hs = Image.new('RGB', (512, 256), (48, 36, 28))
dh = ImageDraw.Draw(hs)
dh.rectangle((4, 4, 507, 251), outline=(128, 92, 54), width=6)
dh.rectangle((14, 14, 497, 54), fill=(26, 38, 62))
dh.text((256, 34), 'HIGH SCORES  -  CARSON LANES', font=font(22, 'arialbd'), fill=(238, 206, 124), anchor='mm')
# Wooden letter slats; row 4 is dark/dead, row 5 is missing half its letters
rows_hs = [
    ('1.  EARL H.', '2 7'),
    ('2.  DALE B.', '264'),
    ('3.  RITA M.', '2 9'),
    ('4.  BOBBY C.', '241'),
    ('5.  -----', '---'),
    ('6.  RAY K.  (91)', '228'),
]
for i, (nm, sc) in enumerate(rows_hs):
    y = 66 + i * 30
    bg = (34, 28, 24) if i == 4 else (58, 48, 38)
    dh.rectangle((22, y, 490, y + 24), fill=bg, outline=(88, 68, 46), width=1)
    if i == 4:
        # blank crooked/fallen slot hint (we also model a 3D crooked slat in front!)
        dh.line((28, y + 12, 484, y + 12), fill=(22, 18, 16), width=3)
    else:
        dh.text((40, y + 12), nm, font=font(17, 'arialbd'), fill=(234, 224, 194), anchor='lm')
        dh.text((466, y + 12), sc, font=font(18, 'arialbd'), fill=(242, 188, 72), anchor='rm')
# Subtle diagonal crack across right side glass
dh.line((365, 56, 412, 160), fill=(178, 186, 188), width=2)
dh.line((412, 160, 468, 246), fill=(178, 186, 188), width=1)
hs_arr = np.asarray(hs, float) + np.random.RandomState(48).normal(0, 4.0, (256, 512, 1))
HISCORE_T = p.texture('bc_hiscore', Image.fromarray(np.clip(hs_arr, 0, 255).astype(np.uint8)))

# 10. Combined sign atlas (512 x 512) — saves draw calls!
#   Quadrants/strips:
#     y=0..96:     SNACK BAR header
#     y=96..192:   RENTAL SHOES - $1.50 header
#     y=192..320:  SNACK MENU chalkboard (left half 0..256) | LANE RATES (right half 256..512)
#     y=320..512:  NOTICE BOARD (left half 0..256) | AUG 1992 CALENDAR (right half 256..512)
atlas = Image.new('RGB', (512, 512), (40, 32, 26))
da = ImageDraw.Draw(atlas)
# Strip 1: SNACK BAR
da.rectangle((0, 0, 511, 95), fill=RUST, outline=CREAM, width=4)
da.text((256, 48), 'SNACK BAR', font=font(48, 'georgiab'), fill=CREAM, anchor='mm')
# Strip 2: RENTAL SHOES
da.rectangle((0, 96, 511, 191), fill=NAVY, outline=MUSTARD, width=4)
da.text((256, 144), 'RENTAL SHOES  $1.50', font=font(36, 'arialbd'), fill=CREAM, anchor='mm')
# Box 3L: Snack menu
da.rectangle((0, 192, 255, 319), fill=(32, 40, 36), outline=WALNUT, width=5)
da.text((128, 210), 'GRILL & DRINKS', font=font(15, 'arialbd'), fill=MUSTARD, anchor='mm')
for idx, (it, pr) in enumerate((('HOT DOG', '$1.50'), ('FRIES', '$1.25'), ('NACHOS', '$2.00'), ('SODA / COFFEE', '75c'))):
    yy = 236 + idx * 21
    da.text((18, yy), it, font=font(13, 'arialbd'), fill=CREAM, anchor='lm')
    da.text((238, yy), pr, font=font(13, 'arialbd'), fill=MUSTARD, anchor='rm')
# Box 3R: Lane rates
da.rectangle((256, 192, 511, 319), fill=CREAM, outline=NAVY, width=5)
da.text((384, 212), 'BOWLING RATES', font=font(16, 'georgiab'), fill=NAVY, anchor='mm')
for idx, (it, pr) in enumerate((('1 GAME', '$2.25'), ('SHOE RENTAL', '$1.50'), ('LEAGUE NIGHT', 'WED 7 PM'), ('NO OPEN TOES', 'PLS'))):
    yy = 238 + idx * 20
    da.text((274, yy), it, font=font(13, 'arialbd'), fill=INK, anchor='lm')
    da.text((494, yy), pr, font=font(13, 'arialbd'), fill=RUST, anchor='rm')
# Box 4L: League notice board
da.rectangle((0, 320, 255, 511), fill=(166, 128, 84), outline=WALNUT_DARK, width=6)
da.rectangle((18, 340, 122, 422), fill=WARM_WHITE, outline=INK, width=1)
da.text((70, 358), 'LEAGUE', font=font(14, 'arialbd'), fill=RUST, anchor='mm')
da.text((70, 378), 'WED 7 PM', font=font(12, 'arialbd'), fill=INK, anchor='mm')
da.text((70, 398), '4-MAN TEAM', font=font(10, 'arial'), fill=INK, anchor='mm')
da.rectangle((134, 346, 236, 434), fill=(242, 234, 184), outline=INK, width=1)
da.text((185, 366), 'LOST', font=font(14, 'arialbd'), fill=NAVY, anchor='mm')
da.text((185, 386), 'BLUE BAG', font=font(11, 'arialbd'), fill=INK, anchor='mm')
da.text((185, 408), 'ASK AT DESK', font=font(10, 'arial'), fill=INK, anchor='mm')
da.rectangle((26, 438, 224, 492), fill=(238, 228, 212), outline=RUST, width=2)
da.text((125, 465), 'LANE 3 OUT OF ORDER?\nNO, JUST HAUNTED.', font=font(12, 'arialbd'), fill=INK, anchor='mm')
# Box 4R: 1992 Calendar
da.rectangle((256, 320, 511, 511), fill=WARM_WHITE, outline=WALNUT, width=5)
da.rectangle((261, 325, 506, 368), fill=TEAL)
da.text((384, 346), 'AUGUST 1992', font=font(18, 'arialbd'), fill=CREAM, anchor='mm')
for i, ch in enumerate('SMTWTFS'):
    da.text((280 + i * 34, 382), ch, font=font(12, 'arialbd'), fill=RUST if i == 0 else TEAL, anchor='mm')
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        xx, yy = 280 + c * 34, 402 + r * 18
        if day == 12:
            da.ellipse((xx - 10, yy - 8, xx + 10, yy + 8), outline=RUST, width=2)
        da.text((xx, yy), str(day), font=font(11, 'arialbd'), fill=INK, anchor='mm')
        day += 1
ATLAS_T = p.texture('bc_atlas', atlas)

# 11. League banners atlas (512 x 256 — 4 distinct felt banners stacked!)
ban = Image.new('RGB', (512, 256), (40, 32, 26))
db = ImageDraw.Draw(ban)
banners_info = [
    ((128, 38, 42), MUSTARD, "CARSON KINGS  -  1978 CHAMPS"),
    ((32, 54, 92), CREAM, "DESERT STRIKERS  -  1984"),
    ((38, 86, 62), MUSTARD, "BONE CO. LEAGUE  -  1989"),
    ((156, 102, 34), CREAM, "MESA ROLLERS  -  1982"),
]
for i, (bg, fg, label) in enumerate(banners_info):
    y0, y1 = i * 64, (i + 1) * 64 - 1
    db.rectangle((0, y0, 511, y1), fill=bg, outline=fg, width=3)
    db.text((256, (y0 + y1) / 2), label, font=font(24, 'georgiab'), fill=fg, anchor='mm')
BANNER_T = p.texture('bc_banners', ban)

# 12. Lane number medallions atlas (512 x 128 -> 1, 2, 3, 4)
lnum = Image.new('RGB', (512, 128), (38, 44, 52))
dl = ImageDraw.Draw(lnum)
for i in range(4):
    cx = i * 128 + 64
    dl.ellipse((cx - 48, 16, cx + 48, 112), fill=(238, 198, 96), outline=RUST, width=6)
    dl.text((cx, 66), str(i + 1), font=font(64, 'arialbd'), fill=NAVY, anchor='mm')
LNUM_T = p.texture('bc_lanenums', lnum)


def uv_rect(x0, y0, x1, y1, w=512.0, h=512.0):
    return [(x0 / w, y1 / h), (x1 / w, y1 / h), (x1 / w, y0 / h), (x0 / w, y0 / h)]


# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile_sz=1.6, light=1.0, col=(255, 255, 255), uv=None):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), tex, col, tile_sz, uv=uv, light=light)


def wall_panel(axis, at, a0, a1, z0, z1, facing, tex=PANEL_T, tile_sz=1.5, col=(244, 232, 214), holes=(), light=1.0):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            zz1 = min(g0, z1)
            if zz1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, zz1), pt(u0, zz1)], normal, tex, col, tile_sz, light=light)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, z0, z1, out, holes=(), thick=0.08):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            if g0 - z > 0.005:
                v0, v1 = sorted((at, at + thick * out))
                low, high = ((v0, u0, z), (v1, u1, g0)) if axis == 0 else ((u0, v0, z), (u1, v1, g0))
                m.solid(low, high)
            z = max(z, g1)


def sign_n(mesh, x0, x1, y, z0, z1, tex, uv, light=1.08):
    """Vertical sign quad facing NORTH (+y), viewer looking south (-y): left is +x, right is -x."""
    mesh.face([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
              (0, 1, 0), tex, uv=uv, light=light)


def sign_s(mesh, x0, x1, y, z0, z1, tex, uv, light=1.08):
    """Vertical sign quad facing SOUTH (-y), viewer looking north (+y): left is -x, right is +x."""
    mesh.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)],
              (0, -1, 0), tex, uv=uv, light=light)


# --- Floors (all at F = 0.06, strictly > 4 cm above ground 0.0078) ---
# Concourse & seating pit carpet (north of the lanes approach)
flat(X_W, Y_APPROACH_END, X_E, Y_N, F, True, CARPET_T, 1.45)
# East lobby floor between partition wall (y = 0.00) and Y_APPROACH_END (1.10) — right in front of snack hatch & counter!
flat(X_M, Y_P, X_E, Y_APPROACH_END, F, True, CARPET_T, 1.45)
# Entrance vestibule threshold extending cleanly to the outer facade plane
flat(ENT_X0 - 0.05, Y_N, ENT_X1 + 0.05, 8.32, F, True, CARPET_T, 1.45)
# West hall lane/approach base floor (dark carpet base beneath the raised maple beds — NOT bc_paint!)
flat(X_W, Y_S, X_M, Y_APPROACH_END, F, True, CARPET_T, 1.45, col=(44, 48, 56))
# Approach polished maple slab across the full west hall
flat(X_W + 0.05, Y_LANE_START, X_M - 0.05, Y_APPROACH_END, F + 0.004, True, MAPLE_T, 1.15, light=1.08)
# West and east narrow side walkways along the lanes (dark carpet strips)
flat(X_W, Y_S, -6.50, Y_LANE_START, F + 0.004, True, CARPET_T, 1.45)
flat(0.90, Y_S, X_M, Y_LANE_START, F + 0.004, True, CARPET_T, 1.45)
# Center walkway/cap between Lane Pair A (1-2) and Lane Pair B (3-4)
flat(-3.20, Y_S, -2.40, Y_LANE_START, F + 0.004, True, CARPET_T, 1.45)
# Solid floor slabs covering whole L-shape (people walk solidly everywhere!)
m.solid((X_W - 0.15, Y_S - 0.15, F - 0.12), (X_M + 0.15, Y_N + 0.25, F))
m.solid((X_M, Y_P - 0.15, F - 0.12), (X_E + 0.15, Y_N + 0.36, F))

# --- Low wood-panelled ceilings (z = H = 3.20) with dark cross-beams ---
flat(X_W, Y_S, X_M, Y_N, H, False, CEIL_T, 1.6, light=1.05)
flat(X_M, Y_P, X_E, Y_N, H, False, CEIL_T, 1.6, light=1.05)
for by in (-11.0, -7.8, -4.6, -1.4, 1.8, 5.0):
    m.box((X_W, by - 0.08, H - 0.14), (X_M if by < Y_P else X_E, by + 0.08, H), PANEL_T, WALNUT_DARK)
# North-south longitudinal divider beam over x = X_M
m.box((X_M - 0.08, Y_P, H - 0.16), (X_M + 0.08, Y_N, H), PANEL_T, WALNUT_DARK)

# --- Exterior-facing and interior walls (one rich wood panelling floor-to-ceiling — NO wainscot+plaster!) ---
# West wall (full length)
wall_panel(0, X_W, Y_S, Y_N, F, H, 1)
solid_wall(0, X_W, Y_S, Y_N, F, H, -1)
# Retro red-cream-blue painted stripe echoing the exterior of des_stwnbowl along the lane walls
for z0, z1, col in ((F + 0.92, F + 1.00, (66, 122, 166)), (F + 1.00, F + 1.06, CREAM), (F + 1.06, F + 1.14, RUST)):
    m.box((X_W, Y_S, z0), (X_W + 0.015, Y_APPROACH_END, z1), PAINT_T, col)
    m.box((X_M - 0.015, Y_S, z0), (X_M, Y_P, z1), PAINT_T, col)

# South back wall behind pin decks
wall_panel(1, Y_S, X_W, X_M, F, H, 1, tex=PAINT_T, col=(40, 32, 34))
solid_wall(1, Y_S, X_W, X_M, F, H, -1)

# East wall of lane hall (separates lanes from hidden pinsetter/storage backroom)
wall_panel(0, X_M, Y_S, Y_P, F, H, -1)
solid_wall(0, X_M, Y_S, Y_P, F, H, 1)

# Partition wall at y = Y_P (faces north straight at the front doors!), with real snack hatch hole
hatch_holes = [(HATCH_X0, HATCH_X1, HATCH_Z0, HATCH_Z1)]
wall_panel(1, Y_P, X_M, X_E, F, H, 1, holes=hatch_holes)
solid_wall(1, Y_P, X_M, X_E, F, H, -1, holes=hatch_holes)

# East wall of concourse
wall_panel(0, X_E, Y_P, Y_N, F, H, -1)
solid_wall(0, X_E, Y_P, Y_N, F, H, 1)

# North entrance wall (full width X_W..X_E with big real cutout matching staddoors1!)
north_holes = [(ENT_X0, ENT_X1, F, ENT_TOP)]
wall_panel(1, Y_N, X_W, X_E, F, H, -1, holes=north_holes)
solid_wall(1, Y_N, X_W, X_E, F, H, 1, holes=north_holes)

# Baseboard / skirting & cornice trim on all main interior walls
for x0, y0, x1, y1 in (
    (X_W, Y_APPROACH_END, X_W + 0.025, Y_N),
    (X_E - 0.025, Y_P, X_E, Y_N),
    (X_M, Y_P, X_E, Y_P + 0.025),
    (X_W, Y_N - 0.025, ENT_X0, Y_N),
    (ENT_X1, Y_N - 0.025, X_E, Y_N),
):
    m.box((x0, y0, F), (x1, y1, F + 0.11), PAINT_T, WALNUT_DARK)
    m.box((x0, y0, H - 0.08), (x1, y1, H), PAINT_T, WALNUT_DARK)

# --- Visible lit little snack kitchen behind the hatch (y = -1.65..0.00, x = 2.05..5.35) ---
KX0, KX1, KY0 = 2.05, 5.35, -1.65
flat(KX0, KY0, KX1, Y_P, F, True, TILE_T, 0.9, col=(188, 182, 168))
flat(KX0, KY0, KX1, Y_P, F + 2.75, False, CEIL_T, 1.1, col=(218, 212, 198), light=1.15)
wall_panel(1, KY0, KX0, KX1, F, F + 2.75, 1, tex=TILE_T, tile_sz=0.9, col=(238, 232, 216), light=1.1)
wall_panel(0, KX0, KY0, Y_P, F, F + 2.75, 1, tex=TILE_T, tile_sz=0.9, col=(226, 220, 204))
wall_panel(0, KX1, KY0, Y_P, F, F + 2.75, -1, tex=TILE_T, tile_sz=0.9, col=(226, 220, 204))
# Stainless prep counter, coffee pot, warm overhead heat lamp inside kitchen
m.box((KX0 + 0.10, KY0 + 0.04, F), (KX1 - 0.10, KY0 + 0.62, F + 0.90), PAINT_T, (152, 156, 162), skip='z')
m.box((KX0 + 0.10, KY0 + 0.02, F + 0.90), (KX1 - 0.10, KY0 + 0.66, F + 0.95), STEEL, (200, 204, 208), skip='z')
# Soda dispenser box & grill hood on back wall
m.box((2.55, KY0 + 0.16, F + 0.95), (3.12, KY0 + 0.54, F + 1.48), PAINT_T, (176, 54, 46), skip='z')
m.box((2.60, KY0 + 0.54, F + 1.15), (3.07, KY0 + 0.56, F + 1.42), PAINT_T, (238, 226, 196), skip='z')
m.box((3.55, KY0 + 0.08, F + 0.95), (4.65, KY0 + 0.58, F + 1.16), STEEL, (162, 166, 172), skip='z')
m.box((3.45, KY0 + 0.04, F + 1.98), (4.75, KY0 + 0.62, F + 2.28), STEEL, (182, 186, 190), skip='z')
# Hanging warm kitchen shelf with cups/plates
m.box((2.35, KY0 + 0.04, F + 1.56), (3.30, KY0 + 0.34, F + 1.60), STEEL, (196, 200, 204))
for sx in (2.52, 2.74, 2.96, 3.16):
    m.rod((sx, KY0 + 0.18, F + 1.60), (sx, KY0 + 0.18, F + 1.72), 0.045, PAINT_T, CREAM, sides=5)
# Glowing kitchen strip light above hatch
m.box((HATCH_X0 + 0.25, KY0 + 0.55, F + 2.48), (HATCH_X1 - 0.25, KY0 + 0.85, F + 2.58), PAINT_T, (255, 244, 212), light=1.7)
# Snack menu chalkboard on kitchen back wall (visible through hatch, facing +y!)
m.box((3.58, KY0 + 0.02, F + 1.28), (4.72, KY0 + 0.05, F + 1.88), PAINT_T, WALNUT_DARK, skip='y')
sign_n(m, 3.60, 4.70, KY0 + 0.056, F + 1.30, F + 1.86, ATLAS_T, uv_rect(4, 196, 252, 316), light=1.18)

m.make()

# ---------------------------------------------------------------------------------------------------- entrance doors & glass
sets.glass(p)
eframes = sets.Set(p, 'entrance frame', (0, 0, 0), 270, 1)
eglass = sets.Set(p, 'entrance glass', (0, 0, 0), 270, 2)
efm, egm = eframes.mesh, eglass.mesh

# Outer-to-inner aluminium reveal jambs & dark navy transom matching staddoors1 (flush with y = 8.006!)
efm.box((ENT_X0 - 0.04, Y_N - 0.01, F), (ENT_X0 + 0.04, 8.05, ENT_TOP + 0.02), PAINT_T, ALUM, solid=True)
efm.box((ENT_X1 - 0.04, Y_N - 0.01, F), (ENT_X1 + 0.04, 8.05, ENT_TOP + 0.02), PAINT_T, ALUM, solid=True)
# Dark navy transom bar spanning the whole opening above the 2.10 m doors (flush reveal seal!)
efm.box((ENT_X0 - 0.03, Y_N - 0.01, DOOR_TOP - 0.02), (ENT_X1 + 0.03, 8.05, ENT_TOP + 0.02), PAINT_T, NAVY, solid=True)
# Slim top door rail & vertical mullions flanking the double doors (clearance for hinge/swings!)
efm.box((ENT_X0, ENT_Y - 0.04, DOOR_TOP - 0.04), (ENT_X1, ENT_Y + 0.04, DOOR_TOP), PAINT_T, ALUM, solid=True, skip='Z')
for mx in (DOOR_L_HINGE - 0.03, DOOR_R_HINGE + 0.03):
    efm.box((mx - 0.025, ENT_Y - 0.04, F), (mx + 0.025, ENT_Y + 0.04, DOOR_TOP), PAINT_T, ALUM, solid=True)
# Flanking fixed storefront sidelights (left: ENT_X0..DOOR_L_HINGE, right: DOOR_R_HINGE..ENT_X1)
for sx0, sx1 in ((ENT_X0 + 0.04, DOOR_L_HINGE - 0.05), (DOOR_R_HINGE + 0.05, ENT_X1 - 0.04)):
    efm.box((sx0, ENT_Y - 0.03, F), (sx1, ENT_Y + 0.03, F + 0.16), PAINT_T, ALUM, solid=True)
    efm.box((sx0, ENT_Y - 0.03, F + 1.00), (sx1, ENT_Y + 0.03, F + 1.04), PAINT_T, ALUM)
    mid = (sx0 + sx1) / 2.0
    efm.box((mid - 0.02, ENT_Y - 0.03, F + 0.16), (mid + 0.02, ENT_Y + 0.03, DOOR_TOP - 0.04), PAINT_T, ALUM)
    egm.face([(sx0, ENT_Y, F + 0.16), (sx1, ENT_Y, F + 0.16), (sx1, ENT_Y, DOOR_TOP - 0.04), (sx0, ENT_Y, DOOR_TOP - 0.04)],
             (0, -1, 0), 'a51_glass', (214, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    egm.solid((sx0, ENT_Y - 0.02, F + 0.16), (sx1, ENT_Y + 0.02, DOOR_TOP - 0.04))

efm.make()
egm.make(glass=True)

# Real swinging double glass entrance doors (0.95 x 2.10 each -> 1.90 m wide opening!)
# Check limits so leaves swing cleanly BOTH ways >= 80° without clipping anything
door_l = p.door('shop_narrow', (DOOR_L_HINGE, ENT_Y, F), 0)
door_r = p.door('shop_narrow', (DOOR_R_HINGE, ENT_Y, F), 180)

# ---------------------------------------------------------------------------------------------------- cut des_stwnbowl
# Cut the main hall interior & exact staddoors1 entrance panel, keeping the exterior shell & flat roof untouched.
ROOM_VIS = ((-7.25, -13.75, 0.01), (9.98, 8.00, 3.65))
DOOR_HOLE_VIS = ((ENT_X0 - 0.01, 7.98, 0.004), (ENT_X1 + 0.01, 8.03, ENT_TOP + 0.01))
ROOM_COL = ((-7.25, -13.75, 0.01), (9.98, 8.01, 3.65))
DOOR_HOLE_COL = ((ENT_X0 - 0.01, 7.95, 0.004), (ENT_X1 + 0.01, 8.34, ENT_TOP + 0.01))

new_parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_VIS, **p.in_building(B))
    q = cut.part(q, *DOOR_HOLE_VIS, **p.in_building(B))
    new_parts.append(q)

# Add neat reveal frames inside the entrance doorway in building's own corrugated texture
new_parts.append(cut.frame((ENT_X0, 8.006, 0.006), (ENT_X1, 8.306, ENT_TOP), 1, 'corugwall1', uv=0.35))

solid = cut.collision(B.collision, *ROOM_COL, **p.in_building(B))
solid = cut.collision(solid, *DOOR_HOLE_COL, **p.in_building(B))
p.change_building(new_parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- 4 bowling lanes & pins
lanes = sets.Set(p, 'bowling lanes', (0, 0, 0), 270, 10)
lm = lanes.mesh

# Lane bed strips, gutters, divider caps, foul line, approach dots, lane arrows
for i, lx in enumerate(LANE_XS):
    x0, x1 = lx - LANE_W / 2, lx + LANE_W / 2
    # Polished maple lane bed (raised slightly for crisp gutter depth)
    lm.box((x0, Y_PIN_HEAD, F), (x1, Y_LANE_START, F + 0.025), MAPLE_T, (255, 246, 224), skip='z', light=1.08)
    # Pin deck maple surface
    lm.box((x0, Y_PIN_BACK, F), (x1, Y_PIN_HEAD, F + 0.025), MAPLE_T, (238, 226, 200), skip='z')
    # Dark slate recessed gutters (left & right — subtle contrast!)
    lm.box((x0 - GUT_W, Y_PIN_BACK, F), (x0, Y_LANE_START, F + 0.008), PAINT_T, (42, 46, 54), skip='z')
    lm.box((x1, Y_PIN_BACK, F), (x1 + GUT_W, Y_LANE_START, F + 0.008), PAINT_T, (42, 46, 54), skip='z')
    # Thin foul line bar across lane
    lm.box((x0, Y_LANE_START - 0.04, F + 0.026), (x1, Y_LANE_START + 0.04, F + 0.028), PAINT_T, (38, 22, 22), skip='z')
    # 5 aiming arrows on each lane (~2.1 m downlane from foul line)
    for k in range(-2, 3):
        ax = lx + k * 0.17
        ay = Y_LANE_START - 2.10 + abs(k) * 0.18
        lm.box((ax - 0.018, ay - 0.12, F + 0.026), (ax + 0.018, ay + 0.10, F + 0.028), PAINT_T, (68, 44, 24), skip='z')
    # 5 approach dots (just behind foul line)
    for k in (-2, -1, 0, 1, 2):
        dx = lx + k * 0.22
        lm.box((dx - 0.018, Y_LANE_START + 0.18 - 0.018, F + 0.006), (dx + 0.018, Y_LANE_START + 0.18 + 0.018, F + 0.008), PAINT_T, (48, 32, 22), skip='z')

    # Crisp 10-pin white-with-red-stripe bowling pins (Lane 3 has a classic 7-10 split left standing!)
    row_dx = 0.22
    row_dy = 0.195
    y_head = Y_PIN_HEAD - 0.28
    for r in range(4):
        for c in range(r + 1):
            px = lx + (c - r / 2.0) * row_dx
            py = y_head - r * row_dy
            if i == 1 and not (r == 3 and c in (0, 3)):
                continue
            # Lean low-poly silhouette: belly + red neck band + head (sides=5 keeps pins crisp and halves tris!)
            z0 = F + 0.025
            lm.rod((px, py, z0), (px, py, z0 + 0.25), 0.046, PAINT_T, (244, 240, 232), sides=5, end_radius=0.032)
            lm.rod((px, py, z0 + 0.25), (px, py, z0 + 0.30), 0.026, PAINT_T, (196, 44, 38), sides=5, end_radius=0.028)
            lm.rod((px, py, z0 + 0.30), (px, py, z0 + 0.39), 0.034, PAINT_T, (244, 240, 232), sides=5, end_radius=0.022)
    if i == 1:
        # One fallen pin lying sideways in the right gutter as a tiny story touch!
        lm.rod((lx + 0.36, y_head - 0.55, F + 0.05), (lx + 0.48, y_head - 0.86, F + 0.05), 0.044, PAINT_T, (244, 240, 232), sides=5, end_radius=0.028)

# Low side capping ledges between gutter pairs and outer walls
for cx0, cx1 in ((-6.52, -6.50), (-3.22, -3.18), (-2.42, -2.38), (0.88, 0.92)):
    lm.box((cx0, Y_PIN_BACK, F), (cx1, Y_LANE_START, F + 0.09), PAINT_T, (64, 68, 76), solid=True, skip='z')
# Narrow central divider kick-strip between lane pairs (between lanes 1-2 and 3-4)
for rx in (-4.85, -0.75):
    lm.box((rx - 0.05, Y_PIN_BACK, F), (rx + 0.05, Y_LANE_START, F + 0.08), PAINT_T, (96, 102, 110), solid=True, skip='z')

# Pinsetter masking unit / retro teal-walnut fascia hovering cleanly above the pins (z = 1.05..1.52)
# Leaves clear 0.60 m view of the pins AND leaves 1.68 m for the painted desert sunset mural RIGHT OVER them!
lm.box((X_W + 0.04, Y_PIN_HEAD - 0.25, F + 1.02), (X_M - 0.04, Y_PIN_HEAD + 0.14, F + 1.50), PAINT_T, (42, 68, 80))
lm.box((X_W + 0.04, Y_PIN_HEAD + 0.14, F + 1.02), (X_M - 0.04, Y_PIN_HEAD + 0.17, F + 1.08), PAINT_T, MUSTARD)
lm.box((X_W + 0.04, Y_PIN_HEAD + 0.14, F + 1.44), (X_M - 0.04, Y_PIN_HEAD + 0.17, F + 1.50), PAINT_T, RUST)
# Lit circular lane number medallions (1, 2, 3, 4 left-to-right when facing south from the approach!)
for i, lx in enumerate(LANE_XS):
    num_idx = 3 - i
    sign_n(lm, lx - 0.20, lx + 0.20, Y_PIN_HEAD + 0.18, F + 1.06, F + 1.46, LNUM_T,
           uv_rect(num_idx * 128, 0, (num_idx + 1) * 128, 128, 512.0, 128.0), light=1.35)
# Soft strip light underneath the masking unit illuminating the white pins brightly!
for lx in LANE_XS:
    lm.box((lx - 0.45, Y_PIN_HEAD - 0.35, F + 0.99), (lx + 0.45, Y_PIN_HEAD - 0.12, F + 1.02),
           PAINT_T, (255, 246, 224), light=1.80)
# Solid collision covering the pinsetter deck & masking bar so nobody walks into the pins!
lm.solid((X_W + 0.04, Y_PIN_BACK, F), (X_M - 0.04, Y_PIN_HEAD + 0.16, F + 1.52))

# Painted sunset mural spanning the entire south back wall RIGHT OVER THE PINS (facing +y, left-to-right!)
sign_n(lm, X_W + 0.06, X_M - 0.06, Y_S + 0.04, F + 1.50, H - 0.08, SUNSET_T, [(0, 1), (1, 1), (1, 0), (0, 0)], light=1.22)
# Subtle vertical dark wood frame strips edging the sunset mural
lm.box((X_W, Y_S, F + 1.46), (X_W + 0.08, Y_S + 0.07, H), PAINT_T, WALNUT_DARK, skip='y')
lm.box((X_M - 0.08, Y_S, F + 1.46), (X_M, Y_S + 0.07, H), PAINT_T, WALNUT_DARK, skip='y')

lanes.occupies((X_W + 0.05, Y_PIN_BACK, 0), (X_M - 0.05, Y_LANE_START, 0.50))
lm.make()

# ---------------------------------------------------------------------------------------------------- ball returns (x2)
BALL_COLS = [
    (168, 34, 34),    # cherry red
    (36, 78, 152),    # cobalt blue
    (26, 28, 32),     # classic black
    (198, 148, 36),   # mustard gold
    (42, 118, 86),    # forest teal
    (128, 42, 102),   # plum
]


def ball_sphere(mesh, cx, cy, cz, r=0.108, col=(168, 34, 34)):
    """Low-poly glossy bowling ball built from 2 tapered frustums (clean round read, lean tris!)."""
    mesh.rod((cx, cy, cz - r), (cx, cy, cz), r * 0.56, PAINT_T, col, sides=6, end_radius=r)
    mesh.rod((cx, cy, cz), (cx, cy, cz + r), r, PAINT_T, col, sides=6, end_radius=r * 0.56)


returns = sets.Set(p, 'ball returns', (0, 0, 0), 270, 11)
rm = returns.mesh
for ri, rx in enumerate((-4.85, -0.75)):
    # Retro fiberglass/cream & orange return hood straddling the lane pair edge at y = -1.65..0.15
    rm.box((rx - 0.22, -1.70, F), (rx + 0.22, -0.95, F + 0.48), PAINT_T, (58, 62, 70))
    rm.box((rx - 0.24, -1.72, F + 0.44), (rx + 0.24, -0.94, F + 0.54), PAINT_T, ORANGE_SEAT)
    rm.box((rx - 0.20, -1.68, F + 0.54), (rx + 0.20, -1.00, F + 0.62), PAINT_T, CREAM)
    # Twin brushed steel return rails extending south-to-north to hold returned balls
    for sx in (-0.11, 0.11):
        rm.rod((rx + sx, -0.95, F + 0.48), (rx + sx, 0.18, F + 0.48), 0.024, STEEL, CHROME, sides=6)
    # End pedestal support leg at y = 0.12
    rm.box((rx - 0.15, 0.06, F), (rx + 0.15, 0.20, F + 0.48), PAINT_T, (58, 62, 70))
    rm.box((rx - 0.17, 0.04, F + 0.45), (rx + 0.17, 0.22, F + 0.51), STEEL, CHROME)
    # 4 glossy bowling balls resting neatly on the twin steel rails
    for bi in range(4):
        by = -0.76 + bi * 0.23
        ball_sphere(rm, rx, by, F + 0.57, r=0.105, col=BALL_COLS[(ri * 3 + bi) % len(BALL_COLS)])
    rm.solid((rx - 0.24, -1.72, F), (rx + 0.24, 0.22, F + 0.66))
    returns.occupies((rx - 0.24, -1.72, F), (rx + 0.24, 0.22, F + 0.70))
rm.make()

# ---------------------------------------------------------------------------------------------------- orange plastic seats & scorers
seats_set = sets.Set(p, 'bowler seating', (0, 0, 0), 270, 12)
sm = seats_set.mesh


def orange_seat(cx, cy, face_y=-1, z_base=F):
    """Molded 1970s burnt-orange fiberglass bowler bucket seat facing south (-y by default)."""
    # Chrome tubular legs & cross-frame (sides=4 keeps tris lean!)
    for lx in (-0.19, 0.19):
        for ly in (-0.18, 0.18):
            sm.rod((cx + lx, cy + ly, z_base), (cx + lx, cy + ly, z_base + 0.41), 0.015, STEEL, CHROME, sides=4)
    sm.box((cx - 0.21, cy - 0.20, z_base + 0.39), (cx + 0.21, cy + 0.20, z_base + 0.42), STEEL, (62, 66, 72))
    # Orange molded seat pan
    sm.box((cx - 0.23, cy - 0.22, z_base + 0.42), (cx + 0.23, cy + 0.22, z_base + 0.48), PAINT_T, ORANGE_SEAT)
    # Curved backrest rising on the BACK side (opposite face_y!)
    by = cy - face_y * 0.20
    sm.box((cx - 0.23, by - 0.035, z_base + 0.48), (cx + 0.23, by + 0.035, z_base + 0.84), PAINT_T, ORANGE_SEAT)
    # Side lip cheeks giving that classic mid-century bucket silhouette
    for sx in (-0.23, 0.20):
        sm.box((cx + sx, cy - face_y * 0.10, z_base + 0.48), (cx + sx + 0.03, cy - face_y * 0.22, z_base + 0.68), PAINT_T, ORANGE_DARK)
    sm.solid((cx - 0.24, cy - 0.24, z_base), (cx + 0.24, cy + 0.24, z_base + 0.84))


for rx in (-4.85, -0.75):
    # Central raised steel tubular beam & 4 orange bucket seats facing SOUTH (-y toward the lanes!)
    for ox in (-0.84, -0.28, 0.28, 0.84):
        orange_seat(rx + ox, 2.74, face_y=-1)
    # Back rail connecting the cluster cleanly
    sm.box((rx - 0.98, 2.93, F + 0.38), (rx + 0.98, 2.99, F + 0.42), STEEL, CHROME)
    # Wide retro bowler scorer's console desk directly in front of all 4 seats (2.10 m wide, snug knee clearance!)
    for leg_x in (-0.78, 0.78):
        sm.rod((rx + leg_x, 1.90, F), (rx + leg_x, 1.90, F + 0.72), 0.036, STEEL, (54, 58, 64), sides=6)
        sm.box((rx + leg_x - 0.14, 1.70, F), (rx + leg_x + 0.14, 2.10, F + 0.035), STEEL, (54, 58, 64), skip='z')
    sm.box((rx - 1.05, 1.68, F + 0.72), (rx + 1.05, 2.14, F + 0.76), PAINT_T, CREAM)
    sm.box((rx - 1.07, 1.66, F + 0.70), (rx + 1.07, 2.16, F + 0.72), PAINT_T, WALNUT)
    # Two paper score sheets, yellow pencils & ashtray on the wide scorer console
    for sx_off in (-0.46, 0.46):
        sm.box((rx + sx_off - 0.18, 1.78, F + 0.76), (rx + sx_off + 0.16, 2.02, F + 0.768), PAINT_T, WARM_WHITE, skip='z')
        sm.rod((rx + sx_off + 0.19, 1.82, F + 0.774), (rx + sx_off + 0.27, 2.00, F + 0.774), 0.007, PAINT_T, (226, 182, 42), sides=4)
    sm.rod((rx, 1.91, F + 0.76), (rx, 1.91, F + 0.788), 0.052, PAINT_T, (148, 72, 44), sides=6)
    sm.solid((rx - 1.07, 1.66, F), (rx + 1.07, 2.16, F + 0.78))
    seats_set.occupies((rx - 1.15, 1.64, F), (rx + 1.15, 3.04, F + 0.88))

sm.make()

# ---------------------------------------------------------------------------------------------------- rental counter & shoe wall
ctr = sets.Set(p, 'rental counter', (0, 0, 0), 270, 13)
cm = ctr.mesh

# Service counter on the east side of the partition wall (x = 5.75..8.85, y = 1.65..2.25; 1.00 m east end clearance!)
CX0, CX1, CY0, CY1 = 5.75, 8.85, 1.65, 2.25
cm.box((CX0, CY0, F), (CX1, CY1, F + 0.90), PANEL_T, (176, 126, 82), skip='z')
cm.box((CX0, CY1 - 0.02, F), (CX1, CY1 + 0.02, F + 0.12), PAINT_T, NAVY, skip='z')          # kickplate
for ux in np.linspace(CX0 + 0.14, CX1 - 0.14, 12):
    cm.box((ux - 0.04, CY1, F + 0.14), (ux + 0.04, CY1 + 0.025, F + 0.88), PANEL_T, (124, 82, 50), skip='y')
cm.box((CX0 - 0.05, CY0 - 0.04, F + 0.90), (CX1 + 0.05, CY1 + 0.05, F + 0.95), PAINT_T, CREAM)
# Service bell, score sheet stack, shoe disinfectant spray bottle, rates placard (facing +y toward customers!)
cm.rod((6.25, 2.08, F + 0.95), (6.25, 2.08, F + 1.005), 0.05, STEEL, (218, 180, 84), sides=7)
cm.box((6.58, 1.92, F + 0.95), (6.92, 2.18, F + 0.985), PAINT_T, WARM_WHITE, skip='z')
cm.rod((7.96, 1.88, F + 0.95), (7.96, 1.88, F + 1.12), 0.042, PAINT_T, (52, 134, 152), sides=6)
cm.rod((7.96, 1.88, F + 1.12), (7.96, 1.88, F + 1.16), 0.018, PAINT_T, CREAM, sides=5)
cm.box((8.16, 2.06, F + 0.95), (8.64, 2.09, F + 1.24), PAINT_T, WALNUT_DARK, skip='z')
sign_n(cm, 8.18, 8.62, 2.095, F + 0.97, F + 1.22, ATLAS_T, uv_rect(260, 196, 508, 316), light=1.15)

cm.solid((CX0 - 0.05, CY0 - 0.04, F), (CX1 + 0.05, CY1 + 0.05, F + 0.95))
ctr.occupies((CX0 - 0.05, CY0 - 0.04, F), (CX1 + 0.05, CY1 + 0.05, F + 1.25))

# WALL OF RENTAL SHOES right behind the counter (x = 5.65..9.45, y = 0.04..0.38, z = 0.50..2.22)
SX0, SX1, SZ0, SZ1 = 5.65, 9.45, F + 0.50, F + 2.18
cm.box((SX0, 0.02, SZ0), (SX1, 0.08, SZ1), PAINT_T, WALNUT_DARK, skip='y')  # dark backing
n_cols, n_rows = 8, 5
cw = (SX1 - SX0) / n_cols
ch = (SZ1 - SZ0) / n_rows
# Vertical & horizontal wooden cubby dividers
for c in range(n_cols + 1):
    dx = SX0 + c * cw
    cm.box((dx - 0.018, 0.06, SZ0), (dx + 0.018, 0.36, SZ1), PANEL_T, (182, 134, 86), skip='y')
for r in range(n_rows + 1):
    dz = SZ0 + r * ch
    cm.box((SX0, 0.06, dz - 0.016), (SX1, 0.36, dz + 0.016), PANEL_T, (194, 148, 98), skip='y')
# Pairs of two-tone retro rental bowling shoes inside almost every cubby (leave 4 gaps so it feels active/used!)
shoe_palettes = [
    ((176, 46, 42), CREAM),
    ((42, 74, 148), WARM_WHITE),
    ((166, 114, 58), (112, 54, 42)),
    ((48, 112, 92), CREAM),
]
for r in range(n_rows):
    for c in range(n_cols):
        if (r, c) in ((1, 2), (2, 5), (3, 1), (0, 6)):
            continue   # rented out!
        bx = SX0 + (c + 0.5) * cw
        bz = SZ0 + r * ch + 0.018
        c1, c2 = shoe_palettes[(r + c) % len(shoe_palettes)]
        for side_dx in (-0.075, 0.075):
            # Single clean two-tone shoe block per foot (cuts shoe tris in half!)
            cm.box((bx + side_dx - 0.048, 0.14, bz), (bx + side_dx + 0.048, 0.33, bz + 0.078), PAINT_T, c1, skip='z')
            cm.box((bx + side_dx - 0.044, 0.31, bz + 0.008), (bx + side_dx + 0.044, 0.35, bz + 0.062), PAINT_T, c2, skip='z')
cm.solid((SX0, 0.02, SZ0), (SX1, 0.36, SZ1))
# Header sign: RENTAL SHOES $1.50 (facing +y toward customers & front entrance!)
cm.box((SX0 + 0.18, 0.04, SZ1 + 0.06), (SX1 - 0.18, 0.09, SZ1 + 0.56), PAINT_T, NAVY, skip='y')
sign_n(cm, SX0 + 0.20, SX1 - 0.20, 0.095, SZ1 + 0.08, SZ1 + 0.54, ATLAS_T, uv_rect(4, 100, 508, 188), light=1.18)

# Snack hatch framing, half-raised roll shutter, stainless serving ledge & condiment bottles
cm.box((HATCH_X0 - 0.14, -0.06, HATCH_Z0 - 0.06), (HATCH_X1 + 0.14, 0.22, HATCH_Z0 + 0.02), STEEL, (194, 198, 202), solid=True)
cm.box((HATCH_X0 - 0.12, -0.06, HATCH_Z0), (HATCH_X0, 0.08, HATCH_Z1), PANEL_T, WALNUT_DARK)
cm.box((HATCH_X1, -0.06, HATCH_Z0), (HATCH_X1 + 0.12, 0.08, HATCH_Z1), PANEL_T, WALNUT_DARK)
# Half-raised ribbed aluminium roll shutter across the top of the hatch!
cm.box((HATCH_X0, -0.02, HATCH_Z1 - 0.24), (HATCH_X1, 0.03, HATCH_Z1), STEEL, (162, 166, 172))
for sz in np.linspace(HATCH_Z1 - 0.22, HATCH_Z1 - 0.03, 4):
    cm.box((HATCH_X0, 0.028, sz), (HATCH_X1, 0.042, sz + 0.015), STEEL, (116, 120, 126), skip='y')
# Lower wood apron below the snack hatch
cm.box((HATCH_X0 - 0.10, 0.02, F), (HATCH_X1 + 0.10, 0.07, HATCH_Z0 - 0.06), PANEL_T, WALNUT, skip='y')
# Mustard & ketchup squeeze bottles + napkin dispenser on the hatch sill
for bx, col in ((2.62, (198, 38, 32)), (2.75, (226, 186, 38)), (4.70, (198, 38, 32))):
    cm.rod((bx, 0.12, HATCH_Z0 + 0.02), (bx, 0.12, HATCH_Z0 + 0.17), 0.032, PAINT_T, col, sides=6)
    cm.rod((bx, 0.12, HATCH_Z0 + 0.17), (bx, 0.12, HATCH_Z0 + 0.22), 0.012, PAINT_T, col, sides=4)
cm.box((4.25, 0.06, HATCH_Z0 + 0.02), (4.42, 0.18, HATCH_Z0 + 0.15), STEEL, CHROME, skip='z')
# SNACK BAR header sign above the hatch (facing +y toward customers & front entrance!)
cm.box((HATCH_X0 + 0.05, 0.04, HATCH_Z1 + 0.08), (HATCH_X1 - 0.05, 0.09, HATCH_Z1 + 0.56), PAINT_T, RUST, skip='y')
sign_n(cm, HATCH_X0 + 0.07, HATCH_X1 - 0.07, 0.095, HATCH_Z1 + 0.10, HATCH_Z1 + 0.54, ATLAS_T, uv_rect(4, 4, 508, 92), light=1.18)

# 3 retro orange vinyl bar stools right at the snack hatch (facing south toward the hatch!)
for sx in (2.90, 3.70, 4.50):
    sy = 0.62
    cm.rod((sx, sy, F), (sx, sy, F + 0.66), 0.028, STEEL, CHROME, sides=6)
    cm.rod((sx, sy, F), (sx, sy, F + 0.03), 0.21, STEEL, (64, 68, 74), sides=8)
    cm.rod((sx, sy, F + 0.24), (sx, sy, F + 0.26), 0.18, STEEL, CHROME, sides=8)
    cm.rod((sx, sy, F + 0.66), (sx, sy, F + 0.74), 0.175, PAINT_T, ORANGE_SEAT, sides=8)
    cm.solid((sx - 0.20, sy - 0.20, F), (sx + 0.20, sy + 0.20, F + 0.75))

ctr.mesh.make()

# Vintage POS till 2422 on the rental counter (keys at +y in model space -> facing 90 puts keys toward -y SOUTH clerk!)
till_set = sets.Set(p, 'rental till', (7.40, 1.98, F + 0.95), 90, 14)
till_set.game(2422, 0, 0, 0)

# ---------------------------------------------------------------------------------------------------- broken high-score board + house balls + trophies + lounge
props = sets.Set(p, 'alley fixtures', (0, 0, 0), 270, 15)
pm = props.mesh

# 1. BROKEN HIGH-SCORE BOARD on the west wall facing straight at the entrance (x = -7.12, y = 2.05..5.65, z = 1.08..2.66)
pm.box((X_W + 0.01, 2.05, F + 1.02), (X_W + 0.09, 5.65, F + 2.62), PAINT_T, WALNUT_DARK, skip='x')
pm.face([(X_W + 0.10, 2.12, F + 1.09), (X_W + 0.10, 5.58, F + 1.09),
         (X_W + 0.10, 5.58, F + 2.55), (X_W + 0.10, 2.12, F + 2.55)],
        (1, 0, 0), HISCORE_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# Physical crooked fallen wooden slat hanging off row 5 (the tactile "broken" gag!)
ang = math.radians(-4.2)
ca, sa = math.cos(ang), math.sin(ang)
sy0, sz0 = 3.85, F + 1.48
slat_pts = []
for u, w in ((-1.35, -0.055), (1.35, -0.055), (1.35, 0.055), (-1.35, 0.055)):
    slat_pts.append((X_W + 0.13, sy0 + u * ca - w * sa, sz0 + u * sa + w * ca))
pm.face(slat_pts, (1, 0, 0), PANEL_T, (104, 72, 46))
# Tiny silver screw rivet on the intact left end of the hanging slat
pm.rod((X_W + 0.125, sy0 - 1.24 * ca, sz0 - 1.24 * sa), (X_W + 0.145, sy0 - 1.24 * ca, sz0 - 1.24 * sa), 0.018, STEEL, CHROME, sides=6)
# Canopy strip light bar above high-score board (left half glowing, right half burnt out dark!)
pm.box((X_W + 0.04, 2.10, F + 2.62), (X_W + 0.24, 5.60, F + 2.70), PAINT_T, (52, 54, 58), skip='x')
pm.box((X_W + 0.10, 2.20, F + 2.59), (X_W + 0.22, 3.85, F + 2.62), PAINT_T, (255, 240, 198), light=1.55)
pm.box((X_W + 0.10, 3.90, F + 2.59), (X_W + 0.22, 5.50, F + 2.62), PAINT_T, (58, 56, 52))

# 2. HOUSE BALL RACK along the west wall beside the approach (x = -7.10..-6.68, y = -1.25..1.15)
pm.box((X_W + 0.02, -1.25, F), (X_W + 0.42, 1.15, F + 0.08), PAINT_T, WALNUT_DARK)
for ry in (-1.20, 1.10):
    pm.box((X_W + 0.04, ry - 0.03, F + 0.08), (X_W + 0.40, ry + 0.03, F + 1.12), PAINT_T, WALNUT_DARK)
for rz in (F + 0.46, F + 0.90):
    for rx_off in (0.14, 0.30):
        pm.rod((X_W + rx_off, -1.20, rz), (X_W + rx_off, 1.10, rz), 0.022, STEEL, CHROME, sides=6)
    for bi in range(8):
        by = -1.00 + bi * 0.28
        ball_sphere(pm, X_W + 0.22, by, rz + 0.10, r=0.105, col=BALL_COLS[(bi + int(rz * 3)) % len(BALL_COLS)])
pm.solid((X_W, -1.25, F), (X_W + 0.44, 1.15, F + 1.15))

# 3. WOODEN TROPHY CABINET on the east wall (x = 9.42..9.85, y = 3.10..4.85)
pm.box((X_E - 0.42, 3.10, F), (X_E, 4.85, F + 0.88), PANEL_T, WALNUT)
pm.box((X_E - 0.36, 3.14, F + 0.88), (X_E, 4.81, F + 2.02), PAINT_T, WALNUT_DARK)
for tz in (F + 1.24, F + 1.62):
    pm.box((X_E - 0.38, 3.16, tz), (X_E - 0.02, 4.79, tz + 0.035), PANEL_T, (164, 118, 76))
    for ti, ty in enumerate((3.40, 3.74, 4.10, 4.46)):
        th = 0.20 + (ti % 2) * 0.07
        pm.rod((X_E - 0.20, ty, tz + 0.035), (X_E - 0.20, ty, tz + 0.08), 0.055, PAINT_T, WALNUT_DARK, sides=6)
        pm.rod((X_E - 0.20, ty, tz + 0.08), (X_E - 0.20, ty, tz + 0.08 + th), 0.028, STEEL, (224, 184, 68), sides=7, end_radius=0.052)
pm.solid((X_E - 0.44, 3.10, F), (X_E, 4.85, F + 2.04))

# 4. Small retro round lounge table & 2 orange chairs in the NW concourse (x = -4.20, y = 6.00)
TX, TY = -4.20, 6.00
pm.box((TX - 0.26, TY - 0.26, F), (TX + 0.26, TY + 0.26, F + 0.04), STEEL, (58, 62, 68))
pm.rod((TX, TY, F + 0.04), (TX, TY, F + 0.72), 0.042, STEEL, CHROME, sides=8)
pm.rod((TX, TY, F + 0.72), (TX, TY, F + 0.76), 0.44, PAINT_T, CREAM, sides=12)
pm.rod((TX, TY, F + 0.70), (TX, TY, F + 0.72), 0.45, PAINT_T, WALNUT, sides=12)
pm.rod((TX + 0.14, TY - 0.10, F + 0.76), (TX + 0.14, TY - 0.10, F + 0.79), 0.052, PAINT_T, (148, 72, 44), sides=8)
pm.solid((TX - 0.46, TY - 0.46, F), (TX + 0.46, TY + 0.46, F + 0.78))
props.occupies((TX - 0.90, TY - 0.90, F), (TX + 0.90, TY + 0.90, F + 0.85))
# Two matching orange bowler chairs facing each other across the table along X!
for cx_s, sgn in ((TX - 0.70, 1), (TX + 0.70, -1)):
    for lx in (-0.18, 0.18):
        for ly in (-0.18, 0.18):
            pm.rod((cx_s + lx, TY + ly, F), (cx_s + lx, TY + ly, F + 0.41), 0.015, STEEL, CHROME, sides=4)
    pm.box((cx_s - 0.20, TY - 0.20, F + 0.42), (cx_s + 0.20, TY + 0.20, F + 0.48), PAINT_T, ORANGE_SEAT)
    bx_s = cx_s - sgn * 0.19
    pm.box((bx_s - 0.035, TY - 0.21, F + 0.48), (bx_s + 0.035, TY + 0.21, F + 0.82), PAINT_T, ORANGE_SEAT)
    pm.solid((cx_s - 0.24, TY - 0.24, F), (cx_s + 0.24, TY + 0.24, F + 0.84))

# 5. Notice board & August 1992 calendar on north-west wall (left of entrance doors, facing SOUTH -y!)
pm.box((-0.65, Y_N - 0.05, F + 1.32), (0.28, Y_N, F + 2.02), PAINT_T, WALNUT_DARK, skip='y')
sign_s(pm, -0.63, 0.26, Y_N - 0.055, F + 1.34, F + 2.00, ATLAS_T, uv_rect(4, 324, 252, 508), light=1.12)
pm.box((0.68, Y_N - 0.05, F + 1.36), (1.42, Y_N, F + 1.98), PAINT_T, WALNUT_DARK, skip='y')
sign_s(pm, 0.70, 1.40, Y_N - 0.055, F + 1.38, F + 1.96, ATLAS_T, uv_rect(260, 324, 508, 508), light=1.12)

# Retro waste bin next to snack hatch end (clear of stools & walkways!)
pm.box((1.92, 0.90, F), (2.30, 1.28, F + 0.78), PAINT_T, RUST, skip='z', solid=True)
pm.box((1.90, 0.88, F + 0.78), (2.32, 1.30, F + 0.84), PAINT_T, CREAM, skip='z')
pm.box((2.00, 0.98, F + 0.84), (2.22, 1.20, F + 0.855), PAINT_T, (38, 34, 32), skip='z')

# Framed lane-rates / rules sign on the east lane wall (left side of inside_2.png!)
pm.box((X_M - 0.05, -2.50, F + 1.38), (X_M, -1.25, F + 2.12), PAINT_T, WALNUT_DARK, skip='x')
pm.face([(X_M - 0.055, -1.28, F + 1.41), (X_M - 0.055, -2.47, F + 1.41),
         (X_M - 0.055, -2.47, F + 2.09), (X_M - 0.055, -1.28, F + 2.09)],
        (-1, 0, 0), ATLAS_T, uv=uv_rect(260, 196, 508, 316), light=1.08)

# 6. Entrance ribbed doormat
pm.face([(ENT_C - 1.15, 6.80, F + 0.005), (ENT_C + 1.15, 6.80, F + 0.005),
         (ENT_C + 1.15, 7.88, F + 0.005), (ENT_C - 1.15, 7.88, F + 0.005)],
        (0, 0, 1), MAT_T, fit=True)

# 7. Hanging felt LEAGUE BANNERS suspended from the low wood ceiling (both sides read left-to-right!)
banner_specs = [
    (-4.85, -4.60, 0),   # moved clear of the bubble lamp at -3.00 so "1978" reads cleanly!
    (-0.75, -6.20, 1),
    (-4.85, -9.60, 2),   # moved clear of the bubble lamp at -8.20 so text reads cleanly!
    (5.70, 3.85, 3),     # tucked neatly back over the concourse so inside_1.png stays clean & grand!
]
for bx, by, bi in banner_specs:
    bz0, bz1 = H - 0.62, H - 0.16
    # Thin hanging wires
    for dx in (-0.92, 0.92):
        pm.rod((bx + dx, by, bz1), (bx + dx, by, H), 0.008, STEEL, CHROME, sides=4)
    pm.rod((bx - 1.05, by, bz1 + 0.015), (bx + 1.05, by, bz1 + 0.015), 0.014, STEEL, CHROME, sides=4)
    uv_b = uv_rect(4, bi * 64 + 4, 508, (bi + 1) * 64 - 4, 512.0, 256.0)
    # Thin solid backing board + crisp forward-reading faces on BOTH +y (north) AND -y (south)!
    pm.box((bx - 1.00, by - 0.012, bz0), (bx + 1.00, by + 0.012, bz1), PAINT_T, (52, 42, 34))
    sign_n(pm, bx - 1.00, bx + 1.00, by + 0.016, bz0, bz1, BANNER_T, uv_b, light=1.10)
    sign_s(pm, bx - 1.00, bx + 1.00, by - 0.016, bz0, bz1, BANNER_T, uv_b, light=1.10)

# 8. Retro mid-century BUBBLE LAMPS hanging from the low wood ceiling (opal cream & warm amber globes!)
bubble_spots = [
    (-4.85, 2.20, 0.20, (255, 236, 198)),
    (-0.75, 2.20, 0.20, (255, 236, 198)),
    (-4.85, -3.00, 0.17, (255, 240, 208)),
    (-0.75, -3.00, 0.17, (255, 240, 208)),
    (-4.85, -8.20, 0.17, (255, 240, 208)),
    (-0.75, -8.20, 0.17, (255, 240, 208)),
    (-4.20, 6.00, 0.20, (255, 224, 174)),
    (3.70, 2.40, 0.19, (255, 232, 188)),
    (7.30, 2.80, 0.20, (255, 232, 188)),
    (5.70, 5.90, 0.22, (255, 236, 198)),
]
for lx, ly, rad, col in bubble_spots:
    cz = H - 0.44
    # Canopy plate + brass stem + warm globe (2 tapered frustums = crisp bubble silhouette, fewer tris!)
    pm.rod((lx, ly, H - 0.04), (lx, ly, H), 0.072, STEEL, (194, 162, 88), sides=6)
    pm.rod((lx, ly, cz + rad * 0.72), (lx, ly, H - 0.04), 0.012, STEEL, (194, 162, 88), sides=4)
    pm.rod((lx, ly, cz - rad), (lx, ly, cz), rad * 0.56, PAINT_T, col, sides=7, end_radius=rad)
    pm.rod((lx, ly, cz), (lx, ly, cz + rad), rad, PAINT_T, col, sides=7, end_radius=rad * 0.56)

props.mesh.make()

# Framed state/desert photo on the north-west wall using kit/pictures.py
sets.picture(p, (-3.60, Y_N, F), 270, image=pictures.photo(local(-55.0, 25.0, 14.0), local(0.0, 0.0, 2.0)),
             width=1.40, height=0.88, z=1.92, mount=0.04, frame=WALNUT_DARK)

# ---------------------------------------------------------------------------------------------------- game props (jukebox + 2 arcade cabinets)
# Vintage jukebox (1732 cj_juke_box) resting solidly on the floor F against the north-west wall!
jb_set = sets.Set(p, 'jukebox', (-1.85, Y_N - 0.34, F), 270, 20)
jb = jb_set.game(1732, 0, 0, 0)
jb_set.solid_game(jb, 0, 0)
jb_set.mesh.make()

# Classic 1992 arcade cabinets (2778 & 2779) tucked cleanly along the east wall
for ai, (num, ay) in enumerate(((2778, 5.55), (2779, 6.50))):
    aset = sets.Set(p, 'arcade %d' % (ai + 1), (X_E - 0.55, ay, F), 180, 21 + ai)
    cab = aset.game(num, 0, 0, 0)
    aset.solid_game(cab, 0, 0)
    aset.mesh.make()

# Vintage music from the jukebox (Fort Carson currently uses K-Rose, K-DST, Master Sounds 98.3 -> Bounce FM is free!)
music.add(p, 'jukebox', (-1.85, Y_N - 0.56, F + 1.05), 'Bounce FM', hours=(11, 23), volume=0.45, reach=14)

# ---------------------------------------------------------------------------------------------------- people (clerk + 2 crowd regulars + shoppers)
CLERK = (7.30, 0.92)
PAY = (7.30, 3.05)
# Sidewalk exits tucked around the NW and NE corners of the building so customers are out of sight & every leg < 20 m!
NODES = [
    (ENT_C, 9.60),       # 1: just outside front doors on sidewalk
    (ENT_C, 6.30),       # 2: inside lobby past doormat
    (5.70, 4.10),        # 3: center concourse
    (7.30, 3.05),        # 4: front of rental counter (Pay)
    (3.70, 2.10),        # 5: front of snack hatch
    (2.10, 4.30),        # 6: passage into lane hall
    (-0.75, 4.30),       # 7: behind lane pair B seating
    (-4.85, 4.30),       # 8: behind lane pair A seating
    (-5.70, 5.10),       # 9: viewing broken high-score board
    (7.50, 5.40),        # 10: by arcade cabinets
]
LINKS = '1-2,2-3,3-4,3-5,3-6,6-7,7-8,8-9,3-10'
EXITS = [(-10.50, 9.60), (19.00, 9.60)]
# GTA headings: 0 = +y (north), 90 = -x (west), 180 = -y (south), 270 = +x (east)
SPOTS = [(4, 180), (5, 180), (9, 90), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X_W, Y_S, -0.4), *local(X_E, Y_N, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BowlingCarson]
Box=%s
Rotation=%.4f
Sky=0
Windows=1

[Shop.BowlingCarson]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=160, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(1.5, 2.0), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

CROWD = [
    # Regular sitting in an orange bowler chair at lane pair A facing SOUTH (180) toward the pins!
    (128, (-4.57, 2.74 - 0.50), 180, 'PED, SEAT_idle'),
    # Regular standing behind lane pair B eyeing the 7-10 split on lane 3 (facing SOUTH 180)
    (198, (-0.75, 0.85), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.BowlingCarson]\nRadius=45\nCenter=%s\n' % node(1.5, 2.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(ENT_C, 10.60, 0.4)
# Door opening aligned with corugwall1 outer facade plane (8.006), plus flanking fixed storefront sidelights!
p.opening((DOOR_L_HINGE + 0.03, Y_N, F), (DOOR_R_HINGE - 0.03, 8.01, DOOR_TOP - 0.03), axis=1)
p.opening((ENT_X0 + 0.04, Y_N, F + 0.16), (DOOR_L_HINGE - 0.05, 8.01, DOOR_TOP - 0.04), axis=1)
p.opening((DOOR_R_HINGE + 0.05, Y_N, F + 0.16), (ENT_X1 - 0.04, 8.01, DOOR_TOP - 0.04), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'entrance inside': (ENT_C, 6.20),
    'rental counter': PAY,
    'behind counter': CLERK,
    'snack hatch': (3.70, 1.55),
    'lane pair A': (-4.85, 0.70),
    'lane pair B': (-0.75, 0.70),
    'high score board': (-5.60, 3.85),
    'jukebox': (-1.85, 6.60),
    'arcade': (8.40, 5.90),
    'lounge table': (-4.20, 4.95),
    'trophy case': (8.60, 4.00),
}.items()}

EYES = [local(*q) for q in (
    (ENT_C, 6.20, 1.68), (5.70, 4.10, 1.68), (7.30, 3.05, 1.68), (3.70, 2.10, 1.68),
    (2.10, 4.30, 1.68), (-0.75, 4.30, 1.68), (-4.85, 4.30, 1.68), (-4.85, 0.65, 1.68),
    (-0.75, 0.65, 1.68), (-5.50, 4.80, 1.68), (-1.85, 6.10, 1.68), (8.20, 5.60, 1.68),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((ENT_C, 21.5, 2.2), (ENT_C, 8.0, 2.0), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((1.35, -2.8, 30.0), (1.35, -2.75, 0.0), (1280, 800), 54, cut=B.position[2] + 3.05)
    above.save(os.path.join(folder, 'above.png'))
    # View 1: from just inside the entrance lobby looking across the rental counter, snack hatch & west toward the lanes
    inside_1 = look((7.10, 7.20, 1.68), (1.20, 0.20, 1.32), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # View 2: from the seating pit behind lanes 1-4 looking south down the polished maple lanes to the sunset mural & pins
    inside_2 = look((-2.80, 5.10, 1.72), (-2.80, -11.5, 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra inspection views: counter/shoes/hatch close-up & broken high-score board
    counter_v = look((5.70, 5.50, 1.65), (6.00, 0.40, 1.25), (1280, 800), 74)
    counter_v.save(os.path.join(folder, 'counter.png'))
    hiscore_v = look((-1.80, 4.40, 1.68), (-7.10, 3.85, 1.85), (1280, 800), 68)
    hiscore_v.save(os.path.join(folder, 'hiscore.png'))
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
