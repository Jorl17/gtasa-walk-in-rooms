"""Oakwood Model Railway House in Glen Park, Los Santos (east wing of glenphouse04_lax).

A lived-in 1992 bungalow whose living room has been taken over by a sprawling HO-scale model railway of San Andreas:
a sculpted tabletop landscape with Mount Chiliad hills, arched dark tunnels, pine woods, a creek and steel truss bridge,
a miniature town with depot and water tower, a steam train emerging from the tunnel and a diesel switcher on the siding,
an angled operator control console with rotary brass throttles and toggle switches, walnut shelves lined with
locomotives, a hobby repair workbench, warm brown cord wallpaper, a hickory-striped train driver's cap on a courtyard-door
coat hook, a patient wife's sewing corner squeezed under the north-west window, and an opal globe lamp hanging over the tracks.

The courtyard front door and all six exterior windows inside the east wing's north section are real and cut cleanly to
match glenphouse04_lax. Because glenphouse04_lax appears 4 times on the map, this copy gets its own model number with
[Map] Swap= so the other three houses stay untouched.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import life
import pictures
import scene
import sets
import txd
from place import Place

p = Place('ModelRailLS', 'glenphouse04_lax', (1957, -1073), 102580, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of glenphouse04_lax (east wing, adjacent to street along +x):
# Outer walls: west (courtyard) x=2.891, east (street) x=8.391, north y=8.703, porch bump-out x=2.492 (y=1.414..4.414).
# Ground laeglenpark01 is flat at z=-2.172 under the whole wing and courtyard.
F, H = -2.10, 0.78               # +7.2 cm above ground; 2.88 m cozy bungalow ceiling below 1.582 col / 1.703 roof
X0, X1 = 3.05, 8.23              # inner faces (5.18 m wide)
Y0, Y1 = -2.60, 8.55             # inner faces (11.15 m long; closes off the unused south wing)

# Exact painted door and window openings measured from glenphouse04_lax (compdoor1_lae, ws_boxhouse_wins3):
DOOR_RAW = (2.109, 3.711, -2.414, 0.281)
DOOR_C = 2.91
DOOR = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening

WEST_WINDOWS = (
    (6.016, 7.016, -1.211, 0.195),
    (-1.961, -0.523, -0.789, 0.383),
)
EAST_WINDOWS = (
    (6.016, 7.016, -0.914, 0.492),
    (-1.719, -0.766, -0.656, 0.516),
)
NORTH_WINDOWS = (
    (3.578, 4.859, -0.758, 0.336),
    (6.562, 7.562, -0.906, 0.492),
)

WEST_GLASS, EAST_GLASS, NORTH_GLASS = 2.94, 8.34, 8.65


# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


_rng = np.random.RandomState(401)

# 0. Rich 8x8 color swatch palette (16x16 px per swatch with subtle surface grain) so painted props render with
#    true deep 1992 colors (never washed out by scene preview's ambient floor)! Single texture = 1 draw call.
_SWATCH_DEFS = {
    'charcoal': (42, 46, 50),      'iron': (54, 58, 62),          'steel': (168, 174, 178),     'console': (56, 62, 68),
    'brass': (192, 152, 68),       'loco_blk': (34, 36, 40),      'loco_roof': (54, 56, 60),    'oxide': (138, 52, 38),
    'caboose': (156, 38, 34),      'cab_roof': (72, 36, 32),      'diesel_blu': (44, 78, 122),  'diesel_grn': (56, 88, 56),
    'cream': (218, 206, 178),      'coach_yel': (196, 154, 54),   'tank_crm': (198, 192, 176),  'box_brn': (112, 74, 48),
    'box_blu': (56, 78, 108),      'box_tan': (168, 142, 98),     'box_red': (142, 60, 46),     'box_slat': (76, 98, 112),
    'box_olv': (84, 102, 78),      'brick_dep': (142, 66, 52),    'roof_shg': (86, 58, 46),     'roof_slat': (74, 68, 62),
    'stucco_crm': (216, 200, 170), 'stucco_sag': (164, 180, 158), 'stucco_adb': (198, 170, 134),'chapel': (224, 218, 204),
    'barn_red': (138, 52, 42),     'asphalt': (66, 66, 70),       'water': (52, 96, 112),       'bank': (142, 122, 88),
    'ballast': (112, 106, 98),     'portal': (122, 118, 110),     'dark_hole': (16, 14, 14),    'truss': (64, 72, 78),
    'pine1': (36, 64, 34),         'pine2': (44, 76, 40),         'pine3': (54, 88, 48),        'buffer': (152, 42, 34),
    'car_red': (154, 46, 42),      'car_blu': (56, 88, 122),      'car_yel': (198, 166, 64),    'toolbox': (144, 42, 36),
    'mat_grn': (46, 94, 66),       'paint_red': (158, 46, 38),    'paint_blu': (48, 82, 128),   'paint_yel': (206, 168, 58),
    'jacket': (78, 72, 50),        'jacket_dk': (64, 58, 40),     'navy': (34, 46, 72),         'shoe': (76, 48, 28),
    'sew_crm': (222, 212, 188),    'sew_dk': (204, 194, 168),     'iron_brd': (208, 202, 186),  'pin_red': (164, 40, 36),
    'bolt_red': (138, 58, 48),     'bolt_grn': (68, 98, 82),      'bolt_och': (176, 138, 66),   'spool_mag': (126, 58, 88),
    'concrete': (138, 134, 124),   'stucco_ext': (158, 128, 94),  'dado': (86, 58, 38),         'cornice': (214, 202, 178),
}
_pal_img = np.full((128, 128, 3), 128, dtype=float)
_PAL_UV = {}
for _idx, (_name, _rgb) in enumerate(_SWATCH_DEFS.items()):
    _r, _c = divmod(_idx, 8)
    _y0, _x0 = _r * 16, _c * 16
    _pal_img[_y0:_y0 + 16, _x0:_x0 + 16, :] = _rgb
    _pal_img[_y0:_y0 + 16, _x0:_x0 + 16, :] += _rng.normal(0, 3.0, (16, 16, 1))
    _PAL_UV[_name] = ((_x0 + 8) / 128.0, (_y0 + 8) / 128.0)
PAL_T = p.texture('mr_pal', Image.fromarray(np.clip(_pal_img, 0, 255).astype(np.uint8)), plain=True)


def sw_uv(name):
    return _PAL_UV[name]


def sw_box(m, low, high, name, skip='', solid=False, light=1.0):
    """Axis-aligned box painted with a rich swatch from PAL_T (zero ambient washout!)."""
    uv = [sw_uv(name)] * 4
    faces = {k: dict(texture=PAL_T, colour=(255, 255, 255), uv=uv) for k in 'xXyYzZ'}
    m.box(low, high, PAL_T, (255, 255, 255), solid=solid, skip=skip, faces=faces, light=light)


def sw_rod(m, a, b, r, name, sides=6, caps=True, end_radius=None):
    """Cylinder/cone painted with a rich swatch from PAL_T."""
    uv_pt = sw_uv(name)
    aa, bb = np.asarray(a, float), np.asarray(b, float)
    axis = (bb - aa) / (np.linalg.norm(bb - aa) or 1.0)
    ring = sets._ring(axis, sides)
    far = r if end_radius is None else end_radius
    for p0, p1 in zip(ring, ring[1:]):
        out = (p0 + p1) / 2
        m.face([aa + p0 * r, aa + p1 * r, bb + p1 * far, bb + p0 * far], out, PAL_T, (255, 255, 255), uv=[uv_pt] * 4)
    if caps:
        m.face([aa + p0 * r for p0 in ring[:-1]], -axis, PAL_T, (255, 255, 255), uv=[uv_pt] * sides)
        m.face([bb + p0 * far for p0 in ring[:-1]], axis, PAL_T, (255, 255, 255), uv=[uv_pt] * sides)


# 1. Brown cord wallpaper (warm 1970s/80s tobacco-brown ribbed corduroy vertical stripe, softly aged for 1992)
_cord = np.zeros((128, 128, 3), dtype=float)
for x in range(128):
    rib = math.sin(x * math.pi / 4.0) * 14.0
    band = math.sin(x * math.pi / 16.0) * 9.0
    _cord[:, x, 0] = 122 + rib + band
    _cord[:, x, 1] = 86 + rib * 0.78 + band * 0.75
    _cord[:, x, 2] = 60 + rib * 0.58 + band * 0.55
for y in range(0, 128, 2):
    _cord[y:y + 1, :, :] -= 4.0
_cord += _rng.normal(0, 3.8, (128, 128, 1))
CORD_T = p.texture('mr_cord', Image.fromarray(np.clip(_cord, 0, 255).astype(np.uint8)), plain=True)

# 2. Warm aged oak strip hardwood floor
_flr = np.zeros((128, 128, 3), dtype=float)
for row in range(8):
    y0, y1 = row * 16, (row + 1) * 16
    tone = _rng.uniform(-14, 14)
    _flr[y0:y1, :, 0] = 138 + tone
    _flr[y0:y1, :, 1] = 98 + tone * 0.78
    _flr[y0:y1, :, 2] = 64 + tone * 0.55
    _flr[y0:y0 + 1, :, :] *= 0.62
    joint = int((row * 47 + 23) % 128)
    _flr[y0:y1, joint:joint + 1, :] *= 0.65
for x in range(128):
    _flr[:, x, :] += math.sin(x * 0.25) * 2.5
_flr += _rng.normal(0, 3.8, (128, 128, 1))
FLOOR_T = p.texture('mr_floor', Image.fromarray(np.clip(_flr, 0, 255).astype(np.uint8)), plain=True)

# 3. Dark walnut wood trim & cabinetry
_wal = np.zeros((128, 128, 3), dtype=float)
_wal[:, :] = (92, 62, 40)
for y in range(0, 128, 8):
    _wal[y:y + 8, :] += _rng.uniform(-7, 7)
for x in range(128):
    _wal[:, x] += math.sin(x * 0.18) * 3.0
_wal += _rng.normal(0, 3.2, (128, 128, 1))
WALNUT_T = p.texture('mr_walnut', Image.fromarray(np.clip(_wal, 0, 255).astype(np.uint8)), plain=True)

# 4. Warm aged cream plaster ceiling
_pl = _rng.normal(228, 4.0, (64, 64, 1)).repeat(3, 2)
_pl[:, :, 1] -= 5
_pl[:, :, 2] -= 16
CEIL_T = p.texture('mr_ceil', Image.fromarray(np.clip(_pl, 0, 255).astype(np.uint8)), plain=True)

# 5. Neutral white paint texture (for opal globe bulb glow & magazine page)
PAINT = p.texture('mr_paint', Image.fromarray(np.clip(_rng.normal(240, 2.5, (64, 64, 1)).repeat(3, 2), 0, 255).astype(np.uint8)), plain=True)

# 6. Vintage woven living-room rug (burgundy, cream, ochre, slate border — clearly a woven carpet!)
_rug = Image.new('RGB', (128, 128), (118, 46, 42))
dr = ImageDraw.Draw(_rug)
dr.rectangle((4, 4, 123, 123), outline=(214, 194, 152), width=5)
dr.rectangle((11, 11, 116, 116), outline=(54, 72, 78), width=4)
dr.rectangle((18, 18, 109, 109), outline=(188, 146, 74), width=3)
dr.polygon([(64, 30), (96, 64), (64, 98), (32, 64)], fill=(62, 78, 82), outline=(216, 198, 158))
dr.polygon([(64, 42), (82, 64), (64, 86), (46, 64)], fill=(182, 138, 72), outline=(118, 46, 42))
dr.ellipse((55, 55, 73, 73), fill=(214, 196, 156))
for cx, cy in ((28, 28), (100, 28), (28, 100), (100, 100)):
    dr.rectangle((cx - 5, cy - 5, cx + 5, cy + 5), fill=(210, 186, 138))
_r_arr = np.asarray(_rug, float) + _rng.normal(0, 6.0, (128, 128, 3))
RUG_T = p.texture('mr_rug', Image.fromarray(np.clip(_r_arr, 0, 255).astype(np.uint8)), plain=True)

# 7. Muted plaid/sage curtain fabric
_curt = Image.new('RGB', (64, 64), (168, 156, 122))
dc = ImageDraw.Draw(_curt)
for i in range(0, 64, 16):
    dc.rectangle((i, 0, i + 3, 63), fill=(116, 112, 82))
    dc.rectangle((0, i, 63, i + 2), fill=(138, 104, 72))
_c_arr = np.asarray(_curt, float) + _rng.normal(0, 4.5, (64, 64, 1))
CURT_T = p.texture('mr_curt', Image.fromarray(np.clip(_c_arr, 0, 255).astype(np.uint8)), plain=True)

# 8. Ribbed coir doormat
_mat = Image.new('RGB', (64, 64), (102, 76, 48))
dm = ImageDraw.Draw(_mat)
dm.rectangle((0, 0, 63, 63), outline=(66, 48, 30), width=4)
for y in range(8, 56, 6):
    dm.line((6, y, 57, y), fill=(76, 56, 36), width=2)
MAT_T = p.texture('mr_mat', _mat, plain=True)

# 9. Hickory-striped blue-and-white denim train driver's cap fabric
_cap = Image.new('RGB', (64, 64), (218, 222, 226))
dcap = ImageDraw.Draw(_cap)
for x in range(0, 64, 6):
    dcap.rectangle((x, 0, x + 2, 63), fill=(46, 70, 112))
CAP_T = p.texture('mr_cap', _cap, plain=True)

# 10. Patchwork quilt fabric for Martha's sewing corner
_quilt = Image.new('RGB', (128, 128), (214, 200, 174))
dq = ImageDraw.Draw(_quilt)
_qcols = [(146, 68, 58), (82, 106, 92), (192, 152, 82), (222, 210, 184), (92, 84, 112), (168, 108, 74)]
for r in range(4):
    for c in range(4):
        col = _qcols[(r * 3 + c) % len(_qcols)]
        dq.rectangle((c * 32 + 1, r * 32 + 1, (c + 1) * 32 - 2, (r + 1) * 32 - 2), fill=col, outline=(228, 218, 196))
_q_arr = np.asarray(_quilt, float) + _rng.normal(0, 5.0, (128, 128, 1))
QUILT_T = p.texture('mr_quilt', Image.fromarray(np.clip(_q_arr, 0, 255).astype(np.uint8)), plain=True)

# 11. Model-railway flocked grass & terrain mat
_gr = np.zeros((128, 128, 3), dtype=float)
_gr[:, :, 0] = 86 + _rng.normal(0, 12, (128, 128))
_gr[:, :, 1] = 108 + _rng.normal(0, 14, (128, 128))
_gr[:, :, 2] = 58 + _rng.normal(0, 9, (128, 128))
for _ in range(18):
    px, py, pr = _rng.randint(8, 120), _rng.randint(8, 120), _rng.randint(8, 20)
    yy, xx = np.ogrid[:128, :128]
    m = (xx - px) ** 2 + (yy - py) ** 2 < pr ** 2
    _gr[m, 0] += 26
    _gr[m, 1] += 14
    _gr[m, 2] -= 6
GRASS_T = p.texture('mr_grass', Image.fromarray(np.clip(_gr, 0, 255).astype(np.uint8)), plain=True)

# 12. Layered plaster rock cliff texture for Mount Chiliad hillside
_rk = np.zeros((128, 128, 3), dtype=float)
for y in range(128):
    strata = math.sin(y * 0.22) * 14 + math.sin(y * 0.55) * 6
    _rk[y, :, 0] = 118 + strata
    _rk[y, :, 1] = 102 + strata * 0.88
    _rk[y, :, 2] = 86 + strata * 0.72
_rk += _rng.normal(0, 10, (128, 128, 1))
ROCK_T = p.texture('mr_rock', Image.fromarray(np.clip(_rk, 0, 255).astype(np.uint8)), plain=True)

# 13. Control panel schematic fascia (track loop diagram, turnout switches, power gauges)
_pan = Image.new('RGB', (512, 256), (42, 48, 52))
dp = ImageDraw.Draw(_pan)
dp.rectangle((6, 6, 505, 249), outline=(182, 168, 134), width=3)
dp.text((256, 26), 'SAN ANDREAS CENTRAL  -  CONTROL BOARD', font=font(19, 'arialbd'), fill=(232, 212, 158), anchor='mm')
dp.rounded_rectangle((42, 52, 344, 176), radius=54, outline=(222, 224, 216), width=5)
dp.arc((42, 52, 150, 176), 90, 270, fill=(214, 122, 52), width=6)
dp.line((115, 176, 265, 144), fill=(116, 192, 122), width=4)
dp.line((265, 144, 304, 144), fill=(116, 192, 122), width=4)
dp.text((92, 114), 'TUNNEL', font=font(13, 'arialbd'), fill=(232, 176, 118), anchor='mm')
dp.text((216, 114), 'EAST DEPOT', font=font(13, 'arialbd'), fill=(166, 222, 168), anchor='mm')
dp.text((200, 68), 'MAIN LINE  12V DC', font=font(12, 'arialbd'), fill=(218, 224, 228), anchor='mm')
dp.ellipse((376, 56, 480, 160), fill=(232, 226, 206), outline=(172, 146, 86), width=4)
dp.line((428, 108, 456, 78), fill=(176, 44, 38), width=3)
dp.text((428, 134), 'VOLTS', font=font(14, 'arialbd'), fill=(42, 42, 42), anchor='mm')
for i, lbl in enumerate(('T1', 'T2', 'S1', 'S2', 'LT', 'PW')):
    lx = 62 + i * 68
    dp.text((lx, 206), lbl, font=font(16, 'arialbd'), fill=(224, 220, 206), anchor='mm')
    dp.rectangle((lx - 18, 220, lx + 18, 236), fill=(64, 72, 78), outline=(188, 178, 148), width=1)
PANEL_T = p.texture('mr_panel', _pan)

# 14. Framed vintage San Andreas Central railway poster (256x512 power-of-two!)
_pst = Image.new('RGB', (256, 384), (228, 214, 184))
dpt = ImageDraw.Draw(_pst)
dpt.rectangle((8, 8, 247, 375), outline=(92, 46, 38), width=6)
dpt.rectangle((20, 20, 235, 250), fill=(74, 108, 118))
dpt.ellipse((86, 62, 170, 146), fill=(222, 152, 86))
dpt.polygon([(20, 250), (20, 178), (74, 132), (124, 172), (176, 122), (235, 168), (235, 250)], fill=(64, 52, 48))
dpt.polygon([(20, 250), (20, 204), (96, 186), (168, 210), (235, 194), (235, 250)], fill=(42, 34, 32))
dpt.ellipse((116, 154, 150, 176), fill=(232, 226, 212))
dpt.ellipse((142, 140, 184, 166), fill=(226, 218, 202))
dpt.rectangle((20, 230, 235, 250), fill=(116, 52, 42))
dpt.text((128, 282), 'SAN ANDREAS', font=font(26, 'georgiab'), fill=(64, 38, 32), anchor='mm')
dpt.text((128, 314), 'CENTRAL LINE', font=font(22, 'georgiab'), fill=(122, 54, 40), anchor='mm')
dpt.line((42, 336, 214, 336), fill=(92, 46, 38), width=2)
dpt.text((128, 354), 'LS  -  SF  -  LV  |  EST. 1908', font=font(13, 'arialbd'), fill=(68, 56, 46), anchor='mm')
POSTER_T = p.texture('mr_poster', _pst.resize((256, 512), Image.Resampling.LANCZOS))

# 15. Hand-ruled railway timetable board
_tt = Image.new('RGB', (256, 256), (38, 44, 42))
dtt = ImageDraw.Draw(_tt)
dtt.rectangle((6, 6, 249, 249), outline=(146, 108, 66), width=5)
dtt.text((128, 32), 'TIMETABLE 1992', font=font(20, 'arialbd'), fill=(234, 212, 142), anchor='mm')
dtt.line((20, 50, 236, 50), fill=(214, 198, 152), width=2)
for i, (dest, hr) in enumerate((
    ('UNION LS', '06:40'), ('DILLIMORE', '08:15'), ('PALOMINO', '10:30'),
    ('SAN FIERRO', '13:05'), ('BAYSIDE', '16:20'), ('VENTURAS', '19:45'),
)):
    y = 76 + i * 26
    dtt.text((28, y), dest, font=font(16, 'arialbd'), fill=(230, 228, 216), anchor='lm')
    dtt.text((228, y), hr, font=font(16, 'arialbd'), fill=(228, 198, 118), anchor='rm')
TIME_T = p.texture('mr_time', _tt)

# 16. Exterior weathered brass house number plaque (1957)
_num = Image.new('RGB', (128, 64), (48, 44, 38))
dnm = ImageDraw.Draw(_num)
dnm.rectangle((3, 3, 124, 60), outline=(194, 164, 98), width=3)
dnm.text((64, 32), '1957', font=font(34, 'georgiab'), fill=(226, 206, 146), anchor='mm')
HOUSENO_T = p.texture('mr_houseno', _num)

STEEL = sets.STEEL

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    bands = (
        (F, F + 0.92, WALNUT_T, 1.15, (218, 204, 186)),
        (F + 0.92, H, CORD_T, 1.10, (242, 232, 218)),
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
    for z0, z1, sw, thick in (
        (F + 0.90, F + 0.96, 'dado', 0.025),
        (F, F + 0.12, 'dado', 0.022),
        (H - 0.09, H, 'cornice', 0.028),
    ):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                sw_box(m, low, high, sw)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.10 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.95)
flat(2.49, DOOR_RAW[0], X0, DOOR_RAW[1], F, True, FLOOR_T, 0.95)
# Concrete porch step lip blending with Glen Park plinths
sw_box(m, (2.40, DOOR_RAW[0], -2.18), (2.52, DOOR_RAW[1], F - 0.002), 'concrete', solid=True)
flat(X0, Y0, X1, Y1, H, False, CEIL_T, 1.4, light=1.12)
for by in (2.20, 5.30):
    m.box((X0, by - 0.06, H - 0.12), (X1, by + 0.06, H), WALNUT_T, (186, 166, 144), skip='Z')
m.solid((X0 - 0.20, Y0 - 0.12, F - 0.14), (X1 + 0.20, Y1 + 0.20, F))

west_holes = [(DOOR[0], DOOR[1], F, DOOR[2])] + list(WEST_WINDOWS)
east_holes = list(EAST_WINDOWS)
north_holes = list(NORTH_WINDOWS)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(0, X1, Y0, Y1, -1, east_holes)
wall(1, Y1, X0, X1, -1, north_holes)
wall(1, Y0, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(1, Y0, X0, X1, -1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, out_dir):
    def box(u0, u1, w0, w1, deep=0.032, at=pane_at, sw='charcoal'):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        sw_box(frames.mesh, low, high, sw)

    box(a0, a1, z0, z0 + 0.04)
    box(a0, a1, z1 - 0.04, z1)
    box(a0, a0 + 0.04, z0, z1)
    box(a1 - 0.04, a1, z0, z1)
    mid = (a0 + a1) / 2
    box(mid - 0.018, mid + 0.018, z0, z1, deep=0.024)
    for u in np.linspace(a0 + 0.16, a1 - 0.16, max(3, int((a1 - a0) / 0.24))):
        low, high = [0, 0, z0 + 0.03], [0, 0, z1 - 0.03]
        bar_at = pane_at + 0.038 * out_dir
        low[axis], high[axis] = bar_at - 0.008, bar_at + 0.008
        low[1 - axis], high[1 - axis] = u - 0.008, u + 0.008
        sw_box(frames.mesh, low, high, 'iron')
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, -1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.018, pane_at + 0.018
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Warm walnut interior windowsill
    low, high = [0, 0, z0 - 0.035], [0, 0, z0 + 0.006]
    low[axis], high[axis] = sorted((inner, inner - 0.075 * out_dir))
    low[1 - axis], high[1 - axis] = a0 - 0.05, a1 + 0.05
    frames.mesh.box(low, high, WALNUT_T, (214, 192, 162))
    # Flanking vintage curtains (strictly outside clear glass opening!)
    in_face = inner - 0.055 * out_dir
    for su0, su1 in ((a0 - 0.22, a0 - 0.01), (a1 + 0.01, a1 + 0.22)):
        cl, ch = [0, 0, z0 - 0.14], [0, 0, z1 + 0.08]
        cl[axis], ch[axis] = sorted((in_face - 0.025, in_face + 0.025))
        cl[1 - axis], ch[1 - axis] = su0, su1
        frames.mesh.box(cl, ch, CURT_T, (238, 228, 210))
    rl, rh = [0, 0, z1 + 0.09], [0, 0, z1 + 0.115]
    rl[axis], rh[axis] = sorted((in_face - 0.018, in_face + 0.018))
    rl[1 - axis], rh[1 - axis] = a0 - 0.26, a1 + 0.26
    sw_box(frames.mesh, rl, rh, 'brass')


for a0, a1, z0, z1 in WEST_WINDOWS:
    build_window(0, a0, a1, z0, z1, WEST_GLASS, X0, -1)
for a0, a1, z0, z1 in EAST_WINDOWS:
    build_window(0, a0, a1, z0, z1, EAST_GLASS, X1, 1)
for a0, a1, z0, z1 in NORTH_WINDOWS:
    build_window(1, a0, a1, z0, z1, NORTH_GLASS, Y1, 1)

# Painted jamb panels matching glenphouse04_lax exterior stucco around the 0.89 x 2.07 door opening
sw_box(frames.mesh, (2.49, DOOR_RAW[0] - 0.01, -2.41), (X0 - 0.015, DOOR[0], DOOR_RAW[3] + 0.01), 'stucco_ext', solid=True)
sw_box(frames.mesh, (2.49, DOOR[1], -2.41), (X0 - 0.015, DOOR_RAW[1] + 0.01, DOOR_RAW[3] + 0.01), 'stucco_ext', solid=True)
sw_box(frames.mesh, (2.49, DOOR[0], DOOR[2]), (X0 - 0.015, DOOR[1], DOOR_RAW[3] + 0.01), 'stucco_ext', solid=True)
frames.mesh.box((2.51, DOOR[0] - 0.06, F), (X0 + 0.015, DOOR[0] + 0.005, DOOR[2] + 0.05), WALNUT_T, (176, 152, 126))
frames.mesh.box((2.51, DOOR[1] - 0.005, F), (X0 + 0.015, DOOR[1] + 0.06, DOOR[2] + 0.05), WALNUT_T, (176, 152, 126))
frames.mesh.box((2.51, DOOR[0] - 0.06, DOOR[2] - 0.005), (X0 + 0.015, DOOR[1] + 0.06, DOOR[2] + 0.06), WALNUT_T, (176, 152, 126))
frames.mesh.make()
glass.mesh.make(glass=True)

front_door = p.door('worn', (2.60, DOOR_C - 0.475, F), 90)

# Subtle weathered brass house-number plaque ("1957") beside the courtyard porch door
_sv = np.array([
    [-0.025, -0.15, 1.56], [-0.025, 0.15, 1.56], [-0.025, 0.15, 1.71], [-0.025, -0.15, 1.71],
    [0.004, -0.15, 1.56], [0.004, 0.15, 1.56], [0.004, 0.15, 1.71], [0.004, -0.15, 1.71],
], float)
_st = np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5], [3, 7, 6], [3, 6, 2], [0, 1, 5], [0, 5, 4]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[1, 1], [0, 1], [0, 0], [1, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('mr_houseno', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAL_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (2.49, 1.82, F))

# ---------------------------------------------------------------------------------------------------- cut glenphouse04_lax (unique model + Swap=)
parts = []
vis_holes = [
    ((2.46, DOOR_RAW[0], -2.42), (X0 + 0.02, DOOR_RAW[1], DOOR_RAW[3])),
]
vis_holes += [((2.86, a0, z0), (X0 + 0.02, a1, z1)) for a0, a1, z0, z1 in WEST_WINDOWS]
vis_holes += [((X1 - 0.02, a0, z0), (8.42, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]
vis_holes += [((a0, Y1 - 0.02, z0), (a1, 8.73, z1)) for a0, a1, z0, z1 in NORTH_WINDOWS]

col_holes = [
    ((2.44, DOOR_RAW[0], -2.45), (X0 + 0.02, DOOR_RAW[1], DOOR_RAW[3] + 0.01)),
]
col_holes += [((2.84, a0, z0), (X0 + 0.02, a1, z1)) for a0, a1, z0, z1 in WEST_WINDOWS]
col_holes += [((X1 - 0.02, a0, z0), (8.45, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]
col_holes += [((a0, Y1 - 0.02, z0), (a1, 8.76, z1)) for a0, a1, z0, z1 in NORTH_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, -2.42), (X1 + 0.02, Y1 + 0.02, H + 0.04))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
def fixed_frame(low, high, axis, texture='comptwall15', uv=0.25):
    """Reveal frame with UV handedness aligned to glenphouse04_lax's exterior stucco faces."""
    fp = cut.frame(low, high, axis, texture, uv=uv)
    new_uv = fp.uv.copy()
    for t0, t1, t2 in fp.t:
        a, b = new_uv[t1] - new_uv[t0], new_uv[t2] - new_uv[t0]
        if a[0] * b[1] - a[1] * b[0] > 0:
            new_uv[[t0, t1, t2], 0] *= -1
    fp.uv = new_uv
    return fp


