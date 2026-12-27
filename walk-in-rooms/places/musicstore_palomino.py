"""Dick's Sounds in Palomino Creek: sw_musicstore01 at (2312, 77).

A 1992 small-town independent vinyl record, cassette, CD & hi-fi stereo shop matching the building's painted
"DICK'S SOUNDS — WE TAKE ALL 12\"s" sign and vertical orange roof "STEREO" sign.

Two connected rooms:
- Front showroom (blue exterior): walnut laminate floor, cream-sage plaster above walnut slat wainscoting, burnt-orange
  accents echoing the roof sign, real front glass door and both big storefront windows, a 2-seat headphone listening bar,
  checkout counter with till and dual-turntable preview deck, three vinyl LP flip-bin islands, a stereo & tower-speaker
  demo wall, cassette/CD rack, and a vintage guitar & amp wall display.
- Back brick workshop & stockroom (tan brick annex): concrete floor, exposed brick walls, open 1.40 m archway, real rear
  alley steel door and all three high annex windows kept completely clear, steel LP/parts racks, sorting island, manager
  desk corner, fridge, filing cabinet, tool chest, intake cart, and a stereo repair workbench with oscilloscope under the
  sunny south window.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('MusicStorePalomino', 'sw_musicstore01', (2312, 77), 101300, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_musicstore01 (aligned with world axes, origin at 2311.92, 76.69, 25.48):
# Front blue showroom outer: x = -7.992..8.008, y = 0.008..5.352 (window recess 4.906), flat roof at 4.008
# Back brick annex outer:    x = -6.320..5.734, y = -4.992..0.008, flat roof at 3.164
F = 0.10
HF, HB = 3.60, 2.95               # showroom ceiling, workshop ceiling

FX0, FX1 = -7.80, 7.80            # showroom inner walls (15.60 m wide)
FY0, FY1 = 0.16, 4.74             # showroom south and north (window wall) inner faces
FY_DOOR = 5.14                    # north entry wall inner face (west of x=-4.22)
RECESS_X = -4.22                  # step between front door wall and storefront windows

BX0, BX1 = -6.10, 5.53            # workshop inner walls (11.63 m wide)
BY0, BY1 = -4.68, -0.14           # workshop south and north inner faces

ARCH_X0, ARCH_X1, ARCH_H = -1.00, 0.40, 2.25   # 1.40 m open archway connecting showroom & workshop

# Exact painted door & window openings measured from sw_musicstore01.
# Clear swinging-door openings are 0.89 x 2.065 so the 0.95 x 2.10 door leaves overlap the frame by ~3 cm on left/right/top.
DOOR_N_RAW = (-6.719, -5.562, 2.102)
DOOR_N_C = -6.140
DOOR_N = (DOOR_N_C - 0.445, DOOR_N_C + 0.445, 2.075)

DOOR_S_RAW = (-0.953, 0.359, 2.180)
DOOR_S_C = -0.300
DOOR_S = (DOOR_S_C - 0.445, DOOR_S_C + 0.445, 2.075)

FRONT_WINDOWS = ((-3.844, 2.570), (2.773, 7.586))
FW_SILL, FW_HEAD, FW_GLASS = 0.289, 3.164, 4.90

ANNEX_SILL, ANNEX_HEAD = 1.703, 2.531
ANNEX_W_WIN = (-3.633, -1.359)
ANNEX_E_WIN = (-3.633, -1.359)
ANNEX_S_WIN = (3.305, 4.844)
ANNEX_W_GLASS, ANNEX_E_GLASS, ANNEX_S_GLASS = -6.22, 5.63, -4.89

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='arialbd', accent=None):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if accent:
        d.rectangle((0, 0, w, max(6, h // 12)), fill=accent)
        d.rectangle((0, h - max(6, h // 12), w, h), fill=accent)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 222)
INK = (32, 30, 28)
CHARCOAL = (44, 46, 50)
ORANGE = (198, 92, 34)            # echoes the vertical orange roof "STEREO" sign
MUSTARD = (224, 178, 64)
WALNUT = (122, 82, 48)
WALNUT_DARK = (78, 52, 32)
SAGE_WALL = (228, 224, 210)
STEEL = sets.STEEL

# Warm walnut laminate wood-plank floor for showroom
rng = np.random.RandomState(21)
wf = np.zeros((256, 256, 3), dtype=float)
wf[:, :] = (146, 102, 64)
for r in range(8):
    y0, y1 = r * 32, (r + 1) * 32
    off = (r % 2) * 64 + (r * 19) % 40
    for c in range(3):
        x0 = (off + c * 128) % 256
        shade = rng.uniform(-16, 16)
        wlen = min(128, 256 - x0)
        wf[y0:y1, x0:x0 + wlen] += shade
        if x0 + 128 > 256:
            wf[y0:y1, 0:(x0 + 128) - 256] += shade
        wf[y0:y1, x0:x0 + 2] -= 28
    wf[y0:y0 + 2, :] -= 30
    for g in range(0, 32, 4):
        wf[y0 + g:y0 + g + 1, :] += rng.uniform(-6, 6)
wf += rng.normal(0, 3.5, (256, 256, 1))
FLOOR_WOOD = p.texture('ms_woodfloor', Image.fromarray(np.clip(wf, 0, 255).astype(np.uint8)), plain=True)

# Clean industrial grey concrete workshop floor (NOT dirt!)
conc = np.random.RandomState(22).normal(148, 6, (128, 128, 1)).repeat(3, 2)
conc += np.random.RandomState(23).uniform(-4, 4, (128, 128, 3))
dc = Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8))
d_c = ImageDraw.Draw(dc)
for g in (0, 64):
    d_c.line((0, g, 127, g), fill=(116, 118, 120), width=1)
    d_c.line((g, 0, g, 127), fill=(116, 118, 120), width=1)
FLOOR_CONC = p.texture('ms_concrete', dc, plain=True)

# Warm plaster paint
paint_arr = np.random.RandomState(24).normal(238, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('ms_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Vertical walnut slat wainscoting texture
slat = np.zeros((128, 128, 3), dtype=float)
slat[:, :] = (138, 94, 56)
s_rng = np.random.RandomState(25)
for x in range(0, 128, 8):
    slat[:, x:x + 8] += s_rng.uniform(-12, 12)
    slat[:, x:x + 1] -= 42
slat += s_rng.normal(0, 3, (128, 128, 1))
SLAT_T = p.texture('ms_slat', Image.fromarray(np.clip(slat, 0, 255).astype(np.uint8)), plain=True)

# Tan/buff brick for the back annex matching alleywall3
brick = Image.new('RGB', (128, 128), (186, 174, 152))
db = ImageDraw.Draw(brick)
b_rng = np.random.RandomState(26)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = (int(176 + b_rng.randint(-14, 14)), int(152 + b_rng.randint(-12, 12)), int(118 + b_rng.randint(-10, 10)))
        db.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
BRICK_T = p.texture('ms_brick', Image.fromarray(np.clip(np.asarray(brick, float) + b_rng.normal(0, 5, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)

# Ribbed charcoal doormat
mat = Image.new('RGB', (64, 64), (58, 60, 64))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 38, 42))
MAT_T = p.texture('ms_mat', mat, plain=True)

# One crisp 512x512 atlas of 16 fictional 1992 vinyl LP covers (ZERO real brands/bands!)
COVERS = [
    ((188, 64, 42), CREAM, 'DUST & STEEL', 'RED COUNTY', 'stripe'),
    ((46, 86, 134), MUSTARD, 'ROUTE 89', 'PALOMINO NIGHTS', 'circle'),
    ((34, 34, 38), ORANGE, 'DEEP GROOVE', 'GANTON BRASS', 'bars'),
    ((64, 118, 86), CREAM, 'SLOW TURN', 'BLUEBERRY SOUL', 'vinyl'),
    ((148, 52, 88), MUSTARD, 'MIDNIGHT TAPE', 'VINEWOOD ECHOES', 'circle'),
    ((224, 184, 72), CHARCOAL, 'FLAT TIRE', 'BONE DRIFTERS', 'stripe'),
    ((58, 62, 108), (236, 152, 84), 'LAST CALL', 'TIERRA SUNSET', 'sunset'),
    ((196, 124, 48), (38, 28, 22), 'SIDE B', 'CREEKSIDE FUNK', 'bars'),
    ((72, 108, 122), CREAM, 'HARBOR LIGHT', 'SF FOG', 'sunset'),
    ((128, 44, 44), CREAM, 'BASSLINE 92', 'LS CRUISER', 'bars'),
    ((52, 84, 62), (234, 214, 156), 'CABIN DEMO', 'FLINT PINES', 'circle'),
    ((214, 206, 186), ORANGE, 'AM RADIO', 'MESA HIGHWAY', 'vinyl'),
    ((84, 52, 104), (242, 224, 182), 'NEON MOTEL', 'VENTURAS POP', 'stripe'),
    ((162, 92, 54), CREAM, 'STEEL STRING', 'CREEK PICKERS', 'vinyl'),
    ((42, 112, 118), MUSTARD, 'NIGHT SHIFT', 'BAYSIDE DUB', 'sunset'),
    ((208, 76, 54), (32, 28, 34), 'STATIC FREE', 'HI-FI TEST LP', 'circle'),
]
atlas = Image.new('RGB', (512, 512), (28, 28, 30))
da = ImageDraw.Draw(atlas)
for i, (bg, fg, title, artist, motif) in enumerate(COVERS):
    gx, gy = (i % 4) * 128, (i // 4) * 128
    da.rectangle((gx + 2, gy + 2, gx + 125, gy + 125), fill=bg)
    if motif == 'circle':
        da.ellipse((gx + 30, gy + 44, gx + 98, gy + 112), fill=fg)
        da.ellipse((gx + 48, gy + 62, gx + 80, gy + 94), fill=bg)
    elif motif == 'stripe':
        da.rectangle((gx + 2, gy + 68, gx + 125, gy + 82), fill=fg)
        da.rectangle((gx + 2, gy + 92, gx + 125, gy + 98), fill=fg)
    elif motif == 'bars':
        for b, bh in enumerate((26, 46, 36, 54, 28, 42)):
            bx = gx + 18 + b * 16
            da.rectangle((bx, gy + 114 - bh, bx + 10, gy + 114), fill=fg)
    elif motif == 'vinyl':
        da.ellipse((gx + 26, gy + 42, gx + 102, gy + 118), fill=(24, 24, 26))
        da.ellipse((gx + 52, gy + 68, gx + 76, gy + 92), fill=fg)
    elif motif == 'sunset':
        da.ellipse((gx + 34, gy + 50, gx + 94, gy + 110), fill=fg)
        for sy in (84, 92, 100):
            da.rectangle((gx + 20, gy + sy, gx + 108, gy + sy + 4), fill=bg)
    da.text((gx + 64, gy + 18), artist, font=font(10, 'arialbd'), fill=fg, anchor='mm')
    da.text((gx + 64, gy + 32), title, font=font(11, 'arialbd'), fill=CREAM if fg != CREAM else MUSTARD, anchor='mm')
SLEEVE_T = p.texture('ms_sleeves', atlas, plain=True)

# Oscilloscope CRT screen texture (glowing green sine wave!)
osc = Image.new('RGB', (128, 128), (18, 42, 28))
do = ImageDraw.Draw(osc)
for gx in range(16, 128, 16):
    do.line((gx, 6, gx, 122), fill=(36, 76, 48))
for gy in range(16, 128, 16):
    do.line((6, gy, 122, gy), fill=(36, 76, 48))
pts = [(x, int(64 - 36 * math.sin(x * 0.14))) for x in range(6, 122, 2)]
do.line(pts, fill=(116, 250, 146), width=3)
do.rectangle((2, 2, 125, 125), outline=(48, 52, 56), width=4)
OSC_T = p.texture('ms_scope', osc, plain=True)

# Clean 1992 August calendar (no joke logos)
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dca = ImageDraw.Draw(cal)
dca.rectangle((0, 0, 255, 70), fill=CHARCOAL)
dca.text((128, 26), 'PALOMINO CREEK', font=font(20, 'arialbd'), fill=MUSTARD, anchor='mm')
dca.text((128, 52), 'AUGUST 1992', font=font(17, 'arialbd'), fill=CREAM, anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dca.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=ORANGE if i == 0 else CHARCOAL, anchor='mm')
dca.line((10, 104, 246, 104), fill=(176, 170, 158), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 22:
            dca.ellipse((x - 11, y - 9, x + 11, y + 9), outline=ORANGE, width=2)
        dca.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dca.rectangle((2, 2, 253, 253), outline=WALNUT_DARK, width=4)
CAL_T = p.texture('ms_calendar', cal)

# Store signs & posters (ZERO real brands!)
sign('ms_banner', (512, 128), CHARCOAL, [
    (0.38, "DICK'S SOUNDS", 0.40, MUSTARD),
    (0.76, "WE BUY & TRADE 12\" LPs  ·  CASSETTES  ·  HI-FI", 0.16, CREAM),
], border=ORANGE, accent=ORANGE)
sign('ms_hifi_sign', (512, 128), CHARCOAL, [
    (0.50, 'HI-FI  ·  SPEAKERS  ·  DECKS', 0.34, CREAM),
], border=ORANGE, accent=ORANGE)
sign('ms_arch_sign', (512, 128), WALNUT_DARK, [
    (0.52, 'WORKSHOP & STOCKROOM', 0.42, CREAM),
], border=MUSTARD)
sign('ms_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', 0.22, ORANGE),
    (0.42, 'Tue - Sat  10 - 7', 0.10, INK),
    (0.57, 'Sunday  12 - 5', 0.10, INK),
    (0.72, 'Monday  Closed', 0.10, ORANGE),
    (0.87, 'Cash for clean vinyl', 0.085, CHARCOAL),
], border=CHARCOAL)
sign('ms_joke', (256, 128), CREAM, [
    (0.34, "NO 'STAIRWAY'", 0.22, ORANGE),
    (0.68, 'ON DEMO AMPS', 0.20, INK),
], border=CHARCOAL)
sign('ms_nowplay', (256, 128), CHARCOAL, [
    (0.30, 'NOW PLAYING', 0.18, MUSTARD),
    (0.68, 'MASTER SOUNDS 98.3', 0.18, CREAM),
], border=ORANGE)
sign('ms_poster1', (256, 512), (176, 56, 38), [
    (0.14, 'LIVE IN CONCERT', 0.055, CREAM),
    (0.27, 'RED COUNTY', 0.095, MUSTARD),
    (0.39, 'RAMBLERS', 0.095, MUSTARD),
    (0.62, 'DUST & STEEL TOUR', 0.06, CREAM),
    (0.76, 'FRI 8 PM · PALOMINO', 0.05, CREAM),
    (0.88, 'NEW LP IN STOCK', 0.055, MUSTARD),
], border=CREAM)
sign('ms_poster2', (256, 512), (38, 68, 102), [
    (0.14, 'NEW ARRIVAL', 0.06, MUSTARD),
    (0.30, 'BLUEBERRY', 0.10, CREAM),
    (0.42, 'SOUL', 0.11, MUSTARD),
    (0.62, 'SLOW TURN LP', 0.065, CREAM),
    (0.76, 'TAPE & VINYL $9.99', 0.05, CREAM),
    (0.88, 'LISTEN AT BAR', 0.055, MUSTARD),
], border=ORANGE)
sign('ms_tag', (256, 128), (242, 226, 168), [
    (0.32, 'REPAIR #104', 0.22, ORANGE),
    (0.68, 'LEFT CH HUM', 0.20, INK),
], border=INK)

# ---------------------------------------------------------------------------------------------------- room shells
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_banded(axis, at, a0, a1, facing, bands, h_top, holes=(), trim_cols=(WALNUT_DARK, CHARCOAL)):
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
    trims = [(F, F + 0.11, trim_cols[1], 0.02), (h_top - 0.08, h_top, (226, 222, 212), 0.025)]
    if len(bands) > 1:
        dado = bands[0][1]
        trims.append((dado - 0.025, dado + 0.035, trim_cols[0], 0.025))
    for z0, z1, col, thick in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, h_top, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(h_top, h_top)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


SHOW_BANDS = ((F, 1.00, SLAT_T, 1.2, (218, 204, 186)), (1.00, HF, PAINT, 1.0, SAGE_WALL))
WORK_BANDS = ((F, HB, BRICK_T, 1.1, (238, 226, 208)),)

# Floors & thresholds extending cleanly to outer wall planes (1.2 cm above 0.008 sidewalk/alley)
flat(FX0, FY0, FX1, FY1, F, True, FLOOR_WOOD, 1.1)
flat(FX0, FY1, RECESS_X, FY_DOOR, F, True, FLOOR_WOOD, 1.1)
flat(DOOR_N_RAW[0], FY_DOOR, DOOR_N_RAW[1], 5.36, F, True, FLOOR_WOOD, 1.1)
flat(ARCH_X0, BY1, ARCH_X1, FY0, F, True, FLOOR_WOOD, 1.1)
flat(BX0, BY0, BX1, BY1, F, True, FLOOR_CONC, 1.4)
flat(DOOR_S_RAW[0], -5.00, DOOR_S_RAW[1], BY0, F, True, FLOOR_CONC, 1.4)

# Ceilings
flat(FX0, FY0, FX1, FY1, HF, False, 'gun_ceiling1128', 1.2, light=1.18)
flat(FX0, FY1, RECESS_X, FY_DOOR, HF, False, 'gun_ceiling1128', 1.2, light=1.18)
flat(BX0, BY0, BX1, BY1, HB, False, 'gun_ceiling1128', 1.2, light=1.08)

# Continuous floor collision slabs
m.solid((FX0 - 0.1, FY0 - 0.3, F - 0.12), (FX1 + 0.1, FY_DOOR + 0.25, F))
m.solid((BX0 - 0.1, BY0 - 0.35, F - 0.12), (BX1 + 0.1, BY1 + 0.32, F))

# Showroom walls
front_win_holes = [(a, b, FW_SILL, FW_HEAD) for a, b in FRONT_WINDOWS]
door_n_hole = [(DOOR_N[0], DOOR_N[1], F, DOOR_N[2])]
arch_hole = [(ARCH_X0, ARCH_X1, F, ARCH_H)]

wall_banded(0, FX0, FY0, FY_DOOR, 1, SHOW_BANDS, HF)
wall_banded(0, FX1, FY0, FY1, -1, SHOW_BANDS, HF)
wall_banded(1, FY_DOOR, FX0, RECESS_X, -1, SHOW_BANDS, HF, door_n_hole)
wall_banded(0, RECESS_X, FY1, FY_DOOR, -1, SHOW_BANDS, HF)
wall_banded(1, FY1, RECESS_X, FX1, -1, SHOW_BANDS, HF, front_win_holes)
wall_banded(1, FY0, FX0, FX1, 1, SHOW_BANDS, HF, arch_hole)

solid_wall(0, FX0, FY0, FY_DOOR, -1, HF)
solid_wall(0, FX1, FY0, FY1, 1, HF)
solid_wall(1, FY_DOOR, FX0, RECESS_X, 1, HF, door_n_hole)
solid_wall(0, RECESS_X, FY1, FY_DOOR, 1, HF)
solid_wall(1, FY1, RECESS_X, FX1, 1, HF, front_win_holes)
solid_wall(1, FY0, FX0, FX1, -1, HF, arch_hole)

# Workshop brick walls
door_s_hole = [(DOOR_S[0], DOOR_S[1], F, DOOR_S[2])]
annex_w_hole = [(ANNEX_W_WIN[0], ANNEX_W_WIN[1], ANNEX_SILL, ANNEX_HEAD)]
annex_e_hole = [(ANNEX_E_WIN[0], ANNEX_E_WIN[1], ANNEX_SILL, ANNEX_HEAD)]
annex_s_hole = [(ANNEX_S_WIN[0], ANNEX_S_WIN[1], ANNEX_SILL, ANNEX_HEAD)]

wall_banded(0, BX0, BY0, BY1, 1, WORK_BANDS, HB, annex_w_hole, (WALNUT_DARK, CHARCOAL))
wall_banded(0, BX1, BY0, BY1, -1, WORK_BANDS, HB, annex_e_hole, (WALNUT_DARK, CHARCOAL))
wall_banded(1, BY0, BX0, BX1, 1, WORK_BANDS, HB, door_s_hole + annex_s_hole, (WALNUT_DARK, CHARCOAL))
wall_banded(1, BY1, BX0, BX1, -1, WORK_BANDS, HB, arch_hole, (WALNUT_DARK, CHARCOAL))

solid_wall(0, BX0, BY0, BY1, -1, HB, annex_w_hole)
solid_wall(0, BX1, BY0, BY1, 1, HB, annex_e_hole)
solid_wall(1, BY0, BX0, BX1, -1, HB, door_s_hole + annex_s_hole)
solid_wall(1, BY1, BX0, BX1, 1, HB, arch_hole)

# Solid two-sided step wall sealing the recess between the blue window wall (y=4.74) and the door wall (y=5.36)
m.box((RECESS_X - 0.06, FY1 - 0.02, F), (RECESS_X + 0.04, 5.36, HF), PAINT, (54, 92, 114), solid=True)
# Archway walnut jambs & header (recessed 1 cm inside wall planes so zero z-fighting with FY0/BY1!)
m.box((ARCH_X0 - 0.04, BY1 + 0.01, F), (ARCH_X0 + 0.01, FY0 - 0.01, ARCH_H + 0.05), PAINT, WALNUT_DARK, solid=True)
m.box((ARCH_X1 - 0.01, BY1 + 0.01, F), (ARCH_X1 + 0.04, FY0 - 0.01, ARCH_H + 0.05), PAINT, WALNUT_DARK, solid=True)
m.box((ARCH_X0 - 0.04, BY1 + 0.01, ARCH_H), (ARCH_X1 + 0.04, FY0 - 0.01, ARCH_H + 0.06), PAINT, WALNUT_DARK, solid=True)
m.box((ARCH_X0, BY1 + 0.01, ARCH_H + 0.06), (ARCH_X1, FY0 - 0.01, HB), PAINT, WALNUT_DARK)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, mullions=2, transom=None, col=CHARCOAL):
    def fbox(u0, u1, w0, w1, deep=0.032):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, col)

    fbox(a0, a1, z0, z0 + 0.048)
    fbox(a0, a1, z1 - 0.048, z1)
    fbox(a0, a0 + 0.048, z0, z1)
    fbox(a1 - 0.048, a1, z0, z1)
    for i in range(1, mullions):
        mu = a0 + (a1 - a0) * i / mullions
        fbox(mu - 0.024, mu + 0.024, z0, z1)
    if transom is not None:
        fbox(a0, a1, transom - 0.022, transom + 0.022)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (1 if inner > pane_at else -1, 0, 0) if axis == 0 else (0, 1 if inner > pane_at else -1, 0)
    glass.mesh.face([pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)], normal, 'a51_glass', (214, 224, 232),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior windowsill
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.008]
    sgn = 1 if inner > pane_at else -1
    low[axis], high[axis] = sorted((inner, inner + 0.06 * sgn))
    low[1 - axis], high[1 - axis] = a0 - 0.03, a1 + 0.03
    frames.mesh.box(low, high, PAINT, WALNUT_DARK)


build_window(1, FRONT_WINDOWS[0][0], FRONT_WINDOWS[0][1], FW_SILL, FW_HEAD, FW_GLASS, FY1, mullions=4, transom=2.55)
build_window(1, FRONT_WINDOWS[1][0], FRONT_WINDOWS[1][1], FW_SILL, FW_HEAD, FW_GLASS, FY1, mullions=3, transom=2.55)
build_window(0, ANNEX_W_WIN[0], ANNEX_W_WIN[1], ANNEX_SILL, ANNEX_HEAD, ANNEX_W_GLASS, BX0, mullions=3, transom=2.12, col=(188, 184, 174))
build_window(0, ANNEX_E_WIN[0], ANNEX_E_WIN[1], ANNEX_SILL, ANNEX_HEAD, ANNEX_E_GLASS, BX1, mullions=3, transom=2.12, col=(188, 184, 174))
build_window(1, ANNEX_S_WIN[0], ANNEX_S_WIN[1], ANNEX_SILL, ANNEX_HEAD, ANNEX_S_GLASS, BY0, mullions=3, transom=2.12, col=(188, 184, 174))

# Jamb panels fitting both swinging doors cleanly inside the painted door frames (z >= F + 0.002 avoids ground z-fighting!)
frames.mesh.box((DOOR_N_RAW[0] - 0.01, FY_DOOR + 0.02, F + 0.002), (DOOR_N[0], 5.36, DOOR_N_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)
frames.mesh.box((DOOR_N[1], FY_DOOR + 0.02, F + 0.002), (DOOR_N_RAW[1] + 0.01, 5.36, DOOR_N_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)
frames.mesh.box((DOOR_N[0], FY_DOOR + 0.02, DOOR_N[2]), (DOOR_N[1], 5.36, DOOR_N_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)

frames.mesh.box((DOOR_S_RAW[0] - 0.01, -5.00, F + 0.002), (DOOR_S[0], BY0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)
frames.mesh.box((DOOR_S[1], -5.00, F + 0.002), (DOOR_S_RAW[1] + 0.01, BY0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)
frames.mesh.box((DOOR_S[0], -5.00, DOOR_S[2]), (DOOR_S[1], BY0 - 0.02, DOOR_S_RAW[2] + 0.01), PAINT, CHARCOAL, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# 0.95 x 2.10 leaves hinged at DOOR_N_C - 0.475 / DOOR_S_C - 0.475 so they overlap the 0.89 x 2.067 openings by 3 cm on left/right/top!
front_door = p.door('shop_narrow', (DOOR_N_C - 0.475, 5.22, 0.02), 0)
rear_door = p.door('steel', (DOOR_S_C - 0.475, -4.82, 0.02), 0)

# ---------------------------------------------------------------------------------------------------- cut sw_musicstore01
vis_holes = [
    ((DOOR_N_RAW[0], FY_DOOR - 0.01, 0.005), (DOOR_N_RAW[1], 5.38, DOOR_N_RAW[2])),
    ((FRONT_WINDOWS[0][0], FY1 - 0.01, FW_SILL), (FRONT_WINDOWS[0][1], 5.05, FW_HEAD)),
    ((FRONT_WINDOWS[1][0], FY1 - 0.01, FW_SILL), (FRONT_WINDOWS[1][1], 5.05, FW_HEAD)),
    ((DOOR_S_RAW[0], -5.02, 0.005), (DOOR_S_RAW[1], BY0 + 0.01, DOOR_S_RAW[2])),
    ((-6.35, ANNEX_W_WIN[0], ANNEX_SILL), (BX0 + 0.01, ANNEX_W_WIN[1], ANNEX_HEAD)),
    ((BX1 - 0.01, ANNEX_E_WIN[0], ANNEX_SILL), (5.76, ANNEX_E_WIN[1], ANNEX_HEAD)),
    ((ANNEX_S_WIN[0], -5.02, ANNEX_SILL), (ANNEX_S_WIN[1], BY0 + 0.01, ANNEX_HEAD)),
]
col_holes = [
    ((DOOR_N_RAW[0], FY_DOOR - 0.01, -0.05), (DOOR_N_RAW[1], 5.45, DOOR_N_RAW[2] + 0.02)),
    ((FRONT_WINDOWS[0][0], FY1 - 0.01, FW_SILL), (FRONT_WINDOWS[0][1], 5.15, FW_HEAD)),
    ((FRONT_WINDOWS[1][0], FY1 - 0.01, FW_SILL), (FRONT_WINDOWS[1][1], 5.15, FW_HEAD)),
    ((DOOR_S_RAW[0], -5.10, -0.05), (DOOR_S_RAW[1], BY0 + 0.01, DOOR_S_RAW[2] + 0.02)),
    ((-6.42, ANNEX_W_WIN[0], ANNEX_SILL), (BX0 + 0.01, ANNEX_W_WIN[1], ANNEX_HEAD)),
    ((BX1 - 0.01, ANNEX_E_WIN[0], ANNEX_SILL), (5.84, ANNEX_E_WIN[1], ANNEX_HEAD)),
    ((ANNEX_S_WIN[0], -5.10, ANNEX_SILL), (ANNEX_S_WIN[1], BY0 + 0.01, ANNEX_HEAD)),
]

SHOW_BOX = ((FX0 - 0.02, FY0 - 0.02, 0.010), (FX1 + 0.02, FY1 + 0.02, 3.90))
RECESS_BOX = ((FX0 - 0.02, FY1 - 0.02, 0.010), (RECESS_X - 0.04, FY_DOOR + 0.02, 3.90))
WORK_BOX = ((BX0 - 0.02, BY0 - 0.02, 0.010), (BX1 + 0.02, FY0 + 0.02, 3.05))

parts = []
for q in B.parts:
    for box in (SHOW_BOX, RECESS_BOX, WORK_BOX):
        q = cut.part(q, *box, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Reveal thickness frames (z >= 0.06 above sidewalk/alley/floor so zero coplanar faces with ground or threshold!)
parts.append(cut.frame((DOOR_N_RAW[0], FY_DOOR, 0.06), (DOOR_N_RAW[1], 5.352, DOOR_N_RAW[2]), 1, 'bluapartwall1_256', uv=0.25))
for a, b in FRONT_WINDOWS:
    parts.append(cut.frame((a, FY1, FW_SILL), (b, 5.008, FW_HEAD), 1, 'bluapartwall1_256', uv=0.25))
parts.append(cut.frame((DOOR_S_RAW[0], -4.992, 0.06), (DOOR_S_RAW[1], BY0, DOOR_S_RAW[2]), 1, 'alleywall3', uv=0.25))
parts.append(cut.frame((-6.320, ANNEX_W_WIN[0], ANNEX_SILL), (BX0, ANNEX_W_WIN[1], ANNEX_HEAD), 0, 'alleywall3', uv=0.25))
parts.append(cut.frame((BX1, ANNEX_E_WIN[0], ANNEX_SILL), (5.734, ANNEX_E_WIN[1], ANNEX_HEAD), 0, 'alleywall3', uv=0.25))
parts.append(cut.frame((ANNEX_S_WIN[0], -4.992, ANNEX_SILL), (ANNEX_S_WIN[1], BY0, ANNEX_HEAD), 1, 'alleywall3', uv=0.25))

solid = B.collision
for box in (SHOW_BOX, RECESS_BOX, WORK_BOX):
    solid = cut.collision(solid, *box, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=2312.0, 79.1764, 25.1914')   # occluder sits straight inside sw_musicstore01

# ---------------------------------------------------------------------------------------------------- prop & mesh helpers
def prop(number, x, y, facing, z=F, collide=True, extra_solid=None):
    """Place a game prop with its front (-y in model space) pointing to `facing` (0=+x, 90=+y, 180=-x, 270=-y)."""
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
    if extra_solid:
        s.mesh.solid(*extra_solid)
        s.mesh.make()
    elif collide:
        s.mesh.make()
    return thing


def sleeve_box(mesh, cx, cy, z0, w=0.31, h=0.31, thick=0.016, idx=0, axis='y'):
    """Solid two-sided 12\" vinyl LP jacket facing along `axis` ('x' or 'y') — zero one-sided warnings!"""
    gx, gy = (idx % 4) * 0.25, (idx // 4) * 0.25
    u0, v0, u1, v1 = gx + 0.008, gy + 0.008, gx + 0.242, gy + 0.242
    back_c = (196, 184, 162)
    face_spec = dict(texture=SLEEVE_T, colour=(255, 255, 255), uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    if axis == 'x':
        mesh.box((cx - thick / 2, cy - w / 2, z0), (cx + thick / 2, cy + w / 2, z0 + h), PAINT, back_c,
                 faces={'x': face_spec, '-x': face_spec})
    else:
        mesh.box((cx - w / 2, cy - thick / 2, z0), (cx + w / 2, cy + thick / 2, z0 + h), PAINT, back_c,
                 faces={'y': face_spec, '-y': face_spec})


def turntable(mesh, cx, cy, z):
    """Detailed low-poly 1992 turntable deck (0.44 x 0.34 m)."""
    mesh.box((cx - 0.22, cy - 0.17, z), (cx + 0.22, cy + 0.17, z + 0.055), PAINT, (38, 40, 44))
    mesh.box((cx - 0.21, cy - 0.16, z + 0.055), (cx + 0.21, cy + 0.16, z + 0.072), STEEL, (168, 172, 176))
    mesh.rod((cx - 0.04, cy, z + 0.072), (cx - 0.04, cy, z + 0.088), 0.145, STEEL, (196, 200, 204), sides=12)
    mesh.rod((cx - 0.04, cy, z + 0.088), (cx - 0.04, cy, z + 0.094), 0.138, PAINT, (26, 26, 28), sides=12)
    mesh.rod((cx - 0.04, cy, z + 0.094), (cx - 0.04, cy, z + 0.098), 0.048, PAINT, ORANGE, sides=10)
    mesh.rod((cx + 0.15, cy + 0.10, z + 0.072), (cx + 0.15, cy + 0.10, z + 0.115), 0.022, STEEL, (70, 72, 76), sides=8)
    mesh.rod((cx + 0.15, cy + 0.10, z + 0.110), (cx + 0.03, cy - 0.06, z + 0.104), 0.008, STEEL, (214, 218, 222), sides=6)
    mesh.box((cx + 0.14, cy - 0.13, z + 0.072), (cx + 0.18, cy - 0.02, z + 0.082), PAINT, (30, 32, 34))


def headphones(mesh, cx, cy, z):
    """Retro over-ear studio headphones resting on a counter."""
    mesh.box((cx - 0.09, cy - 0.04, z), (cx - 0.055, cy + 0.04, z + 0.075), PAINT, (36, 38, 42))
    mesh.box((cx + 0.055, cy - 0.04, z), (cx + 0.09, cy + 0.04, z + 0.075), PAINT, (36, 38, 42))
    mesh.box((cx - 0.075, cy - 0.02, z + 0.075), (cx + 0.075, cy + 0.02, z + 0.10), PAINT, ORANGE)


def studio_speaker(mesh, cx, cy, z, w=0.28, d=0.24, h=0.42, wood=WALNUT):
    """Bookshelf monitor speaker facing -y in Set coordinates."""
    mesh.box((cx - w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z + h), PAINT, wood)
    mesh.box((cx - w * 0.44, cy - d / 2 - 0.008, z + h * 0.08), (cx + w * 0.44, cy - d / 2, z + h * 0.92), PAINT, (30, 32, 36))
    mesh.rod((cx, cy - d / 2 - 0.014, z + h * 0.36), (cx, cy - d / 2 - 0.006, z + h * 0.36), w * 0.30, STEEL, (112, 116, 120), sides=10)
    mesh.rod((cx, cy - d / 2 - 0.018, z + h * 0.36), (cx, cy - d / 2 - 0.008, z + h * 0.36), w * 0.12, PAINT, (24, 24, 26), sides=8)
    mesh.rod((cx, cy - d / 2 - 0.014, z + h * 0.74), (cx, cy - d / 2 - 0.006, z + h * 0.74), w * 0.16, STEEL, (162, 166, 170), sides=8)


def guitar(mesh, x, y, z, col=(188, 52, 38), neck_col=(218, 192, 146), acoustic=False):
    """Wall-hung guitar facing -y in Set local frame (mounted on wall at y=0)."""
    mesh.box((x - 0.04, y - 0.10, z + 0.56), (x + 0.04, y, z + 0.62), STEEL, (48, 50, 54))
    bw = 0.20 if acoustic else 0.16
    bd = 0.11 if acoustic else 0.05
    mesh.box((x - bw, y - 0.14 - bd, z - 0.18), (x + bw, y - 0.14, z + 0.08), PAINT, col)
    mesh.box((x - bw * 0.80, y - 0.14 - bd, z + 0.08), (x + bw * 0.80, y - 0.14, z + 0.24), PAINT, col)
    if acoustic:
        mesh.rod((x, y - 0.14 - bd - 0.006, z + 0.04), (x, y - 0.14 - bd + 0.004, z + 0.04), 0.06, PAINT, (28, 22, 18), sides=10)
    else:
        mesh.box((x - 0.08, y - 0.14 - bd - 0.008, z - 0.10), (x + 0.08, y - 0.14 - bd, z + 0.14), PAINT, (242, 240, 232))
    mesh.box((x - 0.06, y - 0.14 - bd - 0.012, z - 0.11), (x + 0.06, y - 0.14 - bd, z - 0.08), STEEL, (196, 200, 204))
    mesh.box((x - 0.025, y - 0.14 - bd * 0.6 - 0.02, z + 0.24), (x + 0.025, y - 0.14 - bd * 0.6 + 0.01, z + 0.68), PAINT, neck_col)
    mesh.box((x - 0.04, y - 0.14 - bd * 0.6 - 0.022, z + 0.68), (x + 0.04, y - 0.14 - bd * 0.6 + 0.012, z + 0.82), PAINT, col)


def lp_crate(mesh, cx, cy, z, idx=0, col=(42, 44, 48)):
    """Realistic 12\" vinyl milk crate with visible solid LP jackets protruding above."""
    mesh.box((cx - 0.19, cy - 0.19, z), (cx + 0.19, cy + 0.19, z + 0.26), PAINT, col)
    # Recessed dark rim strip + 3 solid LP jackets packed neatly upright
    sleeve_box(mesh, cx, cy - 0.13, z + 0.06, w=0.31, h=0.31, thick=0.022, idx=idx)
    sleeve_box(mesh, cx, cy - 0.02, z + 0.06, w=0.31, h=0.31, thick=0.022, idx=idx + 5)
    sleeve_box(mesh, cx, cy + 0.09, z + 0.06, w=0.31, h=0.31, thick=0.022, idx=idx + 11)


def flip_bin_island(cx, cy, width=1.80, depth=0.84, seed=0):
    """Double-sided walnut 12\" vinyl LP browser island with bright upright two-sided covers."""
    s = sets.Set(p, 'vinyl bin %d' % seed, (cx, cy, F), 270, seed)
    bm = s.mesh
    for lx in (-width / 2 + 0.06, width / 2 - 0.12):
        for ly in (-depth / 2 + 0.06, depth / 2 - 0.12):
            bm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.72), PAINT, WALNUT_DARK)
    bm.box((-width / 2 + 0.06, -depth / 2 + 0.06, 0.22), (width / 2 - 0.06, depth / 2 - 0.06, 0.25), PAINT, WALNUT)
    # Trough base & lower walnut lip (0.74..0.82 so full 12" LP covers stand proudly above!)
    bm.box((-width / 2, -depth / 2, 0.70), (width / 2, depth / 2, 0.74), PAINT, WALNUT)
    bm.box((-width / 2, -depth / 2, 0.74), (width / 2, -depth / 2 + 0.032, 0.82), PAINT, WALNUT_DARK)
    bm.box((-width / 2, depth / 2 - 0.032, 0.74), (width / 2, depth / 2, 0.82), PAINT, WALNUT_DARK)
    bm.box((-width / 2, -depth / 2, 0.74), (-width / 2 + 0.032, depth / 2, 0.96), PAINT, WALNUT_DARK)
    bm.box((width / 2 - 0.032, -depth / 2, 0.74), (width / 2, depth / 2, 0.96), PAINT, WALNUT_DARK)
    bm.box((-width / 2, -0.022, 0.74), (width / 2, 0.022, 1.02), PAINT, WALNUT_DARK)
    # Solid upright 12" vinyl LP sleeves facing EAST/WEST along the main aisle so vibrant covers face walkers!
    for bay in range(5):
        bx = -width / 2 + 0.19 + bay * (width - 0.38) / 4.0
        for row_s in (-1, 1):
            yy = row_s * (depth * 0.24)
            sleeve_box(bm, bx - 0.06, yy, 0.745, w=0.31, h=0.31, thick=0.022, idx=(seed * 5 + bay * 3 + (0 if row_s < 0 else 7)) % len(COVERS), axis='x')
            sleeve_box(bm, bx + 0.06, yy, 0.745, w=0.31, h=0.31, thick=0.022, idx=(seed * 5 + bay * 3 + 4 + (0 if row_s < 0 else 7)) % len(COVERS), axis='x')
        bm.box((bx - 0.08, -0.035, 1.02), (bx + 0.08, 0.035, 1.11), PAINT, ORANGE if bay % 2 == 0 else MUSTARD)
    # Two vinyl milk crates tucked neatly on the lower shelf
    for sx in (-0.42, 0.42):
        lp_crate(bm, sx, 0.0, 0.25, idx=seed * 2 + int(sx > 0) * 3)
    bm.solid((-width / 2, -depth / 2, 0.0), (width / 2, depth / 2, 1.08))
    s.occupies((-width / 2, -depth / 2, 0.0), (width / 2, depth / 2, 1.12))
    bm.make()


