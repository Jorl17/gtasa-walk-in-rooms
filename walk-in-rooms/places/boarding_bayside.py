"""Bayside Bunkhouse: a cheap 1992 sailors' boarding house in preshoos01_sfn03 (Bayside).

Entered down the fenced concrete north walkway off the east street through the real north porch door
(replacing the SFHSS1 burglary teleport). Inside: a narrow painted-board entry hall with a numbered key
rack, mail pigeonholes, sign-in ledger and house rules; a common kitchen & mess room with an oilcloth
table and six mismatched chairs; a 1.6 m narrow center hall with noticeboard, sea chart and room plaques;
a wash & drying room with overhead washing lines and scrub sinks; and three bunk rooms (Port, Starboard,
Stern) with double wooden bunks, iron-bound sea chests, a potbelly stove, and bare hanging bulbs.

Every wall is vertical tongue-and-groove boards painted in two sea colours up to the ceiling. No white
plaster, no grey tile ceiling, no cone shade lamps, no checked floor, no long till counter.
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

p = Place('BoardingBayside', 'preshoos01_sfn03', (-2633, 2342), 101860, shared=True)
B = p.building


def local(*q):
    return np.atleast_2d(p.world(q))[0]


# Frame of preshoos01_sfn03 (aligned with world axes, origin at -2633.09, 2342.05, 13.83):
# Ground land2_sfn09a under footprint is -6.369 .. -6.360; north concrete step top is -6.164.
F = -6.15                  # 21 cm above ground, 1.4 cm above north door step
H = -2.52                  # main block ceiling (3.63 m tall, clears west windows to -2.612)
HP = -2.80                 # north porch ceiling (3.35 m tall, under porch roof underside -2.766)

# Outer wall faces (measured from preshoos01_sfn03):
OX0, OX1 = -5.555, 5.445
OY0 = -4.992               # south wall of main block (south wing stays closed)
OY1_W, OY1_E = 6.109, 5.781
STEP_X = 2.445
POX1, POY1 = -1.555, 8.609

# Inner wall faces (~0.20 m thick walls; Y1_W matches preshoos01_sfn03's main collision box at 5.779):
X0, X1 = -5.35, 5.25
Y0 = -4.80
Y1_W, Y1_E = 5.76, 5.58
PX1, PY1 = -1.75, 8.41

# Interior partition coordinates (chosen strictly in solid piers between real windows!):
# West wall windows: [3.46..4.50], [-0.50..1.65], [-3.90..-1.75]
# East wall windows: [2.64..4.74], [-0.14..0.88], [-3.99..-1.90]
# North wall windows: [0.20..1.21] (at y=6.109), [3.51..4.42] (at y=5.781)
HX0, HX1 = -0.10, 1.50     # narrow center hall: 1.60 m wide!
PY_N = 2.15                # partition between kitchen/Port and wash/Starboard
PY_S = -1.20               # partition separating Stern crew bunk room

# Front door in north porch north wall (sl_presdoor01 raw: x=[-4.023, -2.523], z=[-6.367, -3.641])
DOOR_RAW = (-4.023, -2.523, -6.367, -3.641)
DOOR_C = -3.273
DOOR = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 m clear opening

# All 9 real ground-floor windows (measured from sl_preswin04 / sl_preswin06 UV projections):
# (axis, plane_outer, plane_inner, b0, b1, z0, z1, facing_in, double_sash)
WINDOWS = [
    (0, POX1, PX1, 6.95, 7.99, -4.81, -3.08, -1, False),    # porch east
    (1, OY1_W, Y1_W, 0.20, 1.21, -4.72, -2.90, -1, False),  # north hall
    (1, OY1_E, Y1_E, 3.51, 4.42, -4.72, -2.91, -1, False),  # north Port room
    (0, OX1, X1, 2.64, 4.74, -4.73, -2.91, -1, True),       # east Port room (double)
    (0, OX1, X1, -0.14, 0.88, -4.73, -2.91, -1, False),     # east Starboard room
    (0, OX1, X1, -3.99, -1.90, -4.73, -2.91, -1, True),     # east Stern room (double)
    (0, OX0, X0, 3.46, 4.50, -4.58, -2.61, 1, False),       # west kitchen
    (0, OX0, X0, -0.50, 1.65, -4.58, -2.61, 1, True),       # west wash room (double)
    (0, OX0, X0, -3.90, -1.75, -4.58, -2.61, 1, True),      # west Stern room (double)
]

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def plank_tex(name, base_rgb, horiz=False, count=8, seed=1, wear=0.0, seam_drop=42):
    rng = np.random.RandomState(seed)
    sz = 256
    arr = np.zeros((sz, sz, 3), dtype=float)
    step = sz // count
    for i in range(count):
        a0 = i * step
        a1 = sz if i == count - 1 else (i + 1) * step
        shade = rng.uniform(-11, 11)
        hue = np.array([rng.uniform(-4, 4), rng.uniform(-3, 3), rng.uniform(-3, 3)])
        col = np.clip(np.array(base_rgb, float) + shade + hue, 0, 255)
        if horiz:
            arr[a0:a1, :, :] = col
            for g in range(a0, a1):
                arr[g, :, :] += rng.normal(0, 2.2)
            j = rng.randint(24, sz - 24)
            arr[a0:a1, j:j + 2, :] -= 28
            arr[a0:a0 + 2, :, :] -= seam_drop
        else:
            arr[:, a0:a1, :] = col
            for g in range(a0, a1):
                arr[:, g, :] += rng.normal(0, 2.2)
            arr[:, a0:a0 + 2, :] -= seam_drop
    arr += rng.normal(0, 4.0, (sz, sz, 1))
    if wear > 0:
        yy = np.linspace(0, 1, sz)[:, None, None]
        arr -= (yy ** 3) * wear * 28
    if seed == 1:
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for _ in range(5):
            kx, ky = rng.randint(10, 240), rng.randint(10, 240)
            d.ellipse((kx - 5, ky - 2, kx + 5, ky + 2), fill=(68, 52, 38))
        return p.texture(name, img, plain=True)
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# Bare worn floorboards (aged pine/fir, muted grey-brown patina)
FLOOR_T = plank_tex('bh_planks', (118, 96, 74), horiz=False, count=8, seed=1, seam_drop=46)
# Two sea-colour painted vertical tongue-and-groove wall boards UP TO THE CEILING
BOARD_LOW = plank_tex('bh_board_low', (54, 92, 104), horiz=False, count=8, seed=2, wear=0.8, seam_drop=28)
BOARD_HI = plank_tex('bh_board_hi', (162, 184, 180), horiz=False, count=8, seed=3, wear=0.25, seam_drop=22)
# Salt-white painted timber ceiling boards (NOT gun_ceiling1128!)
CEIL_T = plank_tex('bh_ceiling', (214, 212, 200), horiz=True, count=8, seed=4, seam_drop=22)
# Weathered dark oak/pine wood for furniture, bunks, frames, beams, sea chests
WOOD_T = plank_tex('bh_wood', (114, 82, 54), horiz=True, count=4, seed=5, seam_drop=18)

# Versatile subtle-noise painted/metal texture (tinted via vertex colour -> 1 draw call!)
paint_arr = np.random.RandomState(6).normal(232, 4, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('bh_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Faded blue-and-cream oilcloth for the common kitchen table (NOT on floor!)
oil = Image.new('RGB', (128, 128), (226, 222, 206))
do = ImageDraw.Draw(oil)
for y in range(0, 128, 32):
    do.rectangle((0, y, 127, y + 12), fill=(116, 152, 168))
for x in range(0, 128, 32):
    do.rectangle((x, 0, x + 12, 127), fill=(116, 152, 168))
for y in range(0, 128, 32):
    for x in range(0, 128, 32):
        do.rectangle((x, y, x + 12, y + 12), fill=(72, 108, 128))
        do.ellipse((x + 19, y + 19, x + 25, y + 25), fill=(182, 88, 72))
oil_arr = np.asarray(oil, float) + np.random.RandomState(7).normal(0, 4, (128, 128, 1))
OILCLOTH_T = p.texture('bh_oilcloth', Image.fromarray(np.clip(oil_arr, 0, 255).astype(np.uint8)), plain=True)

# Striped mattress ticking / sailor jersey fabric
cloth = Image.new('RGB', (128, 128), (218, 214, 204))
dc = ImageDraw.Draw(cloth)
for x in range(0, 128, 16):
    dc.rectangle((x, 0, x + 5, 127), fill=(74, 104, 126))
    dc.line((x + 10, 0, x + 10, 127), fill=(134, 154, 168))
cloth_arr = np.asarray(cloth, float) + np.random.RandomState(8).normal(0, 4, (128, 128, 1))
CLOTH_T = p.texture('bh_cloth', Image.fromarray(np.clip(cloth_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed coir doormat (clean ribbed lines, NOT dirt)
mat = Image.new('RGB', (64, 64), (118, 92, 62))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(68, 52, 36))
MAT_T = p.texture('bh_mat', mat, plain=True)

# Signs & boards
CREAM = (238, 232, 214)
NAVY = (30, 52, 64)
TEAL = (48, 86, 98)
RUST = (138, 58, 42)
INK = (34, 34, 32)
BRASS = (196, 162, 82)
IRON = (58, 60, 64)
DARK_WOOD = (78, 56, 38)
TRIM_COL = (40, 66, 76)
FRAME_COL = (204, 202, 192)
STEEL = (176, 180, 184)

# Exterior weathered sign above north door
es = Image.new('RGB', (512, 128), NAVY)
des = ImageDraw.Draw(es)
des.rectangle((6, 6, 505, 121), outline=(188, 178, 148), width=4)
des.text((256, 48), 'BAYSIDE BUNKHOUSE', font=font(38, 'georgiab'), fill=CREAM, anchor='mm')
des.text((256, 94), 'ROOMS $12 NIGHT  -  $60 WEEK', font=font(20, 'arialbd'), fill=(226, 202, 134), anchor='mm')
p.texture('bh_ext_sign', es)

# House rules & rates board in entry hall (one small dry joke)
rb = Image.new('RGB', (512, 512), (40, 48, 46))
drb = ImageDraw.Draw(rb)
drb.rectangle((10, 10, 501, 501), outline=(132, 98, 64), width=10)
drb.text((256, 48), 'HOUSE RULES', font=font(36, 'georgiab'), fill=(236, 212, 138), anchor='mm')
drb.line((44, 78, 468, 78), fill=(214, 206, 176), width=3)
rules = [
    'Bunk:  $12 / night',
    'Week:  $60 in advance',
    'Pay Friday by 6 PM',
    '',
    'Hot water: 6 - 8 AM',
    'No smoking in bunks',
    'Boots off at the mat',
    'Wash your own mug',
    'Quiet after 10 PM',
    '',
    'No pet parrots or monkeys.',
    "We remember the summer of '89.",
]
for i, line in enumerate(rules):
    col = (232, 198, 126) if i >= 10 else (232, 230, 218)
    drb.text((48, 112 + i * 28), line, font=font(22, 'arialbd'), fill=col, anchor='lm')
drb.text((256, 470), 'KEY DEPOSIT $2', font=font(22, 'arialbd'), fill=(192, 208, 204), anchor='mm')
RULES_T = p.texture('bh_rules', rb)

# Galley chalkboard in common kitchen
gm = Image.new('RGB', (512, 256), (36, 44, 42))
dgm = ImageDraw.Draw(gm)
dgm.rectangle((8, 8, 503, 247), outline=(126, 92, 60), width=8)
dgm.text((256, 38), 'GALLEY NOTICE', font=font(28, 'georgiab'), fill=(236, 212, 136), anchor='mm')
dgm.line((32, 60, 480, 60), fill=(196, 208, 202), width=2)
for i, txt in enumerate([
    'Supper: Bean Chowder  6 PM',
    'Coffee pot on 5 AM - 9 PM',
    'Label your tin in fridge',
    'Salt & pepper stay on table',
    'Last man locks back bolt',
]):
    dgm.text((40, 88 + i * 31), txt, font=font(21, 'arialbd'), fill=(232, 232, 222), anchor='lm')
GALLEY_T = p.texture('bh_galley', gm)

# Atlas of room plaques (2x2 grid in one texture -> 1 draw call!)
pq = Image.new('RGB', (512, 256), NAVY)
dpq = ImageDraw.Draw(pq)
for idx, (label, sub) in enumerate([('PORT', 'BUNKS 1-4'), ('STARBOARD', 'BUNKS 5-8'), ('STERN', 'BUNKS 9-14'), ('WASH', 'LAUNDRY')]):
    cx, cy = (idx % 2) * 256, (idx // 2) * 128
    dpq.rectangle((cx + 8, cy + 8, cx + 247, cy + 119), outline=BRASS, width=4)
    dpq.text((cx + 128, cy + 50), label, font=font(32, 'georgiab'), fill=CREAM, anchor='mm')
    dpq.text((cx + 128, cy + 92), sub, font=font(18, 'arialbd'), fill=(224, 202, 132), anchor='mm')
PLAQUE_T = p.texture('bh_plaques', pq)

# Hiring/tide noticeboard in narrow hall
nb = Image.new('RGB', (512, 256), (174, 138, 96))
dnb = ImageDraw.Draw(nb)
dnb.rectangle((0, 0, 511, 255), outline=DARK_WOOD, width=10)
notes = [
    ((24, 24, 210, 118), (240, 234, 214), 'TIDE TABLE', ['High: 06:42', 'Low:  12:55', 'Fog AM']),
    ((244, 20, 480, 126), (232, 238, 226), 'DECK CREW', ['Trawler', 'Pier 3', 'Ask Mac']),
    ((40, 138, 274, 234), (244, 228, 198), 'FERRY SHIFT', ['Mon-Fri', '5:30 AM', 'Call hall']),
    ((302, 144, 480, 232), (222, 230, 236), 'LOST', ['Wool cap', 'Blue', 'Bunk 6']),
]
for box, col, head, lines in notes:
    dnb.rectangle(box, fill=col, outline=(120, 110, 92), width=2)
    tx, ty = (box[0] + box[2]) / 2, box[1] + 18
    dnb.text((tx, ty), head, font=font(18, 'arialbd'), fill=NAVY, anchor='mm')
    for li, ln in enumerate(lines):
        dnb.text((tx, ty + 23 + li * 20), ln, font=font(16, 'arial'), fill=INK, anchor='mm')
NOTICE_T = p.texture('bh_notice', nb)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_two_tone(axis, at, a0, a1, facing, top=H, holes=()):
    """Painted vertical tongue-and-groove boards in two sea colours UP TO THE CEILING."""
    dado = F + 1.28
    bands = ((F, dado, BOARD_LOW, 1.35, (238, 240, 240)), (dado, top, BOARD_HI, 1.35, (242, 244, 242)))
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
    # Dado rail, dark skirting board, and painted ceiling batten
    for z0, z1, col, thick in (
        (dado - 0.025, dado + 0.035, DARK_WOOD, 0.028),
        (F, F + 0.11, TRIM_COL, 0.022),
        (top - 0.07, top, TRIM_COL, 0.022),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low_p, high_p = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low_p, high_p, WOOD_T, col)


def solid_wall(axis, at, a0, a1, out, top=H, holes=(), thick=0.10):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(top, top)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low_p, high_p = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low_p, high_p)
            z = max(z, g1)


def partition(axis, at, a0, a1, top=H, thick=0.10, holes=()):
    """Double-sided painted board interior partition wall with solid collision and doorway reveals."""
    half = thick / 2
    wall_two_tone(axis, at - half, a0, a1, -1, top=top, holes=holes)
    wall_two_tone(axis, at + half, a0, a1, 1, top=top, holes=holes)
    solid_wall(axis, at - half, a0, a1, 1, top=top, holes=holes, thick=thick)
    # Timber jambs & lintels around interior doorway holes
    for u0, u1, z0, z1 in holes:
        for side_u in (u0, u1 - 0.03):
            low_p = (at - half - 0.015, side_u, z0) if axis == 0 else (side_u, at - half - 0.015, z0)
            high_p = (at + half + 0.015, side_u + 0.03, z1) if axis == 0 else (side_u + 0.03, at + half + 0.015, z1)
            m.box(low_p, high_p, WOOD_T, DARK_WOOD)
        low_p = (at - half - 0.015, u0, z1 - 0.04) if axis == 0 else (u0, at - half - 0.015, z1 - 0.04)
        high_p = (at + half + 0.015, u1, z1) if axis == 0 else (u1, at + half + 0.015, z1)
        m.box(low_p, high_p, WOOD_T, DARK_WOOD)


# Floors (bare worn wooden planks everywhere!)
flat(X0, Y0, X1, Y1_E, F, True, FLOOR_T, 1.35)
flat(X0, Y1_E, STEP_X - 0.18, Y1_W, F, True, FLOOR_T, 1.35)
flat(X0, Y1_W, PX1, PY1, F, True, FLOOR_T, 1.35)
# Threshold plank right through north door opening to outer face so zero slit shows
flat(DOOR_RAW[0] + 0.01, PY1, DOOR_RAW[1] - 0.01, POY1 - 0.005, F, True, FLOOR_T, 1.0)
# Threshold plank through the thick porch-to-kitchen masonry doorway
flat(-3.95, Y1_W, -2.60, 6.12, F, True, FLOOR_T, 1.0)
m.solid((X0 - 0.16, Y0 - 0.16, F - 0.14), (X1 + 0.16, Y1_W - 0.02, F))
m.solid((X0 - 0.16, Y1_W - 0.04, F - 0.14), (PX1 + 0.16, PY1 + 0.16, F))

# Ceilings (salt-white painted timber boards + dark exposed joists!)
flat(X0, Y0, X1, Y1_E, H, False, CEIL_T, 1.45, light=1.18)
flat(X0, Y1_E, STEP_X - 0.18, Y1_W, H, False, CEIL_T, 1.45, light=1.18)
flat(X0, Y1_W, PX1, PY1, HP, False, CEIL_T, 1.45, light=1.15)
for by in (-3.2, -1.2, 0.5, 2.15, 4.0):
    m.box((X0, by - 0.07, H - 0.14), (X1, by + 0.07, H), WOOD_T, DARK_WOOD)
for by in (6.7, 7.6):
    m.box((X0, by - 0.06, HP - 0.12), (PX1, by + 0.06, HP), WOOD_T, DARK_WOOD)

# Helper to collect holes on each outer wall
def holes_on(axis, plane):
    out = []
    for w_ax, w_out, w_in, b0, b1, z0, z1, f_in, dbl in WINDOWS:
        if w_ax == axis and abs(w_out - plane) < 0.05:
            out.append((b0, b1, z0, z1))
    return out


# Outer walls
wall_two_tone(0, X0, Y0, Y1_W, 1, top=H, holes=holes_on(0, OX0))
wall_two_tone(0, X0, Y1_W, PY1, 1, top=HP)
wall_two_tone(0, X1, Y0, Y1_E, -1, top=H, holes=holes_on(0, OX1))
wall_two_tone(1, Y0, X0, X1, 1, top=H)
# North main wall (west & east stepped segments, leaving porch opening x=-5.35..-1.75)
wall_two_tone(1, Y1_W, PX1, STEP_X - 0.18, -1, top=H, holes=holes_on(1, OY1_W))
wall_two_tone(0, STEP_X - 0.18, Y1_E, Y1_W, -1, top=H)
wall_two_tone(1, Y1_E, STEP_X - 0.18, X1, -1, top=H, holes=holes_on(1, OY1_E))
# North porch outer walls
wall_two_tone(0, PX1, Y1_W, PY1, -1, top=HP, holes=holes_on(0, POX1))
wall_two_tone(1, PY1, X0, PX1, -1, top=HP, holes=[(DOOR[0], DOOR[1], F, DOOR[2])])
# North porch ceiling drop bulkhead & solid east-corner closure (y=5.76..6.11) to eliminate one-sided seam
m.box((X0 + 0.01, Y1_W - 0.10, HP - 0.01), (PX1 + 0.04, Y1_W + 0.04, H), BOARD_HI, (238, 242, 240))
m.box((PX1 - 0.05, Y1_W - 0.05, F), (PX1 + 0.04, 6.11, HP), BOARD_HI, (238, 242, 240))

# Outer wall collision (strictly inside outer wall faces so zero points stick out!)
solid_wall(0, X0, Y0, Y1_W, -1, top=H, holes=holes_on(0, OX0), thick=0.16)
solid_wall(0, X0, Y1_W, PY1, -1, top=HP, thick=0.16)
solid_wall(0, X1, Y0, Y1_E, 1, top=H, holes=holes_on(0, OX1), thick=0.16)
solid_wall(1, Y0, X0, X1, -1, top=H, thick=0.16)
solid_wall(1, Y1_W, PX1, STEP_X - 0.18, 1, top=H, holes=holes_on(1, OY1_W), thick=0.16)
solid_wall(0, STEP_X - 0.18, Y1_E, Y1_W, 1, top=H, thick=0.16)
solid_wall(1, Y1_E, STEP_X - 0.18, X1, 1, top=H, holes=holes_on(1, OY1_E), thick=0.16)
solid_wall(0, PX1, Y1_W, PY1, 1, top=HP, holes=holes_on(0, POX1), thick=0.16)
solid_wall(1, PY1, X0, PX1, 1, top=HP, holes=[(DOOR[0], DOOR[1], F, DOOR[2])], thick=0.16)

# Interior partitions (creating the narrow entry hall, kitchen, 1.6 m center hall, wash room, 3 bunk rooms!)
# Porch-to-kitchen framed arch/opening: x = -3.95..-2.60 (1.35 m wide)
partition(1, Y1_W - 0.05, X0, PX1, top=HP, holes=[(-3.95, -2.60, F, F + 2.25)])
# Center hall WEST wall (x = HX0 = -0.10): doors to Kitchen (y=3.35..4.60) & Wash Room (y=0.05..1.25)
partition(0, HX0, PY_S, Y1_W, top=H, holes=[(3.35, 4.60, F, F + 2.15), (0.05, 1.25, F, F + 2.15)])
# Center hall EAST wall (x = HX1 = 1.50): doors to Port Bunk A (y=2.30..3.50) & Starboard Bunk B (y=-0.20..1.00)
partition(0, HX1, PY_S, Y1_W, top=H, holes=[(2.30, 3.50, F, F + 2.15), (-0.20, 1.00, F, F + 2.15)])
# Kitchen / Wash Room divider (y = PY_N = 2.15, west of hall): wide door x=-4.05..-2.75 (1.30 m)
partition(1, PY_N, X0, HX0, top=H, holes=[(-4.05, -2.75, F, F + 2.15)])
# Port / Starboard divider (y = PY_N = 2.15, east of hall): solid wall
partition(1, PY_N, HX1, X1, top=H)
# Stern crew bunk room divider (y = PY_S = -1.20): door straight off the south end of the narrow hall!
partition(1, PY_S, X0, X1, top=H, holes=[(0.10, 1.30, F, F + 2.15)])

m.make()

# ---------------------------------------------------------------------------------------------------- windows & front door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

for w_ax, w_out, w_in, b0, b1, z0, z1, f_in, dbl in WINDOWS:
    pane_at = (w_out + w_in) / 2

    def fbox(u0, u1, h0, h1, deep=0.04, col=FRAME_COL):
        lo, hi = [0, 0, h0], [0, 0, h1]
        lo[w_ax], hi[w_ax] = pane_at - deep, pane_at + deep
        lo[1 - w_ax], hi[1 - w_ax] = u0, u1
        frames.mesh.box(lo, hi, PAINT, col)

    fbox(b0, b1, z0, z0 + 0.045)
    fbox(b0, b1, z1 - 0.045, z1)
    fbox(b0, b1, (z0 + z1) / 2 - 0.025, (z0 + z1) / 2 + 0.025)   # sash meeting rail
    fbox(b0, b0 + 0.045, z0, z1)
    fbox(b1 - 0.045, b1, z0, z1)
    if dbl:
        bm = (b0 + b1) / 2
        fbox(bm - 0.035, bm + 0.035, z0, z1)
    pt = lambda u, z: (pane_at, u, z) if w_ax == 0 else (u, pane_at, z)
    norm = (f_in, 0, 0) if w_ax == 0 else (0, f_in, 0)
    glass.mesh.face([pt(b0, z0), pt(b1, z0), pt(b1, z1), pt(b0, z1)], norm, 'a51_glass', (214, 224, 230),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[w_ax], hi[w_ax] = pane_at - 0.02, pane_at + 0.02
    lo[1 - w_ax], hi[1 - w_ax] = b0, b1
    glass.mesh.solid(lo, hi)
    # Deep painted wood interior windowsill
    lo, hi = [0, 0, z0 - 0.045], [0, 0, z0 + 0.006]
    lo[w_ax], hi[w_ax] = sorted((w_in, w_in + 0.08 * f_in))
    lo[1 - w_ax], hi[1 - w_ax] = b0 - 0.05, b1 + 0.05
    frames.mesh.box(lo, hi, WOOD_T, (186, 178, 162))

# Jamb & transom header panels framing our 0.89 x 2.07 door inside raw sl_presdoor01 opening
frames.mesh.box((DOOR_RAW[0] + 0.008, PY1 + 0.015, DOOR_RAW[2] + 0.01), (DOOR[0], POY1 - 0.025, DOOR_RAW[3] - 0.008), WOOD_T, TRIM_COL, solid=True)
frames.mesh.box((DOOR[1], PY1 + 0.015, DOOR_RAW[2] + 0.01), (DOOR_RAW[1] - 0.008, POY1 - 0.025, DOOR_RAW[3] - 0.008), WOOD_T, TRIM_COL, solid=True)
frames.mesh.box((DOOR[0], PY1 + 0.015, DOOR[2]), (DOOR[1], POY1 - 0.025, DOOR_RAW[3] - 0.008), WOOD_T, TRIM_COL, solid=True)
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging front door (weathered peeling paint, real size 0.95 x 2.10 m)
front_door = p.door('worn', (DOOR_C - 0.475, 8.51, F), 0)

# Exterior wooden sign above the north front door (faces +y / north down the alley)
_sw, _sh, _sd = 1.56, 0.39, 0.03
_sv = np.array([
    [-_sw / 2, _sd, 2.18], [_sw / 2, _sd, 2.18], [_sw / 2, _sd, 2.18 + _sh], [-_sw / 2, _sd, 2.18 + _sh],
    [-_sw / 2, -0.005, 2.18], [_sw / 2, -0.005, 2.18], [_sw / 2, -0.005, 2.18 + _sh], [-_sw / 2, -0.005, 2.18 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bh_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(WOOD_T, (*NAVY, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_C, POY1 + 0.005, F))

# Remove burglary house teleport at the north door so CJ walks straight inside
p.remove_door('SFHSS1', -2636.13, 2351.92)

# ---------------------------------------------------------------------------------------------------- cut preshoos01_sfn03
parts = []
vis_holes = [((DOOR_RAW[0], PY1 - 0.02, F - 0.02), (DOOR_RAW[1], POY1 + 0.03, DOOR_RAW[3]))]
col_holes = [((DOOR_RAW[0], PY1 - 0.02, F - 0.05), (DOOR_RAW[1], POY1 + 0.16, DOOR_RAW[3] + 0.02))]
for w_ax, w_out, w_in, b0, b1, z0, z1, f_in, dbl in WINDOWS:
    vlo, vhi = [0, 0, z0], [0, 0, z1]
    clo, chi = [0, 0, z0], [0, 0, z1]
    vlo[w_ax], vhi[w_ax] = sorted((w_in - 0.02 * f_in, w_out - 0.03 * f_in))
    clo[w_ax], chi[w_ax] = sorted((w_in - 0.02 * f_in, w_out - 0.16 * f_in))
    vlo[1 - w_ax], vhi[1 - w_ax] = b0, b1
    clo[1 - w_ax], chi[1 - w_ax] = b0, b1
    vis_holes.append((tuple(vlo), tuple(vhi)))
    col_holes.append((tuple(clo), tuple(chi)))

ROOMS = [
    ((X0 - 0.02, Y0 - 0.02, F - 0.05), (X1 + 0.02, Y1_E + 0.02, H + 0.02)),
    ((X0 - 0.02, Y1_E - 0.02, F - 0.05), (STEP_X - 0.16, Y1_W + 0.02, H + 0.02)),
    ((X0 - 0.02, Y1_W - 0.02, F - 0.05), (PX1 + 0.02, PY1 + 0.02, HP + 0.02)),
]

for q in B.parts:
    for lo, hi in ROOMS:
        q = cut.part(q, lo, hi, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Clean stucco reveals matching preshoos01_sfn03 exterior
parts.append(cut.frame((DOOR_RAW[0], PY1, DOOR_RAW[2]), (DOOR_RAW[1], POY1, DOOR_RAW[3]), 1, 'sl_preswallbot01', uv=0.25))
for w_ax, w_out, w_in, b0, b1, z0, z1, f_in, dbl in WINDOWS:
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[w_ax], hi[w_ax] = sorted((w_in, w_out))
    lo[1 - w_ax], hi[1 - w_ax] = b0, b1
    parts.append(cut.frame(tuple(lo), tuple(hi), w_ax, 'sl_preswallbot01', uv=0.25))

solid = B.collision
for lo, hi in ROOMS:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- furniture builders
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bunk_bed(cx, cy, facing=0, seed=0):
    """Sturdy timber double bunk bed (2.00 m along x, 0.94 m along y, 1.88 m tall).
    Bottom mattress top at z=0.45 m; upper mattress top at z=1.38 m. Ladder at +x end."""
    s = sets.Set(p, 'bunk %d' % seed, (cx, cy, F), facing, seed)
    bm = s.mesh
    L, W, TOP = 1.98, 0.92, 1.88
    lx, ly = L / 2, W / 2
    # Four heavy corner posts
    for px in (-lx, lx - 0.07):
        for py in (-ly, ly - 0.07):
            bm.box((px, py, 0.0), (px + 0.07, py + 0.07, TOP), WOOD_T, (158, 124, 90))
    # Two bed rails/frames + plywood deck + mattresses + blankets + pillows
    colors = [(44, 68, 92), (82, 92, 66), (112, 54, 52), (146, 118, 72)]
    b1_col = colors[seed % len(colors)]
    b2_col = colors[(seed + 2) % len(colors)]
    for zi, (bz, bcol) in enumerate(((0.34, b1_col), (1.27, b2_col))):
        bm.box((-lx + 0.02, -ly + 0.02, bz), (lx - 0.02, ly - 0.02, bz + 0.08), WOOD_T, (132, 102, 72))
        # Mattress (striped ticking)
        bm.box((-lx + 0.06, -ly + 0.06, bz + 0.08), (lx - 0.06, ly - 0.06, bz + 0.21), CLOTH_T, (238, 236, 228), fit=True)
        # Rumpled wool blanket over lower 62% of bunk
        bm.box((-lx + 0.06, -ly + 0.055, bz + 0.09), (0.32, ly - 0.055, bz + 0.235), PAINT, bcol)
        # Folded sheet cuff
        bm.box((0.28, -ly + 0.058, bz + 0.14), (0.38, ly - 0.058, bz + 0.242), PAINT, (226, 224, 212))
        # Pillow at +x head end
        bm.box((0.50, -0.31, bz + 0.21), (0.86, 0.31, bz + 0.31), PAINT, (230, 226, 214))
    # Head/foot slats
    for px in (-lx, lx - 0.03):
        for sz in (0.68, 1.62):
            bm.box((px, -ly + 0.07, sz), (px + 0.03, ly - 0.07, sz + 0.08), WOOD_T, (148, 114, 80))
    # Upper safety guard rail on the front (-y) side
    bm.box((-lx + 0.07, -ly, 1.66), (0.48, -ly + 0.035, 1.73), WOOD_T, (152, 118, 84))
    for rx in (-0.72, -0.32, 0.08):
        bm.box((rx, -ly, 1.35), (rx + 0.035, -ly + 0.035, 1.66), WOOD_T, (144, 110, 78))
    # Wooden ladder on front (-y) near -x end
    for lx_r in (-0.86, -0.52):
        bm.box((lx_r, -ly - 0.05, 0.02), (lx_r + 0.04, -ly - 0.01, 1.56), WOOD_T, (140, 108, 76))
    for rz in (0.30, 0.62, 0.94, 1.26):
        bm.box((-0.84, -ly - 0.045, rz), (-0.50, -ly - 0.015, rz + 0.035), WOOD_T, (164, 128, 92))
    bm.solid((-lx, -ly, 0.0), (lx, ly, TOP))
    s.occupies((-lx, -ly, 0.0), (lx, ly, TOP))
    bm.make()


def sea_chest(cx, cy, facing=0, seed=0):
    """Weathered iron-bound wooden sailor's sea chest (0.86 x 0.44 x 0.46 m)."""
    s = sets.Set(p, 'chest %d' % seed, (cx, cy, F), facing, seed)
    cm = s.mesh
    cols = [(98, 74, 52), (62, 82, 86), (88, 68, 48)]
    cc = cols[seed % len(cols)]
    cm.box((-0.43, -0.22, 0.0), (0.43, 0.22, 0.36), WOOD_T, cc)
    cm.box((-0.44, -0.23, 0.36), (0.44, 0.23, 0.45), WOOD_T, tuple(min(255, v + 12) for v in cc))
    # Iron corner straps & center brass lock hasp
    for sx in (-0.435, 0.395):
        cm.box((sx, -0.235, 0.0), (sx + 0.04, 0.235, 0.455), PAINT, IRON)
    cm.box((-0.04, -0.245, 0.29), (0.04, -0.225, 0.41), PAINT, BRASS)
    cm.solid((-0.44, -0.23, 0.0), (0.44, 0.23, 0.46))
    s.occupies((-0.44, -0.23, 0.0), (0.44, 0.23, 0.48))
    cm.make()


