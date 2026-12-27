"""Silver State Pianos & Organs: a 1992 used-piano and casino-organ warehouse inside the stacked shipping containers `vgsfrates04`
in industrial Las Venturas (1737, 905).

The north-facing ground tier and the double-height central/west upper tier are hollowed out into one dramatic converted container
warehouse:
- Main double-height showroom atrium (x = -7.32..+2.36, y = +0.18..+9.86, 7.58 m tall) crowned with dark steel trusses,
  high clerestory industrial windows on three walls, warm dust-filled sunlight shafts, a huge gilded real casino mirror on the
  south back wall, mirrored show-piece spinets/organs, and a glossy white showroom grand piano on a slowly turning velvet-trimmed
  circular platform (`moving.turn`).
- Lower east workshop wing (x = +2.36..+7.34, y = +0.18..+9.86, 3.70 m tall under the single-story blue container roof) with a
  wide structural steel opening into the atrium, hosting the sunlit tuner's workbench (felt bolts, coiled copper/steel wire,
  tuning hammer, rubber wedges, glue pot, ledger), an opened upright piano undergoing tuning, racks of spare wooden boards/legs,
  and rows of upright pianos and casino drawbar organs under canvas drop cloths.
- Across the warehouse: 19 pianos and organs (1 turning white grand, 1 draped baby grand, 1 opened upright at the tuner's bench,
  2 mirrored casino show organs, 2 vintage lounge organs, 12 uprights/spinets — most draped in dusty canvas or quilted moving
  blankets with legs and brass pedals peeking out).
- North entrance cut cleanly out of the central red container doors with slim dark-wood & brass double `portal` doors, folded-back
  cargo door leaves framing the exterior, a weathered casino-surplus signboard above, and two ground-floor display windows.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import dff
import moving
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PianoStoreLV', 'vgsfrates04', (1737, 905), 102520, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of vgsfrates04 (identity rotation, world pos 1737.328, 905.117, 13.820).
# Ground vegassland36 is at local z = -4.000 (lowest -4.106).
F = -3.90                    # 10 cm above highest ground face (-4.000)
H_HIGH = 3.66                # double-height atrium ceiling (7.56 m clear, under +4.00 roof)
H_LOW = -0.22                # east single-story bay ceiling (3.68 m clear, under +0.00 roof)

X0 = -7.32                   # west inner face (outer container face -7.49)
X_MID = 2.36                 # seam between 2-story core and 1-story east container (wall/beam at +2.51)
X1 = 7.34                    # east inner face (outer container face +7.51)
Y0 = 0.18                    # south back inner face (against south container row at +0.01)
Y1 = 9.86                    # north front inner face (outer container doors at +10.01)

# Exterior outer planes of vgsfrates04 north/east/west
N_OUT = 10.008
W_OUT = -7.492
E_UPPER_OUT = 2.508

# Main double entrance on north face (middle red container, x = -2.49..+2.51)
DOOR_HALF = 0.92             # 1.84 m wide clear opening; two 0.95 m 'portal' leaves hinge at +-0.952
DOOR_TOP = F + 2.07          # 2.07 m clear height for 2.10 m door leaves

# Ground-floor north display windows (west blue container & east blue container)
WIN_NW = (-6.28, -3.68, F + 0.95, F + 2.75)    # showroom peek window
WIN_NE = (3.68, 6.28, F + 1.05, F + 2.65)      # workshop daylight window above tuner's bench

# High clerestory windows in the upper atrium tier (z = +0.85..+2.65 => 4.77..6.57 m above floor!)
HIGH_Z0, HIGH_Z1 = 0.85, 2.65
CLERE_N = ((-6.45, -3.35), (-1.65, 1.45))      # north upper container doors
CLERE_W = ((1.85, 4.45), (5.55, 8.15))         # west upper red container side
CLERE_E = ((1.85, 4.45), (5.55, 8.15))         # east upper yellow container side (above blue roof!)

# Portal opening between atrium and east lower wing at x = X_MID (y = 0.72..9.32, z = F..-0.42)
PORTAL_Y0, PORTAL_Y1, PORTAL_TOP = 0.72, 9.32, -0.44

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noise_img(w, h, base, spread, seed, blur=0.5):
    rng = np.random.default_rng(seed)
    a = np.asarray(base, float) + rng.normal(0, spread, (h, w, 1))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img.filter(ImageFilter.GaussianBlur(blur)) if blur else img


def make_boards(name, base, plank_w=16, seed=1):
    """Vertical weathered wooden boards for warehouse walls & ceiling."""
    rng = np.random.default_rng(seed)
    arr = np.zeros((256, 256, 3), float)
    arr[:, :] = base
    for x in range(0, 256, plank_w):
        shade = rng.uniform(-16, 14)
        tint = rng.uniform(-5, 5, 3)
        arr[:, x:x + plank_w] += shade + tint
        # subtle vertical grain streaks
        for gx in range(x + 2, min(x + plank_w - 1, 256), 3):
            arr[:, gx] += rng.uniform(-7, 7)
        # dark board seam
        arr[:, x:x + 1] *= 0.42
        arr[:, x + 1:x + 2] *= 0.78
    # occasional horizontal knot/cross scuff
    for _ in range(18):
        kx, ky = int(rng.integers(4, 250)), int(rng.integers(4, 250))
        arr[ky:ky + 4, kx:kx + 3] *= 0.62
    arr += rng.normal(0, 4.5, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_concrete(name, base=(116, 112, 106), seed=2):
    """Aged warehouse concrete slab with expansion joints and subtle oil/scuff marks."""
    img = noise_img(256, 256, base, 9, seed, 0.8)
    d = ImageDraw.Draw(img, 'RGBA')
    rng = random.Random(seed + 10)
    for _ in range(28):
        x, y = rng.randrange(12, 244), rng.randrange(12, 244)
        rx, ry = rng.randrange(6, 22), rng.randrange(4, 16)
        col_ = rng.choice(((64, 58, 52, 34), (148, 144, 134, 28), (82, 74, 64, 30)))
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=col_)
    # Crisp expansion joints
    for g in (0, 128):
        d.line((g, 0, g, 255), fill=(72, 68, 62, 210), width=2)
        d.line((0, g, 255, g), fill=(72, 68, 62, 210), width=2)
    return p.texture(name, img.filter(ImageFilter.GaussianBlur(0.4)), plain=True)


def make_deck(name, base=(112, 82, 54), seed=3):
    """Worn plank showroom floor / stage decking (NOT checked!)."""
    rng = np.random.default_rng(seed)
    arr = np.zeros((256, 256, 3), float)
    arr[:, :] = base
    for y in range(0, 256, 16):
        arr[y:y + 16, :] += rng.uniform(-12, 12) + rng.uniform(-4, 4, 3)
        arr[y:y + 1, :] *= 0.48
        # staggered butt joint
        jx = int((y * 5 + 37) % 240)
        arr[y:y + 16, jx:jx + 1] *= 0.55
    arr += rng.normal(0, 4.0, (256, 256, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_corrugated(name, base=(86, 62, 56), seed=4):
    """Industrial corrugated container steel."""
    rng = np.random.default_rng(seed)
    arr = np.zeros((128, 128, 3), float)
    for x in range(128):
        wave = 0.5 + 0.5 * math.sin(x * math.pi / 4.0)
        arr[:, x, :] = np.asarray(base) * (0.76 + 0.34 * wave)
    # light rust/wear near seams
    arr[0:10, :, :] *= 0.86
    arr[118:128, :, :] *= 0.82
    arr += rng.normal(0, 4.0, (128, 128, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_cloth(name, base=(178, 168, 146), seed=5):
    """Woven canvas drop cloth / dusty moving blanket with gentle vertical folds."""
    rng = np.random.default_rng(seed)
    arr = np.zeros((128, 128, 3), float)
    for x in range(128):
        fold = 0.90 + 0.12 * math.sin(x * 0.24 + seed) + 0.05 * math.sin(x * 0.62)
        arr[:, x, :] = np.asarray(base) * fold
    # subtle weave
    arr[::2, :, :] += 3
    arr[:, ::2, :] -= 2
    arr += rng.normal(0, 4.5, (128, 128, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_keys(name):
    """Crisp 88-key piano keyboard strip (white ivory keys + black ebony sharps)."""
    img = Image.new('RGB', (256, 64), (236, 230, 212))
    d = ImageDraw.Draw(img)
    n_white = 28
    kw = 256 / n_white
    for i in range(n_white):
        x = int(i * kw)
        d.line((x, 0, x, 64), fill=(96, 88, 76), width=1)
        # subtle warm front edge
        d.rectangle((x + 1, 56, int((i + 1) * kw) - 1, 63), fill=(214, 206, 186))
    d.rectangle((0, 0, 255, 2), fill=(52, 42, 34))
    # Black key pattern across octaves
    sharps = {0, 1, 3, 4, 5}
    for i in range(n_white - 1):
        if i % 7 in sharps:
            cx = int((i + 1) * kw)
            bw = max(3, int(kw * 0.30))
            d.rectangle((cx - bw, 0, cx + bw, 38), fill=(24, 22, 24))
            d.rectangle((cx - bw + 1, 2, cx + bw - 1, 34), fill=(42, 38, 40))
    return p.texture(name, img)


def make_harp(name):
    """Interior of an opened upright piano: gilded cast-iron harp, fanned bronze/steel strings, red felt strip, tuning pins."""
    img = Image.new('RGB', (256, 256), (52, 38, 28))
    d = ImageDraw.Draw(img)
    # Golden cast-iron plate frame
    d.rectangle((8, 8, 248, 248), fill=(176, 142, 74), outline=(124, 96, 46), width=6)
    # Warm spruce soundboard window behind strings
    d.polygon([(22, 34), (234, 34), (234, 212), (22, 212)], fill=(196, 162, 108))
    # Cast-iron diagonal struts
    for sx in (68, 134, 198):
        d.line((sx, 22, sx + 18, 232), fill=(168, 134, 66), width=12)
    # Fanned treble steel strings
    for i in range(28):
        x0 = 26 + i * 7.2
        x1 = 36 + i * 6.8
        d.line((x0, 26, x1, 214), fill=(208, 210, 214), width=1)
    # Cross-strung copper bass strings
    for i in range(14):
        x0 = 24 + i * 5.2
        x1 = 152 + i * 6.2
        d.line((x0, 32, x1, 212), fill=(178, 106, 56), width=2)
    # Scarlet felt damper braid + hammer row
    d.rectangle((18, 14, 238, 30), fill=(142, 34, 34))
    for i in range(36):
        x = 22 + i * 6
        d.ellipse((x - 1, 18, x + 2, 21), fill=(192, 196, 200))
    d.rectangle((18, 162, 238, 178), fill=(156, 36, 36))
    for i in range(32):
        x = 22 + i * 6.6
        d.rectangle((x, 180, x + 4, 204), fill=(238, 232, 216), outline=(140, 128, 108))
    return p.texture(name, img)


def make_dust_beam(name):
    """Very soft, silky translucent sunlit dust shaft with gentle blurred floating motes."""
    w, h = 128, 256
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    nx = (xx - w / 2) / (w / 2)
    ny = yy / (h - 1)
    edge = np.clip(1.0 - nx * nx, 0.0, 1.0) ** 2.1
    vert = np.clip(1.0 - ny * 0.90, 0.0, 1.0) ** 1.4 * np.clip(ny * 10.0, 0.0, 1.0)
    alpha = edge * vert * 20.0
    rgb = np.zeros((h, w, 3), float)
    rgb[:, :, 0] = 255
    rgb[:, :, 1] = 238
    rgb[:, :, 2] = 194
    # Tiny soft radial dust motes (blurred, never blocky squares!)
    rng = random.Random(1992)
    mote_layer = Image.new('L', (w, h), 0)
    md = ImageDraw.Draw(mote_layer)
    for _ in range(70):
        mx = rng.uniform(22, w - 22)
        my = rng.uniform(20, h - 30)
        strength = int(rng.uniform(28, 56) * float(np.clip(1.0 - ((mx - w / 2) / (w / 2)) ** 2, 0.15, 1.0)))
        md.ellipse((mx - 1.0, my - 1.0, mx + 1.0, my + 1.0), fill=strength)
    mote_layer = mote_layer.filter(ImageFilter.GaussianBlur(1.1))
    alpha = np.maximum(alpha, np.asarray(mote_layer, float))
    rgba = np.dstack([rgb, np.clip(alpha, 0, 56)]).astype(np.uint8)
    return p.texture(name, Image.fromarray(rgba, 'RGBA'), plain=True)


def sign_tex(name, size, bg, lines, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 32))
        d.rectangle((14, 14, w - 15, h - 15), outline=border, width=1)
    for y, text, tall, col_ in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col_, anchor='mm')
    return p.texture(name, img)


# Palette — muted, used 1992 Las Venturas warehouse with faded burgundy/gold casino accents
CREAM = (240, 232, 212)
GOLD = (204, 168, 88)
BURG = (92, 34, 38)
CHARCOAL = (36, 36, 40)
WALNUT = (96, 64, 42)
MAHOG = (82, 42, 34)
OAK = (156, 118, 76)
STEEL_DARK = (30, 32, 36)
STEEL_LIGHT = (182, 186, 190)

BOARDS_T = make_boards('ps_boards', (126, 98, 70), plank_w=16, seed=11)
BOARDS_DARK_T = make_boards('ps_boards_dk', (78, 60, 44), plank_w=20, seed=12)
CEIL_T = make_boards('ps_ceil', (72, 54, 40), plank_w=18, seed=25)
CONC_T = make_concrete('ps_conc', (114, 110, 102), seed=13)
DECK_T = make_deck('ps_deck', (108, 78, 52), seed=14)
STEEL_RED_T = make_corrugated('ps_steel_r', (110, 56, 54), seed=15)
STEEL_BLUE_T = make_corrugated('ps_steel_b', (62, 86, 100), seed=16)
CLOTH_CREAM = make_cloth('ps_cloth_c', (196, 186, 164), seed=17)
CLOTH_OLIVE = make_cloth('ps_cloth_o', (118, 124, 104), seed=18)
CLOTH_SLATE = make_cloth('ps_cloth_s', (120, 128, 138), seed=19)
KEYS_T = make_keys('ps_keys')
HARP_T = make_harp('ps_harp')
DUST_T = make_dust_beam('ps_dust')
PAINT = p.texture('ps_paint', noise_img(64, 64, (238, 238, 236), 3, 21), plain=True)
STEEL_T = p.texture('ps_steel_dk', noise_img(64, 64, (54, 58, 62), 5, 26), plain=True)
CARPET_T = p.texture('ps_carpet', noise_img(64, 64, (112, 38, 42), 7, 22, 0.4), plain=True)

# Mirror-chrome surface for mirrored show-piece accents
mir_arr = np.zeros((64, 64, 3), float)
for y in range(64):
    for x in range(64):
        v = 192 + 34 * math.sin((x + y * 0.7) * 0.14)
        mir_arr[y, x] = (v * 0.94, v * 0.97, min(255, v * 1.03))
MIR_PANEL_T = p.texture('ps_mirpanel', Image.fromarray(np.clip(mir_arr, 0, 255).astype(np.uint8)), plain=True)

# Signs & banners (fictional 1992 Las Venturas names only — zero real brands!)
sign_tex('ps_ext_sign', (512, 128), BURG, [
    (0.37, 'SILVER STATE PIANOS & ORGANS', 0.36, GOLD),
    (0.76, 'CASINO SURPLUS  -  TUNING  -  DELIVERY', 0.19, CREAM),
], border=GOLD)

sign_tex('ps_banner', (512, 128), (44, 38, 34), [
    (0.36, 'USED CASINO PIANOS & SHOW ORGANS', 0.34, GOLD),
    (0.74, 'BOUGHT FROM THE STRIP  -  SOLD AS-IS OR TUNED', 0.17, CREAM),
], border=GOLD)

# Price list chalkboard
price_img = Image.new('RGB', (512, 256), (34, 42, 38))
dp = ImageDraw.Draw(price_img)
dp.rectangle((6, 6, 505, 249), outline=(146, 108, 64), width=6)
dp.text((256, 32), 'FLOOR PRICES', font=font(26, 'georgiab'), fill=GOLD, anchor='mm')
dp.line((32, 52, 480, 52), fill=GOLD, width=2)
for i, (lbl, pr) in enumerate([
    ('Starlight Baby Grand', '$4,200'),
    ('Mirage Show Organ', '$1,850'),
    ('Lounge Spinet (mirror)', '$1,400'),
    ('Casino Upright (tuned)', '$850'),
    ('Covered Upright (as-is)', '$450'),
    ('Bench & In-Home Tuning', '$140'),
]):
    y = 78 + i * 26
    dp.text((38, y), lbl, font=font(19, 'arialbd'), fill=CREAM, anchor='lm')
    dp.text((474, y), pr, font=font(19, 'arialbd'), fill=GOLD, anchor='rm')
dp.text((256, 232), 'Cash, certified check or local trade', font=font(14, 'arial'), fill=(196, 206, 198), anchor='mm')
p.texture('ps_prices', price_img)

# One quiet 1992 Las Venturas joke tag on a crooked covered upright
sign_tex('ps_joke_tag', (256, 128), (242, 232, 198), [
    (0.28, "HOLDING FOR 'THE KING'", 0.18, BURG),
    (0.56, 'DEPOSIT: $20  (1986)', 0.16, CHARCOAL),
    (0.80, 'DO NOT REMOVE CLOTH', 0.14, BURG),
], border=CHARCOAL, face='arialbd')

# Crate stencil
sign_tex('ps_crate_lbl', (256, 128), (168, 134, 88), [
    (0.32, 'FRAGILE - UPRIGHT', 0.22, (42, 32, 24)),
    (0.68, 'CASINO LOUNGE LV', 0.18, (112, 34, 30)),
], border=(58, 44, 32), face='arialbd')

# Vintage piano-action cutaway diagram for workshop wall
chart = Image.new('RGB', (512, 256), (234, 224, 198))
dc = ImageDraw.Draw(chart)
dc.rectangle((6, 6, 505, 249), outline=WALNUT, width=5)
dc.text((256, 26), 'UPRIGHT ACTION & DAMPER', font=font(22, 'georgiab'), fill=CHARCOAL, anchor='mm')
# Schematic key, jack, hammer, string
dc.line((48, 198, 340, 198), fill=WALNUT, width=12)
dc.line((184, 198, 184, 128), fill=BURG, width=8)
dc.line((184, 128, 282, 92), fill=OAK, width=7)
dc.ellipse((270, 74, 314, 112), fill=(244, 238, 222), outline=CHARCOAL, width=3)
dc.line((336, 48, 336, 212), fill=(116, 118, 124), width=3)
dc.line((346, 48, 346, 212), fill=(176, 112, 62), width=4)
dc.rectangle((314, 120, 334, 148), fill=BURG)
dc.text((118, 222), 'KEYBED', font=font(15, 'arialbd'), fill=CHARCOAL, anchor='mm')
dc.text((422, 78), 'STRINGS', font=font(15, 'arialbd'), fill=CHARCOAL, anchor='mm')
dc.text((422, 134), 'FELT', font=font(15, 'arialbd'), fill=BURG, anchor='mm')
dc.text((238, 64), 'HAMMER', font=font(15, 'arialbd'), fill=CHARCOAL, anchor='mm')
p.texture('ps_chart', chart)

# ---------------------------------------------------------------------------------------------------- cut vgsfrates04
# Cut atrium (west+center, 2 stories) and east wing (1 story), plus doors and windows.
ATRIUM_CUT = ((X0 - 0.02, Y0 - 0.02, F - 0.12), (X_MID + 0.01, Y1 + 0.12, H_HIGH + 0.04))
EAST_CUT = ((X_MID - 0.02, Y0 - 0.02, F - 0.12), (X1 + 0.02, Y1 + 0.12, H_LOW + 0.04))

VIS_HOLES = [
    # Main double entrance (north face, middle red container)
    ((-DOOR_HALF, Y1 - 0.02, F - 0.12), (DOOR_HALF, N_OUT + 0.05, DOOR_TOP)),
    # Ground-floor north display & workshop windows
    ((WIN_NW[0], Y1 - 0.02, WIN_NW[2]), (WIN_NW[1], N_OUT + 0.05, WIN_NW[3])),
    ((WIN_NE[0], Y1 - 0.02, WIN_NE[2]), (WIN_NE[1], N_OUT + 0.05, WIN_NE[3])),
    # High clerestory windows on north, west, and east upper walls
    *(( (a, Y1 - 0.02, HIGH_Z0), (b, N_OUT + 0.05, HIGH_Z1) ) for a, b in CLERE_N),
    *(( (W_OUT - 0.05, a, HIGH_Z0), (X0 + 0.02, b, HIGH_Z1) ) for a, b in CLERE_W),
    *(( (X_MID - 0.02, a, HIGH_Z0), (E_UPPER_OUT + 0.05, b, HIGH_Z1) ) for a, b in CLERE_E),
]

parts = list(B.parts)
solid = B.collision
for box_cut in (ATRIUM_CUT, EAST_CUT, *VIS_HOLES):
    parts = [cut.part(q, *box_cut, **p.in_building(B)) for q in parts]
    solid = cut.collision(solid, *box_cut, **p.in_building(B))

# Frame reveals through the thin container steel walls (recess bottom of door reveal below floor F)
parts.append(cut.frame((-DOOR_HALF, Y1, F - 0.09), (DOOR_HALF, N_OUT, DOOR_TOP), 1, 'frate_doors128red', uv=0.5))
parts.append(cut.frame((WIN_NW[0], Y1, WIN_NW[2]), (WIN_NW[1], N_OUT, WIN_NW[3]), 1, 'frate_doors64128', uv=0.5))
parts.append(cut.frame((WIN_NE[0], Y1, WIN_NE[2]), (WIN_NE[1], N_OUT, WIN_NE[3]), 1, 'frate_doors64128', uv=0.5))
for a, b in CLERE_N:
    parts.append(cut.frame((a, Y1, HIGH_Z0), (b, N_OUT, HIGH_Z1), 1, 'frate_doors64yellow', uv=0.5))
for a, b in CLERE_W:
    parts.append(cut.frame((W_OUT, a, HIGH_Z0), (X0, b, HIGH_Z1), 0, 'frate64_red', uv=0.5))
for a, b in CLERE_E:
    parts.append(cut.frame((X_MID, a, HIGH_Z0), (E_UPPER_OUT, b, HIGH_Z1), 0, 'frate64_yellow', uv=0.5))

p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, tex, tile=1.5, col_=(255, 255, 255), light=1.0):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), tex, col_, tile, light=light)


def wall_rect(axis, at, a0, a1, z0, z1, facing, tex, tile=1.8, col_=(255, 255, 255), holes=()):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            top = min(g0, z1)
            if top - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, top), pt(u0, top)], normal, tex, col_, tile)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, z0, z1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            top = min(g0, z1)
            if top - z > 0.005:
                w0, w1 = sorted((at, at + 0.12 * out))
                low, high = ((w0, u0, z), (w1, u1, top)) if axis == 0 else ((u0, w0, z), (u1, w1, top))
                m.solid(low, high)
            z = max(z, g1)


# Floors: aged warehouse concrete across the entire footprint, plus a worn timber deck island under the showroom core
flat(X0, Y0, X1, Y1, F, True, CONC_T, 2.2, (232, 228, 220))
# Door threshold slab to outer container edge (exterior ramp moved to wall_sign so room stays strictly inside building!)
flat(-DOOR_HALF, Y1, DOOR_HALF, N_OUT - 0.01, F, True, CONC_T, 1.5, (200, 196, 188))
m.solid((X0 - 0.18, Y0 - 0.18, F - 0.16), (X1 + 0.18, Y1 + 0.04, F))
# Raised timber showroom floor pad under the west/center grand showroom area (1.5 cm lip, single top face!)
m.box((-6.20, 0.65, F), (0.85, 7.65, F + 0.015), DECK_T, (232, 212, 186), tile=1.8)
# Runner carpet leading straight from front double door toward turntable
flat(-0.95, 6.50, 0.95, 9.80, F + 0.008, True, CARPET_T, 1.2, (232, 214, 214))

# Ceilings: dedicated dark weathered timber board texture (different from floor & piano wood!)
flat(X0, Y0, X_MID, Y1, H_HIGH, False, CEIL_T, 2.0, (232, 218, 200), light=1.08)
flat(X_MID, Y0, X1, Y1, H_LOW, False, CEIL_T, 1.8, (236, 222, 204), light=1.08)

# Structural dark gunmetal steel roof trusses across the high atrium + ceiling beam along the X_MID seam
for ty in (1.6, 4.0, 6.4, 8.8):
    m.box((X0, ty - 0.10, H_HIGH - 0.34), (X_MID, ty + 0.10, H_HIGH), STEEL_T, (220, 222, 226))
    m.box((X0, ty - 0.14, H_HIGH - 0.38), (X_MID, ty + 0.14, H_HIGH - 0.32), STEEL_T, (186, 190, 194))
    for tx in (-5.2, -2.5, 0.2):
        m.box((tx - 0.04, ty - 0.04, H_HIGH - 0.34), (tx + 0.04, ty + 0.04, H_HIGH), STEEL_T, (210, 214, 218))
# Lower bay cross beams
for ty in (2.2, 5.0, 7.8):
    m.box((X_MID, ty - 0.08, H_LOW - 0.20), (X1, ty + 0.08, H_LOW), STEEL_T, (220, 222, 226))

# Exposed container steel I-beam columns framing the wide portal at X_MID
for py in (PORTAL_Y0, PORTAL_Y1):
    m.box((X_MID - 0.11, py - 0.12, F), (X_MID + 0.11, py + 0.12, H_LOW), STEEL_T, (220, 222, 226), solid=True)
# Header beam spanning portal
m.box((X_MID - 0.12, Y0, PORTAL_TOP), (X_MID + 0.12, Y1, H_LOW), STEEL_T, (210, 214, 218))
# Short end walls flanking portal at X_MID
wall_rect(0, X_MID, Y0, PORTAL_Y0, F, H_LOW, -1, BOARDS_T, 1.8, (238, 224, 206))
wall_rect(0, X_MID, PORTAL_Y1, Y1, F, H_LOW, -1, BOARDS_T, 1.8, (238, 224, 206))
wall_rect(0, X_MID, Y0, PORTAL_Y0, F, H_LOW, 1, STEEL_BLUE_T, 1.5, (216, 224, 232))
wall_rect(0, X_MID, PORTAL_Y1, Y1, F, H_LOW, 1, STEEL_BLUE_T, 1.5, (216, 224, 232))
solid_wall(0, X_MID, Y0, PORTAL_Y0, F, H_LOW, 1)
solid_wall(0, X_MID, PORTAL_Y1, Y1, F, H_LOW, 1)

# Full-height interior walls (NO wainscot/plaster split — authentic wooden boards + corrugated steel!)
north_atrium_holes = [(-DOOR_HALF, DOOR_HALF, F, DOOR_TOP), WIN_NW] + [(a, b, HIGH_Z0, HIGH_Z1) for a, b in CLERE_N]
north_east_holes = [WIN_NE]
west_holes = [(a, b, HIGH_Z0, HIGH_Z1) for a, b in CLERE_W]
east_upper_holes = [(a, b, HIGH_Z0, HIGH_Z1) for a, b in CLERE_E]

# South back wall: full-height warm weathered vertical wooden boards
wall_rect(1, Y0, X0, X_MID, F, H_HIGH, 1, BOARDS_T, 1.9, (236, 220, 200))
wall_rect(1, Y0, X_MID, X1, F, H_LOW, 1, BOARDS_T, 1.9, (230, 214, 194))
solid_wall(1, Y0, X0, X_MID, F, H_HIGH, -1)
solid_wall(1, Y0, X_MID, X1, F, H_LOW, -1)

# West wall: full-height wooden boards on lower tier, corrugated red steel on upper tier (container loft vibe!)
wall_rect(0, X0, Y0, Y1, F, 0.0, 1, BOARDS_T, 1.8, (232, 216, 196))
wall_rect(0, X0, Y0, Y1, 0.0, H_HIGH, 1, STEEL_RED_T, 1.5, (220, 208, 204), holes=west_holes)
solid_wall(0, X0, Y0, Y1, F, H_HIGH, -1, holes=west_holes)

# East wall of lower wing: full-height painted corrugated blue container steel
wall_rect(0, X1, Y0, Y1, F, H_LOW, -1, STEEL_BLUE_T, 1.6, (218, 226, 234))
solid_wall(0, X1, Y0, Y1, F, H_LOW, 1)

# East upper wall of atrium (above blue roof, with 2 high clerestory windows!)
wall_rect(0, X_MID, Y0, Y1, H_LOW, H_HIGH, -1, STEEL_RED_T, 1.5, (226, 214, 204), holes=east_upper_holes)
solid_wall(0, X_MID, Y0, Y1, H_LOW, H_HIGH, 1, holes=east_upper_holes)

# North front wall: corrugated steel inside with dark timber framing beams
wall_rect(1, Y1, X0, X_MID, F, H_HIGH, -1, STEEL_RED_T, 1.5, (218, 204, 198), holes=north_atrium_holes)
wall_rect(1, Y1, X_MID, X1, F, H_LOW, -1, STEEL_BLUE_T, 1.5, (212, 220, 228), holes=north_east_holes)
solid_wall(1, Y1, X0, X_MID, F, H_HIGH, 1, holes=north_atrium_holes)
solid_wall(1, Y1, X_MID, X1, F, H_LOW, 1, holes=north_east_holes)

# Skirting trim along south & west floor seams + horizontal steel belt beam between tiers (inset 1 cm from wall planes)
m.box((X0 + 0.01, Y0 + 0.01, F), (X1 - 0.01, Y0 + 0.05, F + 0.14), BOARDS_DARK_T, (72, 54, 38))
m.box((X0 + 0.01, Y0 + 0.05, F), (X0 + 0.05, Y1 - 0.01, F + 0.14), BOARDS_DARK_T, (72, 54, 38))
m.box((X0 + 0.01, Y0 + 0.01, -0.10), (X0 + 0.09, Y1 - 0.01, 0.06), STEEL_T, (215, 218, 222))
m.box((X0 + 0.01, Y1 - 0.09, -0.10), (X_MID - 0.01, Y1 - 0.01, 0.06), STEEL_T, (215, 218, 222))
m.box((X0 + 0.01, Y0 + 0.01, -0.10), (X_MID - 0.01, Y0 + 0.09, 0.06), STEEL_T, (215, 218, 222))

m.make()

# Exterior steel threshold ramp + folded-back red cargo door leaves (placed as wall_sign so room bounds stay strictly inside!)
ext_s = sets.Set(p, 'exterior_doors', (0, 0, 0), 270, 5)
em = ext_s.mesh
# Beveled steel loading ramp connecting F (-3.90) seamlessly to yard (-4.00)
em.box((-DOOR_HALF - 0.12, N_OUT + 0.02, F - 0.10), (DOOR_HALF + 0.12, N_OUT + 0.34, F - 0.005), CONC_T, (150, 146, 140))
em.face([(-DOOR_HALF - 0.08, N_OUT + 0.02, F), (DOOR_HALF + 0.08, N_OUT + 0.02, F),
         (DOOR_HALF + 0.08, N_OUT + 0.44, -3.998), (-DOOR_HALF - 0.08, N_OUT + 0.44, -3.998)],
        (0, 0.22, 0.975), CONC_T, (176, 172, 166), 1.0)
# Folded-back decorative red container cargo door leaves flanking entrance (outside swing arc!)
for x_in, x_out in ((-1.28, -2.42), (1.28, 2.42)):
    xa, xb = sorted((x_in, x_out))
    em.box((xa, N_OUT + 0.04, F + 0.04), (xb, N_OUT + 0.11, -0.12), STEEL_RED_T, (186, 128, 122), skip='Z')
    for bx in (xa + 0.25, xb - 0.25):
        em.rod((bx, N_OUT + 0.13, F + 0.08), (bx, N_OUT + 0.13, -0.18), 0.022, 'metalic_64', (138, 142, 146), sides=6)
    # Hinge brackets
    for hz in (F + 0.45, F + 1.85, F + 3.25):
        hx = x_out + (0.04 if x_out < 0 else -0.04)
        em.box((hx - 0.06, N_OUT + 0.02, hz - 0.05), (hx + 0.06, N_OUT + 0.13, hz + 0.05), STEEL_T, (200, 204, 208))
# Drip hood above entrance
em.box((-DOOR_HALF - 0.20, N_OUT + 0.02, DOOR_TOP + 0.24), (DOOR_HALF + 0.20, N_OUT + 0.24, DOOR_TOP + 0.30), STEEL_T, (200, 204, 208))
# Brackets holding the warehouse marquee sign proud of the folded doors & locking bars
for bx in (-1.95, 1.95):
    em.box((bx - 0.06, N_OUT + 0.02, DOOR_TOP + 0.88), (bx + 0.06, N_OUT + 0.17, DOOR_TOP + 1.04), STEEL_T, (200, 204, 208))
p.wall_sign([em.part()], (0, 0, 0), name='ar_pianoext')

# ---------------------------------------------------------------------------------------------------- windows, doors & exterior sign
sets.glass(p)
wf = sets.Set(p, 'window_frames', (0, 0, 0), 270, 0)
gl = sets.Set(p, 'window_glass', (0, 0, 0), 270, 0)


def industrial_window(axis, a0, a1, z0, z1, pane_at, inner, panes=3):
    def fbox(u0, u1, w0, w1, deep=0.055, col_=(218, 222, 226), skip=''):
        lo, hi = [0, 0, w0], [0, 0, w1]
        lo[axis], hi[axis] = pane_at - deep, pane_at + deep
        lo[1 - axis], hi[1 - axis] = u0, u1
        wf.mesh.box(lo, hi, STEEL_T, col_, skip=skip)

    # Inset outer frame 1.0 cm inside cut.frame reveal so ZERO faces share the same plane with vgsfrates04!
    ia0, ia1, iz0, iz1 = a0 + 0.01, a1 - 0.01, z0 + 0.01, z1 - 0.01
    fbox(ia0, ia1, iz0, iz0 + 0.048)
    fbox(ia0, ia1, iz1 - 0.048, iz1)
    fbox(ia0, ia0 + 0.048, iz0, iz1)
    fbox(ia1 - 0.048, ia1, iz0, iz1)
    for i in range(1, panes):
        u = ia0 + (ia1 - ia0) * i / panes
        fbox(u - 0.022, u + 0.022, iz0 + 0.04, iz1 - 0.04, deep=0.03, skip='Z')
    zm = (iz0 + iz1) / 2
    fbox(ia0 + 0.04, ia1 - 0.04, zm - 0.02, zm + 0.02, deep=0.03, skip='Z')
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(ia0, iz0), pt(ia1, iz0), pt(ia1, iz1), pt(ia0, iz1)]
    norm = (1, 0, 0) if axis == 0 else (0, -1, 0)
    gl.mesh.face(q, norm, 'a51_glass', (216, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    lo, hi = [0, 0, iz0], [0, 0, iz1]
    lo[axis], hi[axis] = pane_at - 0.02, pane_at + 0.02
    lo[1 - axis], hi[1 - axis] = ia0, ia1
    gl.mesh.solid(lo, hi)


# Ground-floor north windows (strictly recessed between Y1 and N_OUT so zero coplanar faces with vgsfrates04!)
industrial_window(1, WIN_NW[0], WIN_NW[1], WIN_NW[2], WIN_NW[3], 9.935, Y1, panes=3)
industrial_window(1, WIN_NE[0], WIN_NE[1], WIN_NE[2], WIN_NE[3], 9.935, Y1, panes=3)
# High clerestory windows
for a, b in CLERE_N:
    industrial_window(1, a, b, HIGH_Z0, HIGH_Z1, 9.935, Y1, panes=4)
for a, b in CLERE_W:
    industrial_window(0, a, b, HIGH_Z0, HIGH_Z1, -7.405, X0, panes=3)
for a, b in CLERE_E:
    industrial_window(0, a, b, HIGH_Z0, HIGH_Z1, 2.435, X_MID, panes=3)

# Entrance casing strictly on interior side (clear of cut.frame reveal planes at +-DOOR_HALF and DOOR_TOP!)
wf.mesh.box((-DOOR_HALF - 0.14, Y1 - 0.045, F + 0.006), (-DOOR_HALF - 0.02, Y1 - 0.01, DOOR_TOP + 0.08), STEEL_T, (212, 216, 220), skip='Z')
wf.mesh.box((DOOR_HALF + 0.02, Y1 - 0.045, F + 0.006), (DOOR_HALF + 0.14, Y1 - 0.01, DOOR_TOP + 0.08), STEEL_T, (212, 216, 220), skip='Z')
wf.mesh.box((-DOOR_HALF - 0.14, Y1 - 0.045, DOOR_TOP + 0.02), (DOOR_HALF + 0.14, Y1 - 0.01, DOOR_TOP + 0.12), STEEL_T, (212, 216, 220), skip='Z')
# Small transom panel above doors (centered cleanly inside reveal, clear of +-DOOR_HALF & DOOR_TOP planes)
wf.mesh.box((-DOOR_HALF + 0.03, Y1 + 0.025, DOOR_TOP + 0.03), (DOOR_HALF - 0.03, N_OUT - 0.025, DOOR_TOP + 0.22), BOARDS_DARK_T, (72, 50, 36), skip='zZ')
wf.mesh.make()
gl.mesh.make(glass=True)

# Real swinging double showroom doors ('portal': slim dark wood & brass with see-through glass, 0.95 x 2.10 m each!)
door_l = p.door('portal', (-0.952, 9.93, F), 0)
door_r = p.door('portal', (0.952, 9.93, F), 180)

# Exterior signboard above main north entrance — mounted PROUD of the folded cargo doors & locking bars (y = N_OUT + 0.16..0.27)!
_sw, _sh, _sd = 4.60, 0.92, 0.11
_sv = np.array([
    [_sw / 2, _sd, -_sh / 2], [-_sw / 2, _sd, -_sh / 2], [-_sw / 2, _sd, _sh / 2], [_sw / 2, _sd, _sh / 2],
    [_sw / 2, 0.0, -_sh / 2], [-_sw / 2, 0.0, -_sh / 2], [-_sw / 2, 0.0, _sh / 2], [_sw / 2, 0.0, _sh / 2],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('ps_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(STEEL_T, (200, 204, 208, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (0.0, N_OUT + 0.16, DOOR_TOP + 0.96))

# ---------------------------------------------------------------------------------------------------- giant real casino mirror
# Framed gilded real in-game mirror centered behind the white grand piano on the south wall
MIR_X0, MIR_X1 = -5.10, 0.20
MIR_Z0, MIR_Z1 = F + 0.85, F + 3.40
MIR_Y = Y0 + 0.06
# Order bottom-left to bottom-right for someone looking SOUTH (-y) into it: left is +x (MIR_X1), right is -x (MIR_X0)
p.mirror('PianoMirror', [
    local(MIR_X1, MIR_Y, MIR_Z0),
    local(MIR_X0, MIR_Y, MIR_Z0),
    local(MIR_X0, MIR_Y, MIR_Z1),
    local(MIR_X1, MIR_Y, MIR_Z1),
], 1.0)

mframe = sets.Set(p, 'mirror_frame', (0, 0, 0), 270, 1)
mf = mframe.mesh
# Ornate gilded brass & mahogany casino frame around the real mirror
mf.box((MIR_X0 - 0.16, Y0, MIR_Z0 - 0.16), (MIR_X1 + 0.16, Y0 + 0.11, MIR_Z0), BOARDS_DARK_T, MAHOG)
mf.box((MIR_X0 - 0.16, Y0, MIR_Z1), (MIR_X1 + 0.16, Y0 + 0.11, MIR_Z1 + 0.16), BOARDS_DARK_T, MAHOG)
mf.box((MIR_X0 - 0.16, Y0, MIR_Z0), (MIR_X0, Y0 + 0.11, MIR_Z1), BOARDS_DARK_T, MAHOG)
mf.box((MIR_X1, Y0, MIR_Z0), (MIR_X1 + 0.16, Y0 + 0.11, MIR_Z1), BOARDS_DARK_T, MAHOG)
# Inner tarnished gold fillet trim
mf.box((MIR_X0 - 0.04, Y0 + 0.04, MIR_Z0 - 0.04), (MIR_X1 + 0.04, Y0 + 0.12, MIR_Z0), 'metalic_64', GOLD)
mf.box((MIR_X0 - 0.04, Y0 + 0.04, MIR_Z1), (MIR_X1 + 0.04, Y0 + 0.12, MIR_Z1 + 0.04), 'metalic_64', GOLD, skip='Z')
mf.box((MIR_X0 - 0.04, Y0 + 0.04, MIR_Z0), (MIR_X0, Y0 + 0.12, MIR_Z1), 'metalic_64', GOLD)
mf.box((MIR_X1, Y0 + 0.04, MIR_Z0), (MIR_X1 + 0.04, Y0 + 0.12, MIR_Z1), 'metalic_64', GOLD)
# Two Art-Deco vertical pilasters flanking the mirror
for px in (MIR_X0 - 0.24, MIR_X1 + 0.24):
    mf.box((px - 0.08, Y0, F), (px + 0.08, Y0 + 0.15, MIR_Z1 + 0.24), BOARDS_DARK_T, WALNUT)
    mf.box((px - 0.03, Y0 + 0.12, F + 0.30), (px + 0.03, Y0 + 0.16, MIR_Z1 + 0.12), 'metalic_64', GOLD)
# Raised baseboard plinth below mirror
mf.box((MIR_X0 - 0.20, Y0, F), (MIR_X1 + 0.20, Y0 + 0.22, MIR_Z0 - 0.16), BOARDS_DARK_T, (64, 42, 32), solid=True)
mf.make()

# ---------------------------------------------------------------------------------------------------- instrument builders
def add_white_grand_on_mesh(gm):
    """Build a gleaming 1992 white showroom grand piano centered at (0, 0, z=0.22) on the turntable mesh `gm`."""
    z0 = 0.22   # top of turntable platform
    IVORY = (242, 238, 228)
    GOLD_C = (206, 174, 92)
    DARK_C = (34, 30, 28)

    # Platform circular drum (walnut skirt, brass kick ring, burgundy carpet top)
    gm.rod((0, 0, 0.0), (0, 0, 0.045), 2.02, 'metalic_64', GOLD_C, sides=24)
    gm.rod((0, 0, 0.045), (0, 0, 0.195), 2.00, BOARDS_DARK_T, (72, 46, 32), sides=24)
    gm.rod((0, 0, 0.195), (0, 0, z0), 2.03, 'metalic_64', GOLD_C, sides=24)
    gm.rod((0, 0, z0 - 0.002), (0, 0, z0 + 0.005), 1.97, CARPET_T, (226, 204, 204), sides=24)

    # Piano oriented with keyboard facing +y (toward north doorway when turntable starts!)
    # Tapered white legs + brass caster wheels
    leg_pts = [(-0.66, 0.72), (0.66, 0.72), (0.0, -1.16)]
    for lx, ly in leg_pts:
        gm.rod((lx, ly, z0 + 0.05), (lx, ly, z0 + 0.70), 0.058, PAINT, IVORY, sides=8, end_radius=0.072)
        gm.rod((lx, ly, z0), (lx, ly, z0 + 0.05), 0.036, 'metalic_64', GOLD_C, sides=6)

    # Pedal lyre & 3 brass pedals
    gm.box((-0.14, 0.62, z0 + 0.06), (0.14, 0.68, z0 + 0.12), PAINT, IVORY)
    for px in (-0.09, 0.09):
        gm.rod((px, 0.65, z0 + 0.12), (px, 0.65, z0 + 0.70), 0.018, PAINT, IVORY, sides=6)
    for px in (-0.07, 0.0, 0.07):
        gm.box((px - 0.015, 0.66, z0 + 0.08), (px + 0.015, 0.78, z0 + 0.10), 'metalic_64', GOLD_C)

    # Curved grand body (multi-block stepped rim approximating the iconic S-curve)
    gm.box((-0.76, 0.10, z0 + 0.70), (0.76, 0.84, z0 + 0.99), PAINT, IVORY)         # front straight case
    gm.box((-0.74, -0.56, z0 + 0.70), (0.58, 0.12, z0 + 0.99), PAINT, IVORY)        # mid curve
    gm.box((-0.68, -1.06, z0 + 0.70), (0.28, -0.52, z0 + 0.99), PAINT, IVORY)       # tail sweep
    gm.rod((-0.20, -1.02, z0 + 0.70), (-0.20, -1.02, z0 + 0.99), 0.48, PAINT, IVORY, sides=12)  # rounded tail!
    # Interior gilded soundboard/harp visible inside open lid
    gm.box((-0.66, -0.92, z0 + 0.985), (0.48, 0.56, z0 + 0.998), HARP_T, (255, 255, 255), fit=True)

    # Keyboard bed & 88 keys facing +y (bass->treble left->right for seated player!)
    gm.box((-0.74, 0.82, z0 + 0.68), (0.74, 1.06, z0 + 0.76), PAINT, IVORY)
    gm.box((-0.74, 0.82, z0 + 0.76), (-0.68, 1.06, z0 + 0.83), PAINT, IVORY)        # left cheek
    gm.box((0.68, 0.82, z0 + 0.76), (0.74, 1.06, z0 + 0.83), PAINT, IVORY)          # right cheek
    gm.face([(0.68, 1.05, z0 + 0.762), (-0.68, 1.05, z0 + 0.762),
             (-0.68, 0.84, z0 + 0.762), (0.68, 0.84, z0 + 0.762)],
            (0, 0, 1), KEYS_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # Music desk with sheet music
    gm.box((-0.38, 0.68, z0 + 0.99), (0.38, 0.72, z0 + 1.24), PAINT, IVORY)
    gm.box((-0.26, 0.72, z0 + 1.02), (0.26, 0.735, z0 + 1.21), PAINT, (242, 236, 218))

    # Propped-open white lid as a closed 3 cm 3D slab (hinged along x = -0.72!)
    ang = math.radians(32)
    def tilt(x, y, z):
        dx, dz = x - (-0.72), z - (z0 + 1.00)
        return (-0.72 + dx * math.cos(ang) - dz * math.sin(ang), y, z0 + 1.00 + dx * math.sin(ang) + dz * math.cos(ang))
    pts_top = [tilt(-0.72, 0.76, z0 + 1.04), tilt(0.76, 0.76, z0 + 1.04),
               tilt(0.32, -1.24, z0 + 1.04), tilt(-0.72, -1.24, z0 + 1.04)]
    pts_bot = [tilt(-0.72, 0.76, z0 + 1.00), tilt(0.76, 0.76, z0 + 1.00),
               tilt(0.32, -1.24, z0 + 1.00), tilt(-0.72, -1.24, z0 + 1.00)]
    gm.face(pts_top, (-math.sin(ang), 0, math.cos(ang)), PAINT, IVORY)
    gm.face(list(reversed(pts_bot)), (math.sin(ang), 0, -math.cos(ang)), PAINT, (216, 210, 198))
    for i in range(4):
        j = (i + 1) % 4
        en = np.cross(np.subtract(pts_top[j], pts_top[i]), np.subtract(pts_bot[i], pts_top[i]))
        en = tuple(en / max(np.linalg.norm(en), 1e-6))
        gm.face([pts_bot[i], pts_bot[j], pts_top[j], pts_top[i]], en, PAINT, (230, 226, 216))
    # Brass prop stick holding the lid open
    gm.rod((0.68, 0.42, z0 + 0.99), tilt(0.68, 0.42, z0 + 1.00), 0.016, 'metalic_64', GOLD_C, sides=6)
    # Matching tufted burgundy/white grand bench with brass feet
    gm.box((-0.44, 1.24, z0 + 0.44), (0.44, 1.62, z0 + 0.50), PAINT, IVORY)
    gm.box((-0.42, 1.26, z0 + 0.50), (0.42, 1.60, z0 + 0.55), CARPET_T, (226, 200, 200))
    for bx in (-0.38, 0.34):
        for by in (1.28, 1.54):
            gm.box((bx, by, z0 + 0.04), (bx + 0.05, by + 0.05, z0 + 0.44), PAINT, IVORY)
            gm.box((bx, by, z0), (bx + 0.05, by + 0.05, z0 + 0.04), 'metalic_64', GOLD_C)


# Build turning white grand piano as its OWN model centered at (-2.45, 4.45, F) for moving.turn()!
TURN_AT = (-2.45, 4.45, F)
tset = sets.Set(p, 'turntable_grand', (0, 0, 0), 270, 99)
add_white_grand_on_mesh(tset.mesh)
turn_part = tset.mesh.part()
turntable = p.make([turn_part], TURN_AT, collision=None, name='ar_pianoturn')
moving.turn(p, turntable, 'z', 6, hours=(0, 24))

# Static collision covering platform + spinning grand piano envelope (so CJ cannot walk through the piano!)
tcol = sets.Set(p, 'turntable_col', (0, 0, 0), 270, 100)
tcol.mesh.solid((TURN_AT[0] - 1.92, TURN_AT[1] - 1.92, F), (TURN_AT[0] + 1.92, TURN_AT[1] + 1.92, F + 0.25))
tcol.mesh.solid((TURN_AT[0] - 1.28, TURN_AT[1] - 1.38, F + 0.25), (TURN_AT[0] + 1.28, TURN_AT[1] + 1.48, F + 1.28))
tcol.occupies((TURN_AT[0] - 2.05, TURN_AT[1] - 2.05, F), (TURN_AT[0] + 2.05, TURN_AT[1] + 2.05, F + 2.1))
tcol.mesh.make()


def upright_piano(name, x, y, facing, wood_col=WALNUT, cloth=None, bench=True, opened=False, mirrored=False, tag=False, seed=0):
    """A believable 1992 upright or spinet piano. Facing = direction the player looks (keys at -y in Set frame)."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    um = s.mesh
    w, d, h = 1.48, 0.62, 1.24
    # Feet + brass caster base
    um.box((-w / 2, -0.32, 0.0), (w / 2, 0.30, 0.07), BOARDS_DARK_T, tuple(max(0, c - 24) for c in wood_col))
    # Main cabinet back & lower knee panel
    um.box((-w / 2, -0.04, 0.07), (w / 2, 0.30, h), BOARDS_DARK_T, wood_col)
    if opened:
        # Opened upright for tuner: golden cast-iron harp, fanned strings & red felt visible!
        um.face([(-w / 2 + 0.06, -0.045, 0.14), (w / 2 - 0.06, -0.045, 0.14),
                 (w / 2 - 0.06, -0.045, h - 0.06), (-w / 2 + 0.06, -0.045, h - 0.06)],
                (0, -1, 0), HARP_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        # Top lid removed / leaning aside
        um.box((w / 2 + 0.06, -0.02, 0.0), (w / 2 + 0.11, 0.28, h - 0.08), BOARDS_DARK_T, wood_col)
    else:
        um.box((-w / 2 + 0.04, -0.14, 0.07), (w / 2 - 0.04, -0.02, 0.68), BOARDS_DARK_T, wood_col)
        um.box((-w / 2, -0.18, 0.78), (w / 2, -0.02, h - 0.04), BOARDS_DARK_T, wood_col)
        # Decorative upper panel (or casino mirror inlay!)
        if mirrored:
            um.box((-w / 2 + 0.10, -0.20, 0.84), (w / 2 - 0.10, -0.18, h - 0.12), MIR_PANEL_T, (255, 255, 255), fit=True)
            um.box((-w / 2 + 0.06, -0.205, 0.82), (w / 2 - 0.06, -0.185, 0.845), 'metalic_64', GOLD)
            um.box((-w / 2 + 0.06, -0.205, h - 0.125), (w / 2 - 0.06, -0.185, h - 0.10), 'metalic_64', GOLD)
        else:
            um.box((-w / 2 + 0.08, -0.20, 0.86), (w / 2 - 0.08, -0.18, h - 0.12), BOARDS_DARK_T, tuple(min(255, c + 16) for c in wood_col))
        um.box((-w / 2 - 0.02, -0.21, h - 0.04), (w / 2 + 0.02, 0.31, h), BOARDS_DARK_T, wood_col)  # top lid
    # Side cheeks & front tapered legs
    for sx in (-1, 1):
        xa, xb = sorted((sx * (w / 2 - 0.06), sx * w / 2))
        um.box((xa, -0.28, 0.68), (xb, -0.02, h - 0.02), BOARDS_DARK_T, wood_col)
        um.box((xa, -0.34, 0.07), (xb, -0.26, 0.68), BOARDS_DARK_T, wood_col)
    # Keybed + ivory/ebony keyboard
    um.box((-w / 2, -0.44, 0.68), (w / 2, -0.04, 0.74), BOARDS_DARK_T, wood_col)
    um.face([(-w / 2 + 0.06, -0.43, 0.743), (w / 2 - 0.06, -0.43, 0.743),
             (w / 2 - 0.06, -0.21, 0.743), (-w / 2 + 0.06, -0.21, 0.743)],
            (0, 0, 1), KEYS_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # Brass pedals
    for px in (-0.11, 0.0, 0.11):
        um.box((px - 0.015, -0.24, 0.08), (px + 0.015, -0.14, 0.105), 'metalic_64', GOLD)
    # Draped canvas dust cloth covering most of the piano as a closed shell (no open underside or one-sided sheet!)
    if cloth:
        hem = 0.24 + (seed % 5) * 0.04
        um.box((-w / 2 - 0.03, -0.24, hem), (w / 2 + 0.03, 0.33, h + 0.03), cloth, (255, 255, 255), tile=1.2)
        um.box((-w / 2 - 0.03, -0.49, hem - 0.02), (w / 2 + 0.03, -0.24, 0.78), cloth, (255, 255, 255), tile=1.2)
        # Soft sloped front over the keybed
        um.face([(-w / 2 - 0.03, -0.49, 0.78), (w / 2 + 0.03, -0.49, 0.78),
                 (w / 2 + 0.03, -0.24, h + 0.03), (-w / 2 - 0.03, -0.24, h + 0.03)],
                (0, -0.88, 0.47), cloth, (255, 255, 255), tile=1.2)
        # Triangular side gussets closing the sloped cloth neatly
        um.face([(-w / 2 - 0.03, -0.24, 0.78), (-w / 2 - 0.03, -0.49, 0.78),
                 (-w / 2 - 0.03, -0.24, h + 0.03)], (-1, 0, 0), cloth, (255, 255, 255), tile=1.2)
        um.face([(w / 2 + 0.03, -0.49, 0.78), (w / 2 + 0.03, -0.24, 0.78),
                 (w / 2 + 0.03, -0.24, h + 0.03)], (1, 0, 0), cloth, (255, 255, 255), tile=1.2)
    if tag:
        um.face([(-0.24, -0.505, 0.62), (0.24, -0.505, 0.62),
                 (0.24, -0.505, 0.86), (-0.24, -0.505, 0.86)],
                (0, -1, 0), 'ps_joke_tag', uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    if bench:
        um.box((-0.38, -0.88, 0.44), (0.38, -0.58, 0.50), BOARDS_DARK_T, wood_col)
        for bx in (-0.34, 0.30):
            for by in (-0.84, -0.64):
                um.box((bx, by, 0.0), (bx + 0.04, by + 0.04, 0.44), BOARDS_DARK_T, wood_col)
        um.solid((-0.40, -0.90, 0), (0.40, -0.56, 0.52))
    um.solid((-w / 2 - 0.03, -0.48, 0), (w / 2 + 0.03, 0.32, h + 0.02))
    s.occupies((-w / 2 - 0.04, -0.92 if bench else -0.50, 0), (w / 2 + 0.04, 0.34, h + 0.05))
    um.make()


def casino_organ(name, x, y, facing, wood_col=(68, 36, 30), cloth=None, mirrored=False, seed=0):
    """A chunky 1970s/80s two-manual Las Venturas casino drawbar organ with brass foot pedals & glowing chrome panel."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    om = s.mesh
    w, h = 1.32, 1.06
    # Pedestal & bass foot pedals
    om.box((-w / 2, 0.06, 0.0), (w / 2, 0.32, h), BOARDS_DARK_T, wood_col)
    om.box((-w / 2, -0.34, 0.0), (-w / 2 + 0.14, 0.06, 0.72), BOARDS_DARK_T, wood_col)
    om.box((w / 2 - 0.14, -0.34, 0.0), (w / 2, 0.06, 0.72), BOARDS_DARK_T, wood_col)
    for px in np.linspace(-0.42, 0.42, 9):
        om.box((px - 0.02, -0.42, 0.02), (px + 0.02, 0.02, 0.065), BOARDS_DARK_T, (186, 152, 82))
    # Two-tier keyboards + drawbar console
    om.box((-w / 2, -0.46, 0.70), (w / 2, 0.06, 0.78), BOARDS_DARK_T, wood_col)
    om.face([(-w / 2 + 0.08, -0.44, 0.783), (w / 2 - 0.08, -0.44, 0.783),
             (w / 2 - 0.08, -0.22, 0.783), (-w / 2 + 0.08, -0.22, 0.783)],
            (0, 0, 1), KEYS_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    om.box((-w / 2, -0.24, 0.78), (w / 2, 0.06, 0.90), BOARDS_DARK_T, wood_col)
    om.face([(-w / 2 + 0.08, -0.22, 0.903), (w / 2 - 0.08, -0.22, 0.903),
             (w / 2 - 0.08, -0.02, 0.903), (-w / 2 + 0.08, -0.02, 0.903)],
            (0, 0, 1), KEYS_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # Stop tabs & chrome/mirrored casino trim
    om.box((-w / 2 + 0.06, -0.04, 0.92), (w / 2 - 0.06, 0.06, 1.04), MIR_PANEL_T if mirrored else PAINT,
           (255, 255, 255) if mirrored else BURG)
    for tx in np.linspace(-0.46, 0.46, 10):
        om.box((tx - 0.02, -0.07, 0.94), (tx + 0.02, -0.04, 0.99), PAINT, (238, 224, 188) if int(abs(tx * 10)) % 2 else (196, 52, 46))
    if mirrored:
        om.box((-w / 2, -0.47, 0.70), (w / 2, -0.45, 0.75), 'metalic_64', GOLD)
        om.box((-w / 2 + 0.02, -0.35, 0.14), (w / 2 - 0.02, 0.05, 0.66), MIR_PANEL_T, (255, 255, 255), fit=True)
    if cloth:
        om.box((-w / 2 - 0.03, -0.48, 0.28), (w / 2 + 0.03, 0.34, h + 0.04), cloth, (255, 255, 255), tile=1.2)
    om.solid((-w / 2 - 0.03, -0.48, 0), (w / 2 + 0.03, 0.34, h + 0.04))
    s.occupies((-w / 2 - 0.05, -0.52, 0), (w / 2 + 0.05, 0.36, h + 0.08))
    om.make()


def draped_baby_grand(name, x, y, facing, seed=0):
    """A compact baby grand piano under a heavy quilted olive-grey moving blanket with ebony legs peeking out."""
    s = sets.Set(p, name, (x, y, F), facing, seed)
    bm = s.mesh
    for lx, ly in ((-0.60, 0.56), (0.60, 0.56), (0.0, -0.92)):
        bm.rod((lx, ly, 0.04), (lx, ly, 0.66), 0.05, PAINT, CHARCOAL, sides=7)
        bm.rod((lx, ly, 0.0), (lx, ly, 0.04), 0.03, 'metalic_64', GOLD, sides=6)
    bm.box((-0.72, -0.32, 0.54), (0.72, 0.72, 1.00), CLOTH_OLIVE, (255, 255, 255), tile=1.4)
    bm.box((-0.64, -1.04, 0.54), (0.44, -0.30, 1.00), CLOTH_OLIVE, (255, 255, 255), tile=1.4)
    bm.rod((-0.12, -0.96, 0.54), (-0.12, -0.96, 1.00), 0.44, CLOTH_OLIVE, (255, 255, 255), sides=10)
    # Glimpse of glossy ebony front corner beneath lifted blanket
    bm.box((0.20, 0.66, 0.66), (0.70, 0.80, 0.78), PAINT, (28, 26, 28))
    bm.solid((-0.72, -1.10, 0), (0.72, 0.78, 1.02))
    s.occupies((-0.76, -1.14, 0), (0.76, 0.82, 1.06))
    bm.make()


# ---------------------------------------------------------------------------------------------------- place 19 pianos & organs!
# Two mirrored show-piece casino organs flanking the giant real mirror on the south back wall
casino_organ('mir_organ_w', -5.45, 0.62, 90, wood_col=MAHOG, mirrored=True, seed=1)
casino_organ('mir_organ_e', 0.55, 0.62, 90, wood_col=MAHOG, mirrored=True, seed=2)

# West wall row of 5 upright pianos facing east (+x => facing = 0 in Set frame? Wait: Set front is -y!
# Turning +y -> -x requires facing = 0? Let's verify: front -y rotated by yaw=facing+90.
# Check sets.turn: facing=90 -> front points +y (north); facing=270 -> front points -y (south);
# facing=0 -> front points +x (east); facing=180 -> front points -x (west)!
upright_piano('up_w1', -6.82, 1.65, 0, wood_col=MAHOG, cloth=CLOTH_CREAM, bench=False, seed=10)
upright_piano('up_w2', -6.82, 3.30, 0, wood_col=WALNUT, cloth=None, bench=True, mirrored=True, seed=11)
upright_piano('up_w3', -6.82, 4.95, 0, wood_col=CHARCOAL, cloth=CLOTH_SLATE, bench=False, seed=12)
upright_piano('up_w4', -6.82, 6.60, 0, wood_col=OAK, cloth=CLOTH_CREAM, bench=False, tag=True, seed=13)   # the Elvis joke!
upright_piano('up_w5', -6.82, 8.25, 0, wood_col=MAHOG, cloth=None, bench=False, seed=14)

# Baby grand under moving blanket in north-west showroom alcove (low so it does NOT block WIN_NW, clear of walkway!)
draped_baby_grand('baby_grand_nw', -4.75, 8.65, 270, seed=15)

# North-east & central-east rows inside the lower east wing (clean spacing, ZERO overlap!)
# South-east back wall row (facing north +y => facing = 90)
upright_piano('up_col', 3.20, 0.64, 90, wood_col=CHARCOAL, cloth=None, bench=False, mirrored=True, seed=42)
upright_piano('up_se1', 4.90, 0.64, 90, wood_col=MAHOG, cloth=CLOTH_SLATE, bench=False, seed=30)
casino_organ('org_se4', 6.50, 0.62, 90, wood_col=CHARCOAL, cloth=CLOTH_CREAM, seed=33)

# East wall row of 4 upright pianos / organs facing west (-x => facing = 180)
upright_piano('up_e1', 6.92, 2.15, 180, wood_col=WALNUT, cloth=CLOTH_CREAM, bench=False, seed=20)
upright_piano('up_e2', 6.92, 3.75, 180, wood_col=CHARCOAL, cloth=CLOTH_OLIVE, bench=False, seed=21)
upright_piano('up_e3', 6.92, 5.35, 180, wood_col=OAK, cloth=None, bench=True, seed=22)
casino_organ('org_e4', 6.86, 6.90, 180, wood_col=WALNUT, cloth=CLOTH_SLATE, seed=23)

# Back-to-back warehouse storage pair in south-east bay (clear aisles on all 4 sides!)
upright_piano('up_se2', 4.65, 2.55, 270, wood_col=WALNUT, cloth=CLOTH_CREAM, bench=False, seed=31)
upright_piano('up_se3', 4.65, 3.55, 90, wood_col=OAK, cloth=CLOTH_OLIVE, bench=False, seed=32)

# Opened upright piano right in the bright north-east workshop light (HERO view from atrium — unobstructed!)
upright_piano('opened_tuner', 4.85, 7.25, 225, wood_col=WALNUT, bench=False, opened=True, seed=40)

# Total instruments: 1 turning white grand + 1 baby grand + 1 opened upright + 2 mirrored casino organs + 2 covered organs + 11 uprights = 18!

# ---------------------------------------------------------------------------------------------------- tuner's workbench (under WIN_NE!)
# Window WIN_NE is x = 3.68..6.28, sill = F + 1.05. Bench is 0.88 m tall -> sits BELOW glass, sunlit!
bench_s = sets.Set(p, 'tuner_bench', (5.00, Y1, F), 270, 50)
bm = bench_s.mesh
bm.box((-1.55, -0.76, 0.82), (1.55, -0.02, 0.88), BOARDS_T, (212, 184, 144))   # thick butcher-block top
for lx in (-1.45, 0.0, 1.37):
    bm.box((lx, -0.70, 0.0), (lx + 0.08, -0.08, 0.82), BOARDS_DARK_T, (78, 56, 38))
bm.box((-1.42, -0.66, 0.18), (1.42, -0.10, 0.22), BOARDS_T, (186, 158, 120))    # lower tool shelf
# Unrolled bolts of scarlet and forest-green damper felt
bm.rod((-1.28, -0.38, 0.94), (-0.82, -0.38, 0.94), 0.065, PAINT, (148, 36, 36), sides=10)
bm.box((-1.26, -0.68, 0.88), (-0.84, -0.38, 0.892), PAINT, (148, 36, 36))
bm.rod((-0.72, -0.30, 0.935), (-0.34, -0.30, 0.935), 0.055, PAINT, (46, 92, 62), sides=10)
# Coils of steel & copper piano wire on wooden spools
for cx, col_ in ((0.06, (188, 114, 58)), (0.34, (198, 202, 208)), (0.60, (176, 102, 52))):
    bm.rod((cx, -0.34, 0.88), (cx, -0.34, 0.98), 0.09, 'metalic_64', col_, sides=12)
    bm.rod((cx, -0.34, 0.98), (cx, -0.34, 1.00), 0.10, BOARDS_DARK_T, (112, 82, 52), sides=12)
# Tuning hammer (T-wrench), rubber muting wedges, open tuning ledger, amber glue pot
bm.rod((0.88, -0.58, 0.895), (1.14, -0.38, 0.895), 0.012, 'metalic_64', STEEL_LIGHT, sides=6)
bm.rod((1.08, -0.50, 0.895), (1.24, -0.32, 0.895), 0.018, BOARDS_DARK_T, WALNUT, sides=6)
for wx in (-0.18, -0.10):
    bm.box((wx, -0.62, 0.88), (wx + 0.05, -0.52, 0.905), PAINT, (178, 66, 56))
bm.box((0.92, -0.28, 0.88), (1.32, -0.08, 0.91), PAINT, (238, 230, 204))
bm.vessel((-0.12, -0.26, 0.88), 0.11, 0.055, 0.01, 0.07, (172, 116, 46), (112, 74, 34))
# Lower shelf spare felt boxes & wire tins
bm.box((-1.15, -0.58, 0.22), (-0.45, -0.18, 0.46), PAINT, (158, 128, 86))
bm.box((0.20, -0.54, 0.22), (0.85, -0.20, 0.42), PAINT, (132, 108, 78))
bm.solid((-1.55, -0.78, 0), (1.55, 0, 0.92))
bench_s.occupies((-1.58, -0.80, 0), (1.58, 0, 1.04))
bm.make()

# Workshop stool right in front of the opened piano (simple round swivel stool matching tuner height)
wst = sets.Set(p, 'tuner_stool', (4.35, 6.55, F), 270, 52)
wst.mesh.rod((0, 0, 0.0), (0, 0, 0.05), 0.20, 'metalic_64', STEEL_DARK, sides=8)
wst.mesh.rod((0, 0, 0.05), (0, 0, 0.48), 0.03, 'metalic_64', STEEL_LIGHT, sides=8)
wst.mesh.rod((0, 0, 0.48), (0, 0, 0.54), 0.17, PAINT, BURG, sides=12)
wst.mesh.solid((-0.18, -0.18, 0), (0.18, 0.18, 0.54))
wst.mesh.make()

# ---------------------------------------------------------------------------------------------------- salesman's desk & chairs
DESK_X, DESK_Y = 1.65, 7.15
desk_s = sets.Set(p, 'sales_desk', (DESK_X, DESK_Y, F), 90, 60)
dm = desk_s.mesh
# Low walnut sit-down desk (front faces north +y in world -> facing=90 in Set frame -> -y local is +y north? Wait: let's check!)
# In Set frame, front is -y. With facing=90, Set -y maps to +y world (north toward doorway!). So customer side is -y local, clerk +y local.
dm.box((-0.82, -0.38, 0.72), (0.82, 0.38, 0.76), BOARDS_DARK_T, WALNUT)
dm.box((-0.80, -0.36, 0.0), (-0.34, 0.36, 0.72), BOARDS_DARK_T, (78, 52, 34))
dm.box((0.34, -0.36, 0.0), (0.80, 0.36, 0.72), BOARDS_DARK_T, (78, 52, 34))
dm.box((-0.34, -0.36, 0.36), (0.34, -0.30, 0.72), BOARDS_DARK_T, (64, 42, 28))     # modesty panel
# Dark green steel cash box, brass desk bell, auction ledger papers, desk lamp
dm.box((-0.56, -0.10, 0.76), (-0.28, 0.14, 0.87), 'metalic_64', (48, 78, 62))
dm.rod((-0.16, -0.18, 0.76), (-0.16, -0.18, 0.81), 0.045, 'metalic_64', GOLD, sides=10)
dm.box((0.12, -0.14, 0.76), (0.48, 0.18, 0.785), PAINT, (238, 232, 212))
dm.rod((0.62, -0.14, 0.76), (0.62, -0.14, 0.79), 0.08, 'metalic_64', GOLD, sides=8)
dm.rod((0.62, -0.14, 0.79), (0.60, -0.12, 1.10), 0.015, 'metalic_64', GOLD, sides=6)
dm.rod((0.58, -0.10, 1.10), (0.58, -0.10, 1.22), 0.13, PAINT, (52, 102, 68), sides=10, end_radius=0.05)
dm.solid((-0.82, -0.38, 0), (0.82, 0.38, 0.78))
desk_s.occupies((-0.84, -0.40, 0), (0.84, 0.40, 1.25))
dm.make()

sets.telephone(p, (DESK_X - 0.56, DESK_Y + 0.16, F + 0.76), 90, CHARCOAL, seed=61)


def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop_%d_%.1f_%.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


# Office chair behind desk (1806 front is +y -> facing 270 looks north +y toward door & customers)
prop(1806, DESK_X, DESK_Y - 0.72, 270, collide=True)
chair_col = sets.Set(p, 'office_chair_col', (DESK_X, DESK_Y - 0.72, F), 270, 62)
chair_col.mesh.solid((-0.28, -0.28, 0.0), (0.28, 0.28, 0.96))
chair_col.mesh.make()
# Two customer chairs facing desk (1720 front is -y -> facing 270 looks south -y into desk; 0.96 m gives full knee room!)
prop(1720, DESK_X - 0.44, DESK_Y + 0.96, 270)
prop(1720, DESK_X + 0.44, DESK_Y + 0.96, 270)

# ---------------------------------------------------------------------------------------------------- crate, dolly, spare boards & wall hangings
crate_s = sets.Set(p, 'crate_dolly', (-2.05, 9.25, F), 270, 70)
cm = crate_s.mesh
cm.box((-0.62, -0.44, 0.0), (0.62, 0.44, 0.96), BOARDS_T, (186, 152, 104),
       faces={'y': dict(texture='ps_crate_lbl', colour=(255, 255, 255), fit=True)})
# Carpeted 4-wheel piano dolly leaning beside crate
cm.box((0.72, -0.26, 0.02), (0.80, 0.26, 0.82), BOARDS_DARK_T, (112, 78, 48))
cm.box((0.70, -0.22, 0.10), (0.72, 0.22, 0.74), CARPET_T, (212, 186, 186))
for wz in (0.10, 0.72):
    for wy in (-0.20, 0.20):
        cm.rod((0.80, wy, wz), (0.85, wy, wz), 0.05, 'metalic_64', STEEL_DARK, sides=8)
cm.solid((-0.64, -0.46, 0), (0.88, 0.46, 0.98))
crate_s.occupies((-0.66, -0.48, 0), (0.90, 0.48, 1.02))
cm.make()

# Spare stacked wooden soundboards / legs along east back wall seam (clear north of org_e4!)
rack_s = sets.Set(p, 'board_rack', (7.02, 8.38, F), 180, 71)
rm = rack_s.mesh
for i in range(5):
    rm.box((-0.55 + i * 0.22, -0.14, 0.0), (-0.50 + i * 0.22, 0.18, 1.55 + (i % 2) * 0.28),
           BOARDS_T, (196 - i * 10, 158 - i * 8, 112 - i * 6))
rm.solid((-0.60, -0.20, 0), (0.60, 0.24, 1.85))
rack_s.occupies((-0.62, -0.22, 0), (0.62, 0.26, 1.90))
rm.make()


def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign_' + name, (x, y, F), facing, 80)
    q = [(-width / 2, -0.025, z - F - height / 2), (width / 2, -0.025, z - F - height / 2),
         (width / 2, -0.025, z - F + height / 2), (-width / 2, -0.025, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(-2.45, Y0 + 0.04, 1.65, 90, 'ps_banner', 5.80, 0.96, 'banner')
hang(2.85, Y0 + 0.04, F + 2.25, 90, 'ps_prices', 1.38, 0.92, 'prices')
hang(X1 - 0.04, 4.70, F + 2.28, 180, 'ps_chart', 1.32, 0.88, 'action_chart')
sets.picture(p, (X1, 1.60, F), 180, image=pictures.state_map((600, 400), (3000, 2900), (512, 384)),
             width=1.24, height=0.92, z=2.15, mount=0.04, frame=WALNUT)

# ---------------------------------------------------------------------------------------------------- industrial lamps & dust shafts
# Overhead warehouse enamel dish lamps (NOT kb_lightshade!) hanging from trusses + lower workshop bay
sets.ceiling_lamps(p, (-2.48, 4.90, F), 270, H_HIGH - F - 0.40, rows=2, columns=2, spacing=(4.8, 4.6), style='dish', colour=(255, 238, 200))
sets.ceiling_lamps(p, (4.85, 5.00, F), 270, H_LOW - F - 0.18, rows=2, columns=1, spacing=(2.4, 4.2), style='dish', colour=(255, 240, 208))

# Subtle translucent sunlit dust shafts slanting diagonally down from high clerestory windows (strictly inside atrium!)
def build_dust_beams():
    v, t, uv, norm, day, night, mat = [], [], [], [], [], [], []
    beams = [
        ((-6.90, 3.15, 2.00), (-2.35, 3.85, F + 0.65), 1.65),
        ((-6.90, 6.75, 2.00), (-3.15, 6.10, F + 0.65), 1.55),
        ((-4.90, 9.45, 1.95), (-3.85, 4.95, F + 0.65), 1.75),
        ((-0.15, 9.45, 1.95), (-1.65, 5.15, F + 0.65), 1.65),
    ]
    for top, bot, width in beams:
        top, bot = np.array(top, float), np.array(bot, float)
        d_vec = bot - top
        d_vec /= np.linalg.norm(d_vec)
        side = np.cross(d_vec, (0, 0, 1))
        if np.linalg.norm(side) < 0.1:
            side = np.array((1, 0, 0))
        side = side / np.linalg.norm(side) * (width / 2)
        n_vec = np.cross(side, d_vec)
        n_vec /= np.linalg.norm(n_vec)
        i0 = len(v)
        v.extend([top - side, top + side, bot + side * 1.25, bot - side * 1.25])
        uv.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
        norm.extend([n_vec] * 4)
        day.extend([(255, 244, 210, 255)] * 4)
        night.extend([(70, 64, 50, 255)] * 4)
        t.extend([(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3)])
        mat.extend([0, 0])
    part = dff.Part(np.array(v, float), np.array(t, int), np.array(mat, int),
                    [dff.material(DUST_T, (255, 248, 224, 255), (1.0, 0.0, 1.0))],
                    np.array(uv, float), np.array(norm, float), np.array(day, np.uint8), np.array(night, np.uint8))
    thing = p.make([part], (0, 0, 0), collision=None, name='ar_pianodust')
    thing.flags = 0x200004   # double-sided, drawn last, zero collision


build_dust_beams()
p.explain('ar_pianodust', 'translucent sunlit dust beams from the high clerestory windows: meant to be walked through, never solid')

# ---------------------------------------------------------------------------------------------------- people (4 total)
# Clerk (salesman behind desk) + Max=2 browsing customers + 1 tuner at opened upright piano
CLERK = (DESK_X, DESK_Y - 1.32)
PAY = (DESK_X, DESK_Y + 1.85)
NODES = [
    (0.0, 13.80),          # 1: outside north yard (wide clear angle to both hidden exits behind container corners)
    (0.0, 8.95),           # 2: inside front entrance
    (-0.20, 6.95),         # 3: promenade before white grand piano
    (DESK_X, 9.05),        # 4: clear north side of customer chairs before desk
    (3.35, 8.45),          # 5: open aisle into east workshop wing
    (3.85, 6.20),          # 6: admire opened piano & tuner
    (-2.45, 7.05),         # 7: north center of turntable
    (-5.30, 6.80),         # 8: north-west corner around turntable
    (-5.25, 1.95),         # 9: south-west corner before west uprights & mirror
    (-2.45, 1.75),         # 10: south center before giant mirror
    (0.15, 1.95),          # 11: south-east corner around turntable
    (0.15, 4.70),          # 12: east side of turntable
]
LINKS = '1-2,2-3,2-4,4-5,5-6,2-7,3-7,7-8,8-9,9-10,10-11,11-12,12-3'
# Both exits tucked behind the solid west/east container walls (y=8.5 < 9.86 -> impossible to see from inside!)
EXITS = [(-12.5, 8.5), (12.5, 8.5)]
SPOTS = [(4, 270), (7, 270), (9, 180), (10, 90), (6, 0)]

ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn_h = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, Y1, H_HIGH + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.PianoStoreLV]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.PianoStoreLV]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,45
Clerk=240, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f

[Crowd.PianoStoreLV]
Radius=45
Center=%s
Ped1=187, %.2f,%.2f,%.2f, %.0f
Ped1Anim=COP_AMBIENT, Copbrowse_loop
''' % (
    box, ANGLE % 360,
    node(0.0, 5.0),
    *local(*CLERK, F + 1.0), turn_h(90),
    node(*EXITS[0]), node(*EXITS[1]),
    '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)),
    LINKS,
    '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn_h(h)) for i, (n, h) in enumerate(SPOTS)),
    turn_h(270),
    node(0.0, 5.0),
    *local(4.32, 6.90, F + 1.0), turn_h(45),
)

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(0.0, 12.6, F + 0.4)
p.opening((-DOOR_HALF, Y1, F), (DOOR_HALF, N_OUT, DOOR_TOP), axis=1)
p.opening((WIN_NW[0], Y1, WIN_NW[2]), (WIN_NW[1], N_OUT, WIN_NW[3]), axis=1)
p.opening((WIN_NE[0], Y1, WIN_NE[2]), (WIN_NE[1], N_OUT, WIN_NE[3]), axis=1)
for a, b in CLERE_N:
    p.opening((a, Y1, HIGH_Z0), (b, N_OUT, HIGH_Z1), axis=1)
for a, b in CLERE_W:
    p.opening((W_OUT, a, HIGH_Z0), (X0, b, HIGH_Z1), axis=0)
for a, b in CLERE_E:
    p.opening((X_MID, a, HIGH_Z0), (E_UPPER_OUT, b, HIGH_Z1), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (0.0, 8.65),
    'turntable north': (-2.45, 7.20),
    'turntable south': (-2.45, 1.75),
    'mirror front': (-2.45, 1.25),
    'west uprights': (-5.20, 4.95),
    'sales desk': (DESK_X, 9.05),
    'behind desk': CLERK,
    'east portal': (3.35, 8.45),
    'tuner bench': (4.95, 8.45),
    'opened piano': (3.85, 6.20),
    'east uprights': (5.90, 3.80),
}.items()}

EYES = [local(*q) for q in (
    (0.0, 8.95, F + 1.65), (-2.45, 7.05, F + 1.65), (-5.20, 4.95, F + 1.65),
    (-2.45, 1.75, F + 1.65), (0.15, 4.70, F + 1.65), (3.35, 8.45, F + 1.65),
    (3.85, 6.20, F + 1.65), (5.90, 3.80, F + 1.65), (1.65, 9.05, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((0.2, 23.0, F + 2.3), (0.0, N_OUT, F + 2.4), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 5.0, 21.0), (0.0, 4.95, F), (1280, 800), 58, cut=B.position[2] - 0.65)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((0.0, 9.10, F + 1.75), (-2.75, 3.20, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((0.65, 2.55, F + 1.78), (4.95, 7.35, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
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