# ---------------------------------------------------------------------------------------------------- SHOWROOM FURNITURE
# 1. Headphone Listening Bar along the WEST wall (facing east into shop, x=-7.80..-7.26)
lbar = sets.Set(p, 'listening bar', (FX0, 2.25, F), 0, 10)
lm = lbar.mesh
lm.box((-1.10, -0.52, 0.84), (1.10, 0.0, 0.90), PAINT, WALNUT)
lm.box((-1.10, -0.48, 0.74), (-1.04, 0.0, 0.84), PAINT, WALNUT_DARK)
lm.box((1.04, -0.48, 0.74), (1.10, 0.0, 0.84), PAINT, WALNUT_DARK)
for bx in (-0.98, 0.98):
    lm.box((bx - 0.04, -0.42, 0.0), (bx + 0.04, -0.02, 0.84), STEEL, (46, 48, 52))
turntable(lm, -0.55, -0.26, 0.90)
turntable(lm, 0.55, -0.26, 0.90)
headphones(lm, -0.55, -0.44, 0.90)
headphones(lm, 0.55, -0.44, 0.90)
lm.box((-0.18, -0.22, 0.90), (0.18, -0.08, 1.08), PAINT, CHARCOAL,
       faces={'y': dict(texture='ms_nowplay', colour=(255, 255, 255), fit=True)})