parts.append(fixed_frame((2.492, DOOR_RAW[0], -2.414), (X0, DOOR_RAW[1], DOOR_RAW[3]), 0))
for a0, a1, z0, z1 in WEST_WINDOWS:
    parts.append(fixed_frame((2.891, a0, z0), (X0, a1, z1), 0))
for a0, a1, z0, z1 in EAST_WINDOWS:
    parts.append(fixed_frame((X1, a0, z0), (8.391, a1, z1), 0))
for a0, a1, z0, z1 in NORTH_WINDOWS:
    parts.append(fixed_frame((a0, Y1, z0), (a1, 8.703, z1), 1))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))

# glenphouse04_lax is placed 4 times in lae_stream0.ipl: give ours its own model number and Swap= only this instance!
old_b = B
new_b = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(new_b, 'ar_modelrail_b')
p.context[p.context.index(old_b)] = new_b
p.building = new_b
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (old_b.number, new_b.number, *old_b.position))
B = new_b

# ---------------------------------------------------------------------------------------------------- helper functions
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def mini_train_car(m, cx, cy, z, length, width, height, body_sw, roof_sw, kind='box', yaw=0.0):
    """Detailed miniature HO/O-scale engine, tender, boxcar, tanker, coach, or caboose using rich palette swatches."""
    ca, sa = math.cos(yaw), math.sin(yaw)

    def box_r(u0, u1, v0, v1, z0, z1, sw):
        pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        b = [(cx + u * ca - v * sa, cy + u * sa + v * ca, z + z0) for u, v in pts]
        t = [(cx + u * ca - v * sa, cy + u * sa + v * ca, z + z1) for u, v in pts]
        uv = [sw_uv(sw)] * 4
        m.face(t, (0, 0, 1), PAL_T, (255, 255, 255), uv=uv)
        m.face(b[::-1], (0, 0, -1), PAL_T, (255, 255, 255), uv=uv)
        for i in range(4):
            j = (i + 1) % 4
            du, dv = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
            nu, nv = dv, -du
            ln = math.hypot(nu, nv) or 1.0
            nx, ny = (nu * ca - nv * sa) / ln, (nu * sa + nv * ca) / ln
            m.face([b[i], b[j], t[j], t[i]], (nx, ny, 0), PAL_T, (255, 255, 255), uv=uv)

    hl, hw = length / 2, width / 2
    box_r(-hl * 0.88, hl * 0.88, -hw * 0.82, hw * 0.82, 0.0, height * 0.20, 'charcoal')
    if kind == 'steam':
        box_r(-hl, -hl * 0.35, -hw, hw, height * 0.20, height * 1.05, body_sw)
        box_r(-hl * 1.04, -hl * 0.30, -hw * 1.05, hw * 1.05, height * 1.05, height * 1.15, roof_sw)
        box_r(-hl * 0.35, hl * 0.88, -hw * 0.72, hw * 0.72, height * 0.28, height * 0.88, body_sw)
        box_r(hl * 0.88, hl * 1.06, -hw * 0.76, hw * 0.76, height * 0.06, height * 0.36, 'caboose')
        sm_x, sm_y = cx + hl * 0.62 * ca, cy + hl * 0.62 * sa
        sw_rod(m, (sm_x, sm_y, z + height * 0.85), (sm_x, sm_y, z + height * 1.24), width * 0.22, 'charcoal', sides=6)
        dm_x, dm_y = cx + hl * 0.14 * ca, cy + hl * 0.14 * sa
        sw_rod(m, (dm_x, dm_y, z + height * 0.85), (dm_x, dm_y, z + height * 1.10), width * 0.24, 'brass', sides=6)
    elif kind == 'diesel':
        box_r(-hl, hl, -hw, hw, height * 0.20, height * 0.74, body_sw)
        box_r(-hl * 0.15, hl * 0.45, -hw * 1.02, hw * 1.02, height * 0.74, height * 1.08, roof_sw)
        box_r(-hl * 0.96, hl * 0.96, -hw * 0.86, hw * 0.86, height * 0.74, height * 0.84, roof_sw)
    elif kind == 'tanker':
        p0 = (cx - hl * 0.9 * ca, cy - hl * 0.9 * sa, z + height * 0.56)
        p1 = (cx + hl * 0.9 * ca, cy + hl * 0.9 * sa, z + height * 0.56)
        sw_rod(m, p0, p1, hw * 0.92, body_sw, sides=7)
        sw_rod(m, (cx, cy, z + height * 0.82), (cx, cy, z + height * 1.06), hw * 0.36, roof_sw, sides=5)
    elif kind == 'caboose':
        box_r(-hl, hl, -hw, hw, height * 0.20, height * 0.86, body_sw)
        box_r(-hl * 1.06, hl * 1.06, -hw * 1.05, hw * 1.05, height * 0.86, height * 0.96, roof_sw)
        box_r(-hl * 0.28, hl * 0.28, -hw * 0.86, hw * 0.86, height * 0.96, height * 1.24, body_sw)
        box_r(-hl * 0.32, hl * 0.32, -hw * 0.94, hw * 0.94, height * 1.24, height * 1.32, roof_sw)
    else:
        box_r(-hl, hl, -hw, hw, height * 0.20, height * 0.88, body_sw)
        box_r(-hl * 1.02, hl * 1.02, -hw * 1.03, hw * 1.03, height * 0.88, height * 1.00, roof_sw)
        if kind == 'coach':
            box_r(-hl * 0.84, hl * 0.84, -hw * 1.02, hw * 1.02, height * 0.50, height * 0.72, 'cream')


