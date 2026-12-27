"""Little Lady Farmwear in Palomino Creek: sw_lasershop at (2310, 14).

A bright, wholesome 1992 country farmwear, work-clothing, boots and western hats shop
matching the building's curved Art Deco concrete storefront and "LITTLE LADY" name
(covering the suggestive original subtitle with a clean painted vintage fascia sign).

Main sales floor (honey-oak planks, cream plaster, sage-green beadboard wainscoting):
  - Two wide front storefront display windows with low oak platforms, folded denim/flannel,
    leather boots and straw/felt hats visible from the street.
  - Central oak checkout counter with vintage till, brass bell, kraft bags, bandana tray,
    one small counter sign ("No returns on muddy boots"), and a tabletop radio (K-Rose).
  - Two low central ranch display tables (denim & overalls / flannel & chore jackets).
  - Two tall black-iron & oak clothing racks with hanging shirts, jackets, coats and skirts.
  - North wall oak boot display wall with cushioned try-on bench, runner rug and full-length mirror.
  - South wall hat, belt & work-gear shelves plus a two-stall curtained fitting room.
Back stockroom & receiving (direct archway from sales floor to east alley back door):
  - Low packing/shipping bench under the high east window, tall north stock shelves,
    cardboard delivery pallet, hand trolley and fire extinguisher.
Owner's office (south-east corner behind a swinging panel door):
  - Wood desk with 1992 CRT computer & phone, swivel chair, filing cabinet, bookshelf,
    coffee corner and framed Red County map.

All painted exterior openings are real and cut cleanly: front vestibule door, both curved-top
storefront display windows, east alley back door, and east high stockroom window.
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

p = Place('LaserShopPalomino', 'sw_lasershop', (2310, 14), 101420, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of sw_lasershop (12944, aligned with world axes, origin [2310.422, 14.266, 25.477]):
# Sidewalk & east alley are flat at z = 0.008; sw_bankalley ground extends under at z = 0.016.
# Front soffit underside is 2.906, roof starts at 3.107.
F, H = 0.04, 2.86
X0, X1 = -6.22, 6.26           # inner faces of west storefront bays & east alley wall
XV = -5.24                     # inner face of recessed vestibule door wall
Y0, Y1 = -6.24, 6.26           # inner faces of south & north walls
XP = 2.35                      # interior partition between sales floor and stockroom/office (2.28..2.42)
YO = -1.80                     # interior partition between stockroom and office (-1.87..-1.73)

# Exact exterior painted opening measurements from sw_lasershop:
DOOR_W_RAW = (-0.734, 0.750, 2.289)
DOOR_W_C = 0.008
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F + 2.07)     # 0.89 x 2.07 clear opening

DOOR_E_RAW = (-0.617, 0.664, 2.172)
DOOR_E_C = 0.024
DOOR_E = (DOOR_E_C - 0.445, DOOR_E_C + 0.445, F + 2.07)     # 0.89 x 2.07 clear opening

SILL_F, HEAD_F = 0.312, 2.602
SOUTH_WIN = (-4.742, -1.844)
NORTH_WIN = (1.852, 4.750)
FRONT_GLASS = -6.36

SILL_E, HEAD_E = 1.695, 2.305
BACK_WIN = (3.352, 5.227)
BACK_GLASS = 6.39

# Interior openings
ARCH_Y = (1.05, 2.15)          # 1.10 m open doorway from sales floor to stockroom
OFFICE_DOOR_X = (3.35, 4.24)   # 0.89 m swinging panel door to owner's office

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 30))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (244, 236, 218)
INK = (44, 38, 34)
SAGE = (92, 124, 102)
SAGE_DARK = (58, 84, 68)
BARN = (146, 62, 48)
DENIM = (58, 82, 118)
DENIM_LT = (96, 124, 160)
KHAKI = (182, 160, 120)
TAN = (168, 122, 76)
LEATHER = (104, 64, 38)
WALNUT = (96, 66, 44)
OAK_LIGHT = (196, 158, 112)
OAK_DARK = (128, 92, 58)
FRAME_COL = (68, 90, 76)
STEEL = sets.STEEL
DARK = sets.DARK

# Honey-oak wide plank sales floor
rng = np.random.RandomState(21)
plank = np.zeros((128, 128, 3), dtype=float)
plank[:, :] = (176, 134, 88)
for row in range(8):
    y0 = row * 16
    shade = rng.uniform(-14, 14)
    plank[y0:y0 + 16, :] += shade
    # subtle wood grain
    for g in range(16):
        plank[y0 + g, :] += math.sin(g * 0.9 + row) * 3.5
    plank[y0:y0 + 1, :] -= 36
    jx = int((row * 47 + 23) % 128)
    plank[y0:y0 + 16, jx:jx + 1] -= 30
plank += rng.normal(0, 3.5, (128, 128, 1))
WOOD_FLOOR = p.texture('ll_wood', Image.fromarray(np.clip(plank, 0, 255).astype(np.uint8)), plain=True)

# Clean pale concrete floor for stockroom
conc = np.random.RandomState(22).normal(184, 5, (64, 64, 1)).repeat(3, 2)
CONCRETE = p.texture('ll_conc', Image.fromarray(np.clip(conc, 0, 255).astype(np.uint8)), plain=True)

# Warm cream plaster wall paint
paint = np.random.RandomState(23).normal(242, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('ll_paint', Image.fromarray(np.clip(paint, 0, 255).astype(np.uint8)), plain=True)

# Sage-green vertical beadboard wainscoting
wain = np.zeros((128, 128, 3), dtype=float)
wain[:, :] = (128, 152, 134)
for x in range(0, 128, 16):
    wain[:, x:x + 16] += rng.uniform(-5, 5)
    wain[:, x:x + 2] -= 28
wain += rng.normal(0, 3, (128, 128, 1))
WAINSCOT = p.texture('ll_wain', Image.fromarray(np.clip(wain, 0, 255).astype(np.uint8)), plain=True)

# Clean oak furniture texture
oak = np.zeros((128, 128, 3), dtype=float)
oak[:, :] = (182, 140, 94)
for y in range(128):
    oak[y, :] += math.sin(y * 0.32) * 5
oak += rng.normal(0, 3.5, (128, 128, 1))
OAK_T = p.texture('ll_oak', Image.fromarray(np.clip(oak, 0, 255).astype(np.uint8)), plain=True)

# Clean woven sage-and-cream runner rug (never looks like dirt!)
rug = Image.new('RGB', (128, 128), (226, 220, 204))
dr = ImageDraw.Draw(rug)
dr.rectangle((6, 6, 121, 121), outline=SAGE, width=6)
dr.rectangle((18, 18, 109, 109), outline=BARN, width=3)
for i in range(28, 100, 18):
    dr.line((24, i, 104, i), fill=(154, 174, 156), width=3)
    dr.line((i, 24, i, 104), fill=(192, 154, 134), width=1)
RUG_T = p.texture('ll_rug', rug, plain=True)

# Ribbed brown doormat
mat = Image.new('RGB', (64, 64), (82, 62, 46))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(52, 38, 28))
MAT_T = p.texture('ll_mat', mat, plain=True)

# Plaid flannel patterns (crisp, wholesome country cloth!)
def make_plaid(name, base, stripe1, stripe2):
    im = Image.new('RGB', (128, 128), base)
    dp = ImageDraw.Draw(im)
    for k in range(0, 128, 32):
        dp.rectangle((k, 0, k + 11, 127), fill=stripe1)
        dp.rectangle((0, k, 127, k + 11), fill=stripe1)
    for k in range(16, 128, 32):
        dp.line((k, 0, k, 127), fill=stripe2, width=3)
        dp.line((0, k, 127, k), fill=stripe2, width=3)
    arr = np.clip(np.asarray(im, float) + rng.normal(0, 4, (128, 128, 1)), 0, 255).astype(np.uint8)
    return p.texture(name, Image.fromarray(arr), plain=True)

PLAID_RED = make_plaid('ll_plaid_r', (148, 44, 42), (96, 28, 28), (228, 214, 184))
PLAID_GRN = make_plaid('ll_plaid_g', (52, 92, 64), (34, 58, 44), (196, 178, 118))
PLAID_BLU = make_plaid('ll_plaid_b', (48, 72, 108), (32, 48, 76), (212, 198, 168))

# Vintage exterior roof fascia sign covering sw_litlad subtitle cleanly
ext = Image.new('RGB', (512, 256), CREAM)
de = ImageDraw.Draw(ext)
de.rectangle((6, 6, 505, 249), outline=SAGE_DARK, width=8)
de.rectangle((18, 18, 493, 237), outline=BARN, width=3)
de.text((256, 82), '"LITTLE LADY"', font=font(58, 'georgiab'), fill=BARN, anchor='mm')
de.line((54, 128, 458, 128), fill=SAGE_DARK, width=3)
de.text((256, 164), 'FARMWEAR & WORK GOODS', font=font(29, 'arialbd'), fill=SAGE_DARK, anchor='mm')
de.text((256, 208), 'DENIM  •  FLANNEL  •  BOOTS  •  HATS  •  EST. 1978', font=font(17, 'arialbd'), fill=INK, anchor='mm')
EXT_SIGN = p.texture('ll_extsign', ext)

# Interior signs
sign('ll_banner', (512, 128), SAGE_DARK, [
    (0.38, 'LITTLE LADY FARMWEAR', .36, CREAM),
    (0.74, 'BOOTS  •  DENIM  •  HATS  •  FLANNEL', .17, (236, 216, 166)),
], border=CREAM, face='georgiab')
sign('ll_boots', (512, 128), BARN, [(0.50, 'WORK BOOTS & LEATHER', .44, CREAM)], border=CREAM, face='georgiab')
sign('ll_hats', (512, 128), SAGE_DARK, [(0.50, 'HATS, BELTS & GEAR', .46, CREAM)], border=CREAM, face='georgiab')
sign('ll_fitting', (256, 128), SAGE_DARK, [(0.50, 'FITTING ROOM', .34, CREAM)], border=CREAM, face='arialbd')
sign('ll_stock', (256, 128), (76, 78, 82), [(0.50, 'STOCKROOM', .34, CREAM)], border=CREAM, face='arialbd')
sign('ll_office', (256, 128), WALNUT, [(0.50, 'OFFICE', .42, CREAM)], border=CREAM, face='arialbd')
sign('ll_tip', (256, 128), CREAM, [
    (0.32, 'Try before you buy.', .23, INK),
    (0.68, 'Muddy boots stay on!', .22, BARN),
], border=SAGE_DARK, face='arialbd')
sign('ll_hours', (256, 256), CREAM, [
    (0.18, 'OPEN', .22, SAGE_DARK),
    (0.42, 'Mon - Sat  8 - 6', .11, INK),
    (0.58, 'Sunday  10 - 4', .11, INK),
    (0.76, 'Palomino Creek', .10, BARN),
    (0.89, 'Family Workwear', .09, SAGE_DARK),
], border=SAGE_DARK, face='arialbd')
sign('ll_notice', (256, 256), (242, 236, 214), [
    (0.16, 'PALOMINO CREEK', .13, SAGE_DARK),
    (0.35, 'County Fair - Sat', .11, INK),
    (0.51, 'Boot oil & laces in', .10, INK),
    (0.68, 'Wanted: barn cats', .10, BARN),
    (0.84, 'Ask at counter', .10, INK),
], border=OAK_DARK, face='arialbd')

# Authentic 1992 wall calendar (August 1992 started on Saturday)
cal = Image.new('RGB', (256, 256), (244, 240, 228))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 74), fill=BARN)
dc.text((128, 30), 'PALOMINO CREEK', font=font(21, 'georgiab'), fill=CREAM, anchor='mm')
dc.text((128, 56), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(242, 222, 166), anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=BARN if i == 0 else SAGE_DARK, anchor='mm')
dc.line((10, 105, 246, 105), fill=(180, 174, 162), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 6:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 22:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=SAGE_DARK, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=OAK_DARK, width=4)
CAL_T = p.texture('ll_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def quad_wall(p0, p1, z0, z1, normal, texture, tile_sz, colour=(255, 255, 255)):
    m.face([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], normal, texture, colour, tile_sz)


def wall(axis, at, a0, a1, facing, holes=(), wainscot=True):
    bands = ((F, 1.04, WAINSCOT, 1.2, (238, 244, 236)), (1.04, H, PAINT, 1.0, (248, 242, 226))) if wainscot \
        else ((F, H, PAINT, 1.0, (242, 240, 232)),)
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
    trims = ((1.02, 1.08, OAK_DARK, 0.025), (F, F + 0.10, FRAME_COL, 0.02), (H - 0.07, H, (226, 220, 206), 0.02)) if wainscot \
        else ((F, F + 0.09, (92, 94, 96), 0.02),)
    for z0, z1, col, thick in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, thick=0.10, holes=()):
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


# Floors (exact polygon footprint matching bevelled SW/NW corners and recessed vestibule!)
# Main sales floor rectangle behind vestibule & bevels
flat(XV, Y0, XP - 0.07, Y1, F, True, WOOD_FLOOR, 1.35)
# South & north storefront bay floors
flat(X0, -5.22, XV, -1.45, F, True, WOOD_FLOOR, 1.35)
flat(X0, 1.46, XV, 5.22, F, True, WOOD_FLOOR, 1.35)
# Small triangular fillets filling cleanly inside the SW/NW bevels and vestibule flanks
m.face([(X0, -5.22, F), (XV, -5.22, F), (XV, Y0, F)], (0, 0, 1), WOOD_FLOOR, (255, 255, 255), 1.35)
m.face([(XV, 5.22, F), (X0, 5.22, F), (XV, Y1, F)], (0, 0, 1), WOOD_FLOOR, (255, 255, 255), 1.35)
m.face([(X0, -1.45, F), (XV, -1.45, F), (XV, -0.94, F)], (0, 0, 1), WOOD_FLOOR, (255, 255, 255), 1.35)
m.face([(XV, 0.95, F), (XV, 1.46, F), (X0, 1.46, F)], (0, 0, 1), WOOD_FLOOR, (255, 255, 255), 1.35)
# Stockroom & owner's office floors
flat(XP - 0.07, YO + 0.07, X1, Y1, F, True, CONCRETE, 1.50)
flat(XP - 0.07, Y0, X1, YO + 0.07, F, True, WOOD_FLOOR, 1.35)
# Thresholds to outer wall planes so no slit shows at doors (plus vertical riser under step!)
flat(-5.52, DOOR_W_RAW[0], XV, DOOR_W_RAW[1], F, True, WOOD_FLOOR, 1.35)
m.box((-5.52, DOOR_W_RAW[0], 0.0), (-5.48, DOOR_W_RAW[1], F), PAINT, (72, 74, 78))
flat(X1, DOOR_E_RAW[0], 6.52, DOOR_E_RAW[1], F, True, CONCRETE, 1.50)
m.box((6.48, DOOR_E_RAW[0], 0.0), (6.52, DOOR_E_RAW[1], F), PAINT, (72, 74, 78))
# Ceiling (same exact footprint so nothing pokes outside bevelled corners!)
flat(XV, Y0, X1, Y1, H, False, 'gun_ceiling1128', 1.25, light=1.16)
flat(X0, -5.22, XV, -1.45, H, False, 'gun_ceiling1128', 1.25, light=1.16)
flat(X0, 1.46, XV, 5.22, H, False, 'gun_ceiling1128', 1.25, light=1.16)
m.face([(XV, -5.22, H), (X0, -5.22, H), (XV, Y0, H)], (0, 0, -1), 'gun_ceiling1128', (255, 255, 255), 1.25, light=1.16)
m.face([(X0, 5.22, H), (XV, 5.22, H), (XV, Y1, H)], (0, 0, -1), 'gun_ceiling1128', (255, 255, 255), 1.25, light=1.16)
m.face([(XV, -1.45, H), (X0, -1.45, H), (XV, -0.94, H)], (0, 0, -1), 'gun_ceiling1128', (255, 255, 255), 1.25, light=1.16)
m.face([(XV, 1.46, H), (XV, 0.95, H), (X0, 1.46, H)], (0, 0, -1), 'gun_ceiling1128', (255, 255, 255), 1.25, light=1.16)
# Two subtle painted ceiling beams across the sales floor
for bx in (-3.6, -0.5):
    m.box((bx - 0.09, Y0, H - 0.10), (bx + 0.09, Y1, H), PAINT, (226, 220, 206))
# Solid floor slab (covers entire room + bevel triangles + vestibule flank corners cleanly!)
m.solid((XV, Y0, F - 0.14), (X1 + 0.24, Y1, F))
m.solid((X0 - 0.12, -5.26, F - 0.14), (XV, -0.90, F))
m.solid((X0 - 0.12, 0.90, F - 0.14), (XV, 5.26, F))
m.solid((-5.52, -0.94, F - 0.14), (XV, 0.95, F))
m.solid((X0 - 0.14, Y0 - 0.14, F - 0.14), (XV, -5.20, F))
m.solid((X0 - 0.14, 5.20, F - 0.14), (XV, Y1 + 0.14, F))

# West storefront bays (with exact window holes)
wall(0, X0, -5.22, -1.45, 1, [(SOUTH_WIN[0], SOUTH_WIN[1], SILL_F, HEAD_F)])
wall(0, X0, 1.46, 5.22, 1, [(NORTH_WIN[0], NORTH_WIN[1], SILL_F, HEAD_F)])
solid_wall(0, X0, -5.22, -1.45, -1, 0.24, [(SOUTH_WIN[0], SOUTH_WIN[1], SILL_F, HEAD_F)])
solid_wall(0, X0, 1.46, 5.22, -1, 0.24, [(NORTH_WIN[0], NORTH_WIN[1], SILL_F, HEAD_F)])

# Recessed vestibule walls (angled flanks + door wall; double-sided so zero back-face leaks!)
wall(0, XV, -0.94, 0.95, 1, [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])])
solid_wall(0, XV, -0.94, 0.95, -1, 0.22, [(DOOR_W[0], DOOR_W[1], F, DOOR_W[2])])
for (x_a, y_a), (x_b, y_b), nrm in (
    ((X0, -1.45), (XV, -0.94), (0.46, -0.89, 0)),
    ((XV, 0.95), (X0, 1.46), (0.46, 0.89, 0)),
):
    quad_wall((x_a, y_a), (x_b, y_b), F, 1.04, nrm, WAINSCOT, 1.2, (238, 244, 236))
    quad_wall((x_a, y_a), (x_b, y_b), 1.04, H, nrm, PAINT, 1.0, (248, 242, 226))
    quad_wall((x_a, y_a), (x_b, y_b), F, H, (-nrm[0], -nrm[1], 0), PAINT, 1.0, (232, 228, 218))
# Solid vertical closure walls at y=±1.45 and small vestibule cheek pockets (watertight from every angle!)
m.box((X0 - 0.04, -1.48, F), (XV + 0.02, -1.44, H), PAINT, (242, 236, 220), solid=True)
m.box((X0 - 0.04, 1.45, F), (XV + 0.02, 1.49, H), PAINT, (242, 236, 220), solid=True)
m.box((-5.48, -1.46, F), (XV, -0.95, H), PAINT, (236, 230, 218), solid=True)
m.box((-5.48, 0.96, F), (XV, 1.46, H), PAINT, (236, 230, 218), solid=True)
# Corner bevels matching sw_lasershop's curved Art Deco corners (extended slightly past seam, double-sided & solid!)
for (x_a, y_a), (x_b, y_b), nrm in (
    ((XV + 0.06, Y0 - 0.04), (X0 - 0.04, -5.18), (0.71, 0.71, 0)),
    ((X0 - 0.04, 5.18), (XV + 0.06, Y1 + 0.04), (0.71, -0.71, 0)),
):
    quad_wall((x_a, y_a), (x_b, y_b), F, 1.04, nrm, WAINSCOT, 1.2, (238, 244, 236))
    quad_wall((x_a, y_a), (x_b, y_b), 1.04, H, nrm, PAINT, 1.0, (248, 242, 226))
    quad_wall((x_a, y_a), (x_b, y_b), F, H, (-nrm[0], -nrm[1], 0), PAINT, 1.0, (232, 228, 218))
m.solid((X0 - 0.14, Y0 - 0.14, F), (XV, -5.22, H))
m.solid((X0 - 0.14, 5.22, F), (XV, Y1 + 0.14, H))

# North & south outer walls
wall(1, Y0, -5.22, XP - 0.07, 1)
wall(1, Y0, XP + 0.07, X1, 1)
wall(1, Y1, -5.22, XP - 0.07, -1)
wall(1, Y1, XP + 0.07, X1, -1, wainscot=False)
solid_wall(1, Y0, -5.22, X1, -1, 0.24)
solid_wall(1, Y1, -5.22, X1, 1, 0.24)

# East alley wall (back door + high stockroom window)
east_holes = [(DOOR_E[0], DOOR_E[1], F, DOOR_E[2]), (BACK_WIN[0], BACK_WIN[1], SILL_E, HEAD_E)]
wall(0, X1, YO + 0.07, Y1, -1, east_holes, wainscot=False)
wall(0, X1, Y0, YO - 0.07, -1)
solid_wall(0, X1, Y0, Y1, 1, 0.24, east_holes)

# Interior partition XP = 2.35 (sales floor | stockroom & office)
arch_hole = [(ARCH_Y[0], ARCH_Y[1], F, 2.14)]
wall(0, XP - 0.07, Y0, Y1, -1, arch_hole, wainscot=True)
wall(0, XP + 0.07, YO + 0.07, Y1, 1, arch_hole, wainscot=False)
wall(0, XP + 0.07, Y0, YO - 0.07, 1, wainscot=True)
# Archway jamb & header trim
m.box((XP - 0.085, ARCH_Y[0] - 0.05, F), (XP + 0.085, ARCH_Y[0] + 0.01, 2.16), OAK_T, (186, 146, 102))
m.box((XP - 0.085, ARCH_Y[1] - 0.01, F), (XP + 0.085, ARCH_Y[1] + 0.05, 2.16), OAK_T, (186, 146, 102))
m.box((XP - 0.085, ARCH_Y[0] - 0.05, 2.14), (XP + 0.085, ARCH_Y[1] + 0.05, 2.20), OAK_T, (186, 146, 102))
solid_wall(0, XP - 0.07, Y0, Y1, 1, 0.14, arch_hole)

# Interior partition YO = -1.80 (stockroom | office)
off_hole = [(OFFICE_DOOR_X[0], OFFICE_DOOR_X[1], F, F + 2.07)]
wall(1, YO + 0.07, XP + 0.07, X1, 1, off_hole, wainscot=False)
wall(1, YO - 0.07, XP + 0.07, X1, -1, off_hole, wainscot=True)
m.box((OFFICE_DOOR_X[0] - 0.04, YO - 0.08, F), (OFFICE_DOOR_X[0] + 0.01, YO + 0.08, F + 2.09), OAK_T, (180, 140, 96))
m.box((OFFICE_DOOR_X[1] - 0.01, YO - 0.08, F), (OFFICE_DOOR_X[1] + 0.04, YO + 0.08, F + 2.09), OAK_T, (180, 140, 96))
m.box((OFFICE_DOOR_X[0] - 0.04, YO - 0.08, F + 2.07), (OFFICE_DOOR_X[1] + 0.04, YO + 0.08, F + 2.12), OAK_T, (180, 140, 96))
solid_wall(1, YO - 0.07, XP + 0.07, X1, 1, 0.14, off_hole)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, mullions=(), transom=None, frame_col=CREAM):
    def fbox(u0, u1, w0, w1, deep=0.035):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, frame_col)

    fbox(a0, a1, z0, z0 + 0.05)
    fbox(a0, a1, z1 - 0.05, z1)
    fbox(a0, a0 + 0.05, z0, z1)
    fbox(a1 - 0.05, a1, z0, z1)
    for mu in mullions:
        fbox(mu - 0.025, mu + 0.025, z0, z1, deep=0.03)
    if transom:
        fbox(a0, a1, transom - 0.025, transom + 0.025, deep=0.03)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (218, 228, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + (0.06 if axis == 0 and inner < 0 else -0.06)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, OAK_T, (216, 182, 136))


build_window(0, SOUTH_WIN[0], SOUTH_WIN[1], SILL_F, HEAD_F, FRONT_GLASS, X0, mullions=(-3.29,), transom=2.12, frame_col=(228, 224, 212))
build_window(0, NORTH_WIN[0], NORTH_WIN[1], SILL_F, HEAD_F, FRONT_GLASS, X0, mullions=(3.30,), transom=2.12, frame_col=(228, 224, 212))
build_window(0, BACK_WIN[0], BACK_WIN[1], SILL_E, HEAD_E, BACK_GLASS, X1, mullions=(3.98, 4.60), frame_col=(92, 96, 100))

# Front vestibule door frame + narrow clear sidelights matching corporate1
frames.mesh.box((-5.46, DOOR_W_RAW[0], -0.01), (XV - 0.015, DOOR_W[0], DOOR_W_RAW[2] + 0.01), PAINT, (124, 128, 132), solid=True)
frames.mesh.box((-5.46, DOOR_W[1], -0.01), (XV - 0.015, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01), PAINT, (124, 128, 132), solid=True)
frames.mesh.box((-5.46, DOOR_W[0], DOOR_W[2]), (XV - 0.015, DOOR_W[1], DOOR_W_RAW[2] + 0.01), PAINT, (124, 128, 132), solid=True)

# East back steel door jambs filling exact difference between ws_basheddoor2 and 0.89 x 2.07 opening
frames.mesh.box((X1 + 0.015, DOOR_E_RAW[0], -0.01), (6.50, DOOR_E[0], DOOR_E_RAW[2] + 0.01), PAINT, (72, 74, 78), solid=True)
frames.mesh.box((X1 + 0.015, DOOR_E[1], -0.01), (6.50, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.01), PAINT, (72, 74, 78), solid=True)
frames.mesh.box((X1 + 0.015, DOOR_E[0], DOOR_E[2]), (6.50, DOOR_E[1], DOOR_E_RAW[2] + 0.01), PAINT, (72, 74, 78), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

front_door = p.door('shop_narrow', (-5.33, DOOR_W_C - 0.475, F), 90)
back_door = p.door('steel', (6.36, DOOR_E_C - 0.475, F), 90)
office_door = p.door('panel', (OFFICE_DOOR_X[0] - 0.03, YO, F), 0)

# Exterior roof fascia sign covering sw_litlad's suggestive original subtitle cleanly
_sw, _sh, _sd = 3.74, 1.96, 0.04
_sv = np.array([
    [-_sd, -_sw / 2, 3.07], [-_sd, _sw / 2, 3.07], [-_sd, _sw / 2, 3.07 + _sh], [-_sd, -_sw / 2, 3.07 + _sh],
    [0.01, -_sw / 2, 3.07], [0.01, _sw / 2, 3.07], [0.01, _sw / 2, 3.07 + _sh], [0.01, -_sw / 2, 3.07 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3],
                [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(EXT_SIGN, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*SAGE_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-6.86, 0.008, 0.0))

# ---------------------------------------------------------------------------------------------------- cut sw_lasershop
parts = []
vis_holes = [
    ((-5.52, DOOR_W_RAW[0], 0.004), (XV + 0.04, DOOR_W_RAW[1], DOOR_W_RAW[2])),
    ((X1 - 0.04, DOOR_E_RAW[0], 0.004), (6.55, DOOR_E_RAW[1], DOOR_E_RAW[2])),
    ((-6.52, SOUTH_WIN[0], SILL_F), (X0 + 0.04, SOUTH_WIN[1], HEAD_F)),
    ((-6.52, NORTH_WIN[0], SILL_F), (X0 + 0.04, NORTH_WIN[1], HEAD_F)),
    ((X1 - 0.04, BACK_WIN[0], SILL_E), (6.55, BACK_WIN[1], HEAD_E)),
]
col_holes = [
    ((-5.60, DOOR_W_RAW[0], -0.05), (XV + 0.04, DOOR_W_RAW[1], DOOR_W_RAW[2] + 0.01)),
    ((X1 - 0.04, DOOR_E_RAW[0], -0.05), (6.65, DOOR_E_RAW[1], DOOR_E_RAW[2] + 0.01)),
    ((-6.65, SOUTH_WIN[0], SILL_F), (X0 + 0.04, SOUTH_WIN[1], HEAD_F)),
    ((-6.65, NORTH_WIN[0], SILL_F), (X0 + 0.04, NORTH_WIN[1], HEAD_F)),
    ((X1 - 0.04, BACK_WIN[0], SILL_E), (6.65, BACK_WIN[1], HEAD_E)),
]

# Remove interior volume & original wall/collision boxes inside the shop,
# KEEPING sw_lasershop's exterior recessed vestibule concrete walls intact!
ROOM_BOXES = [
    ((XV + 0.02, Y0 - 0.04, 0.005), (X1 + 0.04, Y1 + 0.04, 2.98)),
    ((X0 - 0.04, -5.22, 0.005), (XV + 0.02, -1.48, 2.98)),
    ((X0 - 0.04, 1.48, 0.005), (XV + 0.02, 5.22, 2.98)),
]
for q in B.parts:
    for rlow, rhigh in ROOM_BOXES:
        q = cut.part(q, rlow, rhigh, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Add clean concrete/alley reveals around cut openings
parts.append(cut.frame((-5.492, DOOR_W_RAW[0], -0.01), (XV, DOOR_W_RAW[1], DOOR_W_RAW[2]), 0, 'vgs_whitewall_128', uv=0.5))
parts.append(cut.frame((X1, DOOR_E_RAW[0], -0.01), (6.508, DOOR_E_RAW[1], DOOR_E_RAW[2]), 0, 'alleywall3', uv=0.4))
parts.append(cut.frame((-6.492, SOUTH_WIN[0], SILL_F), (X0, SOUTH_WIN[1], HEAD_F), 0, 'vgs_whitewall_128', uv=0.5))
parts.append(cut.frame((-6.492, NORTH_WIN[0], SILL_F), (X0, NORTH_WIN[1], HEAD_F), 0, 'vgs_whitewall_128', uv=0.5))
parts.append(cut.frame((X1, BACK_WIN[0], SILL_E), (6.508, BACK_WIN[1], HEAD_E), 0, 'alleywall3', uv=0.4))

solid = B.collision
for rlow, rhigh in ROOM_BOXES:
    solid = cut.collision(solid, rlow, rhigh, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.map_lines.append('NoOccluder=2307.77, 14.2443, 25.1914')  # occluder sits right inside sw_lasershop

# ---------------------------------------------------------------------------------------------------- craft helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def boot_pair(mesh, cx, cy, z, col_boot=LEATHER, col_sole=(44, 34, 28), yaw=0.0, tall=0.26):
    """A low-poly sculpted pair of western/work boots facing roughly along +y."""
    for side in (-0.065, 0.065):
        bx = cx + side
        mesh.box((bx - 0.040, cy - 0.10, z), (bx + 0.040, cy + 0.10, z + 0.088), PAINT, col_boot, skip='z')
        mesh.box((bx - 0.036, cy - 0.10, z + 0.088), (bx + 0.036, cy - 0.01, z + tall), PAINT, col_boot, skip='z')


def cowboy_hat(mesh, cx, cy, z, col_hat=(206, 178, 134), band=(104, 62, 40), brim=0.17):
    """A classic western/straw ranch hat."""
    mesh.rod((cx, cy, z), (cx, cy, z + 0.015), brim, PAINT, col_hat, sides=7, caps=True)
    mesh.rod((cx, cy, z + 0.015), (cx, cy, z + 0.042), 0.105, PAINT, band, sides=6, caps=False)
    mesh.rod((cx, cy, z + 0.042), (cx, cy, z + 0.12), 0.098, PAINT, col_hat, sides=6, end_radius=0.075)


def folded_stack(mesh, cx, cy, z, w=0.28, d=0.22, layers=3, tex=PAINT, cols=(DENIM, DENIM_LT)):
    """A neat stepped stack of folded shirts/jeans."""
    for i in range(layers):
        c = cols[i % len(cols)]
        off = 0.008 * ((i % 2) * 2 - 1)
        z0 = z + i * 0.052
        mesh.box((cx - w / 2 + off, cy - d / 2, z0), (cx + w / 2 + off, cy + d / 2, z0 + 0.048), tex, c, skip='z')


def hanging_garment(mesh, x, y, rail_z, col_gar, tex=PAINT, length=0.66, wide=0.44):
    """A crisp low-poly hanging flannel shirt / denim jacket / coat on a wooden hanger."""
    mesh.box((x - 0.012, y - wide * 0.40, rail_z - 0.08), (x + 0.012, y + wide * 0.40, rail_z - 0.02), OAK_T, (186, 146, 98), skip='z')
    mesh.box((x - 0.036, y - wide * 0.36, rail_z - 0.08 - length), (x + 0.036, y + wide * 0.36, rail_z - 0.075), tex, col_gar, skip='z')
    mesh.box((x - 0.028, y - wide * 0.50, rail_z - 0.08 - length * 0.72), (x + 0.028, y - wide * 0.36, rail_z - 0.11), tex, col_gar, skip='z')
    mesh.box((x - 0.028, y + wide * 0.36, rail_z - 0.08 - length * 0.72), (x + 0.028, y + wide * 0.50, rail_z - 0.11), tex, col_gar, skip='z')


def open_bookcase(mesh, half_w, depth, height, shelf_zs, back_col=(202, 166, 122), shelf_col=(220, 190, 146)):
    """Open-front oak shelving unit: thin back panel + side cheeks + horizontal shelves (never hides goods!)."""
    mesh.box((-half_w, -0.03, 0.0), (half_w, -0.01, height), OAK_T, back_col)
    mesh.box((-half_w, -depth, 0.0), (-half_w + 0.03, -0.01, height), OAK_T, back_col)
    mesh.box((half_w - 0.03, -depth, 0.0), (half_w, -0.01, height), OAK_T, back_col)
    mesh.box((-half_w, -depth, 0.0), (half_w, -0.01, 0.03), OAK_T, shelf_col)
    mesh.box((-half_w, -depth, height - 0.03), (half_w, -0.01, height), OAK_T, shelf_col)
    for sz in shelf_zs:
        mesh.box((-half_w + 0.02, -depth, sz), (half_w - 0.02, -0.01, sz + 0.03), OAK_T, shelf_col)


# ---------------------------------------------------------------------------------------------------- front window displays
for label, wy0, wy1, is_north in (('window display N', 1.98, 4.62, True), ('window display S', -4.62, -1.98, False)):
    ws = sets.Set(p, label, (X0 + 0.34, (wy0 + wy1) / 2, F), 0, 10 if is_north else 11)
    wm = ws.mesh
    half = (wy1 - wy0) / 2
    # Low pine window platform (z = F..F+0.26, below glass sill 0.312!)
    wm.box((-half, -0.32, 0.0), (half, 0.32, 0.25), OAK_T, (214, 180, 134))
    wm.box((-half, -0.33, 0.0), (half, -0.31, 0.07), PAINT, SAGE_DARK)
    # Stepped wooden display risers
    wm.box((-0.95, -0.18, 0.25), (-0.30, 0.18, 0.44), OAK_T, (192, 152, 106))
    wm.box((0.28, -0.16, 0.25), (0.98, 0.18, 0.52), OAK_T, (192, 152, 106))
    if is_north:
        boot_pair(wm, -0.62, 0.0, 0.44, col_boot=LEATHER, tall=0.28)
        cowboy_hat(wm, 0.62, 0.02, 0.52, col_hat=(220, 194, 146), band=BARN)
        folded_stack(wm, -0.02, 0.02, 0.25, w=0.32, d=0.24, layers=5, cols=(DENIM, DENIM_LT, (48, 66, 98)))
        wm.rod((1.10, 0.0, 0.25), (1.10, 0.0, 0.44), 0.11, STEEL, (186, 190, 194), sides=9)  # bandana pail
        wm.rod((1.10, 0.0, 0.42), (1.10, 0.0, 0.50), 0.095, PLAID_RED, (255, 255, 255), sides=8)
        boot_pair(wm, -1.08, 0.02, 0.25, col_boot=TAN, tall=0.24)
    else:
        folded_stack(wm, -0.62, 0.0, 0.44, w=0.32, d=0.24, layers=4, tex=PLAID_RED, cols=((255, 255, 255), (235, 225, 215)))
        folded_stack(wm, -0.02, 0.0, 0.25, w=0.32, d=0.24, layers=4, tex=PLAID_GRN, cols=((255, 255, 255), (230, 238, 226)))
        cowboy_hat(wm, 0.62, 0.02, 0.52, col_hat=(118, 92, 68), band=KHAKI)
        boot_pair(wm, 1.08, 0.02, 0.25, col_boot=(68, 52, 42), tall=0.24)
        wm.rod((-1.08, 0.02, 0.25), (-1.08, 0.02, 0.34), 0.13, PAINT, (196, 174, 132), sides=10)  # coiled rope
    wm.solid((-half, -0.32, 0), (half, 0.32, 0.25))
    ws.occupies((-half, -0.32, 0), (half, 0.32, 0.72))
    wm.make()

# ---------------------------------------------------------------------------------------------------- central oak checkout counter
# Centered at x = +0.45, y = -0.55, facing west (-x) toward the front door!
# Width 2.70 m (y = -1.90 .. +0.80): leaves 1.24 m passage south to fitting room, 1.30 m north to stockroom archway!
CTR_X, CTR_Y = 0.45, -0.55
cs = sets.Set(p, 'checkout counter', (CTR_X, CTR_Y, F), 180, 20)
cm = cs.mesh
cm.box((-1.35, -0.36, 0.0), (1.35, 0.36, 0.88), OAK_T, (206, 170, 126))
cm.box((-1.36, -0.37, 0.0), (1.36, -0.35, 0.10), PAINT, SAGE_DARK)
for u in (-0.98, -0.34, 0.30, 0.96):
    cm.box((u - 0.26, -0.375, 0.16), (u + 0.26, -0.355, 0.80), WAINSCOT, (218, 228, 216))
cm.box((-1.39, -0.40, 0.88), (1.39, 0.40, 0.93), OAK_T, (226, 196, 152))
# Brass bell
cm.rod((-0.18, -0.18, 0.93), (-0.18, -0.18, 0.985), 0.048, STEEL, (214, 178, 86), sides=10)
cm.rod((-0.18, -0.18, 0.985), (-0.18, -0.18, 1.00), 0.014, STEEL, (226, 194, 98), sides=6)
# Kraft paper shopping bags stack
for i in range(3):
    cm.box((-0.92 + i * 0.015, -0.22, 0.93 + i * 0.025), (-0.64 + i * 0.015, 0.06, 0.953 + i * 0.025), PAINT, (198, 172, 132))
# Bandana display box
cm.box((0.68, -0.24, 0.93), (1.16, 0.08, 1.00), OAK_T, (186, 146, 102))
for bx, col_b in ((0.78, PLAID_RED), (0.92, PLAID_BLU), (1.06, PLAID_GRN)):
    cm.rod((bx, -0.08, 1.00), (bx, -0.08, 1.05), 0.055, col_b, (255, 255, 255), sides=7)
# Small counter sign (our ONE small joke!)
cm.box((0.10, -0.31, 0.93), (0.48, -0.285, 1.12), PAINT, SAGE_DARK,
       faces={'y': dict(texture='ll_tip', colour=(255, 255, 255), fit=True)})
# Vintage tabletop radio (K-Rose proposed in report!)
cm.box((-1.24, -0.22, 0.93), (-0.98, -0.06, 1.10), OAK_T, (132, 92, 58))
cm.box((-1.22, -0.23, 0.955), (-1.08, -0.22, 1.075), PAINT, (214, 198, 162))   # speaker grille
cm.box((-1.06, -0.23, 1.03), (-1.00, -0.22, 1.065), PAINT, (42, 48, 44))       # dial window
cm.rod((-1.03, -0.22, 0.98), (-1.03, -0.24, 0.98), 0.014, STEEL, (206, 184, 118), sides=7)
cm.rod((-1.20, -0.10, 1.10), (-1.14, -0.08, 1.28), 0.004, STEEL, (204, 208, 212), sides=4)

cs.mesh.solid((-1.39, -0.40, 0), (1.39, 0.40, 0.93))
cs.occupies((-1.39, -0.40, 0), (1.39, 0.40, 1.28))
cs.mesh.make()

# Vintage till (2369 keys at +y -> facing 180 turns keys to +x east / clerk!)
prop(2369, CTR_X + 0.05, CTR_Y + 0.16, 180, z=F + 0.93, collide=False)

# K-Rose tabletop radio (proposed in report; PalominoShopFlat already uses CSR 103.9!)
music.add(p, 'radio', (CTR_X - 0.16, CTR_Y - 1.11, F + 1.02), 'K-Rose', hours=(8, 18), volume=0.4, reach=12)

# Behind-counter boot-box & belt display wall (XP - 0.07 = 2.28)
bwall = sets.Set(p, 'behind counter shelves', (XP - 0.07, -0.55, F), 180, 22)
bm = bwall.mesh
open_bookcase(bm, 1.55, 0.36, 2.02, (0.42, 0.86, 1.30, 1.72))
# Neat stacked kraft & sage boot boxes (visibly sitting inside open shelves!)
for row_i, sz in enumerate((0.03, 0.45, 0.89, 1.33)):
    for bx in (-1.22, -0.72, -0.22, 0.28, 0.78, 1.24):
        c = (196, 168, 130) if (int(bx * 10) + row_i) % 2 == 0 else (112, 138, 118)
        bm.box((bx - 0.16, -0.32, sz), (bx + 0.16, -0.05, sz + 0.17), PAINT, c, skip='z')
        if (int(bx * 10) + row_i) % 3 != 0:
            bm.box((bx - 0.15, -0.31, sz + 0.17), (bx + 0.15, -0.05, sz + 0.33), PAINT, (186, 152, 112), skip='z')
for hx in (-1.05, -0.35, 0.35, 1.05):
    cowboy_hat(bm, hx, -0.18, 1.75, col_hat=((216, 190, 142), (118, 86, 62), (76, 86, 102), (176, 136, 92))[int((hx + 1.5) * 1.3) % 4])
bm.solid((-1.55, -0.36, 0), (1.55, 0, 2.02))
bwall.occupies((-1.55, -0.36, 0), (1.55, 0, 2.02))
bm.make()

# ---------------------------------------------------------------------------------------------------- central display tables
def display_table(cx, cy, kind, seed):
    ts = sets.Set(p, 'display table ' + kind, (cx, cy, F), 270, seed)
    tm = ts.mesh
    tm.box((-0.85, -0.43, 0.72), (0.85, 0.43, 0.78), OAK_T, (224, 194, 150))
    tm.box((-0.80, -0.38, 0.22), (0.80, 0.38, 0.26), OAK_T, (198, 162, 118))
    for lx in (-0.79, 0.73):
        for ly in (-0.37, 0.31):
            tm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.72), PAINT, OAK_DARK)
    if kind == 'denim':
        folded_stack(tm, -0.52, -0.16, 0.78, 0.32, 0.26, 5, PAINT, (DENIM, DENIM_LT))
        folded_stack(tm, -0.52, 0.18, 0.78, 0.32, 0.26, 4, PAINT, ((44, 62, 92), DENIM))
        folded_stack(tm, -0.06, -0.16, 0.78, 0.30, 0.25, 4, PAINT, (KHAKI, (158, 138, 102)))
        folded_stack(tm, -0.06, 0.18, 0.78, 0.30, 0.25, 5, PAINT, ((102, 134, 168), (192, 206, 218)))
        folded_stack(tm, 0.42, 0.0, 0.78, 0.34, 0.28, 3, PAINT, (DENIM, (68, 92, 128)))
        # Tin bandana pail + extra stacks on lower shelf
        tm.rod((0.68, -0.22, 0.78), (0.68, -0.22, 0.94), 0.10, STEEL, (190, 194, 198), sides=9)
        tm.rod((0.68, -0.22, 0.92), (0.68, -0.22, 0.99), 0.088, PLAID_BLU, (255, 255, 255), sides=8)
        for sx in (-0.48, 0.0, 0.48):
            folded_stack(tm, sx, 0.0, 0.26, 0.34, 0.28, 4, PAINT, (DENIM, DENIM_LT, KHAKI))
    else:
        folded_stack(tm, -0.52, -0.16, 0.78, 0.32, 0.25, 4, PLAID_RED, ((255, 255, 255), (235, 224, 216)))
        folded_stack(tm, -0.52, 0.18, 0.78, 0.32, 0.25, 4, PLAID_GRN, ((255, 255, 255), (230, 238, 226)))
        folded_stack(tm, -0.06, -0.16, 0.78, 0.32, 0.25, 5, PLAID_BLU, ((255, 255, 255), (222, 228, 236)))
        folded_stack(tm, -0.06, 0.18, 0.78, 0.32, 0.25, 4, PAINT, ((168, 128, 82), (144, 108, 68)))
        folded_stack(tm, 0.44, 0.0, 0.78, 0.32, 0.26, 3, PAINT, (BARN, (124, 88, 62)))
        # Canvas work gloves neatly paired
        tm.box((0.62, -0.26, 0.78), (0.78, -0.06, 0.83), PAINT, (214, 192, 138))
        for sx in (-0.48, 0.0, 0.48):
            folded_stack(tm, sx, 0.0, 0.26, 0.34, 0.28, 4, PLAID_RED if sx < 0 else PLAID_GRN, ((255, 255, 255),))
    tm.solid((-0.85, -0.43, 0), (0.85, 0.43, 1.02))
    ts.occupies((-0.85, -0.43, 0), (0.85, 0.43, 1.02))
    tm.make()


display_table(-2.35, 1.45, 'denim', 30)
display_table(-2.35, -1.45, 'flannel', 31)

# ---------------------------------------------------------------------------------------------------- clothing racks (full height!)
def clothing_rack(cx, cy, palette, seed):
    rs = sets.Set(p, 'clothing rack', (cx, cy, F), 270, seed)
    rm = rs.mesh
    # Oak base feet & dark iron-pipe frame
    rm.box((-1.02, -0.24, 0.0), (1.02, 0.24, 0.06), OAK_T, (182, 146, 102))
    for rx in (-0.94, 0.94):
        rm.rod((rx, 0.0, 0.06), (rx, 0.0, 1.56), 0.022, STEEL, (54, 58, 62), sides=7)
    rm.rod((-0.94, 0.0, 1.56), (0.94, 0.0, 1.56), 0.020, STEEL, (192, 196, 200), sides=7)
    # 9 hanging garments along the rail (crisp & roomy)
    for i, gx in enumerate(np.linspace(-0.76, 0.76, 9)):
        tex, col_g, length = palette[i % len(palette)]
        hanging_garment(rm, gx, 0.0, 1.56, col_g, tex=tex, length=length, wide=0.44)
    rm.solid((-1.02, -0.24, 0), (1.02, 0.24, 1.56))
    rs.occupies((-1.02, -0.24, 0), (1.02, 0.24, 1.62))
    rm.make()


clothing_rack(-2.55, 3.35, [
    (PAINT, DENIM, 0.72), (PAINT, DENIM_LT, 0.68), (PLAID_BLU, (255, 255, 255), 0.66),
    (PAINT, (184, 160, 122), 0.74), (PLAID_GRN, (255, 255, 255), 0.66), (PAINT, (64, 92, 74), 0.78),
], 35)
clothing_rack(-2.55, -3.35, [
    (PLAID_RED, (255, 255, 255), 0.68), (PAINT, (148, 108, 68), 0.74), (PLAID_GRN, (255, 255, 255), 0.72),
    (PAINT, BARN, 0.68), (PAINT, (74, 96, 126), 0.76), (PLAID_RED, (240, 232, 224), 0.70),
], 36)

# ---------------------------------------------------------------------------------------------------- north wall: boot department & bench
bs = sets.Set(p, 'boot wall', (-0.80, Y1, F), 270, 40)
bm = bs.mesh
open_bookcase(bm, 2.20, 0.38, 2.02, (0.42, 0.86, 1.30, 1.72))
boot_cols = (LEATHER, TAN, (54, 42, 36), (134, 78, 48), (118, 92, 66))
for row_i, sz in enumerate((0.03, 0.45, 0.89, 1.33)):
    for bi, bx in enumerate(np.linspace(-1.82, 1.82, 8)):
        c = boot_cols[(bi + row_i) % len(boot_cols)]
        boot_pair(bm, bx, -0.19, sz, col_boot=c, tall=0.25 if row_i % 2 == 0 else 0.21)
for bi, bx in enumerate(np.linspace(-1.75, 1.75, 7)):
    bm.rod((bx, -0.18, 1.75), (bx, -0.18, 1.84), 0.055, PAINT, (218, 190, 118) if bi % 2 == 0 else BARN, sides=6)  # saddle soap tins
bm.solid((-2.20, -0.38, 0), (2.20, 0, 2.02))
bs.occupies((-2.20, -0.38, 0), (2.20, 0, 2.02))
bm.make()

# Boot-fitting bench with sage cushion & woven runner rug
bench = sets.Set(p, 'boot bench', (-0.80, 5.05, F), 90, 41)
bnm = bench.mesh
bnm.box((-0.90, -0.22, 0.40), (0.90, 0.22, 0.46), OAK_T, (206, 170, 126))
bnm.box((-0.88, -0.20, 0.46), (0.88, 0.20, 0.52), PAINT, SAGE)
for lx in (-0.82, 0.76):
    bnm.box((lx, -0.20, 0.0), (lx + 0.06, 0.20, 0.40), PAINT, OAK_DARK)
# Small wooden boot-jack beside bench
bnm.box((1.05, -0.06, 0.0), (1.19, 0.22, 0.025), OAK_T, (176, 138, 94))
bnm.box((1.05, 0.08, 0.025), (1.19, 0.14, 0.08), OAK_T, (176, 138, 94))
bnm.solid((-0.90, -0.22, 0), (0.90, 0.22, 0.52))
bench.occupies((-0.90, -0.22, 0), (0.90, 0.22, 0.54))
bnm.make()

# Clean woven runner rug under boot bench
rugs = sets.Set(p, 'rugs', (0, 0, 0), 270, 42)
rugs.mesh.face([(-2.05, 4.55, F + 0.005), (0.45, 4.55, F + 0.005),
                (0.45, 5.82, F + 0.005), (-2.05, 5.82, F + 0.005)],
               (0, 0, 1), RUG_T, fit=True)
rugs.mesh.face([(-5.16, DOOR_W_C - 0.58, F + 0.005), (-4.28, DOOR_W_C - 0.58, F + 0.005),
                (-4.28, DOOR_W_C + 0.58, F + 0.005), (-5.16, DOOR_W_C + 0.58, F + 0.005)],
               (0, 0, 1), MAT_T, fit=True)
rugs.mesh.make()

# Full-length oak mirror beside boot wall (east corner of north wall)
def wall_mirror(cx, cy, facing, w=0.68, h=1.58, z0=0.22):
    ms = sets.Set(p, 'mirror', (cx, cy, F), facing, 43)
    mm = ms.mesh
    mm.box((-w / 2 - 0.04, -0.04, z0 - 0.04), (w / 2 + 0.04, -0.01, z0 + h + 0.04), OAK_T, (186, 146, 98))
    mm.face([(-w / 2, -0.042, z0), (w / 2, -0.042, z0), (w / 2, -0.042, z0 + h), (-w / 2, -0.042, z0 + h)],
            (0, -1, 0), STEEL, (204, 224, 232), light=1.22)
    mm.make()

wall_mirror(1.76, Y1 - 0.01, 270)

# ---------------------------------------------------------------------------------------------------- south wall: hats, belts & fitting room
hs = sets.Set(p, 'hat wall', (-2.60, Y0, F), 90, 45)
hm = hs.mesh
open_bookcase(hm, 1.80, 0.38, 2.02, (0.44, 0.90, 1.36, 1.74))
hat_cols = ((222, 196, 148), (118, 86, 62), (76, 86, 102), (168, 122, 78), (232, 224, 204))
for row_i, sz in enumerate((0.93, 1.39)):
    for hi, hx in enumerate(np.linspace(-1.42, 1.42, 6)):
        cowboy_hat(hm, hx, -0.20, sz, col_hat=hat_cols[(hi + row_i) % len(hat_cols)], band=BARN if hi % 2 else SAGE_DARK)
# Folded aprons & coiled ropes on lower shelves
for hx in (-1.28, -0.64, 0.0, 0.64, 1.28):
    if int(hx * 10) % 2 == 0:
        folded_stack(hm, hx, -0.20, 0.47, 0.30, 0.24, 3, PAINT, (DENIM, KHAKI, SAGE))
    else:
        hm.rod((hx, -0.20, 0.47), (hx, -0.20, 0.56), 0.13, PAINT, (198, 174, 128), sides=7)
for hx in (-1.18, -0.38, 0.42, 1.18):
    hm.box((hx - 0.16, -0.32, 0.03), (hx + 0.16, -0.05, 0.32), PAINT, (192, 164, 124), skip='z')  # hat boxes
hm.solid((-1.80, -0.38, 0), (1.80, 0, 2.02))
hs.occupies((-1.80, -0.38, 0), (1.80, 0, 2.02))
hm.make()

# Two-stall curtained fitting room in SE corner of sales floor (x = +0.48..+2.28, y = -6.24..-3.14)
fs = sets.Set(p, 'fitting room', (0, 0, 0), 270, 48)
fm = fs.mesh
# North outer wall & center divider (openings on west x = +0.48 face)
fm.box((0.48, -3.22, F), (XP - 0.07, -3.14, H), PAINT, (242, 236, 220), solid=True)
fm.box((0.48, -4.73, F), (XP - 0.07, -4.65, 2.24), PAINT, (236, 230, 214), solid=True)
# Header fascia above both curtain stalls
fm.box((0.44, -6.24, 2.16), (0.56, -3.14, 2.38), OAK_T, (196, 158, 112), solid=True)
# Brass curtain rods & partially drawn sage-green privacy curtains (so interior stool is visible!)
for ry0, ry1 in ((-6.18, -4.74), (-4.64, -3.22)):
    fm.rod((0.50, ry0, 2.14), (0.50, ry1, 2.14), 0.015, STEEL, (206, 174, 96), sides=6)
    # Left & right gathered curtain panels leaving center walkable opening
    fm.box((0.48, ry0, F + 0.06), (0.52, ry0 + 0.34, 2.13), PAINT, SAGE, solid=True)
    fm.box((0.48, ry1 - 0.34, F + 0.06), (0.52, ry1, 2.13), PAINT, SAGE, solid=True)
# Wooden stools & coat hooks inside both stalls
for sy in (-5.48, -3.94):
    fm.rod((1.88, sy, F + 0.44), (1.88, sy, F + 0.48), 0.17, OAK_T, (206, 170, 126), sides=10)
    for dx in (-0.11, 0.11):
        for dy in (-0.11, 0.11):
            fm.rod((1.88 + dx, sy + dy, F), (1.88 + dx, sy + dy, F + 0.44), 0.02, PAINT, OAK_DARK, sides=5)
    fm.solid((1.70, sy - 0.18, F), (2.06, sy + 0.18, F + 0.48))
    for hz in (1.56,):
        for dy in (-0.18, 0.0, 0.18):
            fm.box((2.22, sy + dy - 0.02, hz), (2.28, sy + dy + 0.02, hz + 0.05), STEEL, (196, 166, 92))
fm.make()
# Mirror on the north outer wall of the fitting room facing the sales floor!
wall_mirror(1.38, -3.14, 90, w=0.66, h=1.56, z0=0.22)

# Shopping basket stack near front entrance
prop(2365, -4.75, 1.88, 0)

# ---------------------------------------------------------------------------------------------------- back stockroom & receiving
# Stock shelves along north wall (solid wall, away from east high window!)
sets.shelves(p, (4.30, Y1, F), 270, units=3, levels=4, height=2.05, goods=('parcels', 'paper'),
             frame=STEEL, colour=(118, 124, 128), seed=50)

# Low packing/shipping bench under high east window (height 0.86 m << sill 1.695!, clear of north shelves free space!)
pb = sets.Set(p, 'packing bench', (X1, 3.70, F), 180, 52)
pbm = pb.mesh
pbm.box((-0.85, -0.64, 0.82), (0.85, -0.02, 0.87), OAK_T, (206, 174, 132))
pbm.box((-0.80, -0.58, 0.18), (0.80, -0.06, 0.22), PAINT, (124, 128, 132))
for lx in (-0.78, 0.72):
    for ly in (-0.58, -0.08):
        pbm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.82), STEEL, (82, 86, 90))
pbm.box((-0.66, -0.48, 0.87), (-0.26, -0.14, 1.15), 'chipboard_256128', (224, 206, 178))
pbm.box((-0.18, -0.44, 0.87), (0.18, -0.16, 1.08), 'chipboard_256128', (214, 196, 166))
pbm.box((0.28, -0.44, 0.87), (0.56, -0.20, 0.91), STEEL, (164, 168, 172))         # postal scale
pbm.box((0.62, -0.42, 0.87), (0.76, -0.18, 0.96), PAINT, (84, 108, 128))         # tape dispenser
pbm.solid((-0.85, -0.64, 0), (0.85, 0, 0.87))
pb.occupies((-0.85, -0.64, 0), (0.85, 0, 1.18))
pbm.make()

# Delivery boxes, trolley & fire extinguisher (well spaced, zero overlap!)
prop(1220, 5.65, -1.28, 0, z=F + 0.34, drop_first=False)
prop(1230, 5.65, -1.28, 0, z=F + 1.08, drop_first=False)
prop(1220, 4.72, -1.28, 15, z=F + 0.34, drop_first=False)
prop(2994, 3.08, 3.60, 0, z=F + 0.50)
prop(2690, 6.06, 0.96, 180, z=F + 0.36)

# ---------------------------------------------------------------------------------------------------- owner's office & coffee corner
# Wood desk with 1992 CRT + phone (2008 screen is at local -y -> facing=270 points screen SOUTH toward owner!)
prop(2008, 4.65, -4.15, 270)
prop(1715, 4.65, -5.42, 90, collide=False)   # swivel chair (front -y -> facing=90 points NORTH straight at screen!)
_ch = sets.Set(p, 'chair solid', (4.65, -5.42, F), 90, 55)
_ch.mesh.solid((-0.34, -0.35, 0), (0.34, 0.35, 0.95))
_ch.occupies((-0.34, -0.35, 0), (0.34, 0.35, 0.95))
_ch.mesh.make()
prop(2065, 5.88, -2.85, 90)                  # filing cabinet against east wall
prop(2192, 5.88, -2.85, 180, z=F + 1.42, collide=False)   # white desk fan on filing cabinet

# Clean oak office bookshelf against west wall (zero origin offset, matches shop furniture!)
ob = sets.Set(p, 'office bookshelf', (XP + 0.07, -4.00, F), 0, 56)
obm = ob.mesh
open_bookcase(obm, 0.72, 0.34, 1.88, (0.42, 0.84, 1.26, 1.62), back_col=(168, 128, 86), shelf_col=(186, 146, 102))
binder_cols = (BARN, SAGE_DARK, DENIM, (148, 112, 68), (82, 86, 92))
for row_i, sz in enumerate((0.03, 0.45, 0.87, 1.29)):
    for bi, bx in enumerate(np.linspace(-0.56, 0.50, 7)):
        obm.box((bx - 0.055, -0.28, sz), (bx + 0.055, -0.04, sz + 0.28), PAINT, binder_cols[(bi + row_i) % len(binder_cols)], skip='z')
obm.solid((-0.72, -0.34, 0), (0.72, 0, 1.88))
ob.occupies((-0.72, -0.34, 0), (0.72, 0, 1.88))
obm.make()

# Small office coffee table in SW corner
ct = sets.Set(p, 'coffee corner', (3.05, -5.78, F), 90, 58)
ctm = ct.mesh
ctm.box((-0.42, -0.26, 0.72), (0.42, 0.26, 0.76), OAK_T, (206, 170, 126))
for lx in (-0.36, 0.30):
    for ly in (-0.20, 0.14):
        ctm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.72), PAINT, OAK_DARK)
ctm.rod((-0.18, 0.0, 0.76), (-0.18, 0.0, 0.94), 0.075, STEEL, (192, 196, 200), sides=9)  # kettle
ctm.rod((0.18, 0.02, 0.76), (0.18, 0.02, 0.88), 0.055, PAINT, BARN, sides=8)             # coffee tin
ctm.solid((-0.42, -0.26, 0), (0.42, 0.26, 0.76))
ct.occupies((-0.42, -0.26, 0), (0.42, 0.26, 0.96))
ctm.make()
sets.cup(p, (2.94, -5.66, F + 0.76), 0, CREAM, mug=True, seed=59)

# ---------------------------------------------------------------------------------------------------- signs, real photos, maps & lamps
def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


hang(XP - 0.075, -0.55, 2.38, 180, 'll_banner', 2.40, 0.58, 'banner')
hang(-0.80, Y1 - 0.005, 2.38, 270, 'll_boots', 2.00, 0.48, 'boots')
hang(-2.60, Y0 + 0.005, 2.38, 90, 'll_hats', 2.00, 0.48, 'hats')
hang(0.43, -4.69, 2.27, 180, 'll_fitting', 0.68, 0.24, 'fitting')
hang(XP - 0.075, 1.60, 2.38, 180, 'll_stock', 0.76, 0.26, 'stock')
hang(3.80, YO + 0.075, 2.32, 90, 'll_office', 0.56, 0.22, 'office')
hang(-5.68, 1.24, 1.62, 130, 'll_hours', 0.40, 0.40, 'hours')
hang(-5.68, -1.24, 1.62, 50, 'll_notice', 0.42, 0.42, 'notice', tilt=-2)
hang(XP - 0.075, 3.05, 1.62, 180, CAL_T, 0.50, 0.50, 'calendar')

# Real framed photos & Red County map from the game
sets.picture(p, (XP - 0.07, 4.45, F), 180,
             image=pictures.photo((2230, -35, 30), (2258, -55, 31), (512, 384), old=True),
             width=0.92, height=0.68, z=1.68, mount=0.035, frame=OAK_DARK)
sets.picture(p, (X1, -4.25, F), 180,
             image=pictures.state_map((1800, -400), (2800, 400), (512, 384)),
             width=1.08, height=0.80, z=1.72, mount=0.035, frame=WALNUT)

# Warm pendant shade lamps across all rooms
sets.ceiling_lamps(p, (-2.60, 0.0, F), 270, H - F, rows=3, columns=2, spacing=(3.1, 3.6), style='shade', colour=(255, 240, 206))
sets.ceiling_lamps(p, (4.35, 2.15, F), 270, H - F, rows=2, columns=1, spacing=(2.6, 3.4), style='shade', colour=(255, 236, 198))
sets.ceiling_lamps(p, (4.35, -4.05, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='shade', colour=(255, 238, 202))

# ---------------------------------------------------------------------------------------------------- people (3 locals)
CLERK = (1.30, -0.55)
PAY = (-0.52, -0.55)
NODES = [
    (-7.20, DOOR_W_C), (-4.20, DOOR_W_C), (-3.85, 0.0), (-0.52, -0.55),
    (-0.52, 1.45), (-0.52, -2.55), (-4.15, 2.55), (-4.15, -2.55),
]
LINKS = '1-2,2-3,3-4,4-5,4-6,3-7,3-8'
EXITS = [(-9.00, -10.5), (-9.00, 10.5)]
SPOTS = [(4, 0), (5, 90), (6, 270), (7, 180)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, -0.4), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.LaserShopPalomino]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.LaserShopPalomino]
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
''' % (box, ANGLE % 360, node(-1.0, 0.0), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

CROWD = [
    (158, (-0.80, 5.48), 90, 'COP_AMBIENT, Coplook_loop'),          # local rancher inspecting boots
    (193, (-2.35, -2.42), 270, 'COP_AMBIENT, Copbrowse_loop'),      # shopper browsing flannel shirts
]
p.ini += '\n[Crowd.LaserShopPalomino]\nRadius=45\nCenter=%s\n' % node(-1.0, 0.0) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-7.80, DOOR_W_C, 0.4)
p.opening((-5.492, DOOR_W[0], F), (XV, DOOR_W[1], DOOR_W[2]), axis=0)
p.opening((X1, DOOR_E[0], F), (6.508, DOOR_E[1], DOOR_E[2]), axis=0)
p.opening((-6.492, SOUTH_WIN[0], SILL_F), (X0, SOUTH_WIN[1], HEAD_F), axis=0)
p.opening((-6.492, NORTH_WIN[0], SILL_F), (X0, NORTH_WIN[1], HEAD_F), axis=0)
p.opening((X1, BACK_WIN[0], SILL_E), (6.508, BACK_WIN[1], HEAD_E), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (-4.20, DOOR_W_C),
    'back door inside': (5.35, DOOR_E_C),
    'alley outside': (7.60, DOOR_E_C),
    'checkout counter': PAY,
    'behind counter': CLERK,
    'denim table': (-1.10, 1.45),
    'flannel table': (-1.10, -1.45),
    'north rack': (-1.10, 3.35),
    'south rack': (-1.10, -3.35),
    'boot wall': (-0.80, 4.35),
    'hat wall': (-2.60, -5.20),
    'fitting room': (-0.30, -4.69),
    'stockroom': (3.55, 1.60),
    'packing bench': (4.55, 4.25),
    'office door': (3.80, -0.95),
    'owner office': (3.80, -3.10),
}.items()}

EYES = [local(*q) for q in (
    (-4.20, DOOR_W_C, 1.62), (5.35, DOOR_E_C, 1.62), (-0.52, -0.55, 1.62), (-0.52, 1.60, 1.62),
    (-0.80, 4.35, 1.62), (-2.60, -4.80, 1.62), (-4.0, 2.5, 1.62), (-4.0, -2.5, 1.62),
    (1.30, -0.55, 1.62), (3.55, 1.60, 1.62), (4.30, 4.0, 1.62), (3.80, -3.0, 1.62),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-19.5, 0.0, 2.4), (-6.2, 0.0, 2.1), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, 0.0, 21.0), (0.0, 0.03, 0.0), (1280, 800), 50, cut=B.position[2] + 2.65)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-4.85, -0.45, 1.68), (1.20, 0.25, 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((0.05, 5.20, 1.68), (-2.40, -3.40, 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    backroom = look((3.00, 1.60, 1.68), (5.50, 3.80, 1.15), (1280, 800), 80)
    backroom.save(os.path.join(folder, 'backroom.png'))
    office = look((3.10, -2.55, 1.68), (4.80, -5.00, 1.05), (1280, 800), 80)
    office.save(os.path.join(folder, 'office.png'))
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