lm.solid((-1.10, -0.52, 0.0), (1.10, 0.0, 0.90))
lbar.occupies((-1.10, -0.52, 0.0), (1.10, 0.0, 1.15))
lm.make()
prop(1805, -6.82, 1.70, 0)
prop(1805, -6.82, 2.80, 0)

# Real GTA SA decorative vinyl discs mounted FLAT against the west wall (front -y turned to facing=0 = EAST!)
prop(1960, FX0 + 0.08, 1.55, 0, z=F + 2.25, collide=False)
prop(1961, FX0 + 0.08, 2.25, 0, z=F + 2.25, collide=False)
prop(1962, FX0 + 0.08, 2.95, 0, z=F + 2.25, collide=False)
prop(2240, -7.22, 0.68, 90, extra_solid=((-0.26, -0.26, 0.0), (0.26, 0.26, 1.05)))

# 2. Checkout & Turntable Counter (x = -4.90..-1.70, y = 1.52..2.22, facing north 90 -> 1.02 m clear clerk aisle!)
CTR_X, CTR_Y = -3.30, 1.88
cs = sets.Set(p, 'shop counter', (CTR_X, CTR_Y, F), 90, 20)
cm = cs.mesh
cm.box((-1.60, -0.33, 0.0), (1.60, 0.33, 0.87), SLAT_T, (206, 178, 146))
cm.box((-1.60, -0.34, 0.0), (1.60, -0.32, 0.11), PAINT, ORANGE)
for u in (-1.20, -0.40, 0.40, 1.20):
    cm.box((u - 0.34, -0.345, 0.17), (u + 0.34, -0.325, 0.78), PAINT, WALNUT_DARK)