def locker(cx, cy, facing=0, width=0.90, seed=0):
    """Simple cheap painted timber sailors' wardrobe/locker (height 1.88 m)."""
    s = sets.Set(p, 'locker %d' % seed, (cx, cy, F), facing, seed)
    lm = s.mesh
    hw = width / 2
    col = (72, 102, 108) if seed % 2 == 0 else (118, 98, 76)
    lm.box((-hw, -0.46, 0.0), (hw, -0.01, 1.88), WOOD_T, col)
    # Recessed doors & handles facing -y
    doors = 2 if width >= 0.7 else 1
    dw = (width - 0.08) / doors
    for i in range(doors):
        x0 = -hw + 0.04 + i * dw
        lm.box((x0 + 0.02, -0.475, 0.08), (x0 + dw - 0.02, -0.455, 1.80), WOOD_T, tuple(min(255, v + 14) for v in col))
        hx = x0 + dw - 0.09 if i == 0 else x0 + 0.09
        lm.box((hx - 0.015, -0.495, 0.90), (hx + 0.015, -0.475, 1.06), PAINT, BRASS)
    lm.solid((-hw, -0.47, 0.0), (hw, 0.0, 1.88))
    s.occupies((-hw, -0.47, 0.0), (hw, 0.0, 1.88))
    lm.make()