def pine(m, x, y, z, h, r):
    """Compact low-poly miniature pine tree in deep forest greens."""
    m.rod((x, y, z), (x, y, z + h * 0.28), r * 0.16, WALNUT_T, (112, 82, 54), sides=4)
    for z0, z1, rad, sw in (
        (0.20, 0.56, r, 'pine1'),
        (0.42, 0.78, r * 0.76, 'pine2'),
        (0.64, 1.00, r * 0.50, 'pine3'),
    ):
        sw_rod(m, (x, y, z + h * z0), (x, y, z + h * z1), rad, sw, sides=5, end_radius=0.008)


# ---------------------------------------------------------------------------------------------------- THE SAN ANDREAS MODEL RAILWAY TABLE
TX0, TX1 = 4.52, 6.78          # 2.26 m wide (west aisle 1.47 m, east aisle 1.45 m!)
TY0, TY1 = -0.95, 1.95         # 2.90 m long (south aisle to workbench 1.13 m!)
TXC, TYC = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TW, TD = TX1 - TX0, TY1 - TY0
TZ = 0.84

rail = sets.Set(p, 'model railway', (TXC, TYC, F), 270, 100)
rm = rail.mesh

hlx, hly = TW / 2, TD / 2
rm.box((-hlx, -hly, TZ - 0.13), (hlx, hly, TZ), WALNUT_T, (148, 114, 82))
for lx in (-hlx + 0.08, hlx - 0.16):
    for ly in (-hly + 0.08, hly - 0.16):
        rm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, TZ - 0.13), WALNUT_T, (124, 92, 64))
