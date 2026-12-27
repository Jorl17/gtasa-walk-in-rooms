"""Palomino Cleaners: the white-brick dry cleaning & coin-op laundry building (sw_dryclean01) on the main street in Palomino Creek.

A 1992 small-town dry cleaner and self-service laundromat matching the giant blue-and-red roof sign ("DRY CLEANING").
The full white-brick street wing (x = -5.12 to -0.05, y = -9.95 to +9.95) is divided by two open low-beam portals into three
bright, connected zones behind the real plate-glass windows:
  - Center lobby: drop-off counter with tills, phone & claim-ticket sign, overhead garment conveyor carousel packed with
    bagged suits and shirts, retro waiting bench facing the counter, cork bulletin board, and county clock.
  - South wing: coin-op laundromat with four front-loading washers, three double-stacked dryers, Sprunk vending machine,
    coin-change machine, folding island with folded laundry stacks and baskets, and detergent shelves.
  - North wing: pressing, spotting & tailoring workshop with two industrial steam presses, boiler & utility sink with tap,
    supply shelving, rolling garment Z-rack, sewing/alteration table with chair, county map, and wall picture.

Both street doorways (center double glass entrance sw_door12 and north corner door sw_door09) and both storefront windows
(sw_genx4) are real and cut cleanly to match the outside of sw_dryclean01.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('CleanersPalomino', 'sw_dryclean01', (2310, 32), 101620, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_dryclean01 (aligned with world axes, origin at 2310.523, 32.078, 25.047):
# Flat sidewalk along the entire west front is z = 0.438.
# Front white-brick storefront runs y = -10.148..+10.164, outer brick face x = -5.461, seam to rear wing x = +0.007.
F, H = 0.48, 3.56                     # 4.2 cm over the pavement (0.438); 3.08 m ceiling under 4.76 roof
X0, X1 = -5.12, -0.05                 # inner faces of west and east walls (5.07 m deep)
Y0, Y1 = -9.95, 9.95                  # inner faces of south and north walls (19.90 m long)
OUT_X = -5.461                        # outer face of white brick storefront wall
GLASS_X = -5.245                      # glass plane matching sw_genx4 (-5.258) without coplanar z-fighting

# Exact painted door and window bounds measured from sw_dryclean01:
# Center double glass entrance (sw_door12) at x = -4.961
DOOR_M_RAW = (-2.242, 0.008, 3.438)
DOOR_M_C = -1.117
# Two 0.95 m x 2.10 m shop_narrow leaves hinge at -2.067 and -0.167, meeting at -1.117.
# Clear opening is inset 3 cm at sides & top so each door covers its opening edge by >= 2.5 cm.
DOOR_M = (DOOR_M_C - 0.95, DOOR_M_C + 0.95, F + 2.10)
DOOR_M_OPEN = (DOOR_M[0] + 0.03, DOOR_M[1] - 0.03, F + 2.06)

# North corner door (sw_door09) at x = -4.859
DOOR_N_RAW = (7.773, 9.281, 3.438)
DOOR_N = (8.22, 9.17, F + 2.10)
DOOR_N_OPEN = (DOOR_N[0] + 0.03, DOOR_N[1] - 0.03, F + 2.06)

# Storefront plate-glass windows (sw_genx4) at x = -5.258
WIN_SILL, WIN_HEAD = 1.039, 3.047
WIN_SOUTH = (-8.820, -3.781)
WIN_NORTH = (0.414, 7.359)                                 # mullion split on original texture is at y = 3.391

# ---------------------------------------------------------------------------------------------------- textures


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# 1992 Palomino Cleaners palette echoing the cerulean blue & red roof sign outside
CREAM = (242, 239, 229)
INK = (34, 40, 48)
TEAL = (44, 108, 138)
TEAL_DARK = (30, 70, 92)
RED = (186, 48, 42)
FRAME_COL = (64, 72, 82)
WALNUT = (118, 82, 54)
BRASS = (212, 176, 88)
STEEL = sets.STEEL

# Single-colour pale warm-stone terrazzo vinyl floor tiles (fine grout lines & subtle mineral flecks)
tile_rng = np.random.RandomState(21)
tf = np.full((128, 128, 3), (222, 224, 218), dtype=float)
for ty in range(2):
    for tx in range(2):
        tint = tile_rng.uniform(-3.0, 3.0)
        tf[ty * 64:(ty + 1) * 64, tx * 64:(tx + 1) * 64] += tint
tf += tile_rng.normal(0, 3.5, (128, 128, 1))
for _ in range(420):
    px, py = tile_rng.randint(0, 128, 2)
    r = tile_rng.rand()
    if r < 0.38:
        col = (150, 178, 190)
    elif r < 0.72:
        col = (196, 194, 186)
    else:
        col = (240, 241, 238)
    tf[py:py + 2, px:px + 2] = col
tile = Image.fromarray(np.clip(tf, 0, 255).astype(np.uint8))
dt = ImageDraw.Draw(tile)
for g in (0, 63, 64, 127):
    dt.line((0, g, 127, g), fill=(174, 182, 186))
    dt.line((g, 0, g, 127), fill=(174, 182, 186))
FLOOR_T = p.texture('pc_tile', tile, plain=True)

# Clean warm grey speckled linoleum for behind-counter & pressing work floor
work_rng = np.random.RandomState(22)
wf = np.full((128, 128, 3), (178, 182, 184), dtype=float)
wf += work_rng.normal(0, 6, (128, 128, 1))
for _ in range(320):
    px, py = work_rng.randint(0, 128, 2)
    wf[py:py + 2, px:px + 2] = (142, 148, 152) if work_rng.rand() > 0.4 else (206, 210, 212)
WORK_T = p.texture('pc_workfloor', Image.fromarray(np.clip(wf, 0, 255).astype(np.uint8)), plain=True)

# Warm ivory interior plaster paint
paint = np.random.RandomState(23).normal(238, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('pc_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Matte stippled plaster ceiling (slightly warmer & softer than walls so it never blows out white)
ceil_rng = np.random.RandomState(27)
cf = np.full((128, 128, 3), (222, 220, 214), dtype=float)
cf += ceil_rng.normal(0, 5.5, (128, 128, 1))
for y in range(128):
    cf[y, :] += math.sin(y * 0.14) * 2.0
CEIL_T = p.texture('pc_ceil', Image.fromarray(np.clip(cf, 0, 255).astype(np.uint8)), plain=True)

# Painted cerulean-blue beadboard wainscoting (echoes the giant sign outside)
w_rng = np.random.RandomState(24)
wb = np.zeros((128, 128, 3), dtype=float)
wb[:, :] = (162, 194, 208)
for x in range(0, 128, 16):
    wb[:, x:x + 16] += w_rng.uniform(-6, 6)
    wb[:, x:x + 1] -= 28
wb += w_rng.normal(0, 3, (128, 128, 1))
WAINSCOT_T = p.texture('pc_wainscot', Image.fromarray(np.clip(wb, 0, 255).astype(np.uint8)), plain=True)

# Dark charcoal ribbed entrance mat
mat = Image.new('RGB', (64, 64), (58, 62, 68))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 40, 44))
MAT_T = p.texture('pc_mat', mat, plain=True)

# Subtle clean wood grain for counter top & tables
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (166, 126, 88)
w2 = np.random.RandomState(25)
for y in range(128):
    wood_arr[y, :] += math.sin(y * 0.28) * 6 + w2.uniform(-3, 3)
WOOD_T = p.texture('pc_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Dry-cleaning service price board (512 x 256)
menu = Image.new('RGB', (512, 256), CREAM)
dmu = ImageDraw.Draw(menu)
dmu.rectangle((6, 6, 505, 249), outline=TEAL, width=8)
dmu.rectangle((14, 14, 497, 68), fill=TEAL)
dmu.text((256, 32), 'PALOMINO CLEANERS', font=font(25, 'georgiab'), fill=CREAM, anchor='mm')
dmu.text((256, 56), 'DRY CLEANING  -  LAUNDRY  -  ALTERATIONS', font=font(12, 'arialbd'), fill=(214, 232, 238), anchor='mm')
prices = [
    ('Dress Shirt (Laundered)', '$1.25'),
    ('Two-Piece Suit', '$6.50'),
    ('Dress or Skirt', '$5.75'),
    ('Slacks / Trousers', '$3.50'),
    ('Winter Coat', '$9.00'),
    ('Hem & Minor Mending', '$4.50'),
    ('Button Replacement', '$0.75'),
]
for i, (item, pr) in enumerate(prices):
    yy = 86 + i * 21
    dmu.text((34, yy), item, font=font(16, 'arialbd'), fill=INK, anchor='lm')
    dmu.text((478, yy), pr, font=font(16, 'arialbd'), fill=RED, anchor='rm')
    if i < len(prices) - 1:
        dmu.line((34, yy + 10, 478, yy + 10), fill=(210, 206, 198), width=1)
dmu.text((256, 235), 'In by 9 am  -  Same-day service available', font=font(12, 'arialbd'), fill=TEAL_DARK, anchor='mm')
MENU_T = p.texture('pc_menu', menu)

# Laundromat rates & rules board (512 x 256)
laundry = Image.new('RGB', (512, 256), CREAM)
dl = ImageDraw.Draw(laundry)
dl.rectangle((6, 6, 505, 249), outline=TEAL_DARK, width=7)
dl.rectangle((14, 14, 497, 74), fill=RED)
dl.text((256, 44), 'SELF-SERVICE LAUNDROMAT', font=font(26, 'arialbd'), fill=CREAM, anchor='mm')
dl.text((134, 122), 'WASH', font=font(24, 'arialbd'), fill=TEAL_DARK, anchor='mm')
dl.text((134, 162), '$1.00', font=font(40, 'arialbd'), fill=TEAL, anchor='mm')
dl.text((378, 122), 'DRY', font=font(24, 'arialbd'), fill=TEAL_DARK, anchor='mm')
dl.text((378, 162), '25c / 10m', font=font(34, 'arialbd'), fill=TEAL, anchor='mm')
dl.line((256, 92, 256, 188), fill=(190, 196, 202), width=3)
dl.text((256, 214), 'Please empty lint traps  -  No dyes or horse blankets', font=font(16, 'arialbd'), fill=INK, anchor='mm')
LAUNDRY_T = p.texture('pc_laundry', laundry)

# Coin-change machine faceplate (256 x 256)
coin = Image.new('RGB', (256, 256), (72, 82, 92))
dcn = ImageDraw.Draw(coin)
dcn.rectangle((6, 6, 249, 249), outline=(170, 178, 186), width=5)
dcn.rectangle((18, 18, 237, 72), fill=TEAL)
dcn.text((128, 45), 'CHANGE', font=font(32, 'arialbd'), fill=CREAM, anchor='mm')
dcn.text((128, 94), '$1  ->  4 Quarters', font=font(18, 'arialbd'), fill=CREAM, anchor='mm')
dcn.rectangle((44, 118, 212, 146), fill=(26, 30, 34), outline=(140, 148, 154), width=2)
dcn.text((128, 132), 'INSERT $1 BILL', font=font(13, 'arialbd'), fill=(180, 216, 180), anchor='mm')
dcn.rectangle((64, 168, 192, 224), fill=(30, 34, 38), outline=(156, 164, 170), width=3)
dcn.text((128, 196), 'COINS', font=font(16, 'arialbd'), fill=(180, 184, 190), anchor='mm')
COIN_T = p.texture('pc_coin', coin)

# Cork bulletin board with local Palomino Creek flyers & one subtle joke (512 x 256)
board = Image.new('RGB', (512, 256), (178, 134, 88))
bb_rng = np.random.RandomState(26)
bb_arr = np.asarray(board, float) + bb_rng.normal(0, 8, (256, 512, 1))
board = Image.fromarray(np.clip(bb_arr, 0, 255).astype(np.uint8))
dbb = ImageDraw.Draw(board)
dbb.rectangle((0, 0, 511, 255), outline=WALNUT, width=10)
dbb.rectangle((26, 24, 240, 122), fill=(246, 242, 224), outline=(160, 154, 140), width=2)
dbb.ellipse((128, 28, 138, 38), fill=RED)
dbb.text((133, 54), 'PALOMINO CREEK', font=font(17, 'arialbd'), fill=TEAL_DARK, anchor='mm')
dbb.text((133, 76), 'Bake Sale - Sat', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dbb.text((133, 98), 'Church Lawn 9 am', font=font(14, 'arial'), fill=INK, anchor='mm')
dbb.rectangle((272, 28, 486, 132), fill=(246, 236, 194), outline=(160, 148, 118), width=2)
dbb.ellipse((374, 32, 384, 42), fill=TEAL)
dbb.text((379, 56), 'FOUND', font=font(19, 'arialbd'), fill=RED, anchor='mm')
dbb.text((379, 80), 'One (1) left argyle', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dbb.text((379, 102), 'sock. Again.', font=font(16, 'arialbd'), fill=INK, anchor='mm')
dbb.rectangle((128, 142, 384, 234), fill=(224, 238, 244), outline=(140, 162, 172), width=2)
dbb.ellipse((251, 146, 261, 156), fill=RED)
dbb.text((256, 170), "FISHER'S LAGOON", font=font(17, 'arialbd'), fill=TEAL_DARK, anchor='mm')
dbb.text((256, 192), 'Outboard Tune-Ups', font=font(15, 'arialbd'), fill=INK, anchor='mm')
dbb.text((256, 212), 'Ask Dale at Dock 2', font=font(14, 'arial'), fill=INK, anchor='mm')
BOARD_T = p.texture('pc_board', board)

# Clean round 1992 wall clock (256 x 256)
clk = Image.new('RGB', (256, 256), CREAM)
dck = ImageDraw.Draw(clk)
dck.ellipse((8, 8, 247, 247), fill=CREAM, outline=TEAL_DARK, width=12)
for h in range(12):
    ang = math.radians(h * 30 - 90)
    x0, y0 = 128 + 92 * math.cos(ang), 128 + 92 * math.sin(ang)
    x1, y1 = 128 + 106 * math.cos(ang), 128 + 106 * math.sin(ang)
    dck.line((x0, y0, x1, y1), fill=INK, width=5 if h % 3 == 0 else 3)
dck.line((128, 128, 128 + 58 * math.cos(math.radians(15)), 128 + 58 * math.sin(math.radians(15))), fill=INK, width=8)
dck.line((128, 128, 128 + 82 * math.cos(math.radians(-65)), 128 + 82 * math.sin(math.radians(-65))), fill=INK, width=5)
dck.line((128, 128, 128 + 84 * math.cos(math.radians(125)), 128 + 84 * math.sin(math.radians(125))), fill=RED, width=3)
dck.ellipse((120, 120, 136, 136), fill=RED)
CLOCK_T = p.texture('pc_clock', clk)

# Clean 1992 calendar (256 x 256)
cal = Image.new('RGB', (256, 256), CREAM)
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=TEAL)
dc.text((128, 28), 'PALOMINO CREEK', font=font(21, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(17, 'arialbd'), fill=(226, 240, 246), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=RED if i == 0 else TEAL_DARK, anchor='mm')
dc.line((10, 106, 246, 106), fill=(176, 184, 188), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        xx, yy = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((xx - 11, yy - 9, xx + 11, yy + 9), outline=RED, width=2)
        dc.text((xx, yy), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=TEAL_DARK, width=4)
CAL_T = p.texture('pc_calendar', cal)

# Exterior & interior signs
sign('pc_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, TEAL),
    (0.42, 'Mon - Sat  7 - 10', .11, INK),
    (0.58, 'Sunday  8 - 8', .11, INK),
    (0.76, 'DROP-OFF & PICKUP', .09, RED),
    (0.89, '24-Hr Drop Box', .08, TEAL_DARK),
], border=TEAL)
sign('pc_ext_sign', (512, 128), TEAL, [
    (0.42, 'PALOMINO CLEANERS', .42, CREAM),
    (0.76, 'DRY CLEANING  -  COIN LAUNDRY', .17, (226, 238, 242)),
], border=CREAM)
sign('pc_zone_wash', (512, 128), TEAL_DARK, [(0.5, 'COIN LAUNDRY', .52, CREAM)], border=CREAM)
sign('pc_zone_press', (512, 128), TEAL_DARK, [(0.5, 'PRESSING & ALTERATIONS', .42, CREAM)], border=CREAM)
sign('pc_tip', (256, 128), CREAM, [
    (0.32, 'CLAIM TICKET', .22, TEAL_DARK),
    (0.68, 'REQUIRED FOR PICKUP', .16, RED),
], border=TEAL)
sign('pc_tailor', (512, 128), CREAM, [
    (0.34, 'ALTERATIONS & MENDING', .28, TEAL_DARK),
    (0.70, 'Hems  -  Zippers  -  Buttons  -  Patches', .18, INK),
], border=TEAL)
sign('pc_steam', (256, 128), (244, 232, 186), [
    (0.33, 'CAUTION', .28, RED),
    (0.68, 'HOT STEAM & PRESSES', .17, INK),
], border=RED)

# Subtle hanging bag plastic texture
bag = Image.new('RGB', (64, 128), (228, 234, 238))
dbg = ImageDraw.Draw(bag)
for i in range(6, 64, 16):
    dbg.line((i, 0, i + 4, 127), fill=(246, 250, 252), width=3)
    dbg.line((i + 7, 0, i + 5, 127), fill=(208, 218, 224), width=2)
BAG_T = p.texture('pc_bag', bag, plain=True)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = ((F, F + 1.02, WAINSCOT_T, 1.15, (238, 244, 246)), (F + 1.02, H, PAINT, 1.0, (246, 244, 236)))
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
    for z0, z1, col, thick in ((F + 1.00, F + 1.06, TEAL_DARK, 0.025), (F, F + 0.11, TEAL_DARK, 0.022), (H - 0.08, H, (220, 226, 230), 0.024)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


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


# Single-colour terrazzo tile floor across customer areas, clean grey linoleum behind the counter & pressing zone
flat(X0, Y0, -1.78, Y1, F, True, FLOOR_T, 0.90)
flat(-1.78, Y0, X1, -3.45, F, True, FLOOR_T, 0.90)
flat(-1.78, -3.45, X1, Y1, F, True, WORK_T, 1.25)
# Doorway thresholds extended past outer brick wall with solid riser skirt to seal curb seam cleanly
flat(OUT_X - 0.04, DOOR_M_RAW[0] - 0.02, X0, DOOR_M_RAW[1] + 0.02, F, True, FLOOR_T, 0.90)
flat(OUT_X - 0.04, DOOR_N_RAW[0] - 0.02, X0, DOOR_N_RAW[1] + 0.02, F, True, FLOOR_T, 0.90)
m.box((OUT_X - 0.04, Y0, 0.40), (X0, Y1, F), PAINT, FRAME_COL)   # seals curb strip along entire west wall
# Matte stippled plaster ceiling with exposed structural steel-teal beams between light panels
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.35, light=0.98)
for beam_y in (-8.15, -5.15, -1.75, 1.75, 5.15, 8.15):
    m.box((X0, beam_y - 0.07, H - 0.14), (X1, beam_y + 0.07, H), CEIL_T, (164, 178, 188), skip='xXzZ')
    m.box((X0, beam_y - 0.085, H - 0.165), (X1, beam_y + 0.085, H - 0.14), CEIL_T, TEAL_DARK, skip='xXZ')
m.solid((OUT_X, Y0, F - 0.14), (X1, Y1, F))

west_holes = [
    (DOOR_M_RAW[0], DOOR_M_RAW[1], F, DOOR_M_RAW[2]),
    (DOOR_N_RAW[0], DOOR_N_RAW[1], F, DOOR_N_RAW[2]),
    (WIN_SOUTH[0], WIN_SOUTH[1], WIN_SILL, WIN_HEAD),
    (WIN_NORTH[0], WIN_NORTH[1], WIN_SILL, WIN_HEAD),
]
wall(0, X0, Y0, Y1, 1, west_holes)
wall(0, X1, Y0, Y1, -1)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(0, X1, Y0, Y1, 1)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)

# Two crisp open-archway zone dividers (south laundromat at y=-3.45, north pressing wing at y=+3.45)
for div_y in (-3.45, 3.45):
    m.box((-1.68, div_y - 0.07, F), (X1, div_y + 0.07, H), PAINT, CREAM, solid=True)
    m.box((-1.68, div_y - 0.075, F), (X1, div_y + 0.075, F + 1.02), WAINSCOT_T, (238, 244, 246))
    m.box((-1.70, div_y - 0.085, F + 1.00), (X1, div_y + 0.085, F + 1.06), PAINT, TEAL_DARK)
    m.box((-1.70, div_y - 0.085, F), (X1, div_y + 0.085, F + 0.11), PAINT, TEAL_DARK)
    m.box((-1.71, div_y - 0.09, F), (-1.65, div_y + 0.09, H), PAINT, TEAL_DARK)
    m.box((X0, div_y - 0.07, 2.75), (X1, div_y + 0.07, H), PAINT, CREAM)
    m.box((X0, div_y - 0.08, 2.73), (X1, div_y + 0.08, 2.79), PAINT, TEAL_DARK)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(a0, a1, z0, z1, mullions=()):
    def box(u0, u1, w0, w1, deep=0.030, at=GLASS_X, colour=FRAME_COL):
        frames.mesh.box((at - deep, u0, w0), (at + deep, u1, w1), PAINT, colour)

    box(a0 + 0.025, a1 - 0.025, z0 + 0.025, z0 + 0.07)
    box(a0 + 0.025, a1 - 0.025, z1 - 0.07, z1 - 0.025)
    box(a0 + 0.025, a0 + 0.07, z0 + 0.025, z1 - 0.025)
    box(a1 - 0.07, a1 - 0.025, z0 + 0.025, z1 - 0.025)
    for mu in mullions:
        box(mu - 0.025, mu + 0.025, z0 + 0.07, z1 - 0.07)
    box(a0 + 0.07, a1 - 0.07, z1 - 0.46, z1 - 0.42)
    q = [(GLASS_X, a0, z0), (GLASS_X, a1, z0), (GLASS_X, a1, z1), (GLASS_X, a0, z1)]
    glass.mesh.face(q, (1, 0, 0), 'a51_glass', (214, 226, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((GLASS_X - 0.02, a0, z0), (GLASS_X + 0.02, a1, z1))
    # Painted interior windowsill strictly inside X0 so it never shares a plane with cut.frame
    frames.mesh.box((X0 + 0.004, a0 - 0.03, z0 - 0.03), (X0 + 0.07, a1 + 0.03, z0 + 0.015), PAINT, (226, 230, 234))


build_window(WIN_SOUTH[0], WIN_SOUTH[1], WIN_SILL, WIN_HEAD, mullions=(-6.30,))
build_window(WIN_NORTH[0], WIN_NORTH[1], WIN_SILL, WIN_HEAD, mullions=(2.10, 3.391, 5.38))

# Storefront door plane recessed cleanly inside the sw_door12 / sw_door09 openings
DOOR_X = -5.16
# Center double entrance: side jambs overlap 3 cm past hinge edges, SOLID transom panel seals top cleanly
frames.mesh.box((OUT_X - 0.01, DOOR_M_RAW[0] - 0.01, 0.42), (X0 - 0.01, DOOR_M_OPEN[0], DOOR_M_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
frames.mesh.box((OUT_X - 0.01, DOOR_M_OPEN[1], 0.42), (X0 - 0.01, DOOR_M_RAW[1] + 0.01, DOOR_M_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
frames.mesh.box((OUT_X - 0.01, DOOR_M_RAW[0] - 0.01, DOOR_M_OPEN[2]), (X0 - 0.01, DOOR_M_RAW[1] + 0.01, DOOR_M_RAW[2] + 0.04), PAINT, FRAME_COL, solid=True)
# Subtle recessed aluminum mullion strip inside the solid transom header
frames.mesh.box((OUT_X - 0.02, DOOR_M_RAW[0] + 0.04, DOOR_M_OPEN[2] + 0.02), (OUT_X - 0.005, DOOR_M_RAW[1] - 0.04, DOOR_M_OPEN[2] + 0.07), PAINT, (148, 156, 164))

# North side door: clean solid side panel + transom panel (seals sw_door09 completely with zero slits!)
frames.mesh.box((OUT_X - 0.01, DOOR_N_RAW[0] - 0.01, 0.42), (X0 - 0.01, DOOR_N_OPEN[0], DOOR_N_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
frames.mesh.box((OUT_X - 0.01, DOOR_N_OPEN[1], 0.42), (X0 - 0.01, DOOR_N_RAW[1] + 0.01, DOOR_N_RAW[2] + 0.02), PAINT, FRAME_COL, solid=True)
frames.mesh.box((OUT_X - 0.01, DOOR_N_RAW[0] - 0.01, DOOR_N_OPEN[2]), (X0 - 0.01, DOOR_N_RAW[1] + 0.01, DOOR_N_RAW[2] + 0.04), PAINT, FRAME_COL, solid=True)
# Framed decorative painted panel on the south side of north door (clean exterior finish)
frames.mesh.box((OUT_X - 0.02, DOOR_N_RAW[0] + 0.06, F + 0.16), (OUT_X - 0.005, DOOR_N_OPEN[0] - 0.04, DOOR_N_OPEN[2] - 0.08), PAINT, TEAL)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging glass shop doors: double entrance in center, single door on north corner
door_s = p.door('shop_narrow', (DOOR_X, DOOR_M[0], F), 90)
door_n = p.door('shop_narrow', (DOOR_X, DOOR_M[1], F), 270)
door_side = p.door('shop_narrow', (DOOR_X, DOOR_N[1], F), 270)

# Exterior storefront sign mounted cleanly on the solid header right above the center double doors
_sw, _sh, _sd = 2.04, 0.48, 0.04
_sv = np.array([
    [-_sd, -_sw / 2, 2.54], [-_sd, _sw / 2, 2.54], [-_sd, _sw / 2, 2.54 + _sh], [-_sd, -_sw / 2, 2.54 + _sh],
    [0.005, -_sw / 2, 2.54], [0.005, _sw / 2, 2.54], [0.005, _sw / 2, 2.54 + _sh], [0.005, -_sw / 2, 2.54 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('pc_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*TEAL_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (OUT_X - 0.015, DOOR_M_C, F))

# ---------------------------------------------------------------------------------------------------- cut sw_dryclean01
ROOM = ((X0 - 0.02, Y0 - 0.02, 0.445), (X1 + 0.02, Y1 + 0.02, H + 0.15))
vis_holes = [
    ((OUT_X - 0.04, DOOR_M_RAW[0], 0.442), (X0 + 0.02, DOOR_M_RAW[1], DOOR_M_RAW[2])),
    ((OUT_X - 0.04, DOOR_N_RAW[0], 0.442), (X0 + 0.02, DOOR_N_RAW[1], DOOR_N_RAW[2])),
    ((OUT_X - 0.04, WIN_SOUTH[0], WIN_SILL), (X0 + 0.02, WIN_SOUTH[1], WIN_HEAD)),
    ((OUT_X - 0.04, WIN_NORTH[0], WIN_SILL), (X0 + 0.02, WIN_NORTH[1], WIN_HEAD)),
]
col_holes = [
    ((-5.56, DOOR_M_RAW[0], 0.35), (X0 + 0.02, DOOR_M_RAW[1], DOOR_M_RAW[2] + 0.04)),
    ((-5.56, DOOR_N_RAW[0], 0.35), (X0 + 0.02, DOOR_N_RAW[1], DOOR_N_RAW[2] + 0.04)),
    ((-5.56, WIN_SOUTH[0], WIN_SILL), (X0 + 0.02, WIN_SOUTH[1], WIN_HEAD)),
    ((-5.56, WIN_NORTH[0], WIN_SILL), (X0 + 0.02, WIN_NORTH[1], WIN_HEAD)),
]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

BRICK_UV = 0.35
parts.append(cut.frame((OUT_X, DOOR_M_RAW[0], 0.438), (X0, DOOR_M_RAW[1], DOOR_M_RAW[2]), 0, 'sw_brick04', uv=BRICK_UV))
parts.append(cut.frame((OUT_X, DOOR_N_RAW[0], 0.438), (X0, DOOR_N_RAW[1], DOOR_N_RAW[2]), 0, 'sw_brick04', uv=BRICK_UV))
parts.append(cut.frame((OUT_X, WIN_SOUTH[0], WIN_SILL), (X0, WIN_SOUTH[1], WIN_HEAD), 0, 'sw_brick04', uv=BRICK_UV))
parts.append(cut.frame((OUT_X, WIN_NORTH[0], WIN_SILL), (X0, WIN_NORTH[1], WIN_HEAD), 0, 'sw_brick04', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=2307.78, 32.1268, 25.1914')  # occluLA.ipl occluder inside sw_dryclean01

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def garment(mesh, cx, cy, z_rail, colour, width=0.28, length=0.60, bagged=True):
    """A tailored suit, coat, or dress shirt with sloped shoulders, collar notch, wire hanger, and order tag."""
    # Wire hanger hook & sloped triangle shoulders
    mesh.rod((cx, cy, z_rail), (cx, cy, z_rail - 0.055), 0.007, STEEL, (194, 198, 204), sides=4)
    mesh.rod((cx, cy, z_rail - 0.055), (cx - width * 0.44, cy, z_rail - 0.11), 0.007, STEEL, (194, 198, 204), sides=4)
    mesh.rod((cx, cy, z_rail - 0.055), (cx + width * 0.44, cy, z_rail - 0.11), 0.007, STEEL, (194, 198, 204), sides=4)
    tex = BAG_T if bagged else PAINT
    darker = tuple(max(0, c - 26) for c in colour)
    # Shoulder yoke (slightly narrower + rounded silhouette)
    mesh.box((cx - width * 0.42, cy - 0.028, z_rail - 0.16), (cx + width * 0.42, cy + 0.028, z_rail - 0.105), tex, colour)
    # Main garment body
    mesh.box((cx - width * 0.48, cy - 0.032, z_rail - 0.11 - length), (cx + width * 0.48, cy + 0.032, z_rail - 0.16), tex, colour)
    # Subtle shirt collar / jacket lapel notch at top
    mesh.box((cx - width * 0.16, cy - 0.036, z_rail - 0.16), (cx + width * 0.16, cy + 0.036, z_rail - 0.10), PAINT, darker)
    if bagged:
        # Crisp paper claim tag on chest
        mesh.box((cx - 0.038, cy - 0.039, z_rail - 0.25), (cx + 0.038, cy - 0.032, z_rail - 0.19), PAINT, (248, 234, 172))
        mesh.box((cx - 0.038, cy + 0.032, z_rail - 0.25), (cx + 0.038, cy + 0.039, z_rail - 0.19), PAINT, (248, 234, 172))


def folded_stack(mesh, cx, cy, z, w=0.38, d=0.28, colours=((242, 240, 234), (108, 152, 176), (222, 206, 184))):
    for k, c in enumerate(colours):
        z0 = z + k * 0.045
        off = (k % 2 - 0.5) * 0.015
        mesh.box((cx - w / 2 + off, cy - d / 2, z0), (cx + w / 2 + off, cy + d / 2, z0 + 0.042), PAINT, c)


def basket(mesh, cx, cy, z, colour=(62, 132, 164), filled=True):
    mesh.box((cx - 0.24, cy - 0.18, z), (cx + 0.24, cy + 0.18, z + 0.26), PAINT, colour)
    mesh.box((cx - 0.26, cy - 0.20, z + 0.24), (cx + 0.26, cy + 0.20, z + 0.28), PAINT,
             tuple(min(255, c + 18) for c in colour))
    if filled:
        mesh.box((cx - 0.21, cy - 0.15, z + 0.26), (cx + 0.21, cy + 0.15, z + 0.34), PAINT, (238, 234, 224))
        mesh.box((cx - 0.14, cy - 0.11, z + 0.32), (cx + 0.16, cy + 0.12, z + 0.39), PAINT, (186, 112, 108))


def bench(cx, cy, facing, length=1.68, colour=(52, 116, 144), seed=0):
    """Retro 1992 steel-and-vinyl waiting bench. Local -y is the front (where the seated person looks)."""
    s = sets.Set(p, 'bench %d' % seed, (cx, cy, F), facing, seed)
    bm = s.mesh
    hl = length / 2
    for lx in (-hl + 0.12, hl - 0.12):
        bm.box((lx - 0.03, -0.22, 0.0), (lx + 0.03, -0.16, 0.42), STEEL, (164, 170, 178))
        bm.box((lx - 0.03, 0.14, 0.0), (lx + 0.03, 0.20, 0.84), STEEL, (164, 170, 178))
    bm.box((-hl + 0.12, -0.19, 0.18), (hl - 0.12, -0.15, 0.22), STEEL, (132, 138, 146))
    bm.box((-hl + 0.12, 0.15, 0.18), (hl - 0.12, 0.19, 0.22), STEEL, (132, 138, 146))
    for i in range(3):
        u0 = -hl + i * (length / 3) + 0.015
        u1 = -hl + (i + 1) * (length / 3) - 0.015
        bm.box((u0, -0.24, 0.42), (u1, 0.16, 0.49), PAINT, colour)
        bm.box((u0, 0.14, 0.52), (u1, 0.22, 0.86), PAINT, colour)
    bm.solid((-hl, -0.24, 0), (hl, 0.22, 0.86))
    s.occupies((-hl, -0.24, 0), (hl, 0.22, 0.88))
    bm.make()
    return s


# ---------------------------------------------------------------------------------------------------- center lobby: counter & garment conveyor
# Main drop-off counter runs N-S at x = -2.14 (customer face x = -2.51, clerk side x = -1.77).
# facing = 180 -> local -y is west (customer), +y is east (clerk), +x is south, -x is north.
CTR_X, CTR_Y = -2.14, -0.30
cs = sets.Set(p, 'cleaners counter', (CTR_X, CTR_Y, F), 180, 10)
cm = cs.mesh
cm.box((-2.45, -0.36, 0.0), (2.45, 0.36, 0.90), PAINT, CREAM)
cm.box((-2.46, -0.38, 0.0), (2.46, -0.35, 0.12), PAINT, TEAL_DARK)
for u in (-1.92, -0.96, 0.0, 0.96, 1.92):
    cm.box((u - 0.42, -0.385, 0.18), (u + 0.42, -0.36, 0.80), WAINSCOT_T, (158, 198, 214))
cm.box((-2.50, -0.41, 0.90), (2.50, 0.40, 0.95), WOOD_T, (226, 204, 174))
# Brass bell, claim-ticket sign, stacked shirt boxes & pink claim pad
cm.rod((0.18, -0.22, 0.95), (0.18, -0.22, 1.005), 0.052, STEEL, BRASS, sides=10)
cm.rod((0.18, -0.22, 1.005), (0.18, -0.22, 1.022), 0.015, STEEL, BRASS, sides=8)
cm.box((-0.44, -0.34, 0.95), (-0.10, -0.315, 1.13), PAINT, TEAL_DARK,
       faces={'y': dict(texture='pc_tip', colour=(255, 255, 255), fit=True)})
for i in range(3):
    cm.box((-2.15 + i * 0.02, -0.18, 0.95 + i * 0.055), (-1.68 + i * 0.02, 0.16, 1.002 + i * 0.055), PAINT, (242, 240, 234))
cm.box((0.92, -0.24, 0.95), (1.16, -0.02, 0.975), PAINT, (248, 224, 218))
cm.box((1.24, -0.16, 0.95), (1.60, 0.18, 1.06), PAINT, (238, 234, 224))
cm.solid((-2.48, -0.40, 0), (2.48, 0.39, 0.95))
cs.occupies((-2.48, -0.40, 0), (2.48, 0.39, 1.15))
cs.mesh.make()

# Two vintage cash registers (2369, keys at +y -> facing 180 points keys toward east clerk!)
prop(2369, CTR_X + 0.05, CTR_Y + 0.62, 180, z=F + 0.95, collide=False)
prop(2369, CTR_X + 0.05, CTR_Y - 1.15, 180, z=F + 0.95, collide=False)
sets.telephone(p, (CTR_X + 0.14, CTR_Y - 0.10, F + 0.95), 0, (68, 76, 86), seed=11)

# Back counter worktable along the east wall behind the clerk (x = -0.57..-0.05)
bc = sets.Set(p, 'clerk backtable', (X1, -0.30, F), 180, 12)
bcm = bc.mesh
bcm.box((-2.40, -0.50, 0.0), (2.40, -0.01, 0.86), PAINT, (194, 206, 212))
bcm.box((-2.42, -0.52, 0.86), (2.42, -0.01, 0.91), WOOD_T, (216, 194, 162))
for bx in (-1.80, -1.25, -0.60):
    folded_stack(bcm, bx, -0.26, 0.91, w=0.36, d=0.28, colours=((242, 240, 236), (192, 216, 228), (244, 242, 238)))
bcm.box((0.20, -0.40, 0.91), (0.64, -0.10, 1.04), PAINT, (242, 240, 234))
bcm.box((0.78, -0.38, 0.91), (1.16, -0.12, 1.12), PAINT, (196, 166, 124))
for sx, col in ((1.45, (186, 68, 56)), (1.62, (64, 128, 164)), (1.79, (226, 192, 74))):
    bcm.rod((sx, -0.26, 0.91), (sx, -0.26, 1.14), 0.048, PAINT, col, sides=8)
bcm.solid((-2.42, -0.52, 0), (2.42, 0, 0.91))
bc.occupies((-2.42, -0.52, 0), (2.42, 0, 1.15))
bc.mesh.make()

# Overhead garment conveyor carousel suspended cleanly over the clerk backtable (leaves 0.95 m clear clerk aisle!)
conv = sets.Set(p, 'garment conveyor', (-0.64, -0.30, F), 180, 14)
cvm = conv.mesh
RAIL_Z = 1.88
for sy in (-2.05, 2.05):                                # stanchions only at the far ends so the price board stays clear!
    cvm.rod((sy, -0.16, RAIL_Z + 0.02), (sy, -0.16, H - F), 0.026, STEEL, (108, 114, 122), sides=6)
    cvm.rod((sy, 0.16, RAIL_Z + 0.02), (sy, 0.16, H - F), 0.026, STEEL, (108, 114, 122), sides=6)
    cvm.box((sy - 0.06, -0.20, RAIL_Z + 0.02), (sy + 0.06, 0.20, RAIL_Z + 0.06), STEEL, (88, 94, 102))
cvm.box((-2.25, -0.20, RAIL_Z - 0.025), (2.25, -0.15, RAIL_Z + 0.025), STEEL, (158, 166, 174))
cvm.box((-2.25, 0.15, RAIL_Z - 0.025), (2.25, 0.20, RAIL_Z + 0.025), STEEL, (158, 166, 174))
cvm.box((-2.28, -0.20, RAIL_Z - 0.025), (-2.22, 0.20, RAIL_Z + 0.025), STEEL, (124, 132, 140))
cvm.box((2.22, -0.20, RAIL_Z - 0.025), (2.28, 0.20, RAIL_Z + 0.025), STEEL, (124, 132, 140))
garment_cols = [
    (74, 92, 118), (222, 224, 228), (168, 94, 88), (88, 122, 116), (206, 196, 174),
    (56, 62, 74), (218, 226, 232), (146, 116, 94), (92, 132, 164), (192, 132, 136),
]
for i in range(13):
    gx = -2.02 + i * 0.335
    garment(cvm, gx, -0.175, RAIL_Z - 0.02, garment_cols[i % len(garment_cols)], width=0.27, length=0.56 + (i % 3) * 0.05, bagged=(i % 4 != 3))
    garment(cvm, gx + 0.08, 0.175, RAIL_Z - 0.02, garment_cols[(i + 4) % len(garment_cols)], width=0.27, length=0.55 + ((i + 1) % 3) * 0.05, bagged=(i % 3 != 1))
cvm.solid((-2.25, -0.21, 1.15), (2.25, 0.21, 1.94))
cvm.make()

# Lobby waiting bench along west side facing EAST (+x) toward the counter (facing = 0 -> front -y points +x!)
bench(-4.58, 1.85, 0, length=1.68, colour=(52, 116, 144), seed=15)
prop(2253, -4.68, -2.92, 0)
prop(2253, -4.68, 3.05, 90)

# ---------------------------------------------------------------------------------------------------- south wing: coin-op laundromat
# 4 front-loading coin washers on east wall (y = -5.25 -> spans -6.69..-3.81)
sets.washers(p, (X1, -5.25, F), 180, count=4, dryers=False, colour=(236, 240, 244), baskets=2, seed=31)
# Sprunk vending machine tucked cleanly inside east wall south of washers (y = -8.30 -> spans -8.90..-7.70, 14 cm inside X1!)
sets.drinks_machine(p, (X1 - 0.14, -8.30, F), 180, kinds=('sprunk',), waste_bin=False, seed=33)
# 3 double-stacked steel dryers along south wall (x = -2.50 -> spans -3.58..-1.42, clear of Sprunk free zone!)
sets.washers(p, (-2.50, Y0, F), 90, count=3, dryers=True, colour=(214, 222, 228), baskets=0, seed=32)

# Folding island aligned N-S (facing = 180 -> long side along Y!), generous aisles on all 4 sides!
fold = sets.Set(p, 'folding island', (-3.45, -5.65, F), 180, 34)
fm = fold.mesh
fm.box((-1.05, -0.39, 0.80), (1.05, 0.39, 0.86), WOOD_T, (226, 214, 192))
fm.box((-1.07, -0.41, 0.78), (1.07, 0.41, 0.80), STEEL, (124, 130, 138))
for lx in (-0.98, 0.92):
    for ly in (-0.33, 0.27):
        fm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.78), STEEL, (96, 102, 110))
fm.box((-0.94, -0.30, 0.20), (0.94, 0.30, 0.23), STEEL, (172, 178, 184))
folded_stack(fm, -0.68, -0.04, 0.86, colours=((242, 240, 236), (112, 162, 182), (242, 240, 236)))
folded_stack(fm, -0.22, 0.06, 0.86, colours=((198, 128, 122), (232, 214, 166), (112, 146, 168)))
basket(fm, 0.56, -0.02, 0.86, colour=(58, 128, 158), filled=True)
basket(fm, -0.40, 0.0, 0.23, colour=(214, 156, 78), filled=False)
fm.solid((-1.07, -0.41, 0), (1.07, 0.41, 0.86))
fold.occupies((-1.07, -0.41, 0), (1.07, 0.41, 1.25))
fm.make()

# Detergent/bleach/dryer-sheet shelf on south wall west of dryers
sets.shelves(p, (-4.32, Y0, F), 90, units=1, levels=4, height=1.78, goods=('cleaning', 'paper'),
             frame=STEEL, colour=(188, 198, 206), seed=35)

# ---------------------------------------------------------------------------------------------------- north wing: pressing, spotting & tailoring
# Supply shelves along east wall behind the pressing stations (free zone extends to x = -1.45)
sets.shelves(p, (X1, 5.20, F), 180, units=2, levels=4, height=1.95, goods=('cleaning', 'paper'),
             frame=STEEL, colour=(176, 186, 196), seed=40)

# Two industrial steam-pressing stations placed cleanly west of the shelves' free space (x = -2.02 -> -2.36..-1.68)
for idx, py in enumerate((4.65, 6.35)):
    pr = sets.Set(p, 'steam press %d' % idx, (-2.02, py, F), 180, 41 + idx)
    pm = pr.mesh
    pm.box((-0.62, -0.32, 0.0), (0.62, 0.32, 0.08), STEEL, (68, 74, 82))
    pm.box((-0.46, -0.22, 0.08), (0.46, 0.22, 0.80), STEEL, (88, 108, 122))
    pm.box((-0.24, -0.38, 0.08), (0.24, -0.22, 0.14), STEEL, (164, 170, 176))
    pm.box((-0.68, -0.34, 0.80), (0.68, 0.34, 0.88), PAINT, (238, 232, 214))
    pm.box((-0.66, -0.32, 0.76), (0.66, 0.32, 0.80), STEEL, (158, 164, 172))
    pm.box((-0.60, 0.18, 0.88), (0.60, 0.28, 1.32), STEEL, (112, 120, 128))
    pm.box((-0.64, -0.18, 1.24), (0.64, 0.24, 1.32), STEEL, (186, 192, 198))
    pm.rod((-0.56, -0.26, 1.28), (0.56, -0.26, 1.28), 0.022, STEEL, RED, sides=6)
    pm.rod((-0.56, -0.18, 1.28), (-0.56, -0.26, 1.28), 0.018, STEEL, (148, 154, 162), sides=6)
    pm.rod((0.56, -0.18, 1.28), (0.56, -0.26, 1.28), 0.018, STEEL, (148, 154, 162), sides=6)
    if idx == 0:
        pm.box((-0.34, -0.22, 0.88), (0.34, 0.20, 0.905), PAINT, (218, 230, 240))
    pm.solid((-0.68, -0.34, 0), (0.68, 0.34, 1.32))
    pr.occupies((-0.68, -0.34, 0), (0.68, 0.34, 1.34))
    pm.make()

# Commercial boiler tank + stainless spotting utility sink in north-east corner
boil = sets.Set(p, 'boiler and sink', (-1.05, Y1, F), 270, 44)
bm = boil.mesh
bm.rod((0.52, -0.44, 0.0), (0.52, -0.44, 1.62), 0.34, STEEL, (96, 128, 146), sides=12)
bm.rod((0.52, -0.44, 1.62), (0.52, -0.44, 1.72), 0.32, STEEL, (74, 98, 114), sides=12)
bm.rod((0.52, -0.44, 1.72), (0.52, -0.44, H - F), 0.06, STEEL, (132, 138, 146), sides=8)
bm.rod((0.52, -0.78, 1.32), (0.52, -0.82, 1.32), 0.065, PAINT, (242, 240, 232), sides=10)
bm.box((-0.78, -0.64, 0.0), (0.04, -0.02, 0.86), PAINT, (84, 108, 122))
bm.box((-0.80, -0.66, 0.86), (0.06, -0.02, 0.90), STEEL, (192, 198, 204))
bm.box((-0.68, -0.54, 0.90), (-0.08, -0.14, 0.915), STEEL, (96, 102, 110))
bm.rod((-0.38, -0.34, 0.915), (-0.38, -0.34, 0.922), 0.036, STEEL, (38, 42, 46), sides=8)
bm.box((-0.74, -0.36, 0.90), (-0.64, -0.22, 1.10), PAINT, (238, 212, 92))
bm.solid((-0.80, -0.66, 0), (0.86, 0, 1.74))
boil.occupies((-0.80, -0.66, 0), (0.86, 0, 1.85))
bm.make()
sets.tap(p, (-1.43, Y1 - 0.14, F + 0.90), 270, seed=45)

# Rolling steel garment Z-rack (compact 1.35 m long, oriented N-S, leaving generous aisles on BOTH sides!)
zrack = sets.Set(p, 'rolling rack', (-3.58, 6.10, F), 180, 46)
zm = zrack.mesh
zm.box((-0.68, -0.24, 0.06), (0.68, -0.18, 0.10), STEEL, (124, 130, 138))
zm.box((-0.68, 0.18, 0.06), (0.68, 0.24, 0.10), STEEL, (124, 130, 138))
for lx in (-0.64, 0.64):
    zm.rod((lx, 0.0, 0.08), (lx, 0.0, 1.78), 0.024, STEEL, (176, 182, 188), sides=6)
    for wy in (-0.21, 0.21):
        zm.rod((lx, wy - 0.02, 0.04), (lx, wy + 0.02, 0.04), 0.04, STEEL, (48, 52, 58), sides=8)
zm.rod((-0.66, 0.0, 1.78), (0.66, 0.0, 1.78), 0.024, STEEL, (192, 198, 204), sides=8)
for i in range(5):
    gx = -0.48 + i * 0.24
    garment(zm, gx, 0.0, 1.78, garment_cols[(i + 2) % len(garment_cols)], width=0.21, length=0.66, bagged=(i % 2 == 0))
zm.solid((-0.68, -0.24, 0), (0.68, 0.24, 1.80))
zrack.occupies((-0.68, -0.24, 0), (0.68, 0.24, 1.82))
zm.make()

# Tailor / alteration sewing table on the north wall
sew = sets.Set(p, 'sewing table', (-3.15, Y1, F), 270, 47)
swm = sew.mesh
swm.box((-0.78, -0.66, 0.72), (0.78, -0.02, 0.76), WOOD_T, (218, 192, 154))
for lx in (-0.72, 0.66):
    for ly in (-0.60, -0.08):
        swm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.72), PAINT, WALNUT)
swm.box((-0.24, -0.44, 0.76), (0.20, -0.22, 0.80), PAINT, (232, 230, 222))
swm.box((0.08, -0.42, 0.80), (0.20, -0.24, 0.98), PAINT, (232, 230, 222))
swm.box((-0.20, -0.40, 0.92), (0.14, -0.26, 0.99), PAINT, (232, 230, 222))
swm.rod((-0.18, -0.33, 0.80), (-0.18, -0.33, 0.92), 0.012, STEEL, (192, 196, 200), sides=4)
swm.rod((-0.56, -0.36, 0.82), (-0.34, -0.22, 0.82), 0.055, PAINT, (86, 128, 158), sides=8)
for sx, col in ((0.34, (194, 58, 52)), (0.44, (64, 118, 148)), (0.54, (232, 204, 86))):
    swm.rod((sx, -0.24, 0.76), (sx, -0.24, 0.83), 0.022, PAINT, col, sides=8)
swm.solid((-0.78, -0.66, 0), (0.78, 0, 0.76))
sew.occupies((-0.78, -0.66, 0), (0.78, 0, 1.02))
swm.make()
# Wooden chair at the sewing table facing north (+y) toward the machine
prop(1720, -3.15, Y1 - 1.15, 90)

# ---------------------------------------------------------------------------------------------------- signs, map, clock, calendar, mats
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 60)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X1 - 0.005, -0.30, 2.94, 180, MENU_T, 1.88, 0.88, 'menu')
hang(X1 - 0.005, -5.25, 2.52, 180, LAUNDRY_T, 2.10, 1.05, 'laundry')
hang(X1 - 0.005, -7.22, 1.62, 180, COIN_T, 0.42, 0.56, 'coin_changer')
hang(X0 + 0.005, -3.00, 2.02, 0, BOARD_T, 1.10, 0.74, 'bulletin')
hang(X0 + 0.005, -2.58, 2.50, 0, 'pc_hours', 0.44, 0.44, 'hours')
hang(-3.65, -3.53, 3.16, 270, 'pc_zone_wash', 1.48, 0.28, 'zone_wash')
hang(-3.65, 3.37, 3.16, 270, 'pc_zone_press', 1.72, 0.28, 'zone_press')
hang(X1 - 0.005, 2.85, 2.38, 180, CLOCK_T, 0.48, 0.48, 'clock')
hang(X1 - 0.005, -2.85, 2.15, 180, CAL_T, 0.54, 0.54, 'calendar')
hang(-3.15, Y1 - 0.005, 2.66, 270, 'pc_tailor', 1.48, 0.37, 'tailor_sign')
hang(X1 - 0.005, 5.20, 2.86, 180, 'pc_steam', 0.88, 0.44, 'steam_sign')
sets.picture(p, (-3.15, Y1, F), 270, image=pictures.state_map((1400, -600), (3000, 800), (512, 384)),
             width=1.02, height=0.76, z=1.54, mount=0.03, frame=TEAL_DARK)

# Ribbed entrance doormats
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(X0 + 0.06, DOOR_M_C - 0.88, F + 0.005), (X0 + 0.96, DOOR_M_C - 0.88, F + 0.005),
                (X0 + 0.96, DOOR_M_C + 0.88, F + 0.005), (X0 + 0.06, DOOR_M_C + 0.88, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(X0 + 0.06, DOOR_N[0] + 0.02, F + 0.005), (X0 + 0.88, DOOR_N[0] + 0.02, F + 0.005),
                (X0 + 0.88, DOOR_N[1] - 0.02, F + 0.005), (X0 + 0.06, DOOR_N[1] - 0.02, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Crisp ceiling light panels spaced down all three wings
sets.ceiling_lamps(p, (-2.60, -6.65, F), 270, H - F, rows=2, columns=1, spacing=(2.4, 2.8), style='panel', colour=(248, 250, 252))
sets.ceiling_lamps(p, (-2.95, 0.0, F), 270, H - F, rows=2, columns=1, spacing=(2.4, 2.6), style='panel', colour=(248, 250, 252))
sets.ceiling_lamps(p, (-2.60, 6.55, F), 270, H - F, rows=2, columns=1, spacing=(2.4, 2.8), style='panel', colour=(248, 250, 252))

# ---------------------------------------------------------------------------------------------------- people (up to 4)
CLERK = (-1.34, -0.35)
PAY = (-3.15, -0.35)
NODES = [
    (-7.85, DOOR_M_C), (-4.05, DOOR_M_C), (-3.25, DOOR_M_C), (-3.15, -0.35),
    (-3.15, -2.55), (-2.15, -4.40), (-1.95, -5.25), (-3.25, 2.25),
    (-4.35, 4.10), (-4.35, 7.65), (-4.15, 8.68),
]
LINKS = '1-2,2-3,3-4,3-5,5-6,6-7,4-8,8-9,9-10,10-11'
EXITS = [(-8.0, -18.0), (-8.0, 18.0)]
SPOTS = [(4, 90), (7, 90), (8, 90), (6, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, 0.0), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CleanersPalomino]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CleanersPalomino]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=198, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(-2.60, 0.0), *local(*CLERK, F + 1.0), turn(90), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(270))

# Seated local on the lobby waiting bench looking east (+x, GTA heading 270) toward the counter!
CROWD = [
    (158, (-4.12, 1.85), 270, 'PED, SEAT_idle'),
]
p.ini += '\n[Crowd.CleanersPalomino]\nRadius=45\nCenter=%s\n' % node(-2.60, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-7.85, DOOR_M_C, 0.85)
p.opening((OUT_X, DOOR_M_OPEN[0], F), (X0, DOOR_M_OPEN[1], DOOR_M_OPEN[2]), axis=0)
p.opening((OUT_X, DOOR_N_OPEN[0], F), (X0, DOOR_N_OPEN[1], DOOR_N_OPEN[2]), axis=0)
p.opening((OUT_X, WIN_SOUTH[0], WIN_SILL), (X0, WIN_SOUTH[1], WIN_HEAD), axis=0)
p.opening((OUT_X, WIN_NORTH[0], WIN_SILL), (X0, WIN_NORTH[1], WIN_HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'main door inside': (-4.05, DOOR_M_C),
    'north door inside': (-4.05, 8.68),
    'counter checkout': PAY,
    'behind counter': CLERK,
    'waiting bench': (-3.95, 1.85),
    'washers': (-1.45, -5.25),
    'dryers': (-2.50, -8.35),
    'folding island': (-2.45, -5.65),
    'sprunk machine': (-1.65, -8.30),
    'detergent shelf': (-4.32, -8.80),
    'steam presses': (-2.85, 5.50),
    'boiler sink': (-1.45, 8.55),
    'rolling rack': (-2.95, 6.10),
    'sewing table': (-3.15, 8.20),
}.items()}

EYES = [local(*q) for q in (
    (-4.05, DOOR_M_C, F + 1.60), (-4.05, 8.68, F + 1.60), (-3.15, -0.35, F + 1.60), (-1.35, -0.35, F + 1.60),
    (-3.20, -2.55, F + 1.60), (-2.15, -5.25, F + 1.60), (-4.55, -5.65, F + 1.60), (-2.20, -8.15, F + 1.60),
    (-3.15, 2.35, F + 1.60), (-4.35, 4.75, F + 1.60), (-2.85, 6.45, F + 1.60), (-2.80, 8.30, F + 1.60),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-18.5, -1.0, 2.35), (-5.0, -0.5, 2.15), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-2.60, -0.05, 22.0), (-2.60, 0.0, 0.45), (1280, 800), 48, cut=B.position[2] + 3.25)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.55, -1.35, F + 1.65), (-0.85, 0.45, F + 1.48), (1280, 800), 78)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-4.50, -3.75, F + 1.68), (-1.20, -7.25, F + 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    workshop = look((-4.55, 3.85, F + 1.68), (-1.50, 7.60, F + 1.25), (1280, 800), 78)
    workshop.save(os.path.join(folder, 'workshop.png'))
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
