"""Capilla de las Barrancas: the twin-tower adobe mission chapel in Las Barrancas (des_adobech).

A quiet, cool 1992 desert adobe chapel built inside the real thick-walled footprint of des_adobech:
- Uneven warm clay adobe plaster all the way to the floor (no wainscoting, no dado rail, no white upper wall),
  with rounded adobe corners and recessed arched wall niches (nichos) holding clay vessels, crosses and candles.
- Single-colour warm red terracotta clay floor tiles with muted mortar lines and a raised two-step sanctuary dais.
- Pitched ceiling matching the real gable roof: dark round timber roof beams (vigas) spanning wall-to-wall with
  horizontal tie-beams and closely laid golden-brown reeds (latillas) between them.
- Real cut-through openings for the arched double plank entrance door (two swinging 'dark' leaves) and both
  deep high gable windows (west above the door, east glowing softly above the altar).
- Forged wrought-iron candle wall sconces and two iron ring chandeliers overhead with beeswax pillar candles.
- Handwoven Southwest textiles: central aisle runner, altar cloth, and two hung wall tapestries.
- Carved dark-timber pews facing the adobe-and-mesquite altar, open Bible/missal, wooden lectern (ambo),
  low iron-and-wood communion rail, carved holy water font, wrought-iron votive candle stand, donation box,
  and a wooden parish notice board in the vestibule.

People move on daily schedules via life.Home (no static [Crowd.], no shop till): caretaker/sexton and two
Las Barrancas parish regulars come in from out of sight, pause at the font or votive stand, sit in the pews,
tend the altar, and leave.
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
import scene
import sets
import txd
from place import Place

p = Place('AdobeBarrancas', 'des_adobech', (-790, 1557), 101780, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# ---------------------------------------------------------------------------------------------------- dimensions
# Frame of des_adobech (identity rotation, origin at (-793.156, 1557.039, 33.234)):
#   Ground under entire footprint (sw_bit_03) is dead flat at local z = -7.1173.
#   Outer front facade between twin bell towers (|y| <= 1.797): x = -1.555, door recessed at x = -1.172.
#   Outer bell tower bottoms: x = -2.383..0.781, |y| = 2.172..5.359.
#   Outer main nave: x = 0.055..8.289 (east gable wall outer face x = 9.055), y = -3.180..3.156.
#   Exterior roof eaves: z = -2.086, ridge (y = -0.039): z = -1.055.

F = -7.04                  # main terracotta tile floor (7.7 cm above flat desert ground -7.1173)
F_STEP = F + 0.12          # first sanctuary step (-6.94)
F_ALT = F + 0.24           # sanctuary dais (-6.82)

# Vestibule (strictly inside the front facade |y| <= 1.797 between the flared bell towers!)
VX0 = -1.15                # inner west wall face (0.405 m thick adobe facade to outer x = -1.555!)
VX1 = 1.08                 # shoulder step where vestibule widens into nave (0.30 m behind tower back x = 0.781!)
VY0, VY1 = -1.70, 1.70     # vestibule inner side walls (strictly inside outer facade y = -1.797..+1.781!)

# Main nave
NX0 = VX1                  # 1.08
NX1 = 8.20                 # inner east apse wall (0.855 m thick adobe wall to outer x = 9.055; clear of 8.289!)
NY0, NY1 = -2.74, 2.74     # inner south/north walls (0.44 / 0.42 m thick adobe walls!)

# Pitched ceiling under real gable roof (outer eaves -2.086, ridge -1.055 at y = -0.039)
RIDGE_Y = 0.0
H_EAVE = -2.40             # 4.66 m above F at nave side walls y = ±2.74
H_RIDGE = -1.36            # 5.70 m above F at center ridge (0.305 m clear below outer roof!)


def ceil_z(y):
    """Interior pitched roof underside height at any y."""
    return H_RIDGE - (H_RIDGE - H_EAVE) * (abs(y - RIDGE_Y) / NY1)


# Exact measured door & window openings of des_adobech
DOOR_X_OUT = -1.555
DOOR_X_REC = -1.172
DOOR_Y0, DOOR_Y1 = -1.086, 1.031          # 2.117 m wide arched opening
DOOR_C = (DOOR_Y0 + DOOR_Y1) / 2          # -0.0275
DOOR_Z0, DOOR_Z1 = -7.188, -5.031         # 2.157 m tall door rectangle
FAN_TOP = -4.250                          # arched fanlight rises to -4.250

WIN_Y0, WIN_Y1 = -0.344, 0.328            # 0.672 m wide (both west & east high windows)
WIN_Z0, WIN_Z1 = -3.320, -1.914           # 1.406 m tall
WIN_W_GLASS = -1.41                       # clear of des_adobech west ros_thwin1 (-1.328)
WIN_E_GLASS = 8.85                        # clear of des_adobech east ros_thwin1 (8.797)

# Two 'dark' plank door leaves (each 0.95 x 2.10 m) inside timber side jambs (clear opening -0.955..+0.895)
DOOR_LEAF_Y0 = -0.985
DOOR_LEAF_Y1 = 0.925
DOOR_HINGE_X = -1.24                      # recessed nicely inside the thick adobe portal

# Sanctuary dais X bounds
STEP_X = 5.62
DAIS_X = 5.92

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def _tile_noise(arr, seed, sigma=5.0):
    rng = np.random.RandomState(seed)
    # Soft multi-scale variation without harsh speckles
    base = rng.normal(0, sigma, arr.shape[:2])
    sm = (base + np.roll(base, 1, 0) + np.roll(base, -1, 0) + np.roll(base, 1, 1) + np.roll(base, -1, 1)) / 5.0
    return np.clip(arr + sm[:, :, None], 0, 255).astype(np.uint8)


# 1. Uneven warm clay adobe plaster (hand-trowelled earth warmth, NOT white!)
rng_p = np.random.RandomState(701)
yy, xx = np.mgrid[0:128, 0:128]
swirl = (
    np.sin(xx * 0.14 + np.cos(yy * 0.09) * 1.4) * 5.0
    + np.cos(yy * 0.16 + np.sin(xx * 0.11) * 1.2) * 4.5
    + np.sin((xx + yy) * 0.07) * 4.0
)
pl_arr = np.zeros((128, 128, 3), dtype=float)
pl_arr[:, :, 0] = 202 + swirl
pl_arr[:, :, 1] = 171 + swirl * 0.85
pl_arr[:, :, 2] = 136 + swirl * 0.68
pl_arr += rng_p.normal(0, 3.2, (128, 128, 1))
# Wrap-friendly soft mottling
PLASTER_T = p.texture('ab_plaster', Image.fromarray(np.clip(pl_arr, 0, 255).astype(np.uint8)), plain=True)

# 2. Single-colour warm red terracotta clay floor tiles (NOT a checkerboard!)
tile_img = Image.new('RGB', (128, 128), (112, 74, 54))  # muted dusty mortar
dt = ImageDraw.Draw(tile_img)
rng_t = np.random.RandomState(702)
for r in range(2):
    for c in range(2):
        # Single terracotta red family with tiny kiln variation
        v = int(rng_t.randint(-7, 8))
        col_t = (146 + v, 76 + v // 2, 52 + v // 2)
        x0, y0 = c * 64 + 2, r * 64 + 2
        dt.rectangle((x0, y0, x0 + 59, y0 + 59), fill=col_t)
        # subtle worn inner lip
        dt.rectangle((x0 + 3, y0 + 3, x0 + 56, y0 + 56), outline=(136 + v, 70 + v // 2, 48 + v // 2))
TILE_T = p.texture('ab_tile', Image.fromarray(_tile_noise(np.asarray(tile_img, float), 703, sigma=5.5)), plain=True)

# 3. Golden-brown reed ceiling (latillas laid tightly across between vigas)
reed_arr = np.zeros((128, 128, 3), dtype=float)
rng_r = np.random.RandomState(704)
for x in range(0, 128, 6):
    shade = rng_r.uniform(-16, 16)
    base_c = np.array([154, 118, 72]) + shade
    for dx in range(min(6, 128 - x)):
        cyl = math.sin((dx + 0.5) / 6.0 * math.pi)
        dark = 0.60 + 0.45 * cyl
        reed_arr[:, x + dx] = base_c * dark
# slight cross-stalk joints
for _ in range(22):
    rx = int(rng_r.randint(0, 21)) * 6
    ry = int(rng_r.randint(6, 122))
    reed_arr[ry:ry + 2, rx:min(128, rx + 6)] *= 0.62
reed_arr += rng_r.normal(0, 3.5, (128, 128, 1))
REED_T = p.texture('ab_reeds', Image.fromarray(np.clip(reed_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Dark weathered mesquite / cedar timber (beams, pews, altar, window frames)
wood_arr = np.zeros((128, 128, 3), dtype=float)
rng_w = np.random.RandomState(705)
yy, xx = np.mgrid[0:128, 0:128]
grain = np.sin(xx * 0.42 + np.sin(yy * 0.08) * 2.2) * 8.0 + np.sin(xx * 1.1) * 3.0
wood_arr[:, :, 0] = 84 + grain
wood_arr[:, :, 1] = 56 + grain * 0.72
wood_arr[:, :, 2] = 36 + grain * 0.52
wood_arr += rng_w.normal(0, 2.8, (128, 128, 1))
WOOD_T = p.texture('ab_wood', Image.fromarray(np.clip(wood_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Handwoven desert runner rug (flat geometric terracotta, indigo, ochre & cream weave)
def make_runner():
    w, h = 256, 512
    img = Image.new('RGB', (w, h), (138, 56, 40))  # deep rust-terracotta field
    dr = ImageDraw.Draw(img)
    CREAM = (224, 206, 174)
    INDIGO = (46, 62, 86)
    OCHRE = (188, 134, 62)
    DARK = (58, 38, 32)
    SAGE = (96, 114, 92)
    # Border stripes along long edges
    for x0, x1, col in ((0, 12, DARK), (12, 26, INDIGO), (26, 36, CREAM), (36, 44, OCHRE),
                        (w - 12, w, DARK), (w - 26, w - 12, INDIGO), (w - 36, w - 26, CREAM), (w - 44, w - 36, OCHRE)):
        dr.rectangle((x0, 0, x1, h), fill=col)
    # Repeated stepped diamond medallions down the aisle
    for cy in (80, 192, 304, 416):
        # Cross bands
        dr.rectangle((44, cy - 52, w - 44, cy - 42), fill=INDIGO)
        dr.rectangle((44, cy + 42, w - 44, cy + 52), fill=INDIGO)
        dr.rectangle((44, cy - 42, w - 44, cy - 36), fill=CREAM)
        dr.rectangle((44, cy + 36, w - 44, cy + 42), fill=CREAM)
        # Outer stepped diamond
        dr.polygon([(128, cy - 32), (186, cy), (128, cy + 32), (70, cy)], fill=DARK)
        dr.polygon([(128, cy - 25), (174, cy), (128, cy + 25), (82, cy)], fill=CREAM)
        dr.polygon([(128, cy - 17), (156, cy), (128, cy + 17), (100, cy)], fill=SAGE)
        dr.polygon([(128, cy - 9), (140, cy), (128, cy + 9), (116, cy)], fill=OCHRE)
    # End fringe bands
    for y0, y1, col in ((0, 16, INDIGO), (16, 24, CREAM), (h - 16, h, INDIGO), (h - 24, h - 16, CREAM)):
        dr.rectangle((0, y0, w, y1), fill=col)
    # Subtle woven warp/weft texture
    arr = np.asarray(img, float)
    arr[::2, :, :] *= 0.94
    arr[:, ::3, :] *= 0.97
    arr += np.random.RandomState(706).normal(0, 3.0, (h, w, 1))
    return p.texture('ab_runner', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


RUNNER_T = make_runner()

# 6. Woven wall tapestry (striped Southwest wool blanket in warm rust, sage, cream & indigo)
def make_tapestry(name, palette, seed):
    w, h = 256, 256
    img = Image.new('RGB', (w, h), palette[0])
    dr = ImageDraw.Draw(img)
    bands = [
        (0, 20, palette[1]), (20, 30, palette[2]), (30, 52, palette[3]),
        (52, 62, palette[2]), (62, 80, palette[0]),
        (176, 194, palette[0]), (194, 204, palette[2]), (204, 226, palette[3]),
        (226, 236, palette[2]), (236, 256, palette[1]),
    ]
    for y0, y1, col in bands:
        dr.rectangle((0, y0, w, y1), fill=col)
    # Central geometric band with diamonds
    dr.rectangle((0, 92, w, 164), fill=palette[4])
    for cx in (42, 128, 214):
        dr.polygon([(cx, 98), (cx + 34, 128), (cx, 158), (cx - 34, 128)], fill=palette[2])
        dr.polygon([(cx, 108), (cx + 22, 128), (cx, 148), (cx - 22, 128)], fill=palette[3])
        dr.polygon([(cx, 118), (cx + 11, 128), (cx, 138), (cx - 11, 128)], fill=palette[1])
    arr = np.asarray(img, float)
    arr[::2, :, :] *= 0.93
    arr += np.random.RandomState(seed).normal(0, 3.0, (h, w, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


TAP_1 = make_tapestry('ab_tap1', [(148, 68, 46), (48, 64, 86), (226, 208, 176), (186, 128, 60), (92, 108, 86)], 707)
TAP_2 = make_tapestry('ab_tap2', [(94, 112, 92), (144, 62, 44), (228, 214, 184), (50, 68, 92), (168, 98, 52)], 708)

# 7. Woven altar cloth (natural unbleached linen with simple embroidered cross & terracotta border)
def make_altar_cloth():
    w, h = 256, 128
    img = Image.new('RGB', (w, h), (232, 220, 198))
    dr = ImageDraw.Draw(img)
    dr.rectangle((0, 92, w, 102), fill=(142, 60, 44))
    dr.rectangle((0, 106, w, 112), fill=(48, 64, 84))
    dr.rectangle((0, 116, w, 128), fill=(182, 132, 68))
    # Small simple cross centered on front drape
    dr.rectangle((122, 22, 134, 78), fill=(142, 60, 44))
    dr.rectangle((106, 38, 150, 50), fill=(142, 60, 44))
    arr = np.asarray(img, float)
    arr[::2, :, :] *= 0.96
    arr += np.random.RandomState(709).normal(0, 2.5, (h, w, 1))
    return p.texture('ab_cloth', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


CLOTH_T = make_altar_cloth()

# 8. Simple wooden parish notice board in vestibule (one gentle local joke about Father Mateo's burro)
def make_notice():
    w, h = 512, 512
    img = Image.new('RGB', (w, h), (232, 218, 188))
    dr = ImageDraw.Draw(img)
    INK = (48, 36, 26)
    RUST = (138, 54, 38)
    SLATE = (48, 64, 84)
    dr.rectangle((8, 8, w - 9, h - 9), outline=INK, width=5)
    dr.rectangle((18, 18, w - 19, h - 19), outline=RUST, width=2)
    dr.text((w // 2, 54), 'CAPILLA DE LAS', font=font(34, 'georgiab'), fill=RUST, anchor='mm')
    dr.text((w // 2, 92), 'BARRANCAS', font=font(42, 'georgiab'), fill=RUST, anchor='mm')
    dr.line((48, 122, w - 48, 122), fill=RUST, width=3)
    rows = [
        (164, 'Sunday Mass  -  9:00 AM', 26, INK, 'georgiab'),
        (206, 'Evening Rosary  -  6:00 PM', 25, INK, 'georgiab'),
        (248, 'Open Daily  -  Dawn to Dusk', 22, SLATE, 'arialbd'),
        (304, 'Please keep voices low', 24, INK, 'georgia'),
        (336, 'and snuff votive tapers.', 24, INK, 'georgia'),
        (398, 'P.S. Do not feed the grey', 22, RUST, 'arialbd'),
        (426, 'burro by the east gate.', 22, RUST, 'arialbd'),
        (454, 'He follows us to Vespers.', 20, RUST, 'arial'),
        (482, '- Father Mateo', 20, INK, 'georgiab'),
    ]
    for y, txt, sz, col, fn in rows:
        dr.text((w // 2, y), txt, font=font(sz, fn), fill=col, anchor='mm')
    arr = np.asarray(img, float) + np.random.RandomState(710).normal(0, 2.2, (h, w, 1))
    return p.texture('ab_notice', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


NOTICE_T = make_notice()

# 9. Small handmade adobe wall painting (muted warm mission desert cross, framed on timber)
def make_icon():
    w, h = 256, 256
    img = Image.new('RGB', (w, h), (196, 154, 108))
    dr = ImageDraw.Draw(img)
    # Warm ochre sunset sky fading to terracotta mesa
    for y in range(h):
        t = y / (h - 1)
        r = int(222 - 48 * t)
        g = int(172 - 72 * t)
        b = int(112 - 58 * t)
        dr.line((0, y, w, y), fill=(r, g, b))
    # Soft sun halo behind cross
    dr.ellipse((80, 38, 176, 134), fill=(242, 206, 146))
    # Distant desert ridge
    dr.polygon([(0, 180), (58, 158), (120, 170), (192, 150), (256, 176), (256, 256), (0, 256)], fill=(122, 68, 48))
    dr.polygon([(0, 198), (86, 188), (176, 200), (256, 186), (256, 256), (0, 256)], fill=(86, 48, 36))
    # Dark simple wooden cross in foreground
    dr.rectangle((116, 56, 140, 218), fill=(52, 34, 24))
    dr.rectangle((76, 94, 180, 114), fill=(52, 34, 24))
    dr.rectangle((8, 8, w - 9, h - 9), outline=(92, 62, 38), width=6)
    arr = np.asarray(img, float) + np.random.RandomState(711).normal(0, 3.0, (h, w, 1))
    return p.texture('ab_icon', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)))


ICON_T = make_icon()

# 10. Woven hemp doormat inside the double door (NOT dirt-coloured, clear striped weave)
mat_img = Image.new('RGB', (128, 64), (168, 126, 82))
dm = ImageDraw.Draw(mat_img)
for y in range(0, 64, 8):
    dm.rectangle((0, y, 127, y + 2), fill=(116, 76, 46))
for y in (6, 54):
    dm.rectangle((0, y, 127, y + 3), fill=(138, 56, 40))
MAT_T = p.texture('ab_mat', mat_img, plain=True)

# 11. Neutral soft paint surface for crisp solid details (wax, iron, brass, terracotta pots)
plain_arr = np.random.RandomState(712).normal(242, 2.5, (32, 32, 1)).repeat(3, 2)
PLAIN_T = p.texture('ab_plain', Image.fromarray(np.clip(plain_arr, 0, 255).astype(np.uint8)), plain=True)

# Colours (richer, deeper tones so nothing reads pastel under indoor fill light)
ADOBE_COL = (242, 228, 206)       # warm clay tint over ab_plaster
ADOBE_NICHE = (212, 188, 158)     # shaded inside deep adobe recesses
ADOBE_DARK = (188, 162, 134)      # corner/reveal shade
TIMBER_COL = (210, 188, 166)      # rich dark wood over ab_wood
TIMBER_DEEP = (158, 132, 110)     # darker beam/cross tone
IRON_COL = (22, 20, 22)           # forged black-iron sconces/rails
BRASS_COL = (184, 138, 56)        # aged altar brass
WAX_COL = (242, 228, 196)         # beeswax pillar candle
FLAME_COL = (255, 192, 62)        # warm candle flame glow
CLAY_POT = (138, 58, 32)          # deep desert burnt terracotta vessels
SAGE_COL = (82, 102, 72)          # dried desert sage sprigs
WATER_COL = (72, 116, 132)        # cool holy water font basin
STONE_COL = (164, 144, 118)       # carved warm desert sandstone font

# ---------------------------------------------------------------------------------------------------- shell geometry helpers
shell = sets.Set(p, 'chapel_shell', (0, 0, 0), 270, 0)
m = shell.mesh


def quad_face(pts, normal, texture, colour=(255, 255, 255), tile=1.5, light=0.92, fit=False):
    m.face(pts, normal, texture, colour, tile, light=light, fit=fit)


def wall_with_openings(axis, at, a0, a1, z_bot, z_top_fn, facing, holes=(), texture=PLASTER_T, colour=ADOBE_COL, tile=2.2, light=0.92):
    """Build an adobe wall along `axis` with optional sloped top function and rectangular holes (u0, u1, z0, z1)."""
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    pt = lambda u, z: (at, u, z) if axis == 0 else (u, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 0.005:
            continue
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        # Subdivide at ridge if axis == 0 and gable crosses RIDGE_Y
        sub_pts = [u0]
        if axis == 0 and u0 < RIDGE_Y < u1:
            sub_pts.append(RIDGE_Y)
        sub_pts.append(u1)
        for s0, s1 in zip(sub_pts, sub_pts[1:]):
            zt0, zt1 = z_top_fn(s0), z_top_fn(s1)
            z = z_bot
            for g0, g1 in gaps + [(max(zt0, zt1), max(zt0, zt1))]:
                if g0 > z + 0.005:
                    hi0, hi1 = min(g0, zt0), min(g0, zt1)
                    if max(hi0, hi1) > z + 0.005:
                        quad_face([pt(s0, z), pt(s1, z), pt(s1, hi1), pt(s0, hi0)], normal, texture, colour, tile, light=light)
                z = max(z, g1)


def solid_wall_with_openings(axis, at, a0, a1, out_dir, thick, z_bot, z_top, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 0.005:
            continue
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = z_bot
        for g0, g1 in gaps + [(z_top, z_top)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + thick * out_dir))
                lo, hi = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(lo, hi)
            z = max(z, g1)


def rounded_corner(cx, cy, z0, z1, angle_start, radius=0.22, segs=4, inward=False):
    """Smooth quarter-round adobe plaster corner column (soft thick-walled feel!)."""
    pts_a = []
    for i in range(segs + 1):
        a = math.radians(angle_start + 90.0 * i / segs)
        pts_a.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius, math.cos(a), math.sin(a)))
    for i in range(segs):
        x0, y0, nx0, ny0 = pts_a[i]
        x1, y1, nx1, ny1 = pts_a[i + 1]
        if inward:
            nm = (-(nx0 + nx1) / 2, -(ny0 + ny1) / 2, 0)
            m.face([(x1, y1, z0), (x0, y0, z0), (x0, y0, z1), (x1, y1, z1)], nm, PLASTER_T, ADOBE_COL, 2.2, light=0.90)
        else:
            nm = ((nx0 + nx1) / 2, (ny0 + ny1) / 2, 0)
            m.face([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], nm, PLASTER_T, ADOBE_COL, 2.2, light=0.90)


def niche(axis, wall_at, center_u, z_sill, half_w, height, depth, facing, items='pot'):
    """Carved recessed arched adobe wall niche (nicho) framed smoothly with thick clay plaster."""
    # Back wall of recess sits at wall_at - facing * depth
    back_at = wall_at - facing * depth
    # Arch top approximated with 5 segments
    u0, u1 = center_u - half_w, center_u + half_w
    z_spring = z_sill + height - half_w
    arch_pts = []
    segs = 6
    for i in range(segs + 1):
        ang = math.pi * (1.0 - i / segs)
        arch_pts.append((center_u + math.cos(ang) * half_w, z_spring + math.sin(ang) * half_w))

    pt = lambda at, u, z: (at, u, z) if axis == 0 else (u, at, z)
    n_front = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    # Recessed back face (rectangles below spring + fan triangles for arch)
    quad_face([pt(back_at, u0, z_sill), pt(back_at, u1, z_sill), pt(back_at, u1, z_spring), pt(back_at, u0, z_spring)],
              n_front, PLASTER_T, ADOBE_NICHE, 1.6, light=0.72)
    for i in range(segs):
        au0, az0 = arch_pts[i]
        au1, az1 = arch_pts[i + 1]
        m.face([pt(back_at, center_u, z_spring), pt(back_at, au0, az0), pt(back_at, au1, az1)],
               n_front, PLASTER_T, ADOBE_NICHE, 1.6, light=0.72)
    # Niche sill (thick rounded timber-and-plaster shelf)
    w0, w1 = sorted((back_at, wall_at + facing * 0.02))
    lo, hi = ((w0, u0 - 0.01, z_sill - 0.025), (w1, u1 + 0.01, z_sill + 0.01)) if axis == 0 else ((u0 - 0.01, w0, z_sill - 0.025), (u1 + 0.01, w1, z_sill + 0.01))
    m.box(lo, hi, WOOD_T, TIMBER_COL)
    # Side jambs (left & right vertical reveals)
    n_left = (0, 1, 0) if axis == 0 else (1, 0, 0)
    n_right = (0, -1, 0) if axis == 0 else (-1, 0, 0)
    quad_face([pt(back_at, u0, z_sill), pt(wall_at, u0, z_sill), pt(wall_at, u0, z_spring), pt(back_at, u0, z_spring)],
              n_left, PLASTER_T, ADOBE_DARK, 1.4, light=0.78)
    quad_face([pt(wall_at, u1, z_sill), pt(back_at, u1, z_sill), pt(back_at, u1, z_spring), pt(wall_at, u1, z_spring)],
              n_right, PLASTER_T, ADOBE_DARK, 1.4, light=0.78)
    # Arch soffit curve
    for i in range(segs):
        au0, az0 = arch_pts[i]
        au1, az1 = arch_pts[i + 1]
        mu, mz = (au0 + au1) / 2, (az0 + az1) / 2
        dn = (0, -(mu - center_u), -(mz - z_spring)) if axis == 0 else (-(mu - center_u), 0, -(mz - z_spring))
        quad_face([pt(back_at, au0, az0), pt(wall_at, au0, az0), pt(wall_at, au1, az1), pt(back_at, au1, az1)],
                  dn, PLASTER_T, ADOBE_DARK, 1.2, light=0.74)

    # Small recessed items inside each niche
    mid_at = wall_at - facing * (depth * 0.55)
    z0 = z_sill + 0.01
    if items == 'pot':
        # Terracotta desert water jar + beeswax candle
        pu = center_u - half_w * 0.30
        c0 = pt(mid_at, pu, z0)
        m.rod(c0, pt(mid_at, pu, z0 + 0.14), 0.085, PLAIN_T, CLAY_POT, sides=10, end_radius=0.11)
        m.rod(pt(mid_at, pu, z0 + 0.14), pt(mid_at, pu, z0 + 0.25), 0.11, PLAIN_T, CLAY_POT, sides=10, end_radius=0.055)
        m.rod(pt(mid_at, pu, z0 + 0.25), pt(mid_at, pu, z0 + 0.30), 0.062, PLAIN_T, CLAY_POT, sides=10, end_radius=0.072)
        cu = center_u + half_w * 0.38
        candle(mid_at if axis == 0 else cu, cu if axis == 0 else mid_at, z0, height=0.19, r=0.036, holder=True)
    elif items == 'cross':
        # Small hand-carved timber cross + two short candles
        c_at = mid_at - facing * 0.04
        lo_v, hi_v = ((c_at - 0.02, center_u - 0.028, z0), (c_at + 0.02, center_u + 0.028, z0 + 0.44)) if axis == 0 else ((center_u - 0.028, c_at - 0.02, z0), (center_u + 0.028, c_at + 0.02, z0 + 0.44))
        lo_h, hi_h = ((c_at - 0.02, center_u - 0.14, z0 + 0.27), (c_at + 0.02, center_u + 0.14, z0 + 0.32)) if axis == 0 else ((center_u - 0.14, c_at - 0.02, z0 + 0.27), (center_u + 0.14, c_at + 0.02, z0 + 0.32))
        m.box(lo_v, hi_v, WOOD_T, TIMBER_DEEP)
        m.box(lo_h, hi_h, WOOD_T, TIMBER_DEEP)
        for du in (-half_w * 0.52, half_w * 0.52):
            candle(mid_at if axis == 0 else center_u + du, center_u + du if axis == 0 else mid_at, z0, height=0.15, r=0.03, holder=True)
    elif items == 'bowl':
        # Low ceramic bowl + bundled dried desert sage + small candle
        pu = center_u
        m.rod(pt(mid_at, pu, z0), pt(mid_at, pu, z0 + 0.09), 0.08, PLAIN_T, (186, 126, 86), sides=10, end_radius=0.12)
        m.rod(pt(mid_at, pu, z0 + 0.09), pt(mid_at, pu, z0 + 0.18), 0.06, PLAIN_T, SAGE_COL, sides=8, end_radius=0.08)
        cu = center_u - half_w * 0.48
        candle(mid_at if axis == 0 else cu, cu if axis == 0 else mid_at, z0, height=0.16, r=0.03, holder=True)
    elif items == 'altar_cross':
        # Tall main mesquite cross inside the east apse niche
        c_at = back_at + facing * 0.12
        # Base plinth
        m.box((c_at - 0.08, center_u - 0.16, z0), (c_at + 0.08, center_u + 0.16, z0 + 0.10), WOOD_T, TIMBER_DEEP)
        m.box((c_at - 0.04, center_u - 0.06, z0 + 0.10), (c_at + 0.04, center_u + 0.06, z0 + 1.38), WOOD_T, TIMBER_DEEP)
        m.box((c_at - 0.04, center_u - 0.46, z0 + 0.90), (c_at + 0.04, center_u + 0.46, z0 + 1.01), WOOD_T, TIMBER_DEEP)


def candle(x, y, z, height=0.18, r=0.032, holder=False, lit=True):
    if holder:
        m.rod((x, y, z), (x, y, z + 0.022), r * 1.65, PLAIN_T, IRON_COL, sides=8, end_radius=r * 1.3)
        z += 0.022
    m.rod((x, y, z), (x, y, z + height), r, PLAIN_T, WAX_COL, sides=8, end_radius=r * 0.95)
    if lit:
        m.rod((x, y, z + height), (x, y, z + height + 0.022), 0.004, PLAIN_T, (38, 30, 26), sides=5)
        m.rod((x, y, z + height + 0.015), (x, y, z + height + 0.068), 0.013, PLAIN_T, FLAME_COL, sides=6, end_radius=0.002)


# ---------------------------------------------------------------------------------------------------- floors & sanctuary dais
# Main single-colour red terracotta tile floor (vestibule + nave)
quad_face([(VX0, VY0, F), (VX1, VY0, F), (VX1, VY1, F), (VX0, VY1, F)], (0, 0, 1), TILE_T, (255, 255, 255), 0.85, light=0.86)
quad_face([(NX0, NY0, F), (STEP_X, NY0, F), (STEP_X, NY1, F), (NX0, NY1, F)], (0, 0, 1), TILE_T, (255, 255, 255), 0.85, light=0.86)
# Threshold stone slab extending cleanly out under both door leaves so zero slit shows to desert sand
quad_face([(DOOR_X_OUT, DOOR_Y0, F - 0.005), (VX0 + 0.02, DOOR_Y0, F - 0.005),
           (VX0 + 0.02, DOOR_Y1, F - 0.005), (DOOR_X_OUT, DOOR_Y1, F - 0.005)],
          (0, 0, 1), TILE_T, (224, 210, 196), 0.70, light=0.82)
# Small step riser right outside door threshold down to ground
m.box((DOOR_X_OUT - 0.01, DOOR_Y0, -7.13), (VX0 + 0.02, DOOR_Y1, F - 0.005), TILE_T, (206, 190, 174), solid=True)

# Raised two-step adobe-and-terracotta sanctuary dais at east end
m.box((STEP_X, NY0, F), (DAIS_X, NY1, F_STEP), TILE_T, (244, 232, 222), solid=True)
m.box((DAIS_X, NY0, F), (NX1, NY1, F_ALT), TILE_T, (250, 240, 230), solid=True)
# Dark timber stair nosing trim along both step edges (subtle authentic touch)
m.box((STEP_X - 0.01, NY0, F_STEP - 0.025), (STEP_X + 0.04, NY1, F_STEP + 0.002), WOOD_T, TIMBER_COL)
m.box((DAIS_X - 0.01, NY0, F_ALT - 0.025), (DAIS_X + 0.04, NY1, F_ALT + 0.002), WOOD_T, TIMBER_COL)

# Solid floor collision slab under whole interior
m.solid((DOOR_X_OUT, NY0, F - 0.14), (NX1 + 0.12, NY1, F))

# ---------------------------------------------------------------------------------------------------- thick adobe walls with niches
west_holes = [
    (DOOR_Y0, DOOR_Y1, F - 0.02, DOOR_Z1),
    (WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1),
]
east_holes = [
    (WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1),
]

# West wall (vestibule front) — full gable up to ceil_z(y)
wall_with_openings(0, VX0, VY0, VY1, F, ceil_z, 1, west_holes, light=0.84)
solid_wall_with_openings(0, VX0, VY0, VY1, -1, 0.36, F, -1.25, west_holes)

# Vestibule south & north walls
wall_with_openings(1, VY0, VX0, VX1, F, lambda x: ceil_z(VY0), 1, light=0.86)
wall_with_openings(1, VY1, VX0, VX1, F, lambda x: ceil_z(VY1), -1, light=0.86)
solid_wall_with_openings(1, VY0, VX0, VX1, -1, 0.20, F, ceil_z(VY0))
solid_wall_with_openings(1, VY1, VX0, VX1, 1, 0.20, F, ceil_z(VY1))

# Tower pier east-facing adobe shoulder walls (x = VX1 = 1.08, |y| = 1.70..2.74)
# Recessed arched candle niches sit strictly behind the flared bell tower back wall (x = 0.781)!
niche_s_pier = (NY0 + 0.16, VY0 - 0.16, F + 1.10, F + 2.02)
niche_n_pier = (VY1 + 0.16, NY1 - 0.16, F + 1.10, F + 2.02)
wall_with_openings(0, NX0, NY0, VY0, F, ceil_z, 1, [niche_s_pier], light=0.88)
wall_with_openings(0, NX0, VY1, NY1, F, ceil_z, 1, [niche_n_pier], light=0.88)
solid_wall_with_openings(0, NX0, NY0, VY0, -1, 0.24, F, ceil_z(NY0))
solid_wall_with_openings(0, NX0, VY1, NY1, -1, 0.24, F, ceil_z(NY1))
# Fill arched spandrels above both shoulder niches
for ny_c in ((NY0 + VY0) / 2, (VY1 + NY1) / 2):
    hw = 0.36
    z_sp = F + 2.02 - hw
    for i in range(6):
        a0 = math.pi * (1.0 - i / 6)
        a1 = math.pi * (1.0 - (i + 1) / 6)
        u0, z0 = ny_c + math.cos(a0) * hw, z_sp + math.sin(a0) * hw
        u1, z1 = ny_c + math.cos(a1) * hw, z_sp + math.sin(a1) * hw
        cu = ny_c - hw if i < 3 else ny_c + hw
        m.face([(NX0, u0, z0), (NX0, u1, z1), (NX0, cu, F + 2.02)], (1, 0, 0), PLASTER_T, ADOBE_COL, 2.2, light=0.88)
niche(0, NX0, (NY0 + VY0) / 2, F + 1.10, 0.36, 0.92, 0.20, 1, items='bowl')
niche(0, NX0, (VY1 + NY1) / 2, F + 1.10, 0.36, 0.92, 0.20, 1, items='pot')

# Main nave south & north walls — each with two recessed arched niches!
s_niches = [(2.60 - 0.36, 2.60 + 0.36, F + 1.05, F + 2.25), (4.65 - 0.36, 4.65 + 0.36, F + 1.05, F + 2.25)]
wall_with_openings(1, NY0, NX0, NX1, F, lambda x: H_EAVE, 1, s_niches, light=0.88)
wall_with_openings(1, NY1, NX0, NX1, F, lambda x: H_EAVE, -1, s_niches, light=0.88)
solid_wall_with_openings(1, NY0, NX0, NX1, -1, 0.38, F, H_EAVE)
solid_wall_with_openings(1, NY1, NX0, NX1, 1, 0.38, F, H_EAVE)
# Fill arched spandrels above each niche spring cleanly so no square corners show
for wall_y, fc in ((NY0, 1), (NY1, -1)):
    for cx, item_k in ((2.60, 'pot'), (4.65, 'cross')):
        # Arch top curved filler triangles between square hole top (F+2.25) and circular arch
        hw = 0.36
        z_sp = F + 2.25 - hw
        segs = 6
        for i in range(segs):
            a0 = math.pi * (1.0 - i / segs)
            a1 = math.pi * (1.0 - (i + 1) / segs)
            u0, z0 = cx + math.cos(a0) * hw, z_sp + math.sin(a0) * hw
            u1, z1 = cx + math.cos(a1) * hw, z_sp + math.sin(a1) * hw
            cu = cx - hw if i < segs // 2 else cx + hw
            m.face([(u0, wall_y, z0), (u1, wall_y, z1), (cu, wall_y, F + 2.25)],
                   (0, fc, 0), PLASTER_T, ADOBE_COL, 2.2, light=0.88)
        niche(1, wall_y, cx, F + 1.05, hw, 1.20, 0.28, fc, items=item_k)

# East apse wall — large central arched reredos niche behind the altar + high gable window above!
e_reredos = (-0.64, 0.64, F_ALT + 1.02, F_ALT + 2.74)
wall_with_openings(0, NX1, NY0, NY1, F, ceil_z, -1, [*east_holes, e_reredos], light=0.85)
solid_wall_with_openings(0, NX1, NY0, NY1, 1, 0.68, F, -1.25, east_holes)
# Curved spandrel fill for east reredos arch
_hw, _zsp = 0.64, F_ALT + 2.74 - 0.64
for i in range(6):
    a0 = math.pi * (1.0 - i / 6)
    a1 = math.pi * (1.0 - (i + 1) / 6)
    y0, z0 = math.cos(a0) * _hw, _zsp + math.sin(a0) * _hw
    y1, z1 = math.cos(a1) * _hw, _zsp + math.sin(a1) * _hw
    cy = -_hw if i < 3 else _hw
    m.face([(NX1, y1, z1), (NX1, y0, z0), (NX1, cy, F_ALT + 2.74)],
           (-1, 0, 0), PLASTER_T, ADOBE_COL, 2.2, light=0.85)
niche(0, NX1, 0.0, F_ALT + 1.02, _hw, 1.72, 0.34, -1, items='altar_cross')

# Deep splayed adobe reveals around the arched front doorway (x = -1.555..-1.15)
# Timber jamb casings protrude 3 cm past DOOR_LEAF_Y0/Y1 so closed doors overlap cleanly by 3 cm on every edge!
m.box((DOOR_X_OUT, DOOR_Y0 - 0.01, -7.13), (VX0 + 0.01, DOOR_LEAF_Y0 + 0.03, DOOR_Z1 + 0.02), WOOD_T, TIMBER_DEEP, solid=True)
m.box((DOOR_X_OUT, DOOR_LEAF_Y1 - 0.03, -7.13), (VX0 + 0.01, DOOR_Y1 + 0.01, DOOR_Z1 + 0.02), WOOD_T, TIMBER_DEEP, solid=True)
m.box((DOOR_X_OUT, DOOR_Y0, DOOR_Z1 - 0.02), (VX0 + 0.01, DOOR_Y1, DOOR_Z1 + 0.09), WOOD_T, TIMBER_DEEP, solid=True)

# Deep splayed adobe reveals at BOTH high gable windows (inset 2 cm from original window planes to avoid z-fighting)
for wx0, wx1, facing in ((DOOR_X_OUT + 0.01, VX0 - 0.01, 1), (NX1 + 0.01, 9.04, -1)):
    wy0, wy1 = WIN_Y0 + 0.02, WIN_Y1 - 0.02
    wz0, wz1 = WIN_Z0 + 0.02, WIN_Z1 - 0.02
    quad_face([(wx0, wy0, wz0), (wx1, wy0, wz0), (wx1, wy1, wz0), (wx0, wy1, wz0)],
              (0, 0, 1), PLASTER_T, ADOBE_DARK, 1.2, light=0.95)
    quad_face([(wx0, wy1, wz1), (wx1, wy1, wz1), (wx1, wy0, wz1), (wx0, wy0, wz1)],
              (0, 0, -1), PLASTER_T, ADOBE_DARK, 1.2, light=0.72)
    quad_face([(wx0, wy0, wz0), (wx0, wy0, wz1), (wx1, wy0, wz1), (wx1, wy0, wz0)],
              (0, 1, 0), PLASTER_T, ADOBE_DARK, 1.2, light=0.82)
    quad_face([(wx1, wy1, wz0), (wx1, wy1, wz1), (wx0, wy1, wz1), (wx0, wy1, wz0)],
              (0, -1, 0), PLASTER_T, ADOBE_DARK, 1.2, light=0.82)

# Rounded adobe corners inside the whole room!
for cx, cy, z0, z1, ang, inward in (
    (VX0 + 0.22, VY0 + 0.22, F, ceil_z(VY0), 180, True),
    (VX0 + 0.22, VY1 - 0.22, F, ceil_z(VY1), 90, True),
    (NX0 + 0.22, NY0 + 0.22, F, H_EAVE, 180, True),
    (NX0 + 0.22, NY1 - 0.22, F, H_EAVE, 90, True),
    (NX1 - 0.24, NY0 + 0.24, F_ALT, H_EAVE, 270, True),
    (NX1 - 0.24, NY1 - 0.24, F_ALT, H_EAVE, 0, True),
    # Soft outer rounded shoulder corners where vestibule meets nave (center inside the solid adobe block!)
    (VX1 - 0.14, VY0 - 0.14, F, ceil_z(VY0), 0, False),
    (VX1 - 0.14, VY1 + 0.14, F, ceil_z(VY1), 270, False),
):
    rounded_corner(cx, cy, z0, z1, ang, radius=0.22 if inward else 0.14, segs=4, inward=inward)

# ---------------------------------------------------------------------------------------------------- pitched reed ceiling & dark round vigas
# Closely laid golden-brown reeds (latillas) following the gable slope
quad_face([(VX0, VY0, ceil_z(VY0)), (VX1, VY0, ceil_z(VY0)), (VX1, RIDGE_Y, H_RIDGE), (VX0, RIDGE_Y, H_RIDGE)],
          (0, 0.36, -0.93), REED_T, (238, 224, 198), 1.0, light=0.80)
quad_face([(VX0, RIDGE_Y, H_RIDGE), (VX1, RIDGE_Y, H_RIDGE), (VX1, VY1, ceil_z(VY1)), (VX0, VY1, ceil_z(VY1))],
          (0, -0.36, -0.93), REED_T, (238, 224, 198), 1.0, light=0.80)
quad_face([(NX0, NY0, H_EAVE), (NX1, NY0, H_EAVE), (NX1, RIDGE_Y, H_RIDGE), (NX0, RIDGE_Y, H_RIDGE)],
          (0, 0.36, -0.93), REED_T, (238, 224, 198), 1.0, light=0.80)
quad_face([(NX0, RIDGE_Y, H_RIDGE), (NX1, RIDGE_Y, H_RIDGE), (NX1, NY1, H_EAVE), (NX0, NY1, H_EAVE)],
          (0, -0.36, -0.93), REED_T, (238, 224, 198), 1.0, light=0.80)

# Central dark round ridge beam running full length of the chapel
m.rod((VX0, RIDGE_Y, H_RIDGE - 0.12), (NX1, RIDGE_Y, H_RIDGE - 0.12), 0.13, WOOD_T, TIMBER_DEEP, sides=10)

# Sloping dark round roof rafters (vigas) every ~1.05 m + horizontal tie-beams in nave
for bx in (-0.30, 0.55):
    m.rod((bx, VY0, ceil_z(VY0) - 0.10), (bx, RIDGE_Y, H_RIDGE - 0.12), 0.105, WOOD_T, TIMBER_DEEP, sides=9)
    m.rod((bx, VY1, ceil_z(VY1) - 0.10), (bx, RIDGE_Y, H_RIDGE - 0.12), 0.105, WOOD_T, TIMBER_DEEP, sides=9)
for i, bx in enumerate((1.72, 2.74, 3.76, 4.78, 5.80, 6.80, 7.72)):
    m.rod((bx, NY0, H_EAVE - 0.10), (bx, RIDGE_Y, H_RIDGE - 0.12), 0.115, WOOD_T, TIMBER_DEEP, sides=9)
    m.rod((bx, NY1, H_EAVE - 0.10), (bx, RIDGE_Y, H_RIDGE - 0.12), 0.115, WOOD_T, TIMBER_DEEP, sides=9)
    # Horizontal cross tie-beams on alternating bays with forged iron straps and carved corbels
    if i in (0, 2, 4, 6):
        tz = H_EAVE - 0.16
        m.rod((bx, NY0, tz), (bx, NY1, tz), 0.10, WOOD_T, TIMBER_DEEP, sides=9)
        # Carved wooden wall corbels supporting the tie-beam ends
        m.box((bx - 0.08, NY0, tz - 0.18), (bx + 0.08, NY0 + 0.34, tz - 0.05), WOOD_T, TIMBER_DEEP)
        m.box((bx - 0.08, NY1 - 0.34, tz - 0.18), (bx + 0.08, NY1, tz - 0.05), WOOD_T, TIMBER_DEEP)
        # Forged iron strap band at center with vertical king-post up to ridge
        m.rod((bx, 0.0, tz), (bx, 0.0, H_RIDGE - 0.14), 0.075, WOOD_T, TIMBER_DEEP, sides=8)
        m.box((bx - 0.11, -0.11, tz - 0.11), (bx + 0.11, 0.11, tz + 0.11), PLAIN_T, IRON_COL)

# Solid small ceiling cap just above roof underside
m.solid((VX0, NY0, H_RIDGE), (NX1, NY1, H_RIDGE + 0.15))

# ---------------------------------------------------------------------------------------------------- forged iron candle wall sconces & chandeliers
def wall_sconce(axis, wall_at, u, z, facing):
    """Wrought-iron candle-like wall lamp: backplate, curved scroll arm, iron drip pan, beeswax candle + flame."""
    pt = lambda d, uu, zz: (wall_at + facing * d, uu, zz) if axis == 0 else (uu, wall_at + facing * d, zz)
    # Backplate + wall ring
    lo, hi = ((wall_at, u - 0.05, z - 0.18), (wall_at + facing * 0.025, u + 0.05, z + 0.12)) if axis == 0 else ((u - 0.05, wall_at, z - 0.18), (u + 0.05, wall_at + facing * 0.025, z + 0.12))
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    m.box(lo, hi, PLAIN_T, IRON_COL)
    # Forged scroll arm extending 0.24 m into the room
    m.rod(pt(0.02, u, z - 0.08), pt(0.24, u, z - 0.02), 0.015, PLAIN_T, IRON_COL, sides=6)
    m.rod(pt(0.02, u, z - 0.16), pt(0.16, u, z - 0.05), 0.012, PLAIN_T, IRON_COL, sides=6)
    # Candle cup & tall beeswax pillar
    c = pt(0.24, u, z - 0.02)
    m.rod(c, (c[0], c[1], c[2] + 0.025), 0.068, PLAIN_T, IRON_COL, sides=10, end_radius=0.082)
    candle(c[0], c[1], c[2] + 0.025, height=0.22, r=0.032, holder=False, lit=True)


for sy, fc in ((NY0, 1), (NY1, -1)):
    for sx in (1.58, 3.62, 5.75, 7.55):
        wall_sconce(1, sy, sx, F + 2.38, fc)
# Two sconces flanking the vestibule side walls (just past door swing!)
wall_sconce(1, VY0, 0.36, F + 2.25, 1)
wall_sconce(1, VY1, 0.36, F + 2.25, -1)


def ring_chandelier(cx, cy, z_ring, z_beam, radius=0.62, candles=6):
    """Dark forged-iron hoop chandelier suspended by 4 iron chains from a tie-beam, holding beeswax candles."""
    segs = 14
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        m.rod((cx + math.cos(a0) * radius, cy + math.sin(a0) * radius, z_ring),
              (cx + math.cos(a1) * radius, cy + math.sin(a1) * radius, z_ring),
              0.026, PLAIN_T, IRON_COL, sides=6)
    # Crossbar & 4 suspension rods to ceiling beam
    m.rod((cx - radius, cy, z_ring), (cx + radius, cy, z_ring), 0.018, PLAIN_T, IRON_COL, sides=6)
    m.rod((cx, cy - radius, z_ring), (cx, cy + radius, z_ring), 0.018, PLAIN_T, IRON_COL, sides=6)
    m.rod((cx, cy, z_ring), (cx, cy, z_beam), 0.022, PLAIN_T, IRON_COL, sides=6)
    for i in range(4):
        ang = math.pi * (i * 0.5 + 0.25)
        m.rod((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius, z_ring + 0.02),
              (cx, cy, z_beam - 0.15), 0.011, PLAIN_T, IRON_COL, sides=5)
    for i in range(candles):
        ang = 2 * math.pi * i / candles
        kx, ky = cx + math.cos(ang) * radius, cy + math.sin(ang) * radius
        m.rod((kx, ky, z_ring + 0.02), (kx, ky, z_ring + 0.045), 0.065, PLAIN_T, IRON_COL, sides=8, end_radius=0.078)
        candle(kx, ky, z_ring + 0.045, height=0.20, r=0.030, holder=False, lit=True)


# Suspended cleanly from tie-beams at x = 3.76 and x = 5.80
ring_chandelier(3.76, 0.0, H_EAVE - 1.25, H_EAVE - 0.16, radius=0.60, candles=6)
ring_chandelier(5.80, 0.0, H_EAVE - 1.25, H_EAVE - 0.16, radius=0.52, candles=6)

# ---------------------------------------------------------------------------------------------------- woven textiles (runner rug, wall tapestries)
# Central woven aisle runner — UV rotated 90 deg so border stripes run lengthwise and diamonds are square!
m.face([(-0.18, -0.68, F + 0.006), (STEP_X - 0.06, -0.68, F + 0.006),
        (STEP_X - 0.06, 0.68, F + 0.006), (-0.18, 0.68, F + 0.006)],
       (0, 0, 1), RUNNER_T, (242, 236, 228), uv=[(0, 0), (0, 2.0), (1, 2.0), (1, 0)], light=0.90)
# Sanctuary runner leading from top step straight under the altar
m.face([(DAIS_X + 0.06, -0.68, F_ALT + 0.006), (NX1 - 0.06, -0.68, F_ALT + 0.006),
        (NX1 - 0.06, 0.68, F_ALT + 0.006), (DAIS_X + 0.06, 0.68, F_ALT + 0.006)],
       (0, 0, 1), RUNNER_T, (242, 236, 228), uv=[(0, 0), (0, 1.0), (1, 1.0), (1, 0)], light=0.90)
# Entry mat just inside the double door
quad_face([(-1.02, -0.78, F + 0.005), (-0.28, -0.78, F + 0.005),
           (-0.28, 0.78, F + 0.005), (-1.02, 0.78, F + 0.005)],
          (0, 0, 1), MAT_T, (238, 228, 214), fit=True, light=0.88)


def tapestry(axis, wall_at, u, z_top, width, height, texture, facing):
    """Woven wool blanket hung from a forged iron wall rod (double-sided thin solid cloth, unmirrored UV!)."""
    pt = lambda d, uu, zz: (wall_at + facing * d, uu, zz) if axis == 0 else (uu, wall_at + facing * d, zz)
    m.rod(pt(0.04, u - width / 2 - 0.09, z_top), pt(0.04, u + width / 2 + 0.09, z_top), 0.018, PLAIN_T, IRON_COL, sides=6)
    uv = [(1, 1), (0, 1), (0, 0), (1, 0)] if facing == 1 else [(0, 1), (1, 1), (1, 0), (0, 0)]
    m.face([pt(0.045, u - width / 2, z_top - height), pt(0.045, u + width / 2, z_top - height),
            pt(0.045, u + width / 2, z_top - 0.02), pt(0.045, u - width / 2, z_top - 0.02)],
           (facing, 0, 0) if axis == 0 else (0, facing, 0), texture, (245, 240, 232),
           uv=uv, light=0.88)
    # Backing face against wall so nothing is ever one-sided
    m.face([pt(0.032, u + width / 2, z_top - height), pt(0.032, u - width / 2, z_top - height),
            pt(0.032, u - width / 2, z_top - 0.02), pt(0.032, u + width / 2, z_top - 0.02)],
           (-facing, 0, 0) if axis == 0 else (0, -facing, 0), WOOD_T, TIMBER_DEEP,
           uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.72)


# Two woven Southwest tapestries flanking the sanctuary nave walls
tapestry(1, NY0, 6.72, F_ALT + 2.55, 1.18, 1.48, TAP_1, 1)
tapestry(1, NY1, 6.72, F_ALT + 2.55, 1.18, 1.48, TAP_2, -1)

# Vestibule notice board (north wall) & small framed mission desert cross painting (south wall, unmirrored!)
m.box((-0.68, VY1 - 0.04, F + 1.24), (0.04, VY1, F + 2.18), WOOD_T, TIMBER_DEEP)
m.face([(-0.62, VY1 - 0.045, F + 1.30), (-0.02, VY1 - 0.045, F + 1.30),
        (-0.02, VY1 - 0.045, F + 2.12), (-0.62, VY1 - 0.045, F + 2.12)],
       (0, -1, 0), NOTICE_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.95)

m.box((-0.62, VY0, F + 1.36), (-0.06, VY0 + 0.04, F + 2.08), WOOD_T, TIMBER_DEEP)
m.face([(-0.56, VY0 + 0.045, F + 1.42), (-0.12, VY0 + 0.045, F + 1.42),
        (-0.12, VY0 + 0.045, F + 2.02), (-0.56, VY0 + 0.045, F + 2.02)],
       (0, 1, 0), ICON_T, (255, 255, 255), uv=[(1, 1), (0, 1), (0, 0), (1, 0)], light=0.92)

shell.mesh.make()

# ---------------------------------------------------------------------------------------------------- real high gable windows & double doors
sets.glass(p)
win_frames = sets.Set(p, 'window_frames', (0, 0, 0), 270, 1)
win_glass = sets.Set(p, 'window_panes', (0, 0, 0), 270, 2)

for gx, tint in ((WIN_W_GLASS, (218, 224, 220)), (WIN_E_GLASS, (242, 222, 180))):
    wf = win_frames.mesh
    # Outer dark timber frame + cross mullions matching 2x3 panes of ros_thwin1
    wf.box((gx - 0.04, WIN_Y0, WIN_Z0), (gx + 0.04, WIN_Y1, WIN_Z0 + 0.05), WOOD_T, TIMBER_DEEP)
    wf.box((gx - 0.04, WIN_Y0, WIN_Z1 - 0.05), (gx + 0.04, WIN_Y1, WIN_Z1), WOOD_T, TIMBER_DEEP)
    wf.box((gx - 0.04, WIN_Y0, WIN_Z0), (gx + 0.04, WIN_Y0 + 0.05, WIN_Z1), WOOD_T, TIMBER_DEEP)
    wf.box((gx - 0.04, WIN_Y1 - 0.05, WIN_Z0), (gx + 0.04, WIN_Y1, WIN_Z1), WOOD_T, TIMBER_DEEP)
    ym = (WIN_Y0 + WIN_Y1) / 2
    wf.box((gx - 0.03, ym - 0.02, WIN_Z0), (gx + 0.03, ym + 0.02, WIN_Z1), WOOD_T, TIMBER_DEEP)
    for frac in (1 / 3, 2 / 3):
        mz = WIN_Z0 + (WIN_Z1 - WIN_Z0) * frac
        wf.box((gx - 0.03, WIN_Y0, mz - 0.02), (gx + 0.03, WIN_Y1, mz + 0.02), WOOD_T, TIMBER_DEEP)
    win_glass.mesh.face([(gx, WIN_Y0, WIN_Z0), (gx, WIN_Y1, WIN_Z0), (gx, WIN_Y1, WIN_Z1), (gx, WIN_Y0, WIN_Z1)],
                        (1 if gx < 0 else -1, 0, 0), 'a51_glass', tint,
                        uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    win_glass.mesh.solid((gx - 0.02, WIN_Y0, WIN_Z0), (gx + 0.02, WIN_Y1, WIN_Z1))

win_frames.mesh.make()
win_glass.mesh.make(glass=True)

# Twin swinging dark plank chapel doors (0.95 x 2.10 m each -> 1.90 m total clear double door!)
# Hinged on outer jambs with a 1 cm center gap so leaves never touch when closed and swing 108° both ways!
door_s = p.door('dark', (DOOR_HINGE_X, DOOR_LEAF_Y0, -7.11), 90)
door_n = p.door('dark', (DOOR_HINGE_X, DOOR_LEAF_Y1, -7.11), 270)

# ---------------------------------------------------------------------------------------------------- cut des_adobech
# Hollow out the vestibule + main nave + both real high windows + front doorway cleanly!
parts = []
vis_holes = [
    # Front doorway (keep the arched fanlight ros_thwin1 intact above -5.031!)
    ((DOOR_X_OUT - 0.06, DOOR_Y0 + 0.005, DOOR_Z0 - 0.01), (VX0 + 0.02, DOOR_Y1 - 0.005, DOOR_Z1)),
    # West high window
    ((DOOR_X_OUT - 0.06, WIN_Y0 + 0.004, WIN_Z0 + 0.004), (VX0 + 0.02, WIN_Y1 - 0.004, WIN_Z1 - 0.004)),
    # East high window
    ((NX1 - 0.02, WIN_Y0 + 0.004, WIN_Z0 + 0.004), (9.10, WIN_Y1 - 0.004, WIN_Z1 - 0.004)),
]
col_holes = [
    ((DOOR_X_OUT - 0.20, DOOR_Y0 + 0.01, DOOR_Z0 - 0.05), (VX0 + 0.04, DOOR_Y1 - 0.01, DOOR_Z1 + 0.01)),
    ((DOOR_X_OUT - 0.20, WIN_Y0, WIN_Z0), (VX0 + 0.04, WIN_Y1, WIN_Z1)),
    ((NX1 - 0.04, WIN_Y0, WIN_Z0), (9.15, WIN_Y1, WIN_Z1)),
]
ROOM_VEST = ((VX0 - 0.02, VY0 - 0.02, -7.15), (VX1 + 0.02, VY1 + 0.02, -2.14))
ROOM_NAVE = ((NX0 - 0.02, NY0 - 0.02, -7.15), (NX1 + 0.02, NY1 + 0.02, -2.14))

for q in B.parts:
    q = cut.part(q, *ROOM_VEST, **p.in_building(B))
    q = cut.part(q, *ROOM_NAVE, **p.in_building(B))
    for lo, hi in vis_holes:
        q = cut.part(q, lo, hi, **p.in_building(B))
    parts.append(q)

# Add thick adobe cut-edge frames for the front doorway and both windows using des_adobech's own texture!
parts.append(cut.frame((DOOR_X_OUT, DOOR_Y0, DOOR_Z0 - 0.06), (DOOR_X_REC, DOOR_Y1, DOOR_Z1), 0, 'des_adobewall3', uv=0.25))
parts.append(cut.frame((DOOR_X_OUT, WIN_Y0, WIN_Z0), (VX0, WIN_Y1, WIN_Z1), 0, 'des_adobewall3', uv=0.25))
parts.append(cut.frame((NX1, WIN_Y0, WIN_Z0), (9.055, WIN_Y1, WIN_Z1), 0, 'des_adobewall3', uv=0.25))

solid = cut.collision(B.collision, *ROOM_VEST, **p.in_building(B))
solid = cut.collision(solid, *ROOM_NAVE, **p.in_building(B))
for lo, hi in col_holes:
    solid = cut.collision(solid, lo, hi, **p.in_building(B))

p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- chapel furniture & sanctuary
furn = sets.Set(p, 'chapel_furniture', (0, 0, 0), 270, 10)
fm = furn.mesh


def pew(cx, cy, length=1.44):
    """Carved dark timber mission pew facing EAST (+x). Seat at real 0.43 m height, backrest slanted west."""
    hw = length / 2
    # Two shaped side legs / scrolled end panels
    for sy in (cy - hw, cy + hw - 0.06):
        fm.box((cx - 0.28, sy, F), (cx + 0.24, sy + 0.06, F + 0.46), WOOD_T, TIMBER_DEEP)
        fm.box((cx - 0.30, sy, F + 0.46), (cx - 0.14, sy + 0.06, F + 0.88), WOOD_T, TIMBER_DEEP)
        fm.box((cx - 0.26, sy, F + 0.88), (cx - 0.16, sy + 0.06, F + 0.94), WOOD_T, TIMBER_COL)
        fm.box((cx - 0.14, sy, F + 0.46), (cx + 0.22, sy + 0.06, F + 0.62), WOOD_T, TIMBER_DEEP)
    # Thick plank seat
    fm.box((cx - 0.20, cy - hw + 0.06, F + 0.39), (cx + 0.23, cy + hw - 0.06, F + 0.44), WOOD_T, TIMBER_COL)
    # Slanted backrest planks + top rail
    fm.box((cx - 0.26, cy - hw + 0.06, F + 0.56), (cx - 0.20, cy + hw - 0.06, F + 0.86), WOOD_T, TIMBER_COL)
    fm.box((cx - 0.27, cy - hw + 0.06, F + 0.86), (cx - 0.18, cy + hw - 0.06, F + 0.92), WOOD_T, TIMBER_DEEP)
    # Low padded kneeling rail behind pew (west side, deep oxblood cloth)
    fm.box((cx - 0.40, cy - hw + 0.08, F + 0.09), (cx - 0.31, cy + hw - 0.08, F + 0.14), PLAIN_T, (64, 22, 18))
    # Rear hymnal bookrack on back of backrest with dark burgundy 1992 hymnals
    fm.box((cx - 0.32, cy - hw + 0.12, F + 0.56), (cx - 0.26, cy + hw - 0.12, F + 0.60), WOOD_T, TIMBER_DEEP)
    for hy in (-0.38, 0.26):
        fm.box((cx - 0.315, cy + hy - 0.08, F + 0.60), (cx - 0.272, cy + hy + 0.08, F + 0.75), PLAIN_T, (62, 18, 16))
        fm.box((cx - 0.31, cy + hy - 0.075, F + 0.75), (cx - 0.276, cy + hy + 0.075, F + 0.76), PLAIN_T, (232, 220, 194))
    fm.solid((cx - 0.32, cy - hw, F), (cx + 0.24, cy + hw, F + 0.92))


# 3 spacious rows of pews: 0.72 m clear floor gap between every row, 2.12 m wide central aisle!
PEW_XS = (1.88, 3.16, 4.44)
PEW_YS = (-1.78, 1.78)
for px in PEW_XS:
    for py in PEW_YS:
        pew(px, py)

# Low forged-iron & dark-timber communion rail framing the sanctuary step (wide 2.10 m central opening!)
for y0, y1 in ((NY0 + 0.04, -1.06), (1.06, NY1 - 0.04)):
    fm.box((DAIS_X - 0.02, y0, F_ALT + 0.68), (DAIS_X + 0.14, y1, F_ALT + 0.74), WOOD_T, TIMBER_COL)
    fm.box((DAIS_X + 0.02, y0, F_ALT), (DAIS_X + 0.10, y1, F_ALT + 0.05), PLAIN_T, IRON_COL)
    for by in np.linspace(y0 + 0.10, y1 - 0.10, 6):
        fm.rod((DAIS_X + 0.06, float(by), F_ALT + 0.05), (DAIS_X + 0.06, float(by), F_ALT + 0.68), 0.016, PLAIN_T, IRON_COL, sides=6)
    fm.solid((DAIS_X - 0.02, y0, F_ALT), (DAIS_X + 0.14, y1, F_ALT + 0.74))

# Adobe-and-mesquite Altar Table (centered on dais, facing pews!)
AX, AY = 7.30, 0.0
fm.box((AX - 0.38, AY - 0.94, F_ALT), (AX + 0.38, AY + 0.94, F_ALT + 0.88), PLASTER_T, ADOBE_COL, solid=True)
# Dark inset front panel echoing thick desert adobe
fm.box((AX - 0.39, AY - 0.68, F_ALT + 0.16), (AX - 0.37, AY + 0.68, F_ALT + 0.72), PLASTER_T, ADOBE_DARK)
# Thick dark mesquite mensa tabletop
fm.box((AX - 0.46, AY - 1.04, F_ALT + 0.88), (AX + 0.46, AY + 1.04, F_ALT + 0.95), WOOD_T, TIMBER_COL, solid=True)
# Draped woven linen altar cloth across top and solid two-sided front drape (no one-sided back!)
fm.box((AX - 0.465, AY - 0.96, F_ALT + 0.950), (AX + 0.465, AY + 0.96, F_ALT + 0.962), PLAIN_T, (232, 218, 194))
fm.box((AX - 0.472, AY - 0.96, F_ALT + 0.48), (AX - 0.456, AY + 0.96, F_ALT + 0.958), PLAIN_T, (232, 218, 194))
fm.face([(AX - 0.476, AY + 0.96, F_ALT + 0.48), (AX - 0.476, AY - 0.96, F_ALT + 0.48),
         (AX - 0.476, AY - 0.96, F_ALT + 0.958), (AX - 0.476, AY + 0.96, F_ALT + 0.958)],
        (-1, 0, 0), CLOTH_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=0.92)

# Two tall brass candlesticks with glowing cream candles flanking the altar
for cy_c in (-0.72, 0.72):
    fm.rod((AX + 0.10, cy_c, F_ALT + 0.955), (AX + 0.10, cy_c, F_ALT + 0.99), 0.088, PLAIN_T, BRASS_COL, sides=10, end_radius=0.05)
    fm.rod((AX + 0.10, cy_c, F_ALT + 0.99), (AX + 0.10, cy_c, F_ALT + 1.24), 0.022, PLAIN_T, BRASS_COL, sides=8)
    fm.rod((AX + 0.10, cy_c, F_ALT + 1.24), (AX + 0.10, cy_c, F_ALT + 1.27), 0.068, PLAIN_T, BRASS_COL, sides=10, end_radius=0.075)
    fm.rod((AX + 0.10, cy_c, F_ALT + 1.27), (AX + 0.10, cy_c, F_ALT + 1.49), 0.028, PLAIN_T, WAX_COL, sides=8)
    fm.rod((AX + 0.10, cy_c, F_ALT + 1.49), (AX + 0.10, cy_c, F_ALT + 1.54), 0.012, PLAIN_T, FLAME_COL, sides=6, end_radius=0.002)

# Open leather missal/Bible resting on tilted wooden stand on the altar
fm.box((AX - 0.16, -0.22, F_ALT + 0.955), (AX + 0.08, 0.22, F_ALT + 1.00), WOOD_T, TIMBER_DEEP)
fm.box((AX - 0.14, -0.20, F_ALT + 1.00), (AX + 0.06, 0.20, F_ALT + 1.04), PLAIN_T, (112, 38, 32))
fm.box((AX - 0.12, -0.18, F_ALT + 1.04), (AX + 0.04, -0.01, F_ALT + 1.055), PLAIN_T, (240, 232, 210))
fm.box((AX - 0.12, 0.01, F_ALT + 1.04), (AX + 0.04, 0.18, F_ALT + 1.055), PLAIN_T, (240, 232, 210))

# Simple carved wooden Ambo / Lectern on the south side of the sanctuary dais
LX, LY = 6.42, -1.78
fm.box((LX - 0.22, LY - 0.24, F_ALT), (LX + 0.22, LY + 0.24, F_ALT + 0.08), WOOD_T, TIMBER_DEEP, solid=True)
fm.box((LX - 0.14, LY - 0.16, F_ALT + 0.08), (LX + 0.14, LY + 0.16, F_ALT + 1.04), WOOD_T, TIMBER_COL, solid=True)
fm.box((LX - 0.24, LY - 0.30, F_ALT + 1.04), (LX + 0.20, LY + 0.30, F_ALT + 1.12), WOOD_T, TIMBER_COL)
fm.box((LX - 0.16, LY - 0.19, F_ALT + 1.12), (LX + 0.10, LY + 0.19, F_ALT + 1.155), PLAIN_T, (112, 38, 32))
fm.box((LX - 0.14, LY - 0.17, F_ALT + 1.155), (LX + 0.08, LY + 0.17, F_ALT + 1.17), PLAIN_T, (240, 232, 210))

# Large standing wrought-iron & terracotta flower urn on north side of sanctuary
for ux, uy in ((6.58, 1.92), (7.65, -2.02)):
    fm.rod((ux, uy, F_ALT), (ux, uy, F_ALT + 0.24), 0.14, PLAIN_T, CLAY_POT, sides=10, end_radius=0.22)
    fm.rod((ux, uy, F_ALT + 0.24), (ux, uy, F_ALT + 0.56), 0.22, PLAIN_T, CLAY_POT, sides=10, end_radius=0.14)
    fm.rod((ux, uy, F_ALT + 0.56), (ux, uy, F_ALT + 0.64), 0.16, PLAIN_T, CLAY_POT, sides=10, end_radius=0.19)
    fm.rod((ux, uy, F_ALT + 0.62), (ux, uy, F_ALT + 0.86), 0.10, PLAIN_T, SAGE_COL, sides=8, end_radius=0.16)
    fm.solid((ux - 0.22, uy - 0.22, F_ALT), (ux + 0.22, uy + 0.22, F_ALT + 0.66))

# Forged wrought-iron tiered Votive Candle Stand in the north-east crossing (x = 5.18, y = 2.28)
VX, VY = 5.16, 2.30
fm.box((VX - 0.38, VY - 0.22, F), (VX - 0.33, VY + 0.22, F + 0.06), PLAIN_T, IRON_COL)
fm.box((VX + 0.33, VY - 0.22, F), (VX + 0.38, VY + 0.22, F + 0.06), PLAIN_T, IRON_COL)
fm.rod((VX - 0.35, VY, F + 0.04), (VX - 0.35, VY, F + 0.84), 0.022, PLAIN_T, IRON_COL, sides=6)
fm.rod((VX + 0.35, VY, F + 0.04), (VX + 0.35, VY, F + 0.84), 0.022, PLAIN_T, IRON_COL, sides=6)
for tz, ty_off in ((0.76, -0.10), (0.89, 0.02), (1.02, 0.14)):
    fm.box((VX - 0.42, VY + ty_off - 0.08, F + tz), (VX + 0.42, VY + ty_off + 0.08, F + tz + 0.03), PLAIN_T, IRON_COL)
    for k, kx in enumerate(np.linspace(VX - 0.34, VX + 0.34, 6)):
        fm.rod((float(kx), VY + ty_off, F + tz + 0.03), (float(kx), VY + ty_off, F + tz + 0.11), 0.032, PLAIN_T, WAX_COL, sides=7)
        if (k + int(tz * 10)) % 3 != 0:
            fm.rod((float(kx), VY + ty_off, F + tz + 0.11), (float(kx), VY + ty_off, F + tz + 0.145), 0.011, PLAIN_T, FLAME_COL, sides=5, end_radius=0.002)
fm.solid((VX - 0.44, VY - 0.24, F), (VX + 0.44, VY + 0.24, F + 1.06))

# Small carved timber donation / offering box on south-east crossing wall
BX, BY = 5.18, -2.36
fm.box((BX - 0.22, BY - 0.20, F), (BX + 0.22, BY + 0.20, F + 0.88), WOOD_T, TIMBER_DEEP, solid=True)
fm.box((BX - 0.24, BY - 0.22, F + 0.88), (BX + 0.24, BY + 0.22, F + 0.94), WOOD_T, TIMBER_COL)
fm.box((BX - 0.09, BY - 0.015, F + 0.94), (BX + 0.09, BY + 0.015, F + 0.95), PLAIN_T, IRON_COL)

# Vestibule: Holy Water Font (south side, well clear of narrowed wall & swinging door!)
FX_H, FY_H = 0.08, -1.36
fm.rod((FX_H, FY_H, F), (FX_H, FY_H, F + 0.12), 0.20, PLAIN_T, STONE_COL, sides=10, end_radius=0.14)
fm.rod((FX_H, FY_H, F + 0.12), (FX_H, FY_H, F + 0.72), 0.095, PLAIN_T, STONE_COL, sides=10, end_radius=0.11)
fm.rod((FX_H, FY_H, F + 0.72), (FX_H, FY_H, F + 0.88), 0.12, PLAIN_T, STONE_COL, sides=12, end_radius=0.25)
fm.rod((FX_H, FY_H, F + 0.88), (FX_H, FY_H, F + 0.90), 0.20, PLAIN_T, WATER_COL, sides=12)
fm.solid((FX_H - 0.24, FY_H - 0.24, F), (FX_H + 0.24, FY_H + 0.24, F + 0.90))

# Vestibule: small parish bulletin table (north side, clear of narrowed wall & swinging door!)
TX_V, TY_V = 0.12, 1.40
fm.box((TX_V - 0.42, TY_V - 0.24, F + 0.70), (TX_V + 0.42, TY_V + 0.24, F + 0.75), WOOD_T, TIMBER_COL)
for lx in (TX_V - 0.36, TX_V + 0.30):
    for ly in (TY_V - 0.18, TY_V + 0.12):
        fm.box((lx, ly, F), (lx + 0.06, ly + 0.06, F + 0.70), WOOD_T, TIMBER_DEEP)
# Stacked printed parish bulletins
for s_i in range(3):
    fm.box((TX_V - 0.26 + s_i * 0.01, TY_V - 0.12, F + 0.75 + s_i * 0.018),
           (TX_V + 0.02 + s_i * 0.01, TY_V + 0.10, F + 0.766 + s_i * 0.018),
           PLAIN_T, (238, 228, 206))
# Small clay offering dish
fm.rod((TX_V + 0.22, TY_V, F + 0.75), (TX_V + 0.22, TY_V, F + 0.80), 0.08, PLAIN_T, CLAY_POT, sides=10, end_radius=0.105)
fm.solid((TX_V - 0.42, TY_V - 0.24, F), (TX_V + 0.42, TY_V + 0.24, F + 0.76))

# Vestibule: terracotta water jar on the floor next to the font
fm.rod((0.64, -1.42, F), (0.64, -1.42, F + 0.30), 0.12, PLAIN_T, CLAY_POT, sides=10, end_radius=0.18)
fm.rod((0.64, -1.42, F + 0.30), (0.64, -1.42, F + 0.56), 0.18, PLAIN_T, CLAY_POT, sides=10, end_radius=0.09)
fm.rod((0.64, -1.42, F + 0.56), (0.64, -1.42, F + 0.64), 0.10, PLAIN_T, CLAY_POT, sides=10, end_radius=0.13)
fm.solid((0.46, -1.60, F), (0.82, -1.24, F + 0.64))

furn.mesh.make()

# ---------------------------------------------------------------------------------------------------- indoor zone & moving people (life.Home)
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(VX0, NY0, F - 0.3), *local(NX1, NY1, H_RIDGE + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
# Quiet chapel: NO music, NO static [Crowd.], NO seller/till!
p.ini = '''[Indoor.AdobeBarrancas]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

h = life.Home(p, radius=48)
# Waypoints (clear 2.12 m central aisle + 0.72 m row gaps between pews!)
# Note: in GTA SA's seated animations, stand() is 0.51 m IN FRONT of (east of) a seat facing east (1, 0).
h.point('street', -3.40, DOOR_C, -7.12)
h.point('vestibule', 0.25, DOOR_C, F)
h.point('aisle_1', 2.48, 0.0, F)
h.point('aisle_2', 3.76, 0.0, F)
h.point('row_n2', 3.76, 1.50, F)
h.point('crossing', 5.16, 0.0, F)
h.point('row_s3', 5.16, -1.50, F)
h.point('row_n3', 5.16, 1.50, F)
h.point('font_pt', 0.08, -0.78, F)
h.point('votive_pt', 5.16, 1.48, F)
h.point('dais_mid', 6.32, 0.0, F_ALT)
h.point('altar_pt', 6.52, -0.45, F_ALT)
h.point('lectern_pt', 6.32, -1.18, F_ALT)

h.link('street', 'vestibule', 'aisle_1', 'aisle_2', 'crossing', 'dais_mid')
h.link('aisle_2', 'row_n2')
h.link('crossing', 'row_s3')
h.link('crossing', 'row_n3')
h.link('vestibule', 'font_pt')
h.link('crossing', 'votive_pt')
h.link('dais_mid', 'altar_pt')
h.link('dais_mid', 'lectern_pt')

# Spots where people pause, pray, sit on pews, tend the altar, read at the lectern, or light votive candles
# Pew seat top height is F + 0.44; 'sit' and 'at_table' animations fit a 0.37 m seat -> up = +0.07
# With look = (1, 0), stand point is 0.51 m east of the seat center (right in the clear gap in front of the pew!).
h.spot('altar', 'altar_pt', (6.52, -0.45), (1, 0), 'look', F_ALT)
h.spot('lectern', 'lectern_pt', (6.32, -1.18), (-1, 0), 'stand', F_ALT)
h.spot('votive', 'votive_pt', (5.16, 1.50), (0, 1), 'look', F)
h.spot('font', 'font_pt', (0.08, -0.82), (0, -1), 'look', F)
h.spot('pew_n2', 'row_n2', (3.16, 1.50), (1, 0), 'sit', F, up=0.07)
h.spot('pew_s3', 'row_s3', (4.44, -1.50), (1, 0), 'at_table', F, up=0.07)
h.spot('pew_n3', 'row_n3', (4.44, 1.50), (1, 0), 'at_table', F, up=0.07)

# Out-of-sight away points around the west street flank behind the bell towers (clear of poles/walls!)
h.away(-4.20, -10.50, -7.12)
h.away(-4.20, 10.50, -7.12)

# Three Las Barrancas locals with varied daily visits (never all doing the same single spot or action!)
# 128 DNMYLC (desert man / caretaker), 129 DNFOLC1 (older desert woman), 130 DNFOLC2 (older desert woman)
h.person(128, 'man', {0: 'out', 6: 'altar', 8: ('altar', 'lectern', 'votive'), 12: 'out', 15: ('votive', 'altar'), 18: ('lectern', 'altar'), 21: 'out'})
h.person(129, 'woman', {0: 'out', 7: 'pew_n2', 9: ('pew_n2', 'votive'), 11: 'out', 16: 'pew_s3', 19: ('pew_s3', 'votive'), 20: 'out'})
h.person(130, 'woman', {0: 'out', 9: 'pew_n3', 11: 'font', 13: 'out', 17: ('pew_n3', 'font'), 20: 'out'})

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-4.0, DOOR_C, -6.7)
# Door opening registered at the actual clear opening inside our timber jamb casings (3 cm overlap on left/right/top!)
p.opening((DOOR_X_OUT, DOOR_LEAF_Y0 + 0.03, DOOR_Z0), (VX0, DOOR_LEAF_Y1 - 0.03, DOOR_Z1 - 0.01), axis=0)
p.opening((DOOR_X_OUT, WIN_Y0, WIN_Z0), (VX0, WIN_Y1, WIN_Z1), axis=0)
p.opening((NX1, WIN_Y0, WIN_Z0), (9.055, WIN_Y1, WIN_Z1), axis=0)
p.explain('ros_thwin1',
          'the carved arched fanlight transom above the front double door stays intact as an ornamental detail; both gable windows are real cut-through windows')

p.goals = {name: local(x, y, z + 0.25) for name, (x, y, z) in {
    'front entrance inside': (0.20, DOOR_C, F),
    'holy water font': (0.08, -0.78, F),
    'parish bulletin table': (0.12, 0.85, F),
    'center aisle': (3.22, 0.0, F),
    'votive candles': (5.16, 1.48, F),
    'offering box': (5.18, -1.65, F),
    'sanctuary dais': (6.32, 0.0, F_ALT),
    'altar': (6.52, -0.45, F_ALT),
    'lectern': (6.32, -1.18, F_ALT),
}.items()}

EYES = [local(*q) for q in (
    (0.25, 0.0, F + 1.65),
    (2.10, 0.0, F + 1.65),
    (3.60, 0.0, F + 1.65),
    (5.15, 0.0, F + 1.65),
    (6.40, 0.0, F_ALT + 1.65),
    (1.20, -1.10, F + 1.65),
    (1.20, 1.10, F + 1.65),
    (5.15, 1.55, F + 1.65),
    (5.15, -1.55, F + 1.65),
    (6.40, -1.30, F_ALT + 1.65),
    (6.40, 1.30, F_ALT + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-13.5, -0.05, -4.6), (-1.2, -0.05, -3.5), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((3.55, -0.08, 12.2), (3.55, 0.0, F), (1280, 800), 50, cut=B.position[2] - 3.30)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-0.65, -0.35, F + 1.68), (7.30, 0.10, F_ALT + 1.45), (1280, 800), 78)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((6.85, 1.55, F_ALT + 1.72), (0.60, -0.45, F + 1.35), (1280, 800), 78)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    altar_view = look((4.65, -1.35, F + 1.62), (7.75, 0.10, F_ALT + 1.45), (1280, 800), 72)
    altar_view.save(os.path.join(folder, 'altar.png'))
    vest_view = look((2.20, 0.90, F + 1.65), (-0.40, -0.65, F + 1.35), (1280, 800), 74)
    vest_view.save(os.path.join(folder, 'vestibule.png'))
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