cm.box((-1.64, -0.37, 0.87), (1.64, 0.37, 0.92), PAINT, (52, 54, 58))
turntable(cm, -0.82, 0.02, 0.92)
turntable(cm, -0.18, 0.02, 0.92)
cm.box((-0.58, -0.16, 0.92), (-0.42, 0.16, 0.97), PAINT, (32, 34, 38))
for k in range(3):
    cm.box((0.28 + k * 0.02, -0.18, 0.92 + k * 0.02), (0.60 + k * 0.02, 0.14, 0.938 + k * 0.02), PAINT, (218, 194, 152))
cm.box((0.02, -0.31, 0.92), (0.34, -0.285, 1.09), PAINT, CHARCOAL,
       faces={'y': dict(texture='ms_joke', colour=(255, 255, 255), fit=True)})
cm.solid((-1.64, -0.37, 0.0), (1.64, 0.37, 0.92))
cs.occupies((-1.64, -0.37, 0.0), (1.64, 0.37, 1.15))
cs.mesh.make()
# Vintage till (2369 keys at +y -> facing=90 points keys SOUTH toward the clerk behind counter!)
prop(2369, CTR_X - 1.02, CTR_Y - 0.02, 90, z=F + 0.92, collide=False)

# Open-front Rare 12" & Hi-Fi Wall Unit behind counter (y = 0.16..0.50 -> 1.01 m clear clerk aisle!)
bshelf = sets.Set(p, 'back LP shelf', (CTR_X, FY0, F), 90, 21)
bm = bshelf.mesh
# Solid lower credenza (z=0..0.90) + open upper display frame with visible colorful LP covers!
bm.box((-1.65, -0.36, 0.0), (1.65, 0.0, 0.90), PAINT, WALNUT_DARK)
bm.box((-1.65, -0.38, 0.87), (1.65, 0.0, 0.91), PAINT, WALNUT)
bm.box((-1.65, -0.04, 0.91), (1.65, 0.0, 2.15), PAINT, (34, 32, 30))     # dark back panel
bm.box((-1.65, -0.26, 0.91), (-1.59, 0.0, 2.15), PAINT, WALNUT)         # left cheek
bm.box((1.59, -0.26, 0.91), (1.65, 0.0, 2.15), PAINT, WALNUT)           # right cheek
for sz in (1.28, 1.66, 2.08):
    bm.box((-1.60, -0.26, sz), (1.60, 0.0, sz + 0.03), PAINT, WALNUT_DARK)