rm.box((-hlx + 0.12, -hly + 0.12, 0.24), (hlx - 0.12, hly - 0.12, 0.27), WALNUT_T, (162, 134, 102))
for bx, by, bw, bd, bh, bz, sw in (
    (-0.78, 0.72, 0.48, 0.34, 0.22, 0.27, 'box_tan'),
    (-0.74, 0.74, 0.42, 0.30, 0.18, 0.49, 'box_red'),
    (-0.18, 0.84, 0.52, 0.28, 0.16, 0.27, 'cream'),
    (0.32, -0.82, 0.46, 0.36, 0.24, 0.27, 'box_tan'),
    (0.36, -0.34, 0.38, 0.32, 0.20, 0.27, 'box_slat'),
):
    sw_box(rm, (bx - bw / 2, by - bd / 2, bz), (bx + bw / 2, by + bd / 2, bz + bh), sw)

# Sculpted tabletop terrain surface
rm.box((-hlx + 0.02, -hly + 0.02, TZ), (hlx - 0.02, hly - 0.02, TZ + 0.02), GRASS_T, (240, 240, 224), tile=0.75)
TT = TZ + 0.02

# Creek / ravine winding diagonally through the east-center edge
rm.face([(-0.40, 0.36, TT + 0.005), (1.06, 0.18, TT + 0.005), (1.06, 0.42, TT + 0.005), (-0.40, 0.54, TT + 0.005)],
        (0, 0, 1), PAL_T, (255, 255, 255), uv=[sw_uv('water')] * 4)
rm.face([(-0.42, 0.31, TT + 0.002), (1.08, 0.13, TT + 0.002), (1.08, 0.47, TT + 0.002), (-0.42, 0.59, TT + 0.002)],
        (0, 0, 1), PAL_T, (255, 255, 255), uv=[sw_uv('bank')] * 4)

# Oval main line path
R_CURVE = 0.72
STRAIGHT_HALF = 0.48


def oval_point(t):
    s_len = 2 * STRAIGHT_HALF
    c_len = math.pi * R_CURVE
    perim = 2 * s_len + 2 * c_len
    d = (t % 1.0) * perim
    if d < s_len:
        u = -STRAIGHT_HALF + d
        return R_CURVE, u, math.pi / 2
    d -= s_len
    if d < c_len:
        a = d / R_CURVE
        return R_CURVE * math.cos(a), STRAIGHT_HALF + R_CURVE * math.sin(a), a + math.pi / 2
    d -= c_len
    if d < s_len:
        u = STRAIGHT_HALF - d
        return -R_CURVE, u, -math.pi / 2
    d -= s_len
    a = math.pi + d / R_CURVE
    return R_CURVE * math.cos(a), -STRAIGHT_HALF + R_CURVE * math.sin(a), a + math.pi / 2


N_SEG = 52
for i in range(N_SEG):
    x0, y0, _ = oval_point(i / N_SEG)
    x1, y1, _ = oval_point((i + 1) / N_SEG)
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    rm.face([
        (x0 - nx * 0.075, y0 - ny * 0.075, TT + 0.008),
        (x0 + nx * 0.075, y0 + ny * 0.075, TT + 0.008),
        (x1 + nx * 0.075, y1 + ny * 0.075, TT + 0.008),
        (x1 - nx * 0.075, y1 - ny * 0.075, TT + 0.008),
    ], (0, 0, 1), PAL_T, (255, 255, 255), uv=[sw_uv('ballast')] * 4)
    for roff in (-0.032, 0.032):
        sw_rod(rm, (x0 + nx * roff, y0 + ny * roff, TT + 0.022), (x1 + nx * roff, y1 + ny * roff, TT + 0.022),
               0.006, 'steel', sides=4, caps=False)
    rm.rod((x0 - nx * 0.052, y0 - ny * 0.052, TT + 0.013), (x0 + nx * 0.052, y0 + ny * 0.052, TT + 0.013),
           0.009, WALNUT_T, (94, 68, 46), sides=4, caps=False)

