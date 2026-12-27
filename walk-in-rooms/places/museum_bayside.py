"""Bayside Maritime Museum: a small volunteer-run ship museum in the south half of preshoosbig02_sfn (-2592, 2361).

An old two-storey Bayside house whose south ground-floor apartment has been turned into a quiet coastal museum (1992):
- Single-colour dark slate-navy plaster walls from floor to ceiling, crisp white skirting and cornice
- Matte white plaster ceiling crossed by heavy white-painted wooden beams and flush brass-and-opal lanterns
- Wide weathered old oak floorboards
- Two connected galleries joined by a wide 2.8 m cased archway (front Entry & Chart Room + south Whale & Ship Gallery)
- Floor-to-ceiling bathymetric nautical charts lit by antique brass picture lamps
- Volunteer's oak reception desk with a mahogany donation box (no till), guestbook, brochures, and banker's lamp
- Large 8-spoke mahogany ship's wheel on an oak binnacle pedestal
- Dramatic curved finback whale jawbone arch cradled on iron stanchions on a low plinth
- Glass display cases on turned oak legs holding a 3-masted schooner, a steam tugboat, seashells, a half-hull model,
  and salvaged ship instruments (sextant, pulley block, lantern, glass net float, hemp rope)
- All 8 painted windows and both doors (west porch front door + east back door) cut real to match the outside
- One retired volunteer guide walking visitors around the museum, plus three visitors on staggered day schedules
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

p = Place('MuseumBayside', 'preshoosbig02_sfn', (-2592, 2361), 101920, shared=True)
B = p.building

# preshoosbig02_sfn's outer walls are twisted -0.6302 deg inside its own DFF mesh.
# Build an exact orthonormal house-aligned frame (u = W->E across house, v = S->N along house, z = up).
_SW = np.array([-4.469, -11.930])
_NW = np.array([-4.203, 12.062])
_SE = np.array([7.531, -12.062])
_NE = np.array([7.797, 11.930])
_ang_rad = math.atan2(_SE[1] - _SW[1], _SE[0] - _SW[0])
HOUSE_ANGLE = math.degrees(_ang_rad)
_c, _s = math.cos(_ang_rad), math.sin(_ang_rad)
H_ROWS = np.array([[_c, _s, 0.0], [-_s, _c, 0.0], [0.0, 0.0, 1.0]])
_mid_xy = (_SW + _NW + _SE + _NE) / 4.0
H_ORIGIN = np.array([_mid_xy[0], _mid_xy[1], 0.0])


def to_b(u, v, z):
    """House-aligned (u, v, z) -> preshoosbig02_sfn local (x, y, z)."""
    return H_ORIGIN + np.array([u, v, z]) @ H_ROWS


def to_w(u, v, z):
    """House-aligned (u, v, z) -> world (x, y, z)."""
    return p.world(to_b(u, v, z))[0]


def make_set(name, u, v, facing=270, seed=0, z=None):
    """Create a sets.Set aligned to the house frame. facing=270 aligns set (x,y,z) with house (u,v,z)."""
    return sets.Set(p, name, to_b(u, v, F if z is None else z), facing + HOUSE_ANGLE, seed)


# Room bounds in house-aligned (u, v, z): full south half of the duplex
# Outer walls: u = -6.00 (west/porch), u = +6.00 (east/back), v = -12.00 (south), v = 0.00 (party wall)
# Ground floor porch deck: z = -5.211; land_sfn20 max under south half: -5.280 -> F = -5.15 gives >= 6 cm above porch & >= 13 cm above ground!
F = -5.15
H = -2.18                                 # ceiling height 2.97 m above F (just under upstairs wall base at -2.180)
U0, U1 = -5.78, 5.78                      # inner faces: 11.56 m wide
V0, V1 = -11.78, -0.22                    # inner faces: 11.56 m long
PART_V = -5.70                            # interior partition wall dividing Chart Room (north) & Whale Gallery (south)
PART_T = 0.10                             # half-thickness of partition wall
ARCH_U0, ARCH_U1, ARCH_H = -2.50, 0.30, F + 2.42   # wide 2.80 m open cased archway

# Exact painted door & window openings measured from preshoosbig02_sfn textures (house-aligned u, v, z)
DOOR_W_RAW = (-4.582, -3.028, -5.211, -2.344)       # sl_presdoor01 (1.554 x 2.867)
DOOR_W_C = -3.805
DOOR_W = (DOOR_W_C - 0.445, DOOR_W_C + 0.445, F, F + 2.04)   # 0.89 x 2.04 clear opening -> 3 cm / 6 cm overlap for 0.95 x 2.10 'portal'

DOOR_E_RAW = (-2.480, -0.965, -5.336, -2.602)       # sl_presdoor02 (1.515 x 2.734)
DOOR_E_C = -1.722
DOOR_E = (DOOR_E_C - 0.445, DOOR_E_C + 0.445, F, F + 2.04)   # 0.89 x 2.04 clear opening -> 3 cm / 6 cm overlap for 0.95 x 2.10 'panel'

WEST_WINS = (
    (-10.406, -8.896, -4.581, -2.395),
    (-8.163, -6.609, -4.581, -2.395),
    (-2.422, -0.915, -4.524, -2.434),
)
SOUTH_WINS = (
    (-4.634, -3.116, -4.551, -2.405),
    (-2.400, -0.924, -4.551, -2.405),
)
EAST_WINS = (
    (-10.596, -8.993, -4.590, -2.407),
    (-8.237, -6.678, -4.590, -2.407),
    (-4.666, -3.464, -3.930, -2.586),   # small square window (high sill)
)

# ---------------------------------------------------------------------------------------------------- colours & textures
NAVY_WALL = (26, 44, 72)                  # deep slate-navy museum walls in ONE colour
NAVY_DARK = (18, 30, 50)
BEAM_WHITE = (232, 228, 218)              # soft aged white wooden beams
CEIL_WHITE = (224, 220, 210)              # smooth matte warm plaster ceiling
TRIM_WHITE = (220, 216, 206)
EXT_SURROUND = (206, 204, 198)            # softer grey-white to blend with stucco house outside
OAK_RICH = (116, 78, 46)
OAK_MID = (146, 102, 62)
MAHOGANY = (88, 44, 30)
BRASS = (196, 152, 58)
BRASS_DARK = (128, 98, 42)
IRON = (44, 46, 50)
VELVET_NAVY = (22, 36, 62)
BONE_IVORY = (218, 208, 184)
CREAM = (242, 234, 212)
PARCHMENT = (216, 202, 170)
INK = (32, 40, 50)
COPPER = (158, 82, 54)
RED_RING = (156, 46, 40)
CORD_BURGUNDY = (82, 22, 26)


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# 1) Matte dark blue museum plaster wall (single colour with subtle age grain)
_rng = np.random.RandomState(101)
_wall_arr = np.zeros((128, 128, 3), dtype=float)
_wall_arr[:, :] = (242, 244, 248)
_wall_arr += _rng.normal(0, 4.5, (128, 128, 1))
# Soft plaster brush blotches
for _ in range(45):
    cx, cy = _rng.randint(0, 128, 2)
    rx, ry = _rng.randint(8, 26, 2)
    dv = _rng.uniform(-7, 6)
    yy, xx = np.mgrid[:128, :128]
    dx = np.minimum(np.abs(xx - cx), 128 - np.abs(xx - cx))
    dy = np.minimum(np.abs(yy - cy), 128 - np.abs(yy - cy))
    mask = (dx / rx) ** 2 + (dy / ry) ** 2 < 1.0
    _wall_arr[mask] += (dv * (1.0 - (dx[mask] / rx) ** 2 - (dy[mask] / ry) ** 2))[..., None]
PAINT = p.texture('bm_paint', Image.fromarray(np.clip(_wall_arr, 0, 255).astype(np.uint8)), plain=True)

# 2) Wide weathered old oak floorboards (NOT checked!)
_prng = np.random.RandomState(102)
_pw, _ph = 256, 256
_pl = np.zeros((_ph, _pw, 3), dtype=float)
_nb = 6  # 6 wide planks across 256 px (~20-25 cm wide real planks when tiled)
_bw = _pw / _nb
for i in range(_nb):
    x0, x1 = int(round(i * _bw)), int(round((i + 1) * _bw))
    base = np.array([128, 92, 58], float) + _prng.uniform(-16, 16, 3)
    base[1] *= 0.98 + _prng.uniform(-0.04, 0.04)
    _pl[:, x0:x1] = base
    # Longitudinal wood grain streaks
    for gx in range(x0, x1):
        g = _prng.normal(0, 5.5) + 4.0 * math.sin((gx - x0) * 0.45 + i * 1.3)
        _pl[:, gx] += g
    # Subtle fine vertical ripple
    yy = np.arange(_ph)[:, None]
    _pl[:, x0:x1] += (3.5 * np.sin(yy * 0.09 + i * 2.1))[..., None]
    # Butt joint + tiny iron nail heads
    jy = int((i * 97 + 45) % _ph)
    _pl[jy:min(jy + 2, _ph), x0:x1] *= 0.56
    if jy + 7 < _ph:
        for nx in (x0 + 6, x1 - 7):
            _pl[jy + 5:jy + 8, max(x0, nx - 1):min(x1, nx + 2)] *= 0.50
    # Soft plank seam gap
    _pl[:, x0:min(x0 + 2, _pw)] *= 0.48
_pl += _prng.normal(0, 3.2, (_ph, _pw, 1))
PLANKS = p.texture('bm_planks', Image.fromarray(np.clip(_pl, 0, 255).astype(np.uint8)), plain=True)

# 3) Aged white painted timber grain for ceiling beams
_brng = np.random.RandomState(103)
_ba = np.full((128, 128, 3), (234, 230, 220), float)
for y in range(128):
    _ba[y, :] += _brng.normal(0, 2.5) + 2.0 * math.sin(y * 0.25)
_ba += _brng.normal(0, 2.0, (128, 128, 1))
BEAM_T = p.texture('bm_beam', Image.fromarray(np.clip(_ba, 0, 255).astype(np.uint8)), plain=True)

# 4) Rich dark walnut/mahogany wood for cases, desk, wheel
_wrng = np.random.RandomState(104)
_wa = np.full((128, 128, 3), (124, 82, 48), float)
for y in range(128):
    _wa[y, :] += _wrng.normal(0, 4.5) + 5.0 * math.sin(y * 0.28)
_wa += _wrng.normal(0, 2.5, (128, 128, 1))
WOOD_T = p.texture('bm_wood', Image.fromarray(np.clip(_wa, 0, 255).astype(np.uint8)), plain=True)

# 5) Clean woven navy doormat with thin brass-gold inner border
_mat = Image.new('RGB', (128, 128), (34, 48, 68))
_dm = ImageDraw.Draw(_mat)
_dm.rectangle((8, 8, 119, 119), outline=(176, 146, 78), width=4)
_dm.rectangle((18, 18, 109, 109), outline=(56, 76, 102), width=2)
for i in range(0, 128, 4):
    _dm.line((i, 0, i, 127), fill=(30, 42, 60) if i % 8 == 0 else (38, 54, 76))
MAT_T = p.texture('bm_mat', _mat, plain=True)


def make_chart(name, title, subtitle, seed, coast_kind='bay'):
    """Generate a crisp 1024x1024 aged bathymetric nautical chart with real coastal flavor."""
    W, H_px = 1024, 1024
    rng = np.random.RandomState(seed)
    base = np.full((H_px, W, 3), (214, 200, 168), float)
    base += rng.normal(0, 3.6, (H_px, W, 1))
    yy, xx = np.mgrid[:H_px, :W]
    edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H_px - 1 - yy)) / 84.0
    base *= (0.86 + 0.14 * np.clip(edge, 0, 1))[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)

    # Outer & inner chart border with degree ticks
    d.rectangle((20, 20, W - 21, H_px - 21), outline=(48, 42, 34), width=8)
    d.rectangle((40, 40, W - 41, H_px - 41), outline=(68, 60, 48), width=4)
    for t in range(88, W - 80, 56):
        d.line((t, 24, t, 40), fill=(48, 42, 34), width=4)
        d.line((t, H_px - 40, t, H_px - 24), fill=(48, 42, 34), width=4)
        d.line((24, t, 40, t), fill=(48, 42, 34), width=4)
        d.line((W - 40, t, W - 24, t), fill=(48, 42, 34), width=4)

    for g in range(168, W - 80, 172):
        d.line((g, 44, g, H_px - 44), fill=(158, 148, 124), width=2)
        d.line((44, g, W - 44, g), fill=(158, 148, 124), width=2)

    if coast_kind == 'bay':
        sea = [(44, 44), (W - 44, 44), (W - 44, 520), (860, 570), (720, 470), (550, 580),
               (470, 730), (330, 790), (180, 700), (44, 620)]
        shoal = [(44, 44), (W - 44, 44), (W - 44, 460), (830, 500), (710, 410), (530, 510),
                 (430, 660), (320, 710), (190, 630), (44, 556)]
        deep = [(44, 44), (W - 44, 44), (W - 44, 370), (780, 410), (670, 330), (470, 410),
                (340, 550), (190, 520), (44, 430)]
        d.polygon(sea, fill=(152, 176, 180), outline=(52, 64, 62))
        d.polygon(shoal, fill=(168, 190, 192), outline=(92, 118, 120))
        d.polygon(deep, fill=(184, 202, 202), outline=(116, 140, 144))
        d.line(sea[2:], fill=(42, 48, 42), width=6)
        d.polygon([(250, 290), (350, 264), (396, 324), (344, 384), (240, 356)], fill=(208, 188, 150), outline=(48, 42, 34))
        d.text((316, 328), 'PT. REY', font=font(22, 'arialbd'), fill=INK, anchor='mm')
        for k in range(8):
            x0, y0 = 52 + k * 104, 250 + int(44 * math.sin(k * 0.8))
            d.line((x0, y0, x0 + 56, y0 + 16), fill=(148, 48, 40), width=4)
    elif coast_kind == 'coast':
        land = [(W - 44, 44), (W - 44, H_px - 44), (490, H_px - 44), (530, 830), (420, 710),
                (590, 570), (500, 420), (630, 290), (570, 170), (670, 44)]
        shoal = [(44, 44), (620, 44), (510, 176), (570, 296), (440, 424), (524, 576),
                 (364, 710), (464, 836), (430, H_px - 44), (44, H_px - 44)]
        d.polygon(shoal, fill=(154, 178, 182))
        d.polygon(land, fill=(206, 188, 150), outline=(42, 48, 42))
        d.line(land[2:], fill=(42, 48, 42), width=6)
        for cx, cy, r in ((790, 370, 96), (790, 370, 56), (820, 760, 104), (820, 760, 60)):
            d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), outline=(138, 114, 78), width=4)
    else:
        d.rectangle((44, 44, W - 44, H_px - 44), fill=(166, 188, 190))
        w1 = [(44, 44), (420, 44), (350, 184), (224, 276), (190, 416), (44, 464)]
        w2 = [(W - 44, H_px - 44), (604, H_px - 44), (660, 830), (790, 730), (824, 570), (W - 44, 510)]
        d.polygon(w1, fill=(206, 190, 154), outline=(42, 48, 42))
        d.polygon(w2, fill=(206, 190, 154), outline=(42, 48, 42))
        d.line(w1[1:], fill=(42, 48, 42), width=6)
        d.line(w2[1:], fill=(42, 48, 42), width=6)
        for r in range(220, 720, 150):
            d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), outline=(138, 128, 106), width=2)
        d.line((180, 420, 784, 710), fill=(148, 48, 40), width=4)
        d.line((270, 290, 690, 780), fill=(44, 68, 92), width=4)

    for _ in range(42):
        sx, sy = rng.randint(88, W - 88), rng.randint(88, H_px - 88)
        d.text((sx, sy), str(rng.randint(3, 46)), font=font(20, 'arial'), fill=(58, 68, 74), anchor='mm')

    rcx, rcy, rr = (224 if coast_kind != 'bay' else 770), 216, 92
    d.ellipse((rcx - rr, rcy - rr, rcx + rr, rcy + rr), outline=(128, 44, 38), width=4)
    d.ellipse((rcx - rr + 14, rcy - rr + 14, rcx + rr - 14, rcy + rr - 14), outline=(48, 42, 34), width=2)
    for k in range(16):
        ang = k * math.pi / 8
        rad = rr + (16 if k % 4 == 0 else -8 if k % 2 == 0 else -32)
        d.line((rcx, rcy, rcx + math.sin(ang) * rad, rcy - math.cos(ang) * rad),
               fill=(128, 44, 38) if k % 4 == 0 else (48, 42, 34), width=4 if k % 4 == 0 else 2)
    d.text((rcx, rcy - rr - 28), 'N', font=font(28, 'georgiab'), fill=(128, 44, 38), anchor='mm')

    tx0, ty0, tx1, ty1 = (484, 756, 952, 944) if coast_kind != 'coast' else (80, 760, 464, 944)
    d.rectangle((tx0, ty0, tx1, ty1), fill=(224, 212, 182), outline=(48, 42, 34), width=6)
    d.rectangle((tx0 + 10, ty0 + 10, tx1 - 10, ty1 - 10), outline=(132, 102, 58), width=2)
    mx = (tx0 + tx1) / 2
    d.text((mx, ty0 + 56), title, font=font(38, 'georgiab'), fill=INK, anchor='mm')
    d.line((tx0 + 36, ty0 + 92, tx1 - 36, ty0 + 92), fill=(128, 44, 38), width=4)
    d.text((mx, ty0 + 132), subtitle, font=font(24, 'arialbd'), fill=(66, 56, 44), anchor='mm')

    return p.texture(name, im)


CHART_BAY = make_chart('bm_chart_bay', 'BAYSIDE HARBOR', 'Soundings in Fathoms - 1968', 201, 'bay')
CHART_COAST = make_chart('bm_chart_cst', 'WEST COAST', 'Cape to Bayside Strait - 1954', 202, 'coast')
CHART_OCEAN = make_chart('bm_chart_ocn', 'OUTER CHANNEL', 'Tidal Routes & Reefs - 1939', 203, 'ocean')

# Real sepia archival photo of Bayside Lighthouse (lighhouse_sfn at -2381, 2216)
_LH_IMG = pictures.photo((-2462, 2258, 18), (-2381, 2216, 22), size=(512, 256), radius=240, fov=55, old=True, lod=True)
LIGHTHOUSE_PHOTO = p.texture('bm_lh_photo', _LH_IMG)

# Exterior & interior signs
def sign(name, size, bg, texts, border=BRASS, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 30))
        d.rectangle((14, 14, w - 15, h - 15), outline=border, width=1)
    for y, text, tall, col in texts:
        sz = int(tall * h)
        while sz > 8 and d.textlength(text, font=font(sz, face)) > 0.86 * w:
            sz -= 1
        d.text((w / 2, y * h), text, font=font(sz, face), fill=col, anchor='mm')
    return p.texture(name, img)


EXT_SIGN = sign('bm_ext_sign', (512, 128), NAVY_DARK, [
    (0.36, 'BAYSIDE MARITIME', .28, (236, 214, 142)),
    (0.70, 'MUSEUM  -  EST. 1962', .22, CREAM),
])
HOURS_SIGN = sign('bm_hours', (256, 256), CREAM, [
    (0.18, 'WELCOME', .17, NAVY_WALL),
    (0.36, 'Tue - Sun   9 - 5', .11, INK),
    (0.51, 'Monday  Closed', .10, RED_RING),
    (0.68, 'FREE ADMISSION', .10, NAVY_WALL),
    (0.84, 'Volunteer Run', .09, (92, 82, 68)),
], border=NAVY_WALL, face='arialbd')
DONATE_SIGN = sign('bm_donate', (256, 128), MAHOGANY, [
    (0.35, 'DONATIONS', .27, (238, 212, 134)),
    (0.70, 'Keep the lights on', .16, CREAM),
], border=BRASS)
NOTICE_SIGN = sign('bm_notice', (512, 256), (236, 228, 206), [
    (0.16, 'BAYSIDE MUSEUM NOTES', .12, NAVY_WALL),
    (0.36, 'Sat 2 PM: Knot-tying talk', .09, INK),
    (0.52, 'FOUND: One left boot, size 11', .09, RED_RING),
    (0.67, 'near Pier 3. Also one foghorn.', .09, INK),
    (0.83, 'Please stop testing it inside.', .09, NAVY_WALL),
], border=OAK_RICH, face='arialbd')
WHALE_PLAQUE = sign('bm_plq_whale', (512, 128), (48, 38, 26), [
    (0.36, 'FINBACK WHALE JAWBONE', .28, (234, 208, 128)),
    (0.72, 'Bayside Strand, October 1954', .20, CREAM),
], border=BRASS)
WHEEL_PLAQUE = sign('bm_plq_wheel', (512, 128), (48, 38, 26), [
    (0.36, 'SS BAYSIDE QUEEN', .28, (234, 208, 128)),
    (0.72, 'Helm Wheel - Built 1928', .20, CREAM),
], border=BRASS)

# Small neat brass plaque for cases & gallery title
GALLERY_SIGN = sign('bm_gal_sign', (512, 128), NAVY_DARK, [
    (0.50, 'VESSELS & SOUNDINGS  -  1880-1960', .34, (232, 206, 130)),
], border=BRASS)

# ---------------------------------------------------------------------------------------------------- room shell
shell = make_set('walls', 0, 0, 270, 0, z=0)
m = shell.mesh


def flat(u0, v0, u1, v1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall_solid_colour(axis, at, a0, a1, facing, holes=(), sk_col=TRIM_WHITE, co_col=TRIM_WHITE):
    """Single-colour dark blue museum wall from floor to ceiling, with white skirting & cornice only (no wainscot!)."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PAINT, NAVY_WALL, 1.35)
            z = max(z, g1)
    # White skirting board (12 cm) & white crown cornice (9 cm)
    for z0, z1, col, thick in ((F, F + 0.12, sk_col, 0.025), (H - 0.09, H, co_col, 0.032)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                d0, d1 = sorted((at, at + thick * facing))
                low, high = ((d0, u0, z0), (d1, u1, z1)) if axis == 0 else ((u0, d0, z0), (u1, d1, z1))
                m.box(low, high, BEAM_T, col)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.09 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Wide old plank floor + thresholds extending out to outer wall faces so zero seam shows
flat(U0, V0, U1, V1, F, True, PLANKS, 1.45, colour=(228, 214, 194))
flat(-6.02, DOOR_W_RAW[0], U0, DOOR_W_RAW[1], F, True, PLANKS, 1.45, colour=(214, 198, 178))
flat(U1, DOOR_E_RAW[0], 6.02, DOOR_E_RAW[1], F, True, PLANKS, 1.45, colour=(214, 198, 178))
# Floor collision slab
m.solid((U0 - 0.24, V0 - 0.24, F - 0.14), (U1 + 0.24, V1 + 0.22, F))

# Matte white plaster ceiling + prominent WHITE WOODEN CEILING BEAMS
flat(U0, V0, U1, V1, H, False, PAINT, 1.8, light=0.92, colour=CEIL_WHITE)
for bv in (-10.4, -8.7, -7.0, -4.3, -2.9, -1.5):
    m.box((U0, bv - 0.11, H - 0.19), (U1, bv + 0.11, H), BEAM_T, BEAM_WHITE)
# Two subtle north-south tie beams linking the gallery beams
for bu in (-3.8, 3.8):
    m.box((bu - 0.08, V0, H - 0.11), (bu + 0.08, PART_V - PART_T, H), BEAM_T, BEAM_WHITE)
    m.box((bu - 0.08, PART_V + PART_T, H - 0.11), (bu + 0.08, V1, H), BEAM_T, BEAM_WHITE)

west_holes = [(DOOR_W[0], DOOR_W[1], DOOR_W[2], DOOR_W[3])] + [(a, b, z0, z1) for a, b, z0, z1 in WEST_WINS]
south_holes = [(a, b, z0, z1) for a, b, z0, z1 in SOUTH_WINS]
east_holes = [(DOOR_E[0], DOOR_E[1], DOOR_E[2], DOOR_E[3])] + [(a, b, z0, z1) for a, b, z0, z1 in EAST_WINS]

wall_solid_colour(0, U0, V0, V1, 1, west_holes)
wall_solid_colour(1, V0, U0, U1, 1, south_holes)
wall_solid_colour(0, U1, V0, V1, -1, east_holes)
wall_solid_colour(1, V1, U0, U1, -1)

solid_wall(0, U0, V0, V1, -1, west_holes)
solid_wall(1, V0, U0, U1, -1, south_holes)
solid_wall(0, U1, V0, V1, 1, east_holes)
solid_wall(1, V1, U0, U1, 1)

# Interior partition wall at v = PART_V with wide cased 2.80 m archway (open, zero door)
arch_hole = [(ARCH_U0, ARCH_U1, F, ARCH_H)]
wall_solid_colour(1, PART_V - PART_T, U0, U1, -1, arch_hole)
wall_solid_colour(1, PART_V + PART_T, U0, U1, 1, arch_hole)
# Solid jambs & lintel inside the archway reveal
m.box((ARCH_U0 - 0.04, PART_V - PART_T - 0.025, F), (ARCH_U0, PART_V + PART_T + 0.025, ARCH_H + 0.04), BEAM_T, TRIM_WHITE, solid=True)
m.box((ARCH_U1, PART_V - PART_T - 0.025, F), (ARCH_U1 + 0.04, PART_V + PART_T + 0.025, ARCH_H + 0.04), BEAM_T, TRIM_WHITE, solid=True)
m.box((ARCH_U0 - 0.04, PART_V - PART_T - 0.025, ARCH_H), (ARCH_U1 + 0.04, PART_V + PART_T + 0.025, ARCH_H + 0.07), BEAM_T, TRIM_WHITE, solid=True)
# Partition wall collision
m.solid((U0, PART_V - PART_T, F), (ARCH_U0, PART_V + PART_T, H))
m.solid((ARCH_U1, PART_V - PART_T, F), (U1, PART_V + PART_T, H))
m.solid((ARCH_U0, PART_V - PART_T, ARCH_H), (ARCH_U1, PART_V + PART_T, H))

# No exterior step box outside u=6.00 (land_sfn20 outside back door is only 0.21 m below F, under the 0.25 m step limit)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & doors
sets.glass(p)
frames = make_set('windows', 0, 0, 270, 1, z=0)
glass = make_set('panes', 0, 0, 270, 2, z=0)

WIN_FRAME = (82, 54, 38)  # matches the dark brown wooden window frames on preshoosbig02_sfn outside


def build_window(axis, a0, a1, z0, z1, pane_at, inner, into):
    def box(u0, u1, w0, w1, deep=0.036, at=pane_at, col=WIN_FRAME):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, WOOD_T, col)

    # Outer sash frame + center meeting rail + thin mullions
    box(a0, a1, z0, z0 + 0.05)
    box(a0, a1, z1 - 0.05, z1)
    box(a0, a0 + 0.05, z0, z1)
    box(a1 - 0.05, a1, z0, z1)
    mid_z = (z0 + z1) / 2
    box(a0 + 0.04, a1 - 0.04, mid_z - 0.022, mid_z + 0.022, deep=0.028)
    for k in (1, 2):
        mu = a0 + (a1 - a0) * k / 3.0
        box(mu - 0.015, mu + 0.015, z0 + 0.04, z1 - 0.04, deep=0.020)

    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0 + 0.04, z0 + 0.04), pt(a1 - 0.04, z0 + 0.04), pt(a1 - 0.04, z1 - 0.04), pt(a0 + 0.04, z1 - 0.04)]
    normal = (into, 0, 0) if axis == 0 else (0, into, 0)
    glass.mesh.face(q, normal, 'a51_glass', (212, 224, 232), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Full 4-sided white interior reveal jamb liners from glass plane to inner wall (seals every diagonal corner!)
    r0, r1 = sorted((pane_at - 0.015 * into, inner + 0.004 * into))
    # Left & right vertical liners
    for sa in (a0 - 0.025, a1):
        low, high = [0, 0, z0 - 0.025], [0, 0, z1 + 0.025]
        low[axis], high[axis] = r0, r1
        low[1 - axis], high[1 - axis] = sa, sa + 0.025
        frames.mesh.box(low, high, BEAM_T, TRIM_WHITE)
    # Top lintel liner
    low, high = [0, 0, z1], [0, 0, z1 + 0.025]
    low[axis], high[axis] = r0, r1
    low[1 - axis], high[1 - axis] = a0 - 0.025, a1 + 0.025
    frames.mesh.box(low, high, BEAM_T, TRIM_WHITE)
    # White-painted interior wooden windowsill (extends slightly into room)
    low, high = [0, 0, z0 - 0.042], [0, 0, z0 + 0.008]
    low[axis], high[axis] = sorted((pane_at - 0.015 * into, inner + 0.068 * into))
    low[1 - axis], high[1 - axis] = a0 - 0.060, a1 + 0.060
    frames.mesh.box(low, high, BEAM_T, TRIM_WHITE)
    # Interior side & head architrave trim overlapping the navy wall cutout cleanly
    for sa in (a0 - 0.055, a1):
        low, high = [0, 0, z0 - 0.005], [0, 0, z1 + 0.055]
        low[axis], high[axis] = sorted((inner + 0.002 * into, inner + 0.028 * into))
        low[1 - axis], high[1 - axis] = sa, sa + 0.055
        frames.mesh.box(low, high, BEAM_T, TRIM_WHITE)
    low, high = [0, 0, z1], [0, 0, z1 + 0.055]
    low[axis], high[axis] = sorted((inner + 0.002 * into, inner + 0.028 * into))
    low[1 - axis], high[1 - axis] = a0 - 0.055, a1 + 0.055
    frames.mesh.box(low, high, BEAM_T, TRIM_WHITE)


for a, b, z0, z1 in WEST_WINS:
    build_window(0, a, b, z0, z1, -5.94, U0, 1)
for a, b, z0, z1 in SOUTH_WINS:
    build_window(1, a, b, z0, z1, -11.94, V0, 1)
for a, b, z0, z1 in EAST_WINS:
    build_window(0, a, b, z0, z1, 5.94, U1, -1)

# Door surround panels filling exact gap between sl_presdoor01/02 and our 0.89 x 2.04 clear openings (so 0.95 x 2.10 doors overlap >= 3 cm!)
# Flush across outer wall (-6.00..U0 and U1..6.00) with zero slit; slight 2 mm recess on inside face so zero z-fight with navy plaster
frames.mesh.box((-6.00, DOOR_W_RAW[0] - 0.02, DOOR_W_RAW[2]), (U0 - 0.002, DOOR_W[0], DOOR_W_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
frames.mesh.box((-6.00, DOOR_W[1], DOOR_W_RAW[2]), (U0 - 0.002, DOOR_W_RAW[1] + 0.02, DOOR_W_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
frames.mesh.box((-6.00, DOOR_W[0] - 0.01, DOOR_W[3]), (U0 - 0.002, DOOR_W[1] + 0.01, DOOR_W_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
# Subtle threshold sill across west door (slightly deeper outward & down to seal bottom threshold slit completely)
frames.mesh.box((-6.018, DOOR_W_RAW[0], -5.225), (U0 - 0.002, DOOR_W_RAW[1], F + 0.004), WOOD_T, OAK_RICH)
# East back door (sl_presdoor02)
frames.mesh.box((U1 + 0.002, DOOR_E_RAW[0] - 0.02, DOOR_E_RAW[2]), (6.00, DOOR_E[0], DOOR_E_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
frames.mesh.box((U1 + 0.002, DOOR_E[1], DOOR_E_RAW[2]), (6.00, DOOR_E_RAW[1] + 0.02, DOOR_E_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
frames.mesh.box((U1 + 0.002, DOOR_E[0] - 0.01, DOOR_E[3]), (6.00, DOOR_E[1] + 0.01, DOOR_E_RAW[3] + 0.02), BEAM_T, EXT_SURROUND, solid=True)
frames.mesh.box((U1 + 0.002, DOOR_E_RAW[0], -5.34), (5.995, DOOR_E_RAW[1], F + 0.004), WOOD_T, OAK_RICH)

# Front & back white interior door architraves
for u_face, into, d0, d1 in ((U0, 1, DOOR_W[0], DOOR_W[1]), (U1, -1, DOOR_E[0], DOOR_E[1])):
    x0, x1 = sorted((u_face, u_face + 0.025 * into))
    frames.mesh.box((x0, d0 - 0.06, F), (x1, d0, F + 2.09), BEAM_T, TRIM_WHITE)
    frames.mesh.box((x0, d1, F), (x1, d1 + 0.06, F + 2.09), BEAM_T, TRIM_WHITE)
    frames.mesh.box((x0, d0 - 0.06, F + 2.04), (x1, d1 + 0.06, F + 2.10), BEAM_T, TRIM_WHITE)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging doors (0.95 x 2.10): 'portal' (dark wood glass with brass handles) on front porch, 'panel' (4-panel oak) on back
front_door = p.door('portal', to_b(-5.89, DOOR_W_C - 0.475, F), 90 + HOUSE_ANGLE)
back_door = p.door('panel', to_b(5.89, DOOR_E_C - 0.475, F), 90 + HOUSE_ANGLE)

# Exterior museum plaque & hours sign mounted cleanly on the west porch wall (explicit upright quads!)
_ex0 = -6.01
ext_plq = make_set('ext sign', 0, 0, 270, 3, z=0)
ext_plq.mesh.box((_ex0 - 0.03, -4.44, F + 2.28), (_ex0, -3.16, F + 2.60), BEAM_T, NAVY_DARK)
ext_plq.mesh.face([(_ex0 - 0.033, -3.18, F + 2.30), (_ex0 - 0.033, -4.42, F + 2.30),
                   (_ex0 - 0.033, -4.42, F + 2.58), (_ex0 - 0.033, -3.18, F + 2.58)],
                  (-1, 0, 0), EXT_SIGN, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
ext_plq.mesh.box((_ex0 - 0.02, -4.90, F + 1.32), (_ex0, -4.56, F + 1.66), BEAM_T, CREAM)
ext_plq.mesh.face([(_ex0 - 0.023, -4.58, F + 1.34), (_ex0 - 0.023, -4.88, F + 1.34),
                   (_ex0 - 0.023, -4.88, F + 1.64), (_ex0 - 0.023, -4.58, F + 1.64)],
                  (-1, 0, 0), HOURS_SIGN, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
ext_plq.mesh.make()

# ---------------------------------------------------------------------------------------------------- cut preshoosbig02_sfn
# Cut exact house-aligned openings in both geometry and collision using H_ROWS & H_ORIGIN!
# Outer bounds padded past +/-6.08 / -12.08 so 4 mm remnants of sl_presdoor01/02 are completely removed!
_frame_kw = dict(rows=H_ROWS, origin=H_ORIGIN)
vis_holes = [
    ((-6.08, DOOR_W_RAW[0], DOOR_W_RAW[2] + 0.005), (U0 + 0.02, DOOR_W_RAW[1], DOOR_W_RAW[3])),
    ((U1 - 0.02, DOOR_E_RAW[0], DOOR_E_RAW[2] + 0.005), (6.08, DOOR_E_RAW[1], DOOR_E_RAW[3])),
]
vis_holes += [((-6.08, a, z0), (U0 + 0.02, b, z1)) for a, b, z0, z1 in WEST_WINS]
vis_holes += [((a, -12.08, z0), (b, V0 + 0.02, z1)) for a, b, z0, z1 in SOUTH_WINS]
vis_holes += [((U1 - 0.02, a, z0), (6.08, b, z1)) for a, b, z0, z1 in EAST_WINS]

col_holes = [
    ((-6.25, DOOR_W_RAW[0], DOOR_W_RAW[2] - 0.04), (U0 + 0.04, DOOR_W_RAW[1], DOOR_W_RAW[3] + 0.02)),
    ((U1 - 0.04, DOOR_E_RAW[0], DOOR_E_RAW[2] - 0.04), (6.25, DOOR_E_RAW[1], DOOR_E_RAW[3] + 0.02)),
]
col_holes += [((-6.25, a, z0), (U0 + 0.04, b, z1)) for a, b, z0, z1 in WEST_WINS]
col_holes += [((a, -12.25, z0), (b, V0 + 0.04, z1)) for a, b, z0, z1 in SOUTH_WINS]
col_holes += [((U1 - 0.04, a, z0), (6.25, b, z1)) for a, b, z0, z1 in EAST_WINS]

ROOM_CUT = ((U0 - 0.02, V0 - 0.02, F - 0.02), (U1 + 0.02, V1 + 0.02, H + 0.01))
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **_frame_kw)
    for low, high in vis_holes:
        q = cut.part(q, low, high, **_frame_kw)
    parts.append(q)

# All 8 window reveals are fully lined by our solid 4-sided white jamb liners in build_window(),
# and both door reveals are filled by solid white surround boxes -> zero coplanar sl_preswallbot01 reveal faces needed.

solid = cut.collision(B.collision, *ROOM_CUT, **_frame_kw)
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **_frame_kw)
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- museum builders
def prop(number, u, v, facing=270, z=F, collide=True):
    s = make_set('prop %d %.1f %.1f' % (number, u, v), u, v, facing, number, z=z)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def brass_lamp(u, v, z, facing, width=0.52, seed=10):
    """Antique brass gallery picture lamp with twin wall rosette brackets, curved arm, and warm emissive hood."""
    # Local -y points into the room away from the wall behind it (y=0)
    s = make_set('lamp %d' % seed, u, v, facing, seed, z=z)
    lm = s.mesh
    lm.box((-0.14, -0.02, -0.04), (-0.08, 0.0, 0.04), BEAM_T, BRASS_DARK)
    lm.box((0.08, -0.02, -0.04), (0.14, 0.0, 0.04), BEAM_T, BRASS_DARK)
    lm.rod((-0.11, -0.02, 0.0), (-0.11, -0.19, 0.03), 0.011, BEAM_T, BRASS, sides=6)
    lm.rod((0.11, -0.02, 0.0), (0.11, -0.19, 0.03), 0.011, BEAM_T, BRASS, sides=6)
    # Tubular brass shade + warm lit inner underside
    lm.rod((-width / 2, -0.22, 0.02), (width / 2, -0.22, 0.02), 0.032, BEAM_T, BRASS, sides=8)
    lm.box((-width / 2 + 0.02, -0.24, -0.015), (width / 2 - 0.02, -0.195, 0.0), BEAM_T, (255, 232, 168), light=2.2)
    lm.make()


def chart_panel(u, v, facing, texture, w, h, z_bot, z_top, lamp=True, seed=20):
    """Floor-to-ceiling (or tall) framed nautical chart on a dark blue wall, topped with a brass picture lamp."""
    s = make_set('chart %d' % seed, u, v, facing, seed, z=0)
    cm = s.mesh
    # Outer oak frame + parchment chart face offset cleanly from wall
    cm.box((-w / 2 - 0.045, -0.035, z_bot), (w / 2 + 0.045, -0.005, z_top), WOOD_T, OAK_RICH)
    cm.face([(-w / 2, -0.038, z_bot + 0.045), (w / 2, -0.038, z_bot + 0.045),
             (w / 2, -0.038, z_top - 0.045), (-w / 2, -0.038, z_top - 0.045)],
            (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
    cm.make()
    if lamp:
        brass_lamp(u, v, min(z_top + 0.07, H - 0.14), facing, width=min(0.68, w * 0.55), seed=seed + 1)


def ceiling_lantern(u, v, seed=30):
    """Flush antique-brass and frosted-opal glass museum ceiling lantern (NOT kb_lightshade)."""
    s = make_set('lantern %d' % seed, u, v, 270, seed, z=H)
    lm = s.mesh
    lm.rod((0, 0, -0.03), (0, 0, 0.0), 0.19, BEAM_T, BRASS_DARK, sides=10)
    lm.rod((0, 0, -0.11), (0, 0, -0.03), 0.16, BEAM_T, (255, 236, 186), sides=10, end_radius=0.14)
    lm.rod((0, 0, -0.13), (0, 0, -0.11), 0.04, BEAM_T, BRASS, sides=8)
    lm.make()


def gallery_bench(u, v, facing, length=1.60, seed=40):
    """Classic museum oak-slat bench with dark timber legs and stretchers (no back, viewable from both sides)."""
    s = make_set('bench %d' % seed, u, v, facing, seed)
    bm = s.mesh
    hw = length / 2
    for sy in (-0.16, -0.055, 0.055, 0.16):
        bm.box((-hw, sy - 0.042, 0.415), (hw, sy + 0.042, 0.455), WOOD_T, (158, 114, 70))
    for lx in (-hw + 0.14, hw - 0.14):
        bm.box((lx - 0.035, -0.19, 0.0), (lx + 0.035, -0.12, 0.415), WOOD_T, OAK_RICH)
        bm.box((lx - 0.035, 0.12, 0.0), (lx + 0.035, 0.19, 0.415), WOOD_T, OAK_RICH)
        bm.box((lx - 0.025, -0.15, 0.14), (lx + 0.025, 0.15, 0.20), WOOD_T, OAK_RICH)
    bm.box((-hw + 0.16, -0.025, 0.15), (hw - 0.16, 0.025, 0.20), WOOD_T, OAK_RICH)
    bm.solid((-hw, -0.21, 0), (hw, 0.21, 0.46))
    s.occupies((-hw, -0.21, 0), (hw, 0.21, 0.55))
    bm.make()


def glass_case(u, v, facing, length, depth, fill_fn, leg_h=0.78, glass_h=0.58, seed=50):
    """Glass museum display case on turned wooden legs with dark navy velvet bed, slim brass-and-oak hood, and clear glass."""
    s = make_set('case %d' % seed, u, v, facing, seed)
    cm = s.mesh
    hl, hd = length / 2, depth / 2
    # Four tapered wooden legs + lower cross-stretcher
    for lx in (-hl + 0.06, hl - 0.06):
        for ly in (-hd + 0.06, hd - 0.06):
            cm.rod((lx, ly, 0.0), (lx, ly, leg_h), 0.026, WOOD_T, MAHOGANY, sides=8, end_radius=0.036)
        cm.box((lx - 0.018, -hd + 0.06, 0.20), (lx + 0.018, hd - 0.06, 0.24), WOOD_T, MAHOGANY)
    cm.box((-hl + 0.06, -0.018, 0.20), (hl - 0.06, 0.018, 0.24), WOOD_T, MAHOGANY)
    # Apron box + deep navy velvet display bed
    cm.box((-hl, -hd, leg_h), (hl, hd, leg_h + 0.085), WOOD_T, MAHOGANY)
    cm.box((-hl + 0.03, -hd + 0.03, leg_h + 0.085), (hl - 0.03, hd - 0.03, leg_h + 0.105), BEAM_T, VELVET_NAVY)
    # Tiny cream museum specimen card at front
    cm.box((-0.14, -hd + 0.04, leg_h + 0.105), (0.14, -hd + 0.11, leg_h + 0.115), BEAM_T, CREAM)
    # Slim upper oak-and-brass corner posts & top rim
    zt = leg_h + 0.105 + glass_h
    for lx in (-hl + 0.014, hl - 0.014):
        for ly in (-hd + 0.014, hd - 0.014):
            cm.box((lx - 0.014, ly - 0.014, leg_h + 0.085), (lx + 0.014, ly + 0.014, zt), WOOD_T, OAK_RICH)
    cm.box((-hl, -hd, zt - 0.022), (hl, -hd + 0.026, zt), BEAM_T, BRASS_DARK)
    cm.box((-hl, hd - 0.026, zt - 0.022), (hl, hd, zt), BEAM_T, BRASS_DARK)
    cm.box((-hl, -hd, zt - 0.022), (-hl + 0.026, hd, zt), BEAM_T, BRASS_DARK)
    cm.box((hl - 0.026, -hd, zt - 0.022), (hl, hd, zt), BEAM_T, BRASS_DARK)
    # Populate the exhibit inside!
    fill_fn(cm, leg_h + 0.105)
    cm.solid((-hl, -hd, 0), (hl, hd, zt))
    s.occupies((-hl, -hd, 0), (hl, hd, zt + 0.04))
    cm.make()

    # Separate vertical clear glass panels (solid corner rails frame the case; skip horizontal top glass to avoid floor-glare checks)
    cg = make_set('case glass %d' % seed, u, v, facing, seed + 1)
    zb = leg_h + 0.10
    uv_g = [(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)]
    cg.mesh.face([(-hl + 0.02, -hd + 0.012, zb), (hl - 0.02, -hd + 0.012, zb), (hl - 0.02, -hd + 0.012, zt - 0.02), (-hl + 0.02, -hd + 0.012, zt - 0.02)], (0, -1, 0), 'a51_glass', (220, 232, 238), uv=uv_g)
    cg.mesh.face([(hl - 0.02, hd - 0.012, zb), (-hl + 0.02, hd - 0.012, zb), (-hl + 0.02, hd - 0.012, zt - 0.02), (hl - 0.02, hd - 0.012, zt - 0.02)], (0, 1, 0), 'a51_glass', (220, 232, 238), uv=uv_g)
    cg.mesh.face([(-hl + 0.012, hd - 0.02, zb), (-hl + 0.012, -hd + 0.02, zb), (-hl + 0.012, -hd + 0.02, zt - 0.02), (-hl + 0.012, hd - 0.02, zt - 0.02)], (-1, 0, 0), 'a51_glass', (220, 232, 238), uv=uv_g)
    cg.mesh.face([(hl - 0.012, -hd + 0.02, zb), (hl - 0.012, hd - 0.02, zb), (hl - 0.012, hd - 0.02, zt - 0.02), (hl - 0.012, -hd + 0.02, zt - 0.02)], (1, 0, 0), 'a51_glass', (220, 232, 238), uv=uv_g)
    cg.mesh.make(glass=True)


def fill_schooner(cm, z0):
    """Detailed 3-masted wooden coastal schooner model on brass cradles."""
    for cx in (-0.34, 0.34):
        cm.box((cx - 0.03, -0.09, z0), (cx + 0.03, 0.09, z0 + 0.06), BEAM_T, BRASS_DARK)
    # Copper-bottomed keel + dark timber hull + tapered bow/stern
    cm.box((-0.48, -0.10, z0 + 0.055), (0.48, 0.10, z0 + 0.10), BEAM_T, COPPER)
    cm.box((-0.52, -0.125, z0 + 0.10), (0.50, 0.125, z0 + 0.175), WOOD_T, (52, 34, 24))
    cm.box((0.50, -0.08, z0 + 0.105), (0.62, 0.08, z0 + 0.185), WOOD_T, (52, 34, 24))
    cm.box((0.62, -0.035, z0 + 0.115), (0.70, 0.035, z0 + 0.19), WOOD_T, (52, 34, 24))
    cm.box((-0.59, -0.09, z0 + 0.11), (-0.52, 0.09, z0 + 0.185), WOOD_T, (52, 34, 24))
    # Deck planking + cabin house + bowsprit
    cm.box((-0.52, -0.11, z0 + 0.175), (0.48, 0.11, z0 + 0.185), PLANKS, (198, 166, 122))
    cm.box((-0.34, -0.065, z0 + 0.185), (-0.12, 0.065, z0 + 0.235), BEAM_T, (226, 218, 200))
    cm.rod((0.48, 0.0, z0 + 0.185), (0.82, 0.0, z0 + 0.265), 0.011, WOOD_T, (186, 146, 96), sides=6)
    # Three tapered masts + cross yards + furled cream canvas sails + stay lines
    for mx, mh in ((-0.28, 0.36), (0.04, 0.44), (0.34, 0.38)):
        cm.rod((mx, 0, z0 + 0.185), (mx, 0, z0 + 0.185 + mh), 0.011, WOOD_T, (176, 134, 86), sides=6, end_radius=0.006)
        cm.rod((mx, -0.14, z0 + 0.34), (mx, 0.14, z0 + 0.34), 0.007, WOOD_T, (164, 122, 78), sides=5)
        cm.rod((mx, -0.12, z0 + 0.33), (mx, 0.12, z0 + 0.33), 0.015, BEAM_T, (232, 224, 204), sides=6)
        cm.rod((mx, -0.10, z0 + 0.46), (mx, 0.10, z0 + 0.46), 0.006, WOOD_T, (164, 122, 78), sides=5)
    # Thin stays
    cm.rod((0.34, 0, z0 + 0.56), (0.80, 0, z0 + 0.265), 0.004, BEAM_T, (192, 182, 158), sides=4)
    cm.rod((-0.28, 0, z0 + 0.54), (0.04, 0, z0 + 0.62), 0.004, BEAM_T, (192, 182, 158), sides=4)
    cm.rod((0.04, 0, z0 + 0.62), (0.34, 0, z0 + 0.56), 0.004, BEAM_T, (192, 182, 158), sides=4)


def fill_tugboat(cm, z0):
    """Vintage Bayside steam tugboat model with black-and-red hull, white wheelhouse, and yellow funnel."""
    for cx in (-0.28, 0.28):
        cm.box((cx - 0.03, -0.10, z0), (cx + 0.03, 0.10, z0 + 0.055), BEAM_T, BRASS_DARK)
    cm.box((-0.44, -0.14, z0 + 0.05), (0.42, 0.14, z0 + 0.11), BEAM_T, (148, 44, 38))
    cm.box((-0.48, -0.155, z0 + 0.11), (0.44, 0.155, z0 + 0.195), BEAM_T, (38, 42, 48))
    cm.box((0.44, -0.10, z0 + 0.10), (0.55, 0.10, z0 + 0.205), BEAM_T, (38, 42, 48))
    cm.box((-0.46, -0.14, z0 + 0.195), (0.44, 0.14, z0 + 0.21), WOOD_T, (186, 148, 102))
    # Deckhouse & wheelhouse
    cm.box((-0.28, -0.095, z0 + 0.21), (0.20, 0.095, z0 + 0.30), BEAM_T, CREAM)
    cm.box((0.04, -0.085, z0 + 0.30), (0.22, 0.085, z0 + 0.39), BEAM_T, CREAM)
    cm.box((0.02, -0.10, z0 + 0.39), (0.24, 0.10, z0 + 0.415), BEAM_T, (72, 78, 86))
    # Tall yellow & black banded smokestack
    cm.rod((-0.08, 0.0, z0 + 0.30), (-0.08, 0.0, z0 + 0.47), 0.052, BEAM_T, (214, 174, 58), sides=10)
    cm.rod((-0.08, 0.0, z0 + 0.47), (-0.08, 0.0, z0 + 0.51), 0.054, BEAM_T, IRON, sides=10)
    # Forward mast
    cm.rod((0.28, 0.0, z0 + 0.21), (0.28, 0.0, z0 + 0.53), 0.010, WOOD_T, (186, 148, 102), sides=6)
    # Tiny red & cream lifeboat on aft roof
    cm.box((-0.26, -0.04, z0 + 0.30), (-0.15, 0.04, z0 + 0.34), BEAM_T, (228, 224, 212))


def fill_shells(cm, z0):
    """Coastal seashells, spiral conchs, abalone, and coral on stepped navy velvet risers."""
    cm.box((-0.55, 0.02, z0), (0.55, 0.24, z0 + 0.10), BEAM_T, (38, 56, 86))
    cm.box((-0.42, 0.06, z0 + 0.10), (0.42, 0.24, z0 + 0.18), BEAM_T, (44, 66, 98))
    # Spiral conch & scallop shells on upper riser
    for sx, col, r in ((-0.26, (236, 206, 182), 0.068), (-0.04, (242, 232, 212), 0.075), (0.22, (214, 152, 128), 0.062)):
        cm.rod((sx, 0.15, z0 + 0.22), (sx + 0.09, 0.13, z0 + 0.245), r, BEAM_T, col, sides=8, end_radius=0.014)
    # Abalone & giant clam fans on lower tier
    for sx, sy, col in ((-0.40, -0.08, (92, 156, 148)), (-0.14, -0.10, (236, 226, 206)), (0.14, -0.09, (226, 186, 142)), (0.40, -0.07, (198, 128, 118))):
        cm.rod((sx, sy, z0 + 0.01), (sx, sy, z0 + 0.048), 0.088, BEAM_T, col, sides=9, end_radius=0.064)
    # Pale branch coral cluster
    for dx, dy, h in ((0.0, 0.08, 0.18), (-0.06, 0.10, 0.13), (0.05, 0.07, 0.14)):
        cm.rod((0.36 + dx, -0.02 + dy, z0 + 0.10), (0.36 + dx * 1.8, -0.02 + dy * 1.5, z0 + 0.10 + h), 0.015, BEAM_T, (234, 226, 210), sides=6, end_radius=0.008)


def fill_artifacts(cm, z0):
    """Salvaged ship instruments: brass lantern, coiled rope, pulley block, glass net float, sextant."""
    # Brass harbor lantern
    cm.rod((-0.38, 0.02, z0), (-0.38, 0.02, z0 + 0.055), 0.082, BEAM_T, BRASS_DARK, sides=8)
    cm.rod((-0.38, 0.02, z0 + 0.055), (-0.38, 0.02, z0 + 0.19), 0.062, BEAM_T, (236, 218, 168), sides=8)
    cm.rod((-0.38, 0.02, z0 + 0.19), (-0.38, 0.02, z0 + 0.25), 0.075, BEAM_T, BRASS, sides=8, end_radius=0.03)
    # Green glass fishing float in hemp ring
    cm.rod((-0.10, -0.04, z0), (-0.10, -0.04, z0 + 0.03), 0.07, PLANKS, (176, 148, 102), sides=10)
    cm.rod((-0.10, -0.04, z0 + 0.025), (-0.10, -0.04, z0 + 0.13), 0.076, BEAM_T, (84, 152, 134), sides=10, end_radius=0.04)
    # Wooden pulley block
    cm.box((0.12, -0.10, z0), (0.24, 0.06, z0 + 0.11), WOOD_T, OAK_MID)
    cm.rod((0.18, -0.02, z0 + 0.11), (0.18, -0.02, z0 + 0.18), 0.024, BEAM_T, IRON, sides=6)
    # Coiled hemp line
    for rz in (0.015, 0.04, 0.065):
        cm.rod((0.40, 0.0, z0 + rz - 0.015), (0.40, 0.0, z0 + rz), 0.115 - rz * 0.35, PLANKS, (186, 156, 108), sides=10)


def fill_halfhull(cm, z0):
    """Builder's carved half-hull plaque + brass spyglass & compass in entry case."""
    cm.box((-0.56, 0.12, z0), (0.56, 0.16, z0 + 0.28), WOOD_T, (64, 42, 28))
    cm.box((-0.44, 0.06, z0 + 0.08), (0.44, 0.12, z0 + 0.20), WOOD_T, (196, 142, 86))
    cm.box((-0.34, 0.02, z0 + 0.10), (0.34, 0.06, z0 + 0.18), WOOD_T, (212, 162, 102))
    # Brass compass + extended spyglass
    cm.rod((-0.26, -0.10, z0), (-0.26, -0.10, z0 + 0.045), 0.075, BEAM_T, BRASS, sides=10)
    cm.rod((-0.26, -0.10, z0 + 0.045), (-0.26, -0.10, z0 + 0.052), 0.058, BEAM_T, CREAM, sides=10)
    cm.rod((0.06, -0.11, z0 + 0.03), (0.42, -0.07, z0 + 0.035), 0.026, BEAM_T, BRASS, sides=8, end_radius=0.018)


# ---------------------------------------------------------------------------------------------------- ROOM 1: Entry & Chart Room (v = -5.6..-0.22)
# Floor-to-ceiling nautical charts spanning the entire north wall (v = -0.22), lit by brass picture lamps!
chart_panel(-3.95, V1, 270, CHART_OCEAN, 2.75, 2.66, F + 0.16, H - 0.12, seed=110)
chart_panel(-0.45, V1, 270, CHART_BAY, 3.15, 2.66, F + 0.16, H - 0.12, seed=112)
chart_panel(3.15, V1, 270, CHART_COAST, 2.95, 2.66, F + 0.16, H - 0.12, seed=114)

# Flanking chart panels on partition north face (clear of wide 2.8 m archway u=-2.5..0.3)
chart_panel(-4.15, PART_V + PART_T, 90, CHART_COAST, 2.00, 2.66, F + 0.16, H - 0.12, seed=116)
chart_panel(3.05, PART_V + PART_T, 90, CHART_OCEAN, 2.90, 2.66, F + 0.16, H - 0.12, seed=118)

# Small east wall chart between back door & north wall? Back door is -2.2..-1.25, small win -4.67..-3.46 -> clean space v = -5.15..-4.78 too narrow;
# put the real vintage Bayside Lighthouse photo beside the small east window (v = -2.90)!
lh_set = make_set('lighthouse photo', U1, -2.95, 180, 120, z=0)
lh_set.mesh.box((-0.44, -0.04, F + 1.18), (0.44, -0.005, F + 1.88), WOOD_T, MAHOGANY)
lh_set.mesh.face([(-0.38, -0.044, F + 1.24), (0.38, -0.044, F + 1.24), (0.38, -0.044, F + 1.82), (-0.38, -0.044, F + 1.82)],
                 (0, -1, 0), LIGHTHOUSE_PHOTO, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
lh_set.mesh.make()
brass_lamp(U1, -2.95, F + 1.96, 180, width=0.46, seed=121)

# Volunteer's reception desk & wooden DONATION BOX (NO till!)
# Real kneehole pedestal desk so the volunteer's chair has proper legroom underneath!
DESK_U, DESK_V = -1.65, -2.05
ds = make_set('reception desk', DESK_U, DESK_V, 270, 130)
dm = ds.mesh
# Left & right drawer pedestals + recessed front modesty panel (leaves real central kneehole for knees!)
dm.box((-0.82, -0.38, 0.0), (-0.36, 0.38, 0.78), WOOD_T, MAHOGANY)
dm.box((0.36, -0.38, 0.0), (0.82, 0.38, 0.78), WOOD_T, MAHOGANY)
dm.box((-0.36, -0.38, 0.16), (0.36, -0.26, 0.78), WOOD_T, MAHOGANY)
dm.box((-0.86, -0.42, 0.78), (0.86, 0.42, 0.83), WOOD_T, OAK_RICH)
dm.box((-0.78, -0.39, 0.0), (0.78, -0.37, 0.10), WOOD_T, (52, 30, 22))
# Drawer fronts & brass pulls facing volunteer (north +v side)
for dx in (-0.59, 0.59):
    for dz in (0.24, 0.52):
        dm.box((dx - 0.18, 0.37, dz), (dx + 0.18, 0.395, dz + 0.20), WOOD_T, OAK_MID)
        dm.box((dx - 0.06, 0.395, dz + 0.08), (dx + 0.06, 0.415, dz + 0.11), BEAM_T, BRASS)
# Green felt desk blotter + open guestbook + leaflets stack
dm.box((-0.34, -0.22, 0.83), (0.24, 0.16, 0.838), BEAM_T, (38, 72, 54))
dm.box((-0.26, -0.14, 0.838), (0.14, 0.10, 0.86), BEAM_T, (238, 232, 214))
dm.box((-0.68, -0.26, 0.83), (-0.46, 0.02, 0.88), BEAM_T, (226, 218, 196))
# Wooden donation box instead of a till! (explicit upright front plaque, unobstructed text!)
dm.box((0.36, -0.24, 0.83), (0.72, 0.08, 1.12), WOOD_T, MAHOGANY)
dm.face([(0.37, -0.244, 0.85), (0.71, -0.244, 0.85), (0.71, -0.244, 1.10), (0.37, -0.244, 1.10)],
        (0, -1, 0), DONATE_SIGN, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
dm.box((0.35, -0.25, 1.12), (0.73, 0.09, 1.155), WOOD_T, OAK_RICH)
dm.box((0.46, -0.10, 1.155), (0.62, -0.075, 1.168), BEAM_T, IRON)       # coin slot
dm.box((0.52, -0.262, 1.118), (0.56, -0.244, 1.148), BEAM_T, BRASS)     # small brass lid clasp above text
# Brass banker's lamp on left side
dm.rod((-0.62, 0.18, 0.83), (-0.62, 0.18, 0.86), 0.075, BEAM_T, BRASS_DARK, sides=8)
dm.rod((-0.62, 0.18, 0.86), (-0.62, 0.18, 1.10), 0.014, BEAM_T, BRASS, sides=6)
dm.rod((-0.73, 0.18, 1.11), (-0.51, 0.18, 1.11), 0.052, BEAM_T, (42, 118, 68), sides=8)
# Collision respects the open kneehole so the volunteer's chair has real legroom!
ds.mesh.solid((-0.82, -0.38, 0), (-0.36, 0.38, 0.78))
ds.mesh.solid((0.36, -0.38, 0), (0.82, 0.38, 0.78))
ds.mesh.solid((-0.36, -0.38, 0.16), (0.36, -0.26, 0.78))
ds.mesh.solid((-0.86, -0.42, 0.78), (0.86, 0.42, 0.83))
ds.mesh.solid((0.35, -0.25, 0.83), (0.73, 0.09, 1.16))
ds.occupies((-0.86, -0.42, 0), (0.86, 0.42, 1.20))
ds.mesh.make()
# Volunteer chair centered at kneehole behind desk (1720 front is -y -> facing 270 points -y SOUTH toward the desk!)
prop(1720, DESK_U, DESK_V + 0.82, 270)

# Heroic 8-spoke mahogany SHIP'S WHEEL on heavy oak binnacle pedestal! (visible immediately through front door)
WHEEL_U, WHEEL_V = 1.95, -2.90
ws = make_set('ships wheel', WHEEL_U, WHEEL_V, 180, 140)
wm = ws.mesh
# Heavy octagonal base + tapered oak pedestal column
wm.box((-0.34, -0.34, 0.0), (0.34, 0.34, 0.14), WOOD_T, MAHOGANY)
wm.rod((0, 0, 0.14), (0, 0, 1.06), 0.18, WOOD_T, OAK_RICH, sides=8, end_radius=0.14)
wm.rod((0, 0, 1.06), (0, 0, 1.14), 0.19, BEAM_T, BRASS_DARK, sides=8)
wm.box((-0.24, -0.24, 0.56), (0.24, -0.15, 0.72), WOOD_T, MAHOGANY)
wm.face([(-0.22, -0.244, 0.575), (0.22, -0.244, 0.575), (0.22, -0.244, 0.705), (-0.22, -0.244, 0.705)],
        (0, -1, 0), WHEEL_PLAQUE, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# Wheel hub, ring rim, brass band, 8 spokes & turned handles facing visitors (-y in local -> -u west toward front door)
WCZ, WCY = 1.44, -0.21
wm.rod((0, 0.0, WCZ), (0, WCY - 0.08, WCZ), 0.085, WOOD_T, MAHOGANY, sides=10)
wm.rod((0, WCY - 0.09, WCZ), (0, WCY - 0.06, WCZ), 0.065, BEAM_T, BRASS, sides=10)
_R = 0.44
for i in range(16):
    a0, a1 = i * 2 * math.pi / 16, (i + 1) * 2 * math.pi / 16
    wm.rod((_R * math.cos(a0), WCY, WCZ + _R * math.sin(a0)),
           (_R * math.cos(a1), WCY, WCZ + _R * math.sin(a1)), 0.036, WOOD_T, MAHOGANY, sides=6)
    wm.rod(((_R - 0.05) * math.cos(a0), WCY - 0.015, WCZ + (_R - 0.05) * math.sin(a0)),
           ((_R - 0.05) * math.cos(a1), WCY - 0.015, WCZ + (_R - 0.05) * math.sin(a1)), 0.012, BEAM_T, BRASS, sides=5)
for i in range(8):
    ang = i * math.pi / 4
    ca, sa = math.cos(ang), math.sin(ang)
    wm.rod((0.06 * ca, WCY, WCZ + 0.06 * sa), ((_R + 0.17) * ca, WCY, WCZ + (_R + 0.17) * sa), 0.020, WOOD_T, OAK_MID, sides=6, end_radius=0.016)
    wm.rod(((_R + 0.12) * ca, WCY, WCZ + (_R + 0.12) * sa), ((_R + 0.21) * ca, WCY, WCZ + (_R + 0.21) * sa), 0.026, WOOD_T, MAHOGANY, sides=6, end_radius=0.012)
wm.solid((-0.34, -0.34, 0), (0.34, 0.34, 1.98))
ws.occupies((-0.36, -0.36, 0), (0.36, 0.36, 2.02))
wm.make()

# Two glass display cases in Entry & Chart Room (clear of front door swing, back door swing, windows & >= 0.9 m aisles!)
glass_case(-4.15, -5.05, 270, 1.38, 0.62, fill_halfhull, leg_h=0.78, glass_h=0.52, seed=150)
glass_case(4.25, -4.75, 270, 1.34, 0.62, fill_shells, leg_h=0.78, glass_h=0.52, seed=152)

# Visitor bench facing the ship's wheel & north chart wall (>= 1.05 m clear aisle to entry shell case!)
gallery_bench(1.65, -4.85, 270, length=1.60, seed=155)

# Clean doormat inside front porch door + wall life ring & museum notes board
dmat = make_set('doormat', -5.18, DOOR_W_C, 270, 158)
dmat.mesh.face([(-0.46, -0.62, 0.006), (0.46, -0.62, 0.006), (0.46, 0.62, 0.006), (-0.46, 0.62, 0.006)], (0, 0, 1), MAT_T, fit=True)
dmat.mesh.make()

# Wall-mounted red-and-white life ring on west wall beside front door (south side v = -5.05)
lr = make_set('life ring', U0, -5.08, 0, 160, z=F + 1.55)
for i in range(16):
    a0, a1 = i * 2 * math.pi / 16, (i + 1) * 2 * math.pi / 16
    col = RED_RING if (i // 2) % 2 == 0 else CREAM
    lr.mesh.rod((0.28 * math.cos(a0), -0.055, 0.28 * math.sin(a0)),
                (0.28 * math.cos(a1), -0.055, 0.28 * math.sin(a1)), 0.068, BEAM_T, col, sides=7)
lr.mesh.make()

# Museum notes & events board (our one gentle joke!) inside the chart room right beside the porch window (u=-4.10, v=-0.22)
nb = make_set('notes board', U0, -0.58, 0, 162, z=F + 1.52)
nb.mesh.box((-0.38, -0.03, -0.26), (0.38, -0.005, 0.26), WOOD_T, OAK_RICH)
nb.mesh.face([(-0.34, -0.034, -0.22), (0.34, -0.034, -0.22), (0.34, -0.034, 0.22), (-0.34, -0.034, 0.22)],
             (0, -1, 0), NOTICE_SIGN, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.05)
nb.mesh.make()

# Chart-room ceiling lanterns centered BETWEEN the white beams (beams at -4.3, -2.9, -1.5)
for lu, lv in ((-3.5, -3.60), (0.5, -2.20), (3.8, -3.60)):
    ceiling_lantern(lu, lv, seed=170 + int(lu * 10 + lv))

# ---------------------------------------------------------------------------------------------------- ROOM 2: Whale Bone & Ship Gallery (v = -11.78..-5.80)
# Floor-to-ceiling nautical charts on south wall (east of S1/S2 windows!), east wall, and north partition flanking the archway
chart_panel(1.65, V0, 90, CHART_BAY, 2.75, 2.66, F + 0.16, H - 0.12, seed=210)
chart_panel(4.35, V0, 90, CHART_OCEAN, 2.35, 2.66, F + 0.16, H - 0.12, seed=212)
chart_panel(-4.15, PART_V - PART_T, 270, CHART_BAY, 2.00, 2.66, F + 0.16, H - 0.12, seed=214)
chart_panel(3.05, PART_V - PART_T, 270, CHART_COAST, 2.90, 2.66, F + 0.16, H - 0.12, seed=216)

# Gallery title plaque centered above the archway (facing both rooms)
gs_s = make_set('gallery sign S', (ARCH_U0 + ARCH_U1) / 2, PART_V - PART_T, 270, 218, z=ARCH_H + 0.28)
gs_s.mesh.face([(-0.98, -0.03, -0.18), (0.98, -0.03, -0.18), (0.98, -0.03, 0.18), (-0.98, -0.03, 0.18)],
               (0, -1, 0), GALLERY_SIGN, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
gs_s.mesh.make()

# CENTERPIECE: Massive Finback WHALE JAWBONE ARCH on dark oak plinth & iron stanchions!
WH_U, WH_V = -0.10, -8.78
wh = make_set('whale bone', WH_U, WH_V, 270, 220)
whm = wh.mesh
# Low museum plinth with brass plaque on north & south sides
whm.box((-1.82, -0.48, 0.0), (1.82, 0.48, 0.24), WOOD_T, MAHOGANY)
whm.box((-1.86, -0.52, 0.24), (1.86, 0.52, 0.29), WOOD_T, OAK_RICH)
whm.box((-0.38, 0.48, 0.04), (0.38, 0.505, 0.23), WOOD_T, MAHOGANY)
whm.face([(0.36, 0.509, 0.055), (-0.36, 0.509, 0.055), (-0.36, 0.509, 0.215), (0.36, 0.509, 0.215)],
         (0, 1, 0), WHALE_PLAQUE, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
whm.box((-0.38, -0.505, 0.04), (0.38, -0.48, 0.23), WOOD_T, MAHOGANY)
whm.face([(-0.36, -0.509, 0.055), (0.36, -0.509, 0.055), (0.36, -0.509, 0.215), (-0.36, -0.509, 0.215)],
         (0, -1, 0), WHALE_PLAQUE, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
# Wrought-iron stanchions cradling the sweeping bone arch
for sx in (-1.15, 1.15):
    whm.rod((sx, -0.16, 0.29), (sx, -0.16, 0.96), 0.025, BEAM_T, IRON, sides=8)
    whm.rod((sx, 0.16, 0.29), (sx, 0.16, 0.96), 0.025, BEAM_T, IRON, sides=8)
# Two organic arched bleached ivory whale jawbones rising to 1.98 m above the floor!
_N = 14
for side in (-1, 1):
    pts = []
    for k in range(_N + 1):
        t = k / _N                      # 0..1 across length
        x = -1.62 + 3.24 * t
        arch = math.sin(t * math.pi)    # 0 at tips, 1 at crest
        y = side * (0.28 * (1.0 - 0.72 * arch))
        z = 0.58 + 1.32 * (arch ** 0.78)
        r = 0.048 + 0.068 * math.sin(t * math.pi) ** 0.65
        pts.append((x, y, z, r))
    for k in range(_N):
        x0, y0, z0, r0 = pts[k]
        x1, y1, z1, r1 = pts[k + 1]
        whm.rod((x0, y0, z0), (x1, y1, z1), r0, BEAM_T, BONE_IVORY, sides=8, end_radius=r1)
# Low corner brass stanchion posts with burgundy velvet cord on the plinth
for px in (-1.70, 1.70):
    for py in (-0.42, 0.42):
        whm.rod((px, py, 0.29), (px, py, 0.72), 0.018, BEAM_T, BRASS_DARK, sides=6)
for py in (-0.42, 0.42):
    whm.rod((-1.70, py, 0.67), (0.0, py, 0.61), 0.015, BEAM_T, CORD_BURGUNDY, sides=6)
    whm.rod((0.0, py, 0.61), (1.70, py, 0.67), 0.015, BEAM_T, CORD_BURGUNDY, sides=6)
whm.solid((-1.86, -0.52, 0), (1.86, 0.52, 1.98))
wh.occupies((-1.86, -0.52, 0), (1.86, 0.52, 2.02))
whm.make()

# FOUR glass display cases on turned oak legs around the whale bone (clear of ALL windows, >1.2 m walkways everywhere!)
glass_case(-3.10, -7.05, 270, 1.65, 0.68, fill_schooner, leg_h=0.78, glass_h=0.72, seed=230)
glass_case(-3.10, -10.35, 270, 1.48, 0.66, fill_tugboat, leg_h=0.78, glass_h=0.62, seed=232)
glass_case(2.85, -7.05, 270, 1.50, 0.66, fill_shells, leg_h=0.78, glass_h=0.52, seed=234)
glass_case(2.85, -10.35, 270, 1.48, 0.66, fill_artifacts, leg_h=0.78, glass_h=0.54, seed=236)

# Cozy volunteer curator's archive/reading table on east wall (between E1 & E2 windows, v=-8.62)
CUR_U, CUR_V = 4.95, -8.62
cs = make_set('curator table', CUR_U, CUR_V, 180, 240)
cm = cs.mesh
cm.box((-0.62, -0.34, 0.72), (0.62, 0.34, 0.76), WOOD_T, OAK_RICH)
for lx in (-0.55, 0.49):
    for ly in (-0.27, 0.21):
        cm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.72), WOOD_T, MAHOGANY)
# Stack of yellowing harbor logbooks + rolled chart tubes + magnifying brass lamp
cm.box((-0.42, -0.14, 0.76), (-0.12, 0.14, 0.805), BEAM_T, (152, 62, 48))
cm.box((-0.38, -0.12, 0.805), (-0.14, 0.12, 0.84), BEAM_T, (218, 206, 178))
for tx in (0.14, 0.24, 0.34):
    cm.rod((tx, -0.18, 0.76), (tx, 0.20, 0.76), 0.036, BEAM_T, PARCHMENT, sides=8)
cm.solid((-0.62, -0.34, 0), (0.62, 0.34, 0.76))
cs.occupies((-0.62, -0.34, 0), (0.62, 0.34, 0.90))
cm.make()
# Chair facing the curator's table (1720 front is -y -> facing 0 turns -y to +x east toward table!)
prop(1720, CUR_U - 0.76, CUR_V, 0)

# Visitor oak bench facing the whale bone centerpiece (well clear for walk-up seating)
gallery_bench(-0.10, -10.75, 270, length=1.60, seed=244)

# Brass ship's bell mounted on the west wall between W1 & W2 windows (v = -8.53)
bell = make_set('ships bell', U0, -8.53, 0, 248, z=F + 1.50)
bell.mesh.box((-0.08, -0.03, -0.12), (0.08, 0.0, 0.16), WOOD_T, MAHOGANY)
bell.mesh.rod((0, -0.03, 0.10), (0, -0.18, 0.10), 0.015, BEAM_T, BRASS_DARK, sides=6)
bell.mesh.rod((0, -0.18, -0.08), (0, -0.18, 0.08), 0.095, BEAM_T, BRASS, sides=10, end_radius=0.042)
bell.mesh.make()

# Brass & opal ceiling lanterns centered BETWEEN the white beams (beams at -10.4, -8.7, -7.0)
for lu, lv in ((-2.4, -7.85), (2.2, -7.85), (-2.4, -9.55), (2.2, -9.55)):
    ceiling_lantern(lu, lv, seed=260 + int(lu * 10 + lv))

# ---------------------------------------------------------------------------------------------------- people (life.Home: guide + 3 visitors)
h = life.Home(p, radius=50)


def hp(name, u, v, z=F):
    bx, by, bz = to_b(u, v, z)
    h.point(name, bx, by, bz)


def hspot(name, pt, u, v, lu, lv, action, z=F, up=0.0):
    bx, by, bz = to_b(u, v, z)
    d = np.array([lu, lv, 0.0]) @ H_ROWS
    h.spot(name, pt, (bx, by), (d[0], d[1]), action, bz, up=up)


hp('street', -11.50, DOOR_W_C, -6.20)
hp('porch', -7.20, DOOR_W_C, -5.21)
hp('foyer', -4.35, DOOR_W_C, F)
hp('chart_hub', -2.55, -3.55, F)
hp('desk_side', DESK_U - 1.35, DESK_V - 0.25, F)
hp('wheel_hub', 0.45, -3.15, F)
hp('chart_east', 2.45, -1.65, F)
hp('arch_n', -1.10, -4.65, F)
hp('arch_s', -1.10, -6.75, F)
hp('whale_n', -0.10, -7.55, F)
hp('whale_nw', -2.35, -7.80, F)
hp('whale_w', -2.35, -8.78, F)
hp('whale_sw', -2.35, -9.60, F)
hp('whale_s', -0.10, -9.75, F)
hp('whale_se', 2.15, -9.60, F)
hp('whale_e', 2.15, -8.78, F)
hp('whale_ne', 2.15, -7.80, F)
hp('bench_pt', -0.10, -10.05, F)
hp('schooner_pt', -1.85, -7.05, F)
hp('tug_pt', -1.85, -10.35, F)
hp('shell_pt', 1.65, -7.05, F)
hp('art_pt', 1.65, -10.35, F)
hp('east_bench', 1.65, -4.15, F)

h.link('street', 'porch', 'foyer', 'chart_hub', 'wheel_hub', 'chart_east')
h.link('wheel_hub', 'east_bench')
h.link('chart_hub', 'desk_side')
h.link('chart_hub', 'arch_n', 'arch_s', 'whale_n', 'whale_nw', 'whale_w', 'whale_sw', 'whale_s', 'whale_se', 'whale_e', 'whale_ne', 'whale_n')
h.link('arch_s', 'schooner_pt')
h.link('whale_sw', 'tug_pt')
h.link('whale_ne', 'shell_pt')
h.link('whale_se', 'art_pt')
h.link('whale_s', 'bench_pt')

h.away(*to_b(-13.8, -18.5, -6.55))

# Volunteer guide spots (walks visitors around between rooms & exhibits!)
hspot('desk_guide', 'desk_side', DESK_U - 1.35, DESK_V - 0.25, 0.7, -0.7, 'stand')
hspot('wheel_guide', 'wheel_hub', 0.90, -2.90, 1, 0, 'talk')
hspot('whale_guide', 'whale_n', -0.10, -7.65, 0, -1, 'talk')
hspot('schooner_guide', 'schooner_pt', -1.95, -7.05, -1, 0, 'look')

# Visitor spots (charts, whale bone, ship cases, benches)
hspot('chart_view', 'chart_east', 2.95, -1.15, 0, 1, 'look')
hspot('wheel_view', 'wheel_hub', 0.85, -3.55, 1, 0.4, 'look')
hspot('whale_view', 'whale_w', -2.25, -8.78, 1, 0, 'look')
hspot('tug_view', 'tug_pt', -1.95, -10.35, -1, 0, 'look')
hspot('shell_view', 'shell_pt', 1.75, -7.05, 1, 0, 'look')
hspot('art_view', 'art_pt', 1.75, -10.35, 1, 0, 'look')
hspot('bench_whale', 'bench_pt', -0.10, -10.75, 0, 1, 'sit', up=0.08)
hspot('bench_entry', 'east_bench', 1.65, -4.85, 0, 1, 'sit', up=0.08)

# 4 local people: 1 volunteer guide (95 WMOST) walking visitors around + 3 varied visitors
h.person(95, 'man', {
    9: ('desk_guide', 'wheel_guide', 'whale_guide', 'schooner_guide'),
    17: 'out',
})
h.person(93, 'woman', {
    9: 'out',
    10: ('chart_view', 'shell_view', 'bench_entry', 'tug_view'),
    16: 'out',
})
h.person(60, 'man', {
    10: ('whale_view', 'wheel_view', 'art_view', 'schooner_guide'),
    17: 'out',
})
h.person(224, 'woman', {
    11: ('bench_whale', 'shell_view', 'chart_view'),
    15: 'out',
})

# ---------------------------------------------------------------------------------------------------- openings, goals & eyes
_ang_deg = HOUSE_ANGLE
_orig_b = tuple(H_ORIGIN)
p.explain('window: sl_preswindbl01 is still painted glass',
          'those remaining painted windows belong to the upstairs storey and the untouched north duplex apartment; all 8 ground-floor museum windows are cut real')
p.street = to_w(-7.80, DOOR_W_C, -5.21)

p.opening((-6.00, DOOR_W[0], DOOR_W[2]), (U0, DOOR_W[1], DOOR_W[3]), axis=0, degrees=_ang_deg, around=_orig_b)
p.opening((U1, DOOR_E[0], DOOR_E[2]), (6.00, DOOR_E[1], DOOR_E[3]), axis=0, degrees=_ang_deg, around=_orig_b)
for a, b, z0, z1 in WEST_WINS:
    p.opening((-6.00, a, z0), (U0, b, z1), axis=0, degrees=_ang_deg, around=_orig_b)
for a, b, z0, z1 in SOUTH_WINS:
    p.opening((a, -12.00, z0), (b, V0, z1), axis=1, degrees=_ang_deg, around=_orig_b)
for a, b, z0, z1 in EAST_WINS:
    p.opening((U1, a, z0), (6.00, b, z1), axis=0, degrees=_ang_deg, around=_orig_b)

box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*to_w(U0, V0, F - 0.3), *to_w(U1, V1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (_ang_deg % 360)
p.ini = '''[Indoor.MuseumBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, _ang_deg % 360)

p.goals = {name: to_w(u, v, F + 0.25) for name, (u, v) in {
    'front door inside': (-4.50, DOOR_W_C),
    'back door inside': (4.80, DOOR_E_C),
    'back yard': (7.20, DOOR_E_C),
    'donation desk': (DESK_U, -2.95),
    'ships wheel': (1.05, -2.90),
    'north charts': (0.20, -1.15),
    'entry case': (-4.15, -4.15),
    'entry shells': (4.25, -3.90),
    'archway': (-1.10, PART_V),
    'whale bone north': (-0.10, -7.75),
    'whale bone south': (-0.10, -9.75),
    'schooner case': (-1.85, -7.05),
    'tugboat case': (-1.85, -10.35),
    'shell case': (1.65, -7.05),
    'artifacts case': (1.65, -10.35),
    'curator table': (3.85, -9.45),
}.items()}

EYES = [to_w(u, v, F + 1.65) for u, v in (
    (-4.5, DOOR_W_C), (4.6, DOOR_E_C), (-1.5, -3.5), (1.0, -3.0), (2.8, -2.2),
    (-3.2, -2.0), (-1.1, PART_V), (-1.8, -7.2), (1.6, -7.2), (1.6, -10.2),
    (-1.8, -10.2), (0.0, -7.6), (0.0, -9.9), (3.8, -8.6), (-4.4, -8.7),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), to_w(*eye), to_w(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-21.5, -3.5, F + 2.8), (-6.0, -3.5, F + 1.6), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.0, -6.0, F + 21.5), (0.0, -5.92, F), (1280, 800), 48, cut=to_w(0, 0, H - 0.15)[2])
    above.save(os.path.join(folder, 'above.png'))
    # Inside 1: From just inside the front door looking across the Chart Room, donation desk, ship's wheel & north charts
    inside_1 = look((-4.95, -3.85, F + 1.65), (1.85, -2.10, F + 1.35), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    # Inside 2: From the wide archway looking across the Whale Bone centerpiece, ship model cases & south charts
    inside_2 = look((-1.35, -5.95, F + 1.72), (0.55, -10.20, F + 1.15), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra inspection views
    gallery_s = look((4.65, -10.95, F + 1.68), (-1.40, -7.80, F + 1.25), (1280, 800), 80)
    gallery_s.save(os.path.join(folder, 'gallery_s.png'))
    chart_close = look((-1.80, -4.60, F + 1.55), (-1.50, -0.80, F + 1.25), (1280, 800), 76)
    chart_close.save(os.path.join(folder, 'chart_close.png'))
    back_ext = look((15.5, -2.0, F + 2.1), (6.0, -2.0, F + 1.3), (1280, 800), 60)
    back_ext.save(os.path.join(folder, 'back_ext.png'))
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