for r, sz in enumerate((0.92, 1.31, 1.69)):
    for k in range(7):
        lx = -1.32 + k * 0.38
        if r == 0 and k >= 5:
            continue   # clear spot on right end for the black hi-fi stereo stack!
        sleeve_box(bm, lx, -0.11, sz, w=0.31, h=0.31, thick=0.018, idx=(r * 5 + k) % len(COVERS))
bm.solid((-1.65, -0.38, 0.0), (1.65, 0.0, 2.15))
bshelf.occupies((-1.65, -0.38, 0.0), (1.65, 0.0, 2.18))
bm.make()
# Shop's music-playing hi-fi receiver stack facing NORTH (facing=90), clear of south wall!
prop(2101, CTR_X + 1.05, FY0 + 0.30, 90, z=F + 0.91, collide=False)

# 3. Single New-Arrivals Angled LP Bin (clear of door, counter & window!)
flip_bin_island(-3.20, 3.52, width=1.65, depth=0.60, seed=1)
# 4. Two Center-East Double-Sided Vinyl LP Flip-Bin Islands
flip_bin_island(2.55, 2.75, width=1.80, depth=0.84, seed=2)
flip_bin_island(5.45, 2.75, width=1.80, depth=0.84, seed=3)

# 5. Stereo & Speaker Demo Wall (x = 1.50..5.58, y = 0.16..0.80, facing north 90)
plinth = sets.Set(p, 'stereo plinth', (3.54, FY0, F), 90, 30)
pm = plinth.mesh
pm.box((-2.04, -0.64, 0.0), (2.04, 0.0, 0.48), PAINT, WALNUT_DARK)
pm.box((-2.06, -0.66, 0.0), (2.06, -0.63, 0.08), PAINT, ORANGE)
pm.box((-2.06, -0.66, 0.46), (2.06, 0.0, 0.50), PAINT, (52, 54, 58))
for x in np.linspace(-1.90, 1.90, 19):
    pm.box((x - 0.04, -0.06, 0.50), (x + 0.04, 0.0, 2.00), PAINT, WALNUT if int(x * 5) % 2 == 0 else (58, 56, 54))
