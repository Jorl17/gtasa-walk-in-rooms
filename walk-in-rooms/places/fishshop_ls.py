"""La Playa Fish Shop in El Corona, Los Santos: the north-east corner building of snpdpess1_las.

A used 1992 neighbourhood fish market with white and coastal-blue ceramic tiles to the ceiling,
a damp wet-concrete floor with stainless trench drains, a long sloped crushed-ice display counter
packed with whole fish, shrimp, squid and fillets, hanging paper price cards, a hanging dial scale
plus a countertop butcher scale, a bubbling live crab tank, hanging rubber aprons with deck boots,
bright twin fluorescent tubes, a prep/gutting sink counter, dry-goods shelves, a corner street window,
and a walk-in insulated freezer room at the back with evaporator unit, racks, crates and ice blocks.

Both north exterior doors (double corner entrance and single west door) match the painted alleydoor6
openings on snpdpess1_las, with the exterior mural (mural01_la) and wall decals left untouched.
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

p = Place('FishShopLS', 'snpdpess1_las', (1936, -2079), 102200, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of snpdpess1_las (identity rotation; origin at 1936.469, -2079.109, 15.727).
# NE corner unit outer bounds: x = -0.433 .. 15.188, y = 6.498 .. 16.625.
# Surrounding sidewalk/ground triangles sit at local z = -3.180 (world 12.547).
# Collision top of flat roof parapet is z = +0.392.
F = -3.13                 # 5 cm step above sidewalk -3.180 (>= 4 cm everywhere)
H = -0.10                 # 3.03 m clear ceiling height under the fascia/roof box

# Main sales room interior walls (leaves west wing behind mural closed off)
X0, X1 = 4.65, 14.96      # 10.31 m wide
Y0, Y1 = 10.95, 16.38     # 5.43 m deep (~56 m^2)

# Walk-in freezer room behind the south wall (left-center)
FX0, FX1 = 6.00, 10.80    # 4.80 m wide
FY0, FY1 = 7.15, 10.80    # 3.65 m deep (~17.5 m^2); 15 cm insulated wall between Y0 and FY1

# Exterior north wall painted door openings measured directly from snpdpess1_las (alleydoor6)
DOOR_M_RAW = (11.609, 13.711, -1.000)       # 2.102 m wide, top at -1.000 (2.13 m above F)
DOOR_M_C = 12.66
DOOR_M = (DOOR_M_C - 0.95, DOOR_M_C + 0.95, F + 2.10)  # 1.90 x 2.10 clear opening for 2 x shop_narrow

DOOR_W_RAW = (5.203, 6.234, -1.117)         # 1.031 m wide, top at -1.117 (2.013 m above F)
DOOR_W_C = 5.719
DOOR_W = (DOOR_W_C - 0.475, DOOR_W_C + 0.475, F + 1.92)  # 0.95 x 1.92 clear opening for panel_low

# Corner shop window on east wall (x = 15.188), kept clear of alphbrk3_las decal (y = 7.26..14.18)
WIN_E = (14.48, 15.88)
WIN_SILL, WIN_HEAD = F + 0.90, F + 2.12
EAST_GLASS = 15.08

# Freezer doorway centered between the west and east freezer racks
FZ_DOOR_C = 8.40
FZ_DOOR = (FZ_DOOR_C - 0.475, FZ_DOOR_C + 0.475, F + 2.10)  # 0.95 x 2.10 for stainless 'kitchen' door

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign_tex(name, size, bg, texts, border=None, face='arialbd', tilt_note=False):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        bw = max(3, min(w, h) // 28)
        d.rectangle((bw, bw, w - bw - 1, h - bw - 1), outline=border, width=bw)
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Palette — cool maritime neighbourhood market, slightly weathered 1992 feel
NAVY = (28, 56, 88)
BLUE_TILE_COL = (92, 146, 184)
WHITE_TILE_COL = (232, 236, 232)
CREAM = (242, 236, 214)
CARD_YEL = (240, 224, 152)
INK = (32, 36, 42)
RED = (176, 48, 42)
GREEN = (44, 118, 72)
FRAME_BLUE = (48, 76, 104)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK
CRAB_ORANGE = (212, 76, 42)
CRAB_DARK = (156, 48, 28)
YELLOW_APRON = (224, 186, 56)
ORANGE_APRON = (214, 108, 44)
BLUE_APRON = (46, 84, 134)

# Aged white ceramic wall tile (128x128, 4x4 grid, subtle glaze variation & grout wear)
rng = np.random.RandomState(201)
tw = np.full((128, 128, 3), 232.0)
for r in range(4):
    for c in range(4):
        shade = rng.uniform(-7, 7)
        tw[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32] += shade
        # subtle top-left bevel highlight
        tw[r * 32 + 1:r * 32 + 3, c * 32 + 1:(c + 1) * 32 - 1] += 10
        tw[(r + 1) * 32 - 3:(r + 1) * 32 - 1, c * 32 + 1:(c + 1) * 32 - 1] -= 10
for g in range(0, 128, 32):
    tw[g:g + 2, :] = (146, 152, 150)
    tw[:, g:g + 2] = (146, 152, 150)
tw += rng.normal(0, 3.5, (128, 128, 1))
TILE_W = p.texture('fs_tile_w', Image.fromarray(np.clip(tw, 0, 255).astype(np.uint8)), plain=True)

# Coastal blue ceramic dado tile (128x128, 4x4 grid)
tb = np.full((128, 128, 3), (84.0, 138.0, 178.0))
for r in range(4):
    for c in range(4):
        shade = rng.uniform(-9, 9)
        tb[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32] += shade
        tb[r * 32 + 1:r * 32 + 3, c * 32 + 1:(c + 1) * 32 - 1] += 14
        tb[(r + 1) * 32 - 3:(r + 1) * 32 - 1, c * 32 + 1:(c + 1) * 32 - 1] -= 14
for g in range(0, 128, 32):
    tb[g:g + 2, :] = (176, 186, 192)
    tb[:, g:g + 2] = (176, 186, 192)
tb += rng.normal(0, 3.5, (128, 128, 1))
TILE_B = p.texture('fs_tile_b', Image.fromarray(np.clip(tb, 0, 255).astype(np.uint8)), plain=True)

def _seamless_noise(size, grid, seed):
    """Smooth periodic noise tile with zero seam across wrapped edges."""
    r = np.random.RandomState(seed)
    g = r.normal(0, 1, (grid, grid))
    # Tile 3x3, resize smoothly, then crop center so edges wrap continuously
    tiled = np.tile(g, (3, 3))
    img = Image.fromarray(np.clip(tiled * 55 + 128, 0, 255).astype(np.uint8)).resize((size * 3, size * 3), Image.Resampling.BICUBIC)
    arr = np.asarray(img, float)[size:2 * size, size:2 * size]
    return (arr - 128.0) / 55.0


# Wet concrete floor (256x256, seamless organic damp patches, expansion joints, grit)
damp = 0.65 * _seamless_noise(256, 6, 205) + 0.35 * _seamless_noise(256, 12, 206)
wet = np.clip((damp + 0.15) * 0.72, 0, 1)
base = 136.0 + rng.normal(0, 4.5, (256, 256))
fl = np.stack([
    base - wet * 34,
    base - wet * 29,
    base - wet * 21,
], -1)
# Subtle concrete expansion joint seams
for g in (0, 255):
    fl[g:g + 1, :] *= 0.74
    fl[:, g:g + 1] *= 0.74
FLOOR_T = p.texture('fs_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# Seamless painted off-white bare concrete ceiling (replaces office dropped grid tiles)
cl_lo = _seamless_noise(128, 6, 207)
ceil_arr = np.full((128, 128, 3), (222.0, 228.0, 226.0)) + cl_lo[:, :, None] * 6.0 + rng.normal(0, 2.5, (128, 128, 1))
CEIL_T = p.texture('fs_ceil', Image.fromarray(np.clip(ceil_arr, 0, 255).astype(np.uint8)), plain=True)

# Ribbed insulated freezer wall panels (128x128 brushed pale cold-steel with vertical ribs)
fp = np.full((128, 128, 3), (206.0, 218.0, 228.0))
for x in range(0, 128, 16):
    fp[:, x:x + 2] -= 34
    fp[:, x + 2:x + 4] += 12
for x in (0, 64):
    fp[:, x:x + 2] = (128, 140, 152)
fp += rng.normal(0, 3.0, (128, 128, 1))
FREEZER_T = p.texture('fs_freezer', Image.fromarray(np.clip(fp, 0, 255).astype(np.uint8)), plain=True)

# Crushed ice bed texture (128x128 sparkling blue-white faceted chunks)
ice = np.full((128, 128, 3), (222.0, 238.0, 248.0))
ice_rng = np.random.RandomState(209)
di = ImageDraw.Draw(Image.fromarray(ice.astype(np.uint8)))
ice_img = Image.fromarray(ice.astype(np.uint8))
di = ImageDraw.Draw(ice_img)
for _ in range(180):
    cx, cy = ice_rng.randint(0, 128), ice_rng.randint(0, 128)
    rx, ry = ice_rng.randint(3, 9), ice_rng.randint(2, 7)
    shade = ice_rng.randint(-30, 24)
    col = (int(np.clip(218 + shade, 150, 255)), int(np.clip(236 + shade, 175, 255)), int(np.clip(248 + shade, 200, 255)))
    di.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
ICE_T = p.texture('fs_ice', ice_img, plain=True)

# Plain smooth paint texture for solid-colored trims/fish/props
paint_arr = np.clip(np.random.RandomState(202).normal(238, 3, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PAINT = p.texture('fs_paint', Image.fromarray(paint_arr), plain=True)

# Ribbed black rubber entrance mat
mat_img = Image.new('RGB', (64, 64), (42, 46, 50))
dm = ImageDraw.Draw(mat_img)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(26, 28, 32))
MAT_T = p.texture('fs_mat', mat_img, plain=True)

# Slatted stainless drain grate texture
grate = Image.new('RGB', (64, 64), (176, 182, 186))
dg = ImageDraw.Draw(grate)
for i in range(4, 64, 10):
    dg.rectangle((4, i, 59, i + 4), fill=(36, 42, 46))
GRATE_T = p.texture('fs_grate', grate, plain=True)

# Waxed freezer box label
fbox = Image.new('RGB', (128, 128), (222, 228, 232))
dfb = ImageDraw.Draw(fbox)
dfb.rectangle((4, 4, 123, 123), outline=NAVY, width=4)
dfb.rectangle((10, 14, 117, 46), fill=NAVY)
dfb.text((64, 30), 'FROZEN CATCH', font=font(13), fill=CREAM, anchor='mm')
dfb.text((64, 70), 'PACIFIC FILLETS', font=font(11), fill=INK, anchor='mm')
dfb.text((64, 98), 'KEEP AT -18 C', font=font(11), fill=RED, anchor='mm')
FBOX_T = p.texture('fs_fbox', fbox)

# Hanging butcher-paper price cards (6 distinct fish items)
PRICE_CARDS = [
    ('fs_p_sal', 'SALMON', '$4.99/lb', CREAM, RED),
    ('fs_p_bas', 'SEA BASS', '$3.49/lb', CARD_YEL, NAVY),
    ('fs_p_snp', 'SNAPPER', '$3.99/lb', CREAM, NAVY),
    ('fs_p_shr', 'SHRIMP', '$5.50/lb', CARD_YEL, RED),
    ('fs_p_clm', 'CLAMS', '$2.99/lb', CREAM, GREEN),
    ('fs_p_sqd', 'SQUID', '$2.75/lb', CARD_YEL, NAVY),
]
for texname, title, price, bg, col in PRICE_CARDS:
    img = Image.new('RGB', (128, 128), bg)
    dc = ImageDraw.Draw(img)
    dc.rectangle((4, 4, 123, 123), outline=(92, 82, 66), width=3)
    dc.ellipse((58, 9, 70, 21), fill=(72, 66, 58))  # twine hole
    dc.text((64, 48), title, font=font(20), fill=INK, anchor='mm')
    dc.line((18, 66, 110, 66), fill=col, width=2)
    dc.text((64, 92), price, font=font(24), fill=col, anchor='mm')
    p.texture(texname, img)

# Hanging dial scale face
sc_img = Image.new('RGB', (128, 128), (242, 238, 224))
ds = ImageDraw.Draw(sc_img)
ds.ellipse((4, 4, 123, 123), fill=(244, 240, 228), outline=(48, 52, 58), width=5)
for k in range(20):
    a = k * 2 * math.pi / 20 - math.pi / 2
    r0 = 44 if k % 2 == 0 else 48
    ds.line((64 + r0 * math.cos(a), 64 + r0 * math.sin(a), 64 + 54 * math.cos(a), 64 + 54 * math.sin(a)),
            fill=INK, width=3 if k % 5 == 0 else 2)
    if k % 5 == 0:
        ds.text((64 + 34 * math.cos(a), 64 + 34 * math.sin(a)), str(k // 2), font=font(13), fill=INK, anchor='mm')
ds.line((64, 64, 86, 36), fill=RED, width=4)
ds.ellipse((58, 58, 70, 70), fill=(48, 52, 58))
SCALE_T = p.texture('fs_scale', sc_img)

# Freezer thermometer dial
th_img = Image.new('RGB', (128, 128), (236, 244, 248))
dt = ImageDraw.Draw(th_img)
dt.ellipse((4, 4, 123, 123), fill=(238, 244, 248), outline=(58, 66, 74), width=6)
dt.pieslice((14, 14, 113, 113), 135, 290, fill=(140, 198, 236))
dt.ellipse((24, 24, 103, 103), fill=(238, 244, 248))
dt.text((64, 46), '-18 C', font=font(22), fill=NAVY, anchor='mm')
dt.text((64, 72), '0 F', font=font(18), fill=(52, 106, 152), anchor='mm')
dt.text((64, 96), 'FREEZER', font=font(11), fill=INK, anchor='mm')
dt.line((64, 64, 34, 44), fill=RED, width=4)
dt.ellipse((58, 58, 70, 70), fill=INK)
THERM_T = p.texture('fs_therm', th_img)

# Exterior signboard (mounted above the double main entrance on the driftwood fascia)
ext = Image.new('RGB', (512, 128), NAVY)
de = ImageDraw.Draw(ext)
de.rectangle((6, 6, 505, 121), outline=CREAM, width=5)
# Simple clean blue-white fish emblem on the left
de.ellipse((34, 40, 118, 88), fill=(116, 186, 224))
de.polygon([(108, 64), (140, 40), (140, 88)], fill=(116, 186, 224))
de.ellipse((48, 56, 58, 66), fill=NAVY)
de.text((318, 50), 'LA PLAYA FISH', font=font(42, 'georgiab'), fill=CREAM, anchor='mm')
de.text((318, 92), 'FRESH CATCH DAILY  -  LIVE CRABS', font=font(19, 'arialbd'), fill=(176, 220, 244), anchor='mm')
EXT_SIGN = p.texture('fs_ext_sign', ext)

# Chalkboard catch menu
menu = Image.new('RGB', (512, 256), (34, 42, 46))
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=(120, 146, 168), width=6)
dmu.text((256, 36), 'TODAY\'S FRESH CATCH', font=font(26, 'georgiab'), fill=(238, 224, 142), anchor='mm')
dmu.line((40, 56, 472, 56), fill=(166, 206, 228), width=2)
menu_rows = [
    ('Pacific Salmon Fillet', '$4.99 / lb'),
    ('Whole Sea Bass', '$3.49 / lb'),
    ('Red Snapper', '$3.99 / lb'),
    ('Gulf Shrimp (Fresh)', '$5.50 / lb'),
    ('Live Rock Crabs', '$6.99 / lb'),
    ('Little Neck Clams', '$2.99 / lb'),
]
for i, (item, pr) in enumerate(menu_rows):
    y = 82 + i * 24
    dmu.text((46, y), item, font=font(19), fill=(236, 240, 238), anchor='lm')
    dmu.text((466, y), pr, font=font(19), fill=(168, 222, 244), anchor='rm')
dmu.text((256, 226), 'Cleaned & filleted while you wait  -  Ice packed free', font=font(13, 'arial'), fill=(198, 212, 220), anchor='mm')
MENU_T = p.texture('fs_menu', menu)

# Signs
sign_tex('fs_crab_card', (256, 128), CARD_YEL, [(0.34, 'LIVE CRABS', .28, RED), (0.72, '$6.99 / LB', .26, NAVY)], border=NAVY)
sign_tex('fs_fz_sign', (256, 128), NAVY, [(0.34, 'FREEZER ROOM', .24, CREAM), (0.72, 'KEEP DOOR SHUT', .18, (242, 198, 122))], border=CREAM)
sign_tex('fs_exit_fz', (256, 128), GREEN, [(0.36, 'PRESS TO EXIT', .24, CREAM), (0.72, 'STAFF ONLY', .18, (226, 240, 220))], border=CREAM)
sign_tex('fs_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, NAVY),
    (0.42, 'Tue - Sat  6 - 6', .11, INK),
    (0.57, 'Sunday  7 - 2', .11, INK),
    (0.72, 'Monday  Closed', .10, RED),
    (0.86, 'Ice & Fresh Bait', .09, NAVY),
], border=NAVY)
# One small joke card
sign_tex('fs_joke', (256, 128), CREAM, [
    (0.32, 'Today\'s Catch:', .20, NAVY),
    (0.68, 'Yesterday\'s bait was worse.', .14, RED),
], border=NAVY)

# August 1992 wall calendar
cal = Image.new('RGB', (256, 256), (242, 240, 234))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=NAVY)
dc.text((128, 28), 'LA PLAYA FISH', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 54), 'AUGUST 1992', font=font(17), fill=(176, 220, 244), anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(14), fill=RED if i == 0 else NAVY, anchor='mm')
dc.line((10, 103, 246, 103), fill=(176, 180, 184), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 120 + r * 22
        if day == 22:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=RED, width=2)
        dc.text((x, y), str(day), font=font(14), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=NAVY, width=4)
CAL_T = p.texture('fs_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell & freezer shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def tiled_wall(axis, at, a0, a1, facing, holes=(), bands=None):
    if bands is None:
        bands = (
            (F, F + 1.20, TILE_B, 0.85, (238, 244, 248)),
            (F + 1.20, F + 1.30, PAINT, 0.5, NAVY),
            (F + 1.30, H, TILE_W, 0.85, (246, 248, 246)),
        )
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
    # Dark slate floor cove skirting strip (avoids openings)
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.06 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.022 * facing))
            lo, hi = ((v0, u0, F), (v1, u1, F + 0.10)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.10))
            m.box(lo, hi, PAINT, (58, 70, 82))


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.08):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                lo, hi = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(lo, hi)
            z = max(z, g1)


# Shop floor & threshold slabs extending flush to outer north wall face
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.4)
flat(DOOR_M_RAW[0], Y1, DOOR_M_RAW[1], 16.64, F, True, FLOOR_T, 1.4)
flat(DOOR_W_RAW[0], Y1, DOOR_W_RAW[1], 16.64, F, True, FLOOR_T, 1.4)
# Freezer floor & doorway threshold slab
flat(FX0, FY0, FX1, FY1, F, True, FLOOR_T, 1.3, colour=(220, 232, 240))
flat(FZ_DOOR[0], FY1, FZ_DOOR[1], Y0, F, True, STEEL, 0.8, colour=(184, 192, 198))
# Ceilings
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 2.2, light=1.18, colour=(242, 248, 250))
flat(FX0, FY0, FX1, FY1, H, False, FREEZER_T, 1.1, light=1.12, colour=(224, 236, 246))

# Solid floor slabs (stop just past outer walls so nothing pokes into sidewalk)
m.solid((X0 - 0.12, Y0 - 0.15, F - 0.12), (X1 + 0.22, 16.64, F))
m.solid((FX0 - 0.12, FY0 - 0.12, F - 0.12), (FX1 + 0.12, Y0, F))

# Main shop walls (white & blue tiles all the way to the ceiling!)
north_holes = [(DOOR_M[0], DOOR_M[1], F, DOOR_M[2]), (DOOR_W[0], DOOR_W[1], F, DOOR_W[2])]
east_holes = [(WIN_E[0], WIN_E[1], WIN_SILL, WIN_HEAD)]
south_holes = [(FZ_DOOR[0], FZ_DOOR[1], F, FZ_DOOR[2])]
tiled_wall(1, Y1, X0, X1, -1, north_holes)
tiled_wall(0, X1, Y0, Y1, -1, east_holes)
tiled_wall(1, Y0, X0, X1, 1, south_holes)
tiled_wall(0, X0, Y0, Y1, 1)

solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes, thick=0.15)
solid_wall(0, X0, Y0, Y1, -1)

# Freezer room walls (ribbed insulated metal panels with frosted trim)
fz_bands = ((F, F + 0.18, STEEL, 0.8, (186, 198, 208)), (F + 0.18, H, FREEZER_T, 1.0, (226, 236, 244)))
tiled_wall(1, FY1, FX0, FX1, -1, south_holes, bands=fz_bands)
tiled_wall(1, FY0, FX0, FX1, 1, bands=fz_bands)
tiled_wall(0, FX0, FY0, FY1, 1, bands=fz_bands)
tiled_wall(0, FX1, FY0, FY1, -1, bands=fz_bands)
solid_wall(1, FY0, FX0, FX1, -1)
solid_wall(0, FX0, FY0, FY1, -1)
solid_wall(0, FX1, FY0, FY1, 1)

# Stainless steel floor drains (wet concrete shop trench drain + behind-counter drain + freezer drain)
m.box((6.75, 14.08, F), (10.15, 14.34, F + 0.012), GRATE_T, (206, 212, 216))
m.box((6.72, 14.05, F), (10.18, 14.08, F + 0.014), STEEL, (124, 130, 136))
m.box((6.72, 14.34, F), (10.18, 14.37, F + 0.014), STEEL, (124, 130, 136))
m.box((10.55, 11.88, F), (10.90, 12.22, F + 0.012), GRATE_T, (198, 204, 210))
m.box((8.20, 9.05, F), (8.60, 9.45, F + 0.012), GRATE_T, (194, 202, 208))

m.make()

# ---------------------------------------------------------------------------------------------------- windows, door frames & doors
sets.glass(p)
frames = sets.Set(p, 'frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)

# East corner window frame + clear glass pane + inset tiled interior sill (offset off cut.frame planes)
for z0, z1 in ((WIN_SILL + 0.005, WIN_SILL + 0.045), (WIN_HEAD - 0.045, WIN_HEAD - 0.005)):
    frames.mesh.box((EAST_GLASS - 0.03, WIN_E[0] + 0.005, z0), (EAST_GLASS + 0.03, WIN_E[1] - 0.005, z1), PAINT, FRAME_BLUE)
for y0, y1 in ((WIN_E[0] + 0.005, WIN_E[0] + 0.045), (WIN_E[1] - 0.045, WIN_E[1] - 0.005), (15.16, 15.20)):
    frames.mesh.box((EAST_GLASS - 0.03, y0, WIN_SILL + 0.005), (EAST_GLASS + 0.03, y1, WIN_HEAD - 0.005), PAINT, FRAME_BLUE)
frames.mesh.box((X1 - 0.055, WIN_E[0] + 0.005, WIN_SILL - 0.038), (EAST_GLASS - 0.032, WIN_E[1] - 0.005, WIN_SILL + 0.002), STEEL, (196, 204, 210))
glass.mesh.face([(EAST_GLASS, WIN_E[0] + 0.005, WIN_SILL + 0.005), (EAST_GLASS, WIN_E[1] - 0.005, WIN_SILL + 0.005),
                 (EAST_GLASS, WIN_E[1] - 0.005, WIN_HEAD - 0.005), (EAST_GLASS, WIN_E[0] + 0.005, WIN_HEAD - 0.005)],
                (-1, 0, 0), 'a51_glass', (214, 228, 236), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((EAST_GLASS - 0.02, WIN_E[0], WIN_SILL), (EAST_GLASS + 0.02, WIN_E[1], WIN_HEAD))

# Painted blue-steel jambs/headers filling exact difference between raw alleydoor6 openings and real door leaves
# Double main door (x = 11.609..13.711, clear 11.71..13.61, top -1.03 up to -1.000)
frames.mesh.box((DOOR_M_RAW[0] - 0.01, Y1 + 0.015, -3.19), (DOOR_M[0], 16.63, DOOR_M_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)
frames.mesh.box((DOOR_M[1], Y1 + 0.015, -3.19), (DOOR_M_RAW[1] + 0.01, 16.63, DOOR_M_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)
frames.mesh.box((DOOR_M[0], Y1 + 0.015, DOOR_M[2]), (DOOR_M[1], 16.63, DOOR_M_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)

# Single west door (x = 5.203..6.234, clear 5.244..6.194, top -1.21 up to -1.117)
frames.mesh.box((DOOR_W_RAW[0] - 0.01, Y1 + 0.015, -3.19), (DOOR_W[0], 16.63, DOOR_W_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)
frames.mesh.box((DOOR_W[1], Y1 + 0.015, -3.19), (DOOR_W_RAW[1] + 0.01, 16.63, DOOR_W_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)
frames.mesh.box((DOOR_W[0], Y1 + 0.015, DOOR_W[2]), (DOOR_W[1], 16.63, DOOR_W_RAW[2] + 0.01), PAINT, FRAME_BLUE, solid=True)

# Stainless steel freezer doorway reveal/frame (y = FY1..Y0)
frames.mesh.box((FZ_DOOR[0] - 0.06, FY1 - 0.01, F), (FZ_DOOR[0], Y0 + 0.01, FZ_DOOR[2] + 0.06), STEEL, (164, 174, 182))
frames.mesh.box((FZ_DOOR[1], FY1 - 0.01, F), (FZ_DOOR[1] + 0.06, Y0 + 0.01, FZ_DOOR[2] + 0.06), STEEL, (164, 174, 182))
frames.mesh.box((FZ_DOOR[0], FY1 - 0.01, FZ_DOOR[2]), (FZ_DOOR[1], Y0 + 0.01, FZ_DOOR[2] + 0.06), STEEL, (164, 174, 182))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (every door swings freely both ways!)
main_door_l = p.door('shop_narrow', (DOOR_M[0], 16.50, F), 0)
main_door_r = p.door('shop_narrow', (DOOR_M[1], 16.50, F), 180)
west_door = p.door('panel_low', (DOOR_W[0], 16.52, F), 0)
freezer_door = p.door('kitchen', (FZ_DOOR[0], 10.875, F), 0)

# Exterior sign mounted flush on the OUTER face of the overhanging driftwood fascia (y = 16.82!)
_sw, _sh, _sd = 2.68, 0.64, 0.05
_sv = np.array([
    [-_sw / 2, _sd, 0.0], [_sw / 2, _sd, 0.0], [_sw / 2, _sd, _sh], [-_sw / 2, _sd, _sh],
    [-_sw / 2, -0.02, 0.0], [_sw / 2, -0.02, 0.0], [_sw / 2, -0.02, _sh], [-_sw / 2, -0.02, _sh],
], float)
_st = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 7, 3], [0, 4, 7], [1, 6, 5], [1, 2, 6], [3, 6, 2], [3, 7, 6], [0, 5, 4], [0, 1, 5]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('fs_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*NAVY, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (DOOR_M_C, 16.82, -0.78))

# ---------------------------------------------------------------------------------------------------- cut snpdpess1_las
parts = []
vis_holes = [
    ((DOOR_M_RAW[0], Y1 - 0.01, -3.19), (DOOR_M_RAW[1], 16.65, DOOR_M_RAW[2])),
    ((DOOR_W_RAW[0], Y1 - 0.01, -3.19), (DOOR_W_RAW[1], 16.65, DOOR_W_RAW[2])),
    ((X1 - 0.01, WIN_E[0], WIN_SILL), (15.22, WIN_E[1], WIN_HEAD)),
]
col_holes = [
    ((DOOR_M_RAW[0], Y1 - 0.01, -3.22), (DOOR_M_RAW[1], 16.90, DOOR_M_RAW[2] + 0.02)),
    ((DOOR_W_RAW[0], Y1 - 0.01, -3.22), (DOOR_W_RAW[1], 16.90, DOOR_W_RAW[2] + 0.02)),
    ((X1 - 0.01, WIN_E[0], WIN_SILL), (15.46, WIN_E[1], WIN_HEAD)),
]
# Cut interior volume of main room + freezer room from the building shell
ROOM_MAIN = ((X0 - 0.02, Y0 - 0.02, -3.175), (X1 + 0.02, Y1 + 0.02, 0.15))
ROOM_FZ = ((FX0 - 0.02, FY0 - 0.02, -3.175), (FX1 + 0.02, Y0 + 0.02, 0.15))
for q in B.parts:
    q = cut.part(q, *ROOM_MAIN, **p.in_building(B))
    q = cut.part(q, *ROOM_FZ, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)
# Add stucco reveal linings around cut openings matching snpdpess1_las outer texture (sanpedowd5)
parts.append(cut.frame((DOOR_M_RAW[0], Y1, -3.18), (DOOR_M_RAW[1], 16.625, DOOR_M_RAW[2]), 1, 'sanpedowd5', uv=0.25))
parts.append(cut.frame((DOOR_W_RAW[0], Y1, -3.18), (DOOR_W_RAW[1], 16.625, DOOR_W_RAW[2]), 1, 'sanpedowd5', uv=0.25))
parts.append(cut.frame((X1, WIN_E[0], WIN_SILL), (15.188, WIN_E[1], WIN_HEAD), 0, 'sanpedowd5', uv=0.25))

solid = cut.collision(B.collision, *ROOM_MAIN, **p.in_building(B))
solid = cut.collision(solid, *ROOM_FZ, **p.in_building(B))
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- mesh helpers
def round_dial(mesh, cx, cy, cz, r, normal_y, texture, light=1.15, sides=14):
    """A crisp circular dial face (no white square corners)."""
    angles = [k * 2 * math.pi / sides for k in range(sides)]
    if normal_y > 0:
        pts = [(cx + r * math.cos(a), cy, cz + r * math.sin(a)) for a in angles]
        uvs = [(0.5 - 0.48 * math.cos(a), 0.5 - 0.48 * math.sin(a)) for a in angles]
    else:
        pts = [(cx - r * math.cos(a), cy, cz + r * math.sin(a)) for a in angles]
        uvs = [(0.5 - 0.48 * math.cos(a), 0.5 - 0.48 * math.sin(a)) for a in angles]
    mesh.face(pts, (0, normal_y, 0), texture, uv=uvs, light=light)


def add_fish(mesh, cx, cy, z, length=0.46, angle=0.0, body_col=(156, 178, 198), belly_col=(218, 226, 232), fin_col=(104, 128, 152), slope_y=0.0):
    """A clean sculpted whole fish lying flush along a sloped ice bed."""
    ca, sa = math.cos(angle), math.sin(angle)
    def pt(lx, ly, lz=0):
        dx = lx * ca - ly * sa
        dy = lx * sa + ly * ca
        return (cx + dx, cy + dy, z + lz + slope_y * dy)
    hw = length * 0.145
    hh = length * 0.082
    # Head-to-shoulder & shoulder-to-tail tapered body sitting proudly on top of the ice
    mesh.rod(pt(-length * 0.34, 0, hh * 0.65), pt(-length * 0.06, 0, hh * 0.72), hw * 0.44, PAINT, body_col, sides=7, end_radius=hw * 0.94)
    mesh.rod(pt(-length * 0.06, 0, hh * 0.72), pt(length * 0.28, 0, hh * 0.56), hw * 0.94, PAINT, body_col, sides=7, end_radius=hw * 0.24)
    # Pale belly flank
    mesh.rod(pt(-length * 0.20, hw * 0.28, hh * 0.48), pt(length * 0.14, hw * 0.22, hh * 0.42), hw * 0.36, PAINT, belly_col, sides=5, end_radius=hw * 0.18)
    # Dorsal & tail fins
    tail = [pt(length * 0.25, 0, hh * 0.56), pt(length * 0.44, hw * 0.72, hh * 0.66), pt(length * 0.44, -hw * 0.72, hh * 0.48)]
    mesh.face(tail, (0, 0, 1), PAINT, fin_col)
    mesh.face(tail[::-1], (0, 0, -1), PAINT, fin_col)
    dorsal = [pt(-length * 0.08, -hw * 0.35, hh * 1.05), pt(length * 0.12, -hw * 0.35, hh * 0.95), pt(length * 0.05, -hw * 0.95, hh * 0.65)]
    mesh.face(dorsal, (0, 0, 1), PAINT, fin_col)
    mesh.face(dorsal[::-1], (0, 0, -1), PAINT, fin_col)
    # Dark eye
    mesh.rod(pt(-length * 0.22, -hw * 0.32, hh * 0.92), pt(-length * 0.22, -hw * 0.32, hh * 1.24), 0.013, PAINT, (22, 24, 28), sides=5)


def add_crab(mesh, cx, cy, z, r=0.075, col=CRAB_ORANGE):
    """A compact live rock crab with shell, claws and splayed legs."""
    mesh.rod((cx, cy, z), (cx, cy, z + 0.042), r, PAINT, col, sides=7, end_radius=r * 0.82)
    # front pincer claws
    for side in (-1, 1):
        mesh.rod((cx + side * r * 0.6, cy - r * 0.55, z + 0.025), (cx + side * r * 1.15, cy - r * 1.15, z + 0.028),
                 0.016, PAINT, CRAB_DARK, sides=5, end_radius=0.026)
        # 3 pairs of splayed legs
        for ly in (-0.02, 0.02, 0.055):
            mesh.rod((cx + side * r * 0.8, cy + ly, z + 0.025), (cx + side * (r + 0.065), cy + ly * 1.7, z + 0.008),
                     0.007, PAINT, CRAB_DARK, sides=4)


def add_fish_crate(mesh, x0, y0, z0, w=0.58, d=0.40, h=0.22, col=(48, 106, 168), with_ice=False):
    """Plastic fish delivery crate with rim lip and optional crushed ice + fish tails."""
    mesh.box((x0, y0, z0), (x0 + w, y0 + d, z0 + h), PAINT, col)
    mesh.box((x0 - 0.015, y0 - 0.015, z0 + h - 0.03), (x0 + w + 0.015, y0 + d + 0.015, z0 + h), PAINT,
             tuple(min(255, c + 24) for c in col))
    if with_ice:
        mesh.box((x0 + 0.03, y0 + 0.03, z0 + h - 0.015), (x0 + w - 0.03, y0 + d - 0.03, z0 + h + 0.02), ICE_T, (236, 246, 252))


def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d' % number, (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# ---------------------------------------------------------------------------------------------------- main ice display counter + till station
# Runs E-W from x = 6.65 to x = 11.35 (4.70 m total), y = 12.80..13.86 (1.06 m deep).
# Leaves a wide straight walkway from the double entrance door (12.66) past the east end straight to the freezer door (8.40)!
CTR_X, CTR_Y = 9.00, 13.33
cs = sets.Set(p, 'ice counter', (CTR_X, CTR_Y, F), 270, 10)
cm = cs.mesh
# With facing=270: Set local coords are EXACTLY aligned with building coords!
# local x = world x - 9.00 (-2.35..+2.35), local y = world y - 13.33 (-0.53..+0.53)
# Customer front is +y (+0.53, facing north into shop!), clerk back is -y (-0.53, south!).

# Base tiled counter front & sides (blue lower, white upper, navy kickplate)
cm.box((-2.35, -0.52, 0.0), (2.35, 0.52, 0.11), PAINT, (52, 66, 80))                   # recessed kickplate
cm.box((-2.35, -0.50, 0.11), (2.35, 0.54, 0.80), TILE_B, (236, 244, 248))             # blue ceramic base
cm.box((-2.36, 0.53, 0.80), (2.36, 0.56, 0.88), PAINT, NAVY)                          # navy lip bumper
cm.box((-2.38, -0.54, 0.86), (2.38, 0.56, 0.93), STEEL, (192, 198, 204))              # stainless counter deck

# --- Left 3.30 m (local x = -2.30..0.98): sloped crushed-ice fish display bed ---
ICE_X0, ICE_X1 = -2.30, 0.98
# Stainless steel ice-well lip
cm.box((ICE_X0 - 0.04, -0.46, 0.93), (ICE_X1 + 0.04, 0.48, 0.98), STEEL, (176, 184, 190))
# Sloped ice slab (higher at clerk side -y so customers see every fish clearly!)
cm.face([(ICE_X0, 0.44, 0.97), (ICE_X1, 0.44, 0.97), (ICE_X1, -0.42, 1.18), (ICE_X0, -0.42, 1.18)],
        (0, 0.24, 0.97), ICE_T, (240, 248, 255), tile=0.7, light=1.18)
# Ice back wall lip facing clerk
cm.box((ICE_X0 - 0.02, -0.46, 0.93), (ICE_X1 + 0.02, -0.41, 1.20), STEEL, (182, 190, 196))
# Side end caps of ice bed
cm.box((ICE_X0 - 0.04, -0.46, 0.93), (ICE_X0, 0.46, 1.19), STEEL, (182, 190, 196))
cm.box((ICE_X1, -0.46, 0.93), (ICE_X1 + 0.04, 0.46, 1.19), STEEL, (182, 190, 196))
# Extra bumpy crushed ice mounds
for mx, my, mr in ((-1.95, 0.1, 0.19), (-1.20, -0.08, 0.18), (-0.42, 0.08, 0.20), (0.38, -0.05, 0.17)):
    mz = 0.97 + (0.44 - my) / 0.86 * 0.21
    cm.rod((mx, my, mz - 0.02), (mx, my, mz + 0.03), mr, ICE_T, (238, 248, 255), sides=7, end_radius=mr * 0.55)

# Whole fish rows tilted parallel to the sloped ice bed!
SLOPE_Y = -0.21 / 0.86

def ice_z(ly):
    return 0.97 + (0.44 - ly) / 0.86 * 0.21 + 0.025

# Salmon (pinkish-silver)
for i in range(3):
    add_fish(cm, -2.02 + i * 0.28, 0.02, ice_z(0.02), length=0.48, angle=math.pi / 2 + 0.10 * (i - 1),
             body_col=(186, 134, 126), belly_col=(228, 212, 206), fin_col=(128, 92, 90), slope_y=SLOPE_Y)
# Sea bass (cool silvery-blue)
for i in range(3):
    add_fish(cm, -1.16 + i * 0.25, 0.05, ice_z(0.05), length=0.44, angle=math.pi / 2 - 0.08,
             body_col=(142, 166, 186), belly_col=(218, 226, 232), fin_col=(92, 114, 134), slope_y=SLOPE_Y)
# Red snapper (warm coral-pink)
for i in range(3):
    add_fish(cm, -0.36 + i * 0.25, 0.03, ice_z(0.03), length=0.42, angle=math.pi / 2 + 0.08,
             body_col=(206, 98, 86), belly_col=(236, 210, 202), fin_col=(168, 66, 56), slope_y=SLOPE_Y)
# Sloped white fillet butcher tray (conforms to ice angle so all 3 salmon fillets sit clearly on top!)
cm.face([(0.24, 0.24, ice_z(0.24) + 0.005), (0.60, 0.24, ice_z(0.24) + 0.005),
         (0.60, -0.26, ice_z(-0.26) + 0.005), (0.24, -0.26, ice_z(-0.26) + 0.005)],
        (0, 0.24, 0.97), PAINT, (242, 244, 246))
for fy in (-0.14, 0.0, 0.13):
    fz_ = ice_z(fy) + 0.012
    cm.rod((0.29, fy, fz_ + 0.012), (0.55, fy, fz_ + 0.012), 0.034, PAINT, (228, 138, 118), sides=6)
# Sloped stainless shrimp tray with mound of bright pink shrimp fully visible above ice!
cm.face([(0.64, 0.24, ice_z(0.24) + 0.005), (0.94, 0.24, ice_z(0.24) + 0.005),
         (0.94, -0.26, ice_z(-0.26) + 0.005), (0.64, -0.26, ice_z(-0.26) + 0.005)],
        (0, 0.24, 0.97), STEEL, (186, 194, 200))
for k in range(12):
    sx = 0.68 + (k % 3) * 0.085
    sy = -0.18 + (k // 3) * 0.115
    sz_ = ice_z(sy) + 0.022
    cm.rod((sx, sy, sz_), (sx + 0.045, sy + 0.028, sz_ + 0.016), 0.024, PAINT, (236, 136, 118), sides=6)
# Scattered lemon halves along front ice edge
for lx in (-2.08, -1.32, -0.45, 0.12):
    cm.rod((lx, 0.30, ice_z(0.30)), (lx, 0.30, ice_z(0.30) + 0.030), 0.032, PAINT, (238, 212, 68), sides=8)

# Slim vertical sneeze-guard uprights + overhead price-card rail (stainless steel)
for px in (ICE_X0 - 0.02, -0.66, ICE_X1 + 0.02):
    cm.box((px - 0.022, 0.44, 0.93), (px + 0.022, 0.48, 2.26), STEEL, (172, 180, 186))
# Top crossbar supporting hanging price cards & hanging dial scale
cm.rod((ICE_X0 - 0.04, 0.40, 2.24), (ICE_X1 + 0.04, 0.40, 2.24), 0.018, STEEL, (180, 188, 194), sides=6)
# Slim horizontal upper hood bar (clear front vertical glass only sits underneath)
cm.box((ICE_X0 - 0.04, 0.22, 1.44), (ICE_X1 + 0.04, 0.49, 1.47), STEEL, (186, 194, 200))

# Hanging paper price cards on twine strings (textured BOTH front and back!)
for i, (texname, *_rest) in enumerate(PRICE_CARDS):
    cx = -1.96 + i * 0.53
    cz = 2.02 + (0.04 if i % 2 else -0.02)
    cm.rod((cx, 0.40, 2.02 + 0.12), (cx, 0.40, 2.24), 0.004, PAINT, (186, 168, 134), sides=4)
    cm.box((cx - 0.16, 0.388, cz - 0.11), (cx + 0.16, 0.412, cz + 0.11), PAINT, CREAM,
           faces={'y': dict(texture=texname, colour=(255, 255, 255), fit=True),
                  'Y': dict(texture=texname, colour=(255, 255, 255), fit=True)})

# Hanging dial fish scale suspended over the right half of the ice counter
SC_X, SC_Y = 0.42, 0.10
cm.rod((SC_X, 0.40, 2.24), (SC_X, SC_Y, 2.24), 0.014, STEEL, (164, 172, 178), sides=5)  # arm
cm.rod((SC_X, SC_Y, 1.88), (SC_X, SC_Y, 2.24), 0.007, STEEL, (124, 130, 136), sides=5) # chain
cm.rod((SC_X, SC_Y - 0.035, 1.76), (SC_X, SC_Y + 0.035, 1.76), 0.128, STEEL, (188, 194, 198), sides=14) # steel dial body
round_dial(cm, SC_X, SC_Y + 0.038, 1.76, 0.116, 1, SCALE_T, light=1.15)
round_dial(cm, SC_X, SC_Y - 0.038, 1.76, 0.116, -1, SCALE_T, light=1.15)
# 3 chains down to stainless weighing pan
for ca in (0, 2 * math.pi / 3, 4 * math.pi / 3):
    cm.rod((SC_X, SC_Y, 1.635), (SC_X + 0.14 * math.cos(ca), SC_Y + 0.14 * math.sin(ca), 1.44),
           0.004, STEEL, (140, 146, 152), sides=4)
cm.rod((SC_X, SC_Y, 1.425), (SC_X, SC_Y, 1.45), 0.16, STEEL, (206, 212, 218), sides=12, end_radius=0.18)

# --- Right 1.37 m (local x = 1.02..2.35): dry wrap & register station ---
# Countertop butcher scale beside the till
cm.box((1.10, -0.18, 0.93), (1.42, 0.14, 1.06), STEEL, (186, 194, 200))
cm.rod((1.26, -0.02, 1.06), (1.26, -0.02, 1.12), 0.135, STEEL, (210, 216, 222), sides=10)
cm.rod((1.26, -0.06, 1.22), (1.26, 0.02, 1.22), 0.105, STEEL, (186, 194, 200), sides=14)
cm.box((1.21, -0.05, 1.06), (1.31, 0.01, 1.14), STEEL, (182, 190, 196))
round_dial(cm, 1.26, 0.024, 1.22, 0.094, 1, SCALE_T, light=1.12)
round_dial(cm, 1.26, -0.064, 1.22, 0.094, -1, SCALE_T, light=1.12)
# Brown butcher-paper roll dispenser
cm.box((2.04, -0.36, 0.93), (2.30, -0.12, 1.18), STEEL, (92, 98, 106))
cm.rod((2.06, -0.24, 1.07), (2.28, -0.24, 1.07), 0.072, PAINT, (198, 170, 128), sides=10)
# Wooden filleting board on clerk side behind dry station
cm.box((1.08, -0.46, 0.93), (1.52, -0.22, 0.96), WOOD, (208, 174, 130))

cs.mesh.solid((-2.38, -0.54, 0), (2.38, 0.56, 0.93))
cs.mesh.solid((ICE_X0 - 0.04, -0.46, 0.93), (ICE_X1 + 0.04, 0.48, 1.47))
cs.occupies((-2.38, -0.54, 0), (2.38, 0.56, 2.26))
cs.mesh.make()

# Clear vertical front sneeze-guard glass only
cglass = sets.Set(p, 'sneeze glass', (CTR_X, CTR_Y, F), 270, 11)
cglass.mesh.face([(ICE_X0, 0.47, 0.98), (ICE_X1, 0.47, 0.98), (ICE_X1, 0.47, 1.44), (ICE_X0, 0.47, 1.44)],
                 (0, 1, 0), 'a51_glass', (218, 234, 244), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cglass.mesh.make(glass=True)

# Compact shop till 1514 (keys at +y in model space; Set facing=90 rotates by 180 deg so keys face SOUTH toward clerk!)
prop(1514, CTR_X + 1.72, CTR_Y + 0.06, 90, z=F + 0.93, collide=False)

# ---------------------------------------------------------------------------------------------------- live crab tank (east wall)
# Positioned at x = 14.22..14.94, y = 11.45..13.25 -> clear of east corner window (14.48..15.88) & 1.47 m from counter!
tank = sets.Set(p, 'crab tank', (14.58, 12.35, F), 270, 20)
tm = tank.mesh
# Base blue steel filter cabinet (0.72 deep x 1.80 wide x 0.88 tall)
tm.box((-0.36, -0.90, 0.0), (0.36, 0.90, 0.88), PAINT, (42, 74, 108))
for ly in (-0.42, 0.42):
    tm.box((-0.375, ly - 0.36, 0.10), (-0.35, ly + 0.36, 0.78), PAINT, (54, 92, 130))
# Sand & dark rock bottom inside tank (positioned clear of every crab!)
tm.box((-0.32, -0.84, 0.88), (0.32, 0.84, 0.97), PAINT, (186, 174, 142))
for rx, ry, rr, rh in ((0.10, -0.48, 0.11, 0.12), (0.12, 0.16, 0.13, 0.14), (0.08, 0.58, 0.10, 0.11)):
    tm.rod((rx, ry, 0.96), (rx, ry, 0.96 + rh), rr, PAINT, (84, 88, 92), sides=7, end_radius=rr * 0.58)
# Corner bubbling air-stone riser tube
tm.rod((0.18, -0.74, 0.96), (0.18, -0.74, 1.62), 0.018, STEEL, (192, 224, 238), sides=6)
for bz in (1.10, 1.24, 1.38, 1.50):
    tm.rod((0.18, -0.74, bz), (0.18, -0.74, bz + 0.03), 0.025, PAINT, (230, 246, 255), sides=5)
# 8 bright orange-red live rock crabs (all completely clear of rocks!)
crab_spots = [
    (-0.18, -0.66, 0.97), (-0.12, -0.34, 0.97), (-0.16, -0.06, 0.97), (0.14, -0.14, 0.97),
    (-0.14, 0.20, 0.97), (-0.16, 0.46, 0.97), (-0.14, 0.70, 0.97), (0.12, 0.16, 1.10),
]
for cx, cy, cz in crab_spots:
    add_crab(tm, cx, cy, cz, r=0.072)
# Steel corner uprights & illuminated blue aquarium hood
for fx in (-0.34, 0.34):
    for fy in (-0.88, 0.88):
        tm.box((fx - 0.025, fy - 0.025, 0.88), (fx + 0.025, fy + 0.025, 1.68), STEEL, (70, 78, 86))
tm.box((-0.36, -0.90, 1.64), (0.36, 0.90, 1.80), PAINT, NAVY)
# Glowing tank light strip underneath hood
tm.face([(-0.24, -0.78, 1.638), (0.24, -0.78, 1.638), (0.24, 0.78, 1.638), (-0.24, 0.78, 1.638)],
        (0, 0, -1), PAINT, (158, 226, 252), light=1.45)
# Back teal water-painted wall inside aquarium
tm.face([(0.32, -0.86, 0.96), (0.32, 0.86, 0.96), (0.32, 0.86, 1.64), (0.32, -0.86, 1.64)],
        (-1, 0, 0), PAINT, (58, 134, 158), light=1.12)
# Price card mounted on hood front
tm.box((-0.385, -0.30, 1.64), (-0.36, 0.30, 1.94), PAINT, NAVY,
       faces={'x': dict(texture='fs_crab_card', colour=(255, 255, 255), fit=True)})
tm.solid((-0.36, -0.90, 0), (0.36, 0.90, 1.80))
tank.occupies((-0.36, -0.90, 0), (0.36, 0.90, 1.95))
tm.make()

# Vertical tinted water-glass panels on the 3 open sides of the crab tank
tglass = sets.Set(p, 'crab glass', (14.58, 12.35, F), 270, 21)
tglass.mesh.face([(-0.33, -0.86, 0.96), (-0.33, 0.86, 0.96), (-0.33, 0.86, 1.64), (-0.33, -0.86, 1.64)],
                 (-1, 0, 0), 'a51_glass', (126, 204, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
tglass.mesh.face([(-0.33, 0.86, 0.96), (0.33, 0.86, 0.96), (0.33, 0.86, 1.64), (-0.33, 0.86, 1.64)],
                 (0, 1, 0), 'a51_glass', (126, 204, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
tglass.mesh.face([(-0.33, -0.86, 0.96), (0.33, -0.86, 0.96), (0.33, -0.86, 1.64), (-0.33, -0.86, 1.64)],
                 (0, -1, 0), 'a51_glass', (126, 204, 224), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
tglass.mesh.make(glass=True)

# ---------------------------------------------------------------------------------------------------- south wall behind counter: sink, aprons, boots
# Stainless prep & gutting sink counter (x = 9.55..12.05, y = 10.95..11.55 -> 1.25 m clear to counter!)
sink = sets.Set(p, 'prep sink', (10.80, Y0 + 0.30, F), 270, 30)
sm = sink.mesh
sm.box((-1.25, -0.29, 0.0), (1.25, 0.29, 0.86), STEEL, (158, 166, 174))
sm.box((-1.28, -0.30, 0.86), (1.28, 0.30, 0.90), STEEL, (194, 200, 206))
sm.box((-1.28, -0.30, 0.90), (1.28, -0.25, 1.12), STEEL, (186, 192, 198))  # backsplash
# Deep wash basin cutout look + dark drain
sm.box((-0.25, -0.16, 0.90), (0.55, 0.20, 0.915), STEEL, (88, 96, 104))
sm.rod((0.15, 0.02, 0.915), (0.15, 0.02, 0.922), 0.04, STEEL, (34, 38, 42), sides=8)
# Wooden filleting board + fish + sponge
sm.box((-1.08, -0.14, 0.90), (-0.42, 0.20, 0.93), WOOD, (206, 172, 128))
add_fish(sm, -0.75, 0.02, 0.93, length=0.40, angle=0.08)
sm.box((0.76, -0.12, 0.90), (0.98, 0.08, 0.99), PAINT, (236, 206, 68))  # yellow sponge/soap
# Magnetic knife strip mounted cleanly on white ceramic tiles above backsplash
sm.box((-1.04, -0.30, 1.46), (-0.46, -0.27, 1.51), STEEL, (52, 56, 62))
for kx in (-0.94, -0.78, -0.62):
    sm.box((kx - 0.016, -0.28, 1.30), (kx + 0.016, -0.26, 1.47), STEEL, (204, 210, 216))
    sm.box((kx - 0.020, -0.28, 1.47), (kx + 0.020, -0.255, 1.58), PAINT, (38, 38, 42))
sm.solid((-1.28, -0.30, 0), (1.28, 0.30, 0.90))
sink.occupies((-1.28, -0.30, 0), (1.28, 0.30, 1.45))
sm.make()
sets.tap(p, (10.95, Y0 + 0.14, F + 0.90), 90, seed=31)

# Wall-mounted rubber apron rack + 3 hanging rubber butcher aprons + 2 pairs of rubber deck boots (x = 12.40..13.80, y = Y0)
aprons = sets.Set(p, 'rubber aprons', (13.10, Y0 + 0.10, F), 270, 32)
am = aprons.mesh
am.box((-0.72, -0.09, 1.78), (0.72, -0.03, 1.88), STEEL, (124, 132, 140))  # peg rail
for i, (ax, acol) in enumerate(((-0.46, YELLOW_APRON), (0.0, ORANGE_APRON), (0.46, BLUE_APRON))):
    am.rod((ax, -0.04, 1.83), (ax, 0.04, 1.83), 0.016, STEEL, (194, 200, 206), sides=6)  # peg
    # neck strap loop
    am.rod((ax - 0.07, 0.03, 1.66), (ax, 0.03, 1.83), 0.012, PAINT, acol, sides=5)
    am.rod((ax + 0.07, 0.03, 1.66), (ax, 0.03, 1.83), 0.012, PAINT, acol, sides=5)
    # chest bib & long skirt (slightly staggered wave for realism!)
    depth = 0.03 + 0.015 * (i % 2)
    am.box((ax - 0.14, 0.01, 1.38), (ax + 0.14, 0.01 + depth, 1.67), PAINT, acol)
    am.box((ax - 0.19, 0.01, 0.80), (ax + 0.19, 0.02 + depth, 1.39), PAINT, acol)
    # waist ties drooping at sides
    am.rod((ax - 0.19, 0.03, 1.36), (ax - 0.24, 0.06, 1.06), 0.01, PAINT, acol, sides=4)
    am.rod((ax + 0.19, 0.03, 1.36), (ax + 0.24, 0.06, 1.06), 0.01, PAINT, acol, sides=4)
# Slatted wooden duckboard + 2 pairs of rubber deck boots underneath!
am.box((-0.68, -0.08, 0.0), (0.68, 0.34, 0.04), WOOD, (176, 146, 108))
for bx, bcol in ((-0.42, (230, 232, 224)), (-0.24, (230, 232, 224)), (0.20, (218, 184, 52)), (0.38, (218, 184, 52))):
    am.rod((bx, 0.10, 0.04), (bx, 0.10, 0.36), 0.058, PAINT, bcol, sides=7)
    am.box((bx - 0.058, 0.04, 0.04), (bx + 0.058, 0.24, 0.12), PAINT, bcol)
    am.box((bx - 0.062, 0.03, 0.04), (bx + 0.062, 0.245, 0.065), PAINT, (52, 54, 58))  # dark tread sole
am.solid((-0.72, -0.09, 0), (0.72, 0.34, 0.38))
aprons.occupies((-0.72, -0.09, 0), (0.72, 0.34, 1.90))
am.make()

# Small insulated ice chest west of freezer door (x = 6.46..7.34, clear of shelves free space & freezer door!)
west_back = sets.Set(p, 'ice chest', (6.90, Y0 + 0.32, F), 270, 34)
wm = west_back.mesh
wm.box((-0.44, -0.28, 0.0), (0.44, 0.28, 0.56), PAINT, (232, 238, 242))
wm.box((-0.46, -0.30, 0.56), (0.46, 0.30, 0.64), PAINT, (46, 108, 168))
wm.box((-0.14, 0.28, 0.26), (0.14, 0.31, 0.34), STEEL, (164, 172, 180))
wm.solid((-0.46, -0.30, 0), (0.46, 0.30, 0.64))
west_back.occupies((-0.46, -0.30, 0), (0.46, 0.30, 0.70))
wm.make()

# ---------------------------------------------------------------------------------------------------- west wall: dry goods shelves & delivery crates
sets.shelves(p, (X0, 12.50, F), 0, units=2, levels=4, height=1.95, goods=('soup', 'preserves', 'paper'),
             frame=STEEL, colour=(168, 178, 186), seed=44)

crates = sets.Set(p, 'crates pallet', (5.05, 14.35, F), 270, 45)
crm = crates.mesh
crm.box((-0.34, -0.45, 0.0), (0.34, 0.45, 0.09), WOOD, (168, 134, 94))
add_fish_crate(crm, -0.29, -0.38, 0.09, w=0.58, d=0.40, h=0.22, col=(46, 104, 164), with_ice=False)
add_fish_crate(crm, -0.29, -0.38, 0.31, w=0.58, d=0.40, h=0.22, col=(56, 122, 178), with_ice=True)
add_fish_crate(crm, -0.29, 0.06, 0.09, w=0.58, d=0.38, h=0.22, col=(218, 224, 228), with_ice=False)
add_fish_crate(crm, -0.29, 0.06, 0.31, w=0.58, d=0.38, h=0.22, col=(46, 104, 164), with_ice=True)
crm.solid((-0.34, -0.45, 0), (0.34, 0.45, 0.56))
crates.occupies((-0.34, -0.45, 0), (0.34, 0.45, 0.65))
crm.make()

# Wooden waiting bench tucked between the two north doors (x = 7.75..9.55, y = 15.88..16.34)
bench = sets.Set(p, 'waiting bench', (8.65, Y1 - 0.25, F), 270, 46)
bm = bench.mesh
bm.box((-0.88, -0.20, 0.42), (0.88, 0.20, 0.46), WOOD, (192, 156, 114))
bm.box((-0.88, 0.14, 0.46), (0.88, 0.20, 0.86), WOOD, (186, 148, 108))
for lx in (-0.76, 0.70):
    bm.box((lx, -0.18, 0.0), (lx + 0.08, 0.18, 0.42), PAINT, NAVY)
bm.solid((-0.88, -0.20, 0), (0.88, 0.20, 0.86))
bench.occupies((-0.88, -0.20, 0), (0.88, 0.20, 0.88))
bm.make()

# ---------------------------------------------------------------------------------------------------- freezer room interior (back!)
fz = sets.Set(p, 'freezer gear', (0, 0, F), 270, 50)
fm = fz.mesh

# West galvanized steel rack (x = 6.04..6.64, y = 7.55..10.15)
for ry in (7.60, 8.85, 10.10):
    for rx in (6.06, 6.60):
        fm.box((rx - 0.02, ry - 0.02, 0.0), (rx + 0.02, ry + 0.02, 2.02), STEEL, (148, 158, 166))
for sz in (0.18, 0.82, 1.44):
    fm.box((6.04, 7.56, sz), (6.64, 10.14, sz + 0.03), STEEL, (168, 178, 186))
# Boxes & fish crates on west rack
for i, ry in enumerate((7.70, 8.40, 9.10)):
    add_fish_crate(fm, 6.08, ry, 0.21, w=0.52, d=0.52, h=0.24, col=(48, 106, 168), with_ice=False)
    fm.box((6.08, ry + 0.04, 0.85), (6.58, ry + 0.50, 1.15), FBOX_T, (255, 255, 255), fit=True)
    fm.box((6.10, ry + 0.06, 1.47), (6.56, ry + 0.46, 1.76), ICE_T, (206, 232, 248))
fm.solid((6.04, 7.56, 0), (6.64, 10.14, 2.02))

# East galvanized steel rack (x = 10.16..10.76, y = 7.55..10.15)
for ry in (7.60, 8.85, 10.10):
    for rx in (10.20, 10.74):
        fm.box((rx - 0.02, ry - 0.02, 0.0), (rx + 0.02, ry + 0.02, 2.02), STEEL, (148, 158, 166))
for sz in (0.18, 0.82, 1.44):
    fm.box((10.16, 7.56, sz), (10.76, 10.14, sz + 0.03), STEEL, (168, 178, 186))
for i, ry in enumerate((7.70, 8.45, 9.15)):
    fm.box((10.20, ry + 0.02, 0.21), (10.72, ry + 0.54, 0.52), FBOX_T, (255, 255, 255), fit=True)
    add_fish_crate(fm, 10.20, ry + 0.02, 0.85, w=0.52, d=0.52, h=0.24, col=(218, 224, 230), with_ice=True)
    fm.box((10.22, ry + 0.06, 1.47), (10.70, ry + 0.48, 1.74), FBOX_T, (255, 255, 255), fit=True)
fm.solid((10.16, 7.56, 0), (10.76, 10.14, 2.02))

# Back wooden pallet with big translucent blocks of ice & crates (x = 7.18..9.62, y = 7.22..8.12)
fm.box((7.18, 7.22, 0.0), (9.62, 8.12, 0.12), WOOD, (158, 128, 92))
# Stacked clear-blue ice blocks
for ix, iz in ((7.30, 0.12), (7.86, 0.12), (7.58, 0.50)):
    fm.box((ix, 7.30, iz), (ix + 0.48, 7.82, iz + 0.36), ICE_T, (192, 228, 248))
# Frozen catch boxes beside ice blocks
for bx in (8.52, 9.04):
    fm.box((bx, 7.28, 0.12), (bx + 0.46, 7.80, 0.44), FBOX_T, (255, 255, 255), fit=True)
    fm.box((bx, 7.30, 0.44), (bx + 0.46, 7.80, 0.76), FBOX_T, (255, 255, 255), fit=True)
fm.solid((7.18, 7.22, 0), (9.62, 8.12, 0.88))

# Overhead industrial evaporator blower unit on freezer back wall (twin circular fans + copper pipe)
fm.box((7.35, 7.22, 2.18), (9.45, 7.88, 2.74), STEEL, (186, 198, 208))
for fx in (7.88, 8.92):
    fm.rod((fx, 7.88, 2.46), (fx, 7.93, 2.46), 0.21, STEEL, (46, 52, 58), sides=12)
    fm.rod((fx, 7.92, 2.46), (fx, 7.95, 2.46), 0.17, STEEL, (118, 126, 134), sides=10)
    fm.rod((fx, 7.95, 2.46), (fx, 7.96, 2.46), 0.05, STEEL, (64, 70, 76), sides=8)
# Copper refrigerant lines running to ceiling
for px in (7.48, 7.56):
    fm.rod((px, 7.50, 2.74), (px, 7.50, H - F), 0.016, PAINT, (182, 114, 72), sides=6)

fz.occupies((6.04, 7.22, 0), (10.76, 10.14, 2.74))
fz.mesh.make()

# ---------------------------------------------------------------------------------------------------- signs, map, calendar, mats
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 60)
    q = [(-width / 2, -0.018, z - F - height / 2), (width / 2, -0.018, z - F - height / 2),
         (width / 2, -0.018, z - F + height / 2), (-width / 2, -0.018, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    s.mesh.make()


# South wall facing north (+y -> facing=90 in Set coords since Set front -y turns to +y!)
hang(10.80, Y0 + 0.005, F + 2.15, 90, MENU_T, 1.80, 0.90, 'menu')
hang(8.40, Y0 + 0.005, F + 2.40, 90, 'fs_fz_sign', 0.92, 0.44, 'fz_sign')
hang(9.28, Y0 + 0.005, F + 1.62, 90, 'fs_joke', 0.46, 0.24, 'joke')
# Round freezer dial thermometer on south wall beside door
th_s = sets.Set(p, 'thermometer', (7.32, Y0 + 0.025, F + 1.68), 270, 62)
th_s.mesh.rod((0, -0.02, 0), (0, 0.015, 0), 0.175, STEEL, (124, 134, 144), sides=16)
round_dial(th_s.mesh, 0, 0.018, 0, 0.162, 1, THERM_T, light=1.12, sides=16)
th_s.mesh.make()
# Freezer interior exit sign facing south (-y -> facing=270)
hang(9.22, FY1 - 0.005, F + 1.62, 270, 'fs_exit_fz', 0.44, 0.22, 'exit_fz')
# North wall between doors facing south (-y -> facing=270)
hang(10.45, Y1 - 0.005, F + 1.65, 270, 'fs_hours', 0.44, 0.44, 'hours')
hang(7.15, Y1 - 0.005, F + 1.65, 270, CAL_T, 0.48, 0.48, 'calendar')
# Framed Los Santos harbor map on west wall facing east (+x -> facing=0)
sets.picture(p, (X0, 14.55, F), 0, image=pictures.state_map((1400, -2800), (3000, -1400), (512, 384)),
             width=0.96, height=0.72, z=1.82, mount=0.03, frame=NAVY)

# Ribbed rubber doormats inside both exterior doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(DOOR_M_C - 0.85, 15.52, F + 0.005), (DOOR_M_C + 0.85, 15.52, F + 0.005),
                (DOOR_M_C + 0.85, 16.32, F + 0.005), (DOOR_M_C - 0.85, 16.32, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_W_C - 0.46, 15.58, F + 0.005), (DOOR_W_C + 0.46, 15.58, F + 0.005),
                (DOOR_W_C + 0.46, 16.32, F + 0.005), (DOOR_W_C - 0.46, 16.32, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Bright twin fluorescent tube lights (sales room cool white, freezer icy blue-white!)
sets.ceiling_lamps(p, (9.80, 14.70, F), 270, H - F, rows=1, columns=3, spacing=(3.1, 2.0), style='tube', colour=(238, 250, 255))
sets.ceiling_lamps(p, (9.80, 12.15, F), 270, H - F, rows=1, columns=2, spacing=(4.2, 2.0), style='tube', colour=(238, 250, 255))
sets.ceiling_lamps(p, (8.40, 9.10, F), 270, H - F, rows=2, columns=1, spacing=(2.0, 1.8), style='tube', colour=(206, 234, 255))

# ---------------------------------------------------------------------------------------------------- people (clerk + 2 locals + wandering shoppers)
CLERK = (10.72, 12.15)
PAY = (10.72, 14.38)
# Keep inside nodes strictly indoors; EXITS run straight west along the north sidewalk from Node 1 (hidden behind solid north wall!)
NODES = [
    (DOOR_M_C, 18.20),      # 1 outside double door
    (DOOR_M_C, 15.25),      # 2 inside entrance
    (10.72, 14.38),         # 3 pay / till spot
    (9.05, 14.78),          # 4 center ice counter (walkway clear of Crowd Ped 1)
    (7.30, 14.78),          # 5 west end ice counter
    (13.45, 12.60),         # 6 looking at live crab tank (clear of Crowd Ped 2)
    (5.72, 15.10),          # 7 inside west door
]
LINKS = '1-2,2-3,3-4,4-5,2-6,5-7'
EXITS = [(-0.80, 18.20), (-2.20, 18.20)]
SPOTS = [(3, 180), (4, 180), (5, 180), (6, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, FY0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.FishShopLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.FishShopLS]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=209, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=3, %.0f
''' % (box, ANGLE % 360, node(9.8, 13.5), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

CROWD = [
    (39, (8.35, 14.15), 180, 'PED, IDLE_stance'),
    (44, (13.92, 12.05), 270, 'COP_AMBIENT, Coplook_think'),
]
p.ini += '\n[Crowd.FishShopLS]\nRadius=45\nCenter=%s\n' % node(9.8, 13.5) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_M_C, 18.4, F + 0.4)
p.opening((DOOR_M[0] + 0.035, Y1, F), (DOOR_M[1] - 0.035, 16.625, DOOR_M[2] - 0.035), axis=1)
p.opening((DOOR_W[0] + 0.035, Y1, F), (DOOR_W[1] - 0.035, 16.625, DOOR_W[2] - 0.035), axis=1)
p.opening((X1, WIN_E[0], WIN_SILL), (15.188, WIN_E[1], WIN_HEAD), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'main door inside': (DOOR_M_C, 15.25),
    'west door inside': (DOOR_W_C, 15.25),
    'west door outside': (DOOR_W_C, 18.10),
    'counter checkout': PAY,
    'ice counter front': (9.80, 14.50),
    'behind counter': CLERK,
    'prep sink': (10.80, 12.15),
    'apron rack': (13.10, 11.95),
    'crab tank': (13.62, 12.35),
    'shelves': (5.80, 12.50),
    'waiting bench': (8.65, 15.10),
    'freezer door': (FZ_DOOR_C, 11.85),
    'freezer inside': (8.40, 9.20),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_M_C, 15.25, F + 1.65), (DOOR_W_C, 15.25, F + 1.65), (9.80, 14.50, F + 1.65),
    (7.30, 14.50, F + 1.65), (13.60, 14.50, F + 1.65), (13.60, 12.50, F + 1.65),
    (11.60, 12.00, F + 1.65), (8.40, 12.00, F + 1.65), (5.80, 12.90, F + 1.65),
    (8.40, 9.50, F + 1.65), (8.40, 8.60, F + 1.65), (7.30, 9.50, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((12.80, 29.0, F + 2.3), (11.20, 16.4, F + 1.65), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((9.90, 11.80, F + 18.0), (9.90, 11.84, F), (1280, 800), 54, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((13.45, 15.55, F + 1.68), (8.80, 12.25, F + 1.18), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((6.20, 14.95, F + 1.68), (12.60, 12.15, F + 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    freezer = look((8.40, 10.65, F + 1.50), (8.40, 7.60, F + 1.48), (1280, 800), 82)
    freezer.save(os.path.join(folder, 'freezer.png'))
    counter = look((9.00, 15.25, F + 1.62), (9.00, 13.05, F + 1.15), (1280, 800), 74)
    counter.save(os.path.join(folder, 'counter.png'))
    crab_tank = look((13.05, 12.85, F + 1.52), (14.58, 12.35, F + 1.18), (1280, 800), 68)
    crab_tank.save(os.path.join(folder, 'crab_tank.png'))
    back_aisle = look((9.10, 12.20, F + 1.55), (13.30, 11.20, F + 1.05), (1280, 800), 76)
    back_aisle.save(os.path.join(folder, 'back_aisle.png'))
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
