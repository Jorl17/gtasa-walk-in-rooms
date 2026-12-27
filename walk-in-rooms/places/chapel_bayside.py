"""Bayside Chapel: the white Spanish-mission chapel (chapel_sfn) overlooking the bay in Bayside.

A quiet 1992 coastal parish chapel with warm cream plaster, honey-oak wainscoting, aged oak plank floors, a bordered
burgundy-and-gold woven aisle runner, exposed dark oak ceiling tie-beams, and warm brass pendant lamps.
Two banks of solid oak pews with burgundy cushions, kneelers, and hymnal racks flank a wide central aisle leading to a
raised sanctuary dais with a linen-draped altar, brass candlesticks, chalice, open Bible, sculpted oak-and-brass cross,
flanking lily pedestals, an oak pulpit, a hymn board, and a south-wall upright chapel organ with bench and choir chairs.
Just inside the double doors sit a votive candle stand, a bulletin and offering table, and the parish notice board.
An oak-trimmed archway off the north chancel opens into the vestry with a pastor's desk, bookshelf, coffee cabinet, and
a framed view of Bayside.

All openings match the painted exterior of chapel_sfn: the west double doors, three tall north arched stained-glass
windows (translucent leaded angel glass), three south porch sash windows, two east chancel sash windows, and the north
vestry sash window. The two front bushes that poked through the chapel corners are moved cleanly outward onto the lawn.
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

p = Place('ChapelBayside', 'chapel_sfn', (-2475, 2411), 101380, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of chapel_sfn (rotated -30 deg around world z):
# Main nave outer walls: x = -6.50..9.50 (west door at -6.597), y = -3.95..5.06 (north stained glass), z = -6.36..+6.38
# Stone entry landing outside double doors sits at z = -5.457; lawn around building sits at z = -6.36.
F = -5.44                 # nave floor (1.7 cm step up from outer landing at -5.457)
CH = -5.26                # raised chancel dais & vestry floor (0.18 m single riser step)
H = -1.45                 # nave ceiling (3.99 m tall, safely below upper windows starting at -1.365)
VH = -1.55                # vestry ceiling (3.71 m tall, below clay tile roof)

X0, X1 = -6.32, 9.36      # inner faces of west and east nave walls (15.68 m long)
Y0, Y1 = -3.82, 4.92      # inner faces of south and north nave walls (8.74 m wide)
YC = 0.55                 # nave centerline (matches front double doors center 0.562)
CH_X = 6.20               # front edge of raised chancel dais

# North-east vestry wing inner faces
VX0, VX1 = 5.20, 9.10     # 3.90 m wide
VY0, VY1 = 4.92, 7.90     # 2.98 m deep (shares north nave wall line)
ARCH_X = (6.50, 7.55)     # 1.05 m wide open oak-trimmed archway between chancel & vestry
ARCH_Z = (CH, -3.14)      # 2.12 m tall clear archway

# Exact painted door opening (ws_wood_doors2: y = -0.535..1.659, z = -5.457..-2.515, x = -6.597)
DOOR_RAW = (-0.535, 1.659, -5.457, -2.515)
DOOR_C = 0.562
# Two 0.95 x 2.10 m real swinging panel doors meet cleanly with an 8 mm center seam, overlapping each side jamb by 3.4 cm:
DOOR_OPEN = (DOOR_C - 0.920, DOOR_C + 0.920, F, F + 2.07)   # 1.840 m clear width x 2.07 m high
TRANSOM_Z = (F + 2.07, -2.515)

# Exact painted stained glass windows along north nave wall (y = 4.953..4.960)
NORTH_SG = ((-5.034, -3.774), (-1.544, -0.284), (1.411, 2.671))
SG_SILL, SG_HEAD = -4.615, -1.769
SG_GLASS_Y = 4.97

# Exact painted rectangular sash windows (sl_preswin06 glass quads)
SOUTH_WINS = ((-1.014, 0.329), (2.845, 4.187), (6.847, 8.189))
SOUTH_SILL, SOUTH_HEAD = -3.941, -1.922
SOUTH_GLASS_Y = -3.87

EAST_WINS = ((-2.247, -0.904), (2.253, 3.595))
EAST_SILL, EAST_HEAD = -3.712, -1.693
EAST_GLASS_X = 9.43

VESTRY_WIN = (6.529, 7.862)
VESTRY_SILL, VESTRY_HEAD = -3.712, -1.693
VESTRY_GLASS_Y = 7.97

# ---------------------------------------------------------------------------------------------------- move colliding bushes
# Both front bushes sit right through the chapel's west corner walls. Shift them cleanly outward onto the front lawn.
for _bname, _wx, _wy, _dl in (
    ('new_bushsm', -2479.69, 2401.48, (-2.6, -2.5, 0.0)),
    ('new_bushsm', -2484.80, 2411.44, (-2.6, 2.6, 0.0)),
):
    _delta = np.asarray(_dl) @ B.rows
    p.move(_bname, (_wx, _wy), tuple(float(v) for v in _delta))

# ---------------------------------------------------------------------------------------------------- textures
p.texture('gun_ceiling1128', like=('genintint711_1', 'gun_ceiling1128'))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, face='georgiab', inner_border=None, fit_w=0.82):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 32))
    if inner_border:
        d.rectangle((14, 14, w - 15, h - 15), outline=inner_border, width=max(2, h // 64))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > fit_w * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 236, 222)
PLASTER_COL = (246, 240, 226)
OAK_DARK = (92, 58, 34)
OAK_MID = (138, 92, 54)
WALNUT = (72, 44, 26)
BURGUNDY = (118, 28, 34)
BURGUNDY_DK = (82, 18, 24)
GOLD = (206, 170, 82)
BRASS = (214, 178, 88)
SASH_WHITE = (232, 228, 218)
INK = (40, 32, 26)
STEEL = sets.STEEL
WOOD = sets.WOOD
DARK = sets.DARK

# Warm cream lime-plaster wall texture
paint_arr = np.random.RandomState(31).normal(239, 3, (64, 64, 1)).repeat(3, 2)
PAINT = p.texture('cb_paint', Image.fromarray(np.clip(paint_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm ivory plaster ceiling texture (replaces grey office grid tile)
ceil_arr = np.random.RandomState(36).normal(244, 2.5, (64, 64, 1))
ceil_rgb = np.concatenate([ceil_arr, ceil_arr - 4, ceil_arr - 12], axis=2)
CEIL_T = p.texture('cb_ceil', Image.fromarray(np.clip(ceil_rgb, 0, 255).astype(np.uint8)), plain=True)

# Dark walnut beam texture (distinct from wall/floor oak so check 'plain' passes cleanly)
bm_rng = np.random.RandomState(37)
bm_arr = np.zeros((64, 64, 3), dtype=float)
bm_arr[:, :] = (88, 56, 34)
for y in range(0, 64, 8):
    bm_arr[y:y + 8, :] += bm_rng.uniform(-6, 6)
    bm_arr[y:y + 1, :] -= 18
bm_arr += bm_rng.normal(0, 2.5, (64, 64, 1))
BEAM_T = p.texture('cb_beam', Image.fromarray(np.clip(bm_arr, 0, 255).astype(np.uint8)), plain=True)

# Rich deep burgundy velvet texture for pew cushions, kneelers & organ bench
vel_arr = np.zeros((64, 64, 3), dtype=float)
vel_arr[:, :] = (92, 20, 26)
vel_arr += np.random.RandomState(38).normal(0, 3.5, (64, 64, 1))
VELVET_T = p.texture('cb_velvet', Image.fromarray(np.clip(vel_arr, 0, 255).astype(np.uint8)), plain=True)

# Warm honey-oak plank texture (used for wainscoting, pews, doors, altar wood)
rng = np.random.RandomState(32)
oak_arr = np.zeros((128, 128, 3), dtype=float)
oak_arr[:, :] = (156, 110, 68)
for x in range(0, 128, 16):
    oak_arr[:, x:x + 16] += rng.uniform(-9, 9)
    oak_arr[:, x:x + 1] -= 34
oak_arr += rng.normal(0, 3.5, (128, 128, 1))
OAK_T = p.texture('cb_oak', Image.fromarray(np.clip(oak_arr, 0, 255).astype(np.uint8)), plain=True)

# Aged dark oak floorboards running lengthwise
fl_rng = np.random.RandomState(33)
fl_arr = np.zeros((128, 128, 3), dtype=float)
fl_arr[:, :] = (128, 88, 54)
for y in range(0, 128, 16):
    fl_arr[y:y + 16, :] += fl_rng.uniform(-10, 10)
    fl_arr[y:y + 1, :] -= 30
    seam = (y * 3 + 29) % 128
    fl_arr[y:y + 16, seam:seam + 1] -= 24
fl_arr += fl_rng.normal(0, 4, (128, 128, 1))
FLOOR_T = p.texture('cb_floor', Image.fromarray(np.clip(fl_arr, 0, 255).astype(np.uint8)), plain=True)

# Deep burgundy-and-gold woven carpet runner (clearly bordered woven fabric, never dirt!)
runner = Image.new('RGB', (128, 128), BURGUNDY)
dr = ImageDraw.Draw(runner)
# Side borders along y (top/bottom edges of image map across width when rotated properly)
dr.rectangle((0, 0, 127, 13), fill=BURGUNDY_DK)
dr.rectangle((0, 114, 127, 127), fill=BURGUNDY_DK)
dr.rectangle((0, 14, 127, 18), fill=GOLD)
dr.rectangle((0, 109, 127, 113), fill=GOLD)
dr.rectangle((0, 21, 127, 23), fill=(214, 186, 114))
dr.rectangle((0, 104, 127, 106), fill=(214, 186, 114))
# Subtle repeating woven diamond motif down the center
for cx in (16, 48, 80, 112):
    dr.polygon([(cx, 44), (cx + 12, 64), (cx, 84), (cx - 12, 64)], outline=(146, 52, 54), fill=(104, 24, 30))
    dr.polygon([(cx, 54), (cx + 5, 64), (cx, 74), (cx - 5, 64)], outline=GOLD)
r_noise = np.random.RandomState(34).normal(0, 3.5, (128, 128, 1))
RUNNER_T = p.texture('cb_runner', Image.fromarray(np.clip(np.asarray(runner) + r_noise, 0, 255).astype(np.uint8)), plain=True)

# Burgundy-and-cream woven rug for vestry
vrug = Image.new('RGB', (128, 128), BURGUNDY_DK)
dvr = ImageDraw.Draw(vrug)
dvr.rectangle((6, 6, 121, 121), outline=GOLD, width=4)
dvr.rectangle((14, 14, 113, 113), outline=CREAM, width=2, fill=BURGUNDY)
dvr.polygon([(64, 30), (96, 64), (64, 98), (32, 64)], fill=(138, 42, 46), outline=GOLD)
dvr.ellipse((50, 50, 78, 78), outline=CREAM, width=2)
VRUG_T = p.texture('cb_vrug', Image.fromarray(np.clip(np.asarray(vrug) + np.random.RandomState(35).normal(0, 3, (128, 128, 1)), 0, 255).astype(np.uint8)))

# Burgundy woven doormat inside front doors
mat = Image.new('RGB', (64, 64), (72, 24, 28))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(52, 16, 20))
dm.rectangle((1, 1, 62, 62), outline=(146, 114, 58), width=2)
MAT_T = p.texture('cb_mat', mat, plain=True)

# Embroidered white linen altar cloth frontal (white drape with burgundy & gold trim)
altar_front = Image.new('RGB', (256, 128), (242, 238, 228))
da = ImageDraw.Draw(altar_front)
da.rectangle((0, 0, 255, 22), fill=(246, 243, 235))
da.rectangle((0, 22, 255, 110), fill=BURGUNDY)
da.rectangle((0, 22, 255, 27), fill=GOLD)
da.rectangle((0, 105, 255, 110), fill=GOLD)
da.rectangle((0, 110, 255, 127), fill=WALNUT)
# Subtle gold fringe ticks & centered embroidered cross on the frontal
for x in range(4, 256, 8):
    da.line((x, 110, x, 117), fill=GOLD, width=2)
da.rectangle((124, 42, 132, 92), fill=GOLD)
da.rectangle((108, 56, 148, 64), fill=GOLD)
ALTAR_T = p.texture('cb_altar', altar_front)

# Translucent stained glass texture copied from chapel_sfn's own stainwin_law with warm sun-lit alpha
_sg_src = txd.image(B.archive, 'stainwin_law')
_sg_rgba = np.array(_sg_src, dtype=np.uint8)
_sg_rgba[:, :, 3] = 215  # mostly luminous leaded glass, slightly translucent so outside sky peeks through
SG_TEX = p.texture('cb_stainglass', Image.fromarray(_sg_rgba, mode='RGBA'))

# Signs: parish notice board, hymn board, open bible pages, door brass plaque
sign('cb_notice', (256, 512), (242, 236, 220), [
    (0.11, 'BAYSIDE CHAPEL', .09, BURGUNDY),
    (0.21, 'All Are Welcome', .055, OAK_DARK),
    (0.36, 'Sunday Worship   9:30 AM', .055, INK),
    (0.47, 'Evening Vespers  6:00 PM', .055, INK),
    (0.58, 'Choir Practice  Wed 7 PM', .055, INK),
    (0.69, 'Parish Fish Fry  Sat 5 PM', .055, BURGUNDY),
    (0.83, 'Lost: 1 damp navy hat', .05, OAK_DARK),
    (0.91, '(claimed? ask Rev. Hale)', .042, OAK_DARK),
], border=OAK_DARK, inner_border=GOLD, face='georgiab')

sign('cb_hymns', (256, 512), (36, 30, 26), [
    (0.12, 'HYMNS', .095, GOLD),
    (0.28, '104   312', .08, CREAM),
    (0.44, '218   405', .08, CREAM),
    (0.60, '342   187', .08, CREAM),
    (0.76, 'PSALM  23', .07, GOLD),
    (0.90, 'ORDER  II', .065, CREAM),
], border=OAK_MID, inner_border=GOLD, face='georgiab', fit_w=0.68)

sign('cb_bible', (256, 256), (244, 238, 222), [
    (0.16, '---   |   ---', .10, OAK_DARK),
    (0.34, '|||| |||   ||| |||||', .08, (90, 82, 74)),
    (0.49, '|||| ||||  |||| ||||', .08, (90, 82, 74)),
    (0.64, '||| |||||  ||| |||||', .08, (90, 82, 74)),
    (0.79, '|||| ||    |||| |||', .08, (90, 82, 74)),
], border=WALNUT, face='georgiab')

sign('cb_ext_sign', (512, 128), OAK_DARK, [
    (0.36, 'BAYSIDE CHAPEL', .36, CREAM),
    (0.74, 'SUNDAY SERVICE  9:30 AM', .16, GOLD),
], border=GOLD, face='georgiab', fit_w=0.84)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, floor_z=F, ceil_z=H, holes=(), wainscot=True):
    bands = ((floor_z, floor_z + 1.15, OAK_T, 1.1, (226, 206, 178)), (floor_z + 1.15, ceil_z, PAINT, 1.2, PLASTER_COL)) \
        if wainscot else ((floor_z, ceil_z, PAINT, 1.2, PLASTER_COL),)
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
    trims = [(floor_z, floor_z + 0.12, WALNUT, 0.025), (ceil_z - 0.10, ceil_z, (218, 208, 188), 0.035)]
    if wainscot:
        trims.append((floor_z + 1.13, floor_z + 1.19, OAK_DARK, 0.03))
    for z0, z1, col, thick in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, PAINT, col)


def solid_wall(axis, at, a0, a1, out, floor_z=F, ceil_z=H, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = floor_z
        for g0, g1 in gaps + [(ceil_z, ceil_z)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Nave floor (lower section + raised chancel dais) & ceiling
flat(X0, Y0, CH_X, Y1, F, True, FLOOR_T, 1.35)
flat(CH_X, Y0, X1, Y1, CH, True, FLOOR_T, 1.35)
# Chancel front riser step (solid dark oak riser + bullnose lip)
m.box((CH_X - 0.04, Y0, F), (CH_X + 0.02, Y1, CH), BEAM_T, (176, 134, 92))
m.box((CH_X - 0.055, Y0, CH - 0.03), (CH_X + 0.04, Y1, CH + 0.006), BEAM_T, (152, 108, 66))
# Threshold extended cleanly under west double doors to meet top stone landing (raised slightly above landing to stop z-fighting)
flat(-6.57, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, FLOOR_T, 1.35)
# Vestry floor & ceiling
flat(VX0, VY0, VX1, VY1, CH, True, FLOOR_T, 1.35)
flat(ARCH_X[0], VY0 - 0.02, ARCH_X[1], VY0 + 0.16, CH, True, FLOOR_T, 1.35)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.6, light=1.08)
flat(VX0, VY0, VX1, VY1, VH, False, CEIL_T, 1.6, light=1.08)

# Exposed dark walnut ceiling tie-beams across the nave (gives authentic chapel timber rhythm)
for bx in (-4.2, -1.6, 1.0, 3.6, 6.2, 8.2):
    m.box((bx - 0.11, Y0, H - 0.24), (bx + 0.11, Y1, H), BEAM_T, (235, 224, 212))
    # Subtle wall corbels on north & south walls
    m.box((bx - 0.10, Y0, H - 0.44), (bx + 0.10, Y0 + 0.22, H - 0.24), BEAM_T, (215, 204, 192))
    m.box((bx - 0.10, Y1 - 0.22, H - 0.44), (bx + 0.10, Y1, H - 0.24), BEAM_T, (215, 204, 192))

# Solid floors for collision (west slab covers the top stone landing cleanly out to x = -7.30 so zero chasm!)
m.solid((-7.30, DOOR_RAW[0] - 0.10, F - 0.22), (X0 + 0.02, DOOR_RAW[1] + 0.10, F - 0.005))
m.solid((X0 - 0.28, Y0, F - 0.16), (CH_X, Y1, F))
m.solid((CH_X, Y0, F - 0.16), (X1 + 0.16, Y1, CH))
m.solid((VX0 - 0.10, VY0, F - 0.16), (VX1 + 0.10, VY1 + 0.16, CH))

# Wall holes
west_holes = [(DOOR_OPEN[0], DOOR_OPEN[1], DOOR_OPEN[2], DOOR_OPEN[3])]
north_holes = [(a, b, SG_SILL, SG_HEAD) for a, b in NORTH_SG] + [(ARCH_X[0], ARCH_X[1], ARCH_Z[0], ARCH_Z[1])]
south_holes = [(a, b, SOUTH_SILL, SOUTH_HEAD) for a, b in SOUTH_WINS]
east_holes = [(a, b, EAST_SILL, EAST_HEAD) for a, b in EAST_WINS]
vestry_n_holes = [(VESTRY_WIN[0], VESTRY_WIN[1], VESTRY_SILL, VESTRY_HEAD)]
vestry_s_holes = [(ARCH_X[0], ARCH_X[1], ARCH_Z[0], ARCH_Z[1])]

# Visual walls
wall(0, X0, Y0, Y1, 1, F, H, west_holes)
wall(1, Y1, X0, X1, -1, F, H, north_holes)
wall(1, Y0, X0, X1, 1, F, H, south_holes)
wall(0, X1, Y0, Y1, -1, CH, H, east_holes)
# Vestry visual walls
wall(1, VY1, VX0, VX1, -1, CH, VH, vestry_n_holes)
wall(1, VY0 + 0.14, VX0, VX1, 1, CH, VH, vestry_s_holes)
wall(0, VX0, VY0 + 0.14, VY1, 1, CH, VH)
wall(0, VX1, VY0 + 0.14, VY1, -1, CH, VH)

# Solid collision walls
solid_wall(0, X0, Y0, Y1, -1, F, H, west_holes)
solid_wall(1, Y1, X0, X1, 1, F, H, north_holes)
solid_wall(1, Y0, X0, X1, -1, F, H, south_holes)
solid_wall(0, X1, Y0, Y1, 1, CH, H, east_holes)
solid_wall(1, VY1, VX0, VX1, 1, CH, VH, vestry_n_holes)
solid_wall(0, VX0, VY0, VY1, -1, CH, VH)
solid_wall(0, VX1, VY0, VY1, 1, CH, VH)
m.make()

# ---------------------------------------------------------------------------------------------------- windows, stained glass, doorway trim
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_sash(axis, a0, a1, z0, z1, pane_at, inner, out_dir):
    def bar(u0, u1, w0, w1, deep=0.085, colour=SASH_WHITE):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = pane_at - deep, pane_at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, PAINT, colour)

    mid_z = (z0 + z1) / 2
    bar(a0 - 0.03, a1 + 0.03, z0 - 0.02, z0 + 0.05)
    bar(a0 - 0.03, a1 + 0.03, z1 - 0.05, z1 + 0.02)
    bar(a0 - 0.02, a1 + 0.02, mid_z - 0.025, mid_z + 0.025)
    bar(a0 - 0.03, a0 + 0.05, z0 - 0.02, z1 + 0.02)
    bar(a1 - 0.05, a1 + 0.03, z0 - 0.02, z1 + 0.02)
    # Subtle 3-pane colonial muntins matching sl_preswin06 outside
    for frac in (1 / 3, 2 / 3):
        ux = a0 + (a1 - a0) * frac
        bar(ux - 0.012, ux + 0.012, z0 + 0.05, z1 - 0.05, deep=0.025)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (-out_dir, 0, 0) if axis == 0 else (0, -out_dir, 0)
    glass.mesh.face(q, normal, 'a51_glass', (222, 232, 238), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm oak interior windowsill
    low, high = [0, 0, z0 - 0.045], [0, 0, z0 + 0.006]
    low[axis], high[axis] = sorted((inner, inner - out_dir * 0.07))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, OAK_T, (196, 156, 112))


for a, b in SOUTH_WINS:
    build_sash(1, a, b, SOUTH_SILL, SOUTH_HEAD, SOUTH_GLASS_Y, Y0, -1)
for a, b in EAST_WINS:
    build_sash(0, a, b, EAST_SILL, EAST_HEAD, EAST_GLASS_X, X1, 1)
build_sash(1, VESTRY_WIN[0], VESTRY_WIN[1], VESTRY_SILL, VESTRY_HEAD, VESTRY_GLASS_Y, VY1, 1)

# North arched stained glass windows: dark oak Gothic/Romanesque casing + translucent sunlit angel stained glass
for a, b in NORTH_SG:
    frames.mesh.box((a, SG_GLASS_Y - 0.05, SG_SILL), (a + 0.055, SG_GLASS_Y + 0.05, SG_HEAD), OAK_T, OAK_DARK)
    frames.mesh.box((b - 0.055, SG_GLASS_Y - 0.05, SG_SILL), (b, SG_GLASS_Y + 0.05, SG_HEAD), OAK_T, OAK_DARK)
    frames.mesh.box((a, SG_GLASS_Y - 0.05, SG_SILL), (b, SG_GLASS_Y + 0.05, SG_SILL + 0.055), OAK_T, OAK_DARK)
    frames.mesh.box((a, SG_GLASS_Y - 0.05, SG_HEAD - 0.055), (b, SG_GLASS_Y + 0.05, SG_HEAD), OAK_T, OAK_DARK)
    # Interior oak sill
    frames.mesh.box((a - 0.06, Y1 - 0.08, SG_SILL - 0.05), (b + 0.06, Y1 + 0.02, SG_SILL + 0.008), OAK_T, (176, 132, 92))
    # Subtle leaded translucent stained-glass pane (offset 1 cm between inside/outside faces to prevent z-fighting!)
    q_in = [(a + 0.05, SG_GLASS_Y - 0.006, SG_SILL + 0.05), (b - 0.05, SG_GLASS_Y - 0.006, SG_SILL + 0.05),
            (b - 0.05, SG_GLASS_Y - 0.006, SG_HEAD - 0.05), (a + 0.05, SG_GLASS_Y - 0.006, SG_HEAD - 0.05)]
    q_out = [(b - 0.05, SG_GLASS_Y + 0.006, SG_SILL + 0.05), (a + 0.05, SG_GLASS_Y + 0.006, SG_SILL + 0.05),
             (a + 0.05, SG_GLASS_Y + 0.006, SG_HEAD - 0.05), (b - 0.05, SG_GLASS_Y + 0.006, SG_HEAD - 0.05)]
    glass.mesh.face(q_in, (0, -1, 0), SG_TEX, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.35)
    glass.mesh.face(q_out, (0, 1, 0), SG_TEX, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.15)
    glass.mesh.solid((a, SG_GLASS_Y - 0.02, SG_SILL), (b, SG_GLASS_Y + 0.02, SG_HEAD))

# Chancel-to-vestry oak archway casing
frames.mesh.box((ARCH_X[0] - 0.05, Y1 - 0.04, ARCH_Z[0]), (ARCH_X[0] + 0.02, VY0 + 0.17, ARCH_Z[1]), OAK_T, OAK_DARK)
frames.mesh.box((ARCH_X[1] - 0.02, Y1 - 0.04, ARCH_Z[0]), (ARCH_X[1] + 0.05, VY0 + 0.17, ARCH_Z[1]), OAK_T, OAK_DARK)
frames.mesh.box((ARCH_X[0] - 0.05, Y1 - 0.04, ARCH_Z[1] - 0.02), (ARCH_X[1] + 0.05, VY0 + 0.17, ARCH_Z[1] + 0.07), OAK_T, OAK_DARK)

# Walnut double-door jamb pilasters & solid paneled transom header filling exact difference inside ws_wood_doors2 opening
# Extend out to x = -6.64 so zero hairline vertical slit shows against the stone surround!
# Start at F (not F - 0.02) so the bottom face never co-planes with chapel_sfn's stone landing at z = -5.460.
frames.mesh.box((-6.64, DOOR_RAW[0] - 0.02, F - 0.005), (X0 - 0.015, DOOR_OPEN[0], DOOR_RAW[3] + 0.03), BEAM_T, (186, 152, 126), solid=True)
frames.mesh.box((-6.64, DOOR_OPEN[1], F - 0.005), (X0 - 0.015, DOOR_RAW[1] + 0.02, DOOR_RAW[3] + 0.03), BEAM_T, (186, 152, 126), solid=True)
# Solid carved walnut transom panel above the 2.07 m door head (closes the arch completely with zero slits!)
frames.mesh.box((-6.64, DOOR_OPEN[0] - 0.02, DOOR_OPEN[3]), (X0 - 0.015, DOOR_OPEN[1] + 0.02, DOOR_RAW[3] + 0.03), BEAM_T, (186, 152, 126), solid=True)
# Exterior recessed transom molding panels facing the street only (interior stays clean plaster + walnut door lintel)
for ty in (DOOR_C - 0.48, DOOR_C + 0.48):
    frames.mesh.box((-6.655, ty - 0.34, DOOR_OPEN[3] + 0.14), (-6.63, ty + 0.34, DOOR_RAW[3] - 0.14), OAK_T, (112, 74, 44))
frames.mesh.box((-6.655, DOOR_OPEN[0], DOOR_OPEN[3] + 0.02), (-6.625, DOOR_OPEN[1], DOOR_OPEN[3] + 0.09), OAK_T, (148, 102, 62))
# Crisp interior walnut door head casing
frames.mesh.box((X0 - 0.02, DOOR_OPEN[0] - 0.06, DOOR_OPEN[3]), (X0 + 0.025, DOOR_OPEN[1] + 0.06, DOOR_OPEN[3] + 0.09), BEAM_T, (186, 152, 126))
frames.mesh.box((X0 - 0.02, DOOR_OPEN[0] - 0.06, F), (X0 + 0.025, DOOR_OPEN[0], DOOR_OPEN[3]), BEAM_T, (186, 152, 126))
frames.mesh.box((X0 - 0.02, DOOR_OPEN[1], F), (X0 + 0.025, DOOR_OPEN[1] + 0.06, DOOR_OPEN[3]), BEAM_T, (186, 152, 126))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging double wooden panel doors meeting at YC (~0.562) with an 8 mm center gap & 3.4 cm jamb overlap
south_door = p.door('panel', (-6.45, DOOR_C - 0.954, F), 90)
north_door = p.door('panel', (-6.45, DOOR_C + 0.954, F), 270)

# Exterior oak parish sign mounted cleanly on the solid tan stone face (x = -6.997) above the doors
_sw, _sh, _sd = 1.68, 0.42, 0.04
_sz0 = 3.10
_sv = np.array([
    [-_sd, -_sw / 2, _sz0], [-_sd, _sw / 2, _sz0], [-_sd, _sw / 2, _sz0 + _sh], [-_sd, -_sw / 2, _sz0 + _sh],
    [0.015, -_sw / 2, _sz0], [0.015, _sw / 2, _sz0], [0.015, _sw / 2, _sz0 + _sh], [0.015, -_sw / 2, _sz0 + _sh],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3],
                [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('cb_ext_sign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT, (*OAK_DARK, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-7.005, DOOR_C, F))

# ---------------------------------------------------------------------------------------------------- cut chapel_sfn
vis_holes = [
    ((-6.65, DOOR_RAW[0], DOOR_RAW[2] + 0.01), (X0 + 0.02, DOOR_RAW[1], DOOR_RAW[3])),
    ((ARCH_X[0], VY0 - 0.05, ARCH_Z[0]), (ARCH_X[1], VY0 + 0.22, ARCH_Z[1])),
]
vis_holes += [((a, Y1 - 0.02, SG_SILL), (b, 5.10, SG_HEAD)) for a, b in NORTH_SG]
vis_holes += [((a, -4.05, SOUTH_SILL), (b, Y0 + 0.02, SOUTH_HEAD)) for a, b in SOUTH_WINS]
vis_holes += [((X1 - 0.02, a, EAST_SILL), (9.65, b, EAST_HEAD)) for a, b in EAST_WINS]
vis_holes += [((VESTRY_WIN[0], VY1 - 0.02, VESTRY_SILL), (VESTRY_WIN[1], 8.20, VESTRY_HEAD))]

col_holes = [
    # chapel_sfn's main collision box extends out to x = -6.997, so cut past -7.25, keeping floor below F intact!
    ((-7.25, DOOR_RAW[0], F - 0.01), (X0 + 0.05, DOOR_RAW[1], DOOR_RAW[3] + 0.02)),
    ((ARCH_X[0], VY0 - 0.05, ARCH_Z[0] - 0.02), (ARCH_X[1], VY0 + 0.25, ARCH_Z[1] + 0.02)),
]
col_holes += [((a, Y1 - 0.02, SG_SILL), (b, 5.20, SG_HEAD)) for a, b in NORTH_SG]
col_holes += [((a, -4.15, SOUTH_SILL), (b, Y0 + 0.02, SOUTH_HEAD)) for a, b in SOUTH_WINS]
col_holes += [((X1 - 0.02, a, EAST_SILL), (9.75, b, EAST_HEAD)) for a, b in EAST_WINS]
col_holes += [((VESTRY_WIN[0], VY1 - 0.02, VESTRY_SILL), (VESTRY_WIN[1], 8.30, VESTRY_HEAD))]

NAVE_BOX = ((X0 - 0.02, Y0 - 0.02, F + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.05))
VESTRY_BOX = ((VX0 - 0.02, VY0 - 0.02, CH + 0.005), (VX1 + 0.02, VY1 + 0.02, VH + 0.05))

parts = []
for q in B.parts:
    q = cut.part(q, *NAVE_BOX, **p.in_building(B))
    q = cut.part(q, *VESTRY_BOX, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Reveal frames so wall thicknesses look solid from every angle
ST_UV = 0.25
parts.append(cut.frame((-6.58, DOOR_RAW[0], F - 0.03), (X0 - 0.01, DOOR_RAW[1], DOOR_RAW[3]), 0, 'sl_preswallbot01', uv=ST_UV))
for a, b in NORTH_SG:
    parts.append(cut.frame((a, Y1, SG_SILL), (b, 5.056, SG_HEAD), 1, 'sl_preswallbot01', uv=ST_UV))
for a, b in SOUTH_WINS:
    parts.append(cut.frame((a, -3.95, SOUTH_SILL), (b, Y0, SOUTH_HEAD), 1, 'sl_preswallbot01', uv=ST_UV))
for a, b in EAST_WINS:
    parts.append(cut.frame((X1, a, EAST_SILL), (9.503, b, EAST_HEAD), 0, 'sl_preswallbot01', uv=ST_UV))
parts.append(cut.frame((VESTRY_WIN[0], VY1, VESTRY_SILL), (VESTRY_WIN[1], 8.053, VESTRY_HEAD), 1, 'sl_preswallbot01', uv=ST_UV))

solid = cut.collision(B.collision, *NAVE_BOX, **p.in_building(B))
solid = cut.collision(solid, *VESTRY_BOX, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.explain('window: sl_preswin06 is still painted glass',
          'the remaining painted glass belongs to the upper-story windows above the porch roof and chapel ceiling; all six ground-floor sash windows and three north stained-glass windows are real')

# ---------------------------------------------------------------------------------------------------- helper functions
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def flower_urn(mesh, cx, cy, z, col_blossom=(246, 244, 232)):
    """White chapel lilies & greenery arranged in a classic brass urn."""
    mesh.rod((cx, cy, z), (cx, cy, z + 0.06), 0.11, STEEL, BRASS, sides=10, end_radius=0.07)
    mesh.rod((cx, cy, z + 0.06), (cx, cy, z + 0.24), 0.06, STEEL, BRASS, sides=10, end_radius=0.14)
    mesh.rod((cx, cy, z + 0.24), (cx, cy, z + 0.29), 0.16, STEEL, BRASS, sides=10, end_radius=0.13)
    # Greenery mound + slender lily blooms
    mesh.rod((cx, cy, z + 0.28), (cx, cy, z + 0.42), 0.14, PAINT, (58, 96, 52), sides=8, end_radius=0.22)
    for dx, dy, h in ((0.0, 0.0, 0.54), (-0.11, 0.07, 0.48), (0.11, -0.06, 0.49), (0.04, 0.12, 0.46), (-0.08, -0.10, 0.47)):
        mesh.rod((cx + dx, cy + dy, z + 0.36), (cx + dx, cy + dy, z + h), 0.012, PAINT, (64, 108, 56), sides=6)
        mesh.rod((cx + dx, cy + dy, z + h), (cx + dx, cy + dy, z + h + 0.055), 0.025, PAINT, col_blossom, sides=6, end_radius=0.055)


def candlestick(mesh, cx, cy, z, height=0.52):
    mesh.rod((cx, cy, z), (cx, cy, z + 0.04), 0.085, STEEL, BRASS, sides=10, end_radius=0.055)
    mesh.rod((cx, cy, z + 0.04), (cx, cy, z + height * 0.56), 0.024, STEEL, BRASS, sides=8, end_radius=0.018)
    mesh.rod((cx, cy, z + height * 0.56), (cx, cy, z + height * 0.62), 0.055, STEEL, BRASS, sides=8, end_radius=0.045)
    mesh.rod((cx, cy, z + height * 0.62), (cx, cy, z + height), 0.022, PAINT, (246, 240, 222), sides=8)
    mesh.rod((cx, cy, z + height), (cx, cy, z + height + 0.055), 0.014, PAINT, (255, 198, 72), sides=6, end_radius=0.004)


# ---------------------------------------------------------------------------------------------------- aisle runner & doormat
rugs = sets.Set(p, 'carpets', (0, 0, 0), 270, 10)
rm = rugs.mesh
# Central burgundy-and-gold woven aisle runner from doorway mat to chancel step
rm.face([(-5.30, YC - 0.80, F + 0.006), (CH_X - 0.04, YC - 0.80, F + 0.006),
         (CH_X - 0.04, YC + 0.80, F + 0.006), (-5.30, YC + 0.80, F + 0.006)],
        (0, 0, 1), RUNNER_T, uv=[(0, 0), (5.5, 0), (5.5, 1), (0, 1)])
# Matching runner continuing across raised chancel dais to the altar
rm.face([(CH_X + 0.04, YC - 0.80, CH + 0.006), (X1 - 0.06, YC - 0.80, CH + 0.006),
         (X1 - 0.06, YC + 0.80, CH + 0.006), (CH_X + 0.04, YC + 0.80, CH + 0.006)],
        (0, 0, 1), RUNNER_T, uv=[(0, 0), (1.6, 0), (1.6, 1), (0, 1)])
# Burgundy ribbed doormat just inside double doors
rm.face([(-6.26, DOOR_C - 0.90, F + 0.007), (-5.36, DOOR_C - 0.90, F + 0.007),
         (-5.36, DOOR_C + 0.90, F + 0.007), (-6.26, DOOR_C + 0.90, F + 0.007)],
        (0, 0, 1), MAT_T, fit=True)
# Vestry woven burgundy-and-cream area rug (UV flipped cleanly so never mirrored)
rm.face([(6.15, 5.55, CH + 0.006), (8.25, 5.55, CH + 0.006),
         (8.25, 7.25, CH + 0.006), (6.15, 7.25, CH + 0.006)],
        (0, 0, 1), VRUG_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
rm.make()

# ---------------------------------------------------------------------------------------------------- 10 solid oak chapel pews
# Two banks of 5 pews facing +x (east, toward the altar).
# Central aisle: y = -0.45..1.55 (2.00 m wide!). Side aisles: south 0.97 m, north 0.97 m!
PEW_XS = (-2.40, -0.80, 0.80, 2.40, 4.00)
SOUTH_PEW_Y = -1.65   # spans -2.85 .. -0.45 (2.40 m wide)
NORTH_PEW_Y = 2.75    # spans +1.55 .. +3.95 (2.40 m wide)


def build_pew(cx, cy, seed=0):
    pw = sets.Set(p, 'pew %d' % seed, (cx, cy, F), 180, seed)
    # In Set(facing=180): local -y is WEST (-x), +y is EAST (+x, altar!), local x spans Y axis
    pm = pw.mesh
    half = 1.20
    # Carved oak end cheeks (left & right)
    for sx in (-half, half - 0.055):
        pm.box((sx, -0.32, 0.0), (sx + 0.055, 0.24, 0.56), OAK_T, OAK_DARK)
        pm.box((sx, -0.34, 0.56), (sx + 0.055, 0.26, 0.61), OAK_T, (118, 76, 44))  # armrest cap
        pm.box((sx, -0.32, 0.56), (sx + 0.055, -0.18, 0.98), OAK_T, OAK_DARK)      # high upright cheek
        pm.box((sx - 0.008, -0.33, 0.98), (sx + 0.063, -0.17, 1.03), OAK_T, (118, 76, 44))
    # Bench seat & deep burgundy velvet seat cushion
    pm.box((-half + 0.05, -0.22, 0.41), (half - 0.05, 0.22, 0.45), OAK_T, (176, 130, 84))
    pm.box((-half + 0.07, -0.20, 0.45), (half - 0.07, 0.20, 0.495), VELVET_T, (255, 255, 255))
    # Paneled backrest facing the altar (+y local = +x world)
    pm.box((-half + 0.05, -0.28, 0.45), (half - 0.05, -0.21, 0.95), OAK_T, (158, 112, 70))
    pm.box((-half + 0.04, -0.30, 0.95), (half - 0.04, -0.19, 1.00), OAK_T, OAK_DARK)
    # Rear wooden hymnal rack facing the row behind (-y local = -x world) with rich hardcover hymnals
    pm.box((-half + 0.14, -0.35, 0.64), (half - 0.14, -0.28, 0.665), OAK_T, OAK_DARK)
    pm.box((-half + 0.14, -0.355, 0.665), (half - 0.14, -0.335, 0.725), OAK_T, (118, 76, 44))
    for hx in (-0.82, -0.34, 0.20, 0.72):
        hcol = ((84, 18, 22), (24, 38, 66), (52, 16, 20), (30, 56, 36))[(seed + int(abs(hx * 10))) % 4]
        pm.box((hx, -0.335, 0.665), (hx + 0.14, -0.295, 0.855), PAINT, hcol)
    # Lower burgundy-padded kneeler rail on the front base
    pm.box((-half + 0.10, -0.44, 0.12), (half - 0.10, -0.32, 0.16), VELVET_T, (230, 225, 225))
    pm.box((-half + 0.10, -0.45, 0.0), (half - 0.10, -0.41, 0.12), OAK_T, OAK_DARK)
    pm.solid((-half, -0.34, 0.0), (half, 0.24, 0.96))
    pw.occupies((-half, -0.34, 0.0), (half, 0.24, 1.02))
    pm.make()


for i, px in enumerate(PEW_XS):
    build_pew(px, SOUTH_PEW_Y, seed=100 + i)
    build_pew(px, NORTH_PEW_Y, seed=110 + i)

# ---------------------------------------------------------------------------------------------------- chancel altar, reredos, cross, pulpit, hymn board
sanctuary = sets.Set(p, 'sanctuary', (0, 0, CH), 270, 200)
sm = sanctuary.mesh

# Reredos (carved oak paneling behind the altar, y = -0.62..1.72 — cleanly between E1 (-0.90) & E2 (2.25)!)
sm.box((X1 - 0.06, YC - 1.18, 0.0), (X1, YC + 1.18, 2.75), OAK_T, OAK_DARK)
sm.box((X1 - 0.09, YC - 1.24, 2.75), (X1, YC + 1.24, 2.86), OAK_T, WALNUT)
for ry in (YC - 0.78, YC, YC + 0.78):
    sm.box((X1 - 0.078, ry - 0.30, 0.20), (X1 - 0.06, ry + 0.30, 2.52), OAK_T, (118, 78, 46))
# Bold dark oak & brass cross mounted on the center panel
sm.box((X1 - 0.14, YC - 0.07, 1.15), (X1 - 0.075, YC + 0.07, 2.55), OAK_T, WALNUT)
sm.box((X1 - 0.14, YC - 0.44, 2.02), (X1 - 0.075, YC + 0.44, 2.15), OAK_T, WALNUT)
sm.box((X1 - 0.155, YC - 0.03, 1.22), (X1 - 0.14, YC + 0.03, 2.48), STEEL, BRASS)
sm.box((X1 - 0.155, YC - 0.38, 2.055), (X1 - 0.14, YC + 0.38, 2.115), STEEL, BRASS)

# Altar Table (x = 8.42, y = YC = 0.55; 2.04 m wide x 0.92 m deep x 0.96 m high)
AX, AY = 8.42, YC
sm.box((AX - 0.46, AY - 1.02, 0.0), (AX + 0.46, AY + 1.02, 0.92), OAK_T, OAK_DARK)
sm.box((AX - 0.49, AY - 1.05, 0.0), (AX + 0.49, AY + 1.05, 0.10), OAK_T, WALNUT)
# Embroidered white linen frontal cloth on west (congregation-facing) face (un-mirrored UVs)
sm.face([(AX - 0.465, AY + 1.00, 0.04), (AX - 0.465, AY - 1.00, 0.04),
         (AX - 0.465, AY - 1.00, 0.92), (AX - 0.465, AY + 1.00, 0.92)],
        (-1, 0, 0), ALTAR_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Crisp overhanging white linen altar top
sm.box((AX - 0.49, AY - 1.05, 0.92), (AX + 0.49, AY + 1.05, 0.965), PAINT, (246, 243, 236))
# Brass candlesticks with glowing candles
candlestick(sm, AX + 0.04, AY - 0.72, 0.965, 0.54)
candlestick(sm, AX + 0.04, AY + 0.72, 0.965, 0.54)
# Brass chalice & paten
sm.rod((AX - 0.04, AY - 0.22, 0.965), (AX - 0.04, AY - 0.22, 1.00), 0.055, STEEL, BRASS, sides=10, end_radius=0.025)
sm.rod((AX - 0.04, AY - 0.22, 1.00), (AX - 0.04, AY - 0.22, 1.09), 0.015, STEEL, BRASS, sides=8)
sm.rod((AX - 0.04, AY - 0.22, 1.09), (AX - 0.04, AY - 0.22, 1.19), 0.025, STEEL, BRASS, sides=10, end_radius=0.058)
sm.rod((AX - 0.04, AY - 0.36, 0.965), (AX - 0.04, AY - 0.36, 0.978), 0.075, STEEL, BRASS, sides=10)
# Open altar Bible on slight slanted oak stand
sm.box((AX - 0.20, AY - 0.08, 0.965), (AX + 0.14, AY + 0.32, 1.03), OAK_T, WALNUT)
sm.box((AX - 0.18, AY - 0.06, 1.03), (AX + 0.12, AY + 0.30, 1.06), PAINT, (244, 238, 222),
       faces={'z': dict(texture='cb_bible', colour=(255, 255, 255), fit=True)})
# Small standing brass altar cross behind Bible
sm.rod((AX + 0.24, AY, 0.965), (AX + 0.24, AY, 1.015), 0.08, STEEL, BRASS, sides=8, end_radius=0.03)
sm.box((AX + 0.225, AY - 0.022, 1.015), (AX + 0.255, AY + 0.022, 1.44), STEEL, BRASS)
sm.box((AX + 0.225, AY - 0.14, 1.27), (AX + 0.255, AY + 0.14, 1.31), STEEL, BRASS)
sm.solid((AX - 0.49, AY - 1.05, 0.0), (AX + 0.49, AY + 1.05, 0.965))

# Flanking oak pedestals with brass lily urns (symmetric beside the reredos)
for py in (AY - 1.62, AY + 1.62):
    sm.box((8.55, py - 0.22, 0.0), (8.99, py + 0.22, 0.08), OAK_T, WALNUT)
    sm.box((8.61, py - 0.16, 0.08), (8.93, py + 0.16, 0.96), OAK_T, OAK_DARK)
    sm.box((8.54, py - 0.23, 0.96), (9.00, py + 0.23, 1.02), OAK_T, WALNUT)
    flower_urn(sm, 8.77, py, 1.02)
    sm.solid((8.54, py - 0.23, 0.0), (9.00, py + 0.23, 1.05))

# Carved Oak Pulpit / Lectern on north side of chancel facing west toward the pews
PX, PY = 6.82, 2.25
sm.box((PX - 0.34, PY - 0.34, 0.0), (PX + 0.34, PY + 0.34, 0.08), OAK_T, WALNUT)
sm.box((PX - 0.28, PY - 0.28, 0.08), (PX + 0.28, PY + 0.28, 1.06), OAK_T, OAK_DARK)
sm.box((PX - 0.32, PY - 0.32, 1.06), (PX + 0.32, PY + 0.32, 1.13), OAK_T, (118, 76, 44))
sm.box((PX - 0.30, PY - 0.24, 1.13), (PX + 0.18, PY + 0.24, 1.17), PAINT, (244, 238, 222),
       faces={'z': dict(texture='cb_bible', colour=(255, 255, 255), fit=True)})
# Small brass reading lamp on lectern corner
sm.rod((PX - 0.26, PY + 0.24, 1.13), (PX - 0.26, PY + 0.24, 1.28), 0.012, STEEL, BRASS, sides=6)
sm.rod((PX - 0.24, PY + 0.24, 1.28), (PX - 0.12, PY + 0.24, 1.28), 0.024, STEEL, BRASS, sides=8)
sm.solid((PX - 0.34, PY - 0.34, 0.0), (PX + 0.34, PY + 0.34, 1.15))

# Standing Oak Hymn Board on south side of chancel facing the congregation
HX, HY = 6.85, -1.35
sm.box((HX - 0.18, HY - 0.38, 0.0), (HX + 0.18, HY + 0.38, 0.06), OAK_T, WALNUT)
sm.box((HX - 0.06, HY - 0.30, 0.06), (HX + 0.06, HY - 0.22, 1.92), OAK_T, OAK_DARK)
sm.box((HX - 0.06, HY + 0.22, 0.06), (HX + 0.06, HY + 0.30, 1.92), OAK_T, OAK_DARK)
sm.box((HX - 0.055, HY - 0.34, 0.92), (HX + 0.055, HY + 0.34, 1.98), OAK_T, WALNUT)
sm.face([(HX - 0.06, HY + 0.31, 0.97), (HX - 0.06, HY - 0.31, 0.97),
         (HX - 0.06, HY - 0.31, 1.93), (HX - 0.06, HY + 0.31, 1.93)],
        (-1, 0, 0), 'cb_hymns', (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
sm.solid((HX - 0.18, HY - 0.38, 0.0), (HX + 0.18, HY + 0.38, 1.98))

# Tall fluted oak corner planters with lush greenery & white lilies (replacing bulbous 2240 pots)
def corner_planter(cx, cy, z_base):
    sm.box((cx - 0.24, cy - 0.24, z_base), (cx + 0.24, cy + 0.24, z_base + 0.06), OAK_T, WALNUT)
    sm.box((cx - 0.20, cy - 0.20, z_base + 0.06), (cx + 0.20, cy + 0.20, z_base + 0.56), OAK_T, OAK_DARK)
    sm.box((cx - 0.24, cy - 0.24, z_base + 0.56), (cx + 0.24, cy + 0.24, z_base + 0.62), OAK_T, WALNUT)
    sm.box((cx - 0.18, cy - 0.18, z_base + 0.60), (cx + 0.18, cy + 0.18, z_base + 0.63), PAINT, (58, 44, 34))
    flower_urn(sm, cx, cy, z_base + 0.62)
    sm.solid((cx - 0.24, cy - 0.24, z_base), (cx + 0.24, cy + 0.24, z_base + 1.25))


corner_planter(8.85, -3.22, 0.0)
corner_planter(8.85, 4.30, 0.0)
# Matching entry corner planter beside the votive stand (shifted down to nave floor F - CH)
corner_planter(-5.75, 4.35, F - CH)

sanctuary.mesh.make()

# ---------------------------------------------------------------------------------------------------- upright chapel organ & choir corner
# Mounted cleanly on the solid south wall pier between S2 (4.19) and S3 (6.85) — ZERO window crossed!
org = sets.Set(p, 'chapel organ', (5.52, Y0, F), 90, 300)
om = org.mesh
om.box((-0.78, -0.58, 0.0), (0.78, -0.02, 1.24), OAK_T, OAK_DARK)        # body
om.box((-0.82, -0.60, 1.24), (0.82, -0.02, 1.30), OAK_T, WALNUT)         # cornice lid
# Subtle decorative organ brass pipes on top rear
for i, px in enumerate(np.linspace(-0.62, 0.62, 11)):
    ph = 1.62 + 0.28 * (1.0 - abs(px) / 0.70)
    om.rod((px, -0.14, 1.30), (px, -0.14, ph), 0.032, STEEL, BRASS, sides=8)
# Two-tier keyboard shelf & ivory/ebony keys
om.box((-0.74, -0.78, 0.70), (0.74, -0.56, 0.76), OAK_T, WALNUT)
om.box((-0.66, -0.75, 0.76), (0.66, -0.63, 0.79), PAINT, (244, 240, 232))
om.box((-0.64, -0.69, 0.79), (0.64, -0.61, 0.81), PAINT, (240, 236, 226))
for kx in np.linspace(-0.56, 0.56, 15):
    if int(abs(kx * 20)) % 7 not in (2, 6):
        om.box((kx - 0.015, -0.68, 0.79), (kx + 0.015, -0.63, 0.812), PAINT, (36, 32, 30))
# Slanted sheet music desk & open hymnal
om.box((-0.34, -0.58, 0.84), (0.34, -0.53, 1.12), OAK_T, WALNUT)
om.box((-0.26, -0.59, 0.87), (0.26, -0.57, 1.09), PAINT, (244, 238, 222),
       faces={'y': dict(texture='cb_bible', colour=(255, 255, 255), fit=True)})
# Brass foot pedals
for px in (-0.18, 0.0, 0.18):
    om.box((px - 0.025, -0.68, 0.04), (px + 0.025, -0.54, 0.07), STEEL, BRASS)
# Padded organ bench (facing the keys at +y local -> solid south wall)
om.box((-0.56, -1.32, 0.44), (0.56, -0.96, 0.50), OAK_T, WALNUT)
om.box((-0.53, -1.29, 0.50), (0.53, -0.99, 0.54), VELVET_T, (255, 255, 255))
for lx in (-0.50, 0.44):
    om.box((lx, -1.28, 0.0), (lx + 0.06, -1.00, 0.44), OAK_T, OAK_DARK)
om.solid((-0.82, -0.78, 0.0), (0.82, 0.0, 1.85))
om.solid((-0.56, -1.32, 0.0), (0.56, -0.96, 0.54))
org.occupies((-0.82, -1.36, 0.0), (0.82, 0.0, 1.90))
om.make()

# Two oak choir chairs (1720 rest_chair, front is -y) neatly flanking the organ zone facing the nave/altar
prop(1720, 7.20, -3.15, 90, z=CH)
prop(1720, 7.95, -3.15, 90, z=CH)

# ---------------------------------------------------------------------------------------------------- vestibule: votive stand, bulletin table, notice board
vest = sets.Set(p, 'vestibule', (0, 0, F), 270, 400)
vm = vest.mesh

# Votive Candle Stand (north side of vestibule, x = -5.72, y = 2.95)
VX, VY = -5.72, 2.95
vm.box((VX - 0.30, VY - 0.56, 0.0), (VX + 0.30, VY + 0.56, 0.72), OAK_T, OAK_DARK)
vm.box((VX - 0.32, VY - 0.58, 0.72), (VX + 0.32, VY + 0.58, 0.78), STEEL, (46, 44, 48))
# Two tiered dark-iron trays with softly glowing cream votive candles
vm.box((VX - 0.24, VY - 0.52, 0.78), (VX + 0.04, VY + 0.52, 0.96), STEEL, (54, 52, 56))
for row_x, row_z in ((VX + 0.16, 0.78), (VX - 0.10, 0.96)):
    for cy in np.linspace(VY - 0.42, VY + 0.42, 6):
        vm.rod((row_x, cy, row_z), (row_x, cy, row_z + 0.075), 0.030, PAINT, (238, 224, 198), sides=8)
        vm.rod((row_x, cy, row_z + 0.075), (row_x, cy, row_z + 0.115), 0.014, PAINT, (255, 196, 74), sides=6, end_radius=0.004)
# Brass offering box slot mounted on the side
vm.box((VX + 0.24, VY - 0.08, 0.46), (VX + 0.34, VY + 0.08, 0.68), STEEL, BRASS)
vm.solid((VX - 0.32, VY - 0.58, 0.0), (VX + 0.34, VY + 0.58, 1.05))

# Bulletin & Offering Console Table (south side of vestibule, x = -5.80, y = -1.85)
TX, TY = -5.80, -1.85
vm.box((TX - 0.36, TY - 0.68, 0.74), (TX + 0.36, TY + 0.68, 0.80), OAK_T, WALNUT)
for lx in (TX - 0.32, TX + 0.26):
    for ly in (TY - 0.62, TY + 0.56):
        vm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.74), OAK_T, OAK_DARK)
# Stacked Sunday bulletins
for k in range(3):
    vm.box((TX - 0.18 + k * 0.015, TY - 0.46 + k * 0.01, 0.80 + k * 0.02),
           (TX + 0.10 + k * 0.015, TY - 0.16 + k * 0.01, 0.818 + k * 0.02), PAINT, CREAM)
# Brass offering plate
vm.rod((TX + 0.04, TY + 0.22, 0.80), (TX + 0.04, TY + 0.22, 0.84), 0.13, STEEL, BRASS, sides=10, end_radius=0.16)
vm.rod((TX + 0.04, TY + 0.22, 0.84), (TX + 0.04, TY + 0.22, 0.846), 0.125, PAINT, BURGUNDY, sides=10)
vm.solid((TX - 0.36, TY - 0.68, 0.0), (TX + 0.36, TY + 0.68, 0.85))

# Framed Parish Notice Board on west wall just above bulletin table
vm.box((X0, TY - 0.48, 1.38), (X0 + 0.055, TY + 0.48, 2.52), OAK_T, WALNUT)
vm.face([(X0 + 0.06, TY - 0.43, 1.43), (X0 + 0.06, TY + 0.43, 1.43),
         (X0 + 0.06, TY + 0.43, 2.47), (X0 + 0.06, TY - 0.43, 2.47)],
        (1, 0, 0), 'cb_notice', (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])

vest.mesh.make()

# Small potted flower on the bulletin table
prop(2253, TX - 0.08, TY + 0.50, 0, z=F + 0.80 + 0.27, collide=False)

# ---------------------------------------------------------------------------------------------------- north-east vestry / sacristy
# Pastor's oak writing desk against the east wall (facing west into room), keeping north window V1 completely clear!
desk = sets.Set(p, 'vestry desk', (VX1 - 0.02, 6.45, CH), 180, 500)
dm = desk.mesh
dm.box((-0.72, -0.78, 0.72), (0.72, -0.02, 0.77), OAK_T, WALNUT)
dm.box((-0.70, -0.74, 0.0), (-0.30, -0.04, 0.72), OAK_T, OAK_DARK)
dm.box((0.30, -0.74, 0.0), (0.70, -0.04, 0.72), OAK_T, OAK_DARK)
dm.box((-0.30, -0.10, 0.22), (0.30, -0.04, 0.72), OAK_T, (118, 76, 44))
# Open sermon binder & stack of parish notes
dm.box((-0.18, -0.58, 0.77), (0.24, -0.26, 0.80), PAINT, CREAM,
       faces={'z': dict(texture='cb_bible', colour=(255, 255, 255), fit=True)})
dm.box((-0.56, -0.44, 0.77), (-0.32, -0.16, 0.80), PAINT, (238, 232, 214))
# Brass banker's desk lamp
dm.rod((0.50, -0.20, 0.77), (0.50, -0.20, 0.81), 0.085, STEEL, BRASS, sides=8)
dm.rod((0.50, -0.20, 0.81), (0.50, -0.20, 1.08), 0.014, STEEL, BRASS, sides=6)
dm.box((0.40, -0.28, 1.08), (0.60, -0.12, 1.15), PAINT, (38, 96, 56))
dm.solid((-0.72, -0.78, 0.0), (0.72, 0.0, 0.77))
desk.occupies((-0.72, -0.78, 0.0), (0.72, 0.0, 1.18))
dm.make()

sets.telephone(p, (VX1 - 0.30, 5.95, CH + 0.77), 180, (46, 44, 48), seed=501)
sets.cup(p, (VX1 - 0.50, 6.80, CH + 0.77), 180, (242, 236, 224), mug=True, seed=502)
# Pastor's swivel chair (1714 front is -y -> facing 0 looks +x east toward the desk!)
# Add an explicit solid box because kb_swivelchair1 has weak game collision.
_ch = sets.Set(p, 'vestry chair', (VX1 - 1.24, 6.45, CH), 0, 505)
_ch.game(1714, 0, 0, 0)
_ch.mesh.solid((-0.30, -0.32, 0.0), (0.30, 0.28, 0.95))
_ch.mesh.make()

# Oak bookshelf against west vestry wall (1742 front is -y -> facing 0 looks +x east; shifted cleanly inside VX0=5.20!)
prop(1742, VX0 + 0.20, 6.60, 0, z=CH)

# Coffee & fellowship cabinet against south-west vestry wall (clear of archway 6.50..7.55!)
cab = sets.Set(p, 'vestry coffee', (5.75, VY0 + 0.16, CH), 90, 510)
cbm = cab.mesh
cbm.box((-0.44, -0.52, 0.0), (0.44, -0.02, 0.80), OAK_T, OAK_DARK)
cbm.box((-0.47, -0.55, 0.80), (0.47, -0.02, 0.85), OAK_T, WALNUT)
cbm.solid((-0.47, -0.55, 0.0), (0.47, 0.0, 0.85))
cab.occupies((-0.47, -0.55, 0.0), (0.47, 0.0, 1.40))
cbm.make()
prop(2500, 5.75, VY0 + 0.44, 90, z=CH + 0.85, collide=False)
sets.cup(p, (6.05, VY0 + 0.42, CH + 0.85), 90, CREAM, mug=True, seed=511)

# Framed Bayside coastal picture in the vestry (real game map photo!)
sets.picture(p, (VX1 - 0.01, 5.30, CH), 180,
             image=pictures.state_map((-2900, 2100), (-2100, 2700), (512, 384)),
             width=0.72, height=0.54, z=1.72, mount=0.03, frame=OAK_DARK)

# ---------------------------------------------------------------------------------------------------- hanging ceiling lamps
sets.ceiling_lamps(p, (-0.50, YC, F), 270, H - F, rows=2, columns=3, spacing=(4.2, 4.4), style='shade', colour=(255, 238, 198))
sets.ceiling_lamps(p, (7.15, 6.40, CH), 270, VH - CH, rows=1, columns=1, spacing=(2.0, 2.0), style='shade', colour=(255, 238, 198))

# ---------------------------------------------------------------------------------------------------- people (4 locals)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=F):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.4), *local(X1, VY1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ChapelBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Crowd.ChapelBayside]
Radius=50
Center=%s
''' % (box, ANGLE % 360, node(1.5, YC))

CROWD = [
    (147, (6.36, 2.25), 90, 'COP_AMBIENT, Coplook_watch', CH),        # Rev. Hale standing at the lectern, facing west
    (196, (-0.88, 2.75), 270, 'PED, SEAT_idle', F),                    # parishioner seated in north pew row 2, facing east
    (158, (0.72, -1.65), 270, 'INT_OFFICE, OFF_Sit_Read', F),          # parishioner reading hymnal in south pew row 3, facing east
    (198, (-4.96, 2.95), 90, 'COP_AMBIENT, Coplook_think', F),         # visitor quietly praying at votive candles, facing west
]
p.ini += ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, z + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim, z) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-8.80, DOOR_C, -6.0)
p.opening((-6.597, DOOR_OPEN[0], F), (X0, DOOR_OPEN[1], DOOR_OPEN[3]), axis=0)
for a, b in NORTH_SG:
    p.opening((a, Y1, SG_SILL), (b, 5.056, SG_HEAD), axis=1)
for a, b in SOUTH_WINS:
    p.opening((a, -3.95, SOUTH_SILL), (b, Y0, SOUTH_HEAD), axis=1)
for a, b in EAST_WINS:
    p.opening((X1, a, EAST_SILL), (9.503, b, EAST_HEAD), axis=0)
p.opening((VESTRY_WIN[0], VY1, VESTRY_SILL), (VESTRY_WIN[1], 8.053, VESTRY_HEAD), axis=1)

p.goals = {
    'west door inside': local(-5.10, DOOR_C, F + 0.25),
    'votive stand': local(-4.75, 2.95, F + 0.25),
    'bulletin table': local(-4.75, -1.85, F + 0.25),
    'center aisle': local(0.80, YC, F + 0.25),
    'north aisle': local(0.80, 4.45, F + 0.25),
    'south aisle': local(0.80, -3.35, F + 0.25),
    'altar front': local(7.25, YC, CH + 0.25),
    'pulpit': local(5.75, 2.25, F + 0.25),
    'hymn board': local(5.85, -1.35, F + 0.25),
    'organ bench': local(5.52, -1.95, F + 0.25),
    'vestry center': local(7.05, 6.45, CH + 0.25),
    'vestry desk': local(7.45, 6.45, CH + 0.25),
}

EYES = [local(*q) for q in (
    (-5.10, DOOR_C, F + 1.65),
    (-3.40, YC, F + 1.65),
    (1.20, YC, F + 1.65),
    (5.20, YC, F + 1.65),
    (7.30, YC, CH + 1.65),
    (7.05, 6.45, CH + 1.65),
    (1.00, 4.45, F + 1.65),
    (1.00, -3.35, F + 1.65),
    (5.52, -1.95, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-18.5, 0.55, -2.5), (-6.3, 0.55, -2.8), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((1.40, 1.30, 17.5), (1.40, 1.35, F), (1280, 800), 56, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-5.55, YC, F + 1.72), (8.40, YC, CH + 1.35), (1280, 800), 76)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((5.35, 2.35, F + 1.85), (-5.80, -0.10, F + 1.25), (1280, 800), 78)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    vestry = look((6.55, 5.08, CH + 1.72), (8.05, 6.85, CH + 0.92), (1280, 800), 86)
    vestry.save(os.path.join(folder, 'vestry.png'))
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