studio_speaker(pm, -1.68, -0.34, 0.50, wood=WALNUT)
studio_speaker(pm, 1.68, -0.34, 0.50, wood=WALNUT)
pm.solid((-2.06, -0.66, 0.0), (2.06, 0.0, 0.50))
plinth.occupies((-2.06, -0.66, 0.0), (2.06, 0.0, 2.02))
pm.make()
# Real GTA SA hi-fi stereos & boomboxes facing NORTH (facing=90 -> -y faces +y!), clear of acoustic panel!
prop(2102, 2.62, FY0 + 0.38, 90, z=F + 0.50, collide=False)
prop(2103, 3.56, FY0 + 0.38, 90, z=F + 0.50, collide=False)
prop(2101, 4.48, FY0 + 0.38, 90, z=F + 0.50, collide=False)
# Pair of tall wood tower speakers flanking the plinth, grilles facing NORTH (facing=90)!
prop(2230, 1.15, FY0 + 0.36, 90)
prop(2230, 5.95, FY0 + 0.36, 90)

# 6. Open-front Cassette & CD Tall Rack (x = 6.38..7.58, y = 0.16..0.46)
cdrack = sets.Set(p, 'cassette CD rack', (6.98, FY0, F), 90, 35)
cdm = cdrack.mesh
cdm.box((-0.60, -0.04, 0.0), (0.60, 0.0, 2.05), PAINT, (32, 34, 38))         # back panel
cdm.box((-0.60, -0.30, 0.0), (-0.55, 0.0, 2.05), PAINT, CHARCOAL)           # left side
cdm.box((0.55, -0.30, 0.0), (0.60, 0.0, 2.05), PAINT, CHARCOAL)             # right side
cdm.box((-0.60, -0.30, 2.00), (0.60, 0.0, 2.05), PAINT, CHARCOAL)           # top cap
cdm.box((-0.56, -0.28, 0.0), (0.56, 0.0, 0.12), PAINT, CHARCOAL)            # plinth base
cass_cols = (ORANGE, MUSTARD, (72, 132, 168), (196, 68, 74), (82, 152, 98), CREAM, (148, 86, 162))
for r, sz in enumerate((0.24, 0.56, 0.88, 1.20, 1.52, 1.78)):
    cdm.box((-0.56, -0.28, sz - 0.025), (0.56, 0.0, sz), PAINT, WALNUT_DARK)
    for k in range(10):
        cx = -0.49 + k * 0.10
        cdm.box((cx, -0.24, sz), (cx + 0.072, -0.06, sz + 0.145), PAINT, cass_cols[(r * 3 + k) % len(cass_cols)])
cdm.solid((-0.60, -0.30, 0.0), (0.60, 0.0, 2.05))
cdrack.occupies((-0.60, -0.30, 0.0), (0.60, 0.0, 2.08))
cdm.make()

# 7. Vintage Guitars & Combo Amps on the EAST Wall (facing west 180)
gwall = sets.Set(p, 'guitar wall', (FX1, 2.65, F), 180, 40)
gm = gwall.mesh
guitar(gm, -0.82, 0.0, 1.38, col=(188, 52, 38), acoustic=False)
guitar(gm, -0.08, 0.0, 1.38, col=(214, 156, 64), acoustic=True)
guitar(gm, 0.66, 0.0, 1.38, col=(48, 96, 148), acoustic=False)
for ax, ac in ((-0.46, (176, 142, 92)), (0.38, (46, 48, 52))):
    gm.box((ax - 0.28, -0.30, 0.0), (ax + 0.28, -0.02, 0.56), PAINT, ac)
    gm.box((ax - 0.24, -0.31, 0.06), (ax + 0.24, -0.30, 0.44), PAINT, (32, 30, 28))
    gm.box((ax - 0.24, -0.31, 0.45), (ax + 0.24, -0.30, 0.52), STEEL, (196, 198, 202))
gm.solid((-0.80, -0.32, 0.0), (0.70, 0.0, 0.58))
gwall.occupies((-0.95, -0.32, 0.0), (0.85, 0.0, 2.25))
gm.make()

# ---------------------------------------------------------------------------------------------------- WORKSHOP FURNITURE
# 1. Steel Backstock Shelving (NW brick wall & NE brick wall, clear of all windows!)
def stock_rack(cx, cy, width=3.4, seed=50):
    s = sets.Set(p, 'stock rack %d' % seed, (cx, cy, F), 270, seed)
    rm = s.mesh
    for lx in (-width / 2, width / 2 - 0.05):
        for ly in (-0.48, -0.05):
            rm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 2.02), STEEL, (74, 80, 86))
    for sz in (0.12, 0.68, 1.24, 1.80):
        rm.box((-width / 2, -0.50, sz), (width / 2, -0.02, sz + 0.03), STEEL, (96, 102, 108))
    box_cols = ((188, 152, 108), (172, 138, 96), (160, 126, 86), (196, 162, 118))
    for r, sz in enumerate((0.15, 0.71, 1.27)):
        for k in range(int(width / 0.58)):
            bx = -width / 2 + 0.08 + k * 0.56
            bh = 0.34 if (r + k) % 2 == 0 else 0.42
            rm.box((bx, -0.46, sz), (bx + 0.44, -0.06, sz + bh), PAINT, box_cols[(r + k + seed) % len(box_cols)])
            rm.box((bx + 0.14, -0.465, sz + bh * 0.52), (bx + 0.30, -0.455, sz + bh * 0.74), PAINT, CREAM)
    rm.solid((-width / 2, -0.50, 0.0), (width / 2, 0.0, 2.02))
    s.occupies((-width / 2, -0.50, 0.0), (width / 2, 0.0, 2.06))
    rm.make()


