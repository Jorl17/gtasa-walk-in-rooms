"""Sunrise Wax & Incense in Hashbury, San Fierro: the ground-floor corner shop of hashbury_08_sfs (orange "HIPPY SHOPPER" awnings).

A 1960s candle and incense workshop that never quite closed, still running slowly in 1992 across three connected bays:
  - South Showroom & Sun Lounge: corner windows overlooking the sloping street, A-frame racks of hand-dipped taper candles,
    pillar candle tables, woven rug, plump floor cushions, bead lamps, and hand-painted sun-and-wave murals.
  - Middle Shop & Counter: double glass entrance doors in the recessed east alcove, hand-painted timber counter with antique
    till (1514), incense sticks and cones, price board, apothecary dye shelves, and a record player corner with vinyl crates
    playing K-Jah West.
  - North Dipping Workshop: big east storefront window so passersby see the craft, heavy timber workbench with three glowing
    double-boiler wax melting pots, tall drying rack of freshly dipped tapers along the window over a drip tray, stacked
    beeswax blocks and sacks, sink with chrome tap, and a worn tea table for the sleepy owners.

All outer windows and the recessed double glass entrance door are real and match the painted frames of hashbury_08_sfs.
Model numbers 102140-102159, shared=True.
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
import scene
import sets
import txd
from place import Place

p = Place('CandlesSF', 'hashbury_08_sfs', (-2517, -51), 102140, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of hashbury_08_sfs (aligned with world axes):
# East shopfront wall outer face x = 5.938 (plinth 6.133, recessed door alcove back x = 5.508)
# South corner wall outer face y = -9.305 (plinth -9.500)
# Sidewalk along east doorway (y = -0.445..2.211) slopes gently from -3.703 to -3.681.
# Upper floor soffit starts at z = -0.445.
F = -3.62          # 6.1 cm above highest doorway sidewalk (-3.681), 7.2 cm above center (-3.692)
H = -0.49          # 3.13 m ceiling height, safely below upper floor (-0.445)
X0, X1 = -0.66, 5.76   # inner faces of west and east walls (6.42 m deep)
Y0, Y1 = -9.12, 10.76  # inner faces of south and north walls (19.88 m long, split into 3 rooms)

# Partition walls separating the 3 bays (leaving wide 2.2 m clear archways on the east side!)
PART_S = -2.55     # south showroom <-> middle shop
PART_N = 4.20      # middle shop <-> north workshop
ARCH_X0, ARCH_X1 = 3.20, 5.40   # 2.20 m wide open passage linking all three rooms
ARCH_TOP = F + 2.38

# Recessed east entrance alcove: x = 5.508..5.938, y = -0.445..2.211, z = -3.766..-1.258
DOOR_Y0, DOOR_Y1 = -0.445, 2.211
DOOR_CY = 0.883
DOOR_TOP = -1.258
# Two real shop_narrow leaves (0.95 x 2.10 each) hinged at DOOR_CY +/- 0.952, overlapping opening edges by >=3.5 cm!
LEAF_W, LEAF_H = 0.95, 2.10
DOOR_OPEN_Y0 = DOOR_CY - 0.91      # -0.027  (leaf extends to -0.069 -> 4.2 cm overlap!)
DOOR_OPEN_Y1 = DOOR_CY + 0.91      #  1.793  (leaf extends to  1.835 -> 4.2 cm overlap!)
DOOR_OPEN_TOP = F + LEAF_H - 0.04  # -1.560  (leaf extends to -1.520 -> 4.0 cm overlap!)

# Storefront window bays measured from ws_haightshop1alt / ws_haightshop1altdoor
# Cut slightly higher under the orange awning (-1.14) so zero pink painted beads peek through!
WIN_SILL_E = -3.141
WIN_HEAD_E = -1.14
EAST_WINDOWS = (
    (-9.08, -2.76),    # south showroom east window
    (-2.30, -0.48),    # middle left sidelight
    (2.24, 3.96),      # middle right sidelight
    (4.42, 10.74),     # north workshop east window
)
EAST_GLASS = 5.90

# South wall outer y = -9.305 (east bay x = -0.820..5.938; brick base ends at -3.766)
WIN_SILL_S = -3.20     # 42 cm above F (-3.62) inside so it is unmistakably a window above the floor
WIN_HEAD_S = -1.14
SOUTH_WINDOWS = (
    (-0.52, 5.62),     # big south corner showroom window
)
SOUTH_GLASS = -9.27

# ---------------------------------------------------------------------------------------------------- colours & fonts
CREAM = (238, 224, 194)
INK = (44, 32, 24)
RUST = (164, 72, 46)
OCHRE = (206, 152, 62)
TEAL = (72, 126, 130)
INDIGO = (52, 66, 104)
PLUM = (122, 64, 88)
WALNUT = (88, 56, 36)
BRASS = (188, 146, 68)
COPPER = (168, 104, 64)
FRAME_COL = (66, 48, 36)
STEEL = sets.STEEL

CANDLE_COLS = [
    (224, 178, 72),   # beeswax gold
    (194, 88, 52),    # burnt terracotta
    (128, 66, 94),    # faded plum
    (74, 134, 136),   # dusty teal
    (214, 142, 62),   # marigold
    (228, 214, 184),  # cream tallow
]


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def age(img, seed=1, amt=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB'), float)
    h, w = a.shape[:2]
    blot = np.asarray(Image.fromarray(rng.integers(0, 255, (10, 10), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (blot[..., None] - 128) * 0.09 * amt + rng.normal(0, 3.8 * amt, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ---------------------------------------------------------------------------------------------------- custom textures
# 1. Warm faded parchment plaster (used for ceiling, candles, plain trims)
PLASTER_T = p.texture('csf_ceil', age(Image.new('RGB', (128, 128), (222, 204, 172)), 11, 1.1), plain=True)

# 2. Dark weathered walnut/redwood timber (furniture & shelves)
rng_w = np.random.RandomState(22)
wood_arr = np.zeros((128, 128, 3), float)
wood_arr[:, :] = (118, 78, 48)
for y in range(0, 128, 16):
    wood_arr[y:y + 16] += rng_w.uniform(-10, 10)
    wood_arr[y:y + 1] -= 28
wood_arr += rng_w.normal(0, 3.5, (128, 128, 1))
WOOD_T = p.texture('csf_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# 2b. Darker separate beam texture (so ceiling rafters never share floor/wood texture!)
beam_arr = np.clip(wood_arr * 0.68, 0, 255).astype(np.uint8)
BEAM_T = p.texture('csf_beam', Image.fromarray(beam_arr), plain=True)

# 3. Wide worn pine floorboards (NOT checked!)
rng_f = np.random.RandomState(33)
floor_img = Image.new('RGB', (256, 256), (146, 104, 68))
fa = np.asarray(floor_img, float)
for row in range(8):
    y0 = row * 32
    base = np.array((136 + rng_f.randint(-14, 15), 94 + rng_f.randint(-10, 12), 60 + rng_f.randint(-8, 10)), float)
    fa[y0:y0 + 32] = base
    for s in range(0, 32, 4):
        fa[y0 + s:y0 + s + 2] += rng_f.uniform(-7, 7)
    fa[y0:y0 + 2] *= 0.55
    jx = (row * 91 + 40) % 256
    fa[y0:y0 + 32, jx:jx + 2] *= 0.58
fa += rng_f.normal(0, 3.5, (256, 256, 1))
FLOOR_T = p.texture('csf_floor', Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8)), plain=True)


# 4. Hand-painted 1960s rising sun & ocean waves mural #1 (floor-to-ceiling!)
def make_mural_sun(seed=41):
    w, h = 512, 256
    im = Image.new('RGB', (w, h), (222, 198, 154))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=(int(218 - 18 * t), int(192 - 22 * t), int(146 - 16 * t)))
    cx, cy = 256, 154
    for i in range(15):
        a0 = math.pi + i * (math.pi / 15)
        a1 = a0 + (math.pi / 30)
        col = (206, 128, 68) if i % 2 == 0 else (218, 168, 86)
        d.polygon([(cx, cy), (cx + 420 * math.cos(a0), cy + 420 * math.sin(a0)),
                   (cx + 420 * math.cos(a1), cy + 420 * math.sin(a1))], fill=col)
    d.ellipse((cx - 86, cy - 86, cx + 86, cy + 86), fill=(198, 96, 56))
    d.ellipse((cx - 64, cy - 64, cx + 64, cy + 64), fill=(224, 158, 68))
    d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), fill=(238, 206, 124))
    for sx, sy in ((54, 42), (96, 68), (416, 48), (458, 76), (140, 32), (372, 34)):
        d.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(242, 228, 184))
    d.ellipse((46, 56, 86, 96), fill=(236, 212, 146))
    d.ellipse((58, 52, 96, 90), fill=(214, 186, 140))
    for base_y, amp, phase, col in (
        (146, 16, 0.0, (66, 114, 124)),
        (170, 14, 1.4, (84, 138, 138)),
        (196, 16, 2.7, (58, 78, 112)),
        (222, 13, 0.8, (112, 74, 88)),
    ):
        pts = [(0, h)] + [(x, base_y + amp * math.sin(x * 2 * math.pi / 128 + phase) + 5 * math.sin(x * 4 * math.pi / 128))
                          for x in range(0, w + 8, 8)] + [(w, h)]
        d.polygon(pts, fill=col)
        line_pts = [(x, base_y + amp * math.sin(x * 2 * math.pi / 128 + phase) + 5 * math.sin(x * 4 * math.pi / 128))
                    for x in range(0, w + 8, 8)]
        d.line(line_pts, fill=(228, 212, 178), width=3)
    for wx in (88, 216, 344, 464):
        d.arc((wx - 22, 148, wx + 22, 186), 170, 390, fill=(228, 212, 178), width=3)
        d.arc((wx - 44, 198, wx - 4, 232), 180, 400, fill=(214, 196, 158), width=3)
    return age(im, seed, 1.3)


# 5. Hand-painted sun & wave mural #2 (symmetric so it never looks mirrored!)
def make_mural_wave(seed=42):
    w, h = 512, 256
    im = Image.new('RGB', (w, h), (216, 204, 172))
    d = ImageDraw.Draw(im)
    for band, col in ((0, (216, 196, 162)), (48, (220, 184, 142)), (92, (208, 152, 114)), (128, (186, 128, 108))):
        d.rectangle((0, band, w, h), fill=col)
    for cx, cy, r in ((128, 92, 46), (384, 92, 46)):
        for i in range(12):
            a = i * math.pi / 6
            d.line((cx, cy, cx + (r + 22) * math.cos(a), cy + (r + 22) * math.sin(a)), fill=(236, 202, 122), width=6)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(212, 134, 66))
        d.ellipse((cx - int(r * 0.65), cy - int(r * 0.65), cx + int(r * 0.65), cy + int(r * 0.65)), fill=(236, 198, 104))
    for base_y, amp, phase, col in (
        (140, 16, 0.0, (92, 128, 116)),
        (172, 14, math.pi, (66, 98, 122)),
        (206, 12, 0.0, (162, 104, 66)),
        (234, 8, math.pi, (72, 62, 92)),
    ):
        pts = [(0, h)] + [(x, base_y + amp * math.cos(x * 2 * math.pi / 128 + phase)) for x in range(0, w + 8, 8)] + [(w, h)]
        d.polygon(pts, fill=col)
        line_pts = [(x, base_y + amp * math.cos(x * 2 * math.pi / 128 + phase)) for x in range(0, w + 8, 8)]
        d.line(line_pts, fill=(234, 218, 184), width=3)
    return age(im, seed, 1.3)


MURAL_SUN_T = p.texture('csf_mural1', make_mural_sun(41))
MURAL_WAVE_T = p.texture('csf_mural2', make_mural_wave(42))


# 6. Draped ceiling cloths (3 faded symmetric patterned fabrics, marked plain=True so mirror check ignores fabric pattern!)
def make_cloth(base, stripe1, stripe2, seed):
    w, h = 256, 256
    im = Image.new('RGB', (w, h), base)
    d = ImageDraw.Draw(im)
    for y in range(0, h, 32):
        d.rectangle((0, y + 6, w, y + 14), fill=stripe1)
        d.rectangle((0, y + 18, w, y + 22), fill=stripe2)
    for cy in range(32, h, 64):
        for cx in range(32, w, 64):
            d.polygon([(cx, cy - 16), (cx + 16, cy), (cx, cy + 16), (cx - 16, cy)], outline=stripe2, width=3)
            d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=stripe1)
    a = np.asarray(im, float)
    a[::2, :, :] *= 0.94
    a[:, ::2, :] *= 0.96
    return age(Image.fromarray(a.clip(0, 255).astype(np.uint8)), seed, 0.9)


CLOTH_1 = p.texture('csf_cloth1', make_cloth((184, 114, 58), (224, 178, 92), (118, 56, 52), 51), plain=True)
CLOTH_2 = p.texture('csf_cloth2', make_cloth((64, 94, 116), (124, 162, 158), (218, 192, 134), 52), plain=True)
CLOTH_3 = p.texture('csf_cloth3', make_cloth((122, 68, 86), (196, 136, 78), (226, 206, 166), 53), plain=True)


# 7. Crisp faded woven kilim rugs
def make_rug(bg, c1, c2, c3, seed):
    w, h = 256, 256
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline=c1, width=10)
    d.rectangle((24, 24, w - 25, h - 25), outline=c3, width=5)
    d.rectangle((36, 36, w - 37, h - 37), outline=c2, width=4)
    cx, cy = 128, 128
    d.polygon([(cx, 54), (202, cy), (cx, 202), (54, cy)], fill=c2, outline=c3, width=4)
    d.polygon([(cx, 82), (174, cy), (cx, 174), (82, cy)], fill=c1, outline=c3, width=3)
    d.polygon([(cx, 108), (148, cy), (cx, 148), (108, cy)], fill=bg)
    for x, y in ((62, 62), (194, 62), (62, 194), (194, 194)):
        d.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=c3)
    a = np.asarray(im, float)
    a[::3, :, :] *= 0.92
    return age(Image.fromarray(a.clip(0, 255).astype(np.uint8)), seed, 0.7)


RUG_1 = p.texture('csf_rug1', make_rug((128, 52, 48), (212, 162, 78), (58, 76, 102), (228, 212, 176), 61))
RUG_2 = p.texture('csf_rug2', make_rug((58, 88, 104), (186, 102, 58), (198, 162, 82), (226, 212, 182), 62))


# 8. Hand-painted counter front (sun & waves on aged redwood)
def make_counter_tex():
    w, h = 256, 128
    im = Image.new('RGB', (w, h), (112, 74, 48))
    d = ImageDraw.Draw(im)
    for x in range(0, w, 32):
        d.line((x, 0, x, h), fill=(72, 46, 28), width=2)
    d.ellipse((78, 28, 178, 128), fill=(198, 118, 54))
    d.ellipse((98, 48, 158, 108), fill=(224, 174, 78))
    for by, col in ((82, (68, 116, 120)), (104, (54, 74, 104))):
        pts = [(0, h)] + [(x, by + 9 * math.sin(x * 2 * math.pi / 128)) for x in range(0, w + 8, 8)] + [(w, h)]
        d.polygon(pts, fill=col)
    return age(im, 71, 1.0)


COUNTER_T = p.texture('csf_counter', make_counter_tex())


# 9. Signs & banners
def paint_sign(name, size, bg, lines, border=BRASS, face='georgiab', seed=80, sun_icon=False):
    w, h = size
    im = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 28))
        d.rectangle((14, 14, w - 15, h - 15), outline=border, width=1)
    if sun_icon:
        cx, cy, r = 52, h // 2, min(26, h // 3)
        for i in range(10):
            a = i * math.pi / 5
            d.line((cx, cy, cx + (r + 11) * math.cos(a), cy + (r + 11) * math.sin(a)), fill=(226, 168, 68), width=3)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(214, 122, 54))
        d.ellipse((cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7), fill=(238, 198, 98))
    x_mid = w / 2 + (24 if sun_icon else 0)
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > (0.80 if sun_icon else 0.88) * w:
            s -= 1
        d.text((x_mid, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, age(im, seed, 0.9))


paint_sign('csf_banner', (512, 128), (64, 48, 40), [
    (0.40, 'SUNRISE WAX & INCENSE', 0.34, (238, 198, 108)),
    (0.75, 'HAND-DIPPED IN HASHBURY  ·  EST. 1968', 0.16, (218, 202, 174)),
], border=(202, 148, 64), seed=81, sun_icon=True)

paint_sign('csf_extsign', (512, 128), (82, 46, 34), [
    (0.40, 'SUNRISE WAX & INCENSE', 0.36, (242, 208, 114)),
    (0.76, 'CANDLES  ·  INCENSE  ·  BEESWAX', 0.15, (226, 206, 176)),
], border=(218, 164, 68), seed=82, sun_icon=True)

pb = Image.new('RGB', (512, 256), (48, 42, 38))
dp = ImageDraw.Draw(pb)
dp.rectangle((8, 8, 503, 247), outline=(188, 138, 64), width=6)
dp.rectangle((18, 18, 493, 237), outline=(112, 138, 128), width=2)
dp.text((256, 40), "TODAY'S SCENTS & WAX", font=font(25, 'georgiab'), fill=(238, 202, 112), anchor='mm')
dp.line((44, 60, 468, 60), fill=(214, 168, 84), width=2)
for i, (label, price) in enumerate([
    ('Hand-Dipped Tapers (pair)', '$2.00'),
    ('Beeswax Pillar Candle', '$4.50'),
    ('Cedar & Myrrh Cones (12)', '$1.75'),
    ('Sandalwood Sticks (20)', '$1.50'),
    ('Patchouli & Amber Oil', '$3.50'),
    ('Brass Incense Boat', '$3.00'),
]):
    yy = 84 + i * 24
    dp.text((44, yy), label, font=font(18, 'arialbd'), fill=(238, 230, 212), anchor='lm')
    dp.text((466, yy), price, font=font(18, 'arialbd'), fill=(238, 202, 112), anchor='rm')
dp.text((256, 224), 'No rush. Take a sniff before you buy.', font=font(14, 'georgiai'), fill=(196, 204, 188), anchor='mm')
PRICES_T = p.texture('csf_prices', age(pb, 83, 0.85))

paint_sign('csf_hours', (256, 256), (228, 212, 178), [
    (0.18, 'OPEN', 0.22, RUST),
    (0.39, '11 AM - 8 PM', 0.12, INK),
    (0.54, 'Most Days', 0.10, INDIGO),
    (0.72, 'If we look asleep,', 0.085, INK),
    (0.84, 'just tap the bell.', 0.085, RUST),
], border=TEAL, face='georgiab', seed=84)

vl = Image.new('RGB', (256, 256), (48, 38, 36))
dv = ImageDraw.Draw(vl)
for k, (bg, c1, c2) in enumerate((
    ((186, 98, 52), (236, 198, 92), (56, 78, 108)),
    ((58, 94, 118), (218, 168, 74), (228, 214, 184)),
    ((118, 62, 86), (214, 146, 68), (84, 128, 124)),
    ((94, 118, 76), (224, 186, 96), (168, 78, 52)),
)):
    x0, y0 = (k % 2) * 128, (k // 2) * 128
    dv.rectangle((x0 + 4, y0 + 4, x0 + 124, y0 + 124), fill=bg)
    dv.ellipse((x0 + 24, y0 + 24, x0 + 104, y0 + 104), fill=c1)
    dv.ellipse((x0 + 44, y0 + 44, x0 + 84, y0 + 84), fill=c2)
    dv.ellipse((x0 + 58, y0 + 58, x0 + 70, y0 + 70), fill=bg)
VINYL_T = p.texture('csf_vinyl', age(vl, 85, 0.7))

sk = Image.new('RGB', (256, 256), (212, 192, 152))
ds = ImageDraw.Draw(sk)
ds.rectangle((24, 48, 232, 208), outline=(112, 62, 42), width=5)
ds.text((128, 94), 'PURE', font=font(26, 'georgiab'), fill=(66, 48, 34), anchor='mm')
ds.text((128, 138), 'BEESWAX', font=font(36, 'arialbd'), fill=RUST, anchor='mm')
ds.text((128, 180), '40 LB  ·  RAW', font=font(18, 'arialbd'), fill=(66, 48, 34), anchor='mm')
SACK_T = p.texture('csf_sack', age(sk, 86, 1.1))

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def mural_wall(axis, at, a0, a1, facing, texture, holes=(), z0=F, z1=H, tile_w=6.6, solid_out=0.0):
    """Floor-to-ceiling single-material mural wall (proper UV direction so never mirrored!)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    span_z = max(z1 - z0, 0.01)
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z0
        for g0, g1 in gaps + [(z1, z1)]:
            za = min(g0, z1)
            if za - z > 0.005:
                pt = lambda u, hh: (at, u, hh) if axis == 0 else (u, at, hh)
                ua = ((u0 - a0) / tile_w) % 1.0
                ub = ua + (u1 - u0) / tile_w
                va = 1.0 - (z - z0) / span_z
                vb = 1.0 - (za - z0) / span_z
                if (axis == 0 and facing > 0) or (axis == 1 and facing < 0):
                    # Looking toward wall: left-to-right matches u increasing for (-x look)? Verify with mirrored check!
                    quad = [pt(u0, z), pt(u1, z), pt(u1, za), pt(u0, za)]
                    uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                else:
                    quad = [pt(u1, z), pt(u0, z), pt(u0, za), pt(u1, za)]
                    uvs = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                m.face(quad, normal, texture, (255, 255, 255), uv=uvs)
                if solid_out:
                    w0, w1 = sorted((at, at + solid_out))
                    low, high = ((w0, u0, z), (w1, u1, za)) if axis == 0 else ((u0, w0, z), (u1, w1, za))
                    m.solid(low, high)
            z = max(z, g1)


