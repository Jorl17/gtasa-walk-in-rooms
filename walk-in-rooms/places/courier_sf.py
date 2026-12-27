"""Fogline Couriers in San Fierro: the south mint-green shop unit of smallshop_10_sfs08 (Haight-style streetfront).

A gritty, used 1992 bicycle courier dispatch office with raw weathered brick walls, bare concrete ribbed ceiling,
twin fluorescent tube lamps, six detailed steel-frame bicycles hanging from overhead beams, a dispatcher's radio desk
with CB transceiver, coiled handset, ledger, cash box, and desk lamp, a large framed San Fierro city map studded with
coloured push-pins and route strings, hanging time sheets and punch clock, a free-standing bike repair stand holding a
half-stripped road bike, a steel-and-timber workbench with vise, toolbox, and spare wheels, a sagging courier sofa
around a crate coffee table, sticker-bombed lockers, and a red ready-to-ride courier bike inside the front window.

The wide glass street door and all five recessed storefront windows are real and cut cleanly to match smallshop_10_sfs08.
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

p = Place('CourierSF', 'smallshop_10_sfs08', (-2276, -15), 102120, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of smallshop_10_sfs08 (axis-aligned, rows == I):
# South mint-green unit (ws_ed_shop12): y = -11.023 to +1.414, front fascia x = 6.555, ground/sidewalk flat at z = -5.977.
F, H = -5.92, -2.15                # 5.7 cm above flat sidewalk -5.977 (>= 4 cm everywhere); 3.77 m loft ceiling
X0, X1 = -1.20, 5.70               # inner faces of west back wall and east front wall (6.90 m deep)
Y0, Y1 = -10.80, 1.20              # inner faces of south and north brick walls (12.00 m wide)

# Exact recessed doorway & window bays measured from smallshop_10_sfs08 (ws_ed_shop12):
DOOR_RAW = (-6.539, -4.828)        # 1.711 m wide recess at x = 5.727..6.555, soffit at z = -2.992
DOOR_C = (DOOR_RAW[0] + DOOR_RAW[1]) / 2  # -5.6835
DOOR_W = 1.50                      # sets.doors 'shop' clear glass door is 1.50 x 2.42 m
DOOR_H = 2.42
DOOR_TOP = F + DOOR_H              # -3.50
DOOR_Y0, DOOR_Y1 = DOOR_C - DOOR_W / 2, DOOR_C + DOOR_W / 2
HEAD = -2.992                      # exact storefront soffit
SILL = F + 0.18                    # -5.74 low storefront bulkhead sill
GLASS_X = 6.062                    # exact recessed glass plane of ws_ed_shop12
WINDOWS = (
    (-10.469, -8.852),             # W1: south lounge window (1.62 m)
    (-8.281, -6.805),              # W2: south-of-door window (1.48 m)
    (-4.578, -3.016),              # W3: north-of-door window (1.56 m)
    (-2.438, -1.242),              # W4: display bike window (1.20 m)
    (-0.703, 0.898),               # W5: repair bay window (1.60 m)
)

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', border_w=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        bw = border_w or max(3, h // 28)
        d.rectangle((bw // 2, bw // 2, w - 1 - bw // 2, h - 1 - bw // 2), outline=border, width=bw)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (238, 230, 206)
FOREST = (30, 58, 48)              # matches the mint-green Victorian bay windows above
GOLD = (224, 178, 68)
RUST = (162, 62, 42)
INK = (34, 32, 30)
STEEL_COL = (62, 66, 70)
DARK_FRAME = (46, 50, 54)
CHALK_BG = (32, 38, 36)
CHALK_TXT = (232, 230, 218)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Raw weathered San Fierro red-brown brick (floor-to-ceiling, 256x256 seamless)
rng_b = np.random.RandomState(401)
brick = Image.new('RGB', (256, 256), (118, 110, 100))  # dusty grey mortar
db = ImageDraw.Draw(brick)
for row in range(16):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 9):
        x0 = col * 32 + off
        tone = rng_b.randint(-22, 18)
        r = int(np.clip(132 + tone + rng_b.randint(-10, 14), 60, 180))
        g = int(np.clip(68 + tone * 0.65 + rng_b.randint(-6, 8), 38, 115))
        b = int(np.clip(54 + tone * 0.55 + rng_b.randint(-6, 8), 32, 95))
        db.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=(r, g, b))
        if rng_b.rand() < 0.22:
            # subtle weathered soot/chip corner
            db.rectangle((x0 + 2, y0 + 11, x0 + rng_b.randint(10, 28), y0 + 14),
                         fill=(max(30, r - 28), max(25, g - 18), max(22, b - 14)))
b_arr = np.asarray(brick, float) + rng_b.normal(0, 5.5, (256, 256, 1))
BRICK_T = p.texture('fc_brick', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# Worn, scuffed industrial concrete floor (NOT checked, NOT dirt-rug)
rng_c = np.random.RandomState(402)
conc = np.full((256, 256, 3), (112, 110, 106), dtype=float)
# Broad mottled trowel variation (tileable via wrapped sin/cos harmonics)
yy, xx = np.mgrid[0:256, 0:256] / 256.0 * (2 * math.pi)
mottle = (7.5 * np.sin(xx * 2 + 0.5) * np.cos(yy * 2 - 0.3)
          + 5.5 * np.sin(xx * 3 - yy * 2 + 1.1)
          + 4.0 * np.cos(xx * 5 + yy * 3))
conc += mottle[..., None]
conc += rng_c.normal(0, 4.5, (256, 256, 1))
# Expansion joint lines
for g in (0, 128):
    conc[g:g + 2, :, :] -= 22
    conc[:, g:g + 2, :] -= 22
CONC_T = p.texture('fc_conc', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# Flat paint helper (for trim, painted steel, cabinets)
paint_arr = np.random.RandomState(403).normal(232, 3.5, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('fc_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Dark worn walnut / workbench timber
rng_w = np.random.RandomState(404)
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (138, 102, 68)
for row in range(0, 128, 16):
    wood_arr[row:row + 16] += rng_w.uniform(-12, 12)
    wood_arr[row:row + 1] -= 34
wood_arr += rng_w.normal(0, 4.5, (128, 128, 1))
WOOD_T = p.texture('fc_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed black rubber doormat
mat = Image.new('RGB', (64, 64), (56, 58, 60))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(30, 32, 34))
MAT_T = p.texture('fc_mat', mat, plain=True)

# Grease-stained rubber work mat (under bike repair stand)
rmat = Image.new('RGB', (128, 128), (44, 46, 48))
dr = ImageDraw.Draw(rmat)
dr.rectangle((4, 4, 123, 123), outline=(74, 76, 78), width=3)
dr.ellipse((34, 42, 92, 86), fill=(32, 32, 30))
dr.ellipse((50, 22, 82, 50), fill=(36, 35, 33))
RMAT_T = p.texture('fc_rmat', rmat, plain=True)

# Exterior fascia sign (dark forest green & racing gold matching the mint bay windows)
ext_s = Image.new('RGB', (1024, 256), FOREST)
de = ImageDraw.Draw(ext_s)
de.rectangle((8, 8, 1015, 247), outline=GOLD, width=8)
de.rectangle((22, 22, 1001, 233), outline=CREAM, width=3)
# Stylised small spoked wheel emblem on left and right
for cx in (104, 920):
    de.ellipse((cx - 56, 128 - 56, cx + 56, 128 + 56), outline=GOLD, width=6)
    de.ellipse((cx - 9, 128 - 9, cx + 9, 128 + 9), fill=CREAM)
    for k in range(8):
        a = k * math.pi / 4
        de.line((cx, 128, cx + 54 * math.cos(a), 128 + 54 * math.sin(a)), fill=CREAM, width=2)
de.text((512, 92), 'FOGLINE COURIERS', font=font(72, 'arialbd'), fill=CREAM, anchor='mm')
de.text((512, 182), 'SAN FIERRO  -  BICYCLE DISPATCH  -  EST. 1986', font=font(30, 'arialbd'), fill=GOLD, anchor='mm')
EXT_T = p.texture('fc_ext', ext_s)

# Front stencil panel for the dispatch desk facing the door
desk_s = Image.new('RGB', (512, 128), FOREST)
dds = ImageDraw.Draw(desk_s)
dds.rectangle((6, 6, 505, 121), outline=GOLD, width=4)
dds.text((256, 52), 'FOGLINE DISPATCH', font=font(42, 'arialbd'), fill=CREAM, anchor='mm')
dds.text((256, 94), 'CHECK IN  -  RADIO CH. 4  -  RUSH PICKUPS', font=font(18, 'arialbd'), fill=GOLD, anchor='mm')
DESK_FRONT_T = p.texture('fc_deskf', desk_s)

# Racing number plate texture for courier locker door
num_s = Image.new('RGB', (128, 128), (232, 224, 198))
dn = ImageDraw.Draw(num_s)
dn.rectangle((6, 6, 121, 121), outline=INK, width=6)
dn.rectangle((12, 12, 115, 36), fill=RUST)
dn.text((64, 24), 'SF MESS', font=font(16, 'arialbd'), fill=CREAM, anchor='mm')
dn.text((64, 80), '42', font=font(64, 'arialbd'), fill=INK, anchor='mm')
NUM_T = p.texture('fc_num', num_s)

# Window hours sign
sign('fc_hours', (256, 256), CREAM, [
    (0.16, 'FOGLINE', .16, FOREST),
    (0.32, 'COURIERS', .13, RUST),
    (0.50, 'Mon - Sat  7 - 7', .11, INK),
    (0.65, 'Rush Dispatch', .10, FOREST),
    (0.80, 'Roll bikes in', .09, INK),
], border=FOREST, face='arialbd')

# Hand-lettered chalkboard (call signs, rates, one understated 1992 joke)
chalk = Image.new('RGB', (512, 256), CHALK_BG)
dc = ImageDraw.Draw(chalk)
dc.rectangle((6, 6, 505, 249), outline=(122, 86, 52), width=6)
dc.text((256, 30), 'DISPATCH BOARD  -  CH. 4', font=font(22, 'arialbd'), fill=GOLD, anchor='mm')
dc.line((28, 48, 484, 48), fill=(150, 158, 148), width=2)
rows_l = [
    ('UNIT 1 : MARCO', 'DOWNTOWN', (236, 232, 214)),
    ('UNIT 2 : TESS', 'HASHBURY / QUEENS', (236, 232, 214)),
    ('UNIT 3 : DEAN', 'PIER / DOCKS', (236, 232, 214)),
    ('UNIT 4 : RITA', 'FINANCIAL', (236, 232, 214)),
]
for i, (who, area, col) in enumerate(rows_l):
    y = 70 + i * 26
    dc.text((34, y), who, font=font(17, 'arialbd'), fill=col, anchor='lm')
    dc.text((478, y), area, font=font(15, 'arialbd'), fill=(168, 216, 186), anchor='rm')
dc.line((28, 174, 484, 174), fill=(150, 158, 148), width=2)
dc.text((34, 196), 'RUSH: $8   FLAT: $5   WAIT: $1/MIN', font=font(15, 'arialbd'), fill=CHALK_TXT, anchor='lm')
dc.text((256, 226), 'RECORD: Chinatown Hill 4m12s  (Don - no chain)', font=font(14, 'arialbd'), fill=(238, 174, 118), anchor='mm')
CHALK_T = p.texture('fc_chalk', chalk)

# Sticker-bomb collage for courier lockers & corkboard (original 1992 SF messenger decals, zero real brands)
stk = Image.new('RGB', (256, 256), (92, 98, 102))
ds = ImageDraw.Draw(stk)
decals = [
    ((12, 12, 124, 62), (218, 62, 46), CREAM, 'NO BRAKES'),
    ((136, 18, 246, 68), (232, 186, 52), INK, 'FIXED 92'),
    ((18, 76, 116, 122), (42, 108, 146), CREAM, 'BAY FOG'),
    ((126, 80, 242, 132), (34, 34, 38), GOLD, 'HILLBOMB'),
    ((14, 138, 132, 186), (52, 128, 78), CREAM, 'CHAINRING'),
    ((140, 144, 244, 192), (186, 72, 112), CREAM, 'SPROCKET'),
    ((22, 198, 128, 244), (240, 234, 216), RUST, 'MARKET ST'),
    ((138, 200, 242, 244), FOREST, GOLD, 'FOGLINE'),
]
for box_r, bg, fg, label in decals:
    ds.rectangle(box_r, fill=bg, outline=(244, 240, 228), width=2)
    cx, cy = (box_r[0] + box_r[2]) // 2, (box_r[1] + box_r[3]) // 2
    ds.text((cx, cy), label, font=font(16, 'arialbd'), fill=fg, anchor='mm')
STICKERS_T = p.texture('fc_stickers', stk)

# Alleycat flyer / corkboard
flyer = Image.new('RGB', (256, 256), (236, 214, 116))
df = ImageDraw.Draw(flyer)
df.rectangle((8, 8, 247, 247), outline=INK, width=5)
df.rectangle((16, 16, 239, 74), fill=INK)
df.text((128, 34), 'MIDNIGHT', font=font(24, 'arialbd'), fill=(236, 214, 116), anchor='mm')
df.text((128, 60), 'ALLEYCAT', font=font(20, 'arialbd'), fill=CREAM, anchor='mm')
df.text((128, 102), 'FRIDAY 11 PM', font=font(20, 'arialbd'), fill=RUST, anchor='mm')
df.text((128, 132), 'PIER 69 TO', font=font(16, 'arialbd'), fill=INK, anchor='mm')
df.text((128, 154), 'OCEAN FLATS', font=font(16, 'arialbd'), fill=INK, anchor='mm')
df.line((36, 176, 220, 176), fill=INK, width=3)
df.text((128, 198), '5 CHECKPOINTS', font=font(15, 'arialbd'), fill=INK, anchor='mm')
df.text((128, 220), 'NO MAPS  -  $5 IN', font=font(14, 'arialbd'), fill=RUST, anchor='mm')
df.text((128, 238), 'SAN FIERRO 1992', font=font(11, 'arialbd'), fill=INK, anchor='mm')
FLYER_T = p.texture('fc_flyer', flyer)

# Clean 1992 wall calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dcl = ImageDraw.Draw(cal)
dcl.rectangle((0, 0, 255, 72), fill=FOREST)
dcl.text((128, 28), 'FOGLINE COURIERS', font=font(19, 'arialbd'), fill=CREAM, anchor='mm')
dcl.text((128, 54), 'SEPTEMBER 1992', font=font(17, 'arialbd'), fill=GOLD, anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dcl.text((22 + i * 35, 90), ch, font=font(14, 'arialbd'), fill=RUST if i == 0 else FOREST, anchor='mm')
dcl.line((10, 103, 246, 103), fill=(176, 170, 158), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 2:  # Sept 1, 1992 was Tuesday
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 120 + r * 22
        if day == 18:
            dcl.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RUST, width=2)
        dcl.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dcl.rectangle((2, 2, 253, 253), outline=DARK_FRAME, width=4)
CAL_T = p.texture('fc_calendar', cal)

# Lined route time sheet texture (for wall clipboards & desk papers)
ts = Image.new('RGB', (128, 256), (240, 232, 208))
dt = ImageDraw.Draw(ts)
dt.rectangle((0, 0, 127, 32), fill=FOREST)
dt.text((64, 16), 'TIME SHEET', font=font(14, 'arialbd'), fill=CREAM, anchor='mm')
for y in range(46, 244, 18):
    dt.line((10, y, 118, y), fill=(140, 156, 172), width=1)
for x in (34, 86):
    dt.line((x, 34, x, 244), fill=(198, 132, 132), width=1)
dt.text((22, 55), '7:10', font=font(9, 'arialbd'), fill=INK, anchor='mm')
dt.text((60, 55), 'PIER 69', font=font(9, 'arialbd'), fill=INK, anchor='mm')
dt.text((22, 73), '7:45', font=font(9, 'arialbd'), fill=INK, anchor='mm')
dt.text((60, 73), 'CHINATN', font=font(9, 'arialbd'), fill=INK, anchor='mm')
dt.text((22, 91), '8:18', font=font(9, 'arialbd'), fill=INK, anchor='mm')
dt.text((60, 91), 'DOWNTN', font=font(9, 'arialbd'), fill=INK, anchor='mm')
SHEET_T = p.texture('fc_sheet', ts)

# CB / Dispatch radio base station faceplate
rad = Image.new('RGB', (256, 128), (38, 42, 44))
drd = ImageDraw.Draw(rad)
drd.rectangle((6, 6, 249, 121), outline=(92, 96, 100), width=3)
# Speaker grille slots on left
for y in range(22, 106, 8):
    drd.rectangle((18, y, 104, y + 4), fill=(18, 20, 22))
# Glowing green amber frequency window
drd.rectangle((120, 20, 234, 58), fill=(22, 48, 30), outline=(88, 92, 94), width=2)
drd.text((177, 39), 'CH 04   27.005', font=font(16, 'arialbd'), fill=(120, 238, 118), anchor='mm')
# Knobs & toggle switches
for kx in (136, 176, 216):
    drd.ellipse((kx - 13, 72, kx + 13, 98), fill=(76, 80, 84), outline=(18, 20, 22), width=2)
    drd.line((kx, 85, kx + 5, 74), fill=CREAM, width=2)
RADIO_T = p.texture('fc_radio', rad)

# Corkboard background texture (warm tan cork)
rng_k = np.random.RandomState(405)
cork = np.full((128, 128, 3), (176, 134, 88), dtype=float) + rng_k.normal(0, 14, (128, 128, 1))
CORK_T = p.texture('fc_cork', Image.fromarray(np.clip(cork, 0, 255).astype(np.uint8)), plain=True)

# San Fierro real city map with subtle warm tint for the dispatch wall
sf_map_img = pictures.state_map((-2950, -1050), (-1550, 1450), (512, 512))
MAP_T = p.texture('fc_sfmap', sf_map_img)

# Pegboard texture for bike repair wall
peg = Image.new('RGB', (128, 128), (186, 170, 136))
dp = ImageDraw.Draw(peg)
for px in range(8, 128, 16):
    for py in range(8, 128, 16):
        dp.ellipse((px - 2, py - 2, px + 2, py + 2), fill=(76, 66, 52))
PEGBOARD_T = p.texture('fc_peg', peg, plain=True)

# Cardboard parcel texture
cb_arr = np.full((128, 128, 3), (178, 142, 96), dtype=float) + np.random.RandomState(406).normal(0, 6, (128, 128, 1))
cb_img = Image.fromarray(np.clip(cb_arr, 0, 255).astype(np.uint8))
dcb = ImageDraw.Draw(cb_img)
dcb.rectangle((0, 56, 127, 72), fill=(208, 184, 134))  # packing tape stripe
dcb.rectangle((14, 16, 60, 42), fill=(238, 234, 224), outline=(90, 82, 70), width=1)  # shipping label
PARCEL_T = p.texture('fc_parcel', cb_img, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def brick_wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, BRICK_T, (242, 232, 224), tile=1.55)
            z = max(z, g1)
    # Dark rubber/steel industrial skirting board along floor (skipping doorway!)
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.06 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.022 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.11)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.11))
            m.box(low, high, PAINT, DARK_FRAME)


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


# Floor + threshold extending right through recessed doorway to sidewalk plane
flat(X0, Y0, X1, Y1, F, True, CONC_T, 2.2)
flat(X1, DOOR_RAW[0], 6.56, DOOR_RAW[1], F, True, CONC_T, 2.2)
# Thick solid floor slab down below ground so nothing clips underneath
m.solid((X0 - 0.10, Y0 - 0.10, F - 0.12), (X1 + 0.88, Y1 + 0.10, F))

east_holes = [(DOOR_RAW[0], DOOR_RAW[1], F, HEAD)] + [(a, b, SILL, HEAD) for a, b in WINDOWS]
brick_wall(0, X1, Y0, Y1, -1, east_holes)
brick_wall(0, X0, Y0, Y1, 1)
brick_wall(1, Y0, X0, X1, 1)
brick_wall(1, Y1, X0, X1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)

# Exposed steel conduit pipes tucked neatly in corners & behind shelves (never crossing chalkboard!)
for cy in (-10.62, -1.55):
    m.rod((X0 + 0.04, cy, F + 0.12), (X0 + 0.04, cy, H - 0.05), 0.018, STEEL, (54, 58, 62), sides=5)
m.rod((X0 + 0.04, Y0 + 0.15, H - 0.20), (X0 + 0.04, Y1 - 0.15, H - 0.20), 0.02, STEEL, (54, 58, 62), sides=5)
m.rod((X0 + 0.04, Y1 - 0.04, H - 0.34), (X1 - 0.10, Y1 - 0.04, H - 0.34), 0.02, STEEL, (54, 58, 62), sides=5)
m.box((X0 + 0.01, -10.70, F + 1.35), (X0 + 0.08, -10.54, F + 1.52), STEEL, (58, 62, 66))  # junction box
m.make()

# Bare concrete ribbed ceiling with exposed duct and pipes (NOT gun_ceiling1128!)
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='concrete', colour=(214, 212, 206), seed=12)

# ---------------------------------------------------------------------------------------------------- windows, door & fascia sign
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

for a, b in WINDOWS:
    # Dark steel window frame & transom bar matching storefront proportions
    for z0, z1 in ((SILL, SILL + 0.045), (HEAD - 0.053, HEAD - 0.004), (HEAD - 0.56, HEAD - 0.52)):
        frames.mesh.box((GLASS_X - 0.04, a, z0), (GLASS_X + 0.04, b, z1), PAINT, DARK_FRAME)
    for u0, u1 in ((a + 0.004, a + 0.048), (b - 0.048, b - 0.004)):
        frames.mesh.box((GLASS_X - 0.04, u0, SILL), (GLASS_X + 0.04, u1, HEAD - 0.004), PAINT, DARK_FRAME)
    # Full-depth solid steel reveal liners connecting interior brick wall (X1) seamlessly to outer frame (GLASS_X)
    frames.mesh.box((X1 - 0.01, a, SILL - 0.045), (GLASS_X + 0.05, b, SILL + 0.005), PAINT, (42, 46, 50))
    frames.mesh.box((X1 - 0.01, a, F + 0.008), (GLASS_X + 0.02, b, SILL - 0.045), PAINT, (36, 40, 44), solid=True)
    frames.mesh.box((X1 - 0.01, a, HEAD - 0.045), (GLASS_X + 0.05, b, HEAD - 0.004), PAINT, (42, 46, 50))
    frames.mesh.box((X1 - 0.01, a + 0.004, SILL), (GLASS_X + 0.04, a + 0.024, HEAD - 0.004), PAINT, (42, 46, 50))
    frames.mesh.box((X1 - 0.01, b - 0.024, SILL), (GLASS_X + 0.04, b - 0.004, HEAD - 0.004), PAINT, (42, 46, 50))
    # Clear see-through glass pane
    glass.mesh.face([(GLASS_X, a, SILL), (GLASS_X, b, SILL), (GLASS_X, b, HEAD - 0.004), (GLASS_X, a, HEAD - 0.004)],
                    (-1, 0, 0), 'a51_glass', (215, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((GLASS_X - 0.02, a, SILL), (GLASS_X + 0.02, b, HEAD - 0.004))

# Door jambs & transom above the 1.50 x 2.42 m clear glass shop door (seals DOOR_RAW completely!)
frames.mesh.box((X1 - 0.01, DOOR_RAW[0] - 0.002, F + 0.004), (6.265, DOOR_Y0 + 0.005, HEAD - 0.004), PAINT, DARK_FRAME, solid=True)
frames.mesh.box((X1 - 0.01, DOOR_Y1 - 0.005, F + 0.004), (6.265, DOOR_RAW[1] + 0.002, HEAD - 0.004), PAINT, DARK_FRAME, solid=True)
frames.mesh.box((X1 - 0.01, DOOR_Y0, DOOR_TOP), (6.265, DOOR_Y1, DOOR_TOP + 0.045), PAINT, DARK_FRAME, solid=True)
# Interior reveal liner connecting X1 to door frame
frames.mesh.box((X1 - 0.01, DOOR_RAW[0] - 0.002, HEAD - 0.045), (6.265, DOOR_RAW[1] + 0.002, HEAD - 0.004), PAINT, DARK_FRAME)
# Clear transom window pane above the shop door
glass.mesh.face([(5.96, DOOR_Y0, DOOR_TOP + 0.045), (5.96, DOOR_Y1, DOOR_TOP + 0.045),
                 (5.96, DOOR_Y1, HEAD - 0.004), (5.96, DOOR_Y0, HEAD - 0.004)],
                (-1, 0, 0), 'a51_glass', (215, 224, 228), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((5.94, DOOR_Y0, DOOR_TOP + 0.045), (5.98, DOOR_Y1, HEAD - 0.004))

frames.mesh.make()
glass.mesh.make(glass=True)

# Wide 1.50 m x 2.42 m clear glass shop door (swings cleanly >= 85° both ways!)
front_door = p.door('shop', (5.96, DOOR_Y0, F), 90)

# Exterior fascia sign mounted on the empty grey fascia panel beneath the existing spotlights
_sw, _sh, _sd = 7.40, 1.06, 0.04
_sv = np.array([
    [0.005, -_sw / 2, 0.0], [0.005, _sw / 2, 0.0], [0.005, _sw / 2, _sh], [0.005, -_sw / 2, _sh],
    [_sd, -_sw / 2, 0.0], [_sd, _sw / 2, 0.0], [_sd, _sw / 2, _sh], [_sd, -_sw / 2, _sh],
], float)
_st = np.array([[4, 5, 6], [4, 6, 7], [0, 3, 2], [0, 2, 1], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('fc_ext', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FOREST, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (6.56, DOOR_C + 0.45, -2.84))

# ---------------------------------------------------------------------------------------------------- cut smallshop_10_sfs08
parts = []
ROOM = ((X0 - 0.02, Y0 - 0.02, -5.975), (X1 + 0.02, Y1 + 0.02, H + 0.04))
# Visual cuts stop just inside the native concrete soffit (HEAD - 0.002) and pillar front (6.26) so B keeps its crisp outer soffit!
vis_holes = [((X1 - 0.02, DOOR_RAW[0] + 0.002, -5.975), (6.26, DOOR_RAW[1] - 0.002, HEAD - 0.002))]
vis_holes += [((X1 - 0.02, a + 0.002, SILL), (6.26, b - 0.002, HEAD - 0.002)) for a, b in WINDOWS]
col_holes = [((X1 - 0.02, DOOR_RAW[0], -6.02), (6.65, DOOR_RAW[1], HEAD + 0.01))]
col_holes += [((X1 - 0.02, a, SILL), (6.65, b, HEAD + 0.01)) for a, b in WINDOWS]

for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=-2275.05, -20.7618, 16.0496')  # occluder overlaps CourierSF room and would hide it in-game

# ---------------------------------------------------------------------------------------------------- craft helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bike_wheel(mesh, cx, cy, cz, r=0.33, axis='y', tire_col=(18, 18, 20), spokes=6):
    """Crisp low-poly steel-rimmed bicycle wheel lying in the plane perpendicular to `axis`."""
    n = 10
    def pt(ang, rad, off=0.0):
        ca, sa = math.cos(ang) * rad, math.sin(ang) * rad
        return (cx + ca, cy + off, cz + sa) if axis == 'y' else (cx + off, cy + ca, cz + sa)
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        mesh.rod(pt(a0, r), pt(a1, r), 0.022, PAINT, tire_col, sides=4)
    # Hub & thin wire spokes
    h0 = (cx, cy - 0.04, cz) if axis == 'y' else (cx - 0.04, cy, cz)
    h1 = (cx, cy + 0.04, cz) if axis == 'y' else (cx + 0.04, cy, cz)
    mesh.rod(h0, h1, 0.018, STEEL, (168, 172, 178), sides=4)
    for k in range(spokes):
        ang = k * 2 * math.pi / spokes
        mesh.rod((cx, cy, cz), pt(ang, r - 0.016), 0.0045, STEEL, (192, 196, 200), sides=3)


def bicycle(mesh, cx, cy, cz, frame_col, saddle_col=(36, 24, 16), tape_col=(18, 18, 20),
            upside_down=False, rear_wheel=True, facing_deg=0.0):
    """Crisp, low-poly 1992 steel-frame road/messenger bicycle centered at (cx, cy, cz) on its bottom bracket."""
    def tr(px, py, pz):
        if upside_down:
            pz = -pz
        a = math.radians(facing_deg)
        ca, sa = math.cos(a), math.sin(a)
        return (cx + px * ca - py * sa, cy + px * sa + py * ca, cz + pz)

    def wheel_world(ox, oz, r=0.33, tire_col=(18, 18, 20)):
        n = 10
        for i in range(n):
            a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            p0 = tr(ox + r * math.cos(a0), 0, oz + r * math.sin(a0))
            p1 = tr(ox + r * math.cos(a1), 0, oz + r * math.sin(a1))
            mesh.rod(p0, p1, 0.023, PAINT, tire_col, sides=4)
        mesh.rod(tr(ox, -0.04, oz), tr(ox, 0.04, oz), 0.018, STEEL, (170, 174, 180), sides=4)
        for k in range(5):
            ang = k * 2 * math.pi / 5
            mesh.rod(tr(ox, 0, oz), tr(ox + (r - 0.016) * math.cos(ang), 0, oz + (r - 0.016) * math.sin(ang)),
                     0.0045, STEEL, (194, 198, 202), sides=3)

    # Frame key joints (bottom bracket at 0,0)
    bb = (0.0, 0.0, 0.0)
    ra = (-0.42, 0.0, 0.07)     # rear axle
    fa = (0.56, 0.0, 0.07)      # front axle
    st = (-0.17, 0.0, 0.56)     # seat cluster
    hb = (0.37, 0.0, 0.44)      # head tube bottom
    ht = (0.34, 0.0, 0.59)      # head tube top
    stem_t = (0.32, 0.0, 0.67)
    stem_f = (0.41, 0.0, 0.68)
    seat_t = (-0.20, 0.0, 0.68)

    # Steel diamond frame tubes (sides=4 looks crisp and cuts tris dramatically!)
    for a, b, rad in (
        (bb, st, 0.020), (bb, hb, 0.021), (st, ht, 0.018), (hb, ht, 0.020),
        (st, (ra[0], -0.052, ra[2]), 0.012), (st, (ra[0], 0.052, ra[2]), 0.012),
        (bb, (ra[0], -0.052, ra[2]), 0.013), (bb, (ra[0], 0.052, ra[2]), 0.013),
        (hb, (fa[0], -0.044, fa[2]), 0.014), (hb, (fa[0], 0.044, fa[2]), 0.014),
    ):
        mesh.rod(tr(*a), tr(*b), rad, PAINT, frame_col, sides=4)

    # Chrome stem, seatpost, saddle, drop handlebars, chainring & cranks
    mesh.rod(tr(*ht), tr(*stem_t), 0.014, STEEL, (194, 198, 204), sides=4)
    mesh.rod(tr(*stem_t), tr(*stem_f), 0.013, STEEL, (194, 198, 204), sides=4)
    mesh.rod(tr(stem_f[0], -0.20, stem_f[2]), tr(stem_f[0], 0.20, stem_f[2]), 0.015, PAINT, tape_col, sides=4)
    for side in (-0.20, 0.20):
        mesh.rod(tr(stem_f[0], side, stem_f[2]), tr(stem_f[0] + 0.08, side, stem_f[2] - 0.05), 0.014, PAINT, tape_col, sides=3)
        mesh.rod(tr(stem_f[0] + 0.08, side, stem_f[2] - 0.05), tr(stem_f[0] + 0.01, side, stem_f[2] - 0.13), 0.014, PAINT, tape_col, sides=3)
    mesh.rod(tr(*st), tr(*seat_t), 0.015, STEEL, (194, 198, 204), sides=4)
    mesh.rod(tr(seat_t[0] - 0.12, 0, seat_t[2]), tr(seat_t[0] + 0.12, 0, seat_t[2]), 0.036, PAINT, saddle_col, sides=5)
    # Chainring & crank
    mesh.rod(tr(0, -0.05, 0), tr(0, -0.03, 0), 0.092, STEEL, (148, 152, 158), sides=6)
    mesh.rod(tr(0, -0.06, 0), tr(0.11, -0.06, -0.10), 0.011, STEEL, (186, 190, 196), sides=3)
    mesh.rod(tr(0.11, -0.06, -0.10), tr(0.11, -0.13, -0.10), 0.016, PAINT, (20, 20, 22), sides=3)

    wheel_world(fa[0], fa[2])
    if rear_wheel:
        wheel_world(ra[0], ra[2])


# ---------------------------------------------------------------------------------------------------- overhead beams & 6 hanging bicycles
rack = sets.Set(p, 'overhead bikes', (0, 0, 0), 270, 88)
rm = rack.mesh
BEAM_Z = H - 0.24  # -2.39 (raised cleanly near ceiling ribs!)
for bx in (1.75, 3.65):
    rm.box((bx - 0.045, -9.65, BEAM_Z - 0.045), (bx + 0.045, 0.25, BEAM_Z + 0.045), STEEL, (38, 42, 46))
    for hy in (-9.2, -6.2, -3.2, -0.2):
        rm.rod((bx, hy, BEAM_Z + 0.045), (bx, hy, H), 0.012, STEEL, (54, 58, 62), sides=4)

hanging_specs = [
    (1.75, -8.55, (142, 22, 24), (48, 30, 18), (192, 146, 28), 90),     # deep crimson track bike
    (1.75, -6.10, (22, 86, 86), (56, 36, 20), (22, 22, 24), 90),        # rich teal road bike
    (1.75, -3.65, (20, 22, 26), (34, 34, 36), (182, 58, 22), 90),       # matte black fixie
    (3.65, -8.25, (168, 118, 20), (42, 26, 16), (22, 22, 24), 90),      # mustard commuter
    (3.65, -3.25, (22, 48, 118), (28, 28, 30), (212, 206, 194), 90),    # cobalt courier bike
    (3.65, -1.05, (124, 128, 134), (78, 42, 24), (146, 28, 24), 90),    # raw steel racer
]
for bx, by, fcol, scol, tcol, deg in hanging_specs:
    cz = BEAM_Z - 0.36  # -2.75 -> lowest point is -3.43 (2.49 m clear headroom, totally clear of city map!)
    bicycle(rm, bx, by, cz, fcol, scol, tcol, upside_down=True, facing_deg=deg)
    for dy in (-0.42, 0.56):
        rm.rod((bx, by + dy, BEAM_Z - 0.04), (bx, by + dy, cz + 0.28), 0.008, STEEL, (92, 96, 100), sides=3)
        rm.box((bx - 0.025, by + dy - 0.025, BEAM_Z - 0.055), (bx + 0.025, by + dy + 0.025, BEAM_Z - 0.03), STEEL, (68, 72, 76))
rm.make()

# Bare twin fluorescent tube lamps suspended cleanly beside the bike beams
sets.ceiling_lamps(p, (2.70, -5.00, F), 270, H - F, rows=2, columns=2, spacing=(3.8, 5.2), style='tube', colour=(236, 246, 255), seed=5)

# ---------------------------------------------------------------------------------------------------- dispatcher's radio desk (faces door +x!)
# Positioned at DESK_X = 2.25 (west edge 1.73, east edge 2.77): leaves 1.69 m clear front aisle to door swing
# AND a clean 0.75 m gap between the solid desk chair (0.70) and desk so dispatcher walks right in!
DESK_X, DESK_Y = 2.25, -5.68
ds_set = sets.Set(p, 'dispatch desk', (DESK_X, DESK_Y, F), 0, 20)
dm = ds_set.mesh
# Rich forest-green steel legs, drawer pedestals & front panel with painted FOGLINE DISPATCH stencil!
dm.box((-1.40, -0.48, 0.0), (1.40, -0.42, 0.72), PAINT, (38, 56, 48))
dm.face([(-1.26, -0.485, 0.14), (1.26, -0.485, 0.14), (1.26, -0.485, 0.62), (-1.26, -0.485, 0.62)],
        (0, -1, 0), DESK_FRONT_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
dm.box((-1.40, -0.48, 0.0), (-0.72, 0.48, 0.72), PAINT, (42, 48, 50))       # south drawer pedestal
dm.box((0.72, -0.48, 0.0), (1.40, 0.48, 0.72), PAINT, (42, 48, 50))         # north drawer pedestal
for dx in (-1.06, 1.06):
    for dz in (0.14, 0.36, 0.56):
        dm.box((dx - 0.28, 0.48, dz - 0.07), (dx + 0.28, 0.50, dz + 0.07), PAINT, (58, 64, 68))
        dm.box((dx - 0.08, 0.50, dz - 0.015), (dx + 0.08, 0.52, dz + 0.015), STEEL, (196, 200, 204))
# Thick worn walnut desktop (height = 0.76 m)
dm.box((-1.45, -0.52, 0.72), (1.45, 0.52, 0.765), WOOD_T, (186, 162, 134))

# Small pigeonhole mail-slot rack on NORTH end (local x = 0.75..1.38)
dm.box((0.75, -0.46, 0.765), (1.38, -0.14, 1.18), WOOD_T, (148, 118, 86))
for lx in (0.96, 1.17):
    dm.box((lx - 0.012, -0.46, 0.765), (lx + 0.012, -0.15, 1.16), PAINT, DARK_FRAME)
dm.box((0.76, -0.45, 0.96), (1.37, -0.15, 0.98), PAINT, DARK_FRAME)
for cx, cz, col in ((0.85, 0.82, (236, 224, 184)), (1.06, 0.82, (226, 192, 138)), (1.27, 1.03, (236, 232, 220))):
    dm.box((cx - 0.06, -0.40, cz - 0.03), (cx + 0.06, -0.16, cz + 0.05), PAINT, col)

# Sleeker CB / Dispatch Radio Base Station transceiver (detailed front AND rear cooling fins/label!)
dm.box((-0.62, -0.24, 0.765), (-0.10, 0.14, 0.915), STEEL, (32, 36, 40))
dm.face([(-0.60, 0.142, 0.78), (-0.12, 0.142, 0.78), (-0.12, 0.142, 0.90), (-0.60, 0.142, 0.90)],
        (0, 1, 0), RADIO_T, uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=1.18)
# Rear heat-sink fins & spec plate so it looks detailed from the front door too!
for fx in (-0.54, -0.46, -0.38, -0.30, -0.22):
    dm.box((fx - 0.01, -0.262, 0.79), (fx + 0.01, -0.24, 0.90), STEEL, (20, 22, 24))
dm.box((-0.19, -0.248, 0.81), (-0.13, -0.24, 0.87), PAINT, (198, 192, 174))
dm.rod((-0.52, -0.18, 0.915), (-0.52, -0.18, 1.54), 0.008, STEEL, (194, 198, 204), sides=4)  # whip antenna
dm.box((-0.02, 0.02, 0.765), (0.06, 0.16, 0.81), PAINT, (24, 26, 28))
dm.rod((-0.10, 0.08, 0.82), (0.01, 0.09, 0.79), 0.008, PAINT, (22, 24, 26), sides=3)

# Open dispatch route ledger, steel cash box (NOT till 2369!) & pen cup
dm.box((-0.30, 0.19, 0.765), (0.14, 0.44, 0.785), PAINT, (238, 232, 212))
dm.box((-0.32, 0.18, 0.765), (0.16, 0.45, 0.774), PAINT, FOREST)
dm.box((0.26, 0.12, 0.765), (0.58, 0.36, 0.885), STEEL, (54, 72, 60))
dm.box((0.36, 0.20, 0.885), (0.48, 0.28, 0.90), STEEL, (186, 190, 194))
dm.rod((-0.78, 0.22, 0.765), (-0.78, 0.22, 0.865), 0.038, PAINT, RUST, sides=6)

# Vintage gooseneck desk lamp on south end
dm.rod((-1.08, -0.08, 0.765), (-1.08, -0.08, 0.80), 0.08, STEEL, (34, 38, 42), sides=6)
dm.rod((-1.08, -0.08, 0.80), (-0.98, 0.02, 1.18), 0.012, STEEL, (164, 168, 174), sides=4)
dm.rod((-0.98, 0.02, 1.18), (-0.88, 0.10, 1.14), 0.012, STEEL, (164, 168, 174), sides=4)
dm.rod((-0.88, 0.10, 1.14), (-0.84, 0.12, 1.04), 0.045, PAINT, FOREST, end_radius=0.095, sides=8)
dm.rod((-0.84, 0.12, 1.04), (-0.84, 0.12, 1.06), 0.075, PAINT, (255, 240, 192), sides=6)

# Portable black-and-silver boombox radio on top of north pigeonhole rack (plays Radio X!)
dm.box((0.84, -0.38, 1.18), (1.30, -0.18, 1.38), PAINT, (28, 30, 34))
dm.rod((0.93, -0.178, 1.27), (0.93, -0.172, 1.27), 0.065, STEEL, (54, 58, 62), sides=8)
dm.rod((1.21, -0.178, 1.27), (1.21, -0.172, 1.27), 0.065, STEEL, (54, 58, 62), sides=8)
dm.box((1.01, -0.182, 1.29), (1.13, -0.174, 1.34), PAINT, (124, 172, 134))
dm.box((0.92, -0.39, 1.22), (1.22, -0.38, 1.34), PAINT, (42, 46, 50))  # rear speaker mesh/battery cover
dm.rod((0.88, -0.28, 1.38), (0.88, -0.28, 1.43), 0.010, STEEL, (160, 164, 168), sides=4)
dm.rod((1.26, -0.28, 1.38), (1.26, -0.28, 1.43), 0.010, STEEL, (160, 164, 168), sides=4)
dm.rod((0.88, -0.28, 1.43), (1.26, -0.28, 1.43), 0.010, STEEL, (160, 164, 168), sides=4)

ds_set.mesh.solid((-1.45, -0.52, 0), (1.45, 0.52, 0.765))
ds_set.mesh.solid((0.75, -0.46, 0.765), (1.38, -0.14, 1.38))
ds_set.occupies((-1.45, -0.52, 0), (1.45, 0.52, 1.45))
ds_set.mesh.make()

# Telephone & coffee mugs on dispatch desk
sets.telephone(p, (DESK_X + 0.14, DESK_Y + 0.54, F + 0.765), 180, (44, 46, 48), seed=22)
sets.cup(p, (DESK_X - 0.16, DESK_Y - 0.92, F + 0.765), 20, (238, 232, 214), mug=True, seed=23)
sets.cup(p, (DESK_X + 0.22, DESK_Y - 1.12, F + 0.765), 140, (42, 86, 62), mug=True, seed=24)

# Dispatcher's swivel office chair (1806 front is +y -> facing 180 rotates +y to +x east!)
prop(1806, 0.70, DESK_Y - 0.12, 180)

# Radio music (quiet San Fierro courier office radio playing Radio X during work hours)
music.add(p, 'radio', (DESK_X + 0.28, DESK_Y + 1.07, F + 1.28), 'Playback FM', hours=(7, 20), volume=0.38, reach=12)

# ---------------------------------------------------------------------------------------------------- back brick wall: pinned SF map, chalkboard, time sheets & lockers
# Huge framed San Fierro city map with 18 coloured push-pins & taut route strings!
map_s = sets.Set(p, 'city map', (X0 + 0.01, -5.68, F), 0, 30)
mm = map_s.mesh
MW, MH, MZ = 2.70, 1.62, 1.92
# Oak frame
mm.box((-MW / 2 - 0.06, -0.05, MZ - MH / 2 - 0.06), (MW / 2 + 0.06, 0.0, MZ + MH / 2 + 0.06), WOOD_T, (118, 86, 56))
mm.face([(-MW / 2, -0.055, MZ - MH / 2), (MW / 2, -0.055, MZ - MH / 2),
         (MW / 2, -0.055, MZ + MH / 2), (-MW / 2, -0.055, MZ + MH / 2)],
        (0, -1, 0), MAP_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# 16 coloured push-pins across San Fierro districts + red/yellow/blue route strings!
pins = [
    (-0.88, 0.42, (218, 48, 42)), (-0.62, 0.54, (232, 186, 44)), (-0.34, 0.22, (46, 138, 212)),
    (-0.18, 0.48, (218, 48, 42)), (0.14, 0.36, (58, 168, 84)), (0.42, 0.52, (238, 234, 216)),
    (0.68, 0.18, (218, 48, 42)), (0.86, 0.38, (232, 186, 44)), (-0.76, -0.10, (58, 168, 84)),
    (-0.40, -0.18, (232, 186, 44)), (-0.06, -0.04, (218, 48, 42)), (0.28, -0.12, (46, 138, 212)),
    (0.56, -0.26, (238, 234, 216)), (0.94, -0.18, (58, 168, 84)), (-0.22, -0.44, (218, 48, 42)),
    (0.32, -0.50, (232, 186, 44)),
]
for px, py, pcol in pins:
    mm.rod((px, -0.056, MZ + py), (px, -0.090, MZ + py), 0.016, PAINT, pcol, sides=6)
for i0, i1, scol in ((0, 1, (218, 48, 42)), (1, 3, (218, 48, 42)), (3, 6, (232, 186, 44)),
                     (6, 7, (232, 186, 44)), (2, 10, (46, 138, 212)), (10, 11, (46, 138, 212)),
                     (9, 14, (58, 168, 84)), (14, 15, (58, 168, 84)), (4, 11, (218, 48, 42)), (8, 9, (232, 186, 44))):
    a, b = pins[i0], pins[i1]
    mm.rod((a[0], -0.078, MZ + a[1]), (b[0], -0.078, MZ + b[1]), 0.0045, PAINT, scol, sides=3)
mm.make()

# Chalkboard north of the map (local face on west wall X0)
cb_s = sets.Set(p, 'chalkboard', (X0 + 0.01, -2.75, F), 0, 31)
cb_s.mesh.face([(-0.98, -0.04, 1.28), (0.98, -0.04, 1.28), (0.98, -0.04, 2.50), (-0.98, -0.04, 2.50)],
               (0, -1, 0), CHALK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
cb_s.mesh.box((-0.96, -0.08, 1.26), (0.96, -0.03, 1.29), WOOD_T, (118, 86, 56))  # chalk ledge
cb_s.mesh.box((-0.34, -0.075, 1.29), (-0.20, -0.045, 1.32), PAINT, (218, 214, 204))  # eraser
cb_s.mesh.make()

# Time-sheet clipboard rack + metal punch clock (south of the map, y = -8.10)
ts_s = sets.Set(p, 'time sheets', (X0 + 0.01, -8.05, F), 0, 32)
tm = ts_s.mesh
tm.box((-0.80, -0.04, 1.38), (0.80, 0.0, 2.02), WOOD_T, (148, 118, 84))
for i, tx in enumerate((-0.60, -0.32, -0.04, 0.24)):
    tm.box((tx - 0.11, -0.058, 1.46), (tx + 0.11, -0.042, 1.82), WOOD_T, (132, 92, 56))  # clipboard
    tm.face([(tx - 0.095, -0.062, 1.48), (tx + 0.095, -0.062, 1.48),
             (tx + 0.095, -0.062, 1.78), (tx - 0.095, -0.062, 1.78)],
            (0, -1, 0), SHEET_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    tm.box((tx - 0.05, -0.072, 1.78), (tx + 0.05, -0.054, 1.82), STEEL, (186, 190, 194))  # metal clip
# Punch clock beside clipboards
tm.box((0.46, -0.16, 1.48), (0.74, -0.02, 1.86), STEEL, (82, 96, 86))
tm.rod((0.60, -0.165, 1.72), (0.60, -0.160, 1.72), 0.09, PAINT, CREAM, sides=10)
tm.box((0.52, -0.165, 1.50), (0.68, -0.145, 1.53), PAINT, (28, 30, 32))  # card slot
tm.make()

# Sticker-bombed 3-bay steel courier lockers (SW corner against west wall — varied decals + race plate!)
lk_s = sets.Set(p, 'lockers', (X0, -9.75, F), 0, 33)
lm = lk_s.mesh
lm.box((-0.78, -0.52, 0.0), (0.78, -0.01, 1.92), STEEL, (54, 62, 68))
for i, lx in enumerate((-0.52, 0.0, 0.52)):
    lm.box((lx - 0.24, -0.54, 0.08), (lx + 0.24, -0.52, 1.86), STEEL, (68, 78, 84))
    for vz in (1.68, 1.72, 1.76):
        lm.box((lx - 0.14, -0.548, vz), (lx + 0.14, -0.538, vz + 0.018), PAINT, (24, 26, 28))
    lm.box((lx + 0.16, -0.558, 0.96), (lx + 0.19, -0.538, 1.12), STEEL, (196, 200, 204))
# Varied small stickers + racing number plate '42' (distinct from corkboard!)
lm.face([(-0.71, -0.546, 0.88), (-0.33, -0.546, 0.88), (-0.33, -0.546, 1.26), (-0.71, -0.546, 1.26)],
        (0, -1, 0), NUM_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
lm.face([(-0.20, -0.546, 1.12), (0.18, -0.546, 1.12), (0.18, -0.546, 1.56), (-0.20, -0.546, 1.56)],
        (0, -1, 0), STICKERS_T, uv=[(0.5, 0.5), (1.0, 0.5), (1.0, 0.0), (0.5, 0.0)], light=1.08)
lm.face([(0.32, -0.546, 0.58), (0.70, -0.546, 0.58), (0.70, -0.546, 0.98), (0.32, -0.546, 0.98)],
        (0, -1, 0), STICKERS_T, uv=[(0.0, 1.0), (0.5, 1.0), (0.5, 0.5), (0.0, 0.5)], light=1.08)
lm.solid((-0.78, -0.54, 0), (0.78, 0, 1.92))
lk_s.occupies((-0.78, -0.54, 0), (0.78, 0, 1.95))
lm.make()

# Industrial parcel & spare-parts shelves on NW back wall (moved slightly clear of workbench!)
sets.shelves(p, (X0, -0.55, F), 0, units=2, levels=4, height=1.95, goods=('tools',),
             frame=STEEL, colour=(54, 58, 62), seed=44)

# ---------------------------------------------------------------------------------------------------- north wall: repair workbench, pegboard, spare wheels & free-standing bike repair stand
wb = sets.Set(p, 'workbench', (1.92, Y1, F), 270, 50)
wm = wb.mesh
# Heavy angle-iron legs & lower shelf (2.44 m wide, well clear of NW shelves!)
wm.box((-1.22, -0.74, 0.86), (1.22, -0.02, 0.91), WOOD_T, (186, 162, 130))
wm.box((-1.18, -0.68, 0.22), (1.18, -0.08, 0.26), WOOD_T, (148, 124, 96))
for lx in (-1.15, 0.0, 1.15):
    for ly in (-0.68, -0.08):
        wm.box((lx - 0.03, ly - 0.03, 0.0), (lx + 0.03, ly + 0.03, 0.86), STEEL, (42, 46, 50))
# Bench vise (blue cast-iron)
wm.box((-0.96, -0.76, 0.91), (-0.72, -0.52, 1.06), STEEL, (34, 68, 108))
wm.rod((-1.04, -0.64, 0.98), (-0.64, -0.64, 0.98), 0.012, STEEL, (194, 198, 202), sides=4)
# Open deep cherry-red steel mechanic's tool chest
wm.box((0.46, -0.58, 0.91), (1.06, -0.22, 1.21), STEEL, (132, 24, 22))
for dz in (0.98, 1.06, 1.14):
    wm.box((0.50, -0.60, dz - 0.025), (1.02, -0.58, dz + 0.025), STEEL, (152, 32, 28))
    wm.box((0.68, -0.615, dz - 0.008), (0.84, -0.60, dz + 0.008), STEEL, (208, 212, 216))
# Lube bottles, grease tin, spare-tube boxes & blue shop rag
for bx, col, h in ((-0.42, (208, 162, 38), 0.19), (-0.28, (32, 82, 132), 0.16), (-0.14, (152, 38, 28), 0.14)):
    wm.rod((bx, -0.34, 0.91), (bx, -0.34, 0.91 + h), 0.038, PAINT, col, sides=6)
wm.box((0.02, -0.44, 0.91), (0.30, -0.22, 0.99), PARCEL_T, (218, 204, 178))
wm.box((0.08, -0.42, 0.99), (0.28, -0.24, 1.06), PARCEL_T, (196, 182, 156))
wm.box((-0.62, -0.54, 0.91), (-0.46, -0.38, 0.935), PAINT, (48, 82, 122))
# Lower shelf parcel boxes & old spare tire
wm.box((-1.02, -0.58, 0.26), (-0.38, -0.14, 0.62), PARCEL_T, (255, 255, 255), fit=True)
wm.box((-0.30, -0.56, 0.26), (0.28, -0.16, 0.56), PARCEL_T, (242, 232, 218), fit=True)
bike_wheel(wm, 0.72, -0.32, 0.58, r=0.31, axis='y')
# Tall floor bike pump standing right beside the east bench leg!
wm.box((1.28, -0.46, 0.0), (1.50, -0.30, 0.04), STEEL, (32, 34, 38))
wm.rod((1.39, -0.38, 0.04), (1.39, -0.38, 0.62), 0.026, PAINT, (152, 30, 26), sides=6)
wm.rod((1.39, -0.38, 0.62), (1.39, -0.38, 0.72), 0.012, STEEL, (198, 202, 206), sides=4)
wm.rod((1.27, -0.38, 0.72), (1.51, -0.38, 0.72), 0.018, WOOD_T, (132, 92, 54), sides=5)

# Tool pegboard mounted on north brick wall above workbench with coloured tool grips!
wm.box((-1.15, -0.05, 1.32), (0.58, 0.0, 2.28), PEGBOARD_T, (255, 255, 255), tile=0.6)
wm.box((-1.12, -0.10, 1.88), (-0.18, -0.05, 1.91), STEEL, (58, 62, 66))  # tool rail
for wx, wh, hcol in (
    (-1.02, 0.34, (162, 34, 30)), (-0.88, 0.29, (34, 86, 138)), (-0.74, 0.24, (206, 158, 32)),
    (-0.60, 0.22, (162, 34, 30)), (-0.44, 0.32, (46, 112, 66)), (-0.28, 0.27, (34, 86, 138)),
):
    wm.box((wx - 0.014, -0.068, 1.88 - wh), (wx + 0.014, -0.052, 1.88), STEEL, (176, 180, 186))
    wm.box((wx - 0.022, -0.074, 1.90), (wx + 0.022, -0.050, 2.02), PAINT, hcol)
# Two spare bicycle wheels hanging neatly beside the pegboard on wall pegs!
bike_wheel(wm, 0.96, -0.10, 1.96, r=0.33, axis='y')
wm.rod((0.96, -0.12, 2.28), (0.96, 0.0, 2.28), 0.014, STEEL, (54, 58, 62), sides=4)
bike_wheel(wm, 0.96, -0.10, 2.74, r=0.32, axis='y', tire_col=(36, 28, 22))
wm.rod((0.96, -0.12, 3.05), (0.96, 0.0, 3.05), 0.014, STEEL, (54, 58, 62), sides=4)
# 1992 Fogline wall calendar
wm.face([(-0.08, -0.062, 1.50), (0.48, -0.062, 1.50), (0.48, -0.062, 2.06), (-0.08, -0.062, 2.06)],
        (0, -1, 0), CAL_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)

wm.solid((-1.22, -0.74, 0), (1.22, 0, 0.91))
wb.occupies((-1.22, -0.74, 0), (1.22, 0, 2.30))
wm.make()

# Free-standing Bike Repair Stand with a half-stripped cobalt road bike (clamp directly grabs seatpost!)
rs = sets.Set(p, 'repair stand', (2.35, -1.65, F), 270, 52)
rsm = rs.mesh
rsm.face([(-0.85, -0.58, 0.006), (0.85, -0.58, 0.006), (0.85, 0.58, 0.006), (-0.85, 0.58, 0.006)],
         (0, 0, 1), RMAT_T, fit=True)
for ang in (30, 150, 270):
    a = math.radians(ang)
    rsm.rod((0, -0.22, 0.08), (0.44 * math.cos(a), -0.22 + 0.44 * math.sin(a), 0.02), 0.022, STEEL, (38, 42, 46), sides=4)
rsm.rod((0, -0.22, 0.06), (0, -0.22, 1.32), 0.028, STEEL, (38, 42, 46), sides=5)
# Horizontal arm extends straight forward onto the bike's seatpost at (0.25, 0.04, 1.24)!
rsm.rod((0, -0.22, 1.24), (0.26, 0.04, 1.24), 0.022, STEEL, (192, 196, 200), sides=4)
rsm.box((0.20, -0.02, 1.19), (0.32, 0.10, 1.29), PAINT, (32, 68, 122))
rsm.box((-0.14, -0.38, 0.88), (0.14, -0.24, 0.91), STEEL, (148, 152, 156))
# Half-stripped cobalt road bike clamped at seatpost (rear wheel REMOVED!)
bicycle(rsm, 0.08, 0.04, 0.72, (22, 56, 128), (38, 28, 20), (206, 168, 36), upside_down=False, rear_wheel=False, facing_deg=180)
# Removed rear wheel resting flat ON THE FLOOR MAT touching the base
bike_wheel(rsm, -0.58, -0.24, 0.35, r=0.33, axis='y')
rsm.solid((-0.55, -0.55, 0), (0.55, 0.35, 1.38))
rs.occupies((-0.82, -0.58, 0), (0.82, 0.50, 1.50))
rsm.make()

# Front-window wooden bike rack holding 1 deep crimson courier bike ready to roll straight out!
fr = sets.Set(p, 'window bike', (4.68, -1.65, F), 180, 54)
fm = fr.mesh
fm.box((-0.78, -0.22, 0.0), (0.78, 0.22, 0.05), WOOD_T, (118, 86, 56))
for rx in (-0.12, 0.12):
    fm.box((rx - 0.025, -0.20, 0.05), (rx + 0.025, 0.20, 0.48), WOOD_T, (118, 86, 56))
bicycle(fm, 0.0, 0.0, 0.33, (152, 24, 24), (36, 24, 18), (228, 222, 206), upside_down=False, rear_wheel=True, facing_deg=0)
fm.solid((-0.65, -0.24, 0), (0.65, 0.24, 0.98))
fr.occupies((-0.72, -0.26, 0), (0.72, 0.26, 1.10))
fm.make()

# ---------------------------------------------------------------------------------------------------- south-west courier lounge: sagging sofa, crate table, folding chair & corkboard
prop(1706, 2.26, -10.16, 90)
# Low DIY plywood-on-milk-crates coffee table centered in front of the sofa (x = 2.26)
ct = sets.Set(p, 'coffee table', (2.26, -8.35, F), 90, 60)
ctm = ct.mesh
ctm.box((-0.62, -0.34, 0.36), (0.62, 0.34, 0.405), WOOD_T, (172, 142, 108))
for cx in (-0.42, 0.42):
    ctm.box((cx - 0.16, -0.22, 0.0), (cx + 0.16, 0.22, 0.36), PAINT, (34, 62, 102))
    ctm.box((cx - 0.12, -0.225, 0.06), (cx + 0.12, 0.225, 0.30), PAINT, (24, 42, 68))
ctm.box((-0.26, -0.14, 0.405), (0.04, 0.18, 0.42), PAINT, (236, 214, 116))
ctm.box((0.08, -0.10, 0.405), (0.28, 0.12, 0.418), PAINT, (198, 86, 62))
ctm.rod((0.36, -0.08, 0.405), (0.36, -0.08, 0.525), 0.032, PAINT, (36, 108, 52), sides=6)
ctm.solid((-0.62, -0.34, 0), (0.62, 0.34, 0.41))
ct.occupies((-0.62, -0.34, 0), (0.62, 0.34, 0.55))
ctm.make()
sets.cup(p, (1.92, -8.32, F + 0.405), 35, (238, 232, 214), mug=True, seed=61)

# Folding chair (1810, front -y) cleanly north-east of the sofa, angled toward the coffee table!
prop(1810, 3.38, -8.12, 145)
# Office water cooler tucked beside sofa near lockers
prop(1808, 0.18, -10.35, 90)
# Compact metal wastebin & stacked parcel drop-off boxes in SE corner (well clear of W1 glass!)
se = sets.Set(p, 'parcels', (4.85, -10.22, F), 180, 62)
sem = se.mesh
sem.box((-0.34, -0.36, 0.0), (0.34, 0.34, 0.38), PARCEL_T, (255, 255, 255), fit=True)
sem.box((-0.26, -0.24, 0.38), (0.28, 0.28, 0.68), PARCEL_T, (240, 228, 206), fit=True)
sem.box((-0.18, -0.20, 0.68), (0.24, 0.20, 0.90), PARCEL_T, (226, 214, 192), fit=True)
sem.solid((-0.34, -0.36, 0), (0.34, 0.34, 0.90))
se.occupies((-0.34, -0.36, 0), (0.34, 0.34, 0.95))
sem.make()
prop(2613, 4.18, -10.42, 90, collide=True)

# Corkboard + sticker collage + Alleycat flyer on south brick wall above sagging sofa
ck = sets.Set(p, 'corkboard', (1.75, Y0 + 0.01, F), 90, 64)
ckm = ck.mesh
ckm.box((-1.08, -0.04, 1.32), (1.08, 0.0, 2.38), WOOD_T, (118, 86, 56))
ckm.face([(-1.02, -0.045, 1.38), (1.02, -0.045, 1.38), (1.02, -0.045, 2.32), (-1.02, -0.045, 2.32)],
         (0, -1, 0), CORK_T, light=1.02)
ckm.face([(-0.92, -0.052, 1.48), (-0.28, -0.052, 1.48), (-0.28, -0.052, 2.24), (-0.92, -0.052, 2.24)],
         (0, -1, 0), STICKERS_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
ckm.face([(-0.14, -0.052, 1.50), (0.44, -0.052, 1.50), (0.44, -0.052, 2.22), (-0.14, -0.052, 2.22)],
         (0, -1, 0), FLYER_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
ckm.face([(0.56, -0.052, 1.52), (0.96, -0.052, 1.52), (0.96, -0.052, 2.18), (0.56, -0.052, 2.18)],
         (0, -1, 0), SHEET_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
ckm.make()

# Wall clock high above the east pier north of the door & hours sign south of the door
clk = sets.Set(p, 'wall clock', (X1 - 0.01, -4.68, F), 180, 66)
clm = clk.mesh
clm.rod((0, -0.02, 2.28), (0, -0.08, 2.28), 0.19, STEEL, (42, 46, 50), sides=12)
clm.rod((0, -0.081, 2.28), (0, -0.086, 2.28), 0.165, PAINT, CREAM, sides=12)
clm.rod((0, -0.090, 2.28), (0.06, -0.090, 2.38), 0.008, PAINT, INK, sides=3)   # minute hand
clm.rod((0, -0.090, 2.28), (-0.08, -0.090, 2.31), 0.010, PAINT, INK, sides=3)  # hour hand
clm.make()

hrs = sets.Set(p, 'hours sign', (X1 - 0.01, -6.68, F), 180, 67)
hrs.mesh.face([(-0.18, -0.03, 1.48), (0.18, -0.03, 1.48), (0.18, -0.03, 1.84), (-0.18, -0.03, 1.84)],
              (0, -1, 0), 'fc_hours', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
hrs.mesh.make()

# Dark ribbed rubber doormat right inside the front glass door
mat_s = sets.Set(p, 'doormat', (0, 0, 0), 270, 70)
mat_s.mesh.face([(4.65, DOOR_C - 0.72, F + 0.006), (5.66, DOOR_C - 0.72, F + 0.006),
                 (5.66, DOOR_C + 0.72, F + 0.006), (4.65, DOOR_C + 0.72, F + 0.006)],
                (0, 0, 1), MAT_T, fit=True)
mat_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (4 San Fierro locals rushing in and out!)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CourierSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p)
h.point('street', 7.60, DOOR_C, -5.977)
h.point('door_in', 5.00, DOOR_C, F)
h.point('lobby', 3.70, DOOR_C, F)
h.point('desk_n', 3.70, -3.55, F)
h.point('dispatch_side', 1.35, -3.55, F)
h.point('behind_n', -0.22, -3.55, F)
h.point('desk_back', -0.22, DOOR_C - 0.12, F)
h.point('sheets', -0.22, -7.95, F)
h.point('lounge', 4.10, -7.75, F)
h.point('lounge_mid', 4.10, -9.20, F)
h.point('sofa_pt', 2.26, -9.20, F)
h.point('stand_pt', 3.70, -0.60, F)
h.point('bench_pt', 1.92, -0.25, F)
h.link('street', 'door_in', 'lobby', 'desk_n', 'dispatch_side', 'behind_n', 'desk_back', 'sheets')
h.link('lobby', 'lounge', 'lounge_mid', 'sofa_pt')
h.link('desk_n', 'stand_pt', 'bench_pt')
# Exit points straight along the wide flat sidewalk well past the building corners
h.away(8.0, -20.5, -5.977)
h.away(8.0, 14.5, -5.977)
h.away_during('TRIA', 'DRUGS3', 'ZERO2')

h.spot('dispatch', 'dispatch_side', (0.70, DOOR_C - 0.12), (1, 0), 'at_table', F, up=0.10)
h.spot('map_check', 'desk_back', (0.05, DOOR_C), (-1, 0), 'look', F)
h.spot('timecards', 'sheets', (0.05, -8.05), (-1, 0), 'look', F)
h.spot('sofa_sit', 'sofa_pt', (2.26, -10.02), (0, 1), 'sit', F, up=0.10)
h.spot('repair', 'bench_pt', (2.35, -0.82), (0, -1), 'look', F)
h.spot('chat_lobby', 'lobby', (3.35, -5.20), (-1, 0), 'talk', F)

# 4 people: 1 dispatcher + 3 bike couriers rushing in and out all day (no two share the same spot!)
h.person(234, 'man', {7: 'dispatch', 11: 'map_check', 12: 'dispatch', 13: 'out', 14: 'dispatch', 18: 'timecards', 20: 'out'})
h.person(22, 'man', {7: 'timecards', 8: 'out', 11: 'sofa_sit', 12: 'out', 15: 'chat_lobby', 16: 'out', 18: 'sofa_sit', 21: 'out'})
h.person(93, 'woman', {7: 'repair', 9: 'out', 12: 'timecards', 13: 'out', 16: 'repair', 18: 'out', 19: 'chat_lobby', 22: 'out'})
h.person(101, 'man', {8: 'out', 10: 'map_check', 11: 'out', 14: 'repair', 15: 'out', 17: 'chat_lobby', 18: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(7.60, DOOR_C, -5.6)
# Door opening inset 3.5 cm inside the 1.50 x 2.42 m door leaf so the door overlaps left/right/top edges properly!
p.opening((X1, DOOR_Y0 + 0.035, F), (6.273, DOOR_Y1 - 0.035, DOOR_TOP - 0.035), axis=0)
# Clear glass transom window opening above the door
p.opening((X1, DOOR_Y0, DOOR_TOP + 0.045), (6.273, DOOR_Y1, HEAD), axis=0)
for a, b in WINDOWS:
    p.opening((X1, a, SILL), (6.273, b, HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (4.95, DOOR_C),
    'lobby': (3.45, DOOR_C),
    'dispatch desk front': (2.85, DOOR_C),
    'behind dispatch desk': (-0.22, -3.55),
    'city map': (-0.22, DOOR_C),
    'time sheets': (-0.22, -8.05),
    'lockers': (0.15, -9.55),
    'sofa area': (1.75, -9.22),
    'repair stand': (2.35, -2.55),
    'workbench': (1.92, -0.25),
    'window bike': (3.75, -1.65),
    'shelves': (-0.15, -0.55),
    'parcels': (4.05, -9.75),
}.items()}

EYES = [local(*q) for q in (
    (4.95, DOOR_C, F + 1.65), (3.45, DOOR_C, F + 1.65), (2.95, -3.55, F + 1.65),
    (-0.20, -3.55, F + 1.65), (-0.20, DOOR_C, F + 1.65), (-0.20, -7.85, F + 1.65),
    (3.35, -8.35, F + 1.65), (1.75, -9.15, F + 1.65), (3.40, -2.15, F + 1.65),
    (1.92, -0.35, F + 1.65), (3.85, -1.65, F + 1.65), (0.35, -0.55, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((21.5, DOOR_C + 0.15, -3.6), (6.0, DOOR_C + 0.15, -3.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((2.25, -4.80, 12.5), (2.25, -4.77, F), (1280, 800), 54, cut=B.position[2] + H - 0.12)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((5.38, -5.65, F + 1.68), (0.20, -5.20, F + 1.38), (1280, 800), 86)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((4.15, -9.85, F + 1.72), (1.35, -1.20, F + 1.45), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    lounge = look((4.40, -6.40, F + 1.65), (1.10, -9.85, F + 1.05), (1280, 800), 78)
    lounge.save(os.path.join(folder, 'lounge.png'))
    repair = look((0.25, -3.30, F + 1.68), (2.40, -0.35, F + 1.25), (1280, 800), 78)
    repair.save(os.path.join(folder, 'repair.png'))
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