# Inner passing siding past East Depot
sw_box(rm, (0.28, -0.58, TT + 0.004), (0.43, 0.86, TT + 0.012), 'ballast')
for rx in (0.323, 0.387):
    sw_rod(rm, (rx, -0.58, TT + 0.022), (rx, 0.86, TT + 0.022), 0.006, 'steel', sides=4, caps=False)
for sy in np.linspace(-0.54, 0.82, 14):
    rm.rod((0.30, sy, TT + 0.013), (0.41, sy, TT + 0.013), 0.008, WALNUT_T, (94, 68, 46), sides=4, caps=False)
sw_box(rm, (0.29, 0.85, TT + 0.01), (0.42, 0.89, TT + 0.075), 'buffer')

# Miniature steel truss bridge crossing the creek
for bx in (0.61, 0.83):
    sw_box(rm, (bx - 0.012, 0.14, TT + 0.008), (bx + 0.012, 0.46, TT + 0.032), 'truss')
    sw_box(rm, (bx - 0.010, 0.14, TT + 0.135), (bx + 0.010, 0.46, TT + 0.155), 'truss')
    for py in (0.15, 0.30, 0.45):
        sw_box(rm, (bx - 0.010, py - 0.010, TT + 0.01), (bx + 0.010, py + 0.010, TT + 0.155), 'truss')
    sw_rod(rm, (bx, 0.15, TT + 0.03), (bx, 0.30, TT + 0.14), 0.007, 'truss', sides=4, caps=False)
    sw_rod(rm, (bx, 0.30, TT + 0.14), (bx, 0.45, TT + 0.03), 0.007, 'truss', sides=4, caps=False)
for py in (0.16, 0.30, 0.44):
    sw_box(rm, (0.61, py - 0.008, TT + 0.14), (0.83, py + 0.008, TT + 0.155), 'truss')

# Mount Chiliad rocky hillside & real dark tunnel portals
rm.box((-1.08, -1.40, TT), (-0.86, -0.58, TT + 0.24), ROCK_T, (226, 214, 198), tile=0.7)
rm.box((-0.58, -1.40, TT), (0.58, -0.56, TT + 0.30), ROCK_T, (230, 218, 200), tile=0.7)
rm.box((0.86, -1.40, TT), (1.08, -0.58, TT + 0.24), ROCK_T, (226, 214, 198), tile=0.7)
rm.box((-1.08, -1.40, TT + 0.19), (1.08, -0.58, TT + 0.30), ROCK_T, (232, 220, 202), tile=0.7)
rm.box((-0.94, -1.36, TT + 0.30), (0.92, -0.70, TT + 0.40), ROCK_T, (214, 206, 190), tile=0.7)
rm.box((-0.68, -1.32, TT + 0.40), (0.64, -0.82, TT + 0.47), GRASS_T, (198, 202, 168), tile=0.6)
rm.box((-0.36, -1.28, TT + 0.47), (0.30, -0.94, TT + 0.52), GRASS_T, (190, 196, 164), tile=0.6)
for px in (-0.72, 0.72):
    sw_box(rm, (px - 0.15, -0.60, TT), (px - 0.11, -0.55, TT + 0.20), 'portal')
    sw_box(rm, (px + 0.11, -0.60, TT), (px + 0.15, -0.55, TT + 0.20), 'portal')
    sw_box(rm, (px - 0.16, -0.60, TT + 0.18), (px + 0.16, -0.54, TT + 0.23), 'portal')
    sw_box(rm, (px - 0.11, -0.62, TT + 0.01), (px + 0.11, -0.59, TT + 0.18), 'dark_hole')

# NW grassy bluff behind siding curve
rm.box((-0.52, 0.62, TT), (-0.06, 1.04, TT + 0.14), GRASS_T, (214, 218, 186), tile=0.6)
rm.box((-0.44, 0.72, TT + 0.14), (-0.14, 0.98, TT + 0.22), ROCK_T, (224, 212, 196), tile=0.6)

# Little San Andreas town inside the loop
sw_box(rm, (-0.48, -0.34, TT + 0.004), (0.04, -0.18, TT + 0.008), 'asphalt')
sw_box(rm, (-0.26, -0.34, TT + 0.004), (-0.10, 0.44, TT + 0.008), 'asphalt')
# Red-brick East Depot + platform
sw_box(rm, (0.06, -0.36, TT), (0.28, 0.22, TT + 0.036), 'portal')
sw_box(rm, (0.08, -0.28, TT + 0.036), (0.22, 0.14, TT + 0.17), 'brick_dep')
sw_box(rm, (0.05, -0.31, TT + 0.17), (0.27, 0.17, TT + 0.20), 'roof_shg')
sw_box(rm, (0.06, -0.29, TT + 0.20), (0.24, 0.15, TT + 0.24), 'roof_shg')
# Wooden water tower
for tx in (0.09, 0.17):
    for ty in (0.56, 0.64):
        rm.rod((tx, ty, TT), (tx, ty, TT + 0.16), 0.009, WALNUT_T, (118, 86, 56), sides=4)
rm.rod((0.13, 0.60, TT + 0.16), (0.13, 0.60, TT + 0.27), 0.068, WALNUT_T, (176, 146, 108), sides=8)
sw_rod(rm, (0.13, 0.60, TT + 0.27), (0.13, 0.60, TT + 0.31), 0.075, 'roof_slat', sides=8, end_radius=0.008)
# Town buildings
for bx, by, bw, bd, bh, wall_sw, roof_sw in (
    (-0.44, -0.02, 0.22, 0.18, 0.12, 'stucco_crm', 'brick_dep'),
    (-0.42, 0.24, 0.20, 0.16, 0.11, 'stucco_sag', 'roof_slat'),
    (-0.02, 0.72, 0.22, 0.18, 0.13, 'stucco_adb', 'roof_shg'),
    (-0.32, 0.68, 0.14, 0.16, 0.18, 'chapel', 'roof_shg'),
    (-0.14, -0.06, 0.18, 0.14, 0.10, 'stucco_crm', 'roof_shg'),
    (-0.88, 1.02, 0.22, 0.18, 0.14, 'barn_red', 'roof_slat'),
):
    sw_box(rm, (bx - bw / 2, by - bd / 2, TT), (bx + bw / 2, by + bd / 2, TT + bh), wall_sw)
    sw_box(rm, (bx - bw / 2 - 0.015, by - bd / 2 - 0.015, TT + bh), (bx + bw / 2 + 0.015, by + bd / 2 + 0.015, TT + bh + 0.032), roof_sw)
    sw_box(rm, (bx - bw * 0.35, by - bd * 0.35, TT + bh + 0.032), (bx + bw * 0.35, by + bd * 0.35, TT + bh + 0.062), roof_sw)
sw_rod(rm, (-0.32, 0.68, TT + 0.24), (-0.32, 0.68, TT + 0.36), 0.038, 'chapel', sides=4, end_radius=0.005)
# Miniature parked cars
for cx, cy, sw in ((-0.18, -0.26, 'car_red'), (-0.18, 0.12, 'car_blu'), (-0.36, -0.26, 'car_yel')):
    sw_box(rm, (cx - 0.025, cy - 0.045, TT + 0.008), (cx + 0.025, cy + 0.045, TT + 0.034), sw)
    sw_box(rm, (cx - 0.020, cy - 0.022, TT + 0.034), (cx + 0.020, cy + 0.018, TT + 0.052), sw)

# Pine woods across Mount Chiliad ridge & NW bluff
for px, py, pz, ph, pr in (
    (-0.78, -1.04, 0.30, 0.24, 0.075), (-0.58, -1.16, 0.40, 0.28, 0.085), (-0.34, -0.96, 0.47, 0.26, 0.080),
    (-0.10, -1.14, 0.52, 0.30, 0.088), (0.18, -1.08, 0.52, 0.26, 0.078), (0.42, -0.98, 0.47, 0.24, 0.074),
    (0.68, -1.10, 0.40, 0.25, 0.076), (0.86, -0.84, 0.30, 0.20, 0.068), (-0.96, -0.78, 0.24, 0.18, 0.062),
    (-0.44, 0.84, 0.22, 0.20, 0.066), (-0.22, 0.90, 0.22, 0.22, 0.072), (-0.16, 0.72, 0.14, 0.18, 0.062),
    (-0.96, 0.48, 0.02, 0.19, 0.064), (-0.98, 0.12, 0.02, 0.17, 0.060), (0.94, 0.84, 0.02, 0.20, 0.068),
    (0.96, -0.18, 0.02, 0.18, 0.062),
):
    pine(rm, px, py, TT + pz, ph, pr)

# Telegraph poles
for py in (-0.42, 0.06, 0.52):
    rm.rod((-0.56, py, TT), (-0.56, py, TT + 0.20), 0.006, WALNUT_T, (112, 84, 58), sides=4)
    rm.box((-0.59, py - 0.004, TT + 0.18), (-0.53, py + 0.004, TT + 0.19), WALNUT_T, (112, 84, 58))

# Main outer line steam train emerging north from Mount Chiliad tunnel
for t_pos, length, body_sw, roof_sw, kind in (
    (0.84, 0.26, 'loco_blk', 'loco_roof', 'steam'),
    (0.79, 0.16, 'charcoal', 'loco_roof', 'box'),
    (0.74, 0.22, 'oxide', 'roof_slat', 'box'),
    (0.69, 0.21, 'tank_crm', 'steel', 'tanker'),
    (0.64, 0.17, 'caboose', 'cab_roof', 'caboose'),
):
    ox, oy, oyaw = oval_point(t_pos)
    mini_train_car(rm, ox, oy, TT + 0.024, length, 0.066, 0.092, body_sw, roof_sw, kind=kind, yaw=oyaw)