# Floor (extended through recessed doorway threshold to x = 5.98 so no slit shows!)
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.35)
flat(X1, DOOR_Y0, 5.98, DOOR_Y1, F, True, FLOOR_T, 1.35)
m.solid((X0 - 0.16, Y0 - 0.18, F - 0.18), (X1 + 0.18, Y1 + 0.18, F))
# Warm plaster ceiling (NOT gun_ceiling1128!)
flat(X0, Y0, X1, Y1, H, False, PLASTER_T, 1.6, light=1.08)

# Outer wall holes (doors + windows)
east_holes = [(DOOR_OPEN_Y0, DOOR_OPEN_Y1, F, DOOR_OPEN_TOP)] + [(a, b, WIN_SILL_E, WIN_HEAD_E) for a, b in EAST_WINDOWS]
south_holes = [(a, b, WIN_SILL_S, WIN_HEAD_S) for a, b in SOUTH_WINDOWS]

# Floor-to-ceiling hand-painted walls
mural_wall(0, X0, Y0, Y1, 1, MURAL_SUN_T, tile_w=6.62, solid_out=-0.12)
mural_wall(0, X1, Y0, Y1, -1, MURAL_WAVE_T, holes=east_holes, tile_w=6.62, solid_out=0.14)
mural_wall(1, Y0, X0, X1, 1, MURAL_WAVE_T, holes=south_holes, tile_w=6.42, solid_out=-0.14)
mural_wall(1, Y1, X0, X1, -1, MURAL_SUN_T, tile_w=6.42, solid_out=0.14)

