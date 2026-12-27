"""Bayside Tackle & Chandlery: the east harbor warehouse bay and south lean-to-adjacent rigging room of hrborbuild_sfn01.

A 1992 Bayside dockside marine supply, bait-and-tackle shop and rigging office behind the wide corrugated steel roll-up
door facing the harbor pier. Features a raised steel roller shutter, weathered brick and sea-slate wainscoting, exposed
dark timber ceiling beams, enamel pendant lamps, a heavy oak service counter with a glass-top lure case, vintage till
and coffee corner, chandlery shelves (tools, marine paint, cleaning gear, paper rolls), a bait & ice cooler, a central
fishing-rod rack and tackle island, stacked wooden crab traps and harbor barrels, a chart-and-coffee table for locals,
and a sunlit Skipper's Office & Rigging Room connected through a real swinging office door and interior glass window.

Both openings match the outside of hrborbuild_sfn01 exactly: the east roll-up bay (alleydoor8, raised cleanly overhead
for walk-in access) and the real south industrial square window (W3 in cm_sfn_warehousewall).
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

p = Place('HarborBayside', 'hrborbuild_sfn01', (-2445, 2312), 101400, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of hrborbuild_sfn01 (aligned with world axes, pos = [-2445.172, 2311.633, 9.336]):
# Outer main hall: x = -10.074..+10.078, y = -4.358..+8.360, ground apron z = -5.351 (world 3.985), eaves z = +1.651.
# East roll-up door (alleydoor8): x = 9.678 (outer brick face 10.078), y = -0.974..+5.100, z = -5.351..-0.337.
# South painted window W3 (cm_sfn_warehousewall): y = -4.343, x = -2.176..-1.204, z = -3.80..-2.75.
F, H = -5.32, -1.35                # 3 cm concrete step from dock (-5.35); 3.97 m tall beamed warehouse ceiling

# Main Chandlery & Bait Shop inner faces (east bay): 7.88 m deep x 10.07 m wide
SX0, SX1 = 1.88, 9.68
SY0, SY1 = -4.12, 5.95

# Skipper's Office & Rigging Room inner faces (west-south wing behind Window 3): 4.46 m deep x 5.07 m wide
OX0, OX1 = -2.75, 1.71
OY0, OY1 = -4.12, 0.95

# Partition wall between Shop and Office at x = 1.71..1.88 (0.17 m thick)
PART_X0, PART_X1, PART_XC = OX1, SX0, (OX1 + SX0) / 2
# Real swinging interior 'office' door (0.95 x 2.10 m) connecting Shop and Office
DOOR_INT_Y0, DOOR_INT_Y1 = -0.55, 0.40
DOOR_INT_TOP = F + 2.10
# Interior timber-framed glass window between Shop and Office
IWIN_Y0, IWIN_Y1 = -3.20, -1.25
IWIN_SILL, IWIN_HEAD = F + 1.00, F + 2.25

# Exact exterior east roll-up bay (alleydoor8)
BAY_Y0, BAY_Y1 = -0.974, 5.100
BAY_YC = (BAY_Y0 + BAY_Y1) / 2     # +2.063
BAY_OPEN_TOP = -2.05               # 3.27 m clear height beneath the raised corrugated steel shutter
BAY_HEAD = -0.337                  # brick lintel top
BAY_OUT_X = 10.078

# Exact exterior south industrial window W3 (cm_sfn_warehousewall)
W3_X0, W3_X1 = -2.176, -1.204
W3_XC = (W3_X0 + W3_X1) / 2        # -1.690
W3_SILL, W3_HEAD = -3.80, -2.75    # 1.52 m to 2.57 m above floor
W3_OUT_Y = -4.343
W3_GLASS_Y = -4.24

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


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
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# Harbor palette: deep marine navy, weathered driftwood/oak, off-white lime plaster, rust buoy orange, slate iron
NAVY = (34, 58, 82)
NAVY_DARK = (26, 42, 60)
CREAM = (238, 234, 220)
INK = (34, 38, 42)
BUOY_ORG = (204, 82, 42)
BUOY_YEL = (224, 178, 56)
SEA_GREEN = (62, 108, 104)
OAK_DARK = (96, 66, 42)
OAK_MID = (156, 114, 72)
IRON = (60, 66, 72)
CHALK = (30, 40, 38)
CHALK_TXT = (236, 236, 226)
CHALK_YEL = (238, 208, 120)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Shop floor: weathered harbor concrete with subtle slab joints & slight salt/oil speckle
rng = np.random.RandomState(41)
conc = np.full((128, 128, 3), (124, 126, 124), dtype=float)
conc += rng.normal(0, 8, (128, 128, 1))
conc[:, :2] -= 26
conc[:2, :] -= 26
conc[:, 63:65] -= 18
conc[63:65, :] -= 18
SHOP_FLOOR_T = p.texture('hb_conc', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# Office floor: warm weathered pine/oak planks
plank = np.full((128, 128, 3), (138, 102, 68), dtype=float)
p_rng = np.random.RandomState(42)
for y in range(0, 128, 16):
    plank[y:y + 16, :] += p_rng.uniform(-12, 12)
    plank[y:y + 1, :] -= 40
plank += p_rng.normal(0, 4, (128, 128, 1))
OFF_FLOOR_T = p.texture('hb_plank', Image.fromarray(np.clip(plank, 0, 255).astype(np.uint8)), plain=True)

# Off-white weathered plaster upper walls
plaster = np.random.RandomState(43).normal(228, 5, (64, 64, 1)).repeat(3, 2)
PLASTER_T = p.texture('hb_plaster', Image.fromarray(np.clip(plaster, 0, 255).astype(np.uint8)), plain=True)

# Painted vertical tongue-and-groove harbor wainscoting (slate-blue-grey wood)
wain = np.full((128, 128, 3), (78, 104, 120), dtype=float)
w_rng = np.random.RandomState(44)
for x in range(0, 128, 16):
    wain[:, x:x + 16] += w_rng.uniform(-7, 7)
    wain[:, x:x + 1] -= 28
wain += w_rng.normal(0, 3, (128, 128, 1))
WAIN_T = p.texture('hb_wain', Image.fromarray(np.clip(wain, 0, 255).astype(np.uint8)), plain=True)

# Warm aged oak for counter, desks, shelves, crates
oak = np.full((128, 128, 3), (154, 114, 72), dtype=float)
o_rng = np.random.RandomState(45)
for y in range(0, 128, 16):
    oak[y:y + 16, :] += o_rng.uniform(-10, 10)
    oak[y:y + 1, :] -= 30
oak += o_rng.normal(0, 4, (128, 128, 1))
OAK_T = p.texture('hb_oak', Image.fromarray(np.clip(oak, 0, 255).astype(np.uint8)), plain=True)

# Corrugated steel shutter texture for the raised roll-up harbor door
shutter = np.full((128, 128, 3), (154, 162, 164), dtype=float)
for y in range(0, 128, 8):
    shutter[y:y + 3, :] += 26
    shutter[y + 3:y + 6, :] -= 30
    shutter[y + 6:y + 8, :] -= 8
shutter += np.random.RandomState(46).normal(0, 5, (128, 128, 1))
# Subtle weathered lower band
shutter[106:, :] *= 0.80
SHUTTER_T = p.texture('hb_shutter', Image.fromarray(np.clip(shutter, 0, 255).astype(np.uint8)), plain=True)

# Ribbed harbor rubber doormat
mat = Image.new('RGB', (64, 64), (58, 62, 66))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 38, 42))
MAT_T = p.texture('hb_mat', mat, plain=True)

# Exposed red-brown interior brick accent (matches exterior warehouse character)
ibrick = Image.new('RGB', (128, 128), (156, 150, 138))
dib = ImageDraw.Draw(ibrick)
brng = np.random.RandomState(47)
for row in range(8):
    y0 = row * 16
    off = 16 if row % 2 else 0
    for col in range(-1, 5):
        x0 = col * 32 + off
        c = (int(128 + brng.randint(-14, 14)), int(112 + brng.randint(-12, 12)), int(94 + brng.randint(-10, 10)))
        dib.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
ibr_arr = np.asarray(ibrick, float) + brng.normal(0, 5, (128, 128, 1))
BRICK_T = p.texture('hb_brick', Image.fromarray(np.clip(ibr_arr, 0, 255).astype(np.uint8)), plain=True)

# Tide & Bait Chalkboard
board = Image.new('RGB', (512, 256), CHALK)
dbd = ImageDraw.Draw(board)
dbd.rectangle((8, 8, 503, 247), outline=OAK_MID, width=6)
dbd.rectangle((16, 16, 495, 239), outline=(72, 104, 102), width=2)
dbd.text((256, 38), 'BAYSIDE TIDE & BAIT', font=font(28, 'georgiab'), fill=CHALK_YEL, anchor='mm')
dbd.line((40, 58, 472, 58), fill=CHALK_YEL, width=2)
rows = [
    ('High Tide', '6:14 am  /  6:48 pm'),
    ('Fresh Squid (box)', '$3.00'),
    ('Frozen Sardines', '$2.25'),
    ('Live Sand Worms', '$4.50'),
    ('Crushed Ice (bag)', '$1.75'),
    ('Bottom Paint (qt)', '$14.50'),
]
for i, (k, v) in enumerate(rows):
    y = 82 + i * 24
    dbd.text((44, y), k, font=font(18, 'arialbd'), fill=CHALK_TXT, anchor='lm')
    dbd.text((468, y), v, font=font(18, 'arialbd'), fill=CHALK_YEL, anchor='rm')
dbd.text((256, 224), 'VHF Ch. 16  -  Bayside Harbor Forecast', font=font(14, 'arial'), fill=(184, 212, 206), anchor='mm')
BOARD_T = p.texture('hb_board', board)

# August 1992 Harbor Calendar
cal = Image.new('RGB', (256, 256), (242, 238, 226))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=NAVY)
dc.text((128, 30), 'BAYSIDE PIER', font=font(23, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'AUGUST 1992', font=font(18, 'arialbd'), fill=CHALK_YEL, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BUOY_ORG if i == 0 else NAVY, anchor='mm')
dc.line((10, 105, 246, 105), fill=(176, 172, 160), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 22:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=BUOY_ORG, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('hb_cal', cal)

# Signs (one subtle dock-record joke in the office!)
sign('hb_ext_sign', (512, 128), NAVY, [
    (0.36, 'BAYSIDE TACKLE', .40, CREAM),
    (0.73, '& CHANDLERY', .26, CHALK_YEL),
], border=CREAM, face='georgiab')
sign('hb_gear_sign', (512, 128), NAVY, [(0.5, 'MARINE PAINT & HARDWARE', .38, CREAM)], border=CHALK_YEL, face='georgiab')
sign('hb_bait_sign', (256, 128), SEA_GREEN, [
    (0.36, 'BAIT & ICE', .30, CREAM),
    (0.72, 'FRESH DAILY', .20, CHALK_YEL),
], border=CREAM, face='arialbd')
sign('hb_off_sign', (256, 128), OAK_DARK, [(0.5, 'OFFICE & RIGGING', .24, CREAM)], border=CHALK_YEL, face='georgiab')
sign('hb_tip', (256, 128), CREAM, [
    (0.34, 'Fresh squid $3 / box', .19, NAVY),
    (0.68, 'Secret lure: ask Lou', .19, BUOY_ORG),
], border=NAVY, face='arialbd')
sign('hb_joke', (512, 256), (236, 228, 206), [
    (0.18, 'DOCK RECORD  -  1991', .13, NAVY),
    (0.42, 'OLD LEATHER BOOT', .15, BUOY_ORG),
    (0.63, '14 LB  -  SIZE 11 (LEFT)', .11, INK),
    (0.84, 'Caught by H. Miller', .10, OAK_DARK),
], border=OAK_DARK, face='georgiab')
sign('hb_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, NAVY),
    (0.42, 'Daily  6 am - 7 pm', .11, INK),
    (0.58, 'Bait Dock Ready', .10, SEA_GREEN),
    (0.74, 'Ice - Rope - Tackle', .10, INK),
    (0.88, 'VHF Ch. 16', .09, BUOY_ORG),
], border=NAVY, face='arialbd')

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=(), brick_full=False):
    if brick_full:
        bands = ((F, H, BRICK_T, 1.4, (226, 220, 210)),)
    else:
        bands = (
            (F, F + 1.08, WAIN_T, 1.2, (228, 232, 236)),
            (F + 1.08, H, PLASTER_T, 1.2, (240, 238, 228)),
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
    # Trim rails (dado, skirting, cornice)
    trims = ((F, F + 0.11, NAVY_DARK, 0.02), (H - 0.09, H, OAK_DARK, 0.025))
    if not brick_full:
        trims = ((F + 1.06, F + 1.12, OAK_DARK, 0.028),) + trims
    for z0, z1, col, thick in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PLASTER_T, col)


def solid_wall(axis, at, a0, a1, out, holes=(), thick=0.09):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floors (with concrete bay threshold flush out to outer brick plane!)
flat(SX0, SY0, SX1, SY1, F, True, SHOP_FLOOR_T, 1.3)
flat(SX1, BAY_Y0, BAY_OUT_X + 0.02, BAY_Y1, F, True, SHOP_FLOOR_T, 1.3)
flat(OX0, OY0, SX0, OY1, F, True, OFF_FLOOR_T, 1.1)
# Thin continuous floor collision slabs covering both wings + threshold
m.solid((OX0 - 0.12, OY0 - 0.22, F - 0.12), (SX0 + 0.02, OY1 + 0.12, F))
m.solid((SX0 - 0.02, SY0 - 0.12, F - 0.12), (BAY_OUT_X + 0.05, SY1 + 0.12, F))

# Ceilings (both wings)
flat(SX0, SY0, SX1, SY1, H, False, 'gun_ceiling1128', 1.4, light=1.15, colour=(234, 232, 224))
flat(OX0, OY0, SX0, OY1, H, False, 'gun_ceiling1128', 1.4, light=1.12, colour=(234, 232, 224))

# Exposed dark timber ceiling rafters across the main chandlery and office!
for rx in (3.0, 5.2, 7.4, 9.2):
    m.box((rx - 0.10, SY0, H - 0.20), (rx + 0.10, SY1, H), OAK_T, OAK_DARK)
for rx in (-1.6, 0.3):
    m.box((rx - 0.09, OY0, H - 0.18), (rx + 0.09, OY1, H), OAK_T, OAK_DARK)

# Main shop walls
east_holes = [(BAY_Y0, BAY_Y1, F, BAY_OPEN_TOP)]
wall(0, SX1, SY0, SY1, -1, east_holes, brick_full=True)
wall(1, SY1, SX0, SX1, -1)
wall(1, SY0, SX0, SX1, 1)
solid_wall(0, SX1, SY0, SY1, 1, east_holes)
solid_wall(1, SY1, SX0, SX1, 1)
solid_wall(1, SY0, SX0, SX1, -1)

# Partition wall between Shop (x=SX0) and Office (x=OX1)
part_holes = [
    (DOOR_INT_Y0, DOOR_INT_Y1, F, DOOR_INT_TOP),
    (IWIN_Y0, IWIN_Y1, IWIN_SILL, IWIN_HEAD),
]
# Shop side of partition spans whole SY0..SY1 (solid wall above OY1 where it closes NW dead area)
wall(0, SX0, SY0, SY1, 1, part_holes)
# Office side of partition spans OY0..OY1
wall(0, OX1, OY0, OY1, -1, part_holes)
solid_wall(0, OX1, OY0, SY1, 1, part_holes, thick=PART_X1 - PART_X0)

# Office perimeter walls (Window 3 on south wall!)
south_off_holes = [(W3_X0, W3_X1, W3_SILL, W3_HEAD)]
wall(1, OY0, OX0, OX1, 1, south_off_holes, brick_full=True)
wall(0, OX0, OY0, OY1, 1)
wall(1, OY1, OX0, OX1, -1)
solid_wall(1, OY0, OX0, OX1, -1, south_off_holes)
solid_wall(0, OX0, OY0, OY1, -1)
solid_wall(1, OY1, OX0, OX1, 1)
# Ceiling/solid cap behind NW unused corner outside our office wall
m.solid((SX0 - 0.12, OY1, F), (SX0, SY1, H))

# Clean timber reveals inside the partition doorway & interior window
m.box((PART_X0, DOOR_INT_Y0 - 0.03, F), (PART_X1, DOOR_INT_Y0, DOOR_INT_TOP + 0.03), OAK_T, OAK_DARK)
m.box((PART_X0, DOOR_INT_Y1, F), (PART_X1, DOOR_INT_Y1 + 0.03, DOOR_INT_TOP + 0.03), OAK_T, OAK_DARK)
m.box((PART_X0, DOOR_INT_Y0 - 0.03, DOOR_INT_TOP), (PART_X1, DOOR_INT_Y1 + 0.03, DOOR_INT_TOP + 0.03), OAK_T, OAK_DARK)

# Interior window sill & casing (between shop and office)
m.box((PART_X0 - 0.04, IWIN_Y0 - 0.04, IWIN_SILL - 0.04), (PART_X1 + 0.04, IWIN_Y1 + 0.04, IWIN_SILL + 0.01), OAK_T, OAK_DARK)
m.box((PART_X0, IWIN_Y0 - 0.03, IWIN_HEAD - 0.03), (PART_X1, IWIN_Y1 + 0.03, IWIN_HEAD + 0.02), OAK_T, OAK_DARK)
m.box((PART_X0, IWIN_Y0 - 0.03, IWIN_SILL), (PART_X1, IWIN_Y0 + 0.02, IWIN_HEAD), OAK_T, OAK_DARK)
m.box((PART_X0, IWIN_Y1 - 0.02, IWIN_SILL), (PART_X1, IWIN_Y1 + 0.03, IWIN_HEAD), OAK_T, OAK_DARK)
# Vertical center mullion
m.box((PART_XC - 0.02, (IWIN_Y0 + IWIN_Y1) / 2 - 0.02, IWIN_SILL), (PART_XC + 0.02, (IWIN_Y0 + IWIN_Y1) / 2 + 0.02, IWIN_HEAD), OAK_T, OAK_DARK)
m.make()

# ---------------------------------------------------------------------------------------------------- windows, shutter, doors
sets.glass(p)
frames = sets.Set(p, 'windows and shutter', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 2)

# Exterior raised corrugated steel roll-up shutter in east bay (alleydoor8 opening)
# Hangs neatly from BAY_OPEN_TOP (-2.05) to BAY_HEAD (-0.337), leaving 3.27 m clear height!
frames.mesh.box((SX1 + 0.08, BAY_Y0, BAY_OPEN_TOP), (SX1 + 0.16, BAY_Y1, BAY_HEAD), SHUTTER_T, (226, 232, 234), solid=True)
# Bottom steel angle bar + handle grip on the shutter (dropped 0.005 m to avoid z-fighting with shutter base!)
frames.mesh.box((SX1 + 0.06, BAY_Y0, BAY_OPEN_TOP - 0.008), (SX1 + 0.19, BAY_Y1, BAY_OPEN_TOP + 0.065), STEEL, IRON)
# Slim steel guide tracks on both brick jambs from floor to lintel
for ty in (BAY_Y0, BAY_Y1 - 0.045):
    frames.mesh.box((SX1 + 0.04, ty, F), (SX1 + 0.17, ty + 0.045, BAY_HEAD), STEEL, IRON)
# Steel rolled drum housing tucked right behind the lintel inside the bay
frames.mesh.rod((SX1 - 0.10, BAY_Y0 + 0.05, BAY_OPEN_TOP + 0.30), (SX1 - 0.10, BAY_Y1 - 0.05, BAY_OPEN_TOP + 0.30),
                0.19, SHUTTER_T, (176, 182, 184), sides=10)
# Steel diamond-plate threshold strip flush across the bay doorway
frames.mesh.box((SX1 - 0.04, BAY_Y0, F), (BAY_OUT_X + 0.02, BAY_Y1, F + 0.014), STEEL, (98, 104, 108))

# Real exterior south industrial square window W3 (iron frame + thin mullions + oak windowsill + clear glass)
frames.mesh.box((W3_X0, W3_GLASS_Y - 0.035, W3_SILL), (W3_X1, W3_GLASS_Y + 0.035, W3_SILL + 0.04), STEEL, IRON)
frames.mesh.box((W3_X0, W3_GLASS_Y - 0.035, W3_HEAD - 0.04), (W3_X1, W3_GLASS_Y + 0.035, W3_HEAD), STEEL, IRON)
frames.mesh.box((W3_X0, W3_GLASS_Y - 0.035, W3_SILL), (W3_X0 + 0.04, W3_GLASS_Y + 0.035, W3_HEAD), STEEL, IRON)
frames.mesh.box((W3_X1 - 0.04, W3_GLASS_Y - 0.035, W3_SILL), (W3_X1, W3_GLASS_Y + 0.035, W3_HEAD), STEEL, IRON)
# Slim industrial cross mullions matching cm_sfn_warehousewall
frames.mesh.box((W3_XC - 0.015, W3_GLASS_Y - 0.02, W3_SILL), (W3_XC + 0.015, W3_GLASS_Y + 0.02, W3_HEAD), STEEL, IRON)
frames.mesh.box((W3_X0, W3_GLASS_Y - 0.02, (W3_SILL + W3_HEAD) / 2 - 0.015),
                (W3_X1, W3_GLASS_Y + 0.02, (W3_SILL + W3_HEAD) / 2 + 0.015), STEEL, IRON)
# Interior oak windowsill
frames.mesh.box((W3_X0 - 0.04, OY0, W3_SILL - 0.04), (W3_X1 + 0.04, OY0 + 0.07, W3_SILL + 0.005), OAK_T, OAK_MID)

# Clear glass panes (darker marine tint on exterior W3 so it looks real from outside, not milky white!)
glass.mesh.face([(W3_X0, W3_GLASS_Y, W3_SILL), (W3_X1, W3_GLASS_Y, W3_SILL),
                  (W3_X1, W3_GLASS_Y, W3_HEAD), (W3_X0, W3_GLASS_Y, W3_HEAD)],
                 (0, 1, 0), 'a51_glass', (92, 114, 126), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((W3_X0, W3_GLASS_Y - 0.02, W3_SILL), (W3_X1, W3_GLASS_Y + 0.02, W3_HEAD))

glass.mesh.face([(PART_XC, IWIN_Y0, IWIN_SILL), (PART_XC, IWIN_Y1, IWIN_SILL),
                  (PART_XC, IWIN_Y1, IWIN_HEAD), (PART_XC, IWIN_Y0, IWIN_HEAD)],
                 (1, 0, 0), 'a51_glass', (148, 168, 178), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
glass.mesh.solid((PART_XC - 0.02, IWIN_Y0, IWIN_SILL), (PART_XC + 0.02, IWIN_Y1, IWIN_HEAD))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging interior door between Shop and Office (0.95 x 2.10 m, hinge at (PART_XC, DOOR_INT_Y0, F), facing 90 -> leaf along +y)
office_door = p.door('office', (PART_XC, DOOR_INT_Y0, F), 90)

# Exterior painted harbor sign mounted above the east roll-up bay on the brick wall (x = +10.08)
_sw, _sh, _sd = 3.20, 0.78, 0.04
_sz0 = BAY_HEAD + 0.16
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
    dff.material('hb_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PLASTER_T, (*NAVY_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (BAY_OUT_X, BAY_YC, 0.0))

# ---------------------------------------------------------------------------------------------------- cut hrborbuild_sfn01
parts = []
vis_holes = [
    ((SX1 - 0.05, BAY_Y0, -5.36), (BAY_OUT_X + 0.06, BAY_Y1, BAY_HEAD + 0.01)),
    ((W3_X0, W3_OUT_Y - 0.08, W3_SILL), (W3_X1, OY0 + 0.05, W3_HEAD)),
]
col_holes = [
    ((SX1 - 0.10, BAY_Y0, -5.42), (BAY_OUT_X + 0.25, BAY_Y1, BAY_HEAD + 0.02)),
    ((W3_X0, W3_OUT_Y - 0.20, W3_SILL), (W3_X1, OY0 + 0.10, W3_HEAD)),
]
ROOM_SHOP = ((SX0 - 0.02, SY0 - 0.02, -5.34), (SX1 + 0.02, SY1 + 0.02, H + 0.05))
ROOM_OFF = ((OX0 - 0.02, OY0 - 0.02, -5.34), (OX1 + 0.02, OY1 + 0.02, H + 0.05))

for q in B.parts:
    q = cut.part(q, *ROOM_SHOP, **p.in_building(B))
    q = cut.part(q, *ROOM_OFF, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Brick reveals matching hrborbuild_sfn01's own wall texture (newall10_seamless)
BRICK_UV = 0.25
parts.append(cut.frame((SX1, BAY_Y0, -5.35), (BAY_OUT_X, BAY_Y1, BAY_HEAD), 0, 'newall10_seamless', uv=BRICK_UV))
parts.append(cut.frame((W3_X0, W3_OUT_Y, W3_SILL), (W3_X1, OY0, W3_HEAD), 1, 'newall10_seamless', uv=BRICK_UV))

solid = cut.collision(B.collision, *ROOM_SHOP, **p.in_building(B))
solid = cut.collision(solid, *ROOM_OFF, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- prop helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def rope_coil(mesh, cx, cy, z, outer=0.22, height=0.14, colour=(188, 158, 112)):
    """A stacked coil of dockside hemp rope."""
    for i in range(3):
        mesh.rod((cx, cy, z + i * height / 3), (cx, cy, z + (i + 1) * height / 3 - 0.004),
                 outer - i * 0.015, OAK_T, tuple(max(0, c - i * 8) for c in colour), sides=10)
    mesh.rod((cx, cy, z + height - 0.01), (cx, cy, z + height + 0.004), outer * 0.42, PLASTER_T, (58, 48, 38), sides=8)


def barrel(mesh, cx, cy, z, r=0.28, h=0.84, wood=(126, 88, 56)):
    """A coopered wooden harbor barrel with iron hoops."""
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.5), r * 0.90, OAK_T, wood, sides=10, end_radius=r)
    mesh.rod((cx, cy, z + h * 0.5), (cx, cy, z + h), r, OAK_T, wood, sides=10, end_radius=r * 0.90)
    for hz, hr in ((0.14, r * 0.94), (h - 0.14, r * 0.94), (h * 0.5, r * 1.01)):
        mesh.rod((cx, cy, z + hz), (cx, cy, z + hz + 0.035), hr, STEEL, IRON, sides=10)


def crab_trap(mesh, x, y, z, w=0.72, d=0.52, h=0.40):
    """A weathered wooden slat crab/lobster trap with orange buoy tag."""
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    for lx in (x0, x1 - 0.04):
        for ly in (y0, y1 - 0.04):
            mesh.box((lx, ly, z), (lx + 0.04, ly + 0.04, z + h), OAK_T, (132, 108, 78))
    for sz in (0.04, 0.16, 0.28, h - 0.04):
        mesh.box((x0, y0, z + sz), (x1, y0 + 0.025, z + sz + 0.035), OAK_T, (148, 122, 88))
        mesh.box((x0, y1 - 0.025, z + sz), (x1, y1, z + sz + 0.035), OAK_T, (148, 122, 88))
    for sx in (x0 + 0.08, x0 + 0.24, x0 + 0.40, x0 + 0.56):
        mesh.box((sx, y0, z + h - 0.02), (sx + 0.06, y1, z + h), OAK_T, (160, 134, 98))
    mesh.box((x0 + 0.04, y0 + 0.04, z + 0.04), (x1 - 0.04, y1 - 0.04, z + 0.28), PLASTER_T, (52, 58, 56))
    # Small float tied to top corner
    mesh.rod((x1 - 0.12, y1 - 0.10, z + h), (x1 - 0.12, y1 - 0.10, z + h + 0.12), 0.06, PLASTER_T, BUOY_ORG, sides=8)


def bait_bucket(mesh, cx, cy, z, r=0.135, h=0.28):
    """A real tapered galvanized bait bucket filled with crushed ice and a raised steel rim & wire bail."""
    top_r = r * 1.18
    mesh.vessel((cx, cy, z), h, r, top_r, h - 0.05, (166, 174, 178), (218, 230, 238))
    mesh.rod((cx, cy, z + h - 0.015), (cx, cy, z + h + 0.008), top_r + 0.008, STEEL, (124, 130, 136), sides=10, caps=False, inside=True)
    # Wire bail handle tilted neatly across one side
    mesh.rod((cx - top_r, cy, z + h - 0.02), (cx - top_r, cy + 0.09, z + h + 0.09), 0.006, STEEL, IRON, sides=5)
    mesh.rod((cx + top_r, cy, z + h - 0.02), (cx + top_r, cy + 0.09, z + h + 0.09), 0.006, STEEL, IRON, sides=5)
    mesh.rod((cx - top_r, cy + 0.09, z + h + 0.09), (cx + top_r, cy + 0.09, z + h + 0.09), 0.009, OAK_T, OAK_DARK, sides=6)


def buoy_float(mesh, cx, cy, z, colour=BUOY_ORG):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.16), 0.068, PLASTER_T, colour, sides=8, end_radius=0.052)
    mesh.rod((cx, cy, z + 0.06), (cx, cy, z + 0.10), 0.072, PLASTER_T, CREAM, sides=8)


# ---------------------------------------------------------------------------------------------------- main harbor service counter
# Runs N-S at x = 4.65, y = 0.90..4.30 (3.4 m wide), leaving a generous 1.65 m clear passage to the north wall shelves!
# Set facing = 0 puts local -y toward +x (east, customer front), local +y toward -x (west, clerk), local +x toward +y (north).
CTR_X, CTR_Y = 4.65, 2.60
cs = sets.Set(p, 'harbor counter', (CTR_X, CTR_Y, F), 0, 20)
cm = cs.mesh
cm.box((-1.70, -0.37, 0.0), (1.70, 0.35, 0.88), WAIN_T, (108, 136, 152))
cm.box((-1.70, -0.38, 0.0), (1.70, -0.36, 0.11), PLASTER_T, NAVY_DARK)
for u in (-1.32, -0.66, 0.0, 0.66, 1.32):
    cm.box((u - 0.27, -0.385, 0.16), (u + 0.27, -0.365, 0.79), OAK_T, (168, 128, 86))
cm.box((-1.74, -0.41, 0.88), (1.74, 0.39, 0.93), OAK_T, (186, 146, 102))

# Glass-top wooden lure & float display tray on south half (local x = -1.62..-0.02)
CASE_X0, CASE_X1 = -1.62, -0.02
cm.box((CASE_X0, -0.36, 0.93), (CASE_X0 + 0.035, 0.32, 1.24), OAK_T, OAK_DARK)
cm.box((CASE_X1 - 0.035, -0.36, 0.93), (CASE_X1, 0.32, 1.24), OAK_T, OAK_DARK)
cm.box((CASE_X0, -0.36, 1.21), (CASE_X1, 0.24, 1.245), OAK_T, OAK_MID)
cm.box((CASE_X0 + 0.04, -0.32, 0.945), (CASE_X1 - 0.04, 0.26, 0.96), PLASTER_T, (52, 74, 88))
# Neat rows of colorful fishing floats, brass spoons & lure boxes inside case
for i, lx in enumerate((-1.40, -1.12, -0.84, -0.56, -0.28)):
    buoy_float(cm, lx, -0.10, 0.96, colour=(BUOY_ORG, BUOY_YEL, (226, 62, 62), (62, 152, 128), BUOY_ORG)[i])
    cm.box((lx - 0.08, 0.06, 0.96), (lx + 0.08, 0.20, 1.03), PLASTER_T, (206, 200, 184))

# Checkout side (north half): tip sign clear of till, brass bell, paper bait bags
cm.rod((0.16, -0.18, 0.93), (0.16, -0.18, 0.985), 0.05, STEEL, (218, 178, 82), sides=10)
cm.rod((0.16, -0.18, 0.985), (0.16, -0.18, 1.00), 0.014, STEEL, (232, 196, 98), sides=8)
for i in range(3):
    cm.box((0.92 + i * 0.02, -0.22, 0.93 + i * 0.024), (1.14 + i * 0.02, 0.06, 0.952 + i * 0.024), PLASTER_T, (212, 188, 150))
# Tip sign placed cleanly beside the brass bell (not overlapping the till!)
cm.box((-0.44, -0.31, 1.245), (-0.08, -0.285, 1.415), PLASTER_T, NAVY,
       faces={'y': dict(texture='hb_tip', colour=(255, 255, 255), fit=True)})

cs.mesh.solid((-1.72, -0.40, 0), (1.72, 0.38, 0.93))
cs.mesh.solid((CASE_X0, -0.36, 0.93), (CASE_X1, 0.24, 1.245))
cs.occupies((-1.72, -0.40, 0), (1.72, 0.38, 1.26))
cs.mesh.make()

# Vertical front glass of lure display case
cglass = sets.Set(p, 'lure glass', (CTR_X, CTR_Y, F), 0, 21)
cglass.mesh.face([(CASE_X0 + 0.035, -0.36, 0.93), (CASE_X1 - 0.035, -0.36, 0.93),
                  (CASE_X1 - 0.035, -0.36, 1.21), (CASE_X0 + 0.035, -0.36, 1.21)],
                 (0, -1, 0), 'a51_glass', (148, 168, 178), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
cglass.mesh.make(glass=True)

# Vintage till (2369 keys at +y in model space -> facing 90 turns +y to -x west, facing the clerk!)
prop(2369, CTR_X - 0.04, CTR_Y + 0.54, 90, z=F + 0.93, collide=False)
# Coffee brewer on north end of counter + 3 ceramic mugs
prop(2500, CTR_X + 0.02, CTR_Y + 1.38, 0, z=F + 0.93, collide=False)
for k in range(3):
    sets.cup(p, (CTR_X + 0.24, CTR_Y + 1.04 + k * 0.09, F + 0.93), 0, (CREAM, (108, 146, 164), BUOY_ORG)[k], mug=True, seed=30 + k)

# ---------------------------------------------------------------------------------------------------- shop shelves & bait fridge
# West wall behind counter (facing east)
sets.shelves(p, (SX0, 2.75, F), 0, units=3, levels=4, height=2.10, goods=('paint', 'tools', 'cleaning'),
             frame=OAK_T, colour=(176, 142, 102), seed=41)
# North wall (facing south) — pushed slightly east & clear of counter front!
sets.shelves(p, (4.35, SY1, F), 270, units=2, levels=4, height=2.00, goods=('paper', 'cleaning', 'tools'),
             frame=OAK_T, colour=(172, 138, 98), seed=42)
# Bait & Ice fridge on north wall (tucked neatly flush against wall!) + blue/white insulated ice coolers
prop(2147, 7.65, SY1 - 0.36, 270)
cool = sets.Set(p, 'ice coolers', (6.45, SY1, F), 270, 43)
cool.mesh.box((-0.38, -0.58, 0.0), (0.38, -0.10, 0.46), PLASTER_T, (48, 102, 152))
cool.mesh.box((-0.40, -0.60, 0.46), (0.40, -0.08, 0.54), PLASTER_T, CREAM)
cool.mesh.box((-0.30, -0.52, 0.54), (0.30, -0.16, 0.88), PLASTER_T, (186, 62, 48))
cool.mesh.box((-0.32, -0.54, 0.88), (0.32, -0.14, 0.94), PLASTER_T, CREAM)
cool.mesh.solid((-0.40, -0.60, 0), (0.40, -0.08, 0.94))
cool.occupies((-0.40, -0.60, 0), (0.40, -0.08, 0.96))
cool.mesh.make()

# ---------------------------------------------------------------------------------------------------- central tackle & fishing rod island
ISL_X, ISL_Y = 6.95, -1.05
isl = sets.Set(p, 'tackle island', (ISL_X, ISL_Y, F), 270, 50)
tm = isl.mesh
tm.box((-1.05, -0.46, 0.80), (1.05, 0.46, 0.86), OAK_T, (182, 144, 102))
for lx in (-0.98, 0.92):
    for ly in (-0.39, 0.33):
        tm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.80), OAK_T, OAK_DARK)
tm.box((-0.96, -0.38, 0.22), (0.96, 0.38, 0.25), OAK_T, (158, 122, 84))

# Wooden fishing-rod rack at west end of island holding 5 colorful fiberglass rods with brass reels!
tm.box((-0.96, -0.36, 0.86), (-0.78, 0.36, 0.94), OAK_T, OAK_DARK)
tm.box((-0.92, -0.36, 0.94), (-0.82, -0.30, 1.56), OAK_T, OAK_DARK)
tm.box((-0.92, 0.30, 0.94), (-0.82, 0.36, 1.56), OAK_T, OAK_DARK)
tm.box((-0.92, -0.36, 1.50), (-0.82, 0.36, 1.56), OAK_T, OAK_DARK)
rod_cols = [(186, 62, 46), (224, 182, 62), (56, 122, 118), (62, 92, 152), (174, 134, 82)]
for i, ry in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
    tm.rod((-0.87, ry, 0.94), (-0.84, ry, 2.38 - (i % 2) * 0.12), 0.015, PLASTER_T, rod_cols[i], sides=6, end_radius=0.005)
    tm.rod((-0.87, ry, 1.08), (-0.81, ry, 1.08), 0.032, STEEL, (198, 168, 78), sides=8)  # brass spinning reel

# Tackle boxes, coiled rope, colorful floats & brass lantern on tabletop
tm.box((-0.54, -0.26, 0.86), (-0.10, 0.02, 1.06), PLASTER_T, (176, 54, 44))
tm.box((-0.55, -0.27, 1.02), (-0.09, 0.03, 1.07), PLASTER_T, CREAM)
tm.box((-0.38, -0.16, 1.07), (-0.26, -0.08, 1.11), STEEL, IRON)
rope_coil(tm, 0.28, -0.08, 0.86, outer=0.22, height=0.14)
buoy_float(tm, 0.68, -0.18, 0.86, colour=BUOY_ORG)
buoy_float(tm, 0.82, -0.08, 0.86, colour=BUOY_YEL)
buoy_float(tm, 0.72, 0.16, 0.86, colour=SEA_GREEN)
# Small brass ship lantern
tm.rod((0.18, 0.26, 0.86), (0.18, 0.26, 0.92), 0.07, STEEL, (198, 162, 68), sides=8)
tm.rod((0.18, 0.26, 0.92), (0.18, 0.26, 1.08), 0.055, PLASTER_T, (244, 224, 146), sides=8)
tm.rod((0.18, 0.26, 1.08), (0.18, 0.26, 1.13), 0.075, STEEL, (198, 162, 68), sides=8)
# Lower shelf galvanized bait buckets & wooden box
bait_bucket(tm, -0.52, 0.0, 0.25)
bait_bucket(tm, -0.12, 0.05, 0.25)
tm.box((0.28, -0.24, 0.25), (0.82, 0.22, 0.56), OAK_T, (148, 118, 82))

tm.solid((-1.05, -0.46, 0), (1.05, 0.46, 0.88))
tm.solid((0.28, -0.24, 0.25), (0.82, 0.22, 0.56))            # lower shelf crate (fills interior!)
tm.solid((-0.60, -0.20, 0.25), (0.05, 0.20, 0.56))            # lower shelf buckets
tm.solid((-0.96, -0.36, 0.86), (-0.78, 0.36, 1.58))           # fishing rod rack
tm.solid((-0.56, -0.28, 0.86), (-0.08, 0.04, 1.12))           # tackle box
tm.solid((0.08, -0.28, 0.86), (0.88, 0.32, 1.14))             # rope, lantern & floats
isl.occupies((-1.05, -0.46, 0), (1.05, 0.46, 2.38))
tm.make()

# ---------------------------------------------------------------------------------------------------- south wall traps, barrels & chart table
# Customer chart & coffee table (east of partition, facing north-south)
TBL_X, TBL_Y = 4.05, -2.25
tbl = sets.Set(p, 'chart table', (TBL_X, TBL_Y, F), 270, 55)
ct = tbl.mesh
ct.box((-0.52, -0.40, 0.70), (0.52, 0.40, 0.745), OAK_T, (186, 148, 106))
ct.box((-0.44, -0.32, 0.64), (0.44, 0.32, 0.70), OAK_T, OAK_DARK)
for lx in (-0.42, 0.36):
    for ly in (-0.30, 0.24):
        ct.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.64), OAK_T, OAK_DARK)
# Folded nautical chart & coffee saucers on table
ct.box((-0.34, -0.18, 0.745), (0.14, 0.16, 0.753), PLASTER_T, (218, 224, 210))
ct.box((-0.26, -0.10, 0.753), (0.04, 0.08, 0.758), PLASTER_T, (142, 178, 192))
ct.solid((-0.52, -0.40, 0), (0.52, 0.40, 0.745))
tbl.occupies((-0.52, -0.40, 0), (0.52, 0.40, 0.85))
ct.make()
sets.cup(p, (TBL_X + 0.28, TBL_Y + 0.20, F + 0.745), 0, CREAM, mug=True, seed=56)
sets.cup(p, (TBL_X + 0.24, TBL_Y - 0.22, F + 0.745), 180, (108, 146, 164), mug=True, seed=57)
# Two wooden cafe chairs (1720 front is -y): facing each other across the table along y!
prop(1720, TBL_X, TBL_Y + 0.72, 270)   # Wait: check 1720 front! At 0° front is -y (SOUTH). So chair at +0.72 faces SOUTH -> 0°!
# OH GOOD CATCH! Let's double check! We'll fix right here:
# 1720 front is -y. At facing=0 it looks -y (SOUTH). At facing=180 it looks +y (NORTH).
# Wait: VillageDillimore wrote prop(1720, cx, cy+0.72, 270) because Set.game applies turn(facing + 90)?
# Let's check exact Set.game math: for cy+0.72 looking SOUTH (-y): facing=270 => turn(270+90=0) => local -y stays -y (SOUTH)!
# Yes!! VillageDillimore is RIGHT: Set's facing=270 looks SOUTH (-y), facing=90 looks NORTH (+y)!
prop(1720, TBL_X, TBL_Y - 0.72, 90)

# Harbor crab traps, barrels & coiled rope along south wall & bay flanks (keeping 6 m bay entry totally clear!)
harbor = sets.Set(p, 'traps and barrels', (0, 0, 0), 270, 58)
hm = harbor.mesh
crab_trap(hm, 7.65, SY0 + 0.42, F)
crab_trap(hm, 7.65, SY0 + 0.42, F + 0.40)
crab_trap(hm, 6.72, SY0 + 0.42, F)
barrel(hm, 8.95, SY0 + 0.55, F)
barrel(hm, 8.95, SY0 + 1.25, F, h=0.78)
rope_coil(hm, 8.95, SY0 + 1.98, F, outer=0.28, height=0.20)
bait_bucket(hm, 8.92, SY0 + 2.52, F)
hm.solid((7.28, SY0 + 0.14, F), (8.02, SY0 + 0.70, F + 0.92))
hm.solid((6.35, SY0 + 0.14, F), (7.09, SY0 + 0.70, F + 0.52))
# Tight per-barrel / coil / bucket solid boxes (no hollow interior gap!)
hm.solid((8.68, SY0 + 0.28, F), (9.22, SY0 + 0.82, F + 0.85))
hm.solid((8.68, SY0 + 0.98, F), (9.22, SY0 + 1.52, F + 0.79))
hm.solid((8.68, SY0 + 1.72, F), (9.22, SY0 + 2.24, F + 0.22))
hm.solid((8.76, SY0 + 2.36, F), (9.08, SY0 + 2.68, F + 0.32))
# Decorative weathered wooden oar mounted horizontally on the south plaster wall!
hm.rod((3.85, SY0 + 0.06, F + 2.02), (5.55, SY0 + 0.06, F + 2.02), 0.025, OAK_T, OAK_MID, sides=8)
hm.box((5.48, SY0 + 0.03, F + 1.94), (6.16, SY0 + 0.08, F + 2.10), OAK_T, (176, 134, 88))
hm.box((5.72, SY0 + 0.025, F + 1.93), (5.84, SY0 + 0.085, F + 2.11), PLASTER_T, BUOY_ORG)
hm.box((5.92, SY0 + 0.025, F + 1.93), (6.00, SY0 + 0.085, F + 2.11), PLASTER_T, CREAM)
# Coiled spare dock line hanging on a timber peg on south wall
hm.box((6.55, SY0, F + 1.78), (6.65, SY0 + 0.14, F + 1.88), OAK_T, OAK_DARK)
hm.rod((6.60, SY0 + 0.05, F + 1.62), (6.60, SY0 + 0.13, F + 1.62), 0.22, OAK_T, (188, 158, 112), sides=10)
hm.rod((6.60, SY0 + 0.04, F + 1.62), (6.60, SY0 + 0.14, F + 1.62), 0.13, PLASTER_T, (240, 238, 228), sides=8)
# Life ring buoy mounted on east brick wall just north of the open bay
hm.rod((SX1 - 0.02, 5.48, F + 1.85), (SX1 - 0.11, 5.48, F + 1.85), 0.34, PLASTER_T, BUOY_ORG, sides=12)
hm.rod((SX1 - 0.01, 5.48, F + 1.85), (SX1 - 0.12, 5.48, F + 1.85), 0.20, BRICK_T, (186, 178, 166), sides=10)
hm.box((SX1 - 0.12, 5.38, F + 2.08), (SX1 - 0.02, 5.58, F + 2.20), PLASTER_T, CREAM)
hm.box((SX1 - 0.12, 5.38, F + 1.50), (SX1 - 0.02, 5.58, F + 1.62), PLASTER_T, CREAM)
# Stacked wooden fish crate in north-east corner flank (clear of open bay!)
hm.box((8.85, 5.28, F), (9.55, 5.82, F + 0.36), OAK_T, (152, 122, 84))
hm.solid((8.85, 5.28, F), (9.55, 5.82, F + 0.36))
hm.make()
prop(1355, 9.20, 5.55, 270, z=F + 0.36)

# ---------------------------------------------------------------------------------------------------- Skipper's Office & Rigging Room
# 1. Harbor Master's Desk pulled slightly off north wall (x = -1.15, y = -0.35), facing SOUTH (270) toward window & door
desk = sets.Set(p, 'office desk', (-1.15, -0.35, F), 270, 60)
dm = desk.mesh
dm.box((-0.72, -0.34, 0.71), (0.72, 0.34, 0.75), OAK_T, (176, 136, 92))
dm.box((-0.70, -0.32, 0.0), (-0.34, 0.30, 0.71), OAK_T, OAK_DARK)
dm.box((0.34, -0.32, 0.0), (0.70, 0.30, 0.71), OAK_T, OAK_DARK)
dm.box((-0.34, -0.30, 0.22), (0.34, -0.24, 0.71), OAK_T, OAK_DARK)
# Open harbor logbook & folded chart
dm.box((-0.56, -0.14, 0.75), (-0.18, 0.16, 0.775), PLASTER_T, (240, 236, 224))
dm.box((-0.58, -0.16, 0.75), (-0.16, 0.18, 0.758), PLASTER_T, NAVY)
# Brass banker's desk lamp on the west corner of the desk
dm.rod((0.46, -0.12, 0.75), (0.46, -0.12, 0.78), 0.085, STEEL, (194, 158, 72), sides=10)
dm.rod((0.46, -0.12, 0.78), (0.46, -0.12, 1.04), 0.014, STEEL, (194, 158, 72), sides=6)
dm.box((0.34, -0.19, 1.02), (0.58, -0.05, 1.11), PLASTER_T, (42, 118, 78))
# Hollow knee-well collision: left pedestal, right pedestal, and tabletop!
dm.solid((-0.72, -0.34, 0.71), (0.72, 0.34, 0.75))
dm.solid((-0.70, -0.32, 0.0), (-0.34, 0.30, 0.71))
dm.solid((0.34, -0.32, 0.0), (0.70, 0.30, 0.71))
desk.occupies((-0.72, -0.34, 0), (0.72, 0.34, 1.12))
dm.make()
sets.telephone(p, (-0.75, -0.26, F + 0.75), 270, NAVY, seed=61)
sets.cup(p, (-1.22, -0.22, F + 0.75), 270, BUOY_ORG, mug=True, seed=62)
# Office chair (1806 front is +y! facing=90 => turn(180) => +y looks SOUTH toward desk & Window 3!)
prop(1806, -1.15, 0.38, 90)

# Wall shelf on north office wall behind the desk with binders & tide tins
oshelf = sets.Set(p, 'office wall shelf', (-1.15, OY1, F), 270, 63)
osm = oshelf.mesh
osm.box((-0.75, -0.28, 1.62), (0.75, -0.02, 1.66), OAK_T, OAK_MID)
for bx in (-0.56, 0.56):
    osm.box((bx - 0.03, -0.24, 1.48), (bx + 0.03, -0.02, 1.62), STEEL, IRON)
for i, (cx, col) in enumerate(((-0.56, NAVY), (-0.45, BUOY_ORG), (-0.34, SEA_GREEN), (-0.23, OAK_DARK), (-0.12, NAVY))):
    osm.box((cx - 0.04, -0.24, 1.66), (cx + 0.04, -0.04, 1.94 + (i % 2) * 0.03), PLASTER_T, col)
osm.rod((0.36, -0.15, 1.66), (0.36, -0.15, 1.84), 0.075, STEEL, (194, 158, 72), sides=10)
osm.box((0.52, -0.24, 1.66), (0.68, -0.06, 1.82), PLASTER_T, (176, 54, 44))
osm.make()

# 2. Rigging & Net-Mending Workbench right under Window 3 (sill is at z=-3.80 = F+1.52 m, bench is 0.86 m high!)
bench = sets.Set(p, 'rigging bench', (W3_XC, OY0, F), 90, 64)
bm = bench.mesh
bm.box((-0.92, -0.62, 0.81), (0.92, -0.02, 0.86), OAK_T, (172, 132, 88))
for lx in (-0.86, 0.80):
    for ly in (-0.56, -0.08):
        bm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.81), OAK_T, OAK_DARK)
bm.box((-0.82, -0.52, 0.20), (0.82, -0.12, 0.24), OAK_T, (148, 114, 76))
# Props on rigging bench: rope coil, marine paint can, tackle box, vintage AM/FM marine weather radio!
rope_coil(bm, -0.54, -0.30, 0.86, outer=0.18, height=0.11)
bm.rod((-0.14, -0.26, 0.86), (-0.14, -0.26, 1.04), 0.075, STEEL, (56, 108, 146), sides=10)
bm.rod((-0.14, -0.26, 1.04), (-0.14, -0.26, 1.055), 0.078, STEEL, (206, 210, 214), sides=10)
# Vintage 1992 Harbor Weather Radio (box with dark speaker grille, cream dial & whip antenna)
bm.box((0.28, -0.44, 0.86), (0.64, -0.24, 1.08), OAK_T, (72, 54, 42))
bm.box((0.31, -0.45, 0.90), (0.48, -0.435, 1.04), PLASTER_T, (38, 40, 42))
bm.box((0.50, -0.45, 0.97), (0.61, -0.435, 1.04), PLASTER_T, (226, 218, 184))
bm.rod((0.58, -0.28, 1.08), (0.68, -0.28, 1.46), 0.006, STEEL, (210, 214, 218), sides=5)
# Lower shelf wooden supply crate + wooden workshop stool beside rigging bench
bm.box((-0.68, -0.48, 0.24), (-0.14, -0.16, 0.56), OAK_T, (152, 120, 82))
bm.solid((-0.92, -0.62, 0), (0.92, 0, 0.86))
bm.solid((-0.70, -0.50, 0.24), (-0.12, -0.14, 0.56))
bench.occupies((-0.92, -0.62, 0), (0.92, 0, 1.15))
bm.make()
prop(1805, W3_XC + 0.82, OY0 + 0.88, 90)

# Metal filing cabinet in NE corner of office + spare visitor chair in SE corner facing desk/window
prop(2000, 1.15, OY1 - 0.35, 270)
prop(1720, 0.95, OY0 + 0.65, 180)

# ---------------------------------------------------------------------------------------------------- music (harbor weather radio)
# Note: HarborBayside is not in the BRIEF.md table yet. Proposed entry:
#   HarborBayside | Bayside | radio | WCTR | 7-19   (different from GannetBayside's K-Rose!)
music.add(p, 'radio', (W3_XC + 0.46, OY0 + 0.45, F + 0.97), 'WCTR', hours=(7, 19), volume=0.35, reach=12,
          doors=[(BAY_OUT_X, BAY_YC, F)])

# ---------------------------------------------------------------------------------------------------- signs, nautical chart, calendar, mats
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(SX0 + 0.005, 2.75, F + 2.75, 0, BOARD_T, 1.80, 0.90, 'tide_board')
hang(4.35, SY1 - 0.005, F + 2.55, 270, 'hb_gear_sign', 1.65, 0.41, 'gear_sign')
hang(7.65, SY1 - 0.005, F + 2.35, 270, 'hb_bait_sign', 0.96, 0.48, 'bait_sign')
hang(SX0 + 0.005, -0.08, F + 2.40, 0, 'hb_off_sign', 0.84, 0.42, 'off_sign')
hang(SX1 - 0.005, -2.55, F + 1.85, 180, 'hb_hours', 0.56, 0.56, 'hours')
hang(SX0 + 0.005, -2.20, F + 2.65, 0, CAL_T, 0.58, 0.58, 'calendar')
hang(OX0 + 0.005, -1.65, F + 1.82, 0, 'hb_joke', 0.72, 0.36, 'dock_record', tilt=-1.5)

# Framed Bayside Lighthouse photograph (real in-game view!) on the south shop wall above the oar
sets.picture(p, (5.20, SY0, F), 90,
             image=pictures.photo((-2415, 2265, 8.5), (-2381, 2216, 16.0), (512, 384), fov=55),
             width=1.08, height=0.80, z=2.72, mount=0.035, frame=OAK_DARK)

# Framed San Andreas coastal chart (Bayside & San Fierro Bay) in shop and office
sets.picture(p, (5.85, SY1, F), 270, image=pictures.state_map((-2900, 1500), (-1500, 2700), (512, 384)),
             width=1.05, height=0.78, z=1.90, mount=0.035, frame=OAK_DARK)
sets.picture(p, (OX0, -3.10, F), 0, image=pictures.state_map((-2900, 1500), (-1500, 2700), (512, 384)),
             width=0.92, height=0.68, z=1.82, mount=0.03, frame=OAK_DARK)

# Rubber harbor doormats (inside bay threshold & office door)
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
mats.mesh.face([(8.75, BAY_YC - 0.95, F + 0.005), (9.62, BAY_YC - 0.95, F + 0.005),
                (9.62, BAY_YC + 0.95, F + 0.005), (8.75, BAY_YC + 0.95, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.face([(PART_X1 + 0.04, DOOR_INT_Y0 + 0.05, F + 0.005), (PART_X1 + 0.74, DOOR_INT_Y0 + 0.05, F + 0.005),
                (PART_X1 + 0.74, DOOR_INT_Y1 - 0.05, F + 0.005), (PART_X1 + 0.04, DOOR_INT_Y1 - 0.05, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# Industrial enamel pendant lamps (aligned cleanly over action zones!)
sets.ceiling_lamps(p, (5.95, 2.25, F), 270, H - F, rows=2, columns=2, spacing=(3.7, 3.1), style='shade', colour=(255, 240, 208))
sets.ceiling_lamps(p, (5.50, -2.20, F), 270, H - F, rows=1, columns=2, spacing=(2.9, 2.2), style='shade', colour=(255, 236, 198))
sets.ceiling_lamps(p, (-0.50, -1.60, F), 270, H - F, rows=1, columns=2, spacing=(2.3, 2.2), style='shade', colour=(255, 238, 202))

# ---------------------------------------------------------------------------------------------------- people (3 Bayside locals)
CLERK = (3.55, 2.85)
PAY = (5.60, 2.95)
NODES = [
    (11.4, BAY_YC), (8.8, BAY_YC), (7.2, 2.05), (5.6, 2.05), (5.60, 2.95),
    (6.2, 4.45), (5.4, -0.30), (3.4, -0.10), (1.0, -0.10), (0.3, -1.85),
]
LINKS = '1-2,2-3,3-4,4-5,4-6,3-7,7-8,8-9,9-10'
EXITS = [(11.4, -6.2), (11.4, 9.2)]
SPOTS = [(5, 180), (6, 90), (7, 270), (10, 270)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(OX0, OY0, F - 0.3), *local(SX1, SY1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.HarborBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.HarborBayside]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=161, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(5.8, 1.2), *local(*CLERK, F + 1.0), turn(0), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(180))

# 2 static locals fitting the place (plus clerk = 3 locals total)
CROWD = [
    (158, (TBL_X, TBL_Y + 0.72 - 0.50), 180, 'PED, SEAT_idle'),
    (198, (ISL_X, ISL_Y + 0.85), 180, 'COP_AMBIENT, Copbrowse_loop'),
]
p.ini += '\n[Crowd.HarborBayside]\nRadius=45\nCenter=%s\n' % node(5.8, 1.2) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(12.2, BAY_YC, F + 0.4)
p.opening((SX1, BAY_Y0, F), (BAY_OUT_X, BAY_Y1, BAY_HEAD), axis=0)
p.opening((W3_X0, W3_OUT_Y, W3_SILL), (W3_X1, OY0, W3_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'bay entrance': (8.7, BAY_YC),
    'counter checkout': PAY,
    'lure case': (5.45, 1.95),
    'behind counter': CLERK,
    'west shelves': (3.0, 3.05),
    'north shelves': (4.35, 4.95),
    'bait fridge': (7.65, 4.70),
    'tackle island': (ISL_X, ISL_Y + 0.95),
    'chart table': (TBL_X + 1.05, TBL_Y),
    'crab traps': (7.30, SY0 + 1.35),
    'office door shop': (2.60, -0.08),
    'office door inside': (0.95, -0.08),
    'office desk': (-1.15, -0.95),
    'rigging bench': (W3_XC, OY0 + 1.25),
    'filing cabinet': (0.75, 0.45),
}.items()}

EYES = [local(*q) for q in (
    (9.0, BAY_YC, F + 1.65), (7.5, 2.2, F + 1.65), (6.0, 3.6, F + 1.65), (5.8, -0.1, F + 1.65),
    (7.8, -2.5, F + 1.65), (3.4, 3.0, F + 1.65), (3.4, 0.2, F + 1.65), (4.8, -2.0, F + 1.65),
    (0.8, -0.1, F + 1.65), (-0.4, -1.8, F + 1.65), (-1.6, -2.6, F + 1.65), (-1.1, -0.8, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((22.5, 2.1, F + 2.4), (9.9, 2.1, F + 2.2), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((3.5, 0.8, F + 19.5), (3.5, 0.82, F), (1280, 800), 54, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((9.10, 2.35, F + 1.72), (3.60, 2.10, F + 1.30), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((8.20, 4.45, F + 1.78), (4.50, -2.25, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    office = look((1.25, -0.25, F + 1.65), (-1.85, -2.45, F + 1.25), (1280, 800), 82)
    office.save(os.path.join(folder, 'office.png'))
    south_ext = look((-1.7, -14.0, F + 2.2), (-1.7, -4.3, F + 2.0), (1280, 800), 58)
    south_ext.save(os.path.join(folder, 'south_ext.png'))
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