def washing_line(a, b, z=F + 2.34, items=('sheet', 'shirt', 'towel', 'jeans', 'shirt'), seed=0):
    """Slightly sagging overhead rope line with draped laundry items and tiny wooden pegs."""
    rng = np.random.RandomState(seed)
    s = sets.Set(p, 'wash line %d' % seed, (0, 0, 0), 270, seed)
    wm = s.mesh
    pa, pb = np.array([a[0], a[1], z], float), np.array([b[0], b[1], z], float)
    segs = 8
    pts = []
    for i in range(segs + 1):
        t = i / segs
        sag = 0.14 * 4 * t * (1 - t)
        pts.append(pa + (pb - pa) * t - (0, 0, sag))
    for i in range(segs):
        wm.rod(tuple(pts[i]), tuple(pts[i + 1]), 0.008, PAINT, (186, 174, 146), sides=5)
    along = (pb - pa)[:2]
    ln = np.linalg.norm(along)
    u = along / max(ln, 1e-6)
    n = np.array([-u[1], u[0], 0.0])
    palette = {
        'sheet': (0.68, 0.72, PAINT, (234, 230, 220)),
        'shirt': (0.46, 0.56, PAINT, (186, 204, 214)),
        'towel': (0.42, 0.52, PAINT, (214, 186, 128)),
        'jeans': (0.38, 0.62, PAINT, (64, 88, 118)),
        'jersey': (0.46, 0.54, PAINT, (148, 72, 66)),
    }
    ts = np.linspace(0.14, 0.86, len(items))
    for idx, (kind, t) in enumerate(zip(items, ts)):
        w, h, tex, col = palette[kind]
        sag = 0.14 * 4 * t * (1 - t)
        mid = pa + (pb - pa) * t - (0, 0, sag)
        # tiny drape sway
        sway = n * rng.uniform(-0.04, 0.04)
        p0 = mid - np.array([*u, 0]) * (w / 2)
        p1 = mid + np.array([*u, 0]) * (w / 2)
        p2 = p1 - (0, 0, h) + sway
        p3 = p0 - (0, 0, h) + sway
        wm.face([tuple(p0), tuple(p1), tuple(p2), tuple(p3)], tuple(n), tex, col, fit=True)
        wm.face([tuple(p1), tuple(p0), tuple(p3), tuple(p2)], tuple(-n), tex, col, fit=True)
        # Wooden pegs
        for pt in (p0 + np.array([*u, 0]) * 0.06, p1 - np.array([*u, 0]) * 0.06):
            wm.box((pt[0] - 0.012, pt[1] - 0.012, pt[2] - 0.02), (pt[0] + 0.012, pt[1] + 0.012, pt[2] + 0.03), WOOD_T, (196, 162, 116))
    wm.make()