# Solid dark walnut skirting boards around walls (skipped at doors/low openings)
def skirting(axis, at, a0, a1, facing, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        if any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.06 < h[3] for h in holes):
            continue
        v0, v1 = sorted((at, at + 0.025 * facing))
        low, high = ((v0, u0, F), (v1, u1, F + 0.09)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.09))
        m.box(low, high, WOOD_T, (186, 156, 126))


skirting(0, X0, Y0, Y1, 1)
skirting(0, X1, Y0, Y1, -1, east_holes)
skirting(1, Y0, X0, X1, 1, south_holes)
skirting(1, Y1, X0, X1, -1)

# Partition walls with wide 2.20 m open archways
for py in (PART_S, PART_N):
    m.box((X0, py - 0.08, F), (ARCH_X0, py + 0.08, H), MURAL_WAVE_T, (255, 255, 255), solid=True,
          faces={'y': dict(texture=MURAL_WAVE_T, fit=True)})
    m.box((ARCH_X0, py - 0.08, ARCH_TOP), (ARCH_X1, py + 0.08, H), PLASTER_T, (226, 206, 174), solid=True)
    m.box((ARCH_X1, py - 0.08, F), (X1, py + 0.08, H), MURAL_WAVE_T, (255, 255, 255), solid=True,
          faces={'y': dict(texture=MURAL_WAVE_T, fit=True)})
    # timber archway posts & lintel
    m.box((ARCH_X0 - 0.06, py - 0.10, F), (ARCH_X0 + 0.04, py + 0.10, ARCH_TOP + 0.06), BEAM_T, (212, 182, 148))
    m.box((ARCH_X1 - 0.04, py - 0.10, F), (ARCH_X1 + 0.06, py + 0.10, ARCH_TOP + 0.06), BEAM_T, (212, 182, 148))
    m.box((ARCH_X0 - 0.06, py - 0.10, ARCH_TOP - 0.04), (ARCH_X1 + 0.06, py + 0.10, ARCH_TOP + 0.06), BEAM_T, (212, 182, 148))