# Diesel switcher & cars on East Depot siding
mini_train_car(rm, 0.355, 0.56, TT + 0.024, 0.23, 0.064, 0.088, 'diesel_blu', 'cream', kind='diesel', yaw=math.pi / 2)
mini_train_car(rm, 0.355, 0.28, TT + 0.024, 0.20, 0.062, 0.082, 'coach_yel', 'roof_slat', kind='box', yaw=math.pi / 2)
mini_train_car(rm, 0.355, -0.02, TT + 0.024, 0.22, 0.064, 0.086, 'caboose', 'cream', kind='coach', yaw=math.pi / 2)

# --- OPERATOR CONTROL CONSOLE (real sloped wedge so the entire schematic panel is crisp & readable!) ---
CX0, CX1 = -hlx - 0.30, -hlx
CY0, CY1 = -0.35, 0.95
# Wedge cross-section: bottom front at CX0 (z=TZ-0.01), sloping up-back to CX0+0.13 (z=TZ+0.15)
_cons_uv = [sw_uv('console')] * 4
_wb0, _wb1 = (CX0, CY0, TZ - 0.12), (CX1, CY0, TZ - 0.12)
_wf0, _wf1 = (CX0, CY0, TZ - 0.01), (CX0 + 0.13, CY0, TZ + 0.15)
_wt1 = (CX1, CY0, TZ + 0.15)
sw_box(rm, (CX0, CY0, TZ - 0.12), (CX1, CY1, TZ - 0.01), 'console')
sw_box(rm, (CX0 + 0.13, CY0, TZ - 0.01), (CX1, CY1, TZ + 0.15), 'console')
# Triangular end cheeks for the sloped console wedge
for ey, en in ((CY0, (0, -1, 0)), (CY1, (0, 1, 0))):
    tri_pts = [(CX0, ey, TZ - 0.01), (CX0 + 0.13, ey, TZ - 0.01), (CX0 + 0.13, ey, TZ + 0.15)]
    rm.face(tri_pts, en, PAL_T, (255, 255, 255), uv=[sw_uv('console')] * 3)
# Backing sloped plane (slightly dark) + proud schematic track-diagram panel!
rm.face([(CX0, CY1, TZ - 0.01), (CX0, CY0, TZ - 0.01), (CX0 + 0.13, CY0, TZ + 0.15), (CX0 + 0.13, CY1, TZ + 0.15)],
        (-0.77, 0, 0.63), PAL_T, (255, 255, 255), uv=_cons_uv)
