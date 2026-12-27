"""Mesa Trading Post in Las Barrancas: the iconic roadside teepee gift & souvenir shop (des_indianstore).

A 1992 desert trading post with a vaulted pentagonal adobe-and-timber teepee showroom, painted terracotta/turquoise
zigzag frieze, forged-iron wagon-wheel chandelier, Saltillo terracotta floor tile, a woven geometric kilim rug,
tiered curio display island (with painted pottery, desert rocks, postcards, and a cheeky petrified-wood plaque),
low redwood window benches, a postcard carousel, checkout counter with vintage till, and a connected back office,
craft workshop, and stockroom.

All four exterior teepee storefront bays (front double glass doors with flanking sidelights, plus east, north-east,
and south-west panoramic windows) and the red metal rear exit door are real, cut cleanly to match des_indianstore.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import pictures
import scene
import sets
import txd
from place import Place

p = Place('TradingBarrancas', 'des_indianstore', (-746, 1589), 101360, shared=True)
B = p.building
ORIG_PART = B.parts[0]


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- geometry constants
# Floor is 2.2 cm above rear-door ground (-4.742) and 15.6 cm above front-porch ground (-4.876) — clean step <= 25 cm,
# and clears sw_bit_03 ground mesh cleanly everywhere inside both rooms.
F = -4.69
APEX = np.array([-0.734, 1.805])
BAY_TOP = -2.570                  # exact header height of all 5 painted bays in des_indianstore
CONE_RING_Z = 3.35                # interior smoke-hole timber collar height (below outer apex 4.094)
CONE_RING_R = 0.72                # inner radius of smoke-hole collar

# Rear wing interior rectangle (matches des_indianstore's exact inner roof & collision boxes)
RW_X0, RW_X1 = -11.08, -2.55
RW_Y0, RW_Y1 = 1.88, 7.36
RW_H = -2.31                      # 2.37 m ceiling under flat roof slab at -2.29

# Exact corner vertices of the regular inner pentagon (computed by intersecting the 5 bay planes)
def _bay_line(tris):
    vs = ORIG_PART.v[ORIG_PART.t[tris]].reshape(-1, 3)
    bot = vs[vs[:, 2] < -4.0]
    best, a, c = -1, bot[0, :2], bot[0, :2]
    for i in range(len(bot)):
        for j in range(i + 1, len(bot)):
            d = float(np.linalg.norm(bot[i, :2] - bot[j, :2]))
            if d > best:
                best, a, c = d, bot[i, :2], bot[j, :2]
    mid = (a + c) / 2
    v = (c - a) / np.linalg.norm(c - a)
    n = np.array([-v[1], v[0]])
    if np.dot(n, mid - APEX) < 0:
        n = -n
    return n, float(np.dot(n, mid))


BAY_LINES = [
    _bay_line([173, 174, 175, 176, 179, 180, 183, 184]),   # Bay 0: SE front door + sidelights
    _bay_line([177, 178]),                                  # Bay 1: East window
    _bay_line([181, 182]),                                  # Bay 2: NE window
    _bay_line([187, 188]),                                  # Bay 3: NW archway into rear wing
    _bay_line([185, 186]),                                  # Bay 4: SW window
]
CORNERS = [np.linalg.solve(np.array([BAY_LINES[i][0], BAY_LINES[(i + 1) % 5][0]]),
                           np.array([BAY_LINES[i][1], BAY_LINES[(i + 1) % 5][1]])) for i in range(5)]
# Corner i is between Bay i and Bay (i+1)%5, so Bay i runs from Corner (i-1)%5 to Corner i:
def bay_span(i):
    return CORNERS[(i - 1) % 5], CORNERS[i]


def bay_endpoints(tris):
    """Exact bottom (a, b) endpoints of a bay window/door segment ordered CCW as seen from APEX."""
    vs = ORIG_PART.v[ORIG_PART.t[tris]].reshape(-1, 3)
    bot = vs[vs[:, 2] < -4.0]
    best, a, c = -1, bot[0, :2], bot[0, :2]
    for i in range(len(bot)):
        for j in range(i + 1, len(bot)):
            d = float(np.linalg.norm(bot[i, :2] - bot[j, :2]))
            if d > best:
                best, a, c = d, bot[i, :2], bot[j, :2]
    # Order so (c - a) x (APEX - a) points +z? We want right-hand outward normal = normalize(cross((c-a), (0,0,1)))
    if np.cross(np.append(c - a, 0), np.append(APEX - a, 0))[2] < 0:
        a, c = c, a
    return a.copy(), c.copy()


def bay_frame(tris):
    """Return (origin_2d, tangent_u, outward_n, width, outward_deg) for a bay segment.
    As seen from INSIDE looking OUT at the bay, u goes LEFT-TO-RIGHT along the bay."""
    a, c = bay_endpoints(tris)
    u = c - a
    w = float(np.linalg.norm(u))
    u /= w
    n = np.array([u[1], -u[0]])  # outward from APEX
    if np.dot(n, (a + c) / 2 - APEX) < 0:
        n = -n
    deg = math.degrees(math.atan2(n[1], n[0]))
    return (a + c) / 2, u, n, w, deg


DOOR_CTR, DOOR_U, DOOR_N, DOOR_W, DOOR_DEG = bay_frame([173, 174, 175, 176])
WIN0L_CTR, WIN0L_U, WIN0L_N, WIN0L_W, WIN0L_DEG = bay_frame([183, 184])
WIN0R_CTR, WIN0R_U, WIN0R_N, WIN0R_W, WIN0R_DEG = bay_frame([179, 180])
WIN1_CTR, WIN1_U, WIN1_N, WIN1_W, WIN1_DEG = bay_frame([177, 178])
WIN2_CTR, WIN2_U, WIN2_N, WIN2_W, WIN2_DEG = bay_frame([181, 182])
ARCH_CTR, ARCH_U, ARCH_N, ARCH_W, ARCH_DEG = bay_frame([187, 188])
WIN4_CTR, WIN4_U, WIN4_N, WIN4_W, WIN4_DEG = bay_frame([185, 186])

# Rear door exact bounds from des_wigwamdoor (y = 7.617 outer, y = 7.36 inner)
# Outer painted frame is -7.984..-7.008; clear opening is 0.88 x 2.07 m so the 0.95 x 2.10 'push' door overlaps >= 3 cm on left, right, and top!
RDOOR_X0, RDOOR_X1 = -7.936, -7.056
RDOOR_XC = (RDOOR_X0 + RDOOR_X1) / 2  # -7.496
RDOOR_TOP = F + 2.07                  # -2.61 (3 cm overlap by 2.10 m door leaf)

# Bay 3 archway opening width (centered on ARCH_CTR)
ARCH_OPEN_W = 1.84
ARCH_OPEN_H = 2.12

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign_tex(name, size, bg, texts, border=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=max(3, h // 28))
    for y, text, tall, col_ in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col_, anchor='mm')
    return p.texture(name, img)


CREAM = (242, 232, 210)
INK = (44, 34, 28)
TERRA = (162, 72, 46)       # desert terracotta echoing exterior red-brown stripe
TURQ = (58, 138, 134)       # classic Southwest turquoise accent
OCHRE = (204, 152, 68)
BRONZE = (62, 48, 38)       # dark bronze window frames & iron hardware
CEDAR_DK = (104, 68, 42)
RED_DOOR = (118, 42, 34)    # echoes des_wigwamdoor outside
STEEL = sets.STEEL
PAINT_COL = (240, 228, 204)

# Warm Saltillo terracotta floor tiles for the teepee showroom
rng = np.random.RandomState(31)
tile = Image.new('RGB', (128, 128), (206, 194, 174))  # cream grout
dt = ImageDraw.Draw(tile)
for r in range(2):
    for c in range(2):
        tone = rng.randint(-12, 12)
        col_t = (int(176 + tone), int(102 + tone * 0.6), int(68 + tone * 0.4))
        dt.rectangle((c * 64 + 3, r * 64 + 3, c * 64 + 60, r * 64 + 60), fill=col_t)
t_arr = np.clip(np.asarray(tile, float) + rng.normal(0, 5, (128, 128, 1)), 0, 255).astype(np.uint8)
TILE_T = p.texture('tb_tile', Image.fromarray(t_arr), plain=True)

BRONZE_T = p.texture('tb_bronze', Image.new('RGB', (16, 16), (48, 40, 34)), plain=True)
RED_DOOR_T = p.texture('tb_red', Image.new('RGB', (16, 16), (92, 26, 20)), plain=True)

# Warm adobe plaster wall
pl = np.clip(np.random.RandomState(32).normal(234, 4, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)
PLASTER_T = p.texture('tb_plaster', Image.fromarray(pl), plain=True)

# Warm oiled pine / cedar plank texture (used for counter, beams, benches & backroom floor)
p_rng = np.random.RandomState(33)
pine = np.zeros((128, 128, 3), float)
pine[:, :] = (168, 122, 76)
for y in range(0, 128, 16):
    pine[y:y + 16, :] += p_rng.uniform(-11, 11)
    pine[y:y + 1, :] -= 40
pine += p_rng.normal(0, 4, (128, 128, 1))
PINE_T = p.texture('tb_pine', Image.fromarray(np.clip(pine, 0, 255).astype(np.uint8)), plain=True)

# Crisp woven Southwestern zigzag frieze band (echoes exterior red-brown zigzag!)
zz = Image.new('RGB', (256, 128), (236, 224, 200))
dz = ImageDraw.Draw(zz)
dz.rectangle((0, 0, 255, 16), fill=CEDAR_DK)
dz.rectangle((0, 112, 255, 127), fill=CEDAR_DK)
dz.rectangle((0, 18, 255, 25), fill=TURQ)
dz.rectangle((0, 102, 255, 109), fill=TURQ)
# Bold terracotta sawtooth zigzag
for i in range(4):
    x0 = i * 64
    pts_top = [(x0, 74), (x0 + 32, 34), (x0 + 64, 74), (x0 + 64, 94), (x0 + 32, 54), (x0, 94)]
    dz.polygon(pts_top, fill=TERRA)
    dz.polygon([(x0 + 22, 84), (x0 + 32, 72), (x0 + 42, 84), (x0 + 32, 96)], fill=OCHRE)
ZIGZAG_T = p.texture('tb_zigzag', zz, plain=True)

# Crisp geometric woven Southwestern kilim rug (bright cream, terracotta, turquoise, ochre, charcoal — zero dirt look!)
rug = Image.new('RGB', (256, 256), (236, 222, 194))
dr = ImageDraw.Draw(rug)
dr.rectangle((6, 6, 249, 249), outline=INK, width=8)
dr.rectangle((18, 18, 237, 237), outline=TERRA, width=14)
dr.rectangle((38, 38, 217, 217), outline=TURQ, width=8)
dr.rectangle((50, 50, 205, 205), fill=(238, 226, 200))
# Central stepped diamond motif
for r, col_d in ((68, TERRA), (50, OCHRE), (34, TURQ), (18, INK)):
    dr.polygon([(128, 128 - r), (128 + r, 128), (128, 128 + r), (128 - r, 128)], fill=col_d)
# Corner accents
for cx, cy in ((72, 72), (184, 72), (72, 184), (184, 184)):
    dr.polygon([(cx, cy - 14), (cx + 14, cy), (cx, cy + 14), (cx - 14, cy)], fill=TERRA)
    dr.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=CREAM)
# Short woven stripes top & bottom
for sy in (26, 224):
    for sx in range(44, 212, 16):
        dr.rectangle((sx, sy - 4, sx + 8, sy + 4), fill=CREAM)
RUG_T = p.texture('tb_rug', rug, plain=True)

# Woven striped hanging blanket tapestry
blk = Image.new('RGB', (256, 256), CREAM)
dbl = ImageDraw.Draw(blk)
bands = [(0, 22, TERRA), (22, 32, INK), (32, 54, TURQ), (54, 62, OCHRE), (62, 102, CREAM),
         (102, 154, TERRA), (154, 194, CREAM), (194, 202, OCHRE), (202, 224, TURQ), (224, 234, INK), (234, 256, TERRA)]
for y0, y1, c in bands:
    dbl.rectangle((0, y0, 255, y1), fill=c)
for x in range(16, 256, 48):
    dbl.polygon([(x, 128), (x + 16, 110), (x + 32, 128), (x + 16, 146)], fill=CREAM)
    dbl.polygon([(x + 8, 128), (x + 16, 118), (x + 24, 128), (x + 16, 138)], fill=TURQ)
BLANKET_T = p.texture('tb_blanket', blk, plain=True)

# Postcard rack graphic (grid of miniature Southwest postcards)
pc = Image.new('RGB', (256, 256), (92, 66, 44))
dpc = ImageDraw.Draw(pc)
cards = [
    ((204, 112, 64), (72, 128, 168), (152, 74, 42)),
    ((186, 156, 112), (96, 156, 194), (78, 124, 64)),
    ((224, 146, 86), (62, 86, 134), (168, 62, 46)),
    ((176, 132, 92), (118, 174, 204), (116, 78, 48)),
]
for r in range(3):
    for c in range(3):
        x0, y0 = 14 + c * 80, 14 + r * 80
        sand, sky, accent = cards[(r * 3 + c) % len(cards)]
        dpc.rectangle((x0, y0, x0 + 68, y0 + 68), fill=CREAM)
        dpc.rectangle((x0 + 4, y0 + 4, x0 + 64, y0 + 40), fill=sky)
        dpc.rectangle((x0 + 4, y0 + 36, x0 + 64, y0 + 64), fill=sand)
        dpc.polygon([(x0 + 10, y0 + 40), (x0 + 28, y0 + 18), (x0 + 46, y0 + 40)], fill=accent)
        dpc.ellipse((x0 + 46, y0 + 10, x0 + 58, y0 + 22), fill=(246, 224, 140))
POSTCARD_T = p.texture('tb_postcards', pc, plain=True)

# Ribbed dark doormat
mat = Image.new('RGB', (64, 64), (64, 52, 42))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(38, 30, 24))
MAT_T = p.texture('tb_mat', mat, plain=True)

# 1992 Las Barrancas wall signs & single playful joke plaque
sign_tex('tb_welcome', (512, 128), TERRA, [
    (0.38, 'MESA TRADING POST', .42, CREAM),
    (0.76, 'POTTERY  -  GIFTS  -  CURIOS', .20, (244, 212, 144)),
], border=CREAM, face='georgiab')
sign_tex('tb_backroom', (512, 128), CEDAR_DK, [
    (0.50, 'WORKSHOP & OFFICE', .44, CREAM),
], border=OCHRE, face='georgiab')
sign_tex('tb_hours', (256, 256), CREAM, [
    (0.18, 'OPEN DAILY', .18, TERRA),
    (0.42, '9:00 am - 6:00 pm', .12, INK),
    (0.60, 'Las Barrancas', .12, TURQ),
    (0.78, 'Bone County, SA', .10, INK),
], border=TERRA, face='arialbd')
sign_tex('tb_petrified', (512, 256), CREAM, [
    (0.24, 'GENUINE PETRIFIED WOOD', .19, TERRA),
    (0.52, 'Guaranteed Older Than the Owner', .15, INK),
    (0.76, '$14.95  (Found Out Back)', .13, TURQ),
], border=CEDAR_DK, face='georgiab')

# ---------------------------------------------------------------------------------------------------- cut des_indianstore
# Cleanly clip away:
#  1. exact painted window/door quads (173..188, 68, 69)
#  2. rear wing east wall (42, 43) sitting completely inside the teepee
#  3. rear wing south wall (64, 65) east of the teepee junction (x > -5.35)
#  4. rear wing parapet/roof slab faces (143, 144, 157..162, 166..169) SE of the Bay 3 wall line
#  5. teepee outer cone slope faces (36, 37, 40, 41) that poke DOWN inside the rear wing (below z = -1.79)
def _clip_poly_plane(poly, n_keep, d_keep):
    """Sutherland-Hodgman clip polygon of dicts {v, uv, n, day, night} keeping dot(v, n_keep) >= d_keep."""
    if not poly:
        return []
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da = float(np.dot(a['v'], n_keep)) - d_keep
        db = float(np.dot(b['v'], n_keep)) - d_keep
        if da >= -1e-5:
            out.append(a)
        if (da >= -1e-5) != (db >= -1e-5):
            t = da / (da - db)
            out.append({
                'v': a['v'] + (b['v'] - a['v']) * t,
                'uv': a['uv'] + (b['uv'] - a['uv']) * t,
                'n': a['n'] + (b['n'] - a['n']) * t,
                'day': np.clip(a['day'].astype(float) + (b['day'].astype(float) - a['day'].astype(float)) * t, 0, 255).astype(np.uint8),
                'night': np.clip(a['night'].astype(float) + (b['night'].astype(float) - a['night'].astype(float)) * t, 0, 255).astype(np.uint8),
            })
    return out

def _clip_tri_out_box(tri_dicts, lo, hi):
    """Clip a polygon so we keep only the parts OUTSIDE axis-aligned box [lo, hi]."""
    # Split recursively across the 6 planes of the box
    polys = []
    rem = tri_dicts
    planes = [
        (np.array([-1, 0, 0.0]), -lo[0]),
        (np.array([1, 0, 0.0]), hi[0]),
        (np.array([0, -1, 0.0]), -lo[1]),
        (np.array([0, 1, 0.0]), hi[1]),
        (np.array([0, 0, -1.0]), -lo[2]),
        (np.array([0, 0, 1.0]), hi[2]),
    ]
    for np_, dp_ in planes:
        outside = _clip_poly_plane(rem, np_, dp_)
        if len(outside) >= 3:
            polys.append(outside)
        rem = _clip_poly_plane(rem, -np_, -dp_)
        if len(rem) < 3:
            break
    return polys

REMOVE_VIS = set(range(173, 189)) | {68, 69, 147, 148, 151, 152, 153, 154}
EAST_WALL_VIS = {42, 43}
SOUTH_WALL_VIS = {64, 65}
PARAPET_CLIP_VIS = {143, 144, 157, 158, 159, 160, 161, 162, 166, 167, 168, 169}
CONE_WING_CLIP_VIS = {36, 37, 40, 41}

# Keep vertex arrays & append clipped triangles cleanly
_b3_plane_n = np.array([float(ARCH_N[0]), float(ARCH_N[1]), 0.0])
_b3_plane_d = float(np.dot(ARCH_CTR, ARCH_N)) - 0.05

_verts = list(ORIG_PART.v)
_uvs = list(ORIG_PART.uv)
_norms = list(ORIG_PART.normal)
_days = list(ORIG_PART.day)
_nights = list(ORIG_PART.night)
_tris = []
_mats = []

def _emit_poly(poly, mat_id):
    if len(poly) < 3:
        return
    base = len(_verts)
    for pt in poly:
        _verts.append(pt['v'])
        _uvs.append(pt['uv'])
        nn = np.linalg.norm(pt['n'])
        _norms.append(pt['n'] / nn if nn > 1e-6 else pt['n'])
        _days.append(pt['day'])
        _nights.append(pt['night'])
    for k in range(1, len(poly) - 1):
        _tris.append((base, base + k, base + k + 1))
        _mats.append(mat_id)

def _tri_to_dicts(ti):
    idx = ORIG_PART.t[ti]
    return [{'v': ORIG_PART.v[k].copy(), 'uv': ORIG_PART.uv[k].copy(), 'n': ORIG_PART.normal[k].copy(),
             'day': ORIG_PART.day[k].copy(), 'night': ORIG_PART.night[k].copy()} for k in idx]

for ti in range(len(ORIG_PART.t)):
    if ti in REMOVE_VIS:
        continue
    mat_id = int(ORIG_PART.mat[ti])
    if ti in EAST_WALL_VIS:
        # Keep exterior east wall north of y=6.45 (full height) AND upper parapet strip y>=5.80, z>=-2.29 (seals slit1!)
        _emit_poly(_clip_poly_plane(_tri_to_dicts(ti), np.array([0.0, 1.0, 0.0]), 6.45), mat_id)
        for poly in [_clip_poly_plane(_clip_poly_plane(_tri_to_dicts(ti), np.array([0.0, -1.0, 0.0]), -6.45), np.array([0.0, 0.0, 1.0]), -2.29)]:
            _emit_poly(_clip_poly_plane(poly, np.array([0.0, 1.0, 0.0]), 5.75), mat_id)
    elif ti in SOUTH_WALL_VIS:
        # Keep exterior south wall west of x=-5.45 (full height) AND upper parapet strip x<=-4.85, z>=-2.62 (seals slit2 & Bay 3/4 37px slit!)
        _emit_poly(_clip_poly_plane(_tri_to_dicts(ti), np.array([-1.0, 0.0, 0.0]), 5.45), mat_id)
        for poly in [_clip_poly_plane(_clip_poly_plane(_tri_to_dicts(ti), np.array([1.0, 0.0, 0.0]), -5.45), np.array([0.0, 0.0, 1.0]), -2.62)]:
            _emit_poly(_clip_poly_plane(poly, np.array([-1.0, 0.0, 0.0]), 4.85), mat_id)
    elif ti in PARAPET_CLIP_VIS:
        # Keep only the portion NW of the Bay 3 partition wall (outside the teepee cone interior!)
        _emit_poly(_clip_poly_plane(_tri_to_dicts(ti), _b3_plane_n, _b3_plane_d), mat_id)
    elif ti in CONE_WING_CLIP_VIS:
        # Keep only portions OUTSIDE the rear wing outer box so dark diagonal stripes vanish inside!
        for poly in _clip_tri_out_box(_tri_to_dicts(ti), np.array([RW_X0 - 0.2, RW_Y0 - 0.25, -4.85]), np.array([-2.30, RW_Y1 + 0.25, -1.79])):
            _emit_poly(poly, mat_id)
    else:
        _tris.append(tuple(ORIG_PART.t[ti]))
        _mats.append(mat_id)

orig_part_cut = dff.Part(
    np.array(_verts, float), np.array(_tris, int), np.array(_mats, int), ORIG_PART.materials,
    np.array(_uvs, float), np.array(_norms, float), np.array(_days, np.uint8), np.array(_nights, np.uint8),
    flags=ORIG_PART.flags
)

# Drop collision triangles matching removed visual faces OR inside the teepee-to-wing archway passage
removed_ctrs = [ORIG_PART.v[ORIG_PART.t[i]].mean(0) for i in REMOVE_VIS]
cone_wing_ctrs = [ORIG_PART.v[ORIG_PART.t[i]].mean(0) for i in CONE_WING_CLIP_VIS]
old_c = B.collision
keep_ct = []
for i, tri in enumerate(old_c.t):
    ctr = old_c.v[tri].mean(0)
    if any(np.linalg.norm(ctr - rc) < 0.08 for rc in removed_ctrs):
        continue
    if any(np.linalg.norm(ctr - cc) < 0.08 for cc in cone_wing_ctrs):
        continue
    # Also drop any old parapet/wing collision tri on the SE side of Bay 3 below z = -2.0
    if -5.5 < ctr[0] < -2.3 and 1.6 < ctr[1] < 7.6 and ctr[2] < -1.9:
        continue
    keep_ct.append(i)

new_c = col.Collision(B.name, B.number)
new_c.cover = old_c.cover.copy()
new_c.v = old_c.v.copy()
new_c.t = old_c.t[keep_ct].copy()
new_c.mat = old_c.mat[keep_ct].copy()
new_c.light = old_c.light[keep_ct].copy()

# Keep ONLY collision box 4 (the distant sign pole) and rebuild clean solid boxes for the rear wing walls
# leaving the red back door opening (x = RDOOR_X0..RDOOR_X1, z = F..RDOOR_TOP) and the teepee junction OPEN!
new_c.boxes = [old_c.boxes[4]]
def col_box(x0, y0, z0, x1, y1, z1):
    new_c.boxes.append((float(x0), float(y0), float(z0), float(x1), float(y1), float(z1), 0, 0, 0, 0))

# Rear wing outer walls (exact original thickness 0.24 m, height -4.79..-1.785)
col_box(RW_X0 - 0.23, RW_Y0 - 0.26, -4.79, RW_X0, RW_Y1 + 0.26, -1.785)           # west outer wall
col_box(RW_X0 - 0.23, RW_Y0 - 0.26, -4.79, -5.45, RW_Y0, -1.785)                    # south outer wall up to teepee corner
col_box(RW_X0 - 0.23, RW_Y1, -4.79, RDOOR_X0, RW_Y1 + 0.26, -1.785)                 # north outer wall left of back door
col_box(RDOOR_X1, RW_Y1, -4.79, -2.313, RW_Y1 + 0.26, -1.785)                       # north outer wall right of back door
col_box(RDOOR_X0, RW_Y1, RDOOR_TOP, RDOOR_X1, RW_Y1 + 0.26, -1.785)                 # lintel above back door
# Also restore collision for the exterior east wall strip (y >= 6.45)
col_box(-2.55, 6.45, -4.79, -2.313, RW_Y1 + 0.26, -1.785)
# Rear wing flat roof collision (west of teepee Bay 3)
col_box(RW_X0 - 0.23, RW_Y0 - 0.26, -2.29, -5.05, RW_Y1 + 0.26, -1.785)

p.change_building([orig_part_cut], new_c)
B = p.building

# ---------------------------------------------------------------------------------------------------- shell: teepee + rear wing
shell = sets.Set(p, 'trading post shell', (0, 0, 0), 270, 0)
m = shell.mesh

def quad(pts, n, tex, colour=(255, 255, 255), tile=1.0, light=1.0, fit=False):
    m.face(pts, n, tex, colour, tile, light=light, fit=fit)

def pent_floor_and_cone():
    """Saltillo terracotta floor + vaulted conical adobe ceiling + zigzag frieze + 5 corner teepee poles."""
    c_apex = (float(APEX[0]), float(APEX[1]), F)
    # 5 triangular floor slices across the pentagon (exact fit inside walls, no jutting past corners!)
    for i in range(5):
        a, b_ = bay_span(i)
        a_ext = APEX + (a - APEX) * 1.005
        b_ext = APEX + (b_ - APEX) * 1.005
        pts = [(c_apex[0], c_apex[1], F), (float(a_ext[0]), float(a_ext[1]), F), (float(b_ext[0]), float(b_ext[1]), F)]
        m.face(pts, (0, 0, 1), TILE_T, (255, 255, 255), 0.90)
    # Tight collision floor slabs matching the interior footprint (pentagon inner disk + rear wing)
    m.solid((-4.95, -2.35, F - 0.14), (3.30, 5.65, F))
    m.solid((RW_X0 - 0.20, RW_Y0 - 0.10, F - 0.14), (-3.00, RW_Y1 + 0.20, F))

    # Vaulted teepee interior cone: stays strictly inside the outer stucco cone (r_outer = 4.46 at z=-2.43)!
    # Outer cone measured radii from APEX: z=-2.43 -> r=4.460, z=+1.18 -> r=2.296, z=+4.094 -> r=0.403
    def ring_pt(corner_xy, z):
        r_outer = 4.460 - 0.6219 * (z + 2.43)
        r_inner = max(0.30, r_outer - 0.34)
        u_dir = corner_xy - APEX
        return APEX + u_dir * (r_inner / np.linalg.norm(u_dir))

    z_levels = [
        (BAY_TOP, -1.35, PLASTER_T, 1.3, (244, 232, 208)),
        (-1.35, -0.45, ZIGZAG_T, 1.0, (255, 255, 255)),
        (-0.45, CONE_RING_Z, PLASTER_T, 1.6, (238, 224, 198)),
    ]
    # 5 wide bay edges (CCW order): exact window/door ends from des_indianstore, ALL at r=4.63 m (100% inside!)
    _BAY_TRIS = [
        [183, 184, 173, 174, 175, 176, 179, 180],   # Bay 0: SE front door + sidelights
        [177, 178],                                 # Bay 1: East window
        [181, 182],                                 # Bay 2: NE window
        [187, 188],                                 # Bay 3: NW archway into rear wing
        [185, 186],                                 # Bay 4: SW window
    ]
    _BAY_ENDS = [bay_endpoints(ts) for ts in _BAY_TRIS]

    # Chamfered decagonal soffit + 5 solid corner piers connecting adjacent bay window ends directly!
    # Every single vertex sits strictly inside des_indianstore's real decagonal shell — ZERO outside points, ZERO sky gaps!
    for i in range(5):
        a, b_ = bay_span(i)
        mid = (a + b_) / 2
        inward = APEX - mid
        inward /= np.linalg.norm(inward)
        n_in = (float(inward[0] * 0.88), float(inward[1] * 0.88), -0.47)
        wa, wb = _BAY_ENDS[i]
        # Next bay's start vertex (around Corner i)
        wc, _ = _BAY_ENDS[(i + 1) % 5]
        k0_xy, k1_xy = ring_pt(a, BAY_TOP), ring_pt(b_, BAY_TOP)
        # Keep wa..wb ordering consistent with a..b_
        if np.dot(wb - wa, b_ - a) < 0:
            wa, wb = wb, wa
        if i != 3:
            # Solid bay-window header soffit (single-sided facing down)
            q_bay = [(float(wa[0]), float(wa[1]), BAY_TOP), (float(wb[0]), float(wb[1]), BAY_TOP),
                     (float(k1_xy[0]), float(k1_xy[1]), BAY_TOP), (float(k0_xy[0]), float(k0_xy[1]), BAY_TOP)]
            m.face(q_bay, (0, 0, -1), PLASTER_T, (226, 212, 188), 1.0, light=0.95)
            m.collision.add_faces(np.array(q_bay, float), [[0, 1, 2], [0, 2, 3]], 0)
        else:
            # Bay 3 soffit bridges inner cone ring straight over the archway partition wall
            q_b3 = [(float(wa[0]), float(wa[1]), BAY_TOP), (float(wb[0]), float(wb[1]), BAY_TOP),
                    (float(k1_xy[0]), float(k1_xy[1]), BAY_TOP), (float(k0_xy[0]), float(k0_xy[1]), BAY_TOP)]
            m.face(q_b3, (0, 0, -1), PLASTER_T, (226, 212, 188), 1.0, light=0.95)
            m.collision.add_faces(np.array(q_b3, float), [[0, 1, 2], [0, 2, 3]], 0)
        # Ensure wc is the start vertex of next bay ordered with bay_span((i+1)%5)
        a_n, b_n = bay_span((i + 1) % 5)
        wc, wd = _BAY_ENDS[(i + 1) % 5]
        if np.dot(wd - wc, b_n - a_n) < 0:
            wc, wd = wd, wc
        p_end, p_nxt = wb, wc
        # Keep the chamfered corner pier top edge strictly inside the outer stucco cone (r=4.22 m)
        # AND seal the 2 narrow triangular side wedges connecting straight back to the vertical window jambs (p_end, p_nxt)!
        # Zero white rectangles in front.png, zero gaps beside any window, zero outside points!
        ch_mid = (p_end + p_nxt) / 2
        ch_u = p_nxt - p_end
        ch_len = float(np.linalg.norm(ch_u))
        if ch_len > 0.05 and i in (0, 1, 4):
            ch_u /= ch_len
            ch_out = np.array([ch_u[1], -ch_u[0]])
            if np.dot(ch_out, ch_mid - APEX) < 0:
                ch_out = -ch_out
            p0_e = p_end - ch_u * 0.08
            p1_e = p_nxt + ch_u * 0.08
            def _in422(pt):
                d = pt - APEX
                ln = float(np.linalg.norm(d))
                return APEX + d * (min(ln, 4.22) / ln) if ln > 4.22 else pt
            p0_t, p1_t = _in422(p0_e), _in422(p1_e)
            v0 = (float(p0_e[0]), float(p0_e[1]), F)
            v1 = (float(p1_e[0]), float(p1_e[1]), F)
            v2 = (float(p1_t[0]), float(p1_t[1]), BAY_TOP)
            v3 = (float(p0_t[0]), float(p0_t[1]), BAY_TOP)
            ni = (-float(ch_out[0]), -float(ch_out[1]), 0.0)
            no = (float(ch_out[0]), float(ch_out[1]), 0.0)
            for tri_f in ((v0, v1, v2), (v0, v2, v3)):
                m.face(list(tri_f), ni, PLASTER_T, (244, 232, 208), 1.0)
                m.face(list(tri_f), no, PLASTER_T, (186, 174, 158), 1.0)
            m.collision.add_faces(np.array([v0, v1, v2, v3], float), [[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]], 0)
            m.rod((v0[0], v0[1], F + 0.06), (v1[0], v1[1], F + 0.06), 0.06, PINE_T, CEDAR_DK, sides=4)
            # Seal both narrow corner wedges connecting top of window jamb (p_end/p_nxt at BAY_TOP) to sloped pier top (p0_t/p1_t)!
            w0_top = (float(p_end[0]), float(p_end[1]), BAY_TOP)
            w1_top = (float(p_nxt[0]), float(p_nxt[1]), BAY_TOP)
            for w_b, w_t, p_t, side_n in [((float(p_end[0]), float(p_end[1]), F), w0_top, v3, (-ch_u[0], -ch_u[1], 0.0)),
                                          ((float(p_nxt[0]), float(p_nxt[1]), F), w1_top, v2, (ch_u[0], ch_u[1], 0.0))]:
                m.face([w_b, w_t, p_t], side_n, PLASTER_T, (236, 224, 200), 1.0)
                m.face([w_b, w_t, p_t], (-side_n[0], -side_n[1], 0.0), PLASTER_T, (186, 174, 158), 1.0)
                m.collision.add_faces(np.array([w_b, w_t, p_t], float), [[0, 1, 2], [2, 1, 0]], 0)
        for z0, z1, tex, t_sz, col_ in z_levels:
            p0, p1 = ring_pt(a, z0), ring_pt(b_, z0)
            p2, p3 = ring_pt(b_, z1), ring_pt(a, z1)
            pts = [(float(p0[0]), float(p0[1]), z0), (float(p1[0]), float(p1[1]), z0),
                   (float(p2[0]), float(p2[1]), z1), (float(p3[0]), float(p3[1]), z1)]
            if tex == ZIGZAG_T:
                m.face(pts, n_in, tex, col_, uv=[(0, 1), (2, 1), (2, 0), (0, 0)], light=1.08)
            else:
                m.face(pts, n_in, tex, col_, t_sz, light=1.08)
        # Exposed dark cedar corner rib pole sloping from inside floor corner up to the smoke-hole ring!
        top_pt = ring_pt(a, CONE_RING_Z)
        bot_dir = a - APEX
        bot_pt = APEX + bot_dir * (4.18 / np.linalg.norm(bot_dir))
        m.rod((float(bot_pt[0]), float(bot_pt[1]), F),
              (float(k0_xy[0]), float(k0_xy[1]), BAY_TOP), 0.072, PINE_T, CEDAR_DK, sides=8)
        m.rod((float(k0_xy[0]), float(k0_xy[1]), BAY_TOP),
              (float(top_pt[0]), float(top_pt[1]), CONE_RING_Z), 0.078, PINE_T, CEDAR_DK, sides=8)
        # Solid header lintel / dark timber fascia framing top inner rim of each bay cone panel (slightly extended to miter cleanly at corners)
        _hb = k1_xy - k0_xy
        _hb_u = _hb / max(1e-6, float(np.linalg.norm(_hb)))
        _k0x, _k1x = k0_xy - _hb_u * 0.06, k1_xy + _hb_u * 0.06
        m.rod((float(_k0x[0]), float(_k0x[1]), BAY_TOP + 0.02),
              (float(_k1x[0]), float(_k1x[1]), BAY_TOP + 0.02), 0.064, PINE_T, CEDAR_DK, sides=6)

    # Close the two angled piers connecting Bay 2 (NW edge) and Bay 4 (SW/NW edge) straight into Bay 3 wall ends!
    # Pick the exact end of Bay 2 / Bay 3 / Bay 4 around corners 2 and 3 — every vertex stays strictly inside des_indianstore!
    w2_near = min(_BAY_ENDS[2], key=lambda q: np.linalg.norm(q - np.array([-2.50, 6.57])))
    w4_near = min(_BAY_ENDS[4], key=lambda q: np.linalg.norm(q - np.array([-5.78, 1.71])))
    a3_2 = min(_BAY_ENDS[3], key=lambda q: np.linalg.norm(q - CORNERS[2]))
    a3_4 = min(_BAY_ENDS[3], key=lambda q: np.linalg.norm(q - CORNERS[3]))
    def _two_sided_quad(v0, v1, v2, v3, n_in, col_in=(244, 232, 208), col_out=(186, 174, 158), collide=True):
        """Emit matching triangles on both sides so non-planar quads never tent apart."""
        n_ou = (-n_in[0], -n_in[1], -n_in[2])
        for tf in ((v0, v1, v2), (v0, v2, v3)):
            m.face(list(tf), n_in, PLASTER_T, col_in, 1.0)
            m.face(list(tf), n_ou, PLASTER_T, col_out, 1.0)
        if collide:
            m.collision.add_faces(np.array([v0, v1, v2, v3], float), [[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]], 0)

    for w_pt, a3_pt, w_b3, out_n, bay_corner in [
        (w2_near, a3_2, np.array([-2.50, 6.57]), np.array([0.0, 1.0]), CORNERS[2]),
        (w4_near, a3_4, np.array([-5.78, 1.71]), np.array([-1.0, 0.0]), CORNERS[3]),
    ]:
        # Overlap w_pt side by 0.06 m only; keep w_b3 flush so nothing pushes past the outer cone/rear-wing wall!
        d_ = w_b3 - w_pt; dl_ = float(np.linalg.norm(d_))
        if dl_ > 0.01:
            d_ /= dl_; p0_ = w_pt - d_ * 0.06; p1_ = w_b3
        else:
            p0_, p1_ = w_pt, w_b3
        def _in410(pt):
            dd = pt - APEX; lnn = float(np.linalg.norm(dd))
            return APEX + dd * (min(lnn, 4.10) / lnn) if lnn > 4.10 else pt
        t0_, t1_ = _in410(p0_), _in410(p1_)
        v0 = (float(p0_[0]), float(p0_[1]), F)
        v1 = (float(p1_[0]), float(p1_[1]), F)
        v2 = (float(t1_[0]), float(t1_[1]), BAY_TOP)
        v3 = (float(t0_[0]), float(t0_[1]), BAY_TOP)
        ni = (-float(out_n[0]), -float(out_n[1]), 0.0)
        _two_sided_quad(v0, v1, v2, v3, ni)
        # Seal both narrow corner wedges connecting vertical window/wall edges to sloped pier top
        w0_t = (float(p0_[0]), float(p0_[1]), BAY_TOP)
        w1_t = (float(p1_[0]), float(p1_[1]), BAY_TOP)
        a3_t = (float(a3_pt[0]), float(a3_pt[1]), BAY_TOP)
        for wb_, wt_, vt_, sn_ in [
            ((float(p0_[0]), float(p0_[1]), F), w0_t, v3, (-float(d_[0]), -float(d_[1]), 0.0)),
            ((float(p1_[0]), float(p1_[1]), F), w1_t, v2, (float(d_[0]), float(d_[1]), 0.0)),
        ]:
            m.face([wb_, wt_, vt_], sn_, PLASTER_T, (236, 224, 200), 1.0)
            m.face([wb_, wt_, vt_], (-sn_[0], -sn_[1], 0.0), PLASTER_T, (186, 174, 158), 1.0)
            m.collision.add_faces(np.array([wb_, wt_, vt_], float), [[0, 1, 2], [2, 1, 0]], 0)
        # Overhead solid flat soffit fan closing the entire corner pocket between w_pt, a3_pt, w_b3, v3, v2, and k_near!
        # Every vertex is already on the inner bay edge or inside r<=4.21 — zero outside points, zero sky gaps!
        k_near = ring_pt(bay_corner, BAY_TOP)
        kn_3 = (float(k_near[0]), float(k_near[1]), BAY_TOP)
        if bay_corner is CORNERS[2]:
            # Bay 2/3: avoid w0_t..a3_t centroid drifting into outer cone notch near (-2.11, 6.04)!
            _caps = (
                (kn_3, v3, v2),
                (kn_3, v3, w0_t),
                (kn_3, a3_t, v2),
                (kn_3, a3_t, w1_t),
                (a3_t, w1_t, v2),
            )
        else:
            # Bay 3/4: full 6-triangle soffit fan (every vertex & centroid is strictly inside!)
            _caps = (
                (kn_3, v3, v2),
                (kn_3, v3, w0_t),
                (kn_3, w0_t, a3_t),
                (kn_3, a3_t, v2),
                (a3_t, w0_t, w1_t),
                (a3_t, w1_t, v2),
            )
        for tri_cap in _caps:
            m.face(list(tri_cap), (0, 0, -1), PLASTER_T, (226, 212, 188), 1.0, light=0.95)
            m.face(list(tri_cap), (0, 0, 1), PLASTER_T, (186, 174, 158), 1.0, light=0.95)
            m.collision.add_faces(np.array(tri_cap, float), [[0, 1, 2], [2, 1, 0]], 0)
        # Solid inner vertical backing from v3..v2 up to -2.28 to close the rear-wing junction completely!
        _two_sided_quad((v3[0], v3[1], BAY_TOP), (v2[0], v2[1], BAY_TOP),
                        (v2[0], v2[1], -2.28), (v3[0], v3[1], -2.28), ni)

    # Solid dark wood collar cap at top of the teepee cone (warm indirect skylight rim below)
    cap_pts = []
    for i in range(5):
        a, _ = bay_span(i)
        tp = ring_pt(a, CONE_RING_Z)
        cap_pts.append((float(tp[0]), float(tp[1]), CONE_RING_Z))
    m.face(cap_pts, (0, 0, -1), PINE_T, CEDAR_DK, 0.8, light=0.9)
    # Interior hanging smoke-hole ring
    for i in range(5):
        a, b_ = cap_pts[i], cap_pts[(i + 1) % 5]
        m.rod(a, b_, 0.09, PINE_T, (84, 54, 34), sides=6)

pent_floor_and_cone()

# Bay 3 solid adobe partition wall separating showroom from rear wing, WITH a wide 1.84 x 2.12 m cased archway!
b3_a, b3_b = bay_span(3)
b3_u = ARCH_U
b3_n = ARCH_N  # points NW into the rear wing
# Archway runs from -ARCH_OPEN_W/2 to +ARCH_OPEN_W/2 along b3_u from ARCH_CTR
arch_p0 = ARCH_CTR - b3_u * (ARCH_OPEN_W / 2)
arch_p1 = ARCH_CTR + b3_u * (ARCH_OPEN_W / 2)
ARCH_TOP = F + ARCH_OPEN_H
ARCH_THICK = 0.22  # thick adobe partition wall

def wall_segment(p0_2d, p1_2d, z0, z1, out_n, tex_in=PLASTER_T, tex_out=PLASTER_T, solid=True):
    """Two-sided wall segment extruded from p0..p1 along out_n by ARCH_THICK."""
    p0_in = p0_2d - out_n * (ARCH_THICK / 2)
    p1_in = p1_2d - out_n * (ARCH_THICK / 2)
    p0_ou = p0_2d + out_n * (ARCH_THICK / 2)
    p1_ou = p1_2d + out_n * (ARCH_THICK / 2)
    n_in = (-float(out_n[0]), -float(out_n[1]), 0.0)
    n_ou = (float(out_n[0]), float(out_n[1]), 0.0)
    # Showroom face
    m.face([(float(p0_in[0]), float(p0_in[1]), z0), (float(p1_in[0]), float(p1_in[1]), z0),
            (float(p1_in[0]), float(p1_in[1]), z1), (float(p0_in[0]), float(p0_in[1]), z1)], n_in, tex_in, PAINT_COL, 1.1)
    # Backroom face
    m.face([(float(p1_ou[0]), float(p1_ou[1]), z0), (float(p0_ou[0]), float(p0_ou[1]), z0),
            (float(p0_ou[0]), float(p0_ou[1]), z1), (float(p1_ou[0]), float(p1_ou[1]), z1)], n_ou, tex_out, PAINT_COL, 1.1)
    # Solid collision via extruded quad? Build simple 2-side collision tris!
    if solid:
        pts_v = np.array([
            [p0_in[0], p0_in[1], z0], [p1_in[0], p1_in[1], z0], [p1_in[0], p1_in[1], z1], [p0_in[0], p0_in[1], z1],
            [p0_ou[0], p0_ou[1], z0], [p1_ou[0], p1_ou[1], z0], [p1_ou[0], p1_ou[1], z1], [p0_ou[0], p0_ou[1], z1],
        ], float)
        tris_c = [[0, 1, 2], [0, 2, 3], [5, 4, 7], [5, 7, 6], [4, 0, 3], [4, 3, 7], [1, 5, 6], [1, 6, 2]]
        m.collision.add_faces(pts_v, tris_c, 0)

# Order b3_a, b3_b along ARCH_U: b3_a is NORTH (-2.38, 6.57), b3_b is SOUTH (-5.78, 1.71)!
if np.dot(b3_b - b3_a, b3_u) < 0:
    b3_a, b3_b = b3_b, b3_a
# Also order arch_p0, arch_p1 in the SAME direction along b3_u!
if np.dot(arch_p1 - arch_p0, b3_u) < 0:
    arch_p0, arch_p1 = arch_p1, arch_p0
wall_segment(b3_a, arch_p0, F, -2.28, b3_n)
wall_segment(arch_p1, b3_b, F, -2.28, b3_n)
wall_segment(arch_p0, arch_p1, ARCH_TOP, -2.28, b3_n)
# Return side closures connecting angled Bay 3 ends cleanly to rear wing outer walls (zero slits!)
# Top meets rear wing roof slab (-2.29) cleanly and stays 100% inside des_indianstore!
wall_segment(np.array([-2.50, RW_Y1 + 0.08]), np.array([-2.50, float(b3_a[1]) - 0.14]), F, -2.28, np.array([-1.0, 0.0]))
wall_segment(b3_b - b3_u * 0.12, np.array([-5.40, RW_Y0 + 0.06]), F, -2.28, np.array([0.0, -1.0]))
# Solid corner seal closing the tiny gap between Bay 2 pier (-2.38, 6.57) and north return wall (-2.50, 6.57)
wall_segment(np.array([-2.38, 6.57]), np.array([-2.60, 6.57]), F, -2.28, np.array([0.0, 1.0]))
# Solid corner seal closing the tiny gap between Bay 4 pier (-5.78, 1.71) and south return wall (-5.40, 1.88)
wall_segment(np.array([-5.80, 1.71]), np.array([-5.32, 1.88]), F, -2.28, np.array([0.0, -1.0]))
# Dark timber archway jambs & header casing
for jp in (arch_p0, arch_p1):
    m.rod((float(jp[0]), float(jp[1]), F), (float(jp[0]), float(jp[1]), ARCH_TOP + 0.06), 0.145, PINE_T, CEDAR_DK, sides=4)
_ap0x, _ap1x = arch_p0 - b3_u * 0.06, arch_p1 + b3_u * 0.06
m.rod((float(_ap0x[0]), float(_ap0x[1]), ARCH_TOP), (float(_ap1x[0]), float(_ap1x[1]), ARCH_TOP), 0.145, PINE_T, CEDAR_DK, sides=4)

# Rear wing interior floor & ceiling as a STRICTLY CONVEX 5-gon (no crossed diagonals, exact outward normals!)
rw_floor_poly = [(RW_X0, RW_Y0, F), (-5.66, RW_Y0, F), (float(b3_a[0]), float(b3_a[1]), F),
                 (-2.38, RW_Y1, F), (RW_X0, RW_Y1, F)]
m.face(rw_floor_poly, (0, 0, 1), PINE_T, (198, 168, 132), 1.3)
rw_ceil_poly = [(RW_X0, RW_Y0, RW_H), (-5.66, RW_Y0, RW_H), (float(b3_a[0]), float(b3_a[1]), RW_H),
                (-2.38, RW_Y1, RW_H), (RW_X0, RW_Y1, RW_H)]
m.face(rw_ceil_poly, (0, 0, -1), PLASTER_T, (236, 226, 208), 1.4, light=1.08)
# Exposed ceiling joists in the back workshop
for bx in (-9.9, -8.3, -6.7, -5.1):
    m.box((bx - 0.08, RW_Y0 + 0.02, RW_H - 0.13), (bx + 0.08, RW_Y1 - 0.02, RW_H), PINE_T, CEDAR_DK)

# West wall (x = RW_X0)
m.face([(RW_X0, RW_Y0, F), (RW_X0, RW_Y1, F), (RW_X0, RW_Y1, RW_H), (RW_X0, RW_Y0, RW_H)], (1, 0, 0), PLASTER_T, PAINT_COL, 1.2)
m.box((RW_X0, RW_Y0, F), (RW_X0 + 0.025, RW_Y1, F + 0.11), PINE_T, CEDAR_DK)
# South wall (y = RW_Y0) up to corner of Bay 3 (no protruding wall into teepee!)
m.face([(RW_X0, RW_Y0, F), (-5.45, RW_Y0, F), (-5.45, RW_Y0, RW_H), (RW_X0, RW_Y0, RW_H)], (0, 1, 0), PLASTER_T, PAINT_COL, 1.2)
m.box((RW_X0, RW_Y0, F), (-5.45, RW_Y0 + 0.025, F + 0.11), PINE_T, CEDAR_DK)
# North wall (y = RW_Y1) split cleanly around red back door opening (RDOOR_X0..RDOOR_X1, F..RDOOR_TOP)
m.face([(RW_X0, RW_Y1, F), (RDOOR_X0, RW_Y1, F), (RDOOR_X0, RW_Y1, RW_H), (RW_X0, RW_Y1, RW_H)], (0, -1, 0), PLASTER_T, PAINT_COL, 1.2)
m.face([(RDOOR_X1, RW_Y1, F), (-2.38, RW_Y1, F), (-2.38, RW_Y1, RW_H), (RDOOR_X1, RW_Y1, RW_H)], (0, -1, 0), PLASTER_T, PAINT_COL, 1.2)
m.face([(RDOOR_X0, RW_Y1, RDOOR_TOP), (RDOOR_X1, RW_Y1, RDOOR_TOP), (RDOOR_X1, RW_Y1, RW_H), (RDOOR_X0, RW_Y1, RW_H)], (0, -1, 0), PLASTER_T, PAINT_COL, 1.2)
m.box((RW_X0, RW_Y1 - 0.025, F), (RDOOR_X0, RW_Y1, F + 0.11), PINE_T, CEDAR_DK)
m.box((RDOOR_X1, RW_Y1 - 0.025, F), (-2.38, RW_Y1, F + 0.11), PINE_T, CEDAR_DK)
# Threshold & dark-red door jamb lining matching des_wigwamdoor outside (solid dark red texture, zero pink tint!)
m.face([(RDOOR_X0, RW_Y1, F), (RDOOR_X1, RW_Y1, F), (RDOOR_X1, 7.62, F), (RDOOR_X0, 7.62, F)], (0, 0, 1), PINE_T, (112, 102, 92), 0.8)
m.box((-7.984, RW_Y1, F), (RDOOR_X0, 7.62, RDOOR_TOP + 0.04), RED_DOOR_T, (255, 255, 255))
m.box((RDOOR_X1, RW_Y1, F), (-7.008, 7.62, RDOOR_TOP + 0.04), RED_DOOR_T, (255, 255, 255))
m.box((-7.984, RW_Y1, RDOOR_TOP), (-7.008, 7.62, RDOOR_TOP + 0.08), RED_DOOR_T, (255, 255, 255))

m.make()

# ---------------------------------------------------------------------------------------------------- storefront glass & frames
sets.glass(p)
win_frames = sets.Set(p, 'window frames', (0, 0, 0), 270, 1)
win_glass = sets.Set(p, 'window panes', (0, 0, 0), 270, 2)


def make_bay_window(tris, panes=3, inset=0.0):
    """Real clear glass storefront window with slim dark-bronze aluminium frame & mullions."""
    ctr, u, n, w, deg = bay_frame(tris)
    ctr = ctr - n * inset
    a = ctr - u * (w / 2)
    b_ = ctr + u * (w / 2)
    def wbox(s0, s1, z0, z1, d=0.07, col_=BRONZE):
        p0, p1 = a + u * s0, a + u * s1
        corners = [
            [p0[0] - n[0] * d, p0[1] - n[1] * d, z0],
            [p1[0] - n[0] * d, p1[1] - n[1] * d, z0],
            [p1[0] + n[0] * d, p1[1] + n[1] * d, z0],
            [p0[0] + n[0] * d, p0[1] + n[1] * d, z0],
            [p0[0] - n[0] * d, p0[1] - n[1] * d, z1],
            [p1[0] - n[0] * d, p1[1] - n[1] * d, z1],
            [p1[0] + n[0] * d, p1[1] + n[1] * d, z1],
            [p0[0] + n[0] * d, p0[1] + n[1] * d, z1],
        ]
        # Draw all 6 faces with proper winding using our own helper
        fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
        ns = [(-n[0], -n[1], 0), (n[0], n[1], 0), (u[0], u[1], 0), (-u[0], -u[1], 0), (0, 0, 1), (0, 0, -1)]
        for f_idx, fn in zip(fs, ns):
            win_frames.mesh.face([corners[k] for k in f_idx], fn, BRONZE_T, (255, 255, 255), 0.5)

    wbox(0, w, F, F + 0.06)                       # bottom sill rail
    wbox(0, w, BAY_TOP - 0.06, BAY_TOP)           # top head rail
    wbox(0, 0.085, F, BAY_TOP)                    # left jamb (generous seal into pier)
    wbox(w - 0.085, w, F, BAY_TOP)                # right jamb (generous seal into pier)
    for k in range(1, panes):
        sx = w * k / panes
        wbox(sx - 0.022, sx + 0.022, F, BAY_TOP)  # vertical mullions
    # Mid transom bar echoing classic desert storefront
    wbox(0, w, BAY_TOP - 0.52, BAY_TOP - 0.48)

    # Clear glass pane & collision
    q = [(float(a[0]), float(a[1]), F + 0.04), (float(b_[0]), float(b_[1]), F + 0.04),
         (float(b_[0]), float(b_[1]), BAY_TOP - 0.04), (float(a[0]), float(a[1]), BAY_TOP - 0.04)]
    win_glass.mesh.face(q, (-float(n[0]), -float(n[1]), 0.0), 'a51_glass', (218, 228, 232),
                        uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    # Collision slab for glass
    d = 0.025
    gv = np.array([
        [a[0] - n[0] * d, a[1] - n[1] * d, F], [b_[0] - n[0] * d, b_[1] - n[1] * d, F],
        [b_[0] - n[0] * d, b_[1] - n[1] * d, BAY_TOP], [a[0] - n[0] * d, a[1] - n[1] * d, BAY_TOP],
        [a[0] + n[0] * d, a[1] + n[1] * d, F], [b_[0] + n[0] * d, b_[1] + n[1] * d, F],
        [b_[0] + n[0] * d, b_[1] + n[1] * d, BAY_TOP], [a[0] + n[0] * d, a[1] + n[1] * d, BAY_TOP],
    ], float)
    win_glass.mesh.collision.add_faces(gv, [[0, 1, 2], [0, 2, 3], [5, 4, 7], [5, 7, 6]], 0)


make_bay_window([183, 184], panes=1)
make_bay_window([179, 180], panes=1)
make_bay_window([177, 178], panes=3)
make_bay_window([181, 182], panes=3)
make_bay_window([185, 186], panes=3)

# Front double glass door frame (slim bronze jambs + transom header above 2.10 m door leaves)
d_a, d_b = bay_endpoints([173, 174, 175, 176])
def door_trim_bar(p0_2d, p1_2d, z0, z1, d=0.075):
    u = DOOR_U; n = DOOR_N
    corners = [
        [p0_2d[0] - n[0] * d, p0_2d[1] - n[1] * d, z0], [p1_2d[0] - n[0] * d, p1_2d[1] - n[1] * d, z0],
        [p1_2d[0] + n[0] * d, p1_2d[1] + n[1] * d, z0], [p0_2d[0] + n[0] * d, p0_2d[1] + n[1] * d, z0],
        [p0_2d[0] - n[0] * d, p0_2d[1] - n[1] * d, z1], [p1_2d[0] - n[0] * d, p1_2d[1] - n[1] * d, z1],
        [p1_2d[0] + n[0] * d, p1_2d[1] + n[1] * d, z1], [p0_2d[0] + n[0] * d, p0_2d[1] + n[1] * d, z1],
    ]
    fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
    ns = [(-n[0], -n[1], 0), (n[0], n[1], 0), (u[0], u[1], 0), (-u[0], -u[1], 0), (0, 0, 1), (0, 0, -1)]
    for f_idx, fn in zip(fs, ns):
        win_frames.mesh.face([corners[k] for k in f_idx], fn, BRONZE_T, (255, 255, 255), 0.5)

# Clear opening between jambs is 1.84 m (d_a+0.08..d_b-0.08) so two 0.95 m leaves overlap jambs by 3 cm each!
door_trim_bar(d_a, d_a + DOOR_U * 0.08, F, BAY_TOP)
door_trim_bar(d_b - DOOR_U * 0.08, d_b, F, BAY_TOP)
door_trim_bar(d_a, d_b, F + 2.07, BAY_TOP)
win_frames.mesh.make()
win_glass.mesh.make(glass=True)

# Real swinging double glass front door (two shop_narrow leaves, 0.95 x 2.10 m each, both swinging +-90 deg!)
h_left = d_a + DOOR_U * 0.048
h_right = d_b - DOOR_U * 0.048
leaf_deg_l = math.degrees(math.atan2(DOOR_U[1], DOOR_U[0]))
leaf_deg_r = (leaf_deg_l + 180.0) % 360.0
front_door_l = p.door('shop_narrow', (float(h_left[0]), float(h_left[1]), F), leaf_deg_l, limits=(-90, 90))
front_door_r = p.door('shop_narrow', (float(h_right[0]), float(h_right[1]), F), leaf_deg_r, limits=(-90, 90))

# Real swinging red-framed back exit door ('push' matches des_wigwamdoor outside!)
back_door = p.door('push', (-7.971, 7.50, F), 0, limits=(-90, 90))

# ---------------------------------------------------------------------------------------------------- helper functions
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def clay_pot(mesh, cx, cy, z, r=0.14, h=0.22, col_pot=TERRA, stripe=(236, 222, 194)):
    """A hand-painted Pueblo-style terracotta pot/vase."""
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.35), r * 0.65, PLASTER_T, col_pot, sides=10, end_radius=r)
    mesh.rod((cx, cy, z + h * 0.35), (cx, cy, z + h * 0.58), r, PLASTER_T, stripe, sides=10, end_radius=r * 1.02)
    mesh.rod((cx, cy, z + h * 0.58), (cx, cy, z + h * 0.85), r * 1.02, PLASTER_T, col_pot, sides=10, end_radius=r * 0.68)
    mesh.rod((cx, cy, z + h * 0.85), (cx, cy, z + h), r * 0.72, PLASTER_T, TURQ, sides=10, end_radius=r * 0.74)


def mini_cactus(mesh, cx, cy, z, scale=1.0):
    """A cute potted desert saguaro cactus souvenir."""
    r = 0.08 * scale
    mesh.rod((cx, cy, z), (cx, cy, z + 0.14 * scale), r * 0.82, PLASTER_T, TERRA, sides=8, end_radius=r)
    mesh.rod((cx, cy, z + 0.12 * scale), (cx, cy, z + 0.145 * scale), r * 0.88, PLASTER_T, (86, 68, 48), sides=8)
    mesh.rod((cx, cy, z + 0.14 * scale), (cx, cy, z + 0.44 * scale), r * 0.42, PLASTER_T, (74, 118, 62), sides=7)
    mesh.rod((cx, cy, z + 0.25 * scale), (cx + r * 0.9, cy, z + 0.26 * scale), r * 0.25, PLASTER_T, (74, 118, 62), sides=6)
    mesh.rod((cx + r * 0.9, cy, z + 0.26 * scale), (cx + r * 0.9, cy, z + 0.38 * scale), r * 0.25, PLASTER_T, (74, 118, 62), sides=6)


def window_bench(name, tris, length=2.55, seed=1):
    """Low redwood window display table (0.60 m tall — stays far below sightline!) loaded with pottery & curios."""
    ctr, u, n, w, deg = bay_frame(tris)
    at = ctr - n * 0.44
    # Set local: facing into showroom = deg + 180 (so Set +y points INWARD toward APEX, -y points OUT at window)
    s = sets.Set(p, name, (float(at[0]), float(at[1]), F), (deg + 180) % 360, seed)
    bm = s.mesh
    hl = length / 2
    bm.box((-hl, -0.24, 0.54), (hl, 0.24, 0.60), PINE_T, (186, 134, 86))
    for lx in (-hl + 0.14, hl - 0.14):
        bm.box((lx - 0.05, -0.20, 0.0), (lx + 0.05, 0.20, 0.54), PINE_T, CEDAR_DK)
    bm.box((-hl + 0.16, -0.14, 0.18), (hl - 0.16, 0.14, 0.22), PINE_T, CEDAR_DK)
    # Pots, woven baskets, wooden souvenir boxes & cacti on the display table
    clay_pot(bm, -hl + 0.42, 0.0, 0.60, r=0.16, h=0.28, col_pot=TERRA, stripe=CREAM)
    clay_pot(bm, -hl + 0.84, 0.02, 0.60, r=0.12, h=0.20, col_pot=(196, 146, 86), stripe=TURQ)
    mini_cactus(bm, 0.0, 0.0, 0.60, scale=1.05)
    bm.box((0.32, -0.12, 0.60), (0.64, 0.12, 0.74), BLANKET_T, (255, 255, 255), fit=True)
    bm.box((0.36, -0.11, 0.74), (0.60, 0.11, 0.84), PINE_T, (198, 166, 118))
    clay_pot(bm, hl - 0.42, 0.0, 0.60, r=0.15, h=0.25, col_pot=(148, 86, 62), stripe=OCHRE)
    bm.solid((-hl, -0.24, 0), (hl, 0.24, 0.60))
    s.occupies((-hl, -0.24, 0), (hl, 0.24, 0.92))
    bm.make()


# ---------------------------------------------------------------------------------------------------- showroom furniture
# 1. Central woven kilim rug (flat, crisp geometric pattern — NOT dirt!)
rug_s = sets.Set(p, 'central rug', (float(APEX[0]), float(APEX[1]), F), 270, 10)
rug_s.mesh.face([(-1.75, -1.75, 0.006), (1.75, -1.75, 0.006), (1.75, 1.75, 0.006), (-1.75, 1.75, 0.006)],
                (0, 0, 1), RUG_T, fit=True)
rug_s.mesh.make()

# 2. Central tiered carved-pine curio display island right on the rug
isl = sets.Set(p, 'curio island', (float(APEX[0]), float(APEX[1]), F), 270, 11)
im = isl.mesh
im.rod((0, 0, 0.0), (0, 0, 0.08), 0.78, PINE_T, CEDAR_DK, sides=8)
im.rod((0, 0, 0.08), (0, 0, 0.74), 0.64, PINE_T, (176, 132, 86), sides=8)
im.rod((0, 0, 0.74), (0, 0, 0.80), 0.82, PINE_T, (208, 166, 116), sides=8)
# Upper display riser
im.rod((0, 0, 0.80), (0, 0, 1.04), 0.40, PINE_T, (192, 148, 98), sides=8)
# Centerpiece tall Pueblo vase + two smaller flanking pots + mini cactus + "petrified wood" rock + plaque
clay_pot(im, 0.0, 0.0, 1.04, r=0.18, h=0.38, col_pot=TERRA, stripe=CREAM)
clay_pot(im, -0.44, -0.26, 0.80, r=0.14, h=0.24, col_pot=TURQ, stripe=CREAM)
clay_pot(im, 0.44, -0.24, 0.80, r=0.13, h=0.22, col_pot=OCHRE, stripe=INK)
mini_cactus(im, -0.42, 0.30, 0.80, scale=0.95)
# "Genuine Petrified Wood" chunk & wooden box + upright humorous sign facing the front door!
im.rod((0.36, 0.30, 0.80), (0.40, 0.32, 0.94), 0.11, PLASTER_T, (132, 112, 92), sides=7, end_radius=0.09)
im.box((0.02, -0.60, 0.80), (0.44, -0.56, 0.97), PLASTER_T, CEDAR_DK,
       faces={'y': dict(texture='tb_petrified', colour=(255, 255, 255), fit=True)})
im.box((-0.38, -0.56, 0.80), (-0.06, -0.34, 0.89), BLANKET_T, (255, 255, 255), fit=True)
im.solid((-0.78, -0.78, 0), (0.78, 0.78, 1.04))
isl.occupies((-0.80, -0.80, 0), (0.80, 0.80, 1.45))
im.make()

# 3. Checkout Counter facing SE toward the front door (placed inside Bay 2 at y~4.3 so clerk stands near the sunlit NE window!)
CTR_X, CTR_Y = -0.35, 4.05
CTR_FACE = (WIN2_DEG + 180) % 360   # looks SOUTH-WEST/SOUTH toward the front door!
cs = sets.Set(p, 'checkout counter', (CTR_X, CTR_Y, F), CTR_FACE, 20)
cm = cs.mesh
# Set local: -y faces customer/front door, +y faces clerk/NE window
cm.box((-1.15, -0.34, 0.0), (1.15, 0.34, 0.88), PINE_T, (186, 138, 90))
cm.box((-1.16, -0.35, 0.0), (1.16, -0.32, 0.11), PINE_T, CEDAR_DK)
# Decorative geometric blanket runner on the front panel facing customers
cm.box((-0.90, -0.36, 0.18), (0.90, -0.34, 0.76), BLANKET_T, (255, 255, 255), fit=True)
# Wide oiled-pine countertop
cm.box((-1.20, -0.39, 0.88), (1.20, 0.39, 0.93), PINE_T, (216, 174, 122))
# Counter props: brass service bell, stacked gift boxes, small ceramic dish, cactus
cm.rod((0.76, -0.12, 0.93), (0.76, -0.12, 0.98), 0.05, STEEL, (216, 178, 86), sides=10)
cm.box((-0.96, -0.22, 0.93), (-0.64, 0.06, 1.04), PINE_T, (198, 162, 112))
cm.box((-0.92, -0.18, 1.04), (-0.68, 0.02, 1.12), PLASTER_T, TURQ)
mini_cactus(cm, 0.98, 0.08, 0.93, scale=0.65)
cm.solid((-1.18, -0.36, 0), (1.18, 0.36, 0.93))
cs.occupies((-1.18, -0.36, 0), (1.18, 0.36, 1.25))
cm.make()

# Vintage cash register 2369 (keys at +y in model space -> facing = (WIN2_DEG + 180) puts keys facing the clerk at NE!)
prop(2369, CTR_X + 0.12 * math.cos(math.radians(WIN2_DEG + 90)),
     CTR_Y + 0.12 * math.sin(math.radians(WIN2_DEG + 90)), (WIN2_DEG + 180) % 360, z=F + 0.93, collide=False)

# 4. Low redwood display benches inside Bay 1 (East) and Bay 4 (SW) — windows remain 100% open above 0.48 m!
window_bench('east window bench', [177, 178], length=2.85, seed=31)
window_bench('sw window bench', [185, 186], length=2.65, seed=32)

# 5. Free-standing Postcard & Map Spinner Rack near East/SE solid corner pier (well clear of front door swings!)
pcr = sets.Set(p, 'postcard rack', (2.30, 0.05, F), 180, 40)
prm = pcr.mesh
prm.rod((0, 0, 0.0), (0, 0, 0.06), 0.26, STEEL, BRONZE, sides=8)
prm.rod((0, 0, 0.06), (0, 0, 1.56), 0.032, STEEL, BRONZE, sides=8)
prm.box((-0.24, -0.24, 0.56), (0.24, 0.24, 1.48), POSTCARD_T, (255, 255, 255), fit=True)
prm.rod((0, 0, 1.56), (0, 0, 1.66), 0.20, PLASTER_T, TERRA, sides=8, end_radius=0.14)
prm.solid((-0.26, -0.26, 0), (0.26, 0.26, 1.66))
pcr.occupies((-0.26, -0.26, 0), (0.26, 0.26, 1.66))
prm.make()

# 6. Cozy showroom rocking chair (2096, front -y) near SW corner clear of sidelight & bench, facing NE toward curio island!
prop(2096, -2.10, -1.20, 61)
prop(2253, -1.68, -2.18, 0)         # floor planter by left sidelight (clear of front door swing!)
prop(2253, 2.75, 4.15, 180)         # floor planter in NE corner pier
prop(2253, -2.22, 5.75, 90)         # floor planter beside Bay 2/3 pier

# 7. Forged-iron wagon-wheel chandelier hanging from the teepee smoke-hole!
chan = sets.Set(p, 'wagon wheel chandelier', (float(APEX[0]), float(APEX[1]), F), 270, 50)
ch = chan.mesh
CH_Z = 3.25   # local height above floor -> world ~ -1.49 (plenty of headroom!)
ch.rod((0, 0, CH_Z), (0, 0, CONE_RING_Z - F), 0.025, STEEL, (38, 34, 32), sides=6)
for i in range(8):
    a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
    r = 0.85
    p0 = (r * math.cos(a0), r * math.sin(a0), CH_Z)
    p1 = (r * math.cos(a1), r * math.sin(a1), CH_Z)
    ch.rod(p0, p1, 0.045, STEEL, (54, 46, 40), sides=6)
    ch.rod((0, 0, CH_Z), p0, 0.022, STEEL, (54, 46, 40), sides=6)
    if i % 2 == 0:
        ch.rod((p0[0], p0[1], CH_Z + 0.04), (p0[0], p0[1], CH_Z + 0.22), 0.085, PLASTER_T, (255, 232, 178), sides=8)
        ch.rod((p0[0], p0[1], CH_Z + 0.22), (p0[0], p0[1], CH_Z + 0.25), 0.095, STEEL, (54, 46, 40), sides=8)
ch.make()

# ---------------------------------------------------------------------------------------------------- showroom wall signs & tapestry
def hang_face(at_2d, z_mid, normal_2d, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (float(at_2d[0]), float(at_2d[1]), z_mid), 270, 16)
    n = np.array([normal_2d[0], normal_2d[1]], float)
    n /= np.linalg.norm(n)
    u = np.array([-n[1], n[0]])
    off = n * 0.03
    q = [
        (float(off[0] - u[0] * width / 2), float(off[1] - u[1] * width / 2), -height / 2),
        (float(off[0] + u[0] * width / 2), float(off[1] + u[1] * width / 2), -height / 2),
        (float(off[0] + u[0] * width / 2), float(off[1] + u[1] * width / 2), height / 2),
        (float(off[0] - u[0] * width / 2), float(off[1] - u[1] * width / 2), height / 2),
    ]
    s.mesh.face(q, (float(n[0]), float(n[1]), 0.0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
    # Clean dark cedar back face so signs never vanish from behind when looking through windows
    s.mesh.face(q[::-1], (-float(n[0]), -float(n[1]), 0.0), PINE_T, CEDAR_DK, 0.5)
    s.mesh.make()

# Welcome sign above the front door inside (facing into the showroom)
hang_face(DOOR_CTR, BAY_TOP - 0.22, -DOOR_N, 'tb_welcome', 1.56, 0.38, 'welcome')
# "WORKSHOP & OFFICE" header above the Bay 3 archway (facing into the showroom)
hang_face(ARCH_CTR - ARCH_N * 0.14, ARCH_TOP + 0.22, -ARCH_N, 'tb_backroom', 1.38, 0.32, 'backroom')
# Hours card on right solid pier of front door (clear of both corner rib pole & cone!)
_, w0r_b = bay_endpoints([179, 180])
pier_r_ctr = w0r_b + (CORNERS[0] - w0r_b) * 0.24
hang_face(pier_r_ctr, F + 1.50, -DOOR_N, 'tb_hours', 0.36, 0.36, 'hours')

# Hanging woven blanket tapestry on the solid wall right of Bay 3 archway (facing showroom)
bl_ctr = arch_p1 + (b3_b - arch_p1) * 0.50 - b3_n * 0.12
hang_face(bl_ctr, F + 1.30, -b3_n, BLANKET_T, 0.78, 1.05, 'blanket_r')
bl_l_ctr = b3_a + (arch_p0 - b3_a) * 0.50 - b3_n * 0.12
hang_face(bl_l_ctr, F + 1.30, -b3_n, BLANKET_T, 0.78, 1.05, 'blanket_l')

# ---------------------------------------------------------------------------------------------------- rear wing: office, workshop & stockroom
# 1. Stockroom shelving along West wall (x = RW_X0, facing +x = 0 deg)
sets.shelves(p, (RW_X0, 4.65, F), 0, units=3, levels=4, height=1.98, goods=('preserves', 'paper', 'tools', 'paint'),
             frame=PINE_T, colour=(186, 146, 98), seed=61)
# Wooden shipping crates stacked neatly in SW corner
prop(1355, RW_X0 + 0.55, 2.48, 0)
prop(1355, RW_X0 + 0.55, 2.48, 12, z=F + 0.40)

# 2. Craftsman's beadwork & pottery repair workbench along South wall (y = RW_Y0, facing +y = 90 deg)
wb = sets.Set(p, 'craft workbench', (-7.95, RW_Y0, F), 90, 62)
wbm = wb.mesh
# Set local: back at y=0, front at y=-0.68
wbm.box((-1.20, -0.68, 0.80), (1.20, -0.02, 0.86), PINE_T, (206, 166, 118))
for lx in (-1.12, 1.06):
    wbm.box((lx, -0.62, 0.0), (lx + 0.06, -0.06, 0.80), PINE_T, CEDAR_DK)
wbm.box((-1.08, -0.58, 0.22), (1.08, -0.08, 0.26), PINE_T, CEDAR_DK)
# Half-painted terracotta pots, turquoise & ochre paint jars, wooden tool caddy
clay_pot(wbm, -0.78, -0.34, 0.86, r=0.13, h=0.22, col_pot=TERRA, stripe=CREAM)
clay_pot(wbm, -0.42, -0.30, 0.86, r=0.10, h=0.17, col_pot=TURQ, stripe=OCHRE)
for jx, col_j in ((-0.08, TERRA), (0.08, TURQ), (0.24, OCHRE), (0.40, CREAM)):
    wbm.rod((jx, -0.22, 0.86), (jx, -0.22, 0.99), 0.042, PLASTER_T, col_j, sides=8)
    wbm.rod((jx, -0.22, 0.99), (jx, -0.22, 1.01), 0.045, STEEL, (186, 190, 194), sides=8)
wbm.box((0.68, -0.48, 0.86), (1.02, -0.18, 0.98), PINE_T, (176, 134, 88))
# Wall shelf above workbench
wbm.box((-1.05, -0.28, 1.54), (1.05, -0.02, 1.58), PINE_T, CEDAR_DK)
for bx in (-0.82, 0.82):
    wbm.box((bx - 0.03, -0.24, 1.40), (bx + 0.03, -0.02, 1.54), STEEL, BRONZE)
for cx, col_c in ((-0.65, TERRA), (-0.30, (208, 162, 92)), (0.15, TURQ), (0.55, CREAM)):
    clay_pot(wbm, cx, -0.15, 1.58, r=0.09, h=0.18, col_pot=col_c, stripe=CREAM)
wbm.solid((-1.20, -0.68, 0), (1.20, 0, 0.86))
wb.occupies((-1.20, -0.68, 0), (1.20, 0, 1.85))
wbm.make()
prop(2196, -7.10, RW_Y0 + 0.25, 90, z=F + 0.86, collide=False)   # work lamp on bench
prop(1720, -8.35, RW_Y0 + 1.02, 270)                              # chair (front -y) facing south AT bench!

# 3. Shopkeeper's Office Desk in NW corner (left of back door, x=-9.10, y=6.78, facing south=270 deg)
desk = sets.Set(p, 'office desk', (-9.10, RW_Y1, F), 270, 63)
dkm = desk.mesh
# Set local with facing=270: back at y=0 (world RW_Y1=7.36), front into room at y=-0.72? Wait:
# Check sets.Set facing=270: local +y is world +y (north), local -y is world -y (south)!
# Let's build the desk with world-offset check: use back against north wall (local y=+0.02..+0.74)? No, in sets.py:
#   facing=270 puts Set local -y pointing INTO the room (south)! Let's check village_dillimore.py line 369:
#   Set(..., (x, Y0, F), 90) -> local -y points +y (north, into room)! So facing=270 puts local -y pointing -y (south, into room)!
dkm.box((-0.78, -0.74, 0.70), (0.78, -0.02, 0.75), PINE_T, (186, 142, 92))
dkm.box((-0.74, -0.70, 0.0), (-0.34, -0.06, 0.70), PINE_T, CEDAR_DK)
dkm.box((0.34, -0.70, 0.0), (0.74, -0.06, 0.70), PINE_T, CEDAR_DK)
# Paper ledger stack + desk blotter
dkm.box((-0.30, -0.56, 0.75), (0.28, -0.20, 0.76), PLASTER_T, (64, 96, 86))
dkm.box((-0.24, -0.50, 0.76), (0.14, -0.28, 0.79), PLASTER_T, CREAM)
dkm.solid((-0.78, -0.74, 0), (0.78, 0, 0.75))
desk.occupies((-0.78, -0.74, 0), (0.78, 0, 1.05))
dkm.make()
sets.telephone(p, (-8.62, RW_Y1 - 0.34, F + 0.75), 270, (56, 54, 52), seed=64)
sets.cup(p, (-9.56, RW_Y1 - 0.36, F + 0.75), 270, TERRA, mug=True, seed=65)
prop(2197, -10.50, RW_Y1 - 0.50, 270)   # metal filing cabinet tucked beside desk (clear of walls & desk!)
# Extra solid box around office chair 1806 so checks see full chair footprint
_oc = sets.Set(p, 'office chair solid', (-9.10, RW_Y1 - 1.15, F), 270, 99)
_oc.mesh.solid((-0.27, -0.27, 0), (0.27, 0.27, 0.85))
_oc.mesh.make()
prop(1806, -9.10, RW_Y1 - 1.15, 270, collide=False)    # office chair (front +y) facing north AT desk!
# Framed San Andreas desert map on the wall above the desk
sets.picture(p, (-9.10, RW_Y1, F), 270, image=pictures.state_map((-1400, 900), (600, 2600), (512, 384)),
             width=1.08, height=0.76, z=1.55, mount=0.03, frame=CEDAR_DK)

# 4. Small Break Corner Table right of back door (x=-5.85, y=RW_Y1, facing south=270)
brk = sets.Set(p, 'break counter', (-5.75, RW_Y1, F), 270, 66)
bkm = brk.mesh
bkm.box((-0.62, -0.56, 0.0), (0.62, -0.02, 0.84), PINE_T, (176, 134, 88))
bkm.box((-0.64, -0.58, 0.84), (0.64, -0.02, 0.88), PINE_T, (214, 174, 126))
bkm.solid((-0.64, -0.58, 0), (0.64, 0, 0.88))
brk.occupies((-0.64, -0.58, 0), (0.64, 0, 1.35))
bkm.make()
prop(2500, -5.98, RW_Y1 - 0.30, 270, z=F + 0.88, collide=False)   # coffee brewer
sets.cup(p, (-5.42, RW_Y1 - 0.32, F + 0.88), 270, CREAM, mug=True, seed=67)
sets.cup(p, (-5.26, RW_Y1 - 0.24, F + 0.88), 240, TURQ, mug=True, seed=68)

# Backroom warm ceiling lamps (2 clean shade pendants)
sets.ceiling_lamps(p, (-7.85, 4.62, F), 270, RW_H - F, rows=1, columns=2, spacing=(3.2, 2.0), style='shade', colour=(255, 238, 202))

# ---------------------------------------------------------------------------------------------------- doormats
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 70)
# Front double door mat (oriented along DOOR_U / DOOR_N inside showroom)
mat_c = DOOR_CTR - DOOR_N * 0.52
mats.mesh.face([
    (float(mat_c[0] - DOOR_U[0] * 0.82 - DOOR_N[0] * 0.42), float(mat_c[1] - DOOR_U[1] * 0.82 - DOOR_N[1] * 0.42), F + 0.006),
    (float(mat_c[0] + DOOR_U[0] * 0.82 - DOOR_N[0] * 0.42), float(mat_c[1] + DOOR_U[1] * 0.82 - DOOR_N[1] * 0.42), F + 0.006),
    (float(mat_c[0] + DOOR_U[0] * 0.82 + DOOR_N[0] * 0.42), float(mat_c[1] + DOOR_U[1] * 0.82 + DOOR_N[1] * 0.42), F + 0.006),
    (float(mat_c[0] - DOOR_U[0] * 0.82 + DOOR_N[0] * 0.42), float(mat_c[1] - DOOR_U[1] * 0.82 + DOOR_N[1] * 0.42), F + 0.006),
], (0, 0, 1), MAT_T, fit=True)
# Back door mat
mats.mesh.face([(RDOOR_XC - 0.50, RW_Y1 - 0.82, F + 0.006), (RDOOR_XC + 0.50, RW_Y1 - 0.82, F + 0.006),
                (RDOOR_XC + 0.50, RW_Y1 - 0.02, F + 0.006), (RDOOR_XC - 0.50, RW_Y1 - 0.02, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (3 locals + customers)
# Clerk stands behind checkout counter facing front door
CLERK_2D = np.array([CTR_X, CTR_Y]) + WIN2_N * 0.72
PAY_2D = np.array([CTR_X, CTR_Y]) - WIN2_N * 0.96
DOOR_IN = DOOR_CTR - DOOR_N * 1.15
DOOR_OUT = DOOR_CTR + DOOR_N * 2.20
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y, z=None):
    return '%.2f,%.2f,%.2f' % tuple(local(float(x), float(y), (F if z is None else z) + 1.0))


NODES = [
    tuple(DOOR_OUT),                                          # 1: outside front door
    tuple(DOOR_IN),                                           # 2: just inside front door
    (1.25, 0.20),                                             # 3: right aisle near postcard rack
    (1.55, 2.55),                                             # 4: east bay aisle
    tuple(PAY_2D),                                            # 5: checkout counter pay spot
    (-2.50, 2.75),                                            # 6: west aisle toward archway
    (-2.10, -0.50),                                           # 7: SW bay aisle
]
LINKS = '1-2,2-3,3-4,4-5,2-7,7-6,6-5'
# Exits hidden behind the solid SW pier buttress / desert ridge, both verified walkable straight to Node 1
EXITS = [(-6.4, -10.6), (-6.4, -11.6)]
SPOTS = [(4, 0), (5, (WIN2_DEG) % 360), (6, 180), (7, (WIN4_DEG) % 360)]

# Bounding box covering both teepee & rear wing for OSA indoor zone
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(RW_X0, -3.15, F - 0.5), *local(3.55, RW_Y1 + 0.3, CONE_RING_Z + 0.5))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.TradingBarrancas]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.TradingBarrancas]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,45
Clerk=196, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(APEX[0], APEX[1]), *local(float(CLERK_2D[0]), float(CLERK_2D[1]), F + 1.0),
       turn((WIN2_DEG + 180) % 360), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q, z=-4.89 if i == 0 else None)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(WIN2_DEG % 360))

# 2 static locals inside: a tourist browsing the SW pottery bench, and the craftsman checking jars at the back workbench
CROWD = [
    (158, (-3.15, 0.35), (WIN4_DEG) % 360, 'COP_AMBIENT, Copbrowse_loop'),
    (130, (-7.95, RW_Y0 + 1.32), 270, 'PED, IDLE_stance'),
]
p.ini += '\n[Crowd.TradingBarrancas]\nRadius=45\nCenter=%s\n' % node(APEX[0], APEX[1]) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(at[0], at[1], F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(float(DOOR_OUT[0]), float(DOOR_OUT[1]), F + 0.5)

def bay_opening(tris, depth=0.10):
    ctr, u, n, w, deg = bay_frame(tris)
    p.opening((-depth, -w / 2 - 0.03, F - 0.36), (depth, w / 2 + 0.03, BAY_TOP + 0.05),
              axis=0, degrees=deg, around=(float(ctr[0]), float(ctr[1]), 0.0))

# Front double door clear opening matches jamb inner faces (d_a+0.075..d_b-0.075, height F..F+2.07)
p.opening((-0.08, -(DOOR_W / 2 - 0.075), F), (0.08, (DOOR_W / 2 - 0.075), F + 2.07),
          axis=0, degrees=DOOR_DEG, around=(float(DOOR_CTR[0]), float(DOOR_CTR[1]), 0.0))
bay_opening([183, 184])             # Left sidelight
bay_opening([179, 180])             # Right sidelight
bay_opening([177, 178])             # East window
bay_opening([181, 182])             # NE window
bay_opening([185, 186])             # SW window
# Back red metal door (exact outer wall face y=7.617, clear width RDOOR_X0..RDOOR_X1, top F+2.07)
p.opening((RDOOR_X0, RW_Y1 - 0.05, F), (RDOOR_X1, 7.617, RDOOR_TOP), axis=1)

p.goals = {name: local(float(x), float(y), F + 0.25) for name, (x, y) in {
    'front door inside': tuple(DOOR_IN),
    'curio island': (float(APEX[0]) + 1.4, float(APEX[1]) - 0.5),
    'checkout counter': tuple(PAY_2D),
    'behind counter': tuple(CLERK_2D),
    'east window bench': (2.10, 1.80),
    'sw window bench': (-2.65, 0.25),
    'postcard rack': (1.55, 0.05),
    'back archway': tuple(ARCH_CTR - ARCH_N * 1.15),
    'backroom center': (-7.0, 4.6),
    'stock shelves': (-9.75, 4.65),
    'workbench': (-7.95, RW_Y0 + 1.45),
    'office desk': (-9.30, RW_Y1 - 1.95),
    'break corner': (-5.75, RW_Y1 - 1.35),
    'back door inside': (RDOOR_XC, RW_Y1 - 1.15),
    'back door outside': (RDOOR_XC, 9.20),
}.items()}

EYES = [local(float(x), float(y), F + 1.65) for x, y in (
    tuple(DOOR_IN), (float(APEX[0]) + 1.4, float(APEX[1]) - 0.6), (float(APEX[0]) - 1.5, float(APEX[1]) - 0.6),
    (1.9, 1.8), (1.3, 3.6), (-1.2, 3.0), tuple(PAY_2D), tuple(CLERK_2D),
    (-2.8, 0.4), tuple(ARCH_CTR - ARCH_N * 1.2), tuple(ARCH_CTR + ARCH_N * 1.2),
    (-7.0, 4.6), (-9.6, 4.6), (-8.0, 3.5), (-9.1, 5.5), (-6.0, 6.0), (RDOOR_XC, RW_Y1 - 1.0),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((5.2, -16.2, F + 2.6), (0.3, -1.6, F + 2.1), (1280, 800), 58)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-4.2, 2.2, F + 21.5), (-4.2, 2.22, F), (1280, 800), 54, cut=B.position[2] + BAY_TOP + 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((float(DOOR_IN[0]), float(DOOR_IN[1]), F + 1.68), (-0.8, 3.8, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-9.8, 5.5, F + 1.68), (-5.8, 3.0, F + 1.05), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    back_ext = look((-7.5, 16.5, F + 2.4), (-7.5, 7.2, F + 1.4), (1280, 800), 58)
    back_ext.save(os.path.join(folder, 'back_ext.png'))
    counter_v = look((1.4, 1.8, F + 1.62), (CTR_X, CTR_Y, F + 1.15), (1280, 800), 74)
    counter_v.save(os.path.join(folder, 'counter.png'))
    east_v = look((-1.0, 1.0, F + 1.62), (3.1, 1.8, F + 1.10), (1280, 800), 78)
    east_v.save(os.path.join(folder, 'east_bay.png'))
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