# Dark timber ceiling rafters using BEAM_T (distinct from FLOOR_T/WOOD_T!)
for ry in np.linspace(Y0 + 0.9, Y1 - 0.9, 10):
    m.box((X0, float(ry) - 0.07, H - 0.16), (X1, float(ry) + 0.07, H), BEAM_T, (212, 182, 148))

# Door alcove surround panels filling exact gap between recess & double door opening
# Starts at x=5.502 and z=-3.78 to seal the 60 px corner slit below F at (-2511.67, -51.14, 24.65)!
m.box((5.502, DOOR_Y0 + 0.018, -3.78), (X1, DOOR_OPEN_Y0, DOOR_TOP - 0.018), WOOD_T, (148, 112, 82), solid=True)
m.box((5.502, DOOR_OPEN_Y1, -3.78), (X1, DOOR_Y1 - 0.018, DOOR_TOP - 0.018), WOOD_T, (148, 112, 82), solid=True)
m.box((5.502, DOOR_OPEN_Y0, DOOR_OPEN_TOP), (X1, DOOR_OPEN_Y1, DOOR_TOP - 0.018), WOOD_T, (148, 112, 82), solid=True)
m.make()

# ---------------------------------------------------------------------------------------------------- draped ceiling cloths
cloths = sets.Set(p, 'ceiling cloths', (0, 0, 0), 270, 5)
cm_ = cloths.mesh


def drape(x0, x1, y0, y1, z_edge, sag, tex, segs=4):
    """Properly wound two-sided catenary fabric swag drooping between two ceiling rafters."""
    ys = np.linspace(y0, y1, segs + 1)
    zs = [z_edge - sag * math.sin(math.pi * i / segs) for i in range(segs + 1)]
    for i in range(segs):
        ya, yb = float(ys[i]), float(ys[i + 1])
        za, zb = float(zs[i]), float(zs[i + 1])
        v0, v1 = i / segs, (i + 1) / segs
        # topside normal +z: (x0,ya)->(x1,ya)->(x1,yb)->(x0,yb)
        cm_.face([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)],
                 (0, 0, 1), tex, (232, 222, 204), uv=[(0, v0), (1, v0), (1, v1), (0, v1)])
        # underside normal -z: reverse winding!
        cm_.face([(x0, yb, zb), (x1, yb, zb), (x1, ya, za), (x0, ya, za)],
                 (0, 0, -1), tex, (242, 232, 214), uv=[(0, v1), (1, v1), (1, v0), (0, v0)], light=1.08)


drape(0.0, 2.55, -8.35, -5.85, H - 0.14, 0.34, CLOTH_1)
drape(2.65, 5.25, -8.25, -5.75, H - 0.14, 0.30, CLOTH_2)
drape(0.50, 4.90, -5.45, -3.15, H - 0.14, 0.28, CLOTH_3)
drape(0.0, 2.75, -1.95, 0.70, H - 0.14, 0.32, CLOTH_2)
drape(2.85, 5.30, -1.75, 0.90, H - 0.14, 0.30, CLOTH_1)
drape(0.15, 2.95, 1.15, 3.65, H - 0.14, 0.32, CLOTH_3)
drape(3.05, 5.30, 1.25, 3.55, H - 0.14, 0.26, CLOTH_2)
drape(0.0, 2.65, 4.85, 7.60, H - 0.14, 0.26, CLOTH_3)
drape(2.85, 5.30, 4.95, 7.50, H - 0.14, 0.22, CLOTH_1)
drape(0.35, 5.10, 8.10, 10.25, H - 0.14, 0.24, CLOTH_2)

# Solid thin cloth valances over both archways (zero one-sided warnings, bottom >= F + 2.16 m!)
for py, tex in ((PART_S, CLOTH_1), (PART_N, CLOTH_3)):
    cm_.box((ARCH_X0 + 0.04, py - 0.11, ARCH_TOP - 0.22), (ARCH_X1 - 0.04, py + 0.11, ARCH_TOP),
            tex, (238, 224, 206), faces={'y': dict(texture=tex, fit=True)})
cloths.mesh.make()