rm.face([(CX0 - 0.008, CY1 - 0.04, TZ - 0.002), (CX0 - 0.008, CY0 + 0.04, TZ - 0.002),
         (CX0 + 0.122, CY0 + 0.04, TZ + 0.146), (CX0 + 0.122, CY1 - 0.04, TZ + 0.146)],
        (-0.77, 0, 0.63), PANEL_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# 3 rotary throttle dials along bottom apron, 6 toggle switches, and 6 indicator LEDs above the switches (clear of labels!)
for ky in (-0.18, 0.18, 0.56):
    sw_rod(rm, (CX0 - 0.004, ky, TZ - 0.055), (CX0 - 0.052, ky, TZ - 0.055), 0.032, 'charcoal', sides=8)
    sw_rod(rm, (CX0 - 0.052, ky, TZ - 0.055), (CX0 - 0.064, ky, TZ - 0.055), 0.015, 'brass', sides=6)
for idx, sy in enumerate(np.linspace(CY0 + 0.15, CY1 - 0.15, 6)):
    sw_rod(rm, (CX0 + 0.004, sy, TZ + 0.012), (CX0 - 0.032, sy, TZ + 0.032), 0.0055, 'steel', sides=4)
    col = ((64, 224, 82), (236, 68, 52), (242, 204, 68))[idx % 3]
    rm.box((CX0 + 0.145, sy - 0.012, TZ + 0.148), (CX0 + 0.172, sy + 0.012, TZ + 0.168), PAINT, col, light=1.45)

# Complete collision matching table, console, Mount Chiliad mountain, NW bluff, barn, and town
rm.solid((-hlx, -hly, 0.0), (hlx, hly, TZ + 0.02))
rm.solid((-1.08, -1.40, TT), (1.08, -0.58, TT + 0.30))
rm.solid((-0.94, -1.36, TT + 0.30), (0.92, -0.70, TT + 0.47))
rm.solid((-0.36, -1.28, TT + 0.47), (0.30, -0.94, TT + 0.52))
rm.solid((-0.52, -0.34, TT), (0.42, 0.86, TT + 0.24))
rm.solid((-1.02, 0.60, TT), (-0.06, 1.14, TT + 0.24))
rm.solid((CX0, CY0, TZ - 0.12), (CX1, CY1, TZ + 0.15))
rail.occupies((CX0, -hly, 0.0), (hlx, hly, TZ + 0.56))
rm.make()

# Brass-stem OPAL GLOBE LAMP hanging over the center of the San Andreas tracks!
globe = sets.Set(p, 'globe lamp', (TXC, TYC, F), 270, 105)
gm = globe.mesh
ceil_h = H - F
drop = 0.72
sw_rod(gm, (0, 0, ceil_h - 0.035), (0, 0, ceil_h), 0.085, 'brass', sides=8, end_radius=0.10)
sw_rod(gm, (0, 0, ceil_h - drop), (0, 0, ceil_h - 0.035), 0.014, 'brass', sides=6)
sw_rod(gm, (0, 0, ceil_h - drop - 0.04), (0, 0, ceil_h - drop + 0.01), 0.062, 'brass', sides=8)
sets._sphere(gm, (0, 0, ceil_h - drop - 0.16), 0.155, PAINT, (252, 240, 208), rings=5, segs=10, light=1.35)
gm.make()

sets.ceiling_lamps(p, (5.65, 6.80, F), 270, H - F, rows=1, columns=2, spacing=(2.6, 2.0), style='dome', colour=(255, 238, 198), seed=106)
sets.ceiling_lamps(p, (5.65, -1.85, F), 270, H - F, rows=1, columns=1, spacing=(2.0, 2.0), style='dish', colour=(248, 234, 196), seed=107)

# ---------------------------------------------------------------------------------------------------- SHELVES OF MODEL ENGINES (East wall)
es = sets.Set(p, 'engine shelves', (X1, 3.40, F), 180, 110)
em = es.mesh
SW, SD, SH = 2.60, 0.28, 2.08
em.box((-SW / 2, -0.02, 0.0), (SW / 2, 0.0, SH), WALNUT_T, (112, 82, 58))
for sx in (-SW / 2, -SW / 6, SW / 6, SW / 2 - 0.03):
    em.box((sx, -SD, 0.0), (sx + 0.03, 0.0, SH), WALNUT_T, (132, 98, 68))
for sz in (0.04, 0.42, 0.78, 1.14, 1.50, 1.84, SH - 0.03):
    em.box((-SW / 2, -SD, sz), (SW / 2, 0.0, sz + 0.03), WALNUT_T, (152, 116, 82))
    if 0.4 < sz < 1.9:
        sw_rod(em, (-SW / 2 + 0.05, -SD * 0.52, sz + 0.034), (SW / 2 - 0.05, -SD * 0.52, sz + 0.034), 0.005, 'steel', sides=4, caps=False)
for sz, sx, ln, bc, rc, kd in (
    (1.53, -0.84, 0.44, 'loco_blk', 'loco_roof', 'steam'),
    (1.53, -0.32, 0.34, 'oxide', 'cab_roof', 'box'),
    (1.53, 0.24, 0.46, 'diesel_blu', 'cream', 'diesel'),
    (1.53, 0.82, 0.42, 'caboose', 'cab_roof', 'caboose'),
    (1.17, -0.86, 0.42, 'diesel_grn', 'cream', 'diesel'),
    (1.17, -0.30, 0.44, 'coach_yel', 'roof_slat', 'coach'),
    (1.17, 0.26, 0.44, 'caboose', 'cream', 'coach'),
    (1.17, 0.84, 0.40, 'tank_crm', 'steel', 'tanker'),
    (0.81, -0.82, 0.46, 'oxide', 'loco_blk', 'steam'),
    (0.81, -0.26, 0.38, 'box_blu', 'roof_slat', 'box'),
    (0.81, 0.28, 0.44, 'coach_yel', 'roof_shg', 'diesel'),
    (0.81, 0.84, 0.42, 'box_brn', 'roof_slat', 'box'),
):
    mini_train_car(em, sx, -SD * 0.52, sz, ln, 0.088, 0.125, bc, rc, kind=kd, yaw=0.0)
for bx, bz, bw, bh, sw in (
    (-0.92, 0.07, 0.48, 0.16, 'box_tan'), (-0.36, 0.07, 0.44, 0.20, 'box_red'),
    (0.32, 0.07, 0.52, 0.18, 'cream'), (0.92, 0.07, 0.46, 0.16, 'box_slat'),
    (-0.84, 0.45, 0.42, 0.14, 'box_tan'), (0.02, 0.45, 0.48, 0.16, 'box_red'),
    (0.84, 0.45, 0.44, 0.15, 'box_olv'),
):
    sw_box(em, (bx - bw / 2, -SD + 0.03, bz), (bx + bw / 2, -0.02, bz + bh), sw)
em.solid((-SW / 2, -SD, 0.0), (SW / 2, 0.0, SH))
es.occupies((-SW / 2, -SD, 0.0), (SW / 2, 0.0, SH))
em.make()

# ---------------------------------------------------------------------------------------------------- SOUTH HOBBY WORKBENCH
wb = sets.Set(p, 'workbench', (5.65, Y0, F), 90, 120)
wm = wb.mesh
wm.box((-1.32, -0.52, 0.78), (1.32, -0.01, 0.84), WALNUT_T, (182, 148, 108))
for lx in (-1.26, 1.20):
    for ly in (-0.48, -0.07):
        sw_box(wm, (lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.78), 'iron')
wm.box((-1.24, -0.46, 0.18), (1.24, -0.05, 0.21), WALNUT_T, (152, 122, 92))
sw_box(wm, (-0.56, -0.44, 0.84), (0.34, -0.10, 0.848), 'mat_grn')
mini_train_car(wm, -0.14, -0.26, 0.848, 0.36, 0.082, 0.112, 'loco_blk', 'oxide', kind='steam', yaw=0.12)
for px, sw in ((-0.48, 'paint_red'), (-0.42, 'paint_blu'), (-0.36, 'paint_yel'), (-0.30, 'mat_grn')):
    sw_rod(wm, (px, -0.16, 0.848), (px, -0.16, 0.915), 0.020, sw, sides=7)
sw_box(wm, (0.56, -0.42, 0.84), (1.02, -0.18, 1.00), 'toolbox')
sw_rod(wm, (0.72, -0.30, 1.015), (0.86, -0.30, 1.015), 0.012, 'steel', sides=5)
sw_rod(wm, (-0.96, -0.24, 0.84), (-0.96, -0.24, 0.87), 0.08, 'charcoal', sides=7)
sw_rod(wm, (-0.96, -0.24, 0.87), (-0.88, -0.28, 1.24), 0.012, 'brass', sides=5)
sw_rod(wm, (-0.88, -0.28, 1.19), (-0.80, -0.30, 1.26), 0.095, 'diesel_grn', sides=8, end_radius=0.04)
for rx in (-0.86, -0.40):
    sw_box(wm, (rx - 0.18, -0.38, 0.21), (rx + 0.18, -0.14, 0.36), 'box_tan')
wm.box((-1.15, -0.24, 1.54), (1.15, -0.01, 1.58), WALNUT_T, (156, 120, 86))
for bx in (-0.90, 0.0, 0.90):
    sw_box(wm, (bx - 0.02, -0.20, 1.40), (bx + 0.02, -0.01, 1.54), 'iron')
mini_train_car(wm, -0.64, -0.13, 1.58, 0.42, 0.084, 0.118, 'diesel_blu', 'cream', kind='diesel', yaw=0.0)
mini_train_car(wm, -0.12, -0.13, 1.58, 0.38, 0.082, 0.114, 'oxide', 'roof_shg', kind='box', yaw=0.0)
mini_train_car(wm, 0.44, -0.13, 1.58, 0.44, 0.086, 0.122, 'loco_blk', 'loco_roof', kind='steam', yaw=0.0)
wm.solid((-1.32, -0.52, 0.0), (1.32, 0.0, 0.84))
wb.occupies((-1.32, -0.52, 0.0), (1.32, 0.0, 1.80))
wm.make()


def hang(x, y, z, facing, texture, width, height, name, tilt=0.0):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 16)
    a = math.radians(tilt)
    q = [(u * math.cos(a) - w * math.sin(a), -0.02, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.box((-width / 2 - 0.03, -0.018, z - F - height / 2 - 0.03),
               (width / 2 + 0.03, 0.0, z - F + height / 2 + 0.03), WALNUT_T, (112, 82, 56))
    s.mesh.make()


hang(3.74, Y0 + 0.008, F + 1.56, 90, POSTER_T, 0.64, 0.96, 'poster')
hang(7.52, Y0 + 0.008, F + 1.58, 90, TIME_T, 0.68, 0.68, 'timetable')

# ---------------------------------------------------------------------------------------------------- ENTRYWAY & TRAIN DRIVER'S CAP ON HOOK
hook = sets.Set(p, 'coat hooks', (X0, 4.58, F), 0, 130)
hm = hook.mesh
hm.box((-0.56, -0.03, 1.56), (0.56, 0.0, 1.72), WALNUT_T, (132, 98, 68))
for hx in (-0.42, -0.21, 0.0, 0.21, 0.42):
    sw_rod(hm, (hx, -0.03, 1.64), (hx, -0.085, 1.64), 0.012, 'brass', sides=5)
    sw_rod(hm, (hx, -0.085, 1.64), (hx, -0.095, 1.675), 0.010, 'brass', sides=5)
# HICKORY-STRIPED TRAIN DRIVER'S CAP hanging visibly on peg #2!
hm.rod((-0.21, -0.10, 1.52), (-0.21, -0.21, 1.55), 0.115, CAP_T, (255, 255, 255), sides=10, end_radius=0.092)
sw_box(hm, (-0.305, -0.19, 1.38), (-0.115, -0.145, 1.48), 'navy')
sw_box(hm, (-0.31, -0.195, 1.475), (-0.11, -0.14, 1.50), 'navy')
# Sculpted olive-brown work jacket draped naturally on peg #4 (collar, shoulders, body & hanging sleeves!)
sw_box(hm, (0.14, -0.11, 1.50), (0.28, -0.04, 1.60), 'jacket_dk')     # collar hanging on hook
sw_box(hm, (0.07, -0.14, 1.38), (0.35, -0.04, 1.52), 'jacket')        # shoulders
sw_box(hm, (0.09, -0.15, 0.96), (0.33, -0.05, 1.38), 'jacket')        # lower body
sw_box(hm, (0.03, -0.13, 1.02), (0.10, -0.06, 1.44), 'jacket_dk')     # left sleeve
sw_box(hm, (0.32, -0.13, 1.02), (0.39, -0.06, 1.44), 'jacket_dk')     # right sleeve
# Low wooden entry shoe bench + worn brown leather shoes
hm.box((-0.52, -0.34, 0.36), (0.52, -0.02, 0.41), WALNUT_T, (164, 128, 92))
for lx in (-0.48, 0.42):
    hm.box((lx, -0.30, 0.0), (lx + 0.06, -0.06, 0.36), WALNUT_T, (124, 92, 64))
for sx in (-0.18, -0.06):
    sw_box(hm, (sx - 0.045, -0.26, 0.0), (sx + 0.045, -0.06, 0.075), 'shoe')
hm.solid((-0.52, -0.34, 0.0), (0.52, 0.0, 0.42))
hook.occupies((-0.56, -0.34, 0.0), (0.56, 0.0, 1.75))
hm.make()

sets.picture(p, (X0, 5.45, F), 0, image=pictures.state_map((-200, -1600), (2600, 1200), (512, 384)),
             width=0.72, height=0.54, z=1.58, mount=0.03, frame=(92, 64, 42))

dmat = sets.Set(p, 'doormat', (X0 + 0.42, DOOR_C, F), 0, 131)
dmat.mesh.face([(-0.46, -0.34, 0.006), (0.46, -0.34, 0.006), (0.46, 0.34, 0.006), (-0.46, 0.34, 0.006)],
               (0, 0, 1), MAT_T, fit=True)
dmat.mesh.make()

# ---------------------------------------------------------------------------------------------------- PATIENT WIFE'S SEWING CORNER (squeezed NW corner!)
sew = sets.Set(p, 'sewing corner', (4.22, Y1, F), 270, 140)
sm = sew.mesh
sm.box((-0.58, -0.58, 0.70), (0.58, -0.02, 0.74), WALNUT_T, (186, 152, 112))
for lx in (-0.54, 0.48):
    for ly in (-0.54, -0.08):
        sm.box((lx, ly, 0.0), (lx + 0.05, ly + 0.05, 0.70), WALNUT_T, (132, 98, 68))
sm.box((0.18, -0.52, 0.50), (0.52, -0.06, 0.70), WALNUT_T, (158, 126, 92))
sw_box(sm, (0.30, -0.54, 0.58), (0.40, -0.52, 0.61), 'brass')
# 1992 beige-cream SEWING MACHINE
sw_box(sm, (-0.18, -0.38, 0.74), (0.28, -0.18, 0.785), 'sew_crm')
sw_box(sm, (0.14, -0.36, 0.785), (0.26, -0.20, 0.99), 'sew_dk')
sw_box(sm, (-0.16, -0.34, 0.91), (0.24, -0.22, 0.99), 'sew_crm')
sw_box(sm, (-0.16, -0.33, 0.84), (-0.08, -0.23, 0.92), 'sew_dk')
sw_rod(sm, (-0.12, -0.28, 0.785), (-0.12, -0.28, 0.84), 0.005, 'steel', sides=4)
sw_rod(sm, (0.26, -0.28, 0.93), (0.30, -0.28, 0.93), 0.048, 'charcoal', sides=8)
sw_rod(sm, (0.06, -0.28, 0.99), (0.06, -0.28, 1.055), 0.014, 'pin_red', sides=6)
sm.box((-0.36, -0.44, 0.786), (-0.02, -0.14, 0.798), QUILT_T, (255, 255, 255), tile=0.35)
sw_rod(sm, (-0.42, -0.40, 0.74), (-0.42, -0.40, 0.79), 0.036, 'pin_red', sides=7, end_radius=0.024)
sm.box((0.32, -0.48, 0.74), (0.54, -0.24, 0.82), QUILT_T, (255, 255, 255), tile=0.3)
sw_box(sm, (-0.08, -0.34, 0.0), (0.06, -0.20, 0.05), 'charcoal')
# Wicker fabric basket squeezed neatly on the east side (world x=4.86..5.22, clear of sofa & floor lamp!)
# Taller 0.46 m hamper profile with centered tilted fabric bolts so it clearly reads as a fabric basket.
sm.box((0.64, -0.44, 0.0), (1.00, -0.06, 0.46), WALNUT_T, (186, 152, 108))
for rx, tilt_x, sw in ((0.73, -0.02, 'bolt_red'), (0.82, 0.01, 'bolt_grn'), (0.91, 0.03, 'bolt_och')):
    sw_rod(sm, (rx, -0.26, 0.18), (rx + tilt_x, -0.22, 0.64), 0.050, sw, sides=7)
# Wall-mounted thread spool rack east of NW window curtain (world x=5.12..5.52, clear of curtain at 5.08!)
sm.box((0.90, -0.04, 1.18), (1.30, -0.01, 1.62), WALNUT_T, (152, 118, 84))
_spools = ('pin_red', 'diesel_blu', 'coach_yel', 'bolt_grn', 'cream', 'spool_mag')
for row, sz in enumerate((1.24, 1.36, 1.48)):
    for c_i in range(5):
        sx = 0.96 + c_i * 0.072
        sw_rod(sm, (sx, -0.075, sz), (sx, -0.075, sz + 0.052), 0.015, _spools[(row * 3 + c_i) % len(_spools)], sides=6)
# Folded ironing board leaning snugly in the NW corner (world x=3.26..3.32, clear of both windows!)
sw_box(sm, (-0.96, -0.34, 0.02), (-0.90, -0.06, 1.32), 'iron_brd')
sw_rod(sm, (-0.98, -0.28, 0.02), (-0.95, -0.12, 1.14), 0.010, 'steel', sides=4)
sw_rod(sm, (-0.88, -0.28, 0.02), (-0.91, -0.12, 1.14), 0.010, 'steel', sides=4)
sm.solid((-0.58, -0.58, 0.0), (0.58, 0.0, 0.74))
sm.solid((0.64, -0.44, 0.0), (1.00, -0.06, 0.64))
sew.occupies((-1.00, -0.58, 0.0), (1.04, 0.0, 1.64))
sm.make()

# Wooden chair (1720 rest_chair, front is -y -> facing 90 turns -y to +y, facing straight at the sewing machine!)
prop(1720, 4.22, 7.44, 90)

# Low patchwork quilt rack beside sewing table against west wall (north of courtyard window at y=7.02!)
qr = sets.Set(p, 'quilt rack', (X0, 7.64, F), 0, 142)
qm = qr.mesh
qm.box((-0.34, -0.22, 0.0), (-0.30, -0.04, 0.78), WALNUT_T, (148, 114, 80))
qm.box((0.30, -0.22, 0.0), (0.34, -0.04, 0.78), WALNUT_T, (148, 114, 80))
qm.rod((-0.32, -0.13, 0.72), (0.32, -0.13, 0.72), 0.016, WALNUT_T, (164, 128, 92), sides=5)
qm.box((-0.26, -0.18, 0.30), (0.26, -0.08, 0.74), QUILT_T, (255, 255, 255), tile=0.45)
qm.solid((-0.34, -0.22, 0.0), (0.34, -0.04, 0.78))
qr.occupies((-0.34, -0.22, 0.0), (0.34, -0.04, 0.78))
qm.make()

# ---------------------------------------------------------------------------------------------------- LIVING / READING NOOK (NE corner)
rug = sets.Set(p, 'living rug', (6.98, 6.72, F), 270, 150)
rug.mesh.face([(-1.05, -0.82, 0.006), (1.05, -0.82, 0.006), (1.05, 0.82, 0.006), (-1.05, 0.82, 0.006)],
              (0, 0, 1), RUG_T, fit=True)
rug.mesh.make()

# Compact vintage sofa (1702 kb_couch06, front is -y -> facing 270 keeps front pointing SOUTH (-y)!)
# Measured bounds: pivot (7.00, 7.98) -> world x=5.95..8.05, y=7.49..8.47, centered RIGHT over rug & coffee table!
prop(1702, 7.00, 7.98, 270)

# Low walnut coffee table facing the sofa with generous 0.74 m leg/walk gap
ct = sets.Set(p, 'coffee table', (6.98, 6.50, F), 270, 152)
cm = ct.mesh
cm.box((-0.56, -0.28, 0.40), (0.56, 0.28, 0.45), WALNUT_T, (162, 124, 88))
for lx in (-0.50, 0.44):
    for ly in (-0.23, 0.17):
        cm.box((lx, ly, 0.0), (lx + 0.055, ly + 0.055, 0.40), WALNUT_T, (118, 86, 58))
cm.box((-0.34, -0.14, 0.45), (-0.06, 0.12, 0.47), PAINT, (214, 206, 186))
sw_box(cm, (-0.33, -0.13, 0.47), (-0.07, 0.04, 0.476), 'oxide')
cm.solid((-0.56, -0.28, 0.0), (0.56, 0.28, 0.45))
ct.occupies((-0.56, -0.28, 0.0), (0.56, 0.28, 0.52))
cm.make()
sets.cup(p, (7.22, 6.56, F + 0.45), 20, (236, 230, 214), mug=True, seed=153)
sets.cup(p, (7.38, 6.40, F + 0.45), 140, (96, 128, 138), mug=True, seed=154)

# Vintage floor lamp tucked cleanly between sewing corner (5.26) and sofa (5.95)
sets.standard_lamp(p, (5.68, 8.16, F), 270, style='shade', colour=(238, 214, 164), seed=155)

# Small wooden magazine & track-plan crate beside the east engine cabinet (fills the quiet corner naturally!)
cr = sets.Set(p, 'plan crate', (7.92, 5.02, F), 180, 156)
crm = cr.mesh
crm.box((-0.22, -0.22, 0.0), (0.22, 0.0, 0.34), WALNUT_T, (162, 128, 92))
sw_rod(crm, (-0.08, -0.11, 0.04), (-0.11, -0.10, 0.58), 0.038, 'cream', sides=6)
sw_rod(crm, (0.06, -0.12, 0.04), (0.09, -0.09, 0.52), 0.034, 'box_tan', sides=6)
crm.solid((-0.22, -0.22, 0.0), (0.22, 0.0, 0.34))
cr.occupies((-0.22, -0.22, 0.0), (0.22, 0.0, 0.58))
crm.make()

# Potted house plants in bright corners (clear of windows & doors!)
prop(2253, 7.88, 5.56, 270)
prop(2253, 3.46, -2.20, 270)

# ---------------------------------------------------------------------------------------------------- PEOPLE (life.Home: Arthur, Martha & Walt)
h = life.Home(p)
h.point('street', 1.45, DOOR_C, F)
h.point('entry', 3.70, DOOR_C, F)
h.point('west_hall', 3.70, 0.35, F)
h.point('north_mid', 4.85, 4.30, F)
h.point('sew_floor', 4.78, 6.28, F)
h.point('sofa_turn', 5.45, 7.18, F)
h.point('sofa_front', 6.80, 7.18, F)
h.point('east_hall', 7.35, 3.40, F)
h.point('south_mid', 5.65, -1.55, F)
h.point('west_south', 3.70, -1.55, F)
h.link('street', 'entry', 'west_hall', 'west_south', 'south_mid')
h.link('entry', 'north_mid', 'sew_floor')
h.link('north_mid', 'sofa_turn', 'sofa_front')
h.link('entry', 'east_hall')
h.away(0.20, 15.5, -2.172)
h.away_during('FINALEC', 'GROVE1')

# Spots matching exact furniture positions & headings (zero duplicate actions at the same hour!)
h.spot('console', 'west_hall', (3.76, 0.30), (1, 0), 'look', F)
h.spot('bench', 'south_mid', (5.65, -1.68), (0, -1), 'look', F)
h.spot('shelves', 'east_hall', (7.38, 3.40), (1, 0), 'look', F)
h.spot('sewing', 'sew_floor', (4.78, 7.36), (-0.35, 1), 'stand', F)
h.spot('sofa_l', 'sofa_front', (6.52, 7.90), (0, -1), 'sit', F, up=0.08)
h.spot('sofa_r', 'sofa_front', (7.40, 7.90), (0, -1), 'lounge', F, up=0.08)

h.person(15, 'man', {7: 'console', 10: 'bench', 12: 'out', 14: 'console', 17: 'bench', 19: 'sofa_l'})
h.person(10, 'woman', {8: 'sewing', 11: 'out', 13: 'sewing', 16: 'sofa_r', 19: 'sofa_r'})
h.person(44, 'man', {9: 'out', 14: 'shelves', 16: 'shelves', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(0.60, DOOR_C, -1.80)
p.opening((2.492, DOOR[0], F), (X0, DOOR[1], DOOR[2]), axis=0)
for a0, a1, z0, z1 in WEST_WINDOWS:
    p.opening((2.891, a0, z0), (X0, a1, z1), axis=0)
for a0, a1, z0, z1 in EAST_WINDOWS:
    p.opening((X1, a0, z0), (8.391, a1, z1), axis=0)
for a0, a1, z0, z1 in NORTH_WINDOWS:
    p.opening((a0, Y1, z0), (a1, 8.703, z1), axis=1)

ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.35), *local(X1, Y1, H + 0.25))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.ModelRailLS]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'front door inside': (3.70, DOOR_C),
    'control console': (3.76, 0.30),
    'east track side': (7.38, 0.50),
    'engine shelves': (7.38, 3.40),
    'workbench': (5.65, -1.60),
    'coat hooks': (3.75, 4.58),
    'sewing corner': (4.22, 6.28),
    'sofa nook': (6.80, 7.18),
}.items()}

