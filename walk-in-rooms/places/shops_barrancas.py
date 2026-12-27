"""Barrancas Bait & Tackle in Las Barrancas: the center adobe unit of des_indshops1 (corrugated awning, main street).

A 1992 desert-lake bait, tackle, and outfitting shop serving Sherman Reservoir: single-colour warm sandstone-terracotta
quarry tiles, continuous sun-washed adobe clay plaster walls from floor to ceiling, cream plaster ceiling with exposed
dark cedar beams, wide green-enamel industrial dish pendant lamps, a timber service counter with a glass-fronted lure and
bobber case and an antique brass crank cash register, a wooden fishing rod rack holding nine rods with cork grips and
reels, a live-bait chest cooler, a reel-repair and net-rinse bench with a chrome tap, camping and oil shelves, a real
Sherman Lake fishing map, a sunny window-side coffee table for locals, and a display window stocked with tackle boxes,
lantern, rope, and oar.

Both doors (east street front and west dirt back yard) and all three front windows (the two arched adobe windows and the
wide double shopfront window, replacing the reused game texture) are real and cut cleanly to match des_indshops1.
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

p = Place('ShopsBarrancas', 'des_indshops1', (-823, 1560), 101520, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_indshops1 (aligned with world axes, origin -821.414, 1558.781, 26.031).
# Center unit under corrugated awning:
#   outer x = -4.156 (west back yard) to +2.859 (east main street)
#   outer y = -3.883 (south shared wall) to +5.758 (north wall)
#   flat roof slab bottom at z = 3.411; ground slab sw_bit_03 sits at z = +0.086 everywhere around and beneath.
F, H = 0.14, 3.26                  # 5.4 cm step from flat 0.086 sidewalk/yard; 3.12 m ceiling height under 3.41 roof
X0, X1 = -3.98, 2.68               # inner faces of west and east walls (6.66 m deep)
Y0, Y1 = -3.72, 5.58               # inner faces of south and north walls (9.30 m wide)

# Exact painted door and window bounds measured from des_indshops1:
# Front east street door (des_door1, recessed to x = 2.664)
DOOR_E_RAW = (1.148, 2.250, 2.250)
DOOR_E_C = 1.699
DOOR_E = (DOOR_E_C - 0.445, DOOR_E_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening (3 cm leaf overlap on left/right/top)

# Back west yard door (des_adobedoor3, recessed to x = -3.953)
DOOR_W_RAW = (-2.023, -1.023, 2.250)
DOOR_W_C = -1.523
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening (3 cm leaf overlap on left/right/top)

# Front east windows (all on x = +2.859):
# Two narrow adobe windows (des_adobewin3) + wide double shopfront window (des_shfront1)
WIN_SMALL = ((-2.898, -2.016, 1.070, 2.250), (-0.922, -0.062, 1.070, 2.250))
WIN_BIG = (2.914, 5.180, 0.875, 2.250)
EAST_GLASS = 2.80

# ---------------------------------------------------------------------------------------------------- textures


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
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


CREAM = (242, 232, 212)
INK = (38, 32, 26)
TEAL = (44, 102, 102)       # classic weathered southwest turquoise
TEAL_LIGHT = (104, 148, 140)
TERRA = (164, 86, 56)       # desert terracotta accent
CEDAR = (96, 66, 44)
PINE = (182, 142, 96)
CHALK = (34, 42, 40)
CHALK_TXT = (238, 236, 224)
CHALK_YEL = (240, 212, 126)
FRAME_COL = (52, 82, 80)
STEEL = sets.STEEL
DARK = sets.DARK

# Single-colour warm sandstone-terracotta quarry tile floor (clean, swept, subtle per-tile variation — not checked)
rng_f = np.random.RandomState(21)
tile_arr = np.zeros((128, 128, 3), dtype=float)
tile_arr[:, :] = (186, 146, 114)
for ty in range(0, 128, 64):
    for tx in range(0, 128, 64):
        tile_arr[ty:ty + 64, tx:tx + 64] += rng_f.uniform(-4.5, 4.5)
for g in (0, 63, 64, 127):
    tile_arr[g, :, :] = (132, 108, 88)
    tile_arr[:, g, :] = (132, 108, 88)
tile_arr += rng_f.normal(0, 4.0, (128, 128, 1))
FLOOR_T = p.texture('bt_tile', Image.fromarray(np.clip(tile_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm hand-troweled adobe clay plaster (one continuous wall material from floor to ceiling)
CLAY_T = p.texture('bt_clay', sets._clay_image(), plain=True)

# Warm sun-washed paint base for trim and props
paint = np.random.RandomState(22).normal(236, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('bt_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Vertical painted sage-turquoise wainscoting planks
rng = np.random.RandomState(23)
wain_arr = np.zeros((128, 128, 3), dtype=float)
wain_arr[:, :] = (114, 148, 138)
for x in range(0, 128, 16):
    shade = rng.uniform(-9, 9)
    wain_arr[:, x:x + 16] += shade
    wain_arr[:, x:x + 1] -= 36
wain_arr += rng.normal(0, 3.5, (128, 128, 1))
WAINSCOT_T = p.texture('bt_wain', Image.fromarray(np.clip(wain_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm weathered knotty pine / cedar wood
rng_w = np.random.RandomState(24)
wood_arr = np.zeros((128, 128, 3), dtype=float)
wood_arr[:, :] = (168, 124, 78)
for x in range(0, 128, 16):
    wood_arr[:, x:x + 16] += rng_w.uniform(-11, 11)
    wood_arr[:, x:x + 1] -= 34
wood_arr += rng_w.normal(0, 4, (128, 128, 1))
WOOD_T = p.texture('bt_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# Woven desert-stripe doormat
mat = Image.new('RGB', (64, 64), (112, 78, 52))
dm = ImageDraw.Draw(mat)
for i in range(0, 64, 8):
    dm.rectangle((0, i, 63, i + 2), fill=(54, 96, 94) if (i // 8) % 2 else (154, 84, 56))
MAT_T = p.texture('bt_mat', mat, plain=True)

# Chalkboard price list behind the counter
menu = Image.new('RGB', (512, 256), CHALK)
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=(146, 104, 64), width=6)
dmu.rectangle((16, 16, 495, 239), outline=TEAL_LIGHT, width=2)
dmu.text((256, 38), 'LIVE BAIT & TACKLE', font=font(28, 'georgiab'), fill=CHALK_YEL, anchor='mm')
dmu.line((44, 58, 468, 58), fill=CHALK_YEL, width=2)
items = [
    ('Nightcrawlers (cup)', '$2.50'),
    ('Shiner Minnows (doz)', '$3.00'),
    ('Channel Cat Stink Bait', '$2.75'),
    ('Cane Pole Rig', '$9.50'),
    ('Lures & Spinnerbaits', '$2.25+'),
    ('Block Ice / Coffee', '$1.50 / 50c'),
]
for i, (label, price) in enumerate(items):
    y = 82 + i * 24
    dmu.text((48, y), label, font=font(19, 'arialbd'), fill=CHALK_TXT, anchor='lm')
    dmu.text((464, y), price, font=font(19, 'arialbd'), fill=CHALK_YEL, anchor='rm')
dmu.text((256, 224), 'Sherman Lake Reports Daily  -  Cash Only', font=font(14, 'arial'), fill=(198, 214, 206), anchor='mm')
MENU_T = p.texture('bt_menu', menu)

# Corkboard notice & record catches (one small joke: Old Walt's 42 lb catfish turned out to be a tire!)
board = Image.new('RGB', (512, 256), (176, 134, 88))
bn = np.asarray(board, float) + np.random.RandomState(25).normal(0, 7, (256, 512, 1))
board = Image.fromarray(np.clip(bn, 0, 255).astype(np.uint8))
db = ImageDraw.Draw(board)
db.rectangle((4, 4, 507, 251), outline=CEDAR, width=8)
# Left card: Record catches
db.rectangle((26, 22, 268, 228), fill=CREAM, outline=(120, 108, 92), width=2)
db.ellipse((140, 28, 152, 40), fill=TERRA)
db.text((146, 58), 'LAKE RECORDS', font=font(20, 'georgiab'), fill=TEAL, anchor='mm')
db.line((40, 74, 254, 74), fill=TERRA, width=2)
records = [
    '1. Bass - 9.4 lb (Ed)',
    '2. Trout - 6.8 lb (Marge)',
    '3. Cat - 14.2 lb (Ray)',
    '4. Cat - 42 lb (Walt)*',
    '',
    '*Disputed: was a tire.',
]
for i, line in enumerate(records):
    db.text((42, 94 + i * 21), line, font=font(15, 'arialbd' if i < 4 else 'arial'), fill=TERRA if i == 5 else INK, anchor='lm')
# Right card: Launch info
db.rectangle((290, 24, 484, 146), fill=(244, 236, 196), outline=(140, 128, 100), width=2)
db.ellipse((381, 30, 393, 42), fill=TEAL)
db.text((387, 60), 'BOAT RAMP', font=font(18, 'arialbd'), fill=INK, anchor='mm')
db.text((387, 86), 'Check dam siren', font=font(14, 'arial'), fill=INK, anchor='mm')
db.text((387, 106), 'before launching', font=font(14, 'arial'), fill=INK, anchor='mm')
db.text((387, 126), 'on windy days.', font=font(14, 'arial'), fill=TERRA, anchor='mm')
# Bottom right small slip
db.rectangle((298, 162, 476, 228), fill=(232, 240, 236), outline=(100, 124, 118), width=2)
db.text((387, 186), 'FOR SALE', font=font(16, 'arialbd'), fill=TEAL, anchor='mm')
db.text((387, 210), '12ft jon boat  $280', font=font(14, 'arial'), fill=INK, anchor='mm')
BOARD_T = p.texture('bt_board', board)

# Clean 1992 fishing-season wall calendar
cal = Image.new('RGB', (256, 256), (242, 236, 222))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=TEAL)
dc.text((128, 30), 'LAS BARRANCAS', font=font(21, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'JUNE 1992', font=font(18, 'arialbd'), fill=CHALK_YEL, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=TERRA if i == 0 else TEAL, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
# June 1992 started on Monday (index 1)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 1:
            continue
        if day > 30:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 13:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=TERRA, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=CEDAR, width=4)
CAL_T = p.texture('bt_calendar', cal)

# Signs
sign('bt_ext_sign', (512, 128), TEAL, [
    (0.39, 'BARRANCAS BAIT & TACKLE', .44, CREAM),
    (0.75, 'SHERMAN LAKE  -  LIVE BAIT & GEAR', .22, CHALK_YEL),
], border=CREAM, face='georgiab')
sign('bt_rods_sign', (512, 128), TEAL, [(0.5, 'RODS, REELS & LINE', .48, CREAM)], border=CREAM, face='georgiab')
sign('bt_bait_sign', (512, 128), CREAM, [
    (0.36, 'LIVE BAIT', .42, TEAL),
    (0.73, 'NIGHTCRAWLERS  -  MINNOWS', .22, TERRA),
], border=TEAL, face='georgiab')
sign('bt_ice_sign', (512, 128), (238, 234, 224), [
    (0.35, 'BLOCK ICE & DRINKS', .34, (176, 46, 38)),
    (0.69, 'KEEP LID SHUT TIGHT', .20, TEAL),
], border=(176, 46, 38), face='georgiab')
sign('bt_bait_hdr', (512, 128), TEAL, [
    (0.38, 'FRESH BAIT & CHUM', .36, CREAM),
    (0.72, 'PACKED ON ICE AT 5 AM', .20, CHALK_YEL),
], border=CREAM, face='georgiab')
sign('bt_win_card', (256, 128), CREAM, [
    (0.36, 'FRESH BAIT', .28, TEAL),
    (0.70, 'OPEN AT 5 AM', .24, TERRA),
], border=TEAL, face='georgiab')
sign('bt_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, TEAL),
    (0.42, 'Mon - Sat  5 - 6', .11, INK),
    (0.57, 'Sunday  5 - 12', .11, INK),
    (0.72, 'Minnows daily', .10, TERRA),
    (0.87, 'Cash only please', .09, TEAL),
], border=TEAL, face='arialbd')
sign('bt_map_lbl', (512, 128), TEAL, [(0.5, 'SHERMAN LAKE FISHING MAP', .42, CREAM)], border=CREAM, face='georgiab')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    # One continuous hand-troweled adobe clay plaster surface from floor to ceiling
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, CLAY_T, (246, 238, 224), 1.8)
            z = max(z, g1)
    # Skirting board and cedar cornice (skip top faces so cornice adds no false floor height at z=H)
    for z0, z1, col, thick in ((F, F + 0.11, FRAME_COL, 0.022), (H - 0.08, H, CEDAR, 0.025)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col, skip='Z')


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


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.90)
# Doorway thresholds extended to the outer wall planes so zero slit shows between room floor and sidewalk/yard
flat(X1, DOOR_E_RAW[0], 2.86, DOOR_E_RAW[1], F, True, FLOOR_T, 0.90)
flat(-4.16, DOOR_W_RAW[0], X0, DOOR_W_RAW[1], F, True, FLOOR_T, 0.90)
m.solid((X0 - 0.18, Y0 - 0.16, F - 0.10), (X1 + 0.18, Y1 + 0.18, F))

east_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2])] + [(a, b, s, h) for a, b, s, h in WIN_SMALL] + [WIN_BIG]
west_holes = [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])]
wall(0, X1, Y0, Y1, -1, east_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y0, X0, X1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y0, X0, X1, -1)
solid_wall(1, Y1, X0, X1, 1)
m.make()

# Cream plaster ceiling with dark exposed E-W timber beams (matches the exterior adobe vigas)
sets.ceiling(p, (X0, Y0), (X1, Y1), H, style='beams', colour=(244, 238, 224))

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(a0, a1, z0, z1, mullions=1, transom=False, sill_deep=0.07):
    def box(u0, u1, w0, w1, deep=0.035, at=EAST_GLASS, colour=FRAME_COL):
        frames.mesh.box((at - deep, u0, w0), (at + deep, u1, w1), PAINT, colour)

    box(a0, a1, z0, z0 + 0.045)
    box(a0, a1, z1 - 0.045, z1)
    box(a0, a0 + 0.045, z0, z1)
    box(a1 - 0.045, a1, z0, z1)
    for k in range(1, mullions + 1):
        um = a0 + (a1 - a0) * k / (mullions + 1)
        box(um - 0.022, um + 0.022, z0, z1, deep=0.03)
    if transom:
        zm = z0 + (z1 - z0) * 0.56
        box(a0, a1, zm - 0.018, zm + 0.018, deep=0.024)
    q = [(EAST_GLASS, a0, z0), (EAST_GLASS, a1, z0), (EAST_GLASS, a1, z1), (EAST_GLASS, a0, z1)]
    glass.mesh.face(q, (-1, 0, 0), 'a51_glass', (216, 226, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((EAST_GLASS - 0.02, a0, z0), (EAST_GLASS + 0.02, a1, z1))
    # Warm timber interior sill
    frames.mesh.box((X1 - sill_deep, a0 - 0.04, z0 - 0.04), (X1 + 0.02, a1 + 0.04, z0 + 0.006), WOOD_T, (218, 188, 146))


for a, b, s, h in WIN_SMALL:
    build_window(a, b, s, h, mullions=1, transom=True, sill_deep=0.06)
build_window(*WIN_BIG, mullions=1, transom=False, sill_deep=0.08)

# Painted jamb panels closing the exact gap between raw painted door quads and the 0.89 x 2.07 door frames
# Inset 0.5 cm inside the reveal so inner faces never z-fight, and flush out to the outer wall edge so zero slit shows
frames.mesh.box((X1 + 0.005, DOOR_E_RAW[0] - 0.005, 0.08), (2.86, DOOR_E[0], DOOR_E_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((X1 + 0.005, DOOR_E[1], 0.08), (2.86, DOOR_E_RAW[1] + 0.005, DOOR_E_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((X1 + 0.005, DOOR_E_RAW[0] - 0.005, DOOR_E[2]), (2.86, DOOR_E_RAW[1] + 0.005, DOOR_E_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)

frames.mesh.box((-4.16, DOOR_W_RAW[0] - 0.005, 0.08), (X0 - 0.005, DOOR_W[0], DOOR_W_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((-4.16, DOOR_W[1], 0.08), (X0 - 0.005, DOOR_W_RAW[1] + 0.005, DOOR_W_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)
frames.mesh.box((-4.16, DOOR_W_RAW[0] - 0.005, DOOR_W[2]), (X0 - 0.005, DOOR_W_RAW[1] + 0.005, DOOR_W_RAW[2] + 0.03), PAINT, FRAME_COL, solid=True)

# Threshold strips flush at floor level closing the bottom edge
frames.mesh.box((X1 - 0.02, DOOR_E_RAW[0], 0.08), (2.86, DOOR_E_RAW[1], F + 0.002), PAINT, CEDAR)
frames.mesh.box((-4.16, DOOR_W_RAW[0], 0.08), (X0 + 0.02, DOOR_W_RAW[1], F + 0.002), PAINT, (64, 48, 36))

frames.mesh.make()
glass.mesh.make(glass=True)

east_door = p.door('shop_narrow', (2.76, DOOR_E_C - 0.475, F), 90)
west_door = p.door('dark', (-4.06, DOOR_W_C - 0.475, F), 90)

# Exterior wooden signboard mounted cleanly above the awning between the two diagonal iron braces (y=-0.50 and y=2.24)
_sw, _sh, _sd = 2.40, 0.56, 0.04
_sz0 = 2.94
_sv = np.array([
    [_sd, -_sw / 2, _sz0], [_sd, _sw / 2, _sz0], [_sd, _sw / 2, _sz0 + _sh], [_sd, -_sw / 2, _sz0 + _sh],
    [-0.005, -_sw / 2, _sz0], [-0.005, _sw / 2, _sz0], [-0.005, _sw / 2, _sz0 + _sh], [-0.005, -_sw / 2, _sz0 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('bt_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*FRAME_COL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (2.86, 0.87, 0.0))

# ---------------------------------------------------------------------------------------------------- cut des_indshops1
vis_holes = [
    ((X1 - 0.02, DOOR_E_RAW[0], 0.088), (2.88, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.002)),
    ((-4.18, DOOR_W_RAW[0], 0.088), (X0 + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.002)),
]
vis_holes += [((X1 - 0.02, a, s), (2.88, b, h)) for a, b, s, h in (*WIN_SMALL, WIN_BIG)]

col_holes = [
    ((X1 - 0.02, DOOR_E_RAW[0], 0.04), (2.92, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.01)),
    ((-4.22, DOOR_W_RAW[0], 0.04), (X0 + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01)),
]
col_holes += [((X1 - 0.02, a, s), (2.92, b, h)) for a, b, s, h in (*WIN_SMALL, WIN_BIG)]

ROOM = ((X0 - 0.02, Y0 - 0.02, 0.09), (X1 + 0.02, Y1 + 0.02, 3.38))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
ADOBE_UV = 0.42
parts.append(cut.frame((X1, DOOR_E_RAW[0], 0.08), (2.859, DOOR_E_RAW[1], DOOR_E_RAW[2]), 0, 'des_adobewall2', uv=ADOBE_UV))
parts.append(cut.frame((-4.156, DOOR_W_RAW[0], 0.08), (X0, DOOR_W_RAW[1], DOOR_W_RAW[2]), 0, 'des_adobewall2', uv=ADOBE_UV))
for a, b, s, h in (*WIN_SMALL, WIN_BIG):
    parts.append(cut.frame((X1, a, s), (2.859, b, h), 0, 'des_adobewall2', uv=ADOBE_UV))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def tackle_box(mesh, cx, cy, z, w=0.38, d=0.21, h=0.18, body=(56, 108, 86), lid=(224, 212, 186)):
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h * 0.68), PAINT, body)
    mesh.box((cx - w / 2 - 0.008, cy - d / 2 - 0.008, z + h * 0.68), (cx + w / 2 + 0.008, cy + d / 2 + 0.008, z + h), PAINT, lid)
    mesh.box((cx - 0.045, cy - d / 2 - 0.015, z + h * 0.56), (cx + 0.045, cy - d / 2 - 0.004, z + h * 0.72), STEEL, (192, 196, 200))
    mesh.box((cx - 0.09, cy - 0.018, z + h), (cx + 0.09, cy + 0.018, z + h + 0.032), PAINT, CEDAR)


def lantern(mesh, cx, cy, z, body=(148, 56, 44)):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.11), 0.075, PAINT, body, sides=10)
    mesh.rod((cx, cy, z + 0.11), (cx, cy, z + 0.23), 0.056, PAINT, (242, 232, 190), sides=10)
    mesh.rod((cx, cy, z + 0.23), (cx, cy, z + 0.27), 0.082, PAINT, body, sides=10, end_radius=0.04)
    for ang in (0, math.pi):
        dx = math.cos(ang) * 0.068
        mesh.rod((cx + dx, cy, z + 0.10), (cx + dx, cy, z + 0.24), 0.008, STEEL, (186, 190, 194), sides=6)


def rope_coil(mesh, cx, cy, z, r=0.14, layers=3):
    for i in range(layers):
        rr = r - i * 0.012
        mesh.rod((cx, cy, z + i * 0.032), (cx, cy, z + (i + 1) * 0.032), rr, WOOD_T, (196, 168, 122), sides=12)
        mesh.rod((cx, cy, z + i * 0.032 + 0.005), (cx, cy, z + (i + 1) * 0.032 + 0.002), rr * 0.45, PAINT, (84, 62, 42), sides=10)


def lure(mesh, cx, cy, z, col=(218, 66, 52), stripe=(244, 224, 96)):
    mesh.rod((cx - 0.06, cy, z), (cx + 0.06, cy, z), 0.022, PAINT, col, sides=8, end_radius=0.012)
    mesh.box((cx - 0.015, cy - 0.024, z - 0.012), (cx + 0.015, cy + 0.024, z + 0.018), PAINT, stripe)


def bucket(mesh, cx, cy, z, r=0.14, h=0.28, col=(178, 186, 192)):
    mesh.vessel((cx, cy, z), h, r, 0.012, h * 0.55, col, (82, 124, 134))


# ---------------------------------------------------------------------------------------------------- main counter & glass lure case
# Counter runs N-S at x = -1.55 (clerk on west side facing east +x, customers on east side facing west -x)
# y = -0.50 to +2.30 (2.80 m long). In Set(facing=0): local -y is EAST (+x customer front), +y is WEST (-x clerk side),
# local +x is NORTH (+y), local -x is SOUTH (-y).
CTR_X, CTR_Y = -1.55, 0.90
cs = sets.Set(p, 'tackle counter', (CTR_X, CTR_Y, F), 0, 10)
cm = cs.mesh
cm.box((-1.40, -0.37, 0.0), (1.40, 0.35, 0.88), WOOD_T, (206, 174, 132))
cm.box((-1.40, -0.38, 0.0), (1.40, -0.36, 0.11), PAINT, FRAME_COL)
for u in (-0.98, -0.32, 0.34, 1.00):
    cm.box((u - 0.28, -0.385, 0.16), (u + 0.28, -0.365, 0.79), WAINSCOT_T, (186, 214, 206))
cm.box((-1.44, -0.41, 0.88), (1.44, 0.39, 0.93), WOOD_T, (232, 204, 164))

# Glass lure & tackle display case on the SOUTH half (local x = -1.34 to +0.18 -> building y = -0.44 to +1.08)
CASE_X0, CASE_X1 = -1.34, 0.18
cm.box((CASE_X0, -0.37, 0.93), (CASE_X0 + 0.04, 0.34, 1.36), WOOD_T, (112, 78, 52))
cm.box((CASE_X1 - 0.04, -0.37, 0.93), (CASE_X1, 0.34, 1.36), WOOD_T, (112, 78, 52))
cm.box((CASE_X0, -0.37, 1.325), (CASE_X1, 0.24, 1.365), WOOD_T, (186, 148, 104))
for sz in (0.945, 1.135):
    cm.box((CASE_X0 + 0.04, -0.33, sz), (CASE_X1 - 0.04, 0.26, sz + 0.015), STEEL, (192, 198, 202))
# Lower tray: colorful boxed tackle, monofilament spools, brass compasses
tackle_box(cm, -1.04, -0.05, 0.96, w=0.30, d=0.18, h=0.12, body=(56, 108, 86))
tackle_box(cm, -0.66, -0.05, 0.96, w=0.28, d=0.18, h=0.12, body=(166, 72, 52))
for sx, col in ((-0.32, (232, 224, 198)), (-0.18, (112, 174, 196)), (-0.04, (236, 198, 88)), (0.08, (218, 106, 92))):
    cm.rod((sx, -0.06, 0.96), (sx, -0.06, 1.03), 0.042, PAINT, col, sides=10)
# Upper tray: colorful lures & red-white bobbers
for lx, lc in ((-1.10, (220, 62, 54)), (-0.88, (76, 152, 84)), (-0.66, (234, 190, 58)), (-0.44, (68, 128, 186))):
    lure(cm, lx, -0.08, 1.178, col=lc)
for bx in (-0.18, -0.06, 0.06):
    cm.rod((bx, -0.08, 1.15), (bx, -0.08, 1.20), 0.028, PAINT, (224, 52, 48), sides=8)
    cm.rod((bx, -0.08, 1.18), (bx, -0.08, 1.21), 0.029, PAINT, (242, 240, 232), sides=8)

# Service bell, brown bait bags & logbook on NORTH half (local x = 0.25 to 1.35 -> building y = 1.15 to 2.25)
cm.rod((0.40, -0.18, 0.93), (0.40, -0.18, 0.985), 0.048, STEEL, (214, 176, 86), sides=10)
cm.rod((0.40, -0.18, 0.985), (0.40, -0.18, 1.00), 0.015, STEEL, (226, 194, 102), sides=8)
for i in range(3):
    cm.box((0.92 + i * 0.015, -0.22, 0.93 + i * 0.022), (1.16 + i * 0.015, 0.04, 0.95 + i * 0.022), PAINT, (224, 204, 162))
cm.box((0.56, 0.02, 0.93), (0.86, 0.24, 0.958), PAINT, (72, 114, 104))  # catch ledger

cm.solid((-1.42, -0.40, 0), (1.42, 0.38, 0.93))
cm.solid((CASE_X0, -0.37, 0.93), (CASE_X1, 0.24, 1.365))
cs.occupies((-1.42, -0.40, 0), (1.42, 0.38, 1.38))
cm.make()

# Vertical clear glass pane across front of lure case
cglass = sets.Set(p, 'lure glass', (CTR_X, CTR_Y, F), 0, 11)
cglass.mesh.face([(CASE_X0 + 0.035, -0.37, 0.93), (CASE_X1 - 0.035, -0.37, 0.93),
                  (CASE_X1 - 0.035, -0.37, 1.33), (CASE_X0 + 0.035, -0.37, 1.33)],
                 (0, -1, 0), 'a51_glass', (218, 228, 234), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cglass.mesh.make(glass=True)

# Antique brass crank cash register (keys and drawer face west / 180° toward clerk)
sets.till(p, (CTR_X + 0.04, CTR_Y + 0.80, F + 0.93), 180, kind='brass', seed=15)
# Coffee brewer on north end of counter + cups
prop(2500, CTR_X - 0.04, CTR_Y + 1.18, 0, z=F + 0.93, collide=False)
for k in range(2):
    sets.cup(p, (CTR_X + 0.22, CTR_Y + 0.98 + k * 0.10, F + 0.93), 0, (242, 236, 222), seed=30 + k)

# ---------------------------------------------------------------------------------------------------- north wall: fishing rod rack & camping shelves
# Notched cedar rod rack holding 9 real tapered fishing rods with cork grips & spinning reels
rods = sets.Set(p, 'rod rack', (-2.15, Y1, F), 270, 40)
rm = rods.mesh
rm.box((-1.32, -0.30, 0.0), (1.32, -0.02, 0.09), WOOD_T, (176, 134, 88))
rm.box((-1.32, -0.28, 0.09), (-1.22, -0.02, 1.48), PAINT, CEDAR)
rm.box((1.22, -0.28, 0.09), (1.32, -0.02, 1.48), PAINT, CEDAR)
rm.box((-1.32, -0.22, 0.78), (1.32, -0.02, 0.85), WOOD_T, (186, 146, 98))
rm.box((-1.32, -0.22, 1.42), (1.32, -0.02, 1.48), WOOD_T, (186, 146, 98))
rod_cols = [(52, 86, 72), (146, 68, 48), (64, 92, 128), (196, 154, 72), (82, 74, 64)]
for i in range(9):
    rx = -1.04 + i * 0.26
    rc = rod_cols[i % len(rod_cols)]
    # Cork grip
    rm.rod((rx, -0.18, 0.09), (rx, -0.18, 0.44), 0.020, WOOD_T, (214, 178, 128), sides=7)
    # Spinning reel
    rm.rod((rx, -0.22, 0.38), (rx, -0.28, 0.38), 0.036, STEEL, (164, 172, 178), sides=8)
    rm.rod((rx, -0.28, 0.38), (rx + 0.03, -0.29, 0.34), 0.010, STEEL, (46, 48, 52), sides=6)
    # Tapered rod blank rising tall up to ~2.4 m
    top_h = 2.25 + (i % 3) * 0.14
    rm.rod((rx, -0.18, 0.44), (rx, -0.14, top_h), 0.013, PAINT, rc, sides=6, end_radius=0.004)
rm.solid((-1.34, -0.34, 0), (1.34, 0, 1.50))
rods.occupies((-1.34, -0.34, 0), (1.34, 0, 2.45))
rm.make()

# North wall camping & tackle supply shelves (east of rod rack, completely clear of display window)
sets.shelves(p, (0.75, Y1, F), 270, units=2, levels=4, height=2.05, goods=('tools', 'cleaning', 'preserves'),
             frame=WOOD_T, colour=(198, 166, 124), seed=41)

# ---------------------------------------------------------------------------------------------------- west wall: live bait chest cooler, rigging bench, crates
# White enamel live-bait chest cooler (NW area, well clear of back door at y=-2.00..-1.05)
bait = sets.Set(p, 'bait cooler', (X0, 3.65, F), 0, 50)
bm = bait.mesh
bm.box((-0.74, -0.68, 0.0), (0.74, -0.02, 0.84), PAINT, (230, 232, 226))
bm.box((-0.76, -0.70, 0.0), (0.76, -0.02, 0.09), PAINT, TEAL)
bm.box((-0.74, -0.68, 0.80), (0.74, -0.02, 0.86), STEEL, (194, 198, 202))
# Inner dark-water cold bin lip + propped lid
bm.box((-0.66, -0.60, 0.82), (0.66, -0.10, 0.87), PAINT, (52, 88, 96))
bm.box((-0.74, -0.12, 0.86), (0.74, -0.02, 1.38), PAINT, (238, 240, 234),
       faces={'y': dict(texture='bt_bait_sign', colour=(255, 255, 255), fit=True)})
# Metal handle & galvanized minnow buckets beside cooler
bm.box((-0.18, -0.71, 0.66), (0.18, -0.68, 0.70), STEEL, (176, 180, 184))
bucket(bm, 0.96, -0.34, 0.0)
bucket(bm, 1.24, -0.44, 0.0, r=0.12, h=0.23, col=(164, 174, 182))
bm.solid((-0.76, -0.70, 0), (0.76, 0, 0.88))
bait.occupies((-0.76, -0.70, 0), (1.36, 0, 1.45))
bm.make()

# Timber rigging & net-rinse sink bench along west wall (under the Sherman Lake fishing map)
bench = sets.Set(p, 'rigging bench', (X0, 1.15, F), 0, 51)
wm = bench.mesh
wm.box((-0.90, -0.64, 0.0), (0.90, -0.02, 0.84), PAINT, (82, 118, 114))
wm.box((-0.91, -0.66, 0.0), (0.91, -0.63, 0.10), PAINT, FRAME_COL)
for dx in (-0.54, 0.04, 0.56):
    wm.box((dx - 0.24, -0.655, 0.16), (dx + 0.24, -0.635, 0.76), WAINSCOT_T, (152, 188, 178))
    wm.box((dx + 0.14, -0.67, 0.44), (dx + 0.17, -0.65, 0.58), STEEL, (202, 206, 210))
wm.box((-0.92, -0.68, 0.84), (0.92, -0.02, 0.89), WOOD_T, (214, 180, 134))
wm.box((-0.92, -0.06, 0.89), (0.92, -0.02, 1.03), WOOD_T, (214, 180, 134))
# Rinse sink basin on the north end + tackle box & rope coil on the south end
wm.box((0.22, -0.54, 0.89), (0.76, -0.14, 0.904), STEEL, (108, 116, 122))
wm.rod((0.49, -0.34, 0.904), (0.49, -0.34, 0.91), 0.036, STEEL, (42, 44, 48), sides=8)
tackle_box(wm, -0.58, -0.34, 0.89, body=(166, 72, 52))
rope_coil(wm, -0.10, -0.34, 0.89, r=0.13, layers=3)
wm.solid((-0.92, -0.68, 0), (0.92, 0, 0.90))
bench.occupies((-0.92, -0.68, 0), (0.92, 0, 1.15))
wm.make()
sets.tap(p, (X0 + 0.14, 1.64, F + 0.89), 0, seed=52)

# Wooden oars + crate stack in south-west corner (well south of back door hinge at y=-2.00)
prop(1355, X0 + 0.34, -3.22, 0)
prop(1355, X0 + 0.34, -3.22, 0, z=F + 0.40)

# ---------------------------------------------------------------------------------------------------- center-north low tackle island
# Generous aisles (>1.2 m) on all four sides!
island = sets.Set(p, 'tackle island', (0.35, 3.45, F), 270, 54)
im = island.mesh
im.box((-0.66, -0.34, 0.78), (0.66, 0.34, 0.84), WOOD_T, (220, 188, 144))
for lx in (-0.60, 0.54):
    for ly in (-0.28, 0.22):
        im.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.78), PAINT, CEDAR)
im.box((-0.58, -0.26, 0.22), (0.58, 0.26, 0.25), WOOD_T, (198, 166, 124))
# Items on top and lower shelf
tackle_box(im, -0.36, -0.04, 0.84, body=(56, 108, 86))
lantern(im, 0.06, -0.10, 0.84, body=(162, 64, 48))
rope_coil(im, 0.42, 0.06, 0.84, r=0.14, layers=3)
lure(im, -0.02, 0.14, 0.865, col=(220, 62, 54))
lure(im, 0.16, 0.14, 0.865, col=(234, 190, 58))
bucket(im, -0.34, 0.0, 0.25, r=0.14, h=0.28)
tackle_box(im, 0.16, 0.02, 0.25, body=(62, 102, 134))
im.solid((-0.66, -0.34, 0), (0.66, 0.34, 0.84))
island.occupies((-0.66, -0.34, 0), (0.66, 0.34, 1.15))
im.make()

# ---------------------------------------------------------------------------------------------------- east display window ledge (visible from street!)
ledge = sets.Set(p, 'window display', (X1, 4.05, F), 180, 56)
lm = ledge.mesh
lm.box((-1.14, -0.52, 0.0), (1.14, -0.01, WIN_BIG[2] - F), WOOD_T, (196, 160, 118))
lm.box((-1.16, -0.54, WIN_BIG[2] - F - 0.04), (1.16, -0.01, WIN_BIG[2] - F), WOOD_T, (226, 196, 152))
dz = WIN_BIG[2] - F
tackle_box(lm, -0.78, -0.26, dz, w=0.38, d=0.22, h=0.19, body=(54, 110, 86))
lantern(lm, -0.22, -0.24, dz, body=(166, 62, 46))
rope_coil(lm, 0.24, -0.24, dz, r=0.15, layers=4)
tackle_box(lm, 0.72, -0.26, dz, w=0.34, d=0.20, h=0.17, body=(64, 98, 132))
# Small placard facing OUT toward the street sidewalk!
lm.box((-0.24, -0.10, dz), (0.24, -0.075, dz + 0.24), PAINT, FRAME_COL,
       faces={'Y': dict(texture='bt_win_card', colour=(255, 255, 255), fit=True)})
# Wooden oar leaning against the north edge of the window frame
lm.box((0.92, -0.32, dz), (1.06, -0.28, dz + 0.34), WOOD_T, (214, 178, 130))
lm.rod((0.99, -0.30, dz + 0.34), (1.02, -0.16, dz + 1.18), 0.020, WOOD_T, (206, 168, 122), sides=6)
lm.solid((-1.16, -0.54, 0), (1.16, 0, dz + 0.02))
ledge.occupies((-1.16, -0.54, 0), (1.16, 0, dz + 1.20))
lm.make()

# ---------------------------------------------------------------------------------------------------- south wall: shelves & live bait ice chest
sets.shelves(p, (-1.60, Y0, F), 90, units=2, levels=4, height=2.05, goods=('paper', 'tools', 'cleaning'),
             frame=WOOD_T, colour=(198, 166, 124), seed=42)

ice = sets.Set(p, 'ice chest', (0.75, Y0, F), 90, 58)
icm = ice.mesh
icm.box((-0.62, -0.56, 0.0), (0.62, -0.02, 0.80), PAINT, (176, 46, 38))
icm.box((-0.64, -0.58, 0.0), (0.64, -0.02, 0.09), PAINT, (58, 56, 54))
icm.box((-0.64, -0.58, 0.76), (0.64, -0.02, 0.84), PAINT, (238, 236, 228))
icm.box((-0.20, -0.59, 0.62), (0.20, -0.56, 0.66), STEEL, (192, 196, 200))
icm.box((-0.58, -0.16, 0.84), (0.58, -0.04, 1.18), PAINT, (238, 234, 224),
        faces={'y': dict(texture='bt_ice_sign', colour=(255, 255, 255), fit=True)})
icm.solid((-0.64, -0.58, 0), (0.64, 0, 0.84))
ice.occupies((-0.64, -0.58, 0), (0.64, 0, 1.20))
icm.make()

# ---------------------------------------------------------------------------------------------------- sunny coffee table (between the two small adobe windows)
TABLE_AT = (1.68, -1.45)
ts = sets.Set(p, 'coffee table', (*TABLE_AT, F), 270, 60)
tm = ts.mesh
tm.box((-0.40, -0.40, 0.705), (0.40, 0.40, 0.745), WOOD_T, (224, 192, 150))
tm.box((-0.34, -0.34, 0.65), (0.34, 0.34, 0.705), PAINT, CEDAR)
tm.rod((0, 0, 0.03), (0, 0, 0.65), 0.042, STEEL, (46, 48, 52), sides=8)
tm.box((-0.26, -0.04, 0.0), (0.26, 0.04, 0.035), STEEL, (46, 48, 52))
tm.box((-0.04, -0.26, 0.0), (0.04, 0.26, 0.035), STEEL, (46, 48, 52))
# Open field map sheet + enamel plates/mugs
tm.box((-0.24, -0.14, 0.745), (0.14, 0.16, 0.752), PAINT, (238, 228, 198))
tm.rod((0.20, 0.18, 0.745), (0.20, 0.18, 0.76), 0.095, PAINT, (240, 236, 226), sides=10)
tm.rod((-0.20, -0.22, 0.745), (-0.20, -0.22, 0.805), 0.038, PAINT, (62, 114, 108), sides=8)
tm.solid((-0.40, -0.40, 0), (0.40, 0.40, 0.745))
ts.occupies((-0.40, -0.40, 0), (0.40, 0.40, 0.85))
tm.make()
sets.cup(p, (TABLE_AT[0] + 0.12, TABLE_AT[1] - 0.22, F + 0.745), 180, (242, 236, 222), mug=True, seed=61)
sets.cup(p, (TABLE_AT[0] - 0.08, TABLE_AT[1] + 0.24, F + 0.745), 0, (66, 114, 112), mug=True, seed=62)
# Two wooden chairs (1720 rest_chair, front is -y): 0.72 m from center faces straight into the table!
prop(1720, TABLE_AT[0], TABLE_AT[1] + 0.72, 270)
prop(1720, TABLE_AT[0], TABLE_AT[1] - 0.72, 90)

# Corner desert plants (clear of rod rack, bait cooler, shelves, and chairs)
prop(2253, -3.58, -0.30, 0)
prop(2253, 2.26, -3.28, 0)

# ---------------------------------------------------------------------------------------------------- signs, lake map, corkboard, calendar, mats
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(X0 + 0.005, 1.15, 2.62, 0, MENU_T, 1.48, 0.60, 'menu')
hang(X0 + 0.005, 3.65, 2.38, 0, 'bt_bait_hdr', 1.24, 0.31, 'bait_sign')
hang(-2.15, Y1 - 0.005, 2.74, 270, 'bt_rods_sign', 1.56, 0.38, 'rods_sign')
hang(X1 - 0.005, 0.56, 1.72, 180, 'bt_hours', 0.44, 0.44, 'hours')
hang(X1 - 0.005, -1.45, 1.70, 180, CAL_T, 0.52, 0.52, 'calendar')
hang(0.75, Y1 - 0.005, 2.52, 270, BOARD_T, 1.08, 0.54, 'corkboard', tilt=-1.5)
hang(X0 + 0.005, 1.15, 2.18, 0, 'bt_map_lbl', 1.18, 0.22, 'map_lbl')

# Real game radar map of Sherman Reservoir & Las Barrancas!
sets.picture(p, (X0, 1.15, F), 0, image=pictures.state_map((-1150, 1200), (-450, 1900), (512, 384)),
             width=1.18, height=0.80, z=1.40, mount=0.035, frame=CEDAR)

# Real game photo of Las Barrancas / Sherman Dam area on the south wall
sets.picture(p, (0.75, Y0, F), 90, image=pictures.photo((-795, 1558, 34), (-862, 1526, 28), (320, 240)),
             width=0.72, height=0.54, z=1.82, mount=0.03, frame=CEDAR)

# Woven desert-stripe doormats at both doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(1.82, DOOR_E_C - 0.52, F + 0.005), (2.62, DOOR_E_C - 0.52, F + 0.005),
                (2.62, DOOR_E_C + 0.52, F + 0.005), (1.82, DOOR_E_C + 0.52, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(-3.92, DOOR_W_C - 0.52, F + 0.005), (-3.12, DOOR_W_C - 0.52, F + 0.005),
                (-3.12, DOOR_W_C + 0.52, F + 0.005), (-3.92, DOOR_W_C + 0.52, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Wide green-enamel industrial dish pendant lamps centered cleanly in the bays between the ceiling beams
sets.ceiling_lamps(p, (-0.55, 2.65, F), 270, H - F, rows=2, columns=2, spacing=(3.1, 3.44), style='dish')
sets.ceiling_lamps(p, (-0.55, -2.51, F), 270, H - F, rows=1, columns=2, spacing=(3.1, 2.2), style='dish')

# ---------------------------------------------------------------------------------------------------- people (3 desert locals + shop customers)
CLERK = (-2.48, 0.90)
PAY = (-0.55, 0.90)
NODES = [
    (4.60, DOOR_E_C), (1.65, DOOR_E_C), (0.15, DOOR_E_C), (-0.65, 0.90),
    (0.15, -1.52), (-2.30, -1.52), (-3.15, -1.52), (-0.75, 4.35), (-1.65, 4.35),
]
LINKS = '1-2,2-3,3-4,3-5,5-6,6-7,4-8,8-9'
EXITS = [(4.60, 14.5), (4.60, -13.5)]
SPOTS = [(4, 90), (8, 0), (9, 0), (5, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ShopsBarrancas]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.ShopsBarrancas]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=32, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(-0.65, 0.90), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (133, (TABLE_AT[0], TABLE_AT[1] + 0.72 - 0.50), 180, 'PED, SEAT_idle'),
    (129, (-2.80, 4.65), 0, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.ShopsBarrancas]\nRadius=45\nCenter=%s\n' % node(-0.65, 0.90) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(4.80, DOOR_E_C, 0.4)
p.opening((X1, DOOR_E[0], F), (2.859, DOOR_E[1], DOOR_E[2]), axis=0)
p.opening((-4.156, DOOR_W[0], F), (X0, DOOR_W[1], DOOR_W[2]), axis=0)
for a, b, s, h in (*WIN_SMALL, WIN_BIG):
    p.opening((X1, a, s), (2.859, b, h), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (1.65, DOOR_E_C),
    'back door inside': (-3.05, DOOR_W_C),
    'back yard outside': (-5.10, DOOR_W_C),
    'counter checkout': PAY,
    'lure case': (-0.55, 0.15),
    'behind counter': CLERK,
    'rod rack': (-2.15, 4.45),
    'bait cooler': (-2.70, 3.65),
    'rigging bench': (-2.70, 1.15),
    'tackle island': (0.35, 2.55),
    'north shelves': (0.75, 4.65),
    'south shelves': (-1.60, -2.75),
    'ice chest': (0.75, -2.75),
    'coffee table': (0.95, -1.45),
}.items()}

EYES = [local(*q) for q in (
    (1.65, DOOR_E_C, 1.65), (-3.05, DOOR_W_C, 1.65), (-0.45, 0.90, 1.65), (-0.45, -1.45, 1.65),
    (-2.45, 0.90, 1.65), (-2.45, 3.30, 1.65), (-1.50, 4.40, 1.65), (1.35, 3.60, 1.65),
    (1.35, 2.35, 1.65), (0.85, -1.45, 1.65), (-0.95, -2.45, 1.65), (0.65, -2.45, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((15.5, 1.60, 2.0), (2.8, 1.60, 1.85), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-0.65, 0.92, 19.6), (-0.65, 0.95, 0.0), (1280, 800), 50, cut=B.position[2] + 2.95)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((2.10, 1.55, 1.72), (-2.90, 1.10, 1.32), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.05, -1.35, 1.72), (1.45, 3.65, 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    back = look((-14.0, -1.5, 2.0), (-4.1, -1.5, 1.6), (1280, 800), 62)
    back.save(os.path.join(folder, 'back.png'))
    seating = look((-0.25, 0.65, 1.68), (1.75, -1.55, 1.05), (1280, 800), 76)
    seating.save(os.path.join(folder, 'seating.png'))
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