stock_rack(-3.75, BY1, width=3.40, seed=50)
stock_rack(3.05, BY1, width=3.40, seed=51)

# 2. West Wall Low LP Crate Pallet (even double-stack across all 4 bays -> never looks like an L-shaped chair!)
pal = sets.Set(p, 'LP crate pallet', (BX0, -2.50, F), 0, 52)
plm = pal.mesh
plm.box((-1.10, -0.68, 0.0), (1.10, -0.02, 0.10), PAINT, (164, 128, 86))
for k, cx in enumerate((-0.78, -0.26, 0.26, 0.78)):
    plm.box((cx - 0.19, -0.56, 0.10), (cx + 0.19, -0.10, 0.44), PAINT, (184, 146, 102) if k % 2 else (44, 46, 50))
    lp_crate(plm, cx, -0.34, 0.44, idx=k * 3, col=(44, 46, 50) if k % 2 else (184, 146, 102))
plm.solid((-1.10, -0.68, 0.0), (1.10, 0.0, 0.85))
pal.occupies((-1.10, -0.68, 0.0), (1.10, 0.0, 0.88))
plm.make()

# 3. SW Manager Desk Corner (desk + office chair + custom steel filing cabinet + staff fridge)
desk = sets.Set(p, 'manager desk', (-3.75, BY0, F), 90, 54)
dm = desk.mesh
dm.box((-0.80, -0.68, 0.70), (0.80, -0.02, 0.75), PAINT, WALNUT)
dm.box((-0.78, -0.64, 0.0), (-0.42, -0.04, 0.70), PAINT, WALNUT_DARK)
dm.box((0.42, -0.64, 0.0), (0.78, -0.04, 0.70), PAINT, WALNUT_DARK)
dm.box((-0.42, -0.08, 0.22), (0.42, -0.04, 0.70), PAINT, WALNUT_DARK)
dm.box((-0.58, -0.44, 0.75), (-0.24, -0.18, 0.79), PAINT, (74, 102, 128))
dm.box((0.36, -0.40, 0.75), (0.64, -0.16, 0.82), PAINT, CHARCOAL)
dm.solid((-0.80, -0.68, 0.0), (0.80, 0.0, 0.75))
desk.occupies((-0.80, -0.68, 0.0), (0.80, 0.0, 0.90))
dm.make()
sets.telephone(p, (-3.68, BY0 + 0.30, F + 0.75), 90, CHARCOAL, seed=55)
sets.cup(p, (-3.25, BY0 + 0.42, F + 0.75), 0, CREAM, mug=True, seed=56)

# 1806 med_office_chair has front at +y -> facing=90 puts +y at -y (SOUTH straight toward the desk!)
prop(1806, -3.75, -3.52, 90, extra_solid=((-0.26, -0.26, 0.0), (0.26, 0.26, 0.95)))
# 2147 cj_kitch1_fridge has front at -y -> facing=90 puts door NORTH into workshop, clear of west & south walls!
prop(2147, -5.38, BY0 + 0.60, 90)

# Custom 3-drawer steel filing cabinet sitting flush against south brick wall (no weird game offset!)
fcab = sets.Set(p, 'filing cabinet', (-2.15, BY0, F), 90, 57)
fm = fcab.mesh
fm.box((-0.24, -0.58, 0.0), (0.24, -0.02, 1.06), STEEL, (82, 90, 96))
for dz in (0.10, 0.42, 0.74):
    fm.box((-0.21, -0.595, dz), (0.21, -0.58, dz + 0.26), STEEL, (104, 112, 118))
    fm.box((-0.07, -0.608, dz + 0.14), (0.07, -0.592, dz + 0.18), STEEL, (206, 210, 214))
    fm.box((-0.09, -0.598, dz + 0.21), (0.09, -0.592, dz + 0.245), PAINT, CREAM)
fm.solid((-0.24, -0.60, 0.0), (0.24, 0.0, 1.06))
fcab.occupies((-0.24, -0.60, 0.0), (0.24, 0.0, 1.08))
fm.make()

# 4. Center-West Timber Sorting & Packing Island (shifted north to y=-2.02 for a wide 1.2 m aisle to manager desk!)
sort = sets.Set(p, 'sorting island', (-3.25, -2.02, F), 270, 58)
stm = sort.mesh
stm.box((-0.90, -0.42, 0.80), (0.90, 0.42, 0.85), PAINT, (196, 162, 118))
for lx in (-0.82, 0.76):
    for ly in (-0.36, 0.30):
        stm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.80), STEEL, (64, 68, 72))
stm.box((-0.80, -0.32, 0.20), (0.80, 0.32, 0.24), PAINT, WALNUT)
lp_crate(stm, -0.48, 0.0, 0.85, idx=9, col=(188, 152, 108))
lp_crate(stm, 0.48, 0.0, 0.85, idx=12, col=(42, 44, 48))
stm.box((-0.18, -0.22, 0.85), (0.18, 0.20, 0.88), PAINT, (238, 234, 224))
stm.solid((-0.90, -0.42, 0.0), (0.90, 0.42, 1.22))
sort.occupies((-0.90, -0.42, 0.0), (0.90, 0.42, 1.24))
stm.make()

# 5. South-East Hi-Fi Repair Workbench (under sunny south annex window! Top 0.90 m, scope 1.26 m < 1.703 sill!)
bench = sets.Set(p, 'repair bench', (3.55, BY0, F), 90, 60)
wbm = bench.mesh
wbm.box((-1.50, -0.74, 0.85), (1.50, -0.02, 0.91), PAINT, (206, 174, 130))
for lx in (-1.42, -0.04, 1.36):
    for ly in (-0.68, -0.10):
        wbm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.85), STEEL, (58, 62, 66))
wbm.box((-1.40, -0.64, 0.22), (1.40, -0.08, 0.26), STEEL, (74, 78, 84))
# Analog CRT Oscilloscope (glowing green sine wave + dials + power LED!)
wbm.box((-1.18, -0.46, 0.91), (-0.70, -0.08, 1.26), PAINT, (192, 194, 186))
wbm.box((-1.14, -0.475, 0.97), (-0.86, -0.455, 1.21), PAINT, (255, 255, 255),
        faces={'y': dict(texture='ms_scope', colour=(255, 255, 255), fit=True)})
wbm.box((-0.82, -0.472, 1.00), (-0.74, -0.455, 1.18), STEEL, (52, 54, 58))
for kz in (1.03, 1.09, 1.15):
    wbm.rod((-0.78, -0.482, kz), (-0.78, -0.468, kz), 0.018, PAINT, (216, 218, 214), sides=8)
wbm.box((-0.82, -0.476, 1.20), (-0.79, -0.465, 1.225), PAINT, ORANGE)
# Open vintage stereo receiver chassis (green PCB, transformer, blue filter caps!)
wbm.box((-0.34, -0.58, 0.91), (0.34, -0.16, 1.03), STEEL, (68, 72, 76))
wbm.box((-0.30, -0.54, 1.03), (0.30, -0.20, 1.05), PAINT, (46, 118, 64))
wbm.box((-0.26, -0.42, 1.05), (-0.10, -0.24, 1.14), STEEL, (116, 118, 124))
for cx in (0.04, 0.14):
    wbm.rod((cx, -0.34, 1.05), (cx, -0.34, 1.12), 0.032, PAINT, (46, 86, 148), sides=8)
# Soldering station + red multimeter + parts trays
wbm.box((0.54, -0.46, 0.91), (0.78, -0.22, 1.02), PAINT, (62, 108, 148))
wbm.box((0.92, -0.54, 0.91), (1.08, -0.32, 0.96), PAINT, ORANGE)
wbm.box((1.16, -0.52, 0.91), (1.42, -0.14, 1.02), PAINT, (186, 56, 46))
wbm.solid((-1.50, -0.74, 0.0), (1.50, 0.0, 1.26))
bench.occupies((-1.50, -0.74, 0.0), (1.50, 0.0, 1.30))
wbm.make()
prop(1805, 3.15, -3.55, 0)

# Compact realistic workshop wastebasket (replaces giant 1.1 m oil-drum barrel!)
wbin = sets.Set(p, 'wastebasket', (1.48, -4.32, F), 90, 61)
wbm2 = wbin.mesh
wbm2.box((-0.18, -0.18, 0.0), (0.18, 0.18, 0.44), STEEL, (74, 78, 84))
wbm2.box((-0.15, -0.15, 0.36), (0.15, 0.15, 0.45), PAINT, (32, 34, 38))
wbm2.solid((-0.18, -0.18, 0.0), (0.18, 0.18, 0.46))
wbin.occupies((-0.18, -0.18, 0.0), (0.18, 0.18, 0.50))
wbm2.make()

# 6. East Wall Red Tool Chest & Test Monitor Speakers (max height 0.86 m < 1.703 m east annex window sill!)
tool = sets.Set(p, 'tool chest', (BX1, -2.50, F), 180, 62)
tm = tool.mesh
tm.box((-0.62, -0.52, 0.0), (0.62, -0.02, 0.86), PAINT, (176, 48, 42))
for dz in (0.14, 0.30, 0.46, 0.62, 0.74):
    tm.box((-0.56, -0.535, dz), (0.56, -0.52, dz + 0.09), PAINT, (148, 38, 34))
    tm.box((-0.18, -0.548, dz + 0.03), (0.18, -0.53, dz + 0.06), STEEL, (206, 210, 214))