EYES = [local(*q) for q in (
    (3.70, DOOR_C, F + 1.65), (3.70, 0.35, F + 1.65), (3.70, -1.55, F + 1.65),
    (5.65, -1.55, F + 1.65), (7.45, 0.50, F + 1.65), (7.35, 3.40, F + 1.65),
    (4.85, 4.30, F + 1.65), (4.22, 6.28, F + 1.65), (6.80, 5.95, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.5, 2.80, -0.30), (8.30, 2.60, -0.60), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((5.65, 2.95, 13.5), (5.65, 2.98, F), (1280, 800), 54, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((3.38, 3.35, F + 1.66), (6.00, -0.30, F + 0.96), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((7.45, 2.35, F + 1.65), (4.55, 7.60, F + 0.95), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    prog = Image.new('RGB', (1600, 900))
    for i, img in enumerate((front, above, inside_1, inside_2)):
        prog.paste(img.resize((800, 450), Image.Resampling.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    prog.save(os.path.join(folder, 'progress.png'))
    # Close-up diagnostic shots
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    look((3.18, 0.30, F + 1.18), (4.30, 0.30, F + 0.90), (960, 600), 64).save(os.path.join(tmp, 'panel_close.png'))
    look((5.30, 5.85, F + 1.45), (4.35, 8.20, F + 0.92), (960, 600), 68).save(os.path.join(tmp, 'sewing_close.png'))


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