# ---------------------------------------------------------------------------------------------------- windows & double door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, outer):
    # Slim window frame sitting right at pane_at (clear of cut.frame jambs so zero coplanar z-fighting!)
    def fbox(u0, u1, w0, w1, deep=0.032, col=FRAME_COL):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, BEAM_T, col)

    fbox(a0, a1, z0, z0 + 0.05)
    fbox(a0, a1, z1 - 0.05, z1)
    fbox(a0, a0 + 0.05, z0, z1)
    fbox(a1 - 0.05, a1, z0, z1)

    span = a1 - a0
    if span > 3.5:
        for k in (1, 2):
            um = a0 + span * k / 3
            fbox(um - 0.025, um + 0.025, z0, z1, deep=0.028)

    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (-1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (226, 222, 208),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    # Thick solid pane prevents walking out & confirms window to checks
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.08, pane_at + 0.08
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior timber sill ledge
    low, high = [0, 0, z0 - 0.04], [0, 0, z0 + 0.03]
    low[axis], high[axis] = sorted((inner, inner + (0.10 if axis == 0 else -0.10)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, BEAM_T, (206, 174, 134))


for a, b in EAST_WINDOWS:
    build_window(0, a, b, WIN_SILL_E, WIN_HEAD_E, EAST_GLASS, X1, 5.938)
for a, b in SOUTH_WINDOWS:
    build_window(1, a, b, WIN_SILL_S, WIN_HEAD_S, SOUTH_GLASS, Y0, -9.305)
# Low dark exterior wood/brick apron covering the narrow painted window strip below WIN_SILL_S on south face
# Offset 3.2 cm outside -9.305 so zero coplanar z-fighting with hashbury_08_sfs!
frames.mesh.box((SOUTH_WINDOWS[0][0] - 0.02, -9.345, -3.76), (SOUTH_WINDOWS[0][1] + 0.02, -9.335, WIN_SILL_S + 0.02), BEAM_T, (46, 34, 28))
# Slim door jamb reveal (inset cleanly inside cut.frame planes)
frames.mesh.box((5.54, DOOR_Y0 + 0.025, F), (5.90, DOOR_Y0 + 0.055, DOOR_TOP - 0.025), BEAM_T, FRAME_COL)
frames.mesh.box((5.54, DOOR_Y1 - 0.055, F), (5.90, DOOR_Y1 - 0.025, DOOR_TOP - 0.025), BEAM_T, FRAME_COL)
frames.mesh.box((5.54, DOOR_Y0 + 0.025, DOOR_TOP - 0.06), (5.90, DOOR_Y1 - 0.025, DOOR_TOP - 0.025), BEAM_T, FRAME_COL)
frames.mesh.make()
glass.mesh.make(glass=True)

# Real double glass entrance door in recessed alcove (two shop_narrow leaves meeting at DOOR_CY!)
door_s = p.door('shop_narrow', (5.68, DOOR_CY - LEAF_W - 0.002, F), 90)
door_n = p.door('shop_narrow', (5.68, DOOR_CY + LEAF_W + 0.002, F), 270)

# Exterior wooden fascia sign tucked cleanly in the upper header above the door leaves (never overlaps bars!)
_sw, _sh, _sd = 2.30, 0.34, 0.04
_sv = np.array([
    [0.0, -_sw / 2, 0.0], [0.0, _sw / 2, 0.0], [0.0, _sw / 2, _sh], [0.0, -_sw / 2, _sh],
    [-_sd, -_sw / 2, 0.0], [-_sd, _sw / 2, 0.0], [-_sd, _sw / 2, _sh], [-_sd, -_sw / 2, _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4],
                [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0]] * 4 + [[-1, 0, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('csf_extsign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(WOOD_T, (112, 74, 48, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (5.92, DOOR_CY, DOOR_TOP - _sh - 0.01))

# ---------------------------------------------------------------------------------------------------- cut hashbury_08_sfs
# Keep visual cuts tight inside x=5.95 so the outer concrete plinth ledge (x=5.938..6.133, z=-3.766..-3.141) stays 100% intact!
ROOM_BOX = ((X0 + 0.02, Y0 + 0.02, F - 0.02), (X1 - 0.02, Y1 - 0.02, H + 0.02))
vis_holes = [
    ((5.46, DOOR_Y0 + 0.005, -3.74), (5.96, DOOR_Y1 - 0.005, DOOR_TOP)),
]
vis_holes += [((X1 - 0.02, a, WIN_SILL_E + 0.008), (5.96, b, WIN_HEAD_E)) for a, b in EAST_WINDOWS]
vis_holes += [((a, -9.33, WIN_SILL_S + 0.008), (b, Y0 + 0.02, WIN_HEAD_S)) for a, b in SOUTH_WINDOWS]

col_holes = [
    ((5.40, DOOR_Y0, -3.78), (6.20, DOOR_Y1, DOOR_TOP + 0.02)),
]
col_holes += [((X1 - 0.02, a, WIN_SILL_E), (6.20, b, WIN_HEAD_E)) for a, b in EAST_WINDOWS]
col_holes += [((a, -9.58, WIN_SILL_S), (b, Y0 + 0.02, WIN_HEAD_S)) for a, b in SOUTH_WINDOWS]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_BOX, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

parts.append(cut.frame((5.508, DOOR_Y0, -3.766), (5.938, DOOR_Y1, DOOR_TOP), 0, 'concretenewb256', uv=0.25))
for a, b in EAST_WINDOWS:
    parts.append(cut.frame((X1, a, WIN_SILL_E), (5.938, b, WIN_HEAD_E), 0, 'concretenewb256', uv=0.25))
for a, b in SOUTH_WINDOWS:
    parts.append(cut.frame((a, -9.305, WIN_SILL_S), (b, Y0, WIN_HEAD_S), 1, 'concretenewb256', uv=0.25))

solid = cut.collision(B.collision, *ROOM_BOX, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- craft helpers
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def bead_lamp(x, y, drop=0.66, col=(238, 178, 86), rim=(188, 118, 56), seed=0):
    """Low-poly custom 1960s bead lamp (brass cap, glowing glass lantern, 6 beaded strands)."""
    s = sets.Set(p, 'bead lamp %d' % seed, (x, y, H - 0.14), 270, seed)
    lm = s.mesh
    bot_z = -drop
    lm.rod((0, 0, bot_z + 0.16), (0, 0, 0.0), 0.012, STEEL, (58, 46, 36), sides=4)
    lm.rod((0, 0, bot_z + 0.13), (0, 0, bot_z + 0.19), 0.10, PLASTER_T, BRASS, sides=6, end_radius=0.04)
    lm.rod((0, 0, bot_z + 0.11), (0, 0, bot_z + 0.13), 0.21, PLASTER_T, rim, sides=6)
    lm.rod((0, 0, bot_z - 0.06), (0, 0, bot_z + 0.11), 0.125, PLASTER_T, col, sides=6, end_radius=0.105)
    for i in range(6):
        ang = i * (2 * math.pi / 6)
        bx, by = 0.20 * math.cos(ang), 0.20 * math.sin(ang)
        bc = CANDLE_COLS[(i + seed) % len(CANDLE_COLS)]
        lm.rod((bx, by, bot_z - 0.10), (bx, by, bot_z + 0.11), 0.008, PLASTER_T, bc, sides=4)
        for bz in (bot_z - 0.09, bot_z - 0.01):
            lm.box((bx - 0.02, by - 0.02, bz - 0.02), (bx + 0.02, by + 0.02, bz + 0.02), PLASTER_T, bc)
    lm.make()


def dipped_rack(cx, cy, facing, width=1.60, height=1.78, seed=0):
    """Low-poly A-frame wooden rack displaying hanging hand-dipped taper candles over a drip tray."""
    s = sets.Set(p, 'candle rack %d' % seed, (cx, cy, F), facing, seed)
    rm = s.mesh
    hw = width / 2
    for sx in (-hw, hw):
        rm.box((sx - 0.035, -0.30, 0.0), (sx + 0.035, 0.30, 0.06), WOOD_T, (186, 152, 118))
        rm.rod((sx, -0.26, 0.06), (sx, -0.05, height), 0.03, WOOD_T, (196, 162, 126), sides=4)
        rm.rod((sx, 0.26, 0.06), (sx, 0.05, height), 0.03, WOOD_T, (196, 162, 126), sides=4)
    # Wax-spattered drip tray
    rm.box((-hw + 0.04, -0.24, 0.12), (hw - 0.04, 0.24, 0.155), WOOD_T, (142, 108, 78))
    for i in range(5):
        dx = -hw + 0.20 + i * (width - 0.40) / 4
        rm.rod((dx, -0.05 + (i % 2) * 0.10, 0.155), (dx, -0.05 + (i % 2) * 0.10, 0.168),
               0.072, PLASTER_T, CANDLE_COLS[(i + seed) % len(CANDLE_COLS)], sides=5)
    # Three tiers of hanging dipped tapers (6 pairs per tier, crisp & fast!)
    for tier, (rz, clen) in enumerate(((0.80, 0.30), (1.28, 0.32), (height - 0.04, 0.30))):
        rm.rod((-hw - 0.04, 0.0, rz), (hw + 0.04, 0.0, rz), 0.022, WOOD_T, (212, 178, 138), sides=4)
        for k in range(6):
            u = -hw + 0.16 + k * (width - 0.32) / 5
            col = CANDLE_COLS[(k + tier * 2 + seed) % len(CANDLE_COLS)]
            rm.rod((u, -0.055, rz - 0.07 - clen), (u, -0.055, rz - 0.05), 0.023, PLASTER_T, col, sides=4, end_radius=0.013)
            rm.rod((u, 0.055, rz - 0.07 - clen), (u, 0.055, rz - 0.05), 0.023, PLASTER_T, col, sides=4, end_radius=0.013)
    rm.solid((-hw - 0.06, -0.32, 0), (hw + 0.06, 0.32, height))
    s.occupies((-hw - 0.06, -0.34, 0), (hw + 0.06, 0.34, height + 0.05))
    rm.make()


def pillar_cluster(mesh, cx, cy, z, seed=0, lit=False):
    offsets = ((-0.08, -0.05, 0.048, 0.22), (0.07, -0.02, 0.042, 0.16), (0.0, 0.08, 0.052, 0.13))
    for i, (dx, dy, r, h) in enumerate(offsets):
        col = CANDLE_COLS[(i * 2 + seed) % len(CANDLE_COLS)]
        mesh.rod((cx + dx, cy + dy, z), (cx + dx, cy + dy, z + h), r, PLASTER_T, col, sides=6)
        if lit:
            mesh.rod((cx + dx, cy + dy, z + h + 0.005), (cx + dx, cy + dy, z + h + 0.052),
                     0.015, PLASTER_T, (255, 206, 98), sides=4, end_radius=0.004)


def cushion(mesh, cx, cy, z, r=0.34, h=0.22, col=(164, 72, 46), trim=(232, 198, 118)):
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.50), r * 0.94, PLASTER_T, col, sides=6, end_radius=r)
    mesh.rod((cx, cy, z + h * 0.50), (cx, cy, z + h), r, PLASTER_T, col, sides=6, end_radius=r * 0.86)
    mesh.box((cx - 0.03, cy - 0.03, z + h - 0.01), (cx + 0.03, cy + 0.03, z + h + 0.02), PLASTER_T, trim)


def wall_rug(x0, y0, x1, y1, tex):
    rg = sets.Set(p, 'rug %s' % tex, (0, 0, 0), 270, 0)
    rg.mesh.face([(x0, y0, F + 0.008), (x1, y0, F + 0.008), (x1, y1, F + 0.008), (x0, y1, F + 0.008)],
                 (0, 0, 1), tex, (242, 234, 220), fit=True)
    rg.mesh.make()


def hang_art(x, y, z, facing, texture, w, h, name):
    s = sets.Set(p, 'art ' + name, (x, y, F), facing, 0)
    q = [(-w / 2, -0.026, z - F - h / 2), (w / 2, -0.026, z - F - h / 2),
         (w / 2, -0.026, z - F + h / 2), (-w / 2, -0.026, z - F + h / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    s.mesh.box((-w / 2 - 0.03, -0.022, z - F - h / 2 - 0.03), (w / 2 + 0.03, 0.0, z - F + h / 2 + 0.03),
               WOOD_T, (162, 124, 88))
    s.mesh.make()


# ==================================================================================================== SOUTH SHOWROOM & SUN LOUNGE
wall_rug(0.25, -8.25, 3.25, -4.65, RUG_1)

dipped_rack(1.95, -5.55, 90, width=1.60, height=1.78, seed=1)
dipped_rack(1.95, -7.15, 90, width=1.60, height=1.78, seed=4)

# West mural wall pillar-candle display sideboard & wall shelves
side_s = sets.Set(p, 'showroom sideboard', (X0, -5.85, F), 0, 10)
ssm = side_s.mesh
ssm.box((-1.65, -0.58, 0.0), (1.65, -0.02, 0.78), WOOD_T, (196, 162, 126))
ssm.box((-1.70, -0.62, 0.78), (1.70, -0.02, 0.84), WOOD_T, (222, 192, 152))
for lx in (-1.10, -0.40, 0.30, 1.00):
    pillar_cluster(ssm, lx, -0.32, 0.84, seed=int((lx + 2) * 3), lit=(abs(lx) < 0.5))
for sz in (1.42, 1.92):
    ssm.box((-1.55, -0.34, sz), (1.55, -0.02, sz + 0.045), WOOD_T, (206, 174, 134))
    for jx in np.linspace(-1.20, 1.20, 6):
        c = CANDLE_COLS[int((jx + 2) * 4 + sz * 3) % len(CANDLE_COLS)]
        ssm.rod((float(jx), -0.18, sz + 0.045), (float(jx), -0.18, sz + 0.22), 0.068, PLASTER_T, c, sides=6)
        ssm.rod((float(jx), -0.18, sz + 0.22), (float(jx), -0.18, sz + 0.25), 0.072, WOOD_T, (164, 128, 92), sides=6)
ssm.solid((-1.70, -0.62, 0), (1.70, 0, 0.84))
side_s.occupies((-1.70, -0.62, 0), (1.70, 0, 2.20))
ssm.make()

# Sunny south-east corner low cushion & candle lounge
lounge = sets.Set(p, 'sun lounge', (4.40, -7.15, F), 270, 11)
lm_ = lounge.mesh
lm_.rod((0, 0, 0.0), (0, 0, 0.35), 0.14, WOOD_T, (148, 108, 76), sides=6)
lm_.rod((0, 0, 0.35), (0, 0, 0.41), 0.54, WOOD_T, (208, 172, 130), sides=10)
lm_.rod((0, 0, 0.41), (0, 0, 0.43), 0.26, PLASTER_T, BRASS, sides=8)
pillar_cluster(lm_, -0.02, 0.02, 0.43, seed=2, lit=True)
lm_.solid((-0.54, -0.54, 0), (0.54, 0.54, 0.43))
for ang, c_col in ((40, RUST), (135, INDIGO), (225, OCHRE), (320, TEAL)):
    a = math.radians(ang)
    cushion(lm_, 0.88 * math.cos(a), 0.88 * math.sin(a), 0.0, r=0.32, h=0.22, col=c_col)
lounge.occupies((-1.20, -1.20, 0), (1.20, 1.20, 0.65))
lm_.make()

# Low wooden window bench along south-west window side
bench = sets.Set(p, 'window bench', (1.25, -8.72, F), 90, 12)
bm = bench.mesh
bm.box((-1.05, -0.34, 0.0), (1.05, 0.0, 0.38), WOOD_T, (186, 152, 118))
bm.box((-1.02, -0.32, 0.38), (1.02, -0.02, 0.48), PLASTER_T, PLUM)
for cx, c_col in ((-0.72, OCHRE), (0.0, TEAL), (0.72, RUST)):
    bm.box((cx - 0.18, -0.14, 0.48), (cx + 0.18, -0.02, 0.72), PLASTER_T, c_col)
bm.solid((-1.05, -0.34, 0), (1.05, 0, 0.48))
bench.occupies((-1.05, -0.34, 0), (1.05, 0, 0.75))
bm.make()

prop(2001, 5.10, -3.35, 0)
prop(2194, 5.15, -8.55, 0, z=F + 0.28)
bead_lamp(1.95, -6.35, drop=0.66, col=(244, 178, 84), seed=1)
bead_lamp(4.40, -7.15, drop=0.76, col=(226, 134, 88), seed=2)

# ==================================================================================================== MIDDLE SHOP, COUNTER & RECORD CORNER
wall_rug(2.05, -1.65, 5.10, 3.05, RUG_2)

# Hand-built timber shop counter facing east toward the double entrance doors!
# Centered at x = 1.65, y = 0.40 (runs y = -1.20 to +2.00, 3.20 m long — plenty clear of record corner!)
CTR_X, CTR_Y = 1.65, 0.40
ctr = sets.Set(p, 'shop counter', (CTR_X, CTR_Y, F), 0, 20)
cm = ctr.mesh
cm.box((-1.60, -0.36, 0.0), (1.60, 0.34, 0.88), WOOD_T, (186, 152, 118),
       faces={'y': dict(texture=COUNTER_T, fit=True)})
cm.box((-1.65, -0.40, 0.88), (1.65, 0.38, 0.94), WOOD_T, (222, 192, 152))
# Brass bell
cm.rod((-0.30, -0.18, 0.94), (-0.30, -0.18, 0.995), 0.05, PLASTER_T, BRASS, sides=8)
cm.rod((-0.30, -0.18, 0.995), (-0.30, -0.18, 1.01), 0.014, PLASTER_T, BRASS, sides=5)
# Ceramic bowls with slender incense sticks
for ix, bcol in ((-1.18, TEAL), (-0.84, RUST), (-0.54, OCHRE)):
    cm.rod((ix, -0.10, 0.94), (ix, -0.10, 1.05), 0.068, PLASTER_T, bcol, sides=6, end_radius=0.078)
    for k in range(5):
        ang = k * 1.25
        cm.rod((ix, -0.10, 1.02), (ix + 0.08 * math.cos(ang), -0.10 + 0.08 * math.sin(ang), 1.23),
               0.005, WOOD_T, (186, 134, 88), sides=4)
# Brass incense boat
cm.box((0.46, -0.22, 0.94), (0.76, -0.10, 0.965), PLASTER_T, BRASS)
cm.rod((0.61, -0.16, 0.965), (0.61, -0.16, 1.01), 0.02, PLASTER_T, (94, 58, 42), sides=5, end_radius=0.004)
# Pillar candles & scent oil jars
pillar_cluster(cm, 1.15, -0.06, 0.94, seed=5, lit=True)
for jx, col in ((0.84, PLUM), (1.42, TEAL)):
    cm.rod((jx, -0.18, 0.94), (jx, -0.18, 1.11), 0.048, PLASTER_T, col, sides=6)
    cm.rod((jx, -0.18, 1.11), (jx, -0.18, 1.14), 0.036, WOOD_T, (112, 76, 48), sides=6)
cm.solid((-1.65, -0.40, 0), (1.65, 0.38, 0.94))
ctr.occupies((-1.65, -0.40, 0), (1.65, 0.38, 1.28))
cm.make()

# Antique till 1514 (keys at local +y -> facing=0 points keys WEST toward clerk!)
prop(1514, CTR_X, CTR_Y + 0.14, 0, z=F + 0.94 + 0.25, collide=False)

# Behind counter: apothecary shelves along west wall (centered y=0.40, units=3 so price board sits clear!)
sets.shelves(p, (X0, 0.40, F), 0, units=3, levels=4, height=2.02,
             goods=('preserves', 'jars', 'cleaning', 'sweets'), frame=WOOD_T, colour=(162, 126, 88), seed=24)
hang_art(X0 + 0.01, 0.40, F + 2.52, 0, 'csf_banner', 2.60, 0.64, 'banner')
hang_art(X0 + 0.01, -1.85, F + 1.88, 0, PRICES_T, 1.06, 0.56, 'prices')
# Hours sign facing OUT through the left sidelight window so people on the street read it!
hang_art(X1 - 0.01, -1.45, F + 1.55, 0, 'csf_hours', 0.44, 0.44, 'hours')

# Record player listening corner cleanly north of counter & shelves (x = 0.35, y = 3.35)
RP_X, RP_Y = 0.35, 3.35
rp = sets.Set(p, 'record player corner', (RP_X, RP_Y, F), 0, 26)
rpm = rp.mesh
rpm.box((-0.46, -0.44, 0.0), (0.46, 0.0, 0.72), WOOD_T, (182, 144, 108))
for rx, col in ((-0.34, RUST), (-0.25, INDIGO), (-0.16, OCHRE), (-0.07, PLUM), (0.04, TEAL), (0.14, (198, 154, 72))):
    rpm.box((rx, -0.38, 0.08), (rx + 0.035, -0.06, 0.42), VINYL_T, col)
rpm.box((-0.25, -0.40, 0.72), (0.25, -0.06, 0.80), WOOD_T, (206, 168, 126))
rpm.rod((-0.02, -0.23, 0.80), (-0.02, -0.23, 0.822), 0.155, STEEL, (192, 196, 200), sides=12)
rpm.rod((-0.02, -0.23, 0.822), (-0.02, -0.23, 0.832), 0.145, PLASTER_T, (28, 26, 26), sides=12)
rpm.rod((-0.02, -0.23, 0.832), (-0.02, -0.23, 0.836), 0.05, PLASTER_T, OCHRE, sides=8)
rpm.rod((0.17, -0.13, 0.80), (0.04, -0.24, 0.85), 0.008, STEEL, (214, 218, 222), sides=4)
for sx in (-0.36, 0.34):
    rpm.box((sx - 0.07, -0.25, 0.72), (sx + 0.07, -0.10, 0.94), WOOD_T, (132, 94, 64))
    rpm.rod((sx, -0.255, 0.83), (sx, -0.26, 0.83), 0.046, PLASTER_T, (38, 34, 32), sides=6)
rpm.solid((-0.46, -0.44, 0), (0.46, 0, 0.94))
rp.occupies((-0.46, -0.44, 0), (0.46, 0, 1.05))
rpm.make()
music.add(p, 'record player', (RP_X + 0.34, RP_Y, F + 0.84), 'K-Jah West', hours=(11, 21), volume=0.45, reach=14)

# Worn listening chair (1720, front is -y -> facing=180 looks WEST toward the record player!)
prop(1720, 1.55, 3.35, 180)
# Low woven floor cushion beside chair
p_cush = sets.Set(p, 'listen cushion', (2.35, 3.25, F), 0, 27)
cushion(p_cush.mesh, 0, 0, 0, r=0.33, h=0.22, col=PLUM)
p_cush.occupies((-0.34, -0.34, 0), (0.34, 0.34, 0.25))
p_cush.mesh.make()

prop(2253, 5.20, -1.75, 0)
prop(2253, 5.20, 3.45, 0)

# Move bead lamp slightly east of counter so banner behind counter is 100% unobstructed!
bead_lamp(3.45, 0.88, drop=0.62, col=(244, 186, 92), seed=3)
bead_lamp(2.60, 0.40, drop=0.46, col=(232, 148, 78), seed=4)
bead_lamp(0.85, 3.35, drop=0.76, col=(142, 198, 178), seed=5)

# ==================================================================================================== NORTH DIPPING WORKSHOP
# Heavy timber wax-dipping workbench (x = 0.60..2.60, y = 6.81..7.89) with 3 OPEN copper double-boiler wax melting pots!
wb = sets.Set(p, 'wax workbench', (1.60, 7.35, F), 0, 30)
wbm = wb.mesh
wbm.box((-1.05, -0.52, 0.84), (1.05, 0.52, 0.90), WOOD_T, (212, 176, 134))
for lx in (-0.96, 0.88):
    for ly in (-0.42, 0.34):
        wbm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.84), WOOD_T, (152, 114, 82))
wbm.box((-0.96, -0.42, 0.20), (0.96, 0.42, 0.24), WOOD_T, (176, 142, 106))
# Three clean open cylindrical copper double-boiler pots sitting on glowing hotplate rings!
for px, wax_col in ((-0.68, (228, 172, 58)), (0.0, (186, 68, 54)), (0.68, (68, 138, 136))):
    # burner base & glowing orange ring
    wbm.rod((px, 0.0, 0.90), (px, 0.0, 0.935), 0.23, STEEL, (54, 56, 60), sides=10)
    wbm.rod((px, 0.0, 0.935), (px, 0.0, 0.946), 0.20, PLASTER_T, (238, 116, 38), sides=10)
    # cylindrical copper outer pot wall
    wbm.rod((px, 0.0, 0.944), (px, 0.0, 1.22), 0.18, PLASTER_T, COPPER, sides=10)
    # thick top brass/steel rim
    wbm.rod((px, 0.0, 1.22), (px, 0.0, 1.245), 0.19, STEEL, (192, 166, 116), sides=10)
    # glossy melted colored wax pool filling the open top of the pot!
    wbm.rod((px, 0.0, 1.23), (px, 0.0, 1.248), 0.155, PLASTER_T, wax_col, sides=10)
    # side handles
    for hy in (-0.21, 0.21):
        wbm.box((px - 0.04, hy - 0.02, 1.15), (px + 0.04, hy + 0.02, 1.18), STEEL, (76, 78, 84))
    # wooden stirring paddle resting inside melted wax
    wbm.rod((px + 0.03, 0.03, 1.22), (px + 0.14, 0.12, 1.50), 0.015, WOOD_T, (218, 186, 142), sides=5)
# Raw beeswax slabs & cotton wick spools on lower shelf
for wx in (-0.64, -0.26, 0.12):
    wbm.box((wx - 0.14, -0.20, 0.24), (wx + 0.14, 0.20, 0.38), PLASTER_T, (232, 198, 108))
for sx in (0.50, 0.78):
    wbm.rod((sx, 0.0, 0.24), (sx, 0.0, 0.44), 0.095, PLASTER_T, (236, 228, 208), sides=8)
    wbm.rod((sx, 0.0, 0.44), (sx, 0.0, 0.46), 0.115, WOOD_T, (186, 146, 106), sides=8)
wbm.solid((-1.05, -0.52, 0), (1.05, 0.52, 1.25))
wb.occupies((-1.05, -0.52, 0), (1.05, 0.52, 1.52))
wbm.make()

# Tall drying rack oriented NORTH-SOUTH (facing=0) right along the big east storefront window -> 1.75 m clear aisle!
dipped_rack(4.65, 7.35, 0, width=1.65, height=1.84, seed=7)

# West workshop wall: paraffin/beeswax sacks & dye storage shelves (clear of north sink!)
sacks = sets.Set(p, 'wax sacks', (X0, 5.80, F), 0, 31)
skm = sacks.mesh
skm.box((-0.68, -0.68, 0.0), (0.68, -0.04, 0.10), WOOD_T, (164, 128, 92))
for row, rz in enumerate((0.10, 0.34, 0.58)):
    for lx in (-0.34, 0.32):
        off = 0.03 if row % 2 else -0.02
        skm.box((lx - 0.28 + off, -0.62, rz), (lx + 0.28 + off, -0.10, rz + 0.23), SACK_T, (255, 255, 255), fit=True)
skm.solid((-0.68, -0.68, 0), (0.68, 0, 0.82))
sacks.occupies((-0.68, -0.68, 0), (0.68, 0, 0.88))
skm.make()

sets.shelves(p, (X0, 8.15, F), 0, units=2, levels=4, height=2.02,
             goods=('paint', 'jars', 'tools', 'cleaning'), frame=WOOD_T, colour=(168, 134, 98), seed=32)

# North wall sink & counter (shifted east to x=1.95 so plenty clear of west shelves!)
sink = sets.Set(p, 'workshop sink', (1.95, Y1, F), 270, 33)
snm = sink.mesh
snm.box((-0.82, -0.64, 0.0), (0.82, -0.02, 0.86), WOOD_T, (168, 132, 98))
snm.box((-0.86, -0.68, 0.86), (0.86, -0.02, 0.90), STEEL, (192, 196, 200))
snm.box((-0.86, -0.06, 0.90), (0.86, -0.02, 1.05), STEEL, (192, 196, 200))
snm.box((-0.32, -0.52, 0.90), (0.32, -0.16, 0.915), STEEL, (98, 104, 112))
snm.rod((0.0, -0.34, 0.915), (0.0, -0.34, 0.922), 0.04, STEEL, (42, 44, 48), sides=6)
snm.solid((-0.86, -0.68, 0), (0.86, 0, 0.90))
sink.occupies((-0.86, -0.68, 0), (0.86, 0, 1.25))
snm.make()
sets.tap(p, (1.95, Y1 - 0.16, F + 0.90), 270, seed=34)

# North-east cozy break/tea table with two facing worn chairs (1720 front is -y: facing=0 looks +x east, facing=180 looks -x west!)
TEA_X, TEA_Y = 4.15, 9.75
tt = sets.Set(p, 'tea table', (TEA_X, TEA_Y, F), 270, 35)
ttm = tt.mesh
ttm.box((-0.44, -0.44, 0.70), (0.44, 0.44, 0.745), WOOD_T, (214, 180, 138))
ttm.rod((0, 0, 0.03), (0, 0, 0.70), 0.045, STEEL, (54, 48, 44), sides=6)
ttm.box((-0.28, -0.04, 0.0), (0.28, 0.04, 0.035), STEEL, (54, 48, 44))
ttm.box((-0.04, -0.28, 0.0), (0.04, 0.28, 0.035), STEEL, (54, 48, 44))
pillar_cluster(ttm, 0.0, 0.0, 0.745, seed=3, lit=True)
ttm.solid((-0.44, -0.44, 0), (0.44, 0.44, 0.745))
tt.occupies((-0.44, -0.44, 0), (0.44, 0.44, 0.95))
ttm.make()
sets.cup(p, (TEA_X - 0.18, TEA_Y + 0.18, F + 0.745), 40, (194, 96, 62), mug=True, seed=36)
sets.cup(p, (TEA_X + 0.18, TEA_Y - 0.18, F + 0.745), 210, (74, 132, 134), mug=True, seed=37)
prop(1720, TEA_X - 0.78, TEA_Y, 0)
prop(1720, TEA_X + 0.78, TEA_Y, 180)

bead_lamp(1.60, 7.35, drop=0.62, col=(244, 178, 86), seed=6)
bead_lamp(4.65, 7.35, drop=0.64, col=(144, 198, 176), seed=7)
bead_lamp(4.15, 9.75, drop=0.68, col=(226, 136, 92), seed=8)

# ---------------------------------------------------------------------------------------------------- people (3 sleepy owners + customers)
CLERK = (0.95, 0.55)
PAY = (2.55, 0.55)
NODES = [
    (6.50, DOOR_CY),   # 1 street outside door
    (4.65, DOOR_CY),   # 2 just inside double door
    (3.30, DOOR_CY),   # 3 middle plaza
    (2.55, 0.55),      # 4 counter checkout spot
    (4.30, -2.55),     # 5 south archway
    (3.60, -4.70),     # 6 south showroom aisle
    (4.30, 4.20),      # 7 north archway
    (3.55, 5.85),      # 8 workshop viewing spot
]
LINKS = '1-2,2-3,3-4,2-5,5-6,2-7,7-8'
# Exits placed north along the east sidewalk behind the building corner (unblocked & invisible from inside!)
EXITS = [(6.3, 14.5), (6.3, 18.0)]
SPOTS = [(4, 90), (6, 90), (8, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.CandlesSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.CandlesSF]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=25,50
Clerk=72, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=4, %.0f
''' % (box, ANGLE % 360, node(3.2, 0.8), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

CROWD = [
    (73, (1.55, 3.35), 90, 'PED, SEAT_idle'),                  # sleepy co-owner seated facing west at record player
    (88, (2.25, 6.15), 0, 'COP_AMBIENT, Copbrowse_loop'),      # sleepy co-owner tending the wax melting pots
]
p.ini += '\n[Crowd.CandlesSF]\nRadius=45\nCenter=%s\n' % node(3.2, 0.8) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(8.0, DOOR_CY, -3.65)
p.opening((5.508, DOOR_OPEN_Y0, F), (5.938, DOOR_OPEN_Y1, DOOR_OPEN_TOP), axis=0)
for a, b in EAST_WINDOWS:
    p.opening((X1, a, WIN_SILL_E), (5.938, b, WIN_HEAD_E), axis=0)
for a, b in SOUTH_WINDOWS:
    p.opening((a, -9.305, WIN_SILL_S), (b, Y0, WIN_HEAD_S), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (4.65, DOOR_CY),
    'counter checkout': PAY,
    'behind counter': CLERK,
    'record player': (2.55, 2.55),
    'south archway': (4.30, PART_S),
    'candle racks': (3.45, -5.55),
    'sun lounge': (4.40, -5.55),
    'window bench': (1.25, -8.10),
    'north archway': (4.30, PART_N),
    'wax pots': (3.35, 7.35),
    'drying rack': (3.65, 7.35),
    'workshop sink': (1.95, 9.55),
    'tea table': (4.15, 8.75),
}.items()}

EYES = [local(*q) for q in (
    (4.65, DOOR_CY, F + 1.65), (3.10, 0.85, F + 1.65), (0.95, 0.55, F + 1.65),
    (2.55, 2.55, F + 1.65), (4.30, -2.55, F + 1.65), (3.65, -5.65, F + 1.65),
    (1.05, -5.85, F + 1.65), (4.40, -5.90, F + 1.65), (4.30, 4.20, F + 1.65),
    (3.35, 6.20, F + 1.65), (3.55, 8.35, F + 1.65), (1.95, 9.50, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((17.5, 0.88, -1.6), (5.5, 0.88, -2.0), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((2.55, 0.82, 22.0), (2.55, 0.80, -3.5), (1280, 800), 56, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((4.85, 0.45, F + 1.68), (0.15, 0.65, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((4.25, -4.15, F + 1.68), (0.95, -7.15, F + 1.15), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    workshop = look((4.05, 5.10, F + 1.68), (1.35, 8.20, F + 1.25), (1280, 800), 80)
    workshop.save(os.path.join(folder, 'workshop.png'))
    south_ext = look((2.6, -21.5, -2.8), (2.6, -9.2, -2.2), (1280, 800), 60)
    south_ext.save(os.path.join(folder, 'south.png'))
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
