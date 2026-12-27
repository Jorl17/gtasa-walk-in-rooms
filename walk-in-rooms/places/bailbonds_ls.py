"""Calder & Sons Bail Bonds in Los Santos: the east ground-floor wing of bailbonds3_lan under the freeway overpass.

A shabby 24-hour bail bonds office of 1992: nicotine-yellow stained plaster walls in one colour, a scratched
pale-grey linoleum floor, stained off-white concrete ceiling, bare twin-tube fluorescent fixtures with one flickering
yellowed tube, a slowly spinning ceiling fan, a cashier's cage with thick bullet-resistant glass, dark steel mullions,
a stainless-steel deal tray hatch and speak-hole grille, rows of faded orange moulded plastic waiting chairs bolted
to steel beams, wanted/skipper corkboards, a wall-mounted coin phone, water cooler, steel filing cabinets, and towers
of dusty banker's filing boxes.

All three painted barred windows (north street wall, breezeway cheek wall, south courtyard wall) and the recessed
double entrance door in the courtyard are real openings aligned cleanly with the outside of bailbonds3_lan.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import moving
import scene
import sets
import txd
from place import Place

p = Place('BailBondsLS', 'bailbonds3_lan', (1687, -1460), 101940, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of bailbonds3_lan (aligned with world axes; origin at 1686.883, -1459.961, 16.297):
# East wing outer bounds: x = 5.633 (south) / 5.766 (north) to 12.258, y = -9.945 to 9.094.
# Courtyard/sidewalk ground is at z = -3.750; recessed door sill is at z = -3.625; upper soffit at z = -0.250.
F = -3.62          # 13 cm above the -3.750 courtyard and road slab, flush above -3.625 door sill
H = -0.50          # 3.12 m ceiling height, safely under the -0.250 upper-floor soffit
X0, X1 = 5.90, 12.02
Y0, Y1 = -3.10, 8.86

# Exact painted door and barred window openings measured from bailbonds3_lan (local frame):
DOOR_RAW = (0.398, 1.992, -3.625, -0.820)           # recessed double door on west courtyard wall (x = 5.633..6.133)
DOOR_HINGE_Y = 0.72                                 # 0.95 m shop_narrow door at y = 0.72..1.67 with sidelights
DOOR_OPEN = (0.72, 1.67, F + 2.10)                  # exact clear leaf opening (y0, y1, z_top)

# Windows (measured from downtwin11 UV bounds):
WIN_N = (7.290, 8.608, -3.086, -1.018)              # north street wall (y = 9.094)
WIN_W1 = (5.688, 6.822, -3.081, -1.025)             # west breezeway cheek wall (x = 5.641..5.766)
WIN_W2 = (-2.026, -0.886, -3.032, -1.005)           # west courtyard wall (x = 5.633), inside clerk's office

CAGE_Y = -0.10                                      # east-west cashier's cage wall separating lobby & back office
CAGE_DOOR_X = (10.58, 11.53)                        # 0.95 m staff steel door between lobby and back office
CAGE_HATCH_X = (7.72, 8.52)                         # stainless pass-through deal tray hatch

# Two explanations for parts of bailbonds3_lan outside our single east-wing room:
p.explain('window: downtwin11 is still painted glass',
          'the remaining downtwin11 painted barred windows belong to the unused west wing and south courtyard wall; all three windows of our east-wing room are cut and real')

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def make_plaster():
    """Nicotine-yellow stained plaster in one colour, faint grime near bottom and ceiling."""
    rng = np.random.RandomState(201)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (210, 194, 138)                     # aged nicotine-yellow plaster
    # subtle blotchy yellowing
    coarse = rng.normal(0, 7, (8, 8, 1))
    blotch = np.asarray(Image.fromarray(np.clip(128 + coarse.repeat(3, 2), 0, 255).astype(np.uint8))
                        .resize((128, 128), Image.Resampling.BILINEAR), float) - 128.0
    arr += blotch * 0.9
    arr += rng.normal(0, 3.2, (128, 128, 1))
    return p.texture('bb_plaster', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_lino():
    """Scratched pale-grey/taupe sheet linoleum in one colour (no checkerboard)."""
    rng = np.random.RandomState(202)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (166, 162, 148)
    arr += rng.normal(0, 5.5, (128, 128, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # faint mineral speckles and scuff scratches
    for _ in range(180):
        x, y = rng.randint(0, 128), rng.randint(0, 128)
        c = rng.randint(120, 190)
        d.point((x, y), fill=(c, c - 2, c - 8))
    for _ in range(18):
        x0, y0 = rng.randint(0, 128), rng.randint(0, 128)
        dx, dy = rng.randint(-28, 28), rng.randint(-12, 12)
        d.line((x0, y0, x0 + dx, y0 + dy), fill=(118, 114, 102), width=1)
    # subtle wide sheet seam
    d.line((64, 0, 64, 128), fill=(142, 138, 126), width=1)
    return p.texture('bb_lino', img, plain=True)


def make_ceil():
    """Stained off-white painted concrete ceiling (distinct from tiled gun_ceiling1128)."""
    rng = np.random.RandomState(203)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (198, 194, 178)
    coarse = rng.normal(0, 6, (8, 8, 1))
    blotch = np.asarray(Image.fromarray(np.clip(128 + coarse.repeat(3, 2), 0, 255).astype(np.uint8))
                        .resize((128, 128), Image.Resampling.BILINEAR), float) - 128.0
    arr += blotch * 0.75 + rng.normal(0, 2.5, (128, 128, 1))
    return p.texture('bb_ceil', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_mat():
    """Dark ribbed rubber entrance doormat."""
    img = Image.new('RGB', (64, 64), (50, 52, 54))
    d = ImageDraw.Draw(img)
    for y in range(2, 64, 6):
        d.rectangle((0, y, 63, y + 2), fill=(32, 34, 36))
    return p.texture('bb_mat', img, plain=True)


def make_paint():
    arr = np.clip(np.random.RandomState(204).normal(232, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
    return p.texture('bb_paint', Image.fromarray(arr), plain=True)


def make_cardboard():
    rng = np.random.RandomState(205)
    img = Image.new('RGB', (256, 256), (176, 144, 100))
    arr = np.asarray(img, float) + rng.normal(0, 6, (256, 256, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # hand-cut grab slot & white paper label strip
    d.rounded_rectangle((96, 38, 160, 62), radius=10, fill=(68, 52, 34), outline=(112, 86, 56), width=2)
    d.rectangle((48, 92, 208, 174), fill=(238, 232, 212), outline=(92, 76, 56), width=3)
    d.text((128, 118), 'CASE FILES', font=font(20, 'arialbd'), fill=(36, 36, 38), anchor='mm')
    d.line((64, 134, 192, 134), fill=(120, 116, 108), width=2)
    d.text((128, 154), '1990 - 1992', font=font(22, 'arialbd'), fill=(138, 42, 36), anchor='mm')
    # packing tape strip
    d.rectangle((0, 206, 256, 230), fill=(162, 128, 82))
    return p.texture('bb_fbox', img)


def make_wanted_board(name, heading, entries, note_bottom=None):
    """Cork bulletin board pinned with fictional 1992 Los Santos bail skipper sheets."""
    img = Image.new('RGB', (512, 256), (154, 112, 72))
    arr = np.asarray(img, float) + np.random.RandomState(206 + len(name)).normal(0, 8, (256, 512, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 511, 255), outline=(74, 52, 34), width=8)
    # Top banner strip
    d.rectangle((20, 12, 492, 44), fill=(142, 34, 30), outline=(44, 24, 20), width=2)
    d.text((256, 28), heading, font=font(20, 'arialbd'), fill=(244, 236, 214), anchor='mm')
    # Pinned flyer sheets
    n = len(entries)
    cols = 3 if n >= 3 else n
    cell_w = 460 // cols
    for i, (who, charge, reward, silhouette_col) in enumerate(entries[:cols]):
        x0 = 26 + i * cell_w + 5
        x1 = x0 + cell_w - 12
        y0, y1 = 52, 208
        d.rectangle((x0 + 3, y0 + 3, x1 + 3, y1 + 3), fill=(94, 68, 44))
        d.rectangle((x0, y0, x1, y1), fill=(238, 232, 210), outline=(120, 112, 96), width=2)
        # red pushpin
        d.ellipse(((x0 + x1) // 2 - 4, y0 + 3, (x0 + x1) // 2 + 4, y0 + 11), fill=(176, 36, 32))
        d.text(((x0 + x1) // 2, y0 + 23), 'WANTED', font=font(16, 'arialbd'), fill=(148, 32, 28), anchor='mm')
        # simple mugshot box with height ticks
        mx0, mx1, my0, my1 = x0 + 22, x1 - 22, y0 + 34, y0 + 100
        d.rectangle((mx0, my0, mx1, my1), fill=(208, 206, 198), outline=(72, 72, 76), width=2)
        for ty in range(my0 + 11, my1, 13):
            d.line((mx0, ty, mx1, ty), fill=(176, 174, 166), width=1)
        cx = (mx0 + mx1) // 2
        d.ellipse((cx - 14, my0 + 10, cx + 14, my0 + 40), fill=silhouette_col)
        d.rounded_rectangle((cx - 24, my0 + 40, cx + 24, my1 - 2), radius=8, fill=silhouette_col)
        d.text(((x0 + x1) // 2, y0 + 113), who, font=font(14, 'arialbd'), fill=(28, 28, 30), anchor='mm')
        d.text(((x0 + x1) // 2, y0 + 129), charge, font=font(11, 'arial'), fill=(64, 60, 54), anchor='mm')
        d.text(((x0 + x1) // 2, y0 + 144), reward, font=font(13, 'arialbd'), fill=(148, 32, 28), anchor='mm')
    if note_bottom:
        d.rectangle((32, 215, 480, 243), fill=(244, 232, 168), outline=(120, 108, 72), width=2)
        d.text((256, 229), note_bottom, font=font(13, 'arialbd'), fill=(48, 38, 24), anchor='mm')
    return p.texture(name, img)


def sign(name, size, background, texts, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


def make_calendar():
    img = Image.new('RGB', (256, 256), (236, 230, 210))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 255, 70), fill=(36, 52, 74))
    d.text((128, 26), 'CALDER & SONS', font=font(20, 'arialbd'), fill=(238, 224, 152), anchor='mm')
    d.text((128, 52), 'NOVEMBER 1992', font=font(17, 'arialbd'), fill=(240, 238, 230), anchor='mm')
    for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
        d.text((22 + i * 35, 88), ch, font=font(14, 'arialbd'), fill=(156, 36, 32) if i == 0 else (36, 52, 74), anchor='mm')
    d.line((10, 102, 246, 102), fill=(156, 150, 138), width=2)
    day = 1
    for r in range(5):
        for c in range(7):
            if day > 30:
                break
            x, y = 22 + c * 35, 120 + r * 24
            if day == 19:
                d.ellipse((x - 11, y - 9, x + 11, y + 9), outline=(156, 36, 32), width=2)
            d.text((x, y), str(day), font=font(14, 'arialbd'), fill=(36, 36, 38), anchor='mm')
            day += 1
    d.rectangle((2, 2, 253, 253), outline=(54, 58, 62), width=4)
    return p.texture('bb_cal', img)


def make_clock():
    img = Image.new('RGB', (256, 256), (232, 228, 214))
    d = ImageDraw.Draw(img)
    d.ellipse((6, 6, 250, 250), fill=(238, 234, 222), outline=(42, 44, 48), width=10)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        x0, y0 = 128 + 92 * math.cos(a), 128 + 92 * math.sin(a)
        x1, y1 = 128 + 108 * math.cos(a), 128 + 108 * math.sin(a)
        d.line((x0, y0, x1, y1), fill=(36, 38, 42), width=6 if k % 3 == 0 else 3)
    # 2:18 AM (open all night!)
    d.line((128, 128, 128 + 54 * math.cos(math.radians(69 - 90)), 128 + 54 * math.sin(math.radians(69 - 90))), fill=(32, 34, 38), width=9)
    d.line((128, 128, 128 + 82 * math.cos(math.radians(108 - 90)), 128 + 82 * math.sin(math.radians(108 - 90))), fill=(32, 34, 38), width=6)
    d.line((128, 128, 128 - 70, 128 - 40), fill=(164, 36, 32), width=3)
    d.ellipse((120, 120, 136, 136), fill=(42, 44, 48))
    return p.texture('bb_clock', img)


PLASTER_T = make_plaster()
LINO_T = make_lino()
CEIL_T = make_ceil()
MAT_T = make_mat()
PAINT_T = make_paint()
FBOX_T = make_cardboard()
CAL_T = make_calendar()
CLOCK_T = make_clock()

WANTED_1 = make_wanted_board(
    'bb_want1', 'BAIL SKIPPERS - REWARD',
    [
        ('D. MORENO', 'GTA / Bond $15K', '$1,500', (72, 62, 54)),
        ('R. VANCE', 'Fraud / Bond $8K', '$800', (58, 66, 78)),
        ('T. GASKINS', 'Arson / Bond $25K', '$2,500', (82, 58, 52)),
    ],
    note_bottom="DO NOT POST: 'EDDIE M.' - paid w/ 1978 lawnmower. Call Marty."
)
WANTED_2 = make_wanted_board(
    'bb_want2', 'COURT APPEARANCE REMINDERS',
    [
        ('L. HENDRICKS', 'Mon 9 AM Dept 4', 'MANDATORY', (62, 74, 62)),
        ('P. SALAZAR', 'Wed 1:30 Dept 7', 'FAILURE=WARRANT', (76, 62, 66)),
        ('C. BOONE', 'Fri 8:30 Dept 2', 'CHECK IN FIRST', (56, 60, 74)),
    ],
    note_bottom='MISSING COURT FORFEITS COLLATERAL. NO EXCEPTIONS.'
)

sign('bb_ext_sign', (512, 256), (32, 44, 64), [
    (0.27, 'CALDER & SONS', .22, (238, 212, 108)),
    (0.56, 'BAIL BONDS', .26, (240, 236, 224)),
    (0.83, 'OPEN 24 HOURS  -  10% DOWN', .13, (218, 92, 72)),
], border=(226, 212, 168))
sign('bb_door_sign', (256, 128), (32, 44, 64), [
    (0.32, 'BAIL BONDS', .26, (240, 236, 224)),
    (0.70, 'OPEN 24 HRS', .22, (238, 212, 108)),
], border=(226, 212, 168))
sign('bb_rules', (256, 256), (236, 230, 212), [
    (0.14, 'OFFICE RULES', .12, (148, 34, 30)),
    (0.31, 'CASH OR MONEY', .09, (34, 36, 40)),
    (0.41, 'ORDER ONLY', .09, (34, 36, 40)),
    (0.56, 'NO PERSONAL CHECKS', .08, (34, 36, 40)),
    (0.70, 'NO LOITERING', .08, (34, 36, 40)),
    (0.84, 'HAVE PHOTO ID READY', .08, (32, 44, 64)),
], border=(44, 46, 50))
sign('bb_hatch_sign', (512, 128), (238, 226, 174), [
    (0.33, 'PAYMENTS & CHECK-IN', .24, (32, 34, 38)),
    (0.70, 'SLIDE ID & CASH IN TRAY', .20, (148, 34, 30)),
], border=(44, 46, 50))
sign('bb_rates', (256, 256), (236, 232, 218), [
    (0.16, 'STATE BOND RATES', .11, (32, 44, 64)),
    (0.36, 'Standard Fee:  10%', .09, (36, 36, 38)),
    (0.52, 'Collateral Accepted:', .08, (36, 36, 38)),
    (0.66, 'Car Titles / Jewelry', .08, (112, 42, 34)),
    (0.80, 'Property Deeds', .08, (112, 42, 34)),
], border=(32, 44, 64))
sign('bb_staff_sign', (256, 128), (148, 34, 30), [
    (0.50, 'STAFF ONLY', .36, (240, 236, 226)),
], border=(240, 236, 226))
sign('bb_24h', (256, 128), (242, 234, 198), [
    (0.50, '24 HR SERVICE', .32, (32, 44, 64)),
], border=(148, 34, 30))

DARK_STEEL = (44, 48, 52)
MID_STEEL = (86, 92, 98)
LIGHT_STEEL = (176, 182, 186)
PLASTIC_ORG = (182, 96, 52)      # faded 1980s burnt-orange fiberglass chair shells
PLASTIC_TAN = (168, 134, 86)      # mismatched mustard-tan replacement shell
DESK_OLIVE = (104, 112, 96)       # battered steel tanker desk
CAB_GREY = (118, 124, 122)
STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """ONE nicotine-yellow plaster material from floor to ceiling, with dark vinyl cove skirting only."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PLASTER_T, (255, 255, 255), 1.8)
            z = max(z, g1)
    # Slim dark scuffed vinyl cove baseboard (10 cm high) — NOT wainscoting
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.05 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.018 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.10)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.10))
            m.box(low, high, PAINT_T, (58, 54, 48))


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.09 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, LINO_T, 1.35)
# Doorway threshold extended cleanly into the courtyard recess (1.2 cm above -3.625 sill)
flat(5.64, DOOR_RAW[0] + 0.01, X0, DOOR_RAW[1] - 0.01, F, True, LINO_T, 1.35)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.9, light=1.08)
m.solid((X0 - 0.27, Y0 - 0.08, F - 0.16), (X1 + 0.20, Y1 + 0.20, F))