def hang_board(x, y, z, facing, texture, width, height, name, frame_col=DARK_WOOD):
    s = sets.Set(p, 'board ' + name, (x, y, F), facing, 0)
    hw, hh = width / 2, height / 2
    zc = z - F
    s.mesh.box((-hw - 0.03, -0.025, zc - hh - 0.03), (hw + 0.03, 0.0, zc + hh + 0.03), WOOD_T, frame_col)
    s.mesh.face([(-hw, -0.028, zc - hh), (hw, -0.028, zc - hh), (hw, -0.028, zc + hh), (-hw, -0.028, zc + hh)],
                (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


def plaque(x, y, z, facing, idx, name):
    """One quadrant of bh_plaques atlas: 0=PORT, 1=STARBOARD, 2=STERN, 3=WASH."""
    s = sets.Set(p, 'plaque ' + name, (x, y, F), facing, idx)
    u0, u1 = (idx % 2) * 0.5, (idx % 2) * 0.5 + 0.5
    v0, v1 = (idx // 2) * 0.5, (idx // 2) * 0.5 + 0.5
    zc = z - F
    s.mesh.face([(-0.24, -0.015, zc - 0.11), (0.24, -0.015, zc - 0.11), (0.24, -0.015, zc + 0.11), (-0.24, -0.015, zc + 0.11)],
                (0, -1, 0), PLAQUE_T, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.0)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- 1. ENTRY HALL (North Porch)
entry2 = sets.Set(p, 'key rack and desk', (0, 0, 0), 270, 11)
km = entry2.mesh
# Pigeonhole mail cubbies & key rack against west wall (x = X0 .. X0 + 0.30, y = 6.30..7.95)
km.box((X0, 6.30, F), (X0 + 0.32, 7.95, F + 0.90), WOOD_T, (112, 86, 62))           # lower sign-in counter/cabinet
km.box((X0, 6.28, F + 0.90), (X0 + 0.38, 7.97, F + 0.94), WOOD_T, (148, 114, 78))   # sign-in ledge
# Open ledger book & brass desk bell & ink bottle
km.box((X0 + 0.10, 7.05, F + 0.94), (X0 + 0.33, 7.45, F + 0.975), PAINT, (238, 232, 212))
km.box((X0 + 0.11, 7.24, F + 0.975), (X0 + 0.32, 7.26, F + 0.985), PAINT, NAVY)
km.rod((X0 + 0.22, 6.65, F + 0.94), (X0 + 0.22, 6.65, F + 0.995), 0.045, PAINT, BRASS, sides=8)
# Pigeonholes box above counter (z = F + 1.18 .. F + 1.98, 4 cols x 3 rows = 12 room cubbies!)
km.box((X0, 6.35, F + 1.18), (X0 + 0.025, 7.90, F + 1.98), WOOD_T, (64, 48, 34))     # dark timber backplate
km.box((X0, 6.35, F + 1.18), (X0 + 0.20, 7.90, F + 1.21), WOOD_T, (124, 92, 62))    # bottom shelf
km.box((X0, 6.35, F + 1.95), (X0 + 0.20, 7.90, F + 1.99), WOOD_T, (124, 92, 62))    # top roof
for cy in np.linspace(6.35, 7.87, 5):
    km.box((X0, cy, F + 1.18), (X0 + 0.20, cy + 0.03, F + 1.98), WOOD_T, (118, 88, 58))
for cz in (F + 1.44, F + 1.70):
    km.box((X0, 6.35, cz), (X0 + 0.20, 7.90, cz + 0.025), WOOD_T, (118, 88, 58))
# Tiny white letters/envelopes sticking out of some pigeonholes!
for ly, lz, lcol in ((6.48, 1.21, (240, 236, 224)), (6.88, 1.465, (236, 228, 200)), (7.28, 1.725, (232, 236, 238)), (7.64, 1.21, (242, 232, 212))):
    km.box((X0 + 0.06, ly, F + lz), (X0 + 0.22, ly + 0.14, F + lz + 0.09), PAINT, lcol)
# Key rack panel beside the pigeonholes (y = 7.96..8.34) with 2 rows of brass hooks & hanging brass keys!
km.box((X0, 7.96, F + 1.22), (X0 + 0.035, 8.34, F + 1.94), WOOD_T, (72, 54, 40))
for r_z in (1.42, 1.68, 1.84):
    for hy in (8.04, 8.15, 8.26):
        km.box((X0 + 0.035, hy - 0.01, F + r_z), (X0 + 0.075, hy + 0.01, F + r_z + 0.02), PAINT, BRASS)
        if (int(r_z * 10) + int(hy * 10)) % 2 == 0:
            km.box((X0 + 0.055, hy - 0.012, F + r_z - 0.09), (X0 + 0.068, hy + 0.012, F + r_z), PAINT, (214, 182, 92))
# Slatted wooden boot bench on the EAST wall under the porch window (x = PX1-0.36..PX1, y = 6.95..8.00)
km.box((PX1 - 0.36, 6.95, F + 0.40), (PX1 - 0.02, 8.00, F + 0.44), WOOD_T, (138, 106, 74))
for by in (7.02, 7.90):
    km.box((PX1 - 0.33, by, F), (PX1 - 0.05, by + 0.05, F + 0.40), WOOD_T, (108, 82, 58))
# Coat pegs + hanging yellow oilskin coat on south-east porch wall
km.box((PX1 - 0.04, 6.18, F + 1.65), (PX1, 6.72, F + 1.73), WOOD_T, DARK_WOOD)
km.box((PX1 - 0.14, 6.32, F + 0.85), (PX1 - 0.04, 6.60, F + 1.64), PAINT, (196, 162, 62))   # yellow oilskin raincoat
# Galvanized boot/umbrella bucket beside front door
km.rod((DOOR_C + 0.72, PY1 - 0.24, F), (DOOR_C + 0.72, PY1 - 0.24, F + 0.34), 0.14, PAINT, (148, 154, 158), sides=10, end_radius=0.17)
# Ribbed coir doormat just inside front door
km.face([(DOOR_C - 0.50, PY1 - 0.82, F + 0.006), (DOOR_C + 0.50, PY1 - 0.82, F + 0.006),
         (DOOR_C + 0.50, PY1 - 0.08, F + 0.006), (DOOR_C - 0.50, PY1 - 0.08, F + 0.006)], (0, 0, 1), MAT_T, fit=True)
# Solid bounds for counter & boot bench
km.solid((X0, 6.28, F), (X0 + 0.38, 7.97, F + 0.94))
km.solid((PX1 - 0.36, 6.95, F), (PX1, 8.00, F + 0.44))
km.solid((DOOR_C + 0.55, PY1 - 0.42, F), (DOOR_C + 0.90, PY1 - 0.06, F + 0.36))
entry2.occupies((X0, 6.28, F), (X0 + 0.38, 7.97, F + 2.00))
km.make()

# House rules board facing south (-y) on the porch north wall next to door
hang_board(-4.65, PY1 - 0.01, F + 1.65, 270, RULES_T, 0.72, 0.96, 'rules')
# Red-and-white life buoy hung above porch doorway to kitchen (x=-3.27, y=5.91)
buoy = sets.Set(p, 'life ring', (0, 0, 0), 270, 12)
for i in range(12):
    a0, a1 = i * math.pi / 6, (i + 1) * math.pi / 6
    col = (196, 62, 52) if (i // 3) % 2 == 0 else (238, 234, 224)
    p0 = (-3.27 + 0.30 * math.cos(a0), Y1_W - 0.01, F + 2.72 + 0.30 * math.sin(a0))
    p1 = (-3.27 + 0.30 * math.cos(a1), Y1_W - 0.01, F + 2.72 + 0.30 * math.sin(a1))
    buoy.mesh.rod(p0, p1, 0.065, PAINT, col, sides=6)
buoy.mesh.make()

# ---------------------------------------------------------------------------------------------------- 2. COMMON KITCHEN & MESS ROOM
# Common oilcloth kitchen table centered at (-1.75, 4.65), clear of porch doorway (x=-3.95..-2.60) & hall door (y=3.35..4.60)!
TX, TY = -1.75, 4.65
kt = sets.Set(p, 'oilcloth table', (0, 0, 0), 270, 20)
tm = kt.mesh
tm.box((TX - 0.80, TY - 0.40, F + 0.70), (TX + 0.80, TY + 0.40, F + 0.75), OILCLOTH_T, (255, 255, 255), fit=True)
# Hanging oilcloth tablecloth skirt on all 4 sides
for sx0, sy0, sx1, sy1 in (
    (TX - 0.805, TY - 0.405, TX + 0.805, TY - 0.395),
    (TX - 0.805, TY + 0.395, TX + 0.805, TY + 0.405),
    (TX - 0.805, TY - 0.405, TX - 0.795, TY + 0.405),
    (TX + 0.795, TY - 0.405, TX + 0.805, TY + 0.405),
):
    tm.box((sx0, sy0, F + 0.60), (sx1, sy1, F + 0.72), OILCLOTH_T, (242, 240, 234))
for lx in (TX - 0.68, TX + 0.62):
    for ly in (TY - 0.30, TY + 0.24):
        tm.box((lx, ly, F), (lx + 0.06, ly + 0.06, F + 0.70), WOOD_T, DARK_WOOD)
# Enamel plates, coffee pot, salt & pepper on oilcloth
for px, py in ((TX - 0.44, TY + 0.18), (TX + 0.02, TY - 0.18), (TX + 0.44, TY + 0.18)):
    tm.rod((px, py, F + 0.75), (px, py, F + 0.768), 0.115, PAINT, (238, 236, 226), sides=8)
    tm.rod((px, py, F + 0.768), (px, py, F + 0.774), 0.084, PAINT, (124, 148, 162), sides=8)
# Enamel blue coffee pot & tin salt/pepper
tm.rod((TX - 0.14, TY + 0.02, F + 0.75), (TX - 0.14, TY + 0.02, F + 0.92), 0.072, PAINT, (58, 92, 118), sides=8, end_radius=0.052)
tm.rod((TX + 0.12, TY + 0.05, F + 0.75), (TX + 0.12, TY + 0.05, F + 0.83), 0.022, PAINT, (232, 228, 218), sides=6)
tm.rod((TX + 0.19, TY + 0.02, F + 0.75), (TX + 0.19, TY + 0.02, F + 0.83), 0.022, PAINT, (96, 94, 90), sides=6)
tm.solid((TX - 0.80, TY - 0.40, F), (TX + 0.80, TY + 0.40, F + 0.75))
kt.occupies((TX - 0.80, TY - 0.36, F), (TX + 0.80, TY + 0.36, F + 0.92))
kt.mesh.make()

# Three tin mugs on the oilcloth table
sets.cup(p, (TX - 0.32, TY + 0.20, F + 0.75), 0, (232, 228, 216), mug=True, seed=21)
sets.cup(p, (TX + 0.18, TY - 0.18, F + 0.75), 180, (74, 112, 128), mug=True, seed=22)
sets.cup(p, (TX + 0.34, TY + 0.16, F + 0.75), 90, (196, 92, 72), mug=True, seed=23)

# 4 wooden chairs (1720 rest_chair, front is -y; sets.Set uses facing=270 for -y, 90 for +y!)
# Placed slightly clear of table's occupied edge so zero set clash and zero knee/walkway overlap!
for cx in (TX - 0.42, TX + 0.42):
    prop(1720, cx, TY + 0.78, 270)   # north side looking south (-y)
    prop(1720, cx, TY - 0.78, 90)    # south side looking north (+y)

# Kitchen counter + sink + cooker along south partition (y = PY_N + 0.05 = 2.20, x = -2.55..-0.30)
kc = sets.Set(p, 'kitchen counter', (0, 0, 0), 270, 24)
kcm = kc.mesh
kcm.box((-2.55, PY_N + 0.05, F), (-0.98, PY_N + 0.68, F + 0.88), WOOD_T, (84, 116, 124))
kcm.box((-2.57, PY_N + 0.05, F + 0.88), (-0.96, PY_N + 0.71, F + 0.92), PAINT, (192, 190, 178))
# Sink bowl recessed look + dish drainer
kcm.box((-2.34, PY_N + 0.18, F + 0.92), (-1.78, PY_N + 0.58, F + 0.93), PAINT, (96, 102, 108))
kcm.rod((-2.06, PY_N + 0.38, F + 0.93), (-2.06, PY_N + 0.38, F + 0.935), 0.035, PAINT, (42, 44, 48), sides=8)
kcm.box((-1.58, PY_N + 0.22, F + 0.92), (-1.16, PY_N + 0.56, F + 0.95), PAINT, (214, 212, 204))
# Wall shelf above kitchen counter with jars, bread tin & portable radio!
kcm.box((-2.50, PY_N + 0.05, F + 1.56), (-0.38, PY_N + 0.36, F + 1.60), WOOD_T, (132, 100, 72))
for bx in (-2.28, -0.58):
    kcm.box((bx - 0.025, PY_N + 0.05, F + 1.44), (bx + 0.025, PY_N + 0.30, F + 1.56), PAINT, IRON)
for jx, jh, jcol in ((-2.30, 0.18, (226, 222, 204)), (-2.06, 0.16, (186, 86, 62)), (-1.82, 0.20, (112, 146, 152)), (-1.54, 0.14, (218, 192, 118))):
    kcm.rod((jx, PY_N + 0.19, F + 1.60), (jx, PY_N + 0.19, F + 1.60 + jh), 0.06, PAINT, jcol, sides=8)
# Compact 1992 portable wooden radio on the kitchen shelf
RADIO_AT = (-0.78, PY_N + 0.20, F + 1.60)
kcm.box((RADIO_AT[0] - 0.19, RADIO_AT[1] - 0.11, RADIO_AT[2]), (RADIO_AT[0] + 0.19, RADIO_AT[1] + 0.11, RADIO_AT[2] + 0.22), WOOD_T, (96, 68, 46))
kcm.box((RADIO_AT[0] - 0.16, RADIO_AT[1] + 0.11, RADIO_AT[2] + 0.04), (RADIO_AT[0] + 0.03, RADIO_AT[1] + 0.12, RADIO_AT[2] + 0.18), PAINT, (46, 48, 52))
kcm.box((RADIO_AT[0] + 0.05, RADIO_AT[1] + 0.11, RADIO_AT[2] + 0.11), (RADIO_AT[0] + 0.16, RADIO_AT[1] + 0.12, RADIO_AT[2] + 0.18), PAINT, (214, 194, 134))
kcm.solid((-2.57, PY_N + 0.05, F), (-0.96, PY_N + 0.71, F + 0.92))
kc.occupies((-2.57, PY_N + 0.05, F), (-0.96, PY_N + 0.71, F + 1.85))
kcm.make()
sets.tap(p, (-2.06, PY_N + 0.16, F + 0.92), 90, seed=25)
sets.cooker(p, (-0.63, PY_N + 0.06, F), 90, colour=(224, 222, 210), width=0.62, seed=26)
# Old fridge & provision crates on the NW corner wall
prop(2147, -4.78, 5.42, 270)
prop(1355, -4.78, PY_N + 0.34, 90, z=F + 0.20)
hang_board(-1.75, Y1_W - 0.01, F + 1.85, 270, GALLEY_T, 0.92, 0.62, 'galley')

# Proposed music (not in BRIEF.md table yet — Bayside already has WCTR and K-Rose, so K-DST fits cleanly!)
music.add(p, 'radio', (RADIO_AT[0], RADIO_AT[1] + 0.15, RADIO_AT[2] + 0.11), 'K-DST', hours=(8, 22), volume=0.38, reach=12)

# ---------------------------------------------------------------------------------------------------- 3. NARROW CENTER HALL
# Tide/hiring noticeboard + framed coastal map on narrow hall walls
hang_board(HX1 - 0.055, 4.75, F + 1.68, 180, NOTICE_T, 0.92, 0.62, 'notice')
sets.picture(p, (HX0 + 0.055, 2.30, F), 0, image=pictures.state_map((-2800, 1800), (-1400, 3000), (512, 384)),
             width=0.90, height=0.68, z=1.72, mount=0.03, frame=DARK_WOOD)
# Wooden coat pegs + hanging dark pea coat in the narrow hall
hprop = sets.Set(p, 'hall details', (0, 0, 0), 270, 30)
hpm = hprop.mesh
hpm.box((HX1 - 0.09, 1.32, F + 1.68), (HX1 - 0.05, 2.02, F + 1.76), WOOD_T, DARK_WOOD)
hpm.box((HX1 - 0.19, 1.44, F + 0.88), (HX1 - 0.09, 1.72, F + 1.66), PAINT, (38, 52, 68))  # navy wool pea coat
# Galvanized mop pail & wooden broom leaning at south-west corner of hall
hpm.rod((HX0 + 0.24, PY_S + 0.28, F), (HX0 + 0.24, PY_S + 0.28, F + 0.28), 0.13, PAINT, (148, 154, 158), sides=8, end_radius=0.16)
hpm.rod((HX0 + 0.14, PY_S + 0.16, F + 0.04), (HX0 + 0.26, PY_S + 0.16, F + 1.38), 0.016, WOOD_T, (186, 152, 108), sides=6)
hpm.solid((HX0 + 0.08, PY_S + 0.12, F), (HX0 + 0.40, PY_S + 0.44, F + 0.30))
hpm.make()

# Brass room plaques above doorways (facing INTO the narrow hall)!
plaque(HX1 - 0.055, 2.90, F + 2.38, 180, 0, 'port')
plaque(HX1 - 0.055, 0.40, F + 2.38, 180, 1, 'starboard')
plaque(0.70, PY_S + 0.055, F + 2.38, 90, 2, 'stern')
plaque(HX0 + 0.055, 0.65, F + 2.38, 0, 3, 'wash')

# ---------------------------------------------------------------------------------------------------- 4. BUNK ROOM A ("PORT")
# NE room: x = 1.55..5.25, y = 2.20..5.58/5.76. Clear of east double win (2.64..4.74) & north win (3.51..4.42)!
bunk_bed(2.04, 4.72, facing=0, seed=40)         # N-S against west partition, clear of door & wide center diagonal!
bunk_bed(4.18, 2.68, facing=90, seed=41)        # E-W along south partition, 1.64 m wide clear entry inside doorway!
sea_chest(4.78, 5.10, facing=270, seed=42)      # NE corner, low below window sill
sea_chest(4.96, 3.78, facing=180, seed=43)      # east wall, clear of Bunk 2 & chest 42, low below sill
locker(3.02, 5.58, facing=270, width=0.72, seed=44)   # solid north pier between Bunk 1 & Win N2

# ---------------------------------------------------------------------------------------------------- 5. WASH & DRYING ROOM (W)
# x = -5.35..-0.15, y = -1.15..2.10. Double west window at y = -0.50..1.65!
wr = sets.Set(p, 'washroom', (0, 0, 0), 270, 50)
wm = wr.mesh
wm.box((-3.80, PY_S + 0.05, F), (-1.90, PY_S + 0.68, F + 0.84), PAINT, (158, 166, 164))
wm.box((-3.82, PY_S + 0.05, F + 0.84), (-1.88, PY_S + 0.70, F + 0.90), PAINT, (196, 200, 198))
for sx0 in (-3.62, -2.74):
    wm.box((sx0, PY_S + 0.16, F + 0.90), (sx0 + 0.66, PY_S + 0.58, F + 0.912), PAINT, (94, 102, 108))
    wm.rod((sx0 + 0.33, PY_S + 0.37, F + 0.912), (sx0 + 0.33, PY_S + 0.37, F + 0.918), 0.035, PAINT, (42, 44, 48), sides=6)
wm.box((-3.28, PY_S + 0.19, F + 0.92), (-3.02, PY_S + 0.23, F + 1.26), WOOD_T, (186, 152, 108))
wm.box((-2.85, PY_S + 0.26, F + 0.90), (-2.75, PY_S + 0.34, F + 0.94), PAINT, (238, 224, 178))
# Two galvanized round washtubs with dark water/shadow discs inside
for tx_i in (-1.35, -0.78):
    wm.rod((tx_i, PY_S + 0.38, F), (tx_i, PY_S + 0.38, F + 0.36), 0.22, PAINT, (148, 156, 162), sides=10, end_radius=0.26)
    wm.rod((tx_i, PY_S + 0.38, F + 0.355), (tx_i, PY_S + 0.38, F + 0.363), 0.22, PAINT, (84, 102, 112), sides=10)
wm.solid((-3.82, PY_S + 0.05, F), (-1.88, PY_S + 0.70, F + 0.90))
wm.solid((-1.62, PY_S + 0.10, F), (-0.52, PY_S + 0.66, F + 0.38))
wm.make()
sets.tap(p, (-3.29, PY_S + 0.14, F + 0.90), 90, seed=51)
sets.tap(p, (-2.41, PY_S + 0.14, F + 0.90), 90, seed=52)
locker(-1.72, PY_N - 0.05, facing=270, width=1.10, seed=53)
prop(1355, -4.75, PY_N - 0.36, 270, z=F + 0.20)
washing_line((-4.95, 1.35), (-0.45, -0.35), z=F + 2.38, items=('sheet', 'shirt', 'jeans', 'towel', 'jersey'), seed=54)
washing_line((-4.85, -0.55), (-0.55, 1.45), z=F + 2.48, items=('towel', 'jersey', 'shirt', 'sheet'), seed=55)

# ---------------------------------------------------------------------------------------------------- 6. BUNK ROOM B ("STARBOARD")
# E room: x = 1.55..5.25, y = -1.15..2.10. East single window at y = -0.14..0.88!
bunk_bed(3.72, 1.62, facing=270, seed=60)       # E-W north partition, ladder faces -y
bunk_bed(3.72, -0.68, facing=90, seed=61)       # E-W south partition, ladder faces +y
sea_chest(2.15, 1.84, facing=270, seed=62)      # clear of doorway y=-0.20..1.00
sea_chest(2.15, -0.88, facing=90, seed=63)
ws = sets.Set(p, 'washstand', (0, 0, 0), 270, 64)
ws.mesh.box((X1 - 0.44, 0.02, F + 0.72), (X1 - 0.02, 0.72, F + 0.76), WOOD_T, (158, 128, 96))
for lx in (X1 - 0.41, X1 - 0.08):
    for ly in (0.06, 0.64):
        ws.mesh.box((lx, ly, F), (lx + 0.04, ly + 0.04, F + 0.72), WOOD_T, DARK_WOOD)
ws.mesh.rod((X1 - 0.23, 0.37, F + 0.76), (X1 - 0.23, 0.37, F + 0.85), 0.14, PAINT, (232, 230, 222), sides=8, end_radius=0.18)
ws.mesh.solid((X1 - 0.44, 0.02, F), (X1 - 0.02, 0.72, F + 0.76))
ws.mesh.make()

# ---------------------------------------------------------------------------------------------------- 7. BUNK ROOM C ("STERN")
# Full south end: x = -5.35..5.25, y = -4.80..-1.25. West win (-3.90..-1.75), East win (-3.99..-1.90).
bunk_bed(-3.35, -4.30, facing=90, seed=70)      # SW along south wall (ladder faces +y)
bunk_bed(3.15, -4.30, facing=90, seed=71)       # SE along south wall (ladder faces +y)
bunk_bed(-2.85, -1.72, facing=270, seed=72)     # NW along north partition (ladder faces -y)
sea_chest(-1.72, -4.52, facing=90, seed=73)
sea_chest(1.52, -4.52, facing=90, seed=74)
sea_chest(-1.26, -1.52, facing=270, seed=75)
locker(3.25, PY_S - 0.05, facing=270, width=1.10, seed=76)

# Cast-iron potbelly stove centered on the south wall between the bunks (zinc hearth + pipe to ceiling!)
stove = sets.Set(p, 'potbelly stove', (0, 0, 0), 270, 77)
sm = stove.mesh
sm.box((-0.65, Y0 + 0.02, F), (0.65, Y0 + 0.86, F + 0.025), PAINT, (124, 128, 130))   # zinc hearth plate
sm.rod((0.0, Y0 + 0.44, F + 0.025), (0.0, Y0 + 0.44, F + 0.14), 0.24, PAINT, IRON, sides=8)
sm.rod((0.0, Y0 + 0.44, F + 0.14), (0.0, Y0 + 0.44, F + 0.62), 0.28, PAINT, (48, 50, 54), sides=8, end_radius=0.22)
sm.rod((0.0, Y0 + 0.44, F + 0.62), (0.0, Y0 + 0.44, F + 0.96), 0.22, PAINT, IRON, sides=8, end_radius=0.24)
sm.box((-0.11, Y0 + 0.69, F + 0.28), (0.11, Y0 + 0.72, F + 0.48), PAINT, (40, 38, 36))
sm.box((-0.07, Y0 + 0.715, F + 0.34), (0.07, Y0 + 0.725, F + 0.39), PAINT, (218, 92, 32), light=1.5)
sm.rod((0.0, Y0 + 0.38, F + 0.96), (0.0, Y0 + 0.38, H), 0.075, PAINT, (42, 44, 48), sides=6)
sm.rod((0.46, Y0 + 0.46, F + 0.025), (0.46, Y0 + 0.46, F + 0.34), 0.12, PAINT, IRON, sides=8, end_radius=0.16)
sm.solid((-0.34, Y0 + 0.14, F), (0.34, Y0 + 0.74, F + 1.0))
sm.solid((0.28, Y0 + 0.28, F), (0.64, Y0 + 0.64, F + 0.36))
sm.make()

# Small writing/card table + 2 chairs by the sunny east double window of Bunk Room C
STX, STY = 3.55, -2.95
ct = sets.Set(p, 'stern table', (0, 0, 0), 270, 78)
ct.mesh.box((STX - 0.45, STY - 0.45, F + 0.70), (STX + 0.45, STY + 0.45, F + 0.745), WOOD_T, (158, 126, 92))
for lx in (STX - 0.40, STX + 0.35):
    for ly in (STY - 0.40, STY + 0.35):
        ct.mesh.box((lx, ly, F), (lx + 0.05, ly + 0.05, F + 0.70), WOOD_T, DARK_WOOD)
ct.mesh.box((STX - 0.10, STY - 0.06, F + 0.745), (STX + 0.02, STY + 0.08, F + 0.768), PAINT, (238, 232, 222))
ct.mesh.solid((STX - 0.45, STY - 0.45, F), (STX + 0.45, STY + 0.45, F + 0.75))
ct.mesh.make()
sets.cup(p, (STX + 0.20, STY + 0.18, F + 0.745), 90, (230, 226, 214), mug=True, seed=79)
prop(1720, STX - 0.72, STY, 0)      # west side facing east (+x)
prop(1720, STX + 0.72, STY, 180)    # east side facing west (-x)

# Overhead washing line across the west side of Bunk Room C
washing_line((-4.85, -3.70), (-1.45, -2.55), z=F + 2.40, items=('shirt', 'towel', 'jeans', 'jersey'), seed=80)

# Bare hanging bulbs throughout every room (NO cone shades!)
sets.ceiling_lamps(p, (-3.55, 7.20, F), 270, HP - F, rows=1, columns=1, style='bulb', seed=90)   # Entry hall
sets.ceiling_lamps(p, (-2.75, 4.10, F), 270, H - F, rows=1, columns=2, spacing=(2.6, 2.0), style='bulb', seed=91)  # Kitchen
sets.ceiling_lamps(p, (0.70, 2.30, F), 270, H - F, rows=2, columns=1, spacing=(2.0, 3.8), style='bulb', seed=92)   # Narrow hall
sets.ceiling_lamps(p, (3.45, 4.00, F), 270, H - F, rows=1, columns=1, style='bulb', seed=93)    # Port bunk room
sets.ceiling_lamps(p, (-2.75, 0.45, F), 270, H - F, rows=1, columns=1, style='bulb', seed=94)   # Wash room
sets.ceiling_lamps(p, (3.45, 0.45, F), 270, H - F, rows=1, columns=1, style='bulb', seed=95)    # Starboard bunk room
sets.ceiling_lamps(p, (0.00, -3.05, F), 270, H - F, rows=1, columns=2, spacing=(5.2, 2.0), style='bulb', seed=96)  # Stern bunk room

# ---------------------------------------------------------------------------------------------------- people (life.Home)
h = life.Home(p)
# Outdoor walk straight from the east street sidewalk down the fenced concrete north alley to the front door
h.point('street', 10.2, 9.85, -6.236)
h.point('alley_e', 3.0, 9.85, -6.275)
h.point('door_out', DOOR_C, 9.75, -6.313)
# Indoors
h.point('entry', DOOR_C, 7.20, F)
h.point('entry_s', DOOR_C, 5.05, F)
h.point('k_west', -3.35, 3.25, F)
h.point('k_south', -2.05, 3.25, F)
h.point('k_east', -0.55, 3.25, F)
h.point('k_east_n', -0.55, 3.95, F)
h.point('hall_n', 0.70, 3.95, F)
h.point('hall_p', 0.70, 2.90, F)
h.point('hall_m', 0.70, 0.65, F)
h.point('hall_s', 0.70, -2.55, F)
h.point('port_in', 2.15, 3.00, F)
h.point('port_mid', 2.95, 3.55, F)
h.point('port', 3.55, 4.25, F)
h.point('star', 2.85, 0.45, F)
h.point('wash', -2.75, 0.45, F)
h.point('wash_s', -2.75, -0.10, F)
h.point('stern_w', -1.65, -3.10, F)
h.point('stern_e', 2.15, -2.95, F)

h.link('street', 'alley_e', 'door_out', 'entry', 'entry_s', 'k_west', 'k_south', 'k_east', 'k_east_n', 'hall_n', 'hall_p', 'hall_m', 'hall_s')
h.link('hall_p', 'port_in', 'port_mid', 'port')
h.link('hall_m', 'star')
h.link('hall_m', 'wash', 'wash_s')
h.link('hall_s', 'stern_w')
h.link('hall_s', 'stern_e')

# Away points straight up and down the east sidewalk (out of sight of the rooms)
h.away(10.2, 20.0, -5.984)
h.away(10.2, -10.0, -6.506)

# Activity spots (3 moving sailors/housekeeper, staggered so nobody clashes or repeats animations!)
# Entry boot bench top is F + 0.44 -> up = 0.44 - 0.37 = 0.07 m; bunk bottom mattress top is F + 0.55 -> up = -0.16 m
h.spot('entry_bench', 'entry', (PX1 - 0.18, 7.45), (-1, 0), 'sit', F, up=0.07)
h.spot('key_rack', 'entry', (X0 + 0.90, 7.15), (-1, 0), 'look', F)
h.spot('desk_stand', 'entry', (X0 + 0.95, 6.80), (-1, 0), 'stand', F)
h.spot('kitchen_coffee', 'k_east_n', (-0.55, 4.15), (-1, 0), 'stand', F)
h.spot('kitchen_table_look', 'k_west', (-3.20, 4.40), (1, 0), 'look', F)
h.spot('kitchen_sink', 'k_south', (-2.06, PY_N + 1.05), (0, -1), 'wash', F)
h.spot('hall_board', 'hall_n', (0.70, 4.75), (1, 0), 'look', F)
h.spot('wash_sink', 'wash_s', (-3.29, PY_S + 1.05), (0, -1), 'wash', F)
h.spot('wash_line', 'wash', (-2.75, 0.45), (0, 1), 'look', F)
h.spot('stove_look', 'hall_s', (0.0, -3.55), (0, -1), 'look', F)
h.spot('star_window', 'star', (4.40, 0.45), (1, 0), 'look', F)
h.spot('stern_window', 'stern_e', (2.15, -2.95), (1, 0), 'stand', F)
# Bottom bunks (lower mattress top z = F + 0.55)
h.spot('bunk_a_bot', 'port', (2.04, 4.72), (1, 0), 'sleep_right', F, up=-0.16)
h.spot('bunk_c_bot', 'stern_w', (-3.35, -4.30), (0, 1), 'sleep_left', F, up=-0.16)

# 3 boarding-house people with staggered day plans
h.person(161, 'man', {0: 'bunk_a_bot', 6: 'wash_sink', 7: 'kitchen_coffee', 8: 'out', 16: 'kitchen_table_look', 18: 'stern_window', 20: 'stove_look', 22: 'bunk_a_bot'})
h.person(158, 'man', {0: 'bunk_c_bot', 7: 'hall_board', 8: 'star_window', 10: 'stove_look', 12: 'entry_bench', 15: 'out', 17: 'key_rack', 18: 'kitchen_coffee', 21: 'bunk_c_bot'})
h.person(196, 'woman', {0: 'out', 7: 'kitchen_sink', 9: 'wash_line', 11: 'desk_stand', 13: 'out', 16: 'kitchen_sink', 18: 'hall_board', 20: 'entry_bench', 22: 'out'})

# ---------------------------------------------------------------------------------------------------- explanations
p.explain('sl_preswin04 is still painted glass',
          'the remaining painted sl_preswin04 faces are on the second floor above our ground-floor room; all ground-floor windows of the room are cut real')
p.explain('sl_preswin06 is still painted glass',
          'the remaining painted sl_preswin06 faces are on the second floor and in the closed south wing; all nine ground-floor windows of our room are cut real')

# ---------------------------------------------------------------------------------------------------- zones, openings, goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, PY1, H + 0.3))
p.ini = '''[Indoor.BoardingBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(3.0, 9.85, -6.275 + 0.4)
p.opening((DOOR[0], PY1, F), (DOOR[1], POY1, DOOR[2]), axis=1)
for w_ax, w_out, w_in, b0, b1, z0, z1, f_in, dbl in WINDOWS:
    lo, hi = [0, 0, z0], [0, 0, z1]
    lo[w_ax], hi[w_ax] = sorted((w_in, w_out))
    lo[1 - w_ax], hi[1 - w_ax] = b0, b1
    p.opening(tuple(lo), tuple(hi), axis=w_ax)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'alley gate': (8.8, 9.85),
    'entry hall': (DOOR_C, 7.20),
    'key rack': (X0 + 0.90, 7.15),
    'kitchen table': (-2.05, 3.35),
    'kitchen sink': (-2.06, PY_N + 1.05),
    'narrow hall north': (0.70, 3.95),
    'narrow hall south': (0.70, -0.50),
    'port bunk room': (3.20, 4.05),
    'starboard bunk room': (2.85, 0.45),
    'wash room': (-2.75, 0.45),
    'stern bunk room': (0.70, -2.85),
    'stern card table': (2.15, -2.95),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, 7.20, F + 1.65),
    (-2.75, 5.15, F + 1.65),
    (-2.75, 3.10, F + 1.65),
    (0.70, 4.20, F + 1.65),
    (0.70, 0.60, F + 1.65),
    (3.30, 3.95, F + 1.65),
    (2.85, 0.45, F + 1.65),
    (-2.75, 0.45, F + 1.65),
    (-2.50, -2.95, F + 1.65),
    (0.70, -2.95, F + 1.65),
    (2.60, -2.95, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((10.8, 9.85, F + 1.95), (-3.27, 8.61, F + 1.50), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.10, 1.50, F + 22.0), (-0.10, 1.52, F), (1280, 800), 56, cut=B.position[2] + H - 0.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.75, 3.05, F + 1.68), (-1.45, 4.85, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-4.60, -2.55, F + 1.68), (2.40, -3.55, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra inspection views
    look((-3.00, 8.15, F + 1.65), (-5.25, 6.85, F + 1.35), (1280, 800), 78).save(os.path.join(folder, 'entry_hall.png'))
    look((0.70, 5.45, F + 1.65), (0.70, -2.50, F + 1.25), (1280, 800), 78).save(os.path.join(folder, 'narrow_hall.png'))
    look((-4.95, 1.55, F + 1.65), (-1.50, -0.50, F + 1.35), (1280, 800), 80).save(os.path.join(folder, 'wash_room.png'))
    look((4.95, 4.55, F + 1.65), (1.80, 2.75, F + 1.05), (1280, 800), 80).save(os.path.join(folder, 'port_bunk.png'))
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
