"""High Mesa Cattle Ranch House in Bone County: the west wing of des_ranch (Toreno's ranch house).

A lived-in 1992 desert cattle ranch house entered from the existing center A-frame room through the painted double wooden
doors on its west wall (`ws_wood_doors1`). Inside, a wide timber post-and-beam archway connects two warm, rustic bays:
- East bay (big ranch kitchen & mess hall): long rough-hewn trestle table with six wooden chairs, coffee percolator and
  enamel mugs, an antique black cast-iron wood-burning cookstove/range with flue pipe, copper kettle and skillet, farmhouse
  porcelain sink & prep counter, vintage refrigerator, pantry shelves, and a coffee sideboard with a quiet tabletop radio
  playing K-Rose.
- West bay (great room, hearth & tack corner): full-height rough fieldstone wall aligned with the exterior stone chimney,
  open hearth fireplace with deep soot firebox, glowing embers and charred logs, heavy timber mantel & sculpted longhorn
  steer skull, matching brown leather sofa and armchair, wooden rocking chair, slab coffee table, opaque organic cowhide
  rugs, wagon-wheel chandelier hanging from thick rough-hewn ceiling beams, two sculpted Western saddles on a heavy log
  saddle rail, coiled lariat ropes, oak rain barrel, faded desert rodeo photographs, and delicate dusty sunlight streaming
  through the south window.

All three existing painted windows in the west wing are cut cleanly with real clear glass, timber mullions, sills, and
simple woven curtains. Toreno's center room, front/north porches, and the four main.scm pickups remain untouched.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import cut
import dff
import life
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('RanchDesert', 'des_ranch', (-687, 938), 102720, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of des_ranch (aligned with world axes; origin at -688.117, 939.180, 11.125):
# Floor matches Toreno's center A-frame room (z = 1.508) — ~1.5 m above the Bone County desert ground!
F = 1.51
H = 4.65                       # 3.14 m lofty ceiling under upper floor at z = 4.70

# Bay W1 (East: Kitchen & Long Mess Table)
W1_X0, W1_X1 = -10.58, -4.85   # 5.73 m wide
W1_Y0, W1_Y1 = -3.28, 4.42     # 7.70 m deep

# Bay W2 (West: Great Room, Stone Fireplace & Tack Rail)
W2_X0, W2_X1 = -17.24, -10.58  # 6.66 m wide
W2_Y0, W2_Y1 = -2.23, 3.35     # 5.58 m deep

# Outer wall faces of des_ranch (measured directly from the model)
EAST_OUT = -4.672              # ws_wood_doors1 face (center room inner face is -4.570)
EAST_TRIM = -4.570             # outer face of ws_doorframe in center room
WEST_OUT = -17.46              # exterior west log wall (stone chimney outside is -18.24..-17.20)
W1_N_OUT, W1_S_OUT = 4.62, -3.49
W2_N_OUT, W2_S_OUT = 3.55, -2.43

# Existing double door opening in west wall of center room (ws_wood_doors1: y = -1.102..1.898, z = 1.508..4.008)
# Clear doorway sized so the two 0.95 x 2.10 m 'dark' leaves overlap jambs & lintel by >= 2.5 cm cleanly!
DOOR_RAW = (-1.102, 1.898, 4.008)
DOOR_C = 0.398
DOOR_WIDE = 1.84               # 2 leaves * 0.95 m = 1.90 m -> 3.0 cm overlap on each jamb!
DOOR_Y0, DOOR_Y1 = DOOR_C - DOOR_WIDE / 2, DOOR_C + DOOR_WIDE / 2   # -0.522 .. +1.318
DOOR_TOP = F + 2.065           # 3.575 (leaves are 2.10 m -> 3.5 cm overlap on top!)

# Exact painted window bounds measured from des_ranch
WN1 = (-9.234, -7.648, 2.320, 3.891)      # Bay W1 north: newindow11128
WN2 = (-14.906, -13.328, 2.320, 3.891)    # Bay W2 north: newindow11128
WS2 = (-15.062, -13.523, 2.367, 3.734)    # Bay W2 south: sw_window02

# ---------------------------------------------------------------------------------------------------- textures
p.texture('rn_log', like=('des_ranch', 'des_logwall'))
p.texture('rn_stone', like=('des_ranch', 'des_ranchwall1'))


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# Wide worn honey-pine ranch floorboards (NOT checked, NOT dirt!)
rng = np.random.RandomState(21)
fl = np.zeros((256, 256, 3), dtype=float)
fl[:, :] = (138, 96, 58)
plank_h = 32
for row in range(8):
    y0, y1 = row * plank_h, (row + 1) * plank_h
    tint = rng.uniform(-16, 16)
    fl[y0:y1, :] += np.array([tint * 1.1, tint * 0.85, tint * 0.55])
    for _ in range(18):
        gy = rng.randint(y0 + 2, y1 - 2)
        fl[gy:gy + 1, :] += rng.uniform(-12, 6)
    fl[y0:y0 + 2, :] = (54, 34, 20)
    jx = (row * 83 + 47) % 256
    fl[y0:y1, jx:jx + 2] = (54, 34, 20)
    for ny in (y0 + 8, y1 - 9):
        for nx in ((jx - 6) % 256, (jx + 6) % 256):
            fl[ny:ny + 2, nx:nx + 2] = (42, 34, 28)
fl += rng.normal(0, 4.0, (256, 256, 1))
FLOOR_T = p.texture('rn_floor', Image.fromarray(np.clip(fl, 0, 255).astype(np.uint8)), plain=True)

# Separate weathered dark-timber texture for baseboards/hearth cap (keeps floor/ceiling textures distinct!)
sl = np.zeros((128, 128, 3), dtype=float)
sl[:, :] = (118, 108, 94)
for y in range(128):
    sl[y, :] += rng.uniform(-6, 6)
sl += rng.normal(0, 5.0, (128, 128, 1))
SLAB_T = p.texture('rn_slab', Image.fromarray(np.clip(sl, 0, 255).astype(np.uint8)), plain=True)

# Rough-hewn dark timber for ceiling beams, posts, mantel, saddle rail, table
bm = np.zeros((128, 128, 3), dtype=float)
bm[:, :] = (88, 58, 36)
for y in range(128):
    bm[y, :] += rng.uniform(-7, 7)
for _ in range(28):
    gy = rng.randint(0, 128)
    bm[gy:gy + 2, :] -= rng.uniform(6, 18)
bm += rng.normal(0, 4.5, (128, 128, 1))
BEAM_T = p.texture('rn_beam', Image.fromarray(np.clip(bm, 0, 255).astype(np.uint8)), plain=True)

# Aged warm cream limewash plaster ceiling (between thick beams — NOT gun_ceiling1128!)
cl_arr = rng.normal(0, 4.5, (128, 128, 1)).repeat(3, 2) + np.array([224, 212, 188])
CEIL_T = p.texture('rn_ceil', Image.fromarray(np.clip(cl_arr, 0, 255).astype(np.uint8)), plain=True)

# Plain tintable weathered paint/porcelain/bone texture
pt_arr = rng.normal(232, 6, (64, 64, 1)).repeat(3, 2)
PAINT_T = p.texture('rn_paint', Image.fromarray(np.clip(pt_arr, 0, 255).astype(np.uint8)), plain=True)

# Cast iron & deep soot textures
IRON_T = p.texture('rn_iron', Image.fromarray(np.clip(rng.normal(52, 6, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)
SOOT_T = p.texture('rn_soot', Image.fromarray(np.clip(rng.normal(18, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# Rich tooled saddle leather texture (warm russet-brown grain)
lth = np.zeros((128, 128, 3), dtype=float)
lth[:, :] = (132, 74, 38)
lth += rng.normal(0, 8, (128, 128, 1))
for y in range(0, 128, 16):
    lth[y:y + 1, :] -= 18
SADDLE_T = p.texture('rn_saddle', Image.fromarray(np.clip(lth, 0, 255).astype(np.uint8)), plain=True)

# Warm oak stave barrel texture
brl = np.zeros((128, 128, 3), dtype=float)
brl[:, :] = (128, 82, 46)
for x in range(0, 128, 16):
    brl[:, x:x + 16] += rng.uniform(-12, 12)
    brl[:, x:x + 2] = (54, 32, 18)
brl += rng.normal(0, 4.5, (128, 128, 1))
BARREL_T = p.texture('rn_barrel', Image.fromarray(np.clip(brl, 0, 255).astype(np.uint8)), plain=True)

# Warm Navajo-striped woven saddle blanket
blk = Image.new('RGB', (128, 128), (172, 150, 118))
db = ImageDraw.Draw(blk)
for y, h, col in (
    (0, 14, (132, 46, 34)), (14, 6, (226, 212, 182)), (20, 8, (48, 66, 74)),
    (52, 24, (132, 46, 34)), (60, 8, (226, 212, 182)),
    (100, 8, (48, 66, 74)), (108, 6, (226, 212, 182)), (114, 14, (132, 46, 34)),
):
    db.rectangle((0, y, 127, y + h), fill=col)
for x in range(8, 128, 32):
    db.polygon([(x + 12, 56), (x + 22, 64), (x + 12, 72), (x + 2, 64)], fill=(214, 174, 92))
b_arr = np.asarray(blk, float) + rng.normal(0, 5, (128, 128, 1))
BLANKET_T = p.texture('rn_blanket', Image.fromarray(np.clip(b_arr, 0, 255).astype(np.uint8)), plain=True)

# Woven red-and-cream table runner / drapes
run_im = Image.new('RGB', (128, 128), (222, 206, 176))
dr = ImageDraw.Draw(run_im)
for y in (10, 20, 102, 112):
    dr.rectangle((0, y, 127, y + 6), fill=(138, 44, 34))
dr.rectangle((0, 58, 127, 70), fill=(122, 52, 36))
for x in range(0, 128, 16):
    dr.line((x, 0, x, 127), fill=(192, 176, 148), width=1)
RUNNER_T = p.texture('rn_runner', Image.fromarray(np.clip(np.asarray(run_im, float) + rng.normal(0, 4, (128, 128, 1)), 0, 255).astype(np.uint8)), plain=True)


def make_opaque_cowhide(name, base_rgb, patch_rgb, seed_val):
    """Fully opaque (alpha=255) rich cowhide coat texture — used on an organic sculpted polygon rug so zero alpha issues!"""
    w, h = 256, 256
    im = Image.new('RGB', (w, h), base_rgb)
    d = ImageDraw.Draw(im)
    r_ = np.random.RandomState(seed_val)
    for _ in range(14):
        cx, cy = r_.randint(24, 232), r_.randint(24, 232)
        rx, ry = r_.randint(22, 56), r_.randint(18, 48)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=patch_rgb)
    arr = np.asarray(im, float) + r_.normal(0, 6.0, (h, w, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


HIDE1_T = make_opaque_cowhide('rn_hide1', (236, 224, 200), (76, 44, 26), 41)
HIDE2_T = make_opaque_cowhide('rn_hide2', (228, 212, 182), (132, 70, 34), 42)


def sign_img(name, size, bg, lines, border=None, face='georgiab'):
    w, h = size
    im = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 32))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return p.texture(name, im)


PLAQUE_T = sign_img('rn_plaque', (512, 128), (68, 44, 28), [
    (0.42, 'HIGH MESA RANCH', 0.42, (236, 212, 158)),
    (0.76, 'BONE COUNTY  -  EST. 1938', 0.17, (198, 174, 134)),
], border=(186, 148, 86))

RODEO_POSTER = Image.new('RGB', (256, 256), (232, 214, 176))
dp = ImageDraw.Draw(RODEO_POSTER)
dp.rectangle((8, 8, 247, 247), outline=(92, 42, 26), width=5)
dp.rectangle((16, 16, 239, 239), outline=(66, 46, 30), width=2)
dp.text((128, 38), 'BONE COUNTY', font=font(22, 'georgiab'), fill=(128, 40, 26), anchor='mm')
dp.text((128, 70), 'ROUNDUP', font=font(32, 'georgiab'), fill=(48, 32, 22), anchor='mm')
dp.line((32, 92, 224, 92), fill=(128, 40, 26), width=3)
dp.text((128, 114), 'AUGUST 1992', font=font(18, 'arialbd'), fill=(66, 46, 30), anchor='mm')
dp.text((128, 146), 'Bronc Riding', font=font(16, 'arialbd'), fill=(48, 32, 22), anchor='mm')
dp.text((128, 170), 'Calf Roping  -  Barrels', font=font(15, 'arialbd'), fill=(48, 32, 22), anchor='mm')
dp.text((128, 198), 'High Mesa Arena', font=font(15, 'georgiab'), fill=(128, 40, 26), anchor='mm')
dp.text((128, 222), 'Coffee & BBQ 6 AM', font=font(14, 'arialbd'), fill=(66, 46, 30), anchor='mm')
RODEO_POSTER = Image.fromarray(np.clip(np.asarray(RODEO_POSTER, float) + rng.normal(0, 5, (256, 256, 1)), 0, 255).astype(np.uint8))
POSTER_T = p.texture('rn_rodeo', RODEO_POSTER)

brands = Image.new('RGB', (256, 256), (218, 196, 158))
dbr = ImageDraw.Draw(brands)
dbr.rectangle((5, 5, 250, 250), outline=(72, 48, 30), width=4)
dbr.text((128, 36), 'REGISTERED BRANDS', font=font(18, 'georgiab'), fill=(58, 36, 22), anchor='mm')
dbr.line((22, 56, 234, 56), fill=(92, 62, 38), width=2)
for bx, lbl in ((56, 'HIGH MESA'), (128, 'ROCKING V'), (200, 'SEVEN K')):
    dbr.text((bx, 206), lbl, font=font(11, 'arialbd'), fill=(62, 40, 26), anchor='mm')
dbr.text((56, 132), 'HM', font=font(34, 'georgiab'), fill=(42, 28, 20), anchor='mm')
dbr.line((34, 158, 78, 158), fill=(42, 28, 20), width=4)
dbr.text((128, 126), 'V', font=font(38, 'georgiab'), fill=(42, 28, 20), anchor='mm')
dbr.arc((102, 120, 154, 166), 15, 165, fill=(42, 28, 20), width=4)
dbr.text((200, 132), '7K', font=font(34, 'georgiab'), fill=(42, 28, 20), anchor='mm')
dbr.line((178, 102, 222, 102), fill=(42, 28, 20), width=4)
BRANDS_T = p.texture('rn_brands', brands)


def faded_photo(name, eye, target, fov=58):
    im = pictures.photo(eye, target, (256, 256), fov).convert('RGB')
    gray = ImageOps.grayscale(im)
    sep = ImageOps.colorize(gray, (44, 30, 20), (232, 212, 174))
    arr = np.asarray(im, float) * 0.25 + np.asarray(sep, float) * 0.75
    arr = arr * 0.90 + 18.0
    yy, xx = np.mgrid[:256, :256]
    vig = 1.0 - 0.30 * (((xx - 128) / 128) ** 2 + ((yy - 128) / 128) ** 2)
    arr = np.clip(arr * vig[..., None], 0, 255).astype(np.uint8)
    return p.texture(name, Image.fromarray(arr))


PHOTO1_T = faded_photo('rn_photo1', (-660, 912, 15.0), (-688, 939, 14.2), fov=58)
PHOTO2_T = faded_photo('rn_photo2', (-718, 930, 14.5), (-688, 939, 14.5), fov=60)

# ---------------------------------------------------------------------------------------------------- colours
LOG_COL = (242, 226, 208)
STONE_COL = (232, 220, 204)
BEAM_COL = (210, 188, 162)
FRAME_COL = (82, 54, 34)
IRON_COL = (68, 70, 74)
BRASS_COL = (196, 154, 72)
CREAM_COL = (236, 228, 208)
RUST_COL = (146, 56, 40)
SAGE_COL = (92, 108, 86)
CURTAIN_COL = (214, 194, 158)
BONE_COL = (228, 218, 194)
SADDLE_DK = (104, 58, 30)
SADDLE_TN = (148, 88, 44)
ROPE_COL = (198, 174, 128)
BLUE_ENAMEL = (62, 98, 134)

# ---------------------------------------------------------------------------------------------------- room shell & rough-hewn beams
shell = sets.Set(p, 'ranch shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def log_wall(axis, at, a0, a1, facing, holes=(), tex='rn_log', col=LOG_COL, tile_sz=1.6):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, g0), pt(u0, g0)], normal, tex, col, tile_sz)
            z = max(z, g1)
    # Low slab baseboard + top timber wall plate (distinct textures keep floor vs ceiling separate!)
    for z0, z1, thick, tx, cl in ((F, F + 0.14, 0.03, SLAB_T, (176, 154, 128)), (H - 0.16, H, 0.08, BEAM_T, BEAM_COL)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tx, cl)


def solid_wall(axis, at, a0, a1, out, holes=(), depth=0.14):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + depth * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Wide pine plank floors (bridge collision cleanly across doorway to -4.55 so zero stand() gap!)
flat(W1_X0, W1_Y0, W1_X1, W1_Y1, F, True, FLOOR_T, 1.4)
flat(W2_X0, W2_Y0, W2_X1, W2_Y1, F, True, FLOOR_T, 1.4)
flat(W1_X1, DOOR_Y0 - 0.01, EAST_TRIM + 0.03, DOOR_Y1 + 0.01, F, True, FLOOR_T, 1.4)

# Floor solid slab (well above desert ground, bridging doorway cleanly to center room!)
m.solid((W2_X0 - 0.15, W2_Y0 - 0.15, F - 0.18), (W1_X0 + 0.02, W2_Y1 + 0.15, F))
m.solid((W1_X0, W1_Y0 - 0.15, F - 0.18), (EAST_OUT, W1_Y1 + 0.15, F))
m.solid((W1_X1 - 0.05, DOOR_Y0 - 0.02, F - 0.18), (EAST_TRIM + 0.08, DOOR_Y1 + 0.02, F))

# Warm limewash plaster ceiling
flat(W1_X0, W1_Y0, W1_X1, W1_Y1, H, False, CEIL_T, 2.0, light=1.12)
flat(W2_X0, W2_Y0, W2_X1, W2_Y1, H, False, CEIL_T, 2.0, light=1.12)
m.solid((W2_X0, W2_Y0, H), (W1_X0, W2_Y1, H + 0.12))
m.solid((W1_X0, W1_Y0, H), (W1_X1, W1_Y1, H + 0.12))

def beam_box(x0, y0, z0, x1, y1, z1):
    """Exposed ceiling beam box without the hidden top (+Z) face pressed against the ceiling."""
    m.box((x0, y0, z0), (x1, y1, z1), BEAM_T, BEAM_COL, skip='Z')


# Thick rough-hewn ceiling beams running N-S + longitudinal girder + archway framing posts & braces
for bx in (-15.70, -13.95, -12.20, -10.58):
    beam_box(bx - 0.13, W2_Y0, H - 0.28, bx + 0.13, W2_Y1, H)
for bx in (-9.10, -7.65, -6.20):
    beam_box(bx - 0.13, W1_Y0, H - 0.28, bx + 0.13, W1_Y1, H)
# Longitudinal girder sits flush against ceiling H (no hidden top face facing attic slab!)
m.box((W2_X0, 0.42, H - 0.34), (W1_X1, 0.70, H), BEAM_T, BEAM_COL, skip='Z')
for py in (W2_Y0, W2_Y1 - 0.22):
    m.box((W1_X0 - 0.18, py, F), (W1_X0 + 0.14, py + 0.22, H), BEAM_T, BEAM_COL, solid=True)
for py, sy in ((W2_Y0 + 0.22, 1), (W2_Y1 - 0.22, -1)):
    m.rod((W1_X0 - 0.02, py, H - 0.92), (W1_X0 - 0.02, py + sy * 0.68, H - 0.24), 0.09, BEAM_T, BEAM_COL, sides=4)
for px, py in ((W1_X1 - 0.18, W1_Y0), (W1_X1 - 0.18, W1_Y1 - 0.18), (W1_X0, W1_Y0), (W1_X0, W1_Y1 - 0.18)):
    m.box((px, py, F), (px + 0.18, py + 0.18, H), BEAM_T, BEAM_COL, skip='Z')

# Interior walls + solids
east_holes = [(DOOR_Y0, DOOR_Y1, F, DOOR_TOP)]
w1_n_holes = [(WN1[0], WN1[1], WN1[2], WN1[3])]
w2_n_holes = [(WN2[0], WN2[1], WN2[2], WN2[3])]
w2_s_holes = [(WS2[0], WS2[1], WS2[2], WS2[3])]

log_wall(0, W1_X1, W1_Y0, W1_Y1, -1, east_holes)
log_wall(1, W1_Y1, W1_X0, W1_X1, -1, w1_n_holes)
log_wall(1, W1_Y0, W1_X0, W1_X1, 1)
log_wall(0, W1_X0, W1_Y0, W2_Y0, 1)
log_wall(0, W1_X0, W2_Y1, W1_Y1, 1)
log_wall(1, W2_Y1, W2_X0, W2_X1, -1, w2_n_holes)
log_wall(1, W2_Y0, W2_X0, W2_X1, 1, w2_s_holes)
log_wall(0, W2_X0, W2_Y0, W2_Y1, 1, tex='rn_stone', col=STONE_COL, tile_sz=1.8)

solid_wall(0, W1_X1, W1_Y0, W1_Y1, 1, east_holes, depth=0.18)
solid_wall(1, W1_Y1, W1_X0, W1_X1, 1, w1_n_holes, depth=0.20)
solid_wall(1, W1_Y0, W1_X0, W1_X1, -1, depth=0.21)
solid_wall(0, W1_X0, W1_Y0, W2_Y0, -1, depth=0.20)
solid_wall(0, W1_X0, W2_Y1, W1_Y1, -1, depth=0.20)
solid_wall(1, W2_Y1, W2_X0, W2_X1, 1, w2_n_holes, depth=0.20)
solid_wall(1, W2_Y0, W2_X0, W2_X1, -1, w2_s_holes, depth=0.20)
solid_wall(0, W2_X0, W2_Y0, W2_Y1, -1, depth=0.22)

# Solid dark-timber doorway surround filling the exact difference between ws_wood_doors1 (3.0x2.5) and our 1.84x2.065 opening
# Reaches flush to EAST_TRIM (-4.570) and slightly into floor/jambs so ZERO slits show from Toreno's center room!
m.box((W1_X1 - 0.02, DOOR_RAW[0] - 0.05, F - 0.04), (EAST_TRIM + 0.01, DOOR_Y0 + 0.005, DOOR_RAW[2] + 0.04), BEAM_T, BEAM_COL, solid=True)
m.box((W1_X1 - 0.02, DOOR_Y1 - 0.005, F - 0.04), (EAST_TRIM + 0.01, DOOR_RAW[1] + 0.05, DOOR_RAW[2] + 0.04), BEAM_T, BEAM_COL, solid=True)
m.box((W1_X1 - 0.02, DOOR_Y0 - 0.02, DOOR_TOP - 0.005), (EAST_TRIM + 0.01, DOOR_Y1 + 0.02, DOOR_RAW[2] + 0.04), BEAM_T, BEAM_COL, solid=True)
# Interior trim casing around doorway in Bay W1
m.box((W1_X1 - 0.04, DOOR_Y0 - 0.12, F), (W1_X1 + 0.01, DOOR_Y0 + 0.01, DOOR_TOP + 0.14), BEAM_T, BEAM_COL)
m.box((W1_X1 - 0.04, DOOR_Y1 - 0.01, F), (W1_X1 + 0.01, DOOR_Y1 + 0.12, DOOR_TOP + 0.14), BEAM_T, BEAM_COL)
m.box((W1_X1 - 0.04, DOOR_Y0 - 0.12, DOOR_TOP - 0.01), (W1_X1 + 0.01, DOOR_Y1 + 0.12, DOOR_TOP + 0.14), BEAM_T, BEAM_COL)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & double ranch door
sets.glass(p)
frames = sets.Set(p, 'window frames', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'window glass', (0, 0, 0), 270, 2)


def build_window(x0, x1, z0, z1, pane_y, inner_y, facing_in):
    fm, gm = frames.mesh, glass.mesh
    fm.box((x0, pane_y - 0.045, z0), (x1, pane_y + 0.045, z0 + 0.055), BEAM_T, BEAM_COL)
    fm.box((x0, pane_y - 0.045, z1 - 0.055), (x1, pane_y + 0.045, z1), BEAM_T, BEAM_COL)
    fm.box((x0, pane_y - 0.045, z0), (x0 + 0.055, pane_y + 0.045, z1), BEAM_T, BEAM_COL)
    fm.box((x1 - 0.055, pane_y - 0.045, z0), (x1, pane_y + 0.045, z1), BEAM_T, BEAM_COL)
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    fm.box((xm - 0.025, pane_y - 0.03, z0 + 0.05), (xm + 0.025, pane_y + 0.03, z1 - 0.05), BEAM_T, BEAM_COL)
    fm.box((x0 + 0.05, pane_y - 0.03, zm - 0.025), (x1 - 0.05, pane_y + 0.03, zm + 0.025), BEAM_T, BEAM_COL)
    sy0, sy1 = sorted((inner_y, inner_y + facing_in * 0.11))
    fm.box((x0 - 0.08, sy0, z0 - 0.05), (x1 + 0.08, sy1, z0 + 0.01), BEAM_T, (218, 192, 156))
    q = [(x0, pane_y, z0), (x1, pane_y, z0), (x1, pane_y, z1), (x0, pane_y, z1)]
    gm.face(q, (0, facing_in, 0), 'a51_glass', (220, 224, 218), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    gm.solid((x0, pane_y - 0.025, z0), (x1, pane_y + 0.025, z1))
    cy = inner_y + facing_in * 0.09
    fm.rod((x0 - 0.24, cy, z1 + 0.12), (x1 + 0.24, cy, z1 + 0.12), 0.016, IRON_T, IRON_COL, sides=6)
    for cx0, cx1 in ((x0 - 0.20, x0 + 0.12), (x1 - 0.12, x1 + 0.20)):
        c0, c1 = sorted((cy - 0.02, cy + 0.02))
        fm.box((cx0, c0, z0 - 0.14), (cx1, c1, z1 + 0.10), RUNNER_T, CURTAIN_COL)


build_window(*WN1, W1_N_OUT - 0.06, W1_Y1, -1)
build_window(*WN2, W2_N_OUT - 0.06, W2_Y1, -1)
build_window(*WS2, W2_S_OUT + 0.06, W2_Y0, 1)
frames.mesh.make()
glass.mesh.make(glass=True)

# Double dark-plank ranch door (leaves are 0.95 m wide x 2.10 m high; hung 1.902 m apart so they overlap jambs by 3 cm each side!)
door_s = p.door('dark', (-4.71, DOOR_C - 0.951, F), 90)
door_n = p.door('dark', (-4.71, DOOR_C + 0.951, F), 270)

# ---------------------------------------------------------------------------------------------------- cut des_ranch
vis_holes = [
    ((W1_X1 - 0.02, DOOR_RAW[0] - 0.01, F - 0.01), (-4.55, DOOR_RAW[1] + 0.01, DOOR_RAW[2] + 0.01)),
    ((WN1[0], W1_Y1 - 0.02, WN1[2]), (WN1[1], W1_N_OUT + 0.05, WN1[3])),
    ((WN2[0], W2_Y1 - 0.02, WN2[2]), (WN2[1], W2_N_OUT + 0.05, WN2[3])),
    ((WS2[0], W2_S_OUT - 0.05, WS2[2]), (WS2[1], W2_Y0 + 0.02, WS2[3])),
]
col_holes = [
    ((W1_X1 - 0.04, DOOR_RAW[0] - 0.02, F - 0.02), (-4.52, DOOR_RAW[1] + 0.02, DOOR_RAW[2] + 0.02)),
    ((WN1[0], W1_Y1 - 0.04, WN1[2]), (WN1[1], W1_N_OUT + 0.08, WN1[3])),
    ((WN2[0], W2_Y1 - 0.04, WN2[2]), (WN2[1], W2_N_OUT + 0.08, WN2[3])),
    ((WS2[0], W2_S_OUT - 0.08, WS2[2]), (WS2[1], W2_Y0 + 0.04, WS2[3])),
]

ROOM1 = ((W1_X0 - 0.05, W1_Y0 - 0.05, F + 0.01), (W1_X1 + 0.05, W1_Y1 + 0.05, H - 0.02))
ROOM2 = ((W2_X0 - 0.05, W2_Y0 - 0.05, F + 0.01), (W2_X1 + 0.05, W2_Y1 + 0.05, H - 0.02))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM1, **p.in_building(B))
    q = cut.part(q, *ROOM2, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

LOG_UV = 0.25
# Doorway reveal: drop the bottom face (normal +z) so it never z-fights our pine threshold floor!
_df = cut.frame((W1_X1, DOOR_RAW[0], F), (-4.57, DOOR_RAW[1], DOOR_RAW[2]), 0, 'des_logwall', uv=LOG_UV)
_keep = np.array([np.cross(_df.v[t[1]] - _df.v[t[0]], _df.v[t[2]] - _df.v[t[0]])[2] <= 0.001 for t in _df.t])
parts.append(_df.keep(np.flatnonzero(_keep)))
parts.append(cut.frame((WN1[0], W1_Y1, WN1[2]), (WN1[1], W1_N_OUT, WN1[3]), 1, 'des_logwall', uv=LOG_UV))
parts.append(cut.frame((WN2[0], W2_Y1, WN2[2]), (WN2[1], W2_N_OUT, WN2[3]), 1, 'des_logwall', uv=LOG_UV))
parts.append(cut.frame((WS2[0], W2_S_OUT, WS2[2]), (WS2[1], W2_Y0, WS2[3]), 1, 'des_logwall', uv=LOG_UV))

solid = cut.collision(B.collision, *ROOM1, **p.in_building(B))
solid = cut.collision(solid, *ROOM2, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d' % number, (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def hang(x, y, z, facing, texture, width, height, name, frame=True):
    s = sets.Set(p, 'art ' + name, (x, y, F), facing, 33)
    hm = s.mesh
    if frame:
        hm.box((-width / 2 - 0.04, -0.045, z - F - height / 2 - 0.04),
               (width / 2 + 0.04, -0.005, z - F + height / 2 + 0.04), BEAM_T, FRAME_COL)
    hm.face([(-width / 2, -0.048, z - F - height / 2), (width / 2, -0.048, z - F - height / 2),
             (width / 2, -0.048, z - F + height / 2), (-width / 2, -0.048, z - F + height / 2)],
            (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    hm.make()


def enamel_mug(mesh, x, y, z, col=BLUE_ENAMEL):
    """Crisp cylindrical enamel coffee mug with dark coffee inside and an attached side handle."""
    mesh.rod((x, y, z), (x, y, z + 0.095), 0.042, PAINT_T, col, sides=10)
    mesh.rod((x, y, z + 0.088), (x, y, z + 0.097), 0.036, PAINT_T, (48, 30, 18), sides=10)
    mesh.box((x + 0.038, y - 0.007, z + 0.022), (x + 0.062, y + 0.007, z + 0.076), PAINT_T, col)


def coffee_pot(mesh, x, y, z, col=BLUE_ENAMEL, tall=0.22):
    """Classic enamel ranch coffee percolator with wide base, lid dome, spout, and handle."""
    mesh.rod((x, y, z), (x, y, z + tall * 0.72), 0.082, PAINT_T, col, sides=10, end_radius=0.068)
    mesh.rod((x, y, z + tall * 0.72), (x, y, z + tall * 0.88), 0.068, PAINT_T, col, sides=10, end_radius=0.056)
    mesh.rod((x, y, z + tall * 0.88), (x, y, z + tall), 0.022, IRON_T, IRON_COL, sides=8)
    mesh.rod((x + 0.066, y, z + tall * 0.42), (x + 0.115, y, z + tall * 0.78), 0.016, PAINT_T, col, sides=6)
    mesh.box((x - 0.105, y - 0.01, z + tall * 0.25), (x - 0.068, y + 0.01, z + tall * 0.76), IRON_T, IRON_COL)


def cowhide_rug(cx, cy, sx, sy, texture, angle_deg=0):
    """Fully opaque sculpted organic cowhide silhouette on the floorboards (NO alpha cutouts, NEVER looks like dirt!)."""
    # Normalized cowhide silhouette around origin (-0.5..+0.5)
    pts_n = [
        (-0.08, 0.50), (0.08, 0.50), (0.16, 0.36),
        (0.42, 0.30), (0.50, 0.16), (0.36, 0.04),
        (0.32, -0.10), (0.38, -0.26),
        (0.50, -0.40), (0.38, -0.50), (0.20, -0.38),
        (0.08, -0.48), (-0.08, -0.48), (-0.20, -0.38),
        (-0.38, -0.50), (-0.50, -0.40),
        (-0.38, -0.26), (-0.32, -0.10), (-0.36, 0.04),
        (-0.50, 0.16), (-0.42, 0.30), (-0.16, 0.36),
    ]
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    to_w = lambda u, v: local(cx + (u * sx) * ca - (v * sy) * sa, cy + (u * sx) * sa + (v * sy) * ca, F + 0.014)
    verts = [to_w(0, 0)] + [to_w(u, v) for u, v in pts_n]
    uvs = [(0.5, 0.5)] + [(0.5 + u, 0.5 - v) for u, v in pts_n]
    n_pts = len(pts_n)
    # Reverse winding so normals point UP (+z) — visible from inside and straight above!
    tris = [[0, 1 + (i + 1) % n_pts, 1 + i] for i in range(n_pts)]
    norms = np.tile(np.array([[0, 0, 1.0]]), (len(verts), 1))
    day = np.full((len(verts), 4), 245, np.uint8)
    part = dff.Part(np.array(verts, float), np.array(tris), np.zeros(len(tris), int),
                    [dff.material(texture, (255, 255, 255, 255), (1.0, 0.0, 1.0))],
                    np.array(uvs, float), norms, day, day)
    # Build in building-local coords relative to (0, 0, 0)
    part.v = B.local(part.v)
    p.make([part], (0, 0, 0), name='ar_hide_%d' % (1 if 'hide1' in texture else 2))


def wagon_wheel_lamp(cx, cy, z_wheel, r=0.58, jars=6):
    wl = sets.Set(p, 'wagon wheel lamp', (cx, cy, F), 270, 80)
    wm = wl.mesh
    z0 = z_wheel - F
    z_top = H - F - 0.14
    segs = 16
    for i in range(segs):
        a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
        p0 = (r * math.cos(a0), r * math.sin(a0), z0)
        p1 = (r * math.cos(a1), r * math.sin(a1), z0)
        wm.rod(p0, p1, 0.042, BEAM_T, BEAM_COL, sides=6)
        wm.rod((p0[0] * 1.05, p0[1] * 1.05, z0), (p1[0] * 1.05, p1[1] * 1.05, z0), 0.015, IRON_T, IRON_COL, sides=4)
    wm.rod((0, 0, z0 - 0.09), (0, 0, z0 + 0.09), 0.095, BEAM_T, BEAM_COL, sides=8)
    wm.rod((0, 0, z0 - 0.095), (0, 0, z0 + 0.095), 0.10, IRON_T, IRON_COL, sides=8)
    for i in range(8):
        a = 2 * math.pi * i / 8
        wm.rod((0, 0, z0), (r * 0.96 * math.cos(a), r * 0.96 * math.sin(a), z0), 0.022, BEAM_T, BEAM_COL, sides=5)
    wm.rod((0, 0, z_top - 0.06), (0, 0, z_top + 0.02), 0.08, IRON_T, IRON_COL, sides=8)
    for i in range(4):
        a = 2 * math.pi * i / 4 + math.pi / 4
        wm.rod((r * math.cos(a), r * math.sin(a), z0 + 0.03), (0, 0, z_top - 0.04), 0.010, IRON_T, IRON_COL, sides=4)
    for i in range(jars):
        a = 2 * math.pi * i / jars
        lx, ly = r * math.cos(a), r * math.sin(a)
        wm.rod((lx, ly, z0 + 0.03), (lx, ly, z0 + 0.07), 0.048, IRON_T, IRON_COL, sides=8)
        wm.rod((lx, ly, z0 + 0.07), (lx, ly, z0 + 0.21), 0.052, PAINT_T, (255, 224, 152), sides=8)
        wm.rod((lx, ly, z0 + 0.21), (lx, ly, z0 + 0.24), 0.042, IRON_T, IRON_COL, sides=8)
    wm.make()


# ---------------------------------------------------------------------------------------------------- BAY W2: stone fireplace & great room
FP_Y = -0.68
fp = sets.Set(p, 'stone fireplace', (W2_X0, FP_Y, F), 0, 100)
fm = fp.mesh
# Raised rough stone hearth apron + stone slab cap (uses SLAB_T so distinct from ceiling beams!)
fm.box((-1.38, -0.92, 0.0), (1.38, -0.01, 0.22), 'rn_stone', STONE_COL, tile=1.3)
fm.box((-1.42, -0.96, 0.22), (1.42, -0.01, 0.28), SLAB_T, (162, 148, 132))
# Stone fireplace cheeks surrounding real deep soot-black open firebox
fm.box((-1.28, -0.74, 0.28), (-0.72, -0.01, 1.56), 'rn_stone', STONE_COL, tile=1.3)
fm.box((0.72, -0.74, 0.28), (1.28, -0.01, 1.56), 'rn_stone', STONE_COL, tile=1.3)
fm.box((-0.72, -0.18, 0.28), (0.72, -0.01, 1.56), SOOT_T, (18, 14, 12))
fm.box((-0.72, -0.72, 0.28), (0.72, -0.18, 0.30), SOOT_T, (26, 20, 16))
fm.box((-1.28, -0.74, 1.26), (1.28, -0.01, 1.62), 'rn_stone', STONE_COL, tile=1.3)
# Heavy tapered stone chimney breast rising straight into the ceiling beams
fm.box((-1.12, -0.62, 1.62), (1.12, -0.01, 2.38), 'rn_stone', STONE_COL, tile=1.3)
fm.box((-0.94, -0.52, 2.38), (0.94, -0.01, H - F), 'rn_stone', STONE_COL, tile=1.3)
# Heavy rough-hewn timber mantel shelf + corbel brackets
fm.box((-1.38, -0.84, 1.58), (1.38, -0.54, 1.72), BEAM_T, BEAM_COL)
for cx in (-1.04, 1.04):
    fm.box((cx - 0.08, -0.80, 1.38), (cx + 0.08, -0.64, 1.58), BEAM_T, BEAM_COL)
# Iron grate, warm low ember bed & charred split oak logs (no spiky cones!)
for gx in (-0.42, -0.14, 0.14, 0.42):
    fm.box((gx - 0.02, -0.60, 0.29), (gx + 0.02, -0.26, 0.37), IRON_T, IRON_COL)
for ex, ey, er, col in (
    (-0.28, -0.40, 0.17, (218, 86, 24)), (0.02, -0.38, 0.22, (248, 128, 32)),
    (0.28, -0.42, 0.16, (206, 74, 20)), (-0.06, -0.46, 0.14, (255, 162, 46)),
):
    fm.box((ex - er, ey - er * 0.65, 0.30), (ex + er, ey + er * 0.65, 0.40), PAINT_T, col, light=1.9)
fm.rod((-0.44, -0.46, 0.44), (0.38, -0.34, 0.50), 0.072, BEAM_T, (58, 38, 24), sides=7)
fm.rod((-0.30, -0.32, 0.54), (0.42, -0.48, 0.46), 0.064, BEAM_T, (66, 44, 28), sides=7)
fm.rod((-0.14, -0.36, 0.42), (0.14, -0.36, 0.54), 0.052, PAINT_T, (252, 166, 46), sides=6)

# Stacked split cedar firewood on the north hearth wing
for row, rz in enumerate((0.34, 0.46, 0.58)):
    for lx in (0.92, 1.06, 1.20):
        fm.rod((lx, -0.66, rz), (lx, -0.22, rz), 0.058, BEAM_T, (148, 102, 64), sides=7)
# Wrought-iron fireplace tool stand on south hearth wing
fm.rod((-1.12, -0.68, 0.28), (-1.12, -0.68, 1.02), 0.018, IRON_T, IRON_COL, sides=6)
fm.rod((-1.12, -0.68, 0.28), (-1.12, -0.68, 0.31), 0.11, IRON_T, IRON_COL, sides=8)
fm.rod((-1.04, -0.68, 0.34), (-1.04, -0.68, 0.94), 0.010, IRON_T, IRON_COL, sides=4)
fm.rod((-1.20, -0.68, 0.34), (-1.20, -0.68, 0.92), 0.010, IRON_T, IRON_COL, sides=4)

# Bleached steer skull & wide curved longhorns mounted above the mantel on a cedar plaque
fm.box((-0.24, -0.56, 2.08), (0.24, -0.51, 2.52), BEAM_T, FRAME_COL)
fm.box((-0.11, -0.72, 2.18), (0.11, -0.56, 2.40), PAINT_T, BONE_COL)
fm.box((-0.06, -0.82, 2.08), (0.06, -0.64, 2.22), PAINT_T, BONE_COL)
fm.box((-0.10, -0.73, 2.26), (-0.04, -0.71, 2.31), SOOT_T, (28, 22, 18))
fm.box((0.04, -0.73, 2.26), (0.10, -0.71, 2.31), SOOT_T, (28, 22, 18))
for side in (-1, 1):
    fm.rod((side * 0.10, -0.62, 2.34), (side * 0.44, -0.66, 2.32), 0.036, PAINT_T, BONE_COL, sides=6, end_radius=0.026)
    fm.rod((side * 0.44, -0.66, 2.32), (side * 0.72, -0.74, 2.44), 0.026, PAINT_T, (216, 202, 174), sides=6, end_radius=0.016)
    fm.rod((side * 0.72, -0.74, 2.44), (side * 0.88, -0.80, 2.60), 0.016, PAINT_T, (164, 146, 118), sides=5, end_radius=0.006)

# Mantel props: brass hurricane lantern, coffee tin, enamel mug
fm.rod((-0.82, -0.68, 1.72), (-0.82, -0.68, 1.78), 0.07, IRON_T, BRASS_COL, sides=8)
fm.rod((-0.82, -0.68, 1.78), (-0.82, -0.68, 1.98), 0.058, PAINT_T, (252, 224, 152), sides=8)
fm.rod((-0.82, -0.68, 1.98), (-0.82, -0.68, 2.04), 0.068, IRON_T, BRASS_COL, sides=8)
fm.rod((0.76, -0.68, 1.72), (0.76, -0.68, 1.88), 0.065, PAINT_T, RUST_COL, sides=10)
enamel_mug(fm, 0.56, -0.68, 1.72, BLUE_ENAMEL)

fm.solid((-1.42, -0.96, 0), (1.42, 0, 2.0))
fp.occupies((-1.42, -0.96, 0), (1.42, 0, H - F))
fm.make()

# Opaque sculpted cowhide rugs (zero alpha!)
cowhide_rug(-14.65, -0.58, 2.80, 2.25, HIDE1_T, angle_deg=12)
cowhide_rug(-11.20, 0.55, 2.05, 1.55, HIDE2_T, angle_deg=-18)

# Slab coffee table (between sofa and hearth)
ct = sets.Set(p, 'coffee table', (-14.55, -0.58, F), 0, 102)
cm = ct.mesh
cm.box((-0.68, -0.36, 0.42), (0.68, 0.36, 0.48), FLOOR_T, (218, 192, 156))
for lx in (-0.54, 0.48):
    cm.box((lx, -0.28, 0.0), (lx + 0.06, 0.28, 0.42), BEAM_T, BEAM_COL)
cm.box((-0.52, -0.04, 0.14), (0.52, 0.04, 0.22), BEAM_T, BEAM_COL)
enamel_mug(cm, -0.24, 0.10, 0.48, BLUE_ENAMEL)
enamel_mug(cm, 0.22, -0.10, 0.48, CREAM_COL)
cm.box((-0.44, -0.22, 0.48), (-0.12, -0.02, 0.50), PAINT_T, (226, 214, 186))
cm.rod((0.36, 0.14, 0.48), (0.36, 0.14, 0.53), 0.11, PAINT_T, ROPE_COL, sides=10)
cm.solid((-0.68, -0.36, 0), (0.68, 0.36, 0.48))
ct.occupies((-0.68, -0.36, 0), (0.68, 0.36, 0.65))
cm.make()

# Matching warm brown leather sofa (1702 kb_couch06) & armchair (1705 kb_chair04) + rocking chair (2096) — cleanly separated!
prop(1702, -12.90, -0.78, 180)       # matching brown leather sofa facing west toward stone fireplace
prop(1705, -13.45, 1.82, 225)        # matching brown leather armchair angled SW toward hearth (1.2 m clear walkway!)
prop(2096, -15.35, 1.48, 255)        # wooden rocking chair in hearthside NW corner (clear of armchair & hearth apron!)

# Two sculpted Western leather saddles on a heavy rough-hewn log saddle rail (Bay W2 north wall, east of W_N2!)
sr = sets.Set(p, 'saddle rack', (-11.95, W2_Y1, F), 270, 110)
srm = sr.mesh
for lx in (-0.98, 0.98):
    srm.rod((lx, -0.66, 0.0), (lx, -0.44, 1.02), 0.052, BEAM_T, BEAM_COL, sides=6)
    srm.rod((lx, -0.22, 0.0), (lx, -0.44, 1.02), 0.052, BEAM_T, BEAM_COL, sides=6)
    srm.rod((lx, -0.60, 0.34), (lx, -0.28, 0.34), 0.036, BEAM_T, BEAM_COL, sides=5)
srm.rod((-1.10, -0.44, 1.02), (1.10, -0.44, 1.02), 0.068, BEAM_T, BEAM_COL, sides=8)
srm.rod((-1.00, -0.44, 0.34), (1.00, -0.44, 0.34), 0.038, BEAM_T, BEAM_COL, sides=6)

for sx, s_col in ((-0.48, SADDLE_TN), (0.48, SADDLE_DK)):
    # Folded woven Navajo saddle blanket hugging the log rail cleanly
    srm.box((sx - 0.34, -0.74, 0.68), (sx - 0.28, -0.14, 1.08), BLANKET_T, (242, 232, 214))
    srm.box((sx + 0.28, -0.74, 0.68), (sx + 0.34, -0.14, 1.08), BLANKET_T, (242, 232, 214))
    srm.box((sx - 0.34, -0.74, 1.03), (sx + 0.34, -0.14, 1.10), BLANKET_T, (242, 232, 214))
    # Rounded leather saddle skirts draped down each side
    srm.rod((sx - 0.22, -0.44, 0.86), (sx - 0.28, -0.44, 1.06), 0.23, SADDLE_T, s_col, sides=8, end_radius=0.20)
    srm.rod((sx + 0.22, -0.44, 0.86), (sx + 0.28, -0.44, 1.06), 0.23, SADDLE_T, s_col, sides=8, end_radius=0.20)
    # Contoured saddle seat along the rail
    srm.rod((sx - 0.26, -0.44, 1.10), (sx + 0.26, -0.44, 1.10), 0.19, SADDLE_T, s_col, sides=8, end_radius=0.19)
    # Raised rounded cantle roll (back) + pommel fork & horn (front)
    srm.rod((sx, -0.22, 1.18), (sx, -0.28, 1.29), 0.16, SADDLE_T, s_col, sides=8, end_radius=0.12)
    srm.rod((sx, -0.64, 1.14), (sx, -0.58, 1.26), 0.14, SADDLE_T, s_col, sides=8, end_radius=0.10)
    srm.rod((sx, -0.60, 1.26), (sx, -0.60, 1.38), 0.032, SADDLE_T, s_col, sides=8, end_radius=0.044)
    # Hanging leather stirrup fenders + iron stirrup loops
    for sy in (-0.71, -0.17):
        srm.box((sx - 0.035, sy - 0.015, 0.56), (sx + 0.035, sy + 0.015, 0.96), SADDLE_T, s_col)
        srm.box((sx - 0.075, sy - 0.025, 0.44), (sx + 0.075, sy + 0.025, 0.47), IRON_T, (94, 88, 78))
        srm.box((sx - 0.075, sy - 0.025, 0.47), (sx - 0.052, sy + 0.025, 0.57), IRON_T, (94, 88, 78))
        srm.box((sx + 0.052, sy - 0.025, 0.47), (sx + 0.075, sy + 0.025, 0.57), IRON_T, (94, 88, 78))

# Wooden tack chest tucked beneath the saddle rail + coiled lariat rope on peg
srm.box((-0.44, -0.62, 0.0), (0.44, -0.22, 0.38), BEAM_T, (176, 134, 88))
srm.box((-0.46, -0.64, 0.38), (0.46, -0.20, 0.43), BEAM_T, BEAM_COL)
srm.rod((-1.26, -0.02, 1.68), (-1.26, -0.14, 1.68), 0.022, BEAM_T, BEAM_COL, sides=6)
for i in range(10):
    a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
    srm.rod((-1.26 + 0.18 * math.cos(a0), -0.12, 1.48 + 0.22 * math.sin(a0)),
            (-1.26 + 0.18 * math.cos(a1), -0.12, 1.48 + 0.22 * math.sin(a1)),
            0.022, PAINT_T, ROPE_COL, sides=5)
srm.solid((-1.12, -0.74, 0), (1.12, 0, 1.38))
sr.occupies((-1.25, -0.78, 0), (1.15, 0, 1.80))
srm.make()

# Custom iron-hooped oak ranch barrel (replaces red oil drum!) + galvanized bucket + branding iron
br = sets.Set(p, 'oak barrel', (-16.60, 2.72, F), 0, 111)
brm = br.mesh
brm.rod((0, 0, 0.0), (0, 0, 0.44), 0.28, BARREL_T, (226, 206, 186), sides=12, end_radius=0.33)
brm.rod((0, 0, 0.44), (0, 0, 0.88), 0.33, BARREL_T, (226, 206, 186), sides=12, end_radius=0.28)
for hz, hr in ((0.10, 0.305), (0.32, 0.332), (0.58, 0.332), (0.78, 0.305)):
    brm.rod((0, 0, hz), (0, 0, hz + 0.035), hr, IRON_T, IRON_COL, sides=12)
# Coiled lariat rope resting on the barrel lid
for i in range(10):
    a0, a1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
    brm.rod((0.14 * math.cos(a0), 0.14 * math.sin(a0), 0.90),
            (0.14 * math.cos(a1), 0.14 * math.sin(a1), 0.90), 0.022, PAINT_T, ROPE_COL, sides=5)
brm.solid((-0.34, -0.34, 0), (0.34, 0.34, 0.88))
br.occupies((-0.36, -0.36, 0), (0.36, 0.36, 0.96))
brm.make()

prop(2713, -15.85, 2.86, 40, z=F + 0.15)
stk = sets.Set(p, 'ranch tack corner', (-17.24, 1.80, F), 0, 112)
stk.mesh.rod((0.06, -0.16, 0.02), (0.28, -0.14, 1.38), 0.014, IRON_T, IRON_COL, sides=5)
stk.mesh.box((0.23, -0.18, 0.02), (0.31, -0.10, 0.08), IRON_T, IRON_COL)
stk.mesh.make()

# Wagon-wheel chandeliers (Great Room hearth + long mess table)
wagon_wheel_lamp(-14.25, -0.25, F + 2.52, r=0.60, jars=6)
wagon_wheel_lamp(-7.85, 2.25, F + 2.50, r=0.52, jars=4)

# ---------------------------------------------------------------------------------------------------- BAY W1: big kitchen & wood range
st = sets.Set(p, 'wood cookstove', (-8.45, W1_Y0, F), 90, 120)
sm = st.mesh
for lx in (-0.70, 0.62):
    for ly in (-0.68, -0.16):
        sm.box((lx, ly, 0.0), (lx + 0.09, ly + 0.09, 0.18), IRON_T, IRON_COL)
sm.box((-0.78, -0.74, 0.18), (0.78, -0.06, 0.88), IRON_T, (50, 52, 56))
sm.box((-0.66, -0.76, 0.26), (-0.06, -0.73, 0.66), IRON_T, (72, 74, 78))
sm.box((-0.58, -0.77, 0.58), (-0.14, -0.75, 0.61), IRON_T, (194, 198, 204))
sm.box((0.06, -0.76, 0.44), (0.64, -0.73, 0.78), IRON_T, (72, 74, 78))
sm.box((0.14, -0.765, 0.56), (0.56, -0.745, 0.62), PAINT_T, (244, 124, 34), light=1.7)
sm.box((0.06, -0.76, 0.24), (0.64, -0.73, 0.40), IRON_T, (64, 66, 70))
sm.box((-0.82, -0.78, 0.88), (0.82, -0.04, 0.93), IRON_T, (42, 44, 48))
for bx in (-0.48, 0.0, 0.48):
    for by in (-0.58, -0.26):
        sm.rod((bx, by, 0.93), (bx, by, 0.942), 0.125, IRON_T, (76, 78, 82), sides=10)
sm.box((-0.78, -0.14, 0.93), (0.78, -0.04, 1.56), IRON_T, (56, 58, 62))
sm.box((-0.78, -0.36, 1.54), (0.78, -0.04, 1.94), IRON_T, (52, 54, 58))
sm.box((-0.66, -0.375, 1.60), (-0.04, -0.355, 1.88), IRON_T, (84, 86, 90))
sm.box((0.04, -0.375, 1.60), (0.66, -0.355, 1.88), IRON_T, (84, 86, 90))
sm.rod((0.46, -0.18, 1.94), (0.46, -0.18, H - F), 0.095, IRON_T, (48, 50, 54), sides=10)
# Copper tea kettle + cast-iron skillet + cylindrical blue enamel coffee pot on the hot lids
sm.rod((-0.48, -0.58, 0.942), (-0.48, -0.58, 1.07), 0.105, PAINT_T, (188, 114, 68), sides=10, end_radius=0.072)
sm.rod((-0.48, -0.58, 1.07), (-0.48, -0.58, 1.11), 0.036, IRON_T, IRON_COL, sides=6)
sm.rod((-0.48, -0.60, 1.11), (-0.48, -0.56, 1.15), 0.012, IRON_T, IRON_COL, sides=4)
sm.rod((0.0, -0.58, 0.942), (0.0, -0.58, 0.985), 0.135, IRON_T, (44, 46, 48), sides=10)
sm.rod((0.12, -0.60, 0.96), (0.30, -0.66, 0.975), 0.014, IRON_T, (44, 46, 48), sides=4)
coffee_pot(sm, 0.48, -0.26, 0.942, BLUE_ENAMEL, tall=0.21)
sm.solid((-0.82, -0.78, 0), (0.82, 0, 1.94))
st.occupies((-0.82, -0.78, 0), (0.82, 0, H - F))
st.mesh.make()

# Vintage refrigerator pulled 12 cm north so it sits cleanly inside the south wall (zero clipping!)
prop(2147, -9.95, W1_Y0 + 0.56, 90)

# Farmhouse kitchen prep counter & deep porcelain sink with brass tap
kp = sets.Set(p, 'ranch sink counter', (-6.28, W1_Y0, F), 90, 122)
km = kp.mesh
km.box((-1.18, -0.72, 0.0), (1.18, -0.02, 0.86), FLOOR_T, (194, 158, 118))
for dx in (-0.76, 0.0, 0.76):
    km.box((dx - 0.32, -0.735, 0.14), (dx + 0.32, -0.715, 0.78), BEAM_T, (176, 134, 92))
    km.box((dx + 0.20, -0.75, 0.56), (dx + 0.23, -0.73, 0.66), IRON_T, IRON_COL)
km.box((-1.20, -0.76, 0.86), (1.20, -0.02, 0.91), FLOOR_T, (218, 188, 146))
km.box((-1.20, -0.06, 0.91), (1.20, -0.02, 1.04), FLOOR_T, (218, 188, 146))
km.box((0.20, -0.74, 0.72), (0.88, -0.14, 0.92), PAINT_T, CREAM_COL)
km.box((0.26, -0.66, 0.92), (0.82, -0.20, 0.925), PAINT_T, (176, 174, 166))
km.rod((0.54, -0.43, 0.925), (0.54, -0.43, 0.932), 0.036, IRON_T, IRON_COL, sides=8)
km.box((-0.94, -0.58, 0.91), (-0.42, -0.22, 0.94), BEAM_T, (206, 168, 120))
km.rod((-0.14, -0.40, 0.91), (-0.14, -0.40, 1.02), 0.12, PAINT_T, CREAM_COL, sides=10)
km.box((-1.10, -0.32, 1.62), (1.10, -0.02, 1.66), BEAM_T, BEAM_COL)
for bx in (-0.86, 0.86):
    km.box((bx - 0.03, -0.28, 1.46), (bx + 0.03, -0.02, 1.62), IRON_T, IRON_COL)
for cx, ch, col in ((-0.78, 0.19, RUST_COL), (-0.54, 0.16, CREAM_COL), (-0.30, 0.21, SAGE_COL), (0.14, 0.18, BLUE_ENAMEL)):
    km.rod((cx, -0.16, 1.66), (cx, -0.16, 1.66 + ch), 0.068, PAINT_T, col, sides=10)
for px in (0.48, 0.78):
    km.rod((px, -0.16, 1.66), (px, -0.16, 1.72), 0.12, PAINT_T, CREAM_COL, sides=10)
km.solid((-1.20, -0.76, 0), (1.20, 0, 0.92))
kp.occupies((-1.20, -0.76, 0), (1.20, 0, 1.90))
km.make()
sets.tap(p, (-5.74, W1_Y0 + 0.16, F + 0.92), 90, seed=123)

# Long rough-hewn mess table for the ranch hands (Bay W1 north-center, sunlit by W_N1)
TBL_X, TBL_Y = -7.85, 2.25
tb = sets.Set(p, 'long ranch table', (TBL_X, TBL_Y, F), 270, 130)
tm = tb.mesh
tm.box((-1.50, -0.50, 0.70), (1.50, 0.50, 0.76), FLOOR_T, (214, 182, 140))
for lx in (-1.16, 1.16):
    tm.box((lx - 0.06, -0.40, 0.0), (lx + 0.06, 0.40, 0.70), BEAM_T, BEAM_COL)
tm.box((-1.22, -0.05, 0.22), (1.22, 0.05, 0.30), BEAM_T, BEAM_COL)
tm.face([(-1.32, -0.18, 0.763), (1.32, -0.18, 0.763), (1.32, 0.18, 0.763), (-1.32, 0.18, 0.763)],
        (0, 0, 1), RUNNER_T, (242, 232, 214), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
coffee_pot(tm, -0.24, 0.0, 0.76, BLUE_ENAMEL, tall=0.22)
tm.rod((0.18, 0.04, 0.76), (0.18, 0.04, 0.85), 0.055, PAINT_T, CREAM_COL, sides=8)
tm.rod((0.68, 0.0, 0.76), (0.68, 0.0, 0.82), 0.125, PAINT_T, CREAM_COL, sides=10)
tm.box((-0.96, -0.12, 0.76), (-0.64, 0.12, 0.785), BEAM_T, (206, 174, 128))
tm.box((-0.88, -0.07, 0.785), (-0.70, 0.06, 0.865), PAINT_T, (186, 126, 66))
enamel_mug(tm, -0.92, -0.32, 0.76, BLUE_ENAMEL)
enamel_mug(tm, 0.06, -0.30, 0.76, CREAM_COL)
enamel_mug(tm, 0.86, 0.28, 0.76, RUST_COL)
enamel_mug(tm, -0.12, 0.30, 0.76, BLUE_ENAMEL)
tm.solid((-1.50, -0.50, 0), (1.50, 0.50, 0.76))
tb.occupies((-1.50, -0.50, 0), (1.50, 0.50, 1.05))
tm.make()

# Six wooden ranch dining chairs (1720 rest_chair, front -y): 3 north facing south (270), 3 south facing north (90)
for cx in (-8.80, -7.85, -6.90):
    prop(1720, cx, TBL_Y + 0.82, 270)
    prop(1720, cx, TBL_Y - 0.82, 90)

# Vintage coffee sideboard + quiet K-Rose tabletop radio on north wall EAST of window W_N1
sb = sets.Set(p, 'coffee sideboard', (-6.12, W1_Y1, F), 270, 140)
sbm = sb.mesh
sbm.box((-0.78, -0.46, 0.0), (0.78, -0.02, 0.84), BEAM_T, (166, 122, 82))
sbm.box((-0.82, -0.50, 0.84), (0.82, -0.02, 0.89), FLOOR_T, (214, 182, 138))
for dx in (-0.38, 0.38):
    sbm.box((dx - 0.30, -0.475, 0.14), (dx + 0.30, -0.455, 0.74), BEAM_T, (148, 106, 70))
sbm.rod((-0.36, -0.24, 0.89), (-0.36, -0.24, 1.18), 0.115, IRON_T, (176, 180, 184), sides=10)
sbm.rod((-0.36, -0.24, 1.18), (-0.36, -0.24, 1.22), 0.12, IRON_T, (52, 54, 58), sides=10)
enamel_mug(sbm, -0.04, -0.32, 0.89, BLUE_ENAMEL)
enamel_mug(sbm, 0.10, -0.32, 0.89, CREAM_COL)
sbm.solid((-0.82, -0.50, 0), (0.82, 0, 0.89))
sb.occupies((-0.82, -0.50, 0), (0.82, 0, 1.35))
sbm.make()

prop(2226, -5.68, W1_Y1 - 0.24, 270, z=F + 0.89, collide=False)
music.add(p, 'radio', (-5.68, W1_Y1 - 0.38, F + 1.05), 'K-Rose', hours=(6, 21), volume=0.38, reach=12, doors=[door_s, door_n])

# Pantry shelves on Bay W1 east wall (north of door — clear of north door swing arc!)
sets.shelves(p, (W1_X1, 2.86, F), 180, units=2, levels=4, height=2.05, goods=('preserves', 'soup', 'bread', 'paper'),
             frame=BEAM_T, colour=(188, 152, 110), seed=145)

# ---------------------------------------------------------------------------------------------------- faded rodeo photos, signs & sunbeams
hang(W1_X1 - 0.005, -1.78, 3.05, 180, POSTER_T, 0.72, 0.72, 'rodeo_poster')     # clear east wall south of door!
hang(W2_X1 - 0.005, 3.88, 3.02, 0, BRANDS_T, 0.72, 0.54, 'brands_board')       # north return wall of archway
hang(-16.05, W2_Y1 - 0.005, 3.08, 270, PHOTO1_T, 0.86, 0.64, 'photo_ranch')    # faded ranch photo NW wall
hang(-11.95, W2_Y1 - 0.005, 3.36, 270, PHOTO2_T, 0.86, 0.64, 'photo_desert')   # faded desert photo above saddle rail
hang(W1_X1 - 0.005, DOOR_C, DOOR_TOP + 0.44, 180, PLAQUE_T, 1.24, 0.31, 'plaque')
hang(-6.60, W1_Y1 - 0.005, 3.08, 270, PHOTO1_T, 0.76, 0.57, 'photo_kitchen')

# Subtle golden desert sunlight shafts streaming in through south window WS2 ("dust in the sunlight")
sun_a, sun_b = WS2[0] + 0.08, WS2[1] - 0.08
sun_y0, sun_z0 = W2_Y0 + 0.06, WS2[2] + 0.05
sun_y1, sun_z1 = W2_Y0 + 0.06, WS2[3] - 0.05
sun_dy, sun_dx = 2.65, 0.85
sun_mat = dff.material('', (255, 228, 162, 16), (1.0, 0.0, 1.0))
sv = np.array([
    [sun_a, sun_y0, sun_z0], [sun_b, sun_y0, sun_z0], [sun_b + sun_dx, sun_y0 + sun_dy, F + 0.015], [sun_a + sun_dx, sun_y0 + sun_dy, F + 0.015],
    [sun_a, sun_y1, sun_z1], [sun_b, sun_y1, sun_z1], [sun_b + sun_dx, sun_y1 + sun_dy, F + 0.015], [sun_a + sun_dx, sun_y1 + sun_dy, F + 0.015],
], float)
st_ = np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [4, 6, 5], [4, 7, 6]])
sn_ = np.tile(np.array([[0, 0, 1.0]]), (8, 1))
sd_ = np.full((8, 4), 255, np.uint8)
sun_part = dff.Part(sv, st_, np.zeros(len(st_), int), [sun_mat], np.zeros((8, 2)), sn_, sd_, sd_)
sun_thing = p.make([sun_part], (0, 0, 0), name='ar_ranchsun0')
sun_thing.flags = 4
p.explain('solid: people walk through ar_ranchsun0',
          'delicate translucent dust sunbeam shafts slanting through the south window, intentionally walk-through')

# ---------------------------------------------------------------------------------------------------- people (life.Home: 4 ranch hands coming in for coffee)
h = life.Home(p)
h.point('street', -3.60, DOOR_C, F)        # inside Toreno's center room right before the double ranch door
h.point('door_in', -5.75, DOOR_C, F)
h.point('aisle_e', -6.80, DOOR_C, F)
h.point('aisle_w', -10.10, DOOR_C, F)
h.point('stove_pt', -8.45, -1.80, F)
h.point('sink_pt', -5.74, -1.80, F)
# Approach points placed cleanly on the OPEN side of each chair/seat!
h.point('table_s', -7.85, 0.25, F)
h.point('table_sw', -9.85, 0.25, F)        # clear SW corner around mess table
h.point('table_nw', -9.85, 3.85, F)        # clear NW corner around mess table
h.point('table_n', -7.85, 3.85, F)
h.point('sb_pt', -6.12, 3.55, F)
h.point('great', -11.65, 0.58, F)
h.point('hearth_n', -14.20, 0.58, F)       # clear open corridor right between sofa and armchair!
h.point('saddle_pt', -11.95, 2.05, F)
h.link('street', 'door_in', 'aisle_e', 'aisle_w', 'great')
h.link('aisle_e', 'sink_pt', 'stove_pt', 'aisle_w')
h.link('aisle_e', 'table_s', 'table_sw', 'aisle_w')
h.link('table_sw', 'table_nw', 'table_n')
h.link('door_in', 'sb_pt', 'table_n')
h.link('great', 'saddle_pt')
h.link('great', 'hearth_n')

# Note: for standing spots around the mess table/kitchen, people stand right at the table edge with coffee!
# For seated spots, life.Home computes stand() = at + 0.51 * look; so approach must be on the FRONT side (clear!).
h.spot('tbl_s1', 'table_s', (-8.80, 0.90), (0, 1), 'stand', F)
h.spot('tbl_s2', 'table_s', (-7.85, 0.90), (0, 1), 'talk', F)
h.spot('tbl_s3', 'table_s', (-6.90, 0.90), (0, 1), 'look', F)
h.spot('tbl_n2', 'table_n', (-7.85, 3.55), (0, -1), 'look', F)
h.spot('stove_cook', 'stove_pt', (-8.45, -2.20), (0, -1), 'stand', F)
h.spot('sink_wash', 'sink_pt', (-5.74, -2.18), (0, -1), 'wash', F)
h.spot('coffee_pour', 'sb_pt', (-6.36, 3.60), (0, 1), 'stand', F)
h.spot('saddle_chk', 'saddle_pt', (-11.95, 2.30), (0, 1), 'look', F)
# Match facing = 225 deg of armchair 1705 -> (-0.71, -0.71)! Approached straight from hearth_n in front!
h.spot('fire_armchair', 'hearth_n', (-13.45, 1.82), (-0.71, -0.71), 'sit', F, up=0.14)
h.spot('fire_chat', 'great', (-11.65, 0.58), (-1, 0), 'talk', F)

# Outside spawn/away point: south corner of Toreno's center room, well out of sight from our west doorway!
h.away(-2.80, -6.20, F)
h.away_during('TORENO1', 'TORENO2', 'DES3', 'DESERT4', 'MANSIO2')

# 4 authentic Bone County ranch hands — zero overlapping exclusive spots or animation limits!
h.person(158, 'man', {6: 'coffee_pour', 7: 'tbl_s1', 9: 'saddle_chk', 11: 'out', 16: 'tbl_s3', 19: 'fire_armchair'})
h.person(161, 'man', {6: 'tbl_s2', 8: 'out', 12: 'tbl_n2', 14: 'out', 18: 'fire_chat', 21: 'out'})
h.person(132, 'man', {5: 'stove_cook', 8: 'sink_wash', 11: 'tbl_s3', 14: 'coffee_pour', 17: 'stove_cook', 20: 'tbl_s1'})
h.person(198, 'woman', {7: 'tbl_n2', 9: 'coffee_pour', 12: 'out', 17: 'tbl_s2', 20: 'out'})

# ---------------------------------------------------------------------------------------------------- openings, street & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(W2_X0, W1_Y0, F - 0.3), *local(W1_X1, W1_Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.RanchDesert]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(-3.60, DOOR_C, F + 0.25)
p.opening((W1_X1, DOOR_Y0, F), (EAST_OUT, DOOR_Y1, DOOR_TOP), axis=0)
p.opening((WN1[0], W1_Y1, WN1[2]), (WN1[1], W1_N_OUT, WN1[3]), axis=1)
p.opening((WN2[0], W2_Y1, WN2[2]), (WN2[1], W2_N_OUT, WN2[3]), axis=1)
p.opening((WS2[0], W2_S_OUT, WS2[2]), (WS2[1], W2_Y0, WS2[3]), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (-5.75, DOOR_C),
    'long table south': (-7.85, 0.25),
    'long table north': (-7.85, 3.85),
    'wood cookstove': (-8.45, -1.80),
    'farmhouse sink': (-5.74, -1.80),
    'coffee sideboard': (-6.12, 3.55),
    'pantry shelves': (-5.65, 2.86),
    'archway': (-10.58, DOOR_C),
    'saddle rail': (-11.95, 2.05),
    'fireplace hearth': (-15.55, -0.58),
    'leather sofa': (-11.80, -0.58),
    'rocking chair': (-15.20, 0.72),
}.items()}

EYES = [local(*q) for q in (
    (-5.8, DOOR_C, F + 1.65), (-8.0, 0.4, F + 1.65), (-8.0, -1.8, F + 1.65),
    (-6.0, 3.6, F + 1.65), (-9.6, 3.4, F + 1.65), (-10.6, 0.4, F + 1.65),
    (-12.2, 1.8, F + 1.65), (-13.0, -1.4, F + 1.65), (-15.6, -0.6, F + 1.65),
    (-15.8, 1.8, F + 1.65), (-15.6, -1.4, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-26.0, -24.0, 5.5), (-9.5, -1.0, 3.8), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-10.8, 0.55, 22.0), (-10.8, 0.58, 1.5), (1280, 800), 52, cut=B.position[2] + 4.35)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-5.50, 0.35, F + 1.72), (-16.20, -0.35, F + 1.25), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-15.80, 1.95, F + 1.70), (-6.80, -0.25, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    kitchen = look((-5.50, -0.60, F + 1.68), (-8.80, -2.50, F + 1.15), (1280, 800), 78)
    kitchen.save(os.path.join(folder, 'kitchen.png'))
    hearth = look((-12.00, 1.45, F + 1.65), (-16.80, -0.58, F + 1.35), (1280, 800), 76)
    hearth.save(os.path.join(folder, 'hearth.png'))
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