studio_speaker(tm, -0.92, -0.30, 0.0, w=0.34, d=0.30, h=0.72, wood=CHARCOAL)
studio_speaker(tm, 0.92, -0.30, 0.0, w=0.34, d=0.30, h=0.72, wood=CHARCOAL)
tm.solid((-1.10, -0.54, 0.0), (1.10, 0.0, 0.86))
tool.occupies((-1.10, -0.54, 0.0), (1.10, 0.0, 0.92))
tm.make()

# 7. Center-East Repair Intake Table (shifted north to y=-1.98 for wide 1.2 m clear aisle to repair bench!)
cart = sets.Set(p, 'intake cart', (2.85, -1.98, F), 270, 64)
ctm = cart.mesh
ctm.box((-0.68, -0.38, 0.76), (0.68, 0.38, 0.81), STEEL, (84, 88, 94))
for lx in (-0.62, 0.56):
    for ly in (-0.32, 0.26):
        ctm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.76), STEEL, (54, 58, 62))
ctm.box((-0.58, -0.28, 0.20), (0.58, 0.28, 0.24), STEEL, (84, 88, 94))
ctm.box((-0.52, -0.22, 0.81), (0.04, 0.20, 0.98), PAINT, (38, 40, 44))
ctm.box((-0.44, -0.24, 0.84), (-0.08, -0.22, 0.96), PAINT, (255, 255, 255),
        faces={'y': dict(texture='ms_tag', colour=(255, 255, 255), fit=True)})
lp_crate(ctm, 0.34, 0.0, 0.81, idx=14)
ctm.solid((-0.68, -0.38, 0.0), (0.68, 0.38, 1.22))
cart.occupies((-0.68, -0.38, 0.0), (0.68, 0.38, 1.24))
ctm.make()

# ---------------------------------------------------------------------------------------------------- signs, posters, mats, lamps
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 70)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(CTR_X, FY0 + 0.01, 2.75, 90, 'ms_banner', 2.40, 0.60, 'banner')
hang(3.54, FY0 + 0.01, 2.60, 90, 'ms_hifi_sign', 2.50, 0.62, 'hifi')
hang((ARCH_X0 + ARCH_X1) / 2, FY0 + 0.01, 2.64, 90, 'ms_arch_sign', 1.48, 0.32, 'arch')
hang(FX0 + 0.01, 3.85, 1.85, 0, 'ms_hours', 0.46, 0.46, 'hours')
hang(FX0 + 0.01, 4.55, 1.85, 0, 'ms_poster1', 0.62, 0.92, 'poster1', tilt=-1.5)
hang(FX1 - 0.01, 4.10, 1.85, 180, 'ms_poster2', 0.62, 0.92, 'poster2', tilt=1.5)
hang(-1.35, FY0 + 0.01, 1.85, 90, CAL_T, 0.52, 0.52, 'calendar')
sets.picture(p, (-5.70, FY0, F), 90, image=pictures.state_map((1400, -400), (2700, 600), (512, 384)),
             width=1.05, height=0.78, z=1.92, mount=0.035, frame=WALNUT_DARK)

mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 75)
mats.mesh.face([(DOOR_N_C - 0.52, 4.30, F + 0.005), (DOOR_N_C + 0.52, 4.30, F + 0.005),
                (DOOR_N_C + 0.52, 5.08, F + 0.005), (DOOR_N_C - 0.52, 5.08, F + 0.005)], (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(DOOR_S_C - 0.52, -4.62, F + 0.005), (DOOR_S_C + 0.52, -4.62, F + 0.005),
                (DOOR_S_C + 0.52, -3.86, F + 0.005), (DOOR_S_C - 0.52, -3.86, F + 0.005)], (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

sets.ceiling_lamps(p, (0.0, 2.45, F), 270, HF - F, rows=2, columns=4, spacing=(3.6, 2.2), style='shade', colour=(255, 232, 192))
sets.ceiling_lamps(p, (-0.30, -2.40, F), 270, HB - F, rows=1, columns=3, spacing=(3.4, 2.0), style='shade', colour=(245, 240, 224))

# ---------------------------------------------------------------------------------------------------- music (1992 record shop)
music.add(p, 'stereo', (CTR_X + 1.05, FY0 + 0.45, F + 1.18), 'Master Sounds 98.3',
          hours=(10, 19), volume=0.45, reach=14,
          speakers=[(1.15, FY0 + 0.55, F + 1.05), (5.95, FY0 + 0.55, F + 1.05)])

# ---------------------------------------------------------------------------------------------------- people (3 locals + shoppers)
CLERK = (-3.25, 0.96)
PAY = (-3.25, 2.72)
# Every linked pair walks straight along clear >= 1.2 m open aisles!
NODES = [
    (DOOR_N_C, 6.80),    # 1 outside front door
    (DOOR_N_C, 4.35),    # 2 inside front door
    (-5.15, 4.30),       # 3 front-west walkway
    (-3.25, 4.30),       # 4 north of New Arrivals bin (along big window)
    (-1.05, 4.10),       # 5 east of New Arrivals bin
    (-1.05, 2.72),       # 6 between archway & counter
    (-3.25, 2.72),       # 7 Pay spot directly in front of counter
    (0.65, 1.50),        # 8 south showroom aisle (front of stereo wall)
    (3.95, 1.50),        # 9 standing in front of hi-fi demo plinth
    (0.65, 3.85),        # 10 north showroom aisle by window
    (3.95, 3.85),        # 11 north of vinyl bin islands
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,6-8,8-9,5-10,10-11'
EXITS = [(-18.5, 6.80), (-12.5, 6.20)]   # west along the sidewalk past the front corner, out of sight from inside
SPOTS = [(7, 180), (9, 180), (11, 180), (8, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(FX0, BY0, -0.4), *local(FX1, FY_DOOR + 0.2, HF + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.MusicStorePalomino]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.MusicStorePalomino]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,50
Clerk=29, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(0.0, 2.0), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

CROWD = [
    (170, (-6.82, 1.70), 90, 'PED, SEAT_idle'),
    (50, (3.15, -3.55), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.MusicStorePalomino]\nRadius=45\nCenter=%s\n' % node(0.0, 2.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_N_C, 7.60, 0.4)
p.opening((DOOR_N[0], FY_DOOR - 0.02, 0.02), (DOOR_N[1], 5.36, DOOR_N[2]), axis=1)
p.opening((DOOR_S[0], -5.00, 0.02), (DOOR_S[1], BY0 + 0.02, DOOR_S[2]), axis=1)
for a, b in FRONT_WINDOWS:
    p.opening((a, FY1 - 0.02, FW_SILL), (b, 4.92, FW_HEAD), axis=1)
p.opening((-6.24, ANNEX_W_WIN[0], ANNEX_SILL), (BX0 + 0.02, ANNEX_W_WIN[1], ANNEX_HEAD), axis=0)
p.opening((BX1 - 0.02, ANNEX_E_WIN[0], ANNEX_SILL), (5.65, ANNEX_E_WIN[1], ANNEX_HEAD), axis=0)
p.opening((ANNEX_S_WIN[0], -4.92, ANNEX_SILL), (ANNEX_S_WIN[1], BY0 + 0.02, ANNEX_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (DOOR_N_C, 4.35),
    'rear door inside': (DOOR_S_C, -3.75),
    'alley outside': (DOOR_S_C, -6.10),
    'counter front': PAY,
    'behind counter': CLERK,
    'listening bar': (-6.15, 2.25),
    'vinyl bins east': (4.00, 2.75),
    'stereo demo wall': (3.55, 1.50),
    'guitar wall': (6.80, 2.65),
    'archway': (-0.30, 0.0),
    'sorting island': (-1.65, -2.02),
    'manager desk': (-3.75, -3.02),
    'repair bench': (3.95, -3.35),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_N_C, 4.35, 1.65), (-5.2, 3.6, 1.65), (-3.25, 2.72, 1.65), (-3.25, 0.96, 1.65),
    (0.0, 3.8, 1.65), (0.8, 1.5, 1.65), (4.0, 1.5, 1.65), (4.0, 3.9, 1.65), (6.7, 2.6, 1.65),
    (-0.30, 0.0, 1.65), (-0.30, -2.3, 1.65), (-0.30, -3.8, 1.65),
    (-1.6, -2.0, 1.65), (-4.7, -2.0, 1.65), (-3.7, -3.0, 1.65),
    (1.6, -2.0, 1.65), (3.9, -3.3, 1.65), (4.2, -1.5, 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-2.2, 23.0, 2.2), (0.2, 5.0, 2.0), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 0.35, 23.5), (0.0, 0.30, 0.0), (1280, 800), 48, cut=B.position[2] + 2.65)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-5.85, 4.35, 1.68), (2.40, 1.65, 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-1.05, -0.55, 1.68), (2.60, -3.55, 1.05), (1280, 800), 80)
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