west_holes = [
    (DOOR_RAW[0], DOOR_RAW[1], F, DOOR_RAW[3]),
    (WIN_W1[0], WIN_W1[1], WIN_W1[2], WIN_W1[3]),
    (WIN_W2[0], WIN_W2[1], WIN_W2[2], WIN_W2[3]),
]
north_holes = [(WIN_N[0], WIN_N[1], WIN_N[2], WIN_N[3])]

wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1, north_holes)
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)

# Back-wall backing box inset 3 cm behind Y0 plaster face (no z-fighting!) closing south edge inside bailbonds3_lan
m.box((5.66, Y0 - 0.18, F + 0.01), (12.22, Y0 - 0.03, H - 0.01), PAINT_T, DARK_STEEL, solid=True)

m.make()

# ---------------------------------------------------------------------------------------------------- windows, bars & entrance frame
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 2)


def build_barred_window(axis, a0, a1, z0, z1, pane_at, outer, inner, bars=True):
    """Dark charcoal steel frame, watertight outer-to-inner reveals, security bars matching downtwin11, and clear glass."""
    def bar_box(u0, u1, w0, w1, deep=0.035, at=pane_at, col=DARK_STEEL, solid=False):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT_T, col, solid=solid)

    # Watertight reveal lining bridging outer wall to inner plaster wall (zero slits!)
    lo_a, hi_a = sorted((outer, inner))
    lo_a, hi_a = lo_a + 0.008, hi_a - 0.008  # tiny inset from exact building planes avoids z-fighting
    for ru0, ru1, rz0, rz1 in (
        (a0 - 0.01, a1 + 0.01, z0 - 0.01, z0 + 0.042),
        (a0 - 0.01, a1 + 0.01, z1 - 0.042, z1 + 0.01),
        (a0 - 0.01, a0 + 0.042, z0 - 0.01, z1 + 0.01),
        (a1 - 0.042, a1 + 0.01, z0 - 0.01, z1 + 0.01),
    ):
        low, high = [0, 0, rz0], [0, 0, rz1]
        low[axis], high[axis] = lo_a, hi_a
        low[1 - axis], high[1 - axis] = ru0, ru1
        frames.mesh.box(low, high, PAINT_T, DARK_STEEL)

    if bars:
        # 3 vertical and 4 horizontal dark steel security bars matching downtwin11 grid
        for i in (1, 2, 3):
            u = a0 + (a1 - a0) * i / 4.0
            bar_box(u - 0.014, u + 0.014, z0 + 0.04, z1 - 0.04, deep=0.016, at=pane_at + (0.04 if axis == 1 else -0.04))
        for j in (1, 2, 3, 4):
            z = z0 + (z1 - z0) * j / 5.0
            bar_box(a0 + 0.04, a1 - 0.04, z - 0.013, z + 0.013, deep=0.016, at=pane_at + (0.04 if axis == 1 else -0.04))
    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (214, 222, 226), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior painted windowsill
    low, high = [0, 0, z0 - 0.038], [0, 0, z0 + 0.004]
    low[axis], high[axis] = sorted((inner, inner + (0.055 if axis == 0 else -0.055)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, PAINT_T, (156, 152, 142))


build_barred_window(1, WIN_N[0], WIN_N[1], WIN_N[2], WIN_N[3], 9.00, 9.105, Y1 - 0.01)
build_barred_window(0, WIN_W1[0], WIN_W1[1], WIN_W1[2], WIN_W1[3], 5.79, 5.625, X0 + 0.01)
build_barred_window(0, WIN_W2[0], WIN_W2[1], WIN_W2[2], WIN_W2[3], 5.76, 5.620, X0 + 0.01)

# Entrance storefront frame filling DOOR_RAW (0.398..1.992, z=-3.625..-0.820) around shop_narrow door (0.72..1.67, z=F..F+2.10)
# Inner clear opening narrowed 3 cm each side (0.75..1.64, top F+2.07) so the 0.95x2.10 door leaf overlaps by 3 cm all round!
# Outer face spans x=5.625..5.905 so the entire doorway sits flush with both the courtyard wall and inner plaster wall!
DX = 5.78
frames.mesh.box((5.620, DOOR_RAW[0] - 0.025, F - 0.14), (X0 + 0.01, DOOR_OPEN[0] + 0.03, DOOR_RAW[3] + 0.025), PAINT_T, DARK_STEEL, solid=True)
frames.mesh.box((5.620, DOOR_OPEN[1] - 0.03, F - 0.14), (X0 + 0.01, DOOR_RAW[1] + 0.025, DOOR_RAW[3] + 0.025), PAINT_T, DARK_STEEL, solid=True)
# Transom crossbar & upper glazing header (starts 3 cm below door top so door overlaps top edge cleanly!)
frames.mesh.box((5.620, DOOR_OPEN[0] + 0.025, DOOR_OPEN[2] - 0.03), (X0 + 0.01, DOOR_OPEN[1] - 0.025, DOOR_OPEN[2] + 0.06), PAINT_T, DARK_STEEL, solid=True)
frames.mesh.box((5.620, DOOR_OPEN[0] + 0.025, DOOR_RAW[3] - 0.07), (X0 + 0.01, DOOR_OPEN[1] - 0.025, DOOR_RAW[3] + 0.025), PAINT_T, DARK_STEEL, solid=True)
# Transom glass pane
glass.mesh.face([(DX, DOOR_OPEN[0] + 0.03, DOOR_OPEN[2] + 0.06), (DX, DOOR_OPEN[1] - 0.03, DOOR_OPEN[2] + 0.06),
                 (DX, DOOR_OPEN[1] - 0.03, DOOR_RAW[3] - 0.07), (DX, DOOR_OPEN[0] + 0.03, DOOR_RAW[3] - 0.07)],
                (1, 0, 0), 'a51_glass', (208, 218, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
# Threshold metal kick strip + solid riser closing -3.77..F under the door flush past the courtyard cut edge!
frames.mesh.box((5.595, DOOR_RAW[0] - 0.02, -3.77), (X0 + 0.01, DOOR_RAW[1] + 0.02, F + 0.008), STEEL, MID_STEEL)

# ---------------------------------------------------------------------------------------------------- cashier's cage partition (y = CAGE_Y)
# Full-width security wall at y = -0.10: plaster lower wall + customer counter ledge + thick bullet glass + steel mullions + deal tray hatch
CY = CAGE_Y
cage = sets.Set(p, 'cashiers cage', (0, 0, 0), 270, 3)
cm = cage.mesh
# Left/west plaster lower wall (X0 .. CAGE_DOOR_X[0]) from F to F + 1.04
cm.box((X0, CY - 0.10, F), (CAGE_DOOR_X[0], CY + 0.10, F + 1.04), PLASTER_T, (255, 255, 255), solid=True)
# Dark scuffed vinyl kickplate along lobby side
cm.box((X0, CY + 0.095, F), (CAGE_DOOR_X[0], CY + 0.112, F + 0.12), PAINT_T, DARK_STEEL)
# Customer-facing battered formica writing ledge sticking out to CY + 0.30 (z = F + 1.04..1.09)
cm.box((X0, CY - 0.24, F + 1.04), (CAGE_DOOR_X[0], CY + 0.30, F + 1.09), PAINT_T, (142, 136, 122), solid=True)
# Right/east narrow plaster jamb beside staff door (CAGE_DOOR_X[1] .. X1)
cm.box((CAGE_DOOR_X[1], CY - 0.10, F), (X1, CY + 0.10, H), PLASTER_T, (255, 255, 255), solid=True)
cm.box((CAGE_DOOR_X[1], CY + 0.095, F), (X1, CY + 0.112, F + 0.12), PAINT_T, DARK_STEEL)
# Plaster header above staff door (CAGE_DOOR_X[0]+0.03..CAGE_DOOR_X[1]-0.03, F+2.07..H)
cm.box((CAGE_DOOR_X[0] + 0.03, CY - 0.10, F + 2.07), (CAGE_DOOR_X[1] - 0.03, CY + 0.10, H), PLASTER_T, (255, 255, 255), solid=True)
# Staff door frame trim (overlaps 0.95x2.10 door leaf by 3 cm on left, right, and top!)
cm.box((CAGE_DOOR_X[0] - 0.05, CY - 0.11, F), (CAGE_DOOR_X[0] + 0.03, CY + 0.11, F + 2.12), PAINT_T, DARK_STEEL, solid=True)
cm.box((CAGE_DOOR_X[1] - 0.03, CY - 0.11, F), (CAGE_DOOR_X[1] + 0.05, CY + 0.11, F + 2.12), PAINT_T, DARK_STEEL, solid=True)
cm.box((CAGE_DOOR_X[0] - 0.05, CY - 0.11, F + 2.07), (CAGE_DOOR_X[1] + 0.05, CY + 0.11, F + 2.14), PAINT_T, DARK_STEEL, solid=True)
# Solid plaster bulkhead header above bullet glass (X0 .. CAGE_DOOR_X[0], F + 2.30 .. H)
cm.box((X0, CY - 0.10, F + 2.30), (CAGE_DOOR_X[0], CY + 0.10, H), PLASTER_T, (255, 255, 255), solid=True)

# Heavy steel mullion posts framing 4 thick-glass bays between X0 = 5.90 and 10.53
bays_x = [X0, 7.05, CAGE_HATCH_X[0], CAGE_HATCH_X[1], 9.48, CAGE_DOOR_X[0] - 0.05]
for px in bays_x:
    cm.box((px - 0.032, CY - 0.055, F + 1.09), (px + 0.032, CY + 0.055, F + 2.30), PAINT_T, DARK_STEEL, solid=True)
# Bottom steel glazing channel & top steel header channel
cm.box((X0, CY - 0.055, F + 2.24), (CAGE_DOOR_X[0] - 0.05, CY + 0.055, F + 2.30), PAINT_T, DARK_STEEL, solid=True)
for bx0, bx1 in zip(bays_x, bays_x[1:]):
    if abs(bx0 - CAGE_HATCH_X[0]) > 0.05:
        cm.box((bx0, CY - 0.05, F + 1.09), (bx1, CY + 0.05, F + 1.135), PAINT_T, DARK_STEEL)
        # horizontal security bar mid-height for extra cage character
        cm.box((bx0 + 0.03, CY - 0.015, F + 1.98), (bx1 - 0.03, CY + 0.015, F + 2.01), STEEL, DARK_STEEL)

# Stainless steel pass-through deal tray recessed in the hatch opening (CAGE_HATCH_X = 7.72..8.52)
hx0, hx1 = CAGE_HATCH_X
cm.box((hx0, CY - 0.24, F + 1.08), (hx1, CY + 0.28, F + 1.10), STEEL, LIGHT_STEEL)
cm.box((hx0 + 0.14, CY - 0.14, F + 1.06), (hx1 - 0.14, CY + 0.18, F + 1.095), STEEL, (108, 114, 120))  # depressed coin trough
# Bottom edge of glass suspended above hatch slot (slot = F + 1.09 .. F + 1.29, 20 cm high!)
cm.box((hx0, CY - 0.045, F + 1.29), (hx1, CY + 0.045, F + 1.335), PAINT_T, DARK_STEEL)
# Circular brushed-steel speak-hole grille mounted on the hatch glass at face height (F + 1.66)
hcx = (hx0 + hx1) / 2
cm.rod((hcx, CY - 0.025, F + 1.66), (hcx, CY + 0.025, F + 1.66), 0.115, STEEL, (164, 168, 174), sides=12)
cm.rod((hcx, CY - 0.03, F + 1.66), (hcx, CY + 0.03, F + 1.66), 0.088, STEEL, (42, 46, 50), sides=12)
cm.rod((hcx, CY - 0.034, F + 1.66), (hcx, CY + 0.034, F + 1.66), 0.025, STEEL, LIGHT_STEEL, sides=8)

# Glass panels across all 4 bays (leaving the open deal-tray slot under the hatch glass!)
for bx0, bx1 in zip(bays_x, bays_x[1:]):
    gz0 = F + 1.335 if abs(bx0 - hx0) < 0.05 else F + 1.135
    glass.mesh.face([(bx0 + 0.03, CY, gz0), (bx1 - 0.03, CY, gz0),
                     (bx1 - 0.03, CY, F + 2.24), (bx0 + 0.03, CY, F + 2.24)],
                    (0, 1, 0), 'a51_glass', (198, 212, 206), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((bx0 + 0.03, CY - 0.02, gz0), (bx1 - 0.03, CY + 0.02, F + 2.24))

# Vertical thin security grille behind upper glass band inside the cage so it reads unmistakably as a cashier's cage
for gx in np.arange(X0 + 0.30, CAGE_DOOR_X[0] - 0.15, 0.28):
    if abs(gx - hcx) > 0.28:
        cm.box((gx - 0.008, CY - 0.04, F + 1.98), (gx + 0.008, CY - 0.025, F + 2.24), STEEL, DARK_STEEL)

cage.occupies((X0, CY - 0.24, 0), (CAGE_DOOR_X[0], CY + 0.30, H - F))
cage.mesh.make()
frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors:
# 1) Entrance door: shop_narrow (0.95 m wide, clear glass) hinged at y = 0.72, extending +y to 1.67
front_door = p.door('shop_narrow', (DX, DOOR_HINGE_Y, F), 90)
# 2) Back office steel security door: hinged at x = 10.58, extending +x to 11.53
cage_door = p.door('steel', (CAGE_DOOR_X[0], CY, F), 0)

# Exterior signs mounted cleanly on bailbonds3_lan (outward front winding!)
def ext_sign(x, y, z0, w, h, d, axis, facing_sign, tex):
    if axis == 1:  # facing +y north street wall
        v = np.array([
            [-w/2, 0.015, z0], [w/2, 0.015, z0], [w/2, 0.015, z0+h], [-w/2, 0.015, z0+h],
            [-w/2, d*facing_sign, z0], [w/2, d*facing_sign, z0], [w/2, d*facing_sign, z0+h], [-w/2, d*facing_sign, z0+h],
        ], float)
        # Front face at y = +d, outward normal (0,+1,0): CCW seen from +y is 5->4->7->6 (right-to-left looking from -y)
        t = np.array([[5, 4, 7], [5, 7, 6], [0, 1, 2], [0, 2, 3], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
        uv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
        n = np.array([[0, facing_sign, 0]] * 8, float)
    else:          # facing -x courtyard wall
        v = np.array([
            [-0.015, -w/2, z0], [-0.015, w/2, z0], [-0.015, w/2, z0+h], [-0.015, -w/2, z0+h],
            [d*facing_sign, -w/2, z0], [d*facing_sign, w/2, z0], [d*facing_sign, w/2, z0+h], [d*facing_sign, -w/2, z0+h],
        ], float)
        # Front face at x = -d, outward normal (-1,0,0): CCW seen from -x is 5->4->7->6 (left=+y to right=-y!)
        t = np.array([[5, 4, 7], [5, 7, 6], [0, 1, 2], [0, 2, 3], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
        uv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
        n = np.array([[facing_sign, 0, 0]] * 8, float)
    mat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    day = np.full((8, 4), 255, np.uint8)
    mats = [dff.material(tex, (255, 255, 255, 255), (1, 0, 1)), dff.material(PAINT_T, (*DARK_STEEL, 255), (1, 0, 1))]
    p.wall_sign([dff.Part(v, t, mat, mats, uv, n, day, day)], (x, y, 0.0))

ext_sign(10.45, 9.10, -1.78, 2.86, 1.12, 0.09, 1, 1, 'bb_ext_sign')
ext_sign(5.62, 2.75, -1.80, 1.10, 0.55, 0.06, 0, -1, 'bb_door_sign')

# ---------------------------------------------------------------------------------------------------- cut bailbonds3_lan
vis_holes = [
    ((5.60, DOOR_RAW[0] - 0.005, -3.76), (6.20, DOOR_RAW[1] + 0.005, DOOR_RAW[3] + 0.01)),
    ((WIN_N[0], Y1 - 0.02, WIN_N[2]), (WIN_N[1], 9.12, WIN_N[3])),
    ((5.60, WIN_W1[0], WIN_W1[2]), (X0 + 0.02, WIN_W1[1], WIN_W1[3])),
    ((5.60, WIN_W2[0], WIN_W2[2]), (X0 + 0.02, WIN_W2[1], WIN_W2[3])),
]
col_holes = [
    ((5.55, DOOR_RAW[0] - 0.02, -3.76), (6.20, DOOR_RAW[1] + 0.02, DOOR_RAW[3] + 0.02)),
    ((WIN_N[0], Y1 - 0.04, WIN_N[2]), (WIN_N[1], 9.18, WIN_N[3])),
    ((5.55, WIN_W1[0], WIN_W1[2]), (X0 + 0.04, WIN_W1[1], WIN_W1[3])),
    ((5.55, WIN_W2[0], WIN_W2[2]), (X0 + 0.04, WIN_W2[1], WIN_W2[3])),
]
ROOM = ((X0 - 0.02, Y0 - 0.02, -3.74), (X1 + 0.02, Y1 + 0.02, -0.26))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean jamb reveals matching the exterior siding colour (door reveal handled cleanly by frames.mesh!)
parts.append(cut.frame((WIN_N[0], Y1, WIN_N[2]), (WIN_N[1], 9.094, WIN_N[3]), 1, 'ws_whitewall2_bottom', uv=0.25))
parts.append(cut.frame((5.766, WIN_W1[0], WIN_W1[2]), (X0, WIN_W1[1], WIN_W1[3]), 0, 'ws_whitewall2_bottom', uv=0.25))
parts.append(cut.frame((5.633, WIN_W2[0], WIN_W2[2]), (X0, WIN_W2[1], WIN_W2[3]), 0, 'ws_whitewall2_bottom', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- props & furniture helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, solid_box=None):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        if solid_box:
            s.mesh.solid(*solid_box)
        s.mesh.make()
    return thing


def chair_row(x, y, facing, count=4, colours=(PLASTIC_ORG, PLASTIC_ORG, PLASTIC_TAN, PLASTIC_ORG), seed=10):
    """Bolted row of shabby 1980s moulded fiberglass waiting chairs on a black tubular steel beam."""
    s = sets.Set(p, 'plastic chairs %d' % seed, (x, y, F), facing, seed)
    m = s.mesh
    sp = 0.56
    half = (count - 1) * sp / 2.0
    # Steel crossbar beam and end legs (local +x along row, -y is front!)
    m.box((-half - 0.16, -0.05, 0.25), (half + 0.16, 0.03, 0.31), STEEL, DARK_STEEL)
    for lx in (-half - 0.08, half + 0.08):
        m.box((lx - 0.03, -0.22, 0.0), (lx + 0.03, 0.20, 0.03), STEEL, DARK_STEEL)
        m.rod((lx, -0.14, 0.03), (lx, -0.02, 0.25), 0.022, STEEL, DARK_STEEL, sides=6)
        m.rod((lx, 0.14, 0.03), (lx, 0.01, 0.25), 0.022, STEEL, DARK_STEEL, sides=6)
    for i in range(count):
        cx = -half + i * sp
        col = colours[i % len(colours)]
        # Moulded seat pan (z = 0.43..0.47, front at -y)
        m.box((cx - 0.23, -0.23, 0.42), (cx + 0.23, 0.19, 0.46), PAINT_T, col)
        m.box((cx - 0.23, -0.25, 0.405), (cx + 0.23, -0.21, 0.44), PAINT_T, tuple(max(0, c - 24) for c in col))
        # Curved upright backrest (z = 0.46..0.84, near y = +0.18)
        m.box((cx - 0.22, 0.16, 0.46), (cx + 0.22, 0.22, 0.84), PAINT_T, col)
        # Under-seat bracket
        m.box((cx - 0.05, -0.14, 0.31), (cx + 0.05, 0.12, 0.42), STEEL, MID_STEEL)
    m.solid((-half - 0.24, -0.25, 0), (half + 0.24, 0.22, 0.84))
    s.occupies((-half - 0.24, -0.25, 0), (half + 0.24, 0.22, 0.88))
    m.make()


def filing_stack(x, y, layers=3, facing=0, seed=20):
    """Sloppy tower of dusty banker's cardboard filing boxes with lids and handwritten labels."""
    rng = np.random.RandomState(seed)
    s = sets.Set(p, 'filing boxes %d' % seed, (x, y, F), facing, seed)
    m = s.mesh
    w, d, h = 0.38, 0.44, 0.27
    for i in range(layers):
        ox = rng.uniform(-0.025, 0.025) if i else 0.0
        oy = rng.uniform(-0.02, 0.02) if i else 0.0
        z0 = i * h
        shade = (232 - i * 8, 224 - i * 8, 212 - i * 8)
        m.box((ox - w/2, oy - d/2, z0), (ox + w/2, oy + d/2, z0 + h - 0.045), FBOX_T, shade, fit=True)
        # overhanging cardboard lid
        m.box((ox - w/2 - 0.015, oy - d/2 - 0.015, z0 + h - 0.05), (ox + w/2 + 0.015, oy + d/2 + 0.015, z0 + h),
              PAINT_T, (166 - i * 5, 134 - i * 5, 92 - i * 4))
    m.solid((-w/2 - 0.03, -d/2 - 0.03, 0), (w/2 + 0.03, d/2 + 0.03, layers * h))
    s.occupies((-w/2 - 0.04, -d/2 - 0.04, 0), (w/2 + 0.04, d/2 + 0.04, layers * h))
    m.make()


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 30)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.025, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width/2, -height/2), (width/2, -height/2), (width/2, height/2), (-width/2, height/2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    # Solid thin board behind the sign so it reads cleanly from both sides with zero one-sided warning
    s.mesh.box((-width/2, -0.022, z - F - height/2), (width/2, -0.004, z - F + height/2), PAINT_T, DARK_STEEL)
    s.mesh.make()


# ---------------------------------------------------------------------------------------------------- lobby furnishings
# 1) Row of 4 shabby plastic waiting chairs bolted along the east wall (facing west -x = 180 -> Set local -y faces -x!)
# In Set(facing): local -y faces direction `facing`+90? Let's verify: village_dillimore uses facing=180 -> local -y is WEST (-x)!
# So facing=180 makes chair fronts (-y) face -x WEST; facing=90 makes fronts (-y) face +y NORTH; facing=0 makes fronts (-y) face +x EAST; facing=270 makes fronts (-y) face -y SOUTH.
# Row A: along EAST wall (x=11.68, y=3.70, facing=180 -> faces -x west into the waiting lobby!)
chair_row(11.68, 3.70, 180, count=4, colours=(PLASTIC_ORG, PLASTIC_ORG, PLASTIC_TAN, PLASTIC_ORG), seed=11)
# Row B: along NORTH wall east of street window N1 (x=10.20, y=8.52, facing=270 -> faces -y south toward the cashier's cage!)
chair_row(10.20, 8.52, 270, count=3, colours=(PLASTIC_ORG, PLASTIC_TAN, PLASTIC_ORG), seed=12)

# Small battered side table at the south end of Row A (ashtray + magazine + paper cup)
st = sets.Set(p, 'side table', (11.60, 2.02, F), 180, 13)
stm = st.mesh
stm.box((-0.24, -0.24, 0.44), (0.24, 0.24, 0.475), PAINT_T, (152, 132, 102))
for lx in (-0.21, 0.18):
    for ly in (-0.21, 0.18):
        stm.box((lx, ly, 0.0), (lx + 0.03, ly + 0.03, 0.44), STEEL, DARK_STEEL)
stm.box((-0.14, -0.10, 0.475), (0.08, 0.14, 0.495), PAINT_T, (218, 212, 194))  # crumpled newspaper
stm.solid((-0.24, -0.24, 0), (0.24, 0.24, 0.48))
st.occupies((-0.24, -0.24, 0), (0.24, 0.24, 0.55))
stm.make()
prop(1665, 11.62, 1.94, 0, z=F + 0.475, collide=False)
sets.cup(p, (11.46, 2.12, F + 0.475), 210, (238, 232, 218), seed=14)

# Battered steel filing cabinets & piles of banker's filing boxes in east lobby alcove (y = 5.45..7.55, clear of Row A & Row B!)
prop(2000, 11.74, 5.75, 180)   # facing west (-x) into the lobby
prop(2000, 11.74, 6.32, 180)
filing_stack(11.66, 6.96, layers=4, facing=180, seed=21)
filing_stack(11.12, 7.18, layers=2, facing=180, seed=22)
filing_stack(11.64, 7.56, layers=3, facing=180, seed=23)
# Stray stacked boxes tucked neatly beside the west edge of the cashier's cage
filing_stack(6.22, 0.34, layers=2, facing=90, seed=24)

# Water cooler + police wastebin in NW corner (clear of N1 x=7.29 and W1 y=6.82!)
prop(2002, 6.30, 8.44, 270)
prop(2613, 6.76, 8.54, 0)
# Another wastebin tucked near the cashier's hatch end
prop(2613, 10.30, 0.48, 0)

# Wall-mounted 1992 coin payphone on the west wall between the calendar (2.25) and WANTED_2 (4.45)
ph = sets.Set(p, 'payphone', (X0, 2.95, F), 0, 15)
pm = ph.mesh
# Small metal writing shelf beneath the phone
pm.box((-0.26, -0.34, 0.94), (0.26, -0.01, 0.98), STEEL, MID_STEEL)
pm.box((-0.24, -0.28, 0.98), (0.14, -0.04, 1.03), PAINT_T, (226, 206, 98))  # dog-eared yellow pages
# Stainless payphone housing, coin slot, keypad, black handset
pm.box((-0.14, -0.18, 1.18), (0.14, -0.01, 1.72), STEEL, (162, 168, 174))
pm.box((-0.10, -0.20, 1.38), (0.10, -0.18, 1.56), PAINT_T, (38, 40, 44))
pm.box((-0.07, -0.21, 1.40), (0.07, -0.19, 1.51), STEEL, (194, 198, 202))  # keypad panel
pm.box((-0.18, -0.14, 1.24), (-0.13, -0.05, 1.62), PAINT_T, (32, 34, 38))  # receiver handset
pm.solid((-0.26, -0.34, 0.94), (0.26, 0, 1.72))
ph.occupies((-0.26, -0.34, 0.94), (0.26, 0, 1.74))
pm.make()

# Standing form-writing ledge on west wall north of W1 (y = 7.15..8.15)
lg = sets.Set(p, 'form ledge', (X0, 7.62, F), 0, 16)
lgm = lg.mesh
lgm.box((-0.52, -0.32, 0.96), (0.52, -0.01, 1.00), PAINT_T, (148, 140, 124))
lgm.box((-0.44, -0.22, 0.72), (-0.40, -0.01, 0.96), STEEL, DARK_STEEL)
lgm.box((0.40, -0.22, 0.72), (0.44, -0.01, 0.96), STEEL, DARK_STEEL)
lgm.box((-0.28, -0.26, 1.00), (0.02, -0.05, 1.018), PAINT_T, (238, 234, 218))  # clipboard forms
lgm.box((0.10, -0.24, 1.00), (0.34, -0.08, 1.026), PAINT_T, (238, 194, 196))   # pink carbon pad
lgm.solid((-0.52, -0.32, 0.72), (0.52, 0, 1.02))
lg.occupies((-0.52, -0.32, 0.72), (0.52, 0, 1.04))
lgm.make()

# Dark ribbed rubber doormat right inside the front door
mat = sets.Set(p, 'doormat', (0, 0, 0), 270, 17)
mat.mesh.face([(6.02, 0.56, F + 0.005), (6.92, 0.56, F + 0.005),
               (6.92, 1.82, F + 0.005), (6.02, 1.82, F + 0.005)],
              (0, 0, 1), MAT_T, fit=True)
mat.mesh.make()

# ---------------------------------------------------------------------------------------------------- back office inside cashier's cage
# Bondsman's steel tanker desk placed straight behind the hatch (x = 7.46..9.18, y = -1.38..-0.58)
# Leaves a wide 1.0+ m aisle along the entire south back wall to the barred courtyard window!
desk = sets.Set(p, 'bondsman desk', (8.32, -0.98, F), 90, 40)
dm = desk.mesh
# Steel desktop (z = 0.72..0.76)
dm.box((-0.86, -0.40, 0.72), (0.86, 0.40, 0.76), PAINT_T, (158, 152, 134))
# Two drawer pedestals + knee hole
dm.box((-0.84, -0.38, 0.08), (-0.36, 0.38, 0.72), PAINT_T, DESK_OLIVE)
dm.box((0.36, -0.38, 0.08), (0.84, 0.38, 0.72), PAINT_T, DESK_OLIVE)
for px in (-0.82, -0.38, 0.38, 0.82):
    dm.box((px - 0.02, -0.34, 0.0), (px + 0.02, 0.34, 0.08), STEEL, DARK_STEEL)
for sx in (-0.60, 0.60):
    for dz in (0.20, 0.42, 0.60):
        dm.box((sx - 0.14, 0.375, dz - 0.015), (sx + 0.14, 0.398, dz + 0.015), STEEL, LIGHT_STEEL)
dm.box((-0.36, -0.34, 0.24), (0.36, -0.30, 0.72), PAINT_T, DESK_OLIVE)
dm.box((-0.76, -0.22, 0.76), (-0.50, 0.12, 0.81), PAINT_T, (238, 234, 218))
dm.box((0.46, -0.20, 0.76), (0.72, 0.08, 0.795), PAINT_T, (238, 198, 196))
dm.solid((-0.86, -0.40, 0), (0.86, 0.40, 0.76))
desk.occupies((-0.86, -0.40, 0), (0.86, 0.40, 0.85))
dm.make()

# Old CRT PC (2190 screen at -y -> facing 270 keeps screen facing -y SOUTH toward the clerk!)
prop(2190, 7.82, -0.92, 270, z=F + 0.76, collide=False)
# Cash register / till (1514 keys at +y -> facing 90 puts keys facing -y SOUTH toward the clerk!)
prop(1514, 8.66, -0.88, 90, z=F + 0.76, collide=False)
sets.telephone(p, (8.24, -1.14, F + 0.76), 270, (46, 48, 52), seed=41)
sets.cup(p, (9.02, -1.14, F + 0.76), 190, (232, 224, 206), mug=True, seed=42)
prop(1665, 8.98, -0.82, 0, z=F + 0.76, collide=False)

# Clerk's swivel chair tucked behind the desk (1714 front is -y -> facing 90 faces +y NORTH toward desk/hatch!)
prop(1714, 8.32, -1.84, 90, solid_box=((-0.29, -0.32, 0.0), (0.29, 0.28, 0.90)))

# Back-office filing cabinets & towers of banker's boxes (south wall & east wall — keep WIN_W2 y=-2.03..-0.89 100% clear!)
prop(2007, 10.65, -2.74, 90)    # double filing cabinet flat against south wall, facing +y north
prop(2000, 9.75, -2.74, 90)     # single filing cabinet flat against south wall, facing +y north
filing_stack(11.65, -2.55, layers=4, facing=180, seed=51)
filing_stack(11.65, -2.02, layers=3, facing=180, seed=52)
filing_stack(6.28, -2.76, layers=3, facing=90, seed=53)
filing_stack(6.78, -2.76, layers=2, facing=90, seed=54)
prop(2613, 9.38, -0.78, 0)      # wastebin tucked right inside the cage wall, keeping aisle clear!

# ---------------------------------------------------------------------------------------------------- bare fluorescent tubes & ceiling fan
def fluor_tube(x, y, length=1.55, dim=False, seed=60):
    """Bare twin-tube industrial fluorescent ceiling fixture; one yellowed/dim tube simulates flickering."""
    s = sets.Set(p, 'fluor %d' % seed, (x, y, H), 270, seed)
    fm = s.mesh
    # Sheet-metal channel housing mounted tight to ceiling
    fm.box((-length/2, -0.11, -0.055), (length/2, 0.11, 0.0), STEEL, (218, 220, 214))
    for ex in (-length/2 + 0.02, length/2 - 0.04):
        fm.box((ex, -0.115, -0.10), (ex + 0.025, 0.115, -0.055), STEEL, (194, 196, 190))
    # Two bare glowing tubes (one dim/amber if flickering fixture!)
    c1 = (248, 250, 240)
    c2 = (168, 162, 118) if dim else (246, 248, 236)
    l2 = 0.55 if dim else 1.55
    fm.box((-length/2 + 0.04, -0.072, -0.105), (length/2 - 0.04, -0.032, -0.065), PAINT_T, c1, light=1.55)
    fm.box((-length/2 + 0.04, 0.032, -0.105), (length/2 - 0.04, 0.072, -0.065), PAINT_T, c2, light=l2)
    fm.make()


fluor_tube(8.95, 6.75, dim=True, seed=61)      # north lobby fixture — flickering yellowed rear tube
fluor_tube(8.95, 1.95, dim=False, seed=62)     # lobby entrance / hatch fixture
fluor_tube(8.95, -1.60, dim=False, seed=63)    # cashier's cage work light

# Ceiling fan: stationary downrod + canopy, separate turning blades model rotated by moving.turn (24 hours!)
FAN_X, FAN_Y = 8.95, 4.35
FAN_Z = H - 0.36
fstat = sets.Set(p, 'fan mount', (FAN_X, FAN_Y, H), 270, 64)
fstat.mesh.rod((0, 0, -0.08), (0, 0, 0.0), 0.11, STEEL, (62, 54, 46), sides=10)
fstat.mesh.rod((0, 0, -0.34), (0, 0, -0.08), 0.018, STEEL, (82, 74, 62), sides=8)
fstat.mesh.make()

fv, ft, fmat, fuv, fn = [], [], [], [], []
def add_box_mesh(lo, hi, mat_idx):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    base = len(fv)
    pts = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    quads = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,4,7,3),(1,2,6,5)]
    norms = [(0,0,-1),(0,0,1),(0,-1,0),(0,1,0),(-1,0,0),(1,0,0)]
    for qd, nm in zip(quads, norms):
        b = len(fv)
        fv.extend([pts[i] for i in qd])
        fuv.extend([(0,0),(1,0),(1,1),(0,1)])
        fn.extend([nm]*4)
        ft.extend([(b,b+1,b+2),(b,b+2,b+3)])
        fmat.extend([mat_idx, mat_idx])

add_box_mesh((-0.14, -0.14, -0.05), (0.14, 0.14, 0.05), 0)  # motor housing
for k in range(4):
    a = k * math.pi / 2.0
    ca, sa = math.cos(a), math.sin(a)
    corners = [(-0.07, 0.14), (0.07, 0.14), (0.085, 0.66), (-0.085, 0.66)]
    for z_off, nm in ((-0.012, (0,0,-1)), (0.0, (0,0,1))):
        b = len(fv)
        for u, r in corners:
            fv.append((u*ca - r*sa, u*sa + r*ca, z_off))
            fuv.append((0.5, 0.5))
            fn.append(nm)
        if z_off < 0:
            ft.extend([(b,b+2,b+1),(b,b+3,b+2)])
        else:
            ft.extend([(b,b+1,b+2),(b,b+2,b+3)])
        fmat.extend([1, 1])

fday = np.full((len(fv), 4), 255, np.uint8)
fmats = [dff.material(PAINT_T, (72, 62, 50, 255), (1, 0, 1)), dff.material(PAINT_T, (112, 82, 52, 255), (1, 0, 1))]
fan_part = dff.Part(np.array(fv, float), np.array(ft, int), np.array(fmat, int), fmats, np.array(fuv, float), np.array(fn, float), fday, fday)
fan_blades = p.make([fan_part], (FAN_X, FAN_Y, FAN_Z), name='bb_fanblades')
moving.turn(p, fan_blades, 'z', 140, hours=(0, 24))

# ---------------------------------------------------------------------------------------------------- wanted boards, signs, clock, calendar
hang(X1 - 0.005, 3.70, F + 1.88, 180, WANTED_1, 1.92, 0.96, 'wanted_east')
hang(X0 + 0.005, 4.55, F + 1.82, 0, WANTED_2, 1.72, 0.86, 'wanted_west')
hang(X1 - 0.005, 5.75, F + 2.02, 180, 'bb_rules', 0.68, 0.68, 'rules')
hang(X1 - 0.005, 8.52, F + 1.75, 180, 'bb_rates', 0.64, 0.64, 'rates', tilt=-1.5)
hang(9.85, Y1 - 0.005, F + 1.85, 270, 'bb_24h', 0.88, 0.44, '24h_north')
hang(hcx, CY + 0.05, F + 2.06, 90, 'bb_hatch_sign', 0.76, 0.19, 'hatch_sign')
hang((CAGE_DOOR_X[0] + CAGE_DOOR_X[1]) / 2, CY + 0.12, F + 2.34, 90, 'bb_staff_sign', 0.56, 0.28, 'staff_sign')
hang(X0 + 0.005, 2.26, F + 1.68, 0, CAL_T, 0.52, 0.52, 'calendar')
hang(10.55, CY + 0.12, F + 2.52, 90, CLOCK_T, 0.44, 0.44, 'clock')

# ---------------------------------------------------------------------------------------------------- people (clerk + 3 locals waiting/arguing)
# Clerk stands behind the desk (facing +y north toward the till keys, PC screen, telephone, and cashier's hatch!)
CLERK = (8.32, -1.78)
PAY = (8.16, 0.75)
NODES = [
    (1.8, 10.6),          # 1: courtyard mouth on north sidewalk (Outside=1, clear straight legs to both exits!)
    (2.0, 1.20),          # 2: courtyard middle
    (5.1, 1.20),          # 3: doorstep outside front door
    (6.95, 1.20),         # 4: inside entrance
    (7.65, 1.20),         # 5: lobby south-center
    (8.16, 0.75),         # 6: cashier's hatch (PAY)
    (9.10, 3.00),         # 7: center waiting lobby
    (10.05, 4.40),        # 8: facing plastic chairs
    (9.60, 6.20),         # 9: north waiting area
]
LINKS = '1-2,2-3,3-4,4-5,5-6,5-7,7-8,7-9,8-9'
# Exits tucked out of sight behind the solid walls east & west along the sidewalk (< 25 m from Node 1!)
EXITS = [(16.5, 10.8), (-19.5, 10.8)]
SPOTS = [(6, 180), (8, 270), (9, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.BailBondsLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.BailBondsLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,50
Clerk=147, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=6, %.0f
''' % (box, ANGLE % 360, node(8.90, 4.00), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

CROWD = [
    # Tired man waiting on the east-wall plastic chair row (facing west -x = 90 in GTA SA heading)
    (222, (11.18, 3.42), 90, 'PED, SEAT_idle'),
    # Two stressed locals arguing in the west-center lobby (clear of all customer walk legs!)
    (233, (7.05, 3.65), 0, 'PED, IDLE_chat'),
    (101, (7.05, 4.55), 180, 'PED, IDLE_chat'),
]
p.ini += '\n[Crowd.BailBondsLS]\nRadius=45\nCenter=%s\n' % node(8.90, 4.00) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(3.50, 1.20, F + 0.4)
# Clear door openings reported 3 cm inside leaf edges so 0.95 x 2.10 doors overlap frame by 3 cm all round
p.opening((5.633, DOOR_OPEN[0] + 0.03, F), (X0, DOOR_OPEN[1] - 0.03, DOOR_OPEN[2] - 0.03), axis=0)
# Transom glazing above the entrance door is a real glass window opening too
p.opening((5.633, DOOR_OPEN[0] + 0.03, DOOR_OPEN[2] + 0.06), (X0, DOOR_OPEN[1] - 0.03, DOOR_RAW[3] - 0.07), axis=0)
p.opening((CAGE_DOOR_X[0] + 0.03, CY - 0.12, F), (CAGE_DOOR_X[1] - 0.03, CY + 0.12, F + 2.07), axis=1)
p.opening((WIN_N[0], Y1, WIN_N[2]), (WIN_N[1], 9.094, WIN_N[3]), axis=1)
p.opening((5.766, WIN_W1[0], WIN_W1[2]), (X0, WIN_W1[1], WIN_W1[3]), axis=0)
p.opening((5.633, WIN_W2[0], WIN_W2[2]), (X0, WIN_W2[1], WIN_W2[3]), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (6.95, 1.20),
    'cashier hatch': PAY,
    'staff door lobby': (11.05, 0.72),
    'staff door inside': (11.05, -0.92),
    'behind desk': (9.65, -1.95),
    'back office window': (6.75, -1.45),
    'east chairs front': (10.55, 3.70),
    'north chairs front': (10.20, 7.65),
    'payphone': (6.75, 2.95),
    'water cooler': (6.75, 7.80),
    'street window inside': (7.95, 7.90),
    'form ledge': (6.75, 7.60),
}.items()}

EYES = [local(*q) for q in (
    (6.95, 1.20, F + 1.65), (8.16, 0.90, F + 1.65), (8.95, 3.80, F + 1.65),
    (7.40, 6.20, F + 1.65), (9.80, 6.40, F + 1.65), (10.50, 2.20, F + 1.65),
    (11.05, -0.92, F + 1.65), (8.32, -1.95, F + 1.65), (6.75, -1.45, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=74, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((2.2, 18.0, F + 1.85), (7.6, 4.5, F + 1.55), (1280, 800), 66)
    front.save(os.path.join(folder, 'front.png'))
    above = look((8.95, 2.85, 13.5), (8.95, 2.88, F), (1280, 800), 56, cut=B.position[2] - 0.55)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((7.15, 6.40, F + 1.68), (9.10, -0.80, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((6.35, 1.15, F + 1.68), (11.20, 4.20, F + 1.35), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    cage_view = look((10.95, -2.55, F + 1.65), (7.45, -1.00, F + 1.25), (1280, 800), 80)
    cage_view.save(os.path.join(folder, 'cage.png'))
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
