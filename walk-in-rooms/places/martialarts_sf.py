"""Tsuru-kan Dojo in San Fierro: the south-west corner ground-floor unit of mission_08_sfs.

A calm, used 1992 San Fierro martial arts school with polished warm wood plank floors, a raised crimson training mat,
white washi shoji paper screens in dark cedar lattice, heavy dark ceiling beams with glowing paper box lanterns,
a raised kamidana/tokonoma shrine with burning incense, candles, bamboo vase and meditation bell, vertical calligraphy
banners with invented brush signs, racks of hardwood bo staffs and bokken, two wooden Wing Chun training dummies,
a heavy hanging punching bag, rows of street shoes neatly lined at both street entrances (plus one lone blue sneaker
matching a note on the notice board), and a sunlit corner tea table with low wooden seats where the old master sits.

Both street doors (south and west) and all four ground-floor storefronts are real and cut cleanly to match the
existing ws_japwin facade of mission_08_sfs.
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

p = Place('MartialArtsSF', 'mission_08_sfs', (-2228, -164), 102460, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of mission_08_sfs (aligned with world axes, Rotation = 0):
# Ground-floor outer walls: west x = -13.508, south y = -15.977, bottom z = -7.453.
# Pavement outside: west sidewalk (roadssfse52) = -7.453; south road/sidewalk (roadssfse47) rises to -7.404.
# Floor F = -7.36 is 4.4 cm above highest road face (-7.404) and 9.3 cm above west sidewalk (-7.453).
F = -7.36
H = -4.26                      # 3.10 m clear ceiling height (below the outer fascia beam at -4.27)
BEAM_B = H - 0.22              # bottom of main dark cedar ceiling beams

X0, X1 = -13.26, -2.45         # 10.81 m wide (west outer -13.508, east ends inside orange pillar)
Y0, Y1 = -15.73, -4.90         # 10.83 m deep (south outer -15.977, north ends inside orange pillar)

# Exact painted storefront openings measured from ws_japwin on mission_08_sfs:
# Lower window glass bottom r=118 (-6.98), black rail ends r=120 (-7.08); top transom rail ends r=68 (-4.64).
SILL = -7.02
HEAD = -4.64
WEST_WIN_1 = (-15.135, -11.286)
WEST_WIN_2 = (-9.668, -7.448)
WEST_DOOR_RAW = (-7.273, -5.732, -4.92)       # 1.541 m wide, 2.53 m tall
WEST_DOOR_H = -7.02                           # hinge y (leaf spans -7.02 .. -6.07)
WEST_GLASS = -13.42

SOUTH_WIN_1 = (-12.750, -8.903)
SOUTH_WIN_2 = (-5.656, -3.437)
SOUTH_DOOR_RAW = (-7.372, -5.831, -4.92)      # 1.541 m wide, 2.53 m tall
SOUTH_DOOR_H = -7.12                          # hinge x (leaf spans -7.12 .. -6.17)
SOUTH_GLASS = -15.89

DOOR_W = 0.95                                 # portal leaf width
DOOR_H = 2.10                                 # portal leaf height

# Red training mat bounds (centered in the dojo, >= 1.5 m clear foyer from both doors!)
MX0, MX1 = -10.70, -4.70                      # 6.0 m wide
MY0, MY1 = -13.20, -7.40                      # 5.8 m deep
MAT_Z = F + 0.032                             # raised 3.2 cm above wooden floor

# ---------------------------------------------------------------------------------------------------- palette & textures
CEDAR = (56, 36, 24)
CEDAR_MID = (86, 56, 36)
CEDAR_LIGHT = (142, 98, 60)
PLASTER_COL = (236, 224, 200)
PAPER_COL = (244, 236, 214)
MAT_RED = (148, 36, 34)
MAT_TRIM = (42, 34, 30)
BRASS = (196, 158, 76)
GOLD = (218, 180, 92)
INDIGO = (34, 48, 76)
CRIMSON = (128, 28, 30)
TATAMI_COL = (188, 174, 126)
INK = (26, 22, 20)
STEEL = sets.STEEL


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def make_wood_floor():
    """Warm polished honey-hinoki wooden floorboards with subtle wear and plank seams."""
    rng = np.random.RandomState(101)
    w, h = 256, 256
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (168, 118, 72)
    plank_h = 32
    for row in range(h // plank_h):
        y0, y1 = row * plank_h, (row + 1) * plank_h
        tint = rng.uniform(-14, 14, 3)
        tint = np.array([tint[0], tint[0] * 0.72, tint[0] * 0.45]) + rng.uniform(-4, 4, 3)
        arr[y0:y1, :] += tint
        # Longitudinal wood grain streaks
        for x in range(w):
            wave = math.sin(x * 0.06 + row * 1.7) * 2.5
            arr[y0:y1, x, :] += wave
        for dy in range(plank_h):
            streak = rng.uniform(-5, 5)
            arr[y0 + dy, :] += streak
        # End butt joints staggered by row
        joint_x = (row * 97 + 40) % w
        arr[y0:y1, max(0, joint_x - 1):min(w, joint_x + 1), :] *= 0.52
        # Horizontal seam
        arr[y0:y0 + 2, :, :] *= 0.48
        # Subtle warm sheen highlight near middle of plank
        arr[y0 + 10:y0 + 20, :, :] += 6
    arr += rng.normal(0, 3.0, (h, w, 3))
    return p.texture('ma_floor', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_red_mat():
    """Woven crimson martial arts mat with subtle tatami/vinyl texture and stitched seams."""
    rng = np.random.RandomState(102)
    w, h = 128, 128
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (154, 40, 36)
    # Fine woven canvas texture
    for y in range(0, h, 2):
        arr[y, :, :] += 4.5
    for x in range(0, w, 4):
        arr[:, x, :] -= 3.0
    # Slight foot-traffic variation
    yy, xx = np.mgrid[0:h, 0:w]
    arr += (np.sin(xx * 0.09) * np.cos(yy * 0.09))[:, :, None] * 4.0
    # Tile seam lines (1 m squares)
    for g in (0, 126, 127):
        arr[g, :, :] *= 0.58
        arr[:, g, :] *= 0.58
    arr += rng.normal(0, 3.5, (h, w, 3))
    return p.texture('ma_redmat', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_tatami():
    """Fine woven rush-straw tatami mat for the tea corner (warm golden-green straw, NOT dirt)."""
    rng = np.random.RandomState(103)
    w, h = 128, 128
    arr = np.zeros((h, w, 3), dtype=float)
    arr[:, :] = (188, 174, 124)
    for y in range(h):
        arr[y, :, :] += (6 if y % 2 == 0 else -5) + rng.uniform(-3, 3)
    # Indigo cloth border along left & right edges
    arr[:, :6, :] = (36, 48, 72)
    arr[:, -6:, :] = (36, 48, 72)
    arr += rng.normal(0, 2.5, (h, w, 3))
    return p.texture('ma_tatami', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_plaster():
    """Warm aged sand-lime plaster wall texture."""
    rng = np.random.RandomState(104)
    w, h = 128, 128
    yy, xx = np.mgrid[0:h, 0:w]
    base = np.ones((h, w, 3), dtype=float) * np.array([232, 220, 194])
    base += (np.sin(xx * 0.07) * np.sin(yy * 0.05))[:, :, None] * 5.0
    base += rng.normal(0, 4.0, (h, w, 3))
    return p.texture('ma_plaster', Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)), plain=True)


def make_shoji():
    """Translucent-looking cream washi paper with subtle mulberry fiber grain."""
    rng = np.random.RandomState(105)
    w, h = 128, 128
    arr = np.ones((h, w, 3), dtype=float) * np.array([246, 239, 218])
    arr += rng.normal(0, 3.0, (h, w, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(38):
        x0, y0 = rng.randint(0, w), rng.randint(0, h)
        dx, dy = rng.randint(-12, 13), rng.randint(-8, 9)
        d.line((x0, y0, x0 + dx, y0 + dy), fill=(228, 218, 192), width=1)
    # Crisp dark cedar kumiko grid baked cleanly into the panel
    dark = (62, 40, 26)
    d.rectangle((0, 0, w - 1, h - 1), outline=dark, width=6)
    for x in (42, 85):
        d.line((x, 0, x, h - 1), fill=dark, width=4)
    for y in (26, 52, 78, 104):
        d.line((0, y, w - 1, y), fill=dark, width=3)
    return p.texture('ma_shoji', img)


def make_cedar():
    """Dark oiled cedar timber for beams, columns, shrine, racks."""
    rng = np.random.RandomState(106)
    w, h = 128, 128
    arr = np.ones((h, w, 3), dtype=float) * np.array([76, 49, 32])
    for y in range(h):
        arr[y, :, :] += rng.uniform(-6, 6) + math.sin(y * 0.14) * 3
    arr += rng.normal(0, 3.0, (h, w, 3))
    return p.texture('ma_cedar', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def make_wood_light():
    """Pale polished oak/ash for staffs, training dummies, and tea table trim."""
    rng = np.random.RandomState(107)
    w, h = 64, 64
    arr = np.ones((h, w, 3), dtype=float) * np.array([184, 142, 92])
    for y in range(h):
        arr[y, :, :] += rng.uniform(-5, 5)
    arr += rng.normal(0, 2.5, (h, w, 3))
    return p.texture('ma_woodlt', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


def draw_brush_glyph(d, cx, cy, size, colour, seed=0):
    """Draw a crisp invented calligraphic brushstroke emblem (not any real script)."""
    rng = np.random.RandomState(seed)
    s = size
    w = max(4, int(s * 0.13))
    # Balance of horizontal bar, spine, sweeping legs, and inner mark
    if seed % 4 == 0:
        d.line((cx - s * 0.42, cy - s * 0.34, cx + s * 0.42, cy - s * 0.30), fill=colour, width=w)
        d.line((cx, cy - s * 0.48, cx - s * 0.02, cy + s * 0.46), fill=colour, width=w + 1)
        d.line((cx - s * 0.36, cy + s * 0.02, cx + s * 0.38, cy - s * 0.02), fill=colour, width=max(3, w - 1))
        d.arc((cx - s * 0.40, cy - s * 0.10, cx + s * 0.02, cy + s * 0.48), 95, 180, fill=colour, width=max(3, w - 1))
        d.line((cx + s * 0.04, cy + s * 0.04, cx + s * 0.42, cy + s * 0.42), fill=colour, width=w)
    elif seed % 4 == 1:
        d.ellipse((cx - s * 0.24, cy - s * 0.38, cx + s * 0.24, cy + s * 0.02), outline=colour, width=w)
        d.line((cx - s * 0.40, cy - s * 0.18, cx + s * 0.40, cy - s * 0.18), fill=colour, width=max(3, w - 1))
        d.line((cx, cy - s * 0.48, cx, cy + s * 0.46), fill=colour, width=w + 1)
        d.line((cx - s * 0.34, cy + s * 0.28, cx + s * 0.34, cy + s * 0.28), fill=colour, width=w)
        d.line((cx - s * 0.44, cy + s * 0.46, cx + s * 0.44, cy + s * 0.44), fill=colour, width=w)
    elif seed % 4 == 2:
        d.line((cx - s * 0.36, cy - s * 0.40, cx + s * 0.36, cy - s * 0.40), fill=colour, width=w)
        d.line((cx - s * 0.28, cy - s * 0.40, cx - s * 0.28, cy + s * 0.24), fill=colour, width=w)
        d.line((cx + s * 0.28, cy - s * 0.40, cx + s * 0.28, cy + s * 0.24), fill=colour, width=w)
        d.line((cx - s * 0.34, cy - s * 0.06, cx + s * 0.34, cy - s * 0.06), fill=colour, width=max(3, w - 1))
        d.line((cx - s * 0.44, cy + s * 0.30, cx + s * 0.44, cy + s * 0.28), fill=colour, width=w + 1)
        d.line((cx - s * 0.08, cy + s * 0.32, cx - s * 0.26, cy + s * 0.48), fill=colour, width=max(3, w - 2))
        d.line((cx + s * 0.08, cy + s * 0.32, cx + s * 0.28, cy + s * 0.48), fill=colour, width=max(3, w - 2))
    else:
        d.line((cx - s * 0.40, cy - s * 0.22, cx + s * 0.40, cy - s * 0.28), fill=colour, width=w)
        d.line((cx - s * 0.08, cy - s * 0.46, cx - s * 0.08, cy + s * 0.40), fill=colour, width=w)
        d.line((cx - s * 0.38, cy + s * 0.06, cx + s * 0.38, cy + s * 0.02), fill=colour, width=max(3, w - 1))
        d.polygon([(cx, cy + s * 0.14), (cx - s * 0.28, cy + s * 0.44), (cx + s * 0.28, cy + s * 0.44)], outline=colour, width=max(3, w - 2))


def make_scroll():
    """Hanging vertical calligraphy scroll inside the tokonoma shrine alcove."""
    w, h = 256, 512
    img = Image.new('RGB', (w, h), (138, 122, 92))  # muted gold-tan silk brocade mount
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, w - 11, h - 11), outline=(72, 52, 34), width=6)
    # Inner aged ivory paper
    d.rectangle((30, 56, w - 31, h - 56), fill=(242, 232, 208), outline=(112, 88, 56), width=3)
    # Crisp invented brushstroke glyphs in vertical stack
    draw_brush_glyph(d, w // 2, 146, 98, (28, 24, 22), seed=0)
    draw_brush_glyph(d, w // 2, 272, 98, (28, 24, 22), seed=1)
    draw_brush_glyph(d, w // 2, 386, 86, (28, 24, 22), seed=3)
    # Small red artist seal stamp
    d.rectangle((w - 72, 396, w - 46, 422), fill=(168, 36, 30))
    d.rectangle((w - 69, 399, w - 49, 419), outline=(242, 232, 208), width=2)
    d.line((w - 64, 405, w - 54, 413), fill=(242, 232, 208), width=2)
    return p.texture('ma_scroll', img)


def make_banner(name, bg, fg, accent, seed):
    """Vertical silk dojo banner with invented geometric brush signs."""
    w, h = 256, 512
    img = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, w - 11, h - 11), outline=accent, width=6)
    d.rectangle((22, 22, w - 23, h - 23), outline=fg, width=2)
    # Stylized sun/crane ring crest at top
    d.ellipse((w // 2 - 42, 50, w // 2 + 42, 134), outline=accent, width=5)
    d.ellipse((w // 2 - 14, 78, w // 2 + 14, 106), fill=fg)
    # Two bold invented brush symbols
    draw_brush_glyph(d, w // 2, 235, 92, fg, seed=seed)
    draw_brush_glyph(d, w // 2, 365, 92, fg, seed=seed + 1)
    # Red seal square at bottom
    d.rectangle((w // 2 - 14, 434, w // 2 + 14, 462), fill=(168, 42, 34))
    return p.texture(name, img)


def make_crest():
    """Circular wooden plaque with stylized crane ring crest."""
    w, h = 256, 256
    img = Image.new('RGB', (w, h), (38, 28, 24))
    d = ImageDraw.Draw(img)
    d.ellipse((14, 14, w - 15, h - 15), outline=GOLD, width=8)
    d.ellipse((34, 34, w - 35, h - 35), outline=CRIMSON, width=10)
    # Stylized wings of a crane (pure simple geometric arcs)
    d.polygon([(128, 72), (56, 128), (108, 122), (128, 178), (148, 122), (200, 128)], fill=(238, 228, 206))
    d.ellipse((118, 60, 138, 80), fill=CRIMSON)
    d.text((128, 204), 'TSURU-KAN', font=font(18, 'georgiab'), fill=GOLD, anchor='mm')
    return p.texture('ma_crest', img)


def make_notice():
    """Framed class schedule and rules board + one tiny handwritten lost-sneaker note."""
    w, h = 512, 512
    img = Image.new('RGB', (w, h), (236, 226, 202))
    d = ImageDraw.Draw(img)
    d.rectangle((6, 6, w - 7, h - 7), outline=CEDAR, width=10)
    d.rectangle((22, 22, w - 23, 80), fill=CRIMSON)
    d.text((w // 2, 51), 'TSURU-KAN DOJO  -  SAN FIERRO', font=font(24, 'georgiab'), fill=(244, 236, 214), anchor='mm')
    lines = [
        'CLASS SCHEDULE  (1992)',
        'Tue & Thu    6:00 PM  -  Foundations',
        'Wed & Fri    7:00 PM  -  Forms & Staff',
        'Saturday    10:00 AM  -  Open Mat',
        '',
        '1. Remove shoes at the door.',
        '2. Bow toward the shrine on entry.',
        '3. Keep voices low near tea corner.',
    ]
    for i, ln in enumerate(lines):
        y = 122 + i * 38
        col = CRIMSON if i == 0 else INK
        fnt = font(20, 'arialbd') if i == 0 else font(18, 'arial')
        d.text((40, y), ln, font=fnt, fill=col, anchor='lm')
    # One small pinned yellow handwritten note (subtle joke matching the lone blue sneaker)
    d.rectangle((306, 336, 484, 480), fill=(246, 232, 146), outline=(170, 152, 80), width=2)
    d.ellipse((391, 344, 399, 352), fill=(176, 42, 38))
    d.text((395, 372), 'LOST SHOE', font=font(17, 'arialbd'), fill=(142, 34, 30), anchor='mm')
    d.text((395, 400), '1 left blue sneaker', font=font(15, 'arial'), fill=INK, anchor='mm')
    d.text((395, 424), 'size 10. Bring back', font=font(15, 'arial'), fill=INK, anchor='mm')
    d.text((395, 448), 'my sandal. - Kenji', font=font(15, 'arial'), fill=INK, anchor='mm')
    return p.texture('ma_notice', img)


def make_ext_sign():
    """Subtle tasteful dark wood-and-gold exterior hanging sign above the South entrance."""
    w, h = 512, 128
    img = Image.new('RGB', (w, h), (38, 24, 18))
    d = ImageDraw.Draw(img)
    d.rectangle((5, 5, w - 6, h - 6), outline=GOLD, width=5)
    d.text((w // 2, 50), 'TSURU-KAN DOJO', font=font(36, 'georgiab'), fill=(244, 232, 200), anchor='mm')
    d.text((w // 2, 92), 'TRADITIONAL MARTIAL ARTS', font=font(18, 'arialbd'), fill=GOLD, anchor='mm')
    return p.texture('ma_extsign', img)


def make_lantern_paper():
    """Warm glowing mulberry paper texture for box lanterns."""
    rng = np.random.RandomState(108)
    w, h = 64, 64
    arr = np.ones((h, w, 3), dtype=float) * np.array([255, 230, 178])
    arr += rng.normal(0, 4.0, (h, w, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w - 1, h - 1), outline=(58, 36, 22), width=4)
    d.line((0, h // 2, w - 1, h // 2), fill=(58, 36, 22), width=3)
    d.line((w // 2, 0, w // 2, h - 1), fill=(58, 36, 22), width=3)
    return p.texture('ma_lant', img)


def make_beam():
    """Deep charred walnut timber exclusively for overhead ceiling beams."""
    rng = np.random.RandomState(110)
    w, h = 128, 128
    arr = np.ones((h, w, 3), dtype=float) * np.array([58, 36, 24])
    for y in range(h):
        arr[y, :, :] += rng.uniform(-5, 5) + math.sin(y * 0.16) * 2.5
    arr += rng.normal(0, 2.5, (h, w, 3))
    return p.texture('ma_beam', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


FLOOR_T = make_wood_floor()
MAT_T = make_red_mat()
TATAMI_T = make_tatami()
PLASTER_T = make_plaster()
SHOJI_T = make_shoji()
CEDAR_T = make_cedar()
BEAM_T = make_beam()
WOODLT_T = make_wood_light()
SCROLL_T = make_scroll()
BANNER_R = make_banner('ma_banr', CRIMSON, (242, 228, 194), GOLD, 0)
BANNER_B = make_banner('ma_banb', INDIGO, (240, 232, 210), GOLD, 2)
CREST_T = make_crest()
NOTICE_T = make_notice()
EXTSIGN_T = make_ext_sign()
LANT_T = make_lantern_paper()

# ---------------------------------------------------------------------------------------------------- room shell & beams
shell = sets.Set(p, 'dojo shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def solid_wall_faces(axis, at, a0, a1, facing, holes=(), texture=PLASTER_T, colour=(244, 234, 214), tile_sz=1.8):
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, hh: (at, u, hh) if axis == 0 else (u, at, hh)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, texture, colour, tile_sz)
            z = max(z, g1)


def solid_wall_col(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.08 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Main polished wooden floor extending seamlessly into both door reveals
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 1.45)
flat(-13.51, WEST_DOOR_RAW[0], X0, WEST_DOOR_RAW[1], F, True, FLOOR_T, 1.45)
flat(SOUTH_DOOR_RAW[0], Y0 - 0.25, SOUTH_DOOR_RAW[1], Y0, F, True, FLOOR_T, 1.45)
# Solid threshold steps outside both doors so the 9.3 cm step up from the sidewalk has zero gap
m.box((-13.53, WEST_DOOR_RAW[0], -7.46), (X0 + 0.01, WEST_DOOR_RAW[1], F - 0.002), CEDAR_T, (118, 92, 70))
m.box((SOUTH_DOOR_RAW[0], -16.00, -7.46), (SOUTH_DOOR_RAW[1], Y0 + 0.01, F - 0.002), CEDAR_T, (118, 92, 70))

# Floor collision slab (covers main room + door thresholds cleanly)
m.solid((X0 - 0.27, Y0 - 0.27, F - 0.14), (X1, Y1, F))

# ---------------------------------------------------------------------------------------------------- indoor ceiling & beams
# Main ceiling slightly softer ivory plaster so hanging paper box lanterns glow warmly!
flat(X0, Y0, X1, Y1, H, False, PLASTER_T, 2.2, light=1.05, colour=(240, 230, 208))

# Four room walls
west_holes = [(WEST_DOOR_RAW[0], WEST_DOOR_RAW[1], F, WEST_DOOR_RAW[2])] + [(a, b, SILL, HEAD) for a, b in (WEST_WIN_1, WEST_WIN_2)]
south_holes = [(SOUTH_DOOR_RAW[0], SOUTH_DOOR_RAW[1], F, SOUTH_DOOR_RAW[2])] + [(a, b, SILL, HEAD) for a, b in (SOUTH_WIN_1, SOUTH_WIN_2)]

solid_wall_faces(0, X0, Y0, Y1, 1, west_holes)
solid_wall_faces(1, Y0, X0, X1, 1, south_holes)
solid_wall_faces(0, X1, Y0, Y1, -1)
solid_wall_faces(1, Y1, X0, X1, -1)

solid_wall_col(0, X0, Y0, Y1, -1, west_holes)
solid_wall_col(1, Y0, X0, X1, -1, south_holes)
solid_wall_col(0, X1, Y0, Y1, 1)
solid_wall_col(1, Y1, X0, X1, 1)

# Heavy dark walnut ceiling beams running N-S and cross rafters running E-W
for bx in (-11.35, -8.85, -6.35, -3.85):
    m.box((bx - 0.11, Y0 + 0.01, BEAM_B), (bx + 0.11, Y1 - 0.01, H), BEAM_T, (205, 188, 170))
for by in (-13.60, -11.30, -9.00, -6.70):
    m.box((X0 + 0.01, by - 0.07, H - 0.13), (X1 - 0.01, by + 0.07, H), BEAM_T, (215, 198, 180))
# Perimeter ceiling beam frieze & dark cedar baseboards
m.box((X0, Y0, H - 0.14), (X0 + 0.10, Y1, H), BEAM_T, (200, 182, 165))
m.box((X1 - 0.10, Y0, H - 0.14), (X1, Y1, H), BEAM_T, (200, 182, 165))
m.box((X0, Y0, H - 0.14), (X1, Y0 + 0.10, H), BEAM_T, (200, 182, 165))
m.box((X0, Y1 - 0.10, H - 0.14), (X1, Y1, H), BEAM_T, (200, 182, 165))
# Corner timber posts
for px in (X0, X1 - 0.12):
    for py in (Y0, Y1 - 0.12):
        m.box((px, py, F), (px + 0.12, py + 0.12, H), CEDAR_T, (190, 170, 150))
# Timber skirting boards on solid East & North walls
m.box((X1 - 0.03, Y0, F), (X1, Y1, F + 0.12), CEDAR_T, (190, 170, 150))
m.box((X0, Y1 - 0.03, F), (X1, Y1, F + 0.12), CEDAR_T, (190, 170, 150))

# Raised crimson training mat with dark walnut border trim
m.box((MX0 - 0.06, MY0 - 0.06, F), (MX1 + 0.06, MY1 + 0.06, MAT_Z - 0.002), CEDAR_T, (150, 130, 110))
m.face([(MX0, MY0, MAT_Z), (MX1, MY0, MAT_Z), (MX1, MY1, MAT_Z), (MX0, MY1, MAT_Z)],
       (0, 0, 1), MAT_T, (255, 255, 255), 1.5, light=1.08)
m.solid((MX0, MY0, F), (MX1, MY1, MAT_Z))

# Woven straw tatami mat in the sunlit SW Tea Corner (warm gold-tan, indigo border)
TX0, TX1, TY0, TY1 = -12.88, -10.58, -15.36, -13.38
m.face([(TX0, TY0, F + 0.018), (TX1, TY0, F + 0.018), (TX1, TY1, F + 0.018), (TX0, TY1, F + 0.018)],
       (0, 0, 1), TATAMI_T, (255, 255, 255), fit=True)
m.box((TX0 - 0.04, TY0 - 0.04, F), (TX1 + 0.04, TY1 + 0.04, F + 0.016), CEDAR_T, (140, 115, 92))

# Full sliding white shoji paper screens along the NORTH wall (Y1 = -4.90)
# Leave 0.35 m clear beside West door edge so it looks framed by timber posts
SHOJI_X0, SHOJI_X1 = -12.50, -2.90
n_panels = 6
pw = (SHOJI_X1 - SHOJI_X0) / n_panels
m.box((SHOJI_X0 - 0.06, Y1 - 0.09, F), (SHOJI_X1 + 0.06, Y1 - 0.01, F + 0.07), CEDAR_T, (190, 170, 150))  # bottom track
m.box((SHOJI_X0 - 0.06, Y1 - 0.09, F + 2.26), (SHOJI_X1 + 0.06, Y1 - 0.01, F + 2.34), CEDAR_T, (190, 170, 150))  # top track
for i in range(n_panels):
    u0 = SHOJI_X0 + i * pw + 0.02
    u1 = SHOJI_X0 + (i + 1) * pw - 0.02
    sy = Y1 - 0.055 if i % 2 == 0 else Y1 - 0.035
    # Solid lower kick panel + crisp glowing shoji lattice screen above
    m.box((u0, sy - 0.012, F + 0.07), (u1, sy + 0.012, F + 0.42), CEDAR_T, (200, 180, 160))
    m.face([(u0, sy - 0.014, F + 0.42), (u1, sy - 0.014, F + 0.42), (u1, sy - 0.014, F + 2.26), (u0, sy - 0.014, F + 2.26)],
           (0, -1, 0), SHOJI_T, (255, 252, 244), fit=True, light=1.18)
    # Cedar vertical stile between panels
    m.box((u1, Y1 - 0.08, F + 0.07), (u1 + 0.04, Y1 - 0.01, F + 2.26), CEDAR_T, (190, 170, 150))

# Flanking shoji screens on the EAST wall (X1 = -2.45), left and right of the shrine alcove (-11.95 .. -8.65)
for sy0, sy1 in ((-14.95, -12.10), (-8.50, -5.65)):
    m.box((X1 - 0.09, sy0 - 0.05, F), (X1 - 0.01, sy1 + 0.05, F + 0.07), CEDAR_T, (190, 170, 150))
    m.box((X1 - 0.09, sy0 - 0.05, F + 2.26), (X1 - 0.01, sy1 + 0.05, F + 2.34), CEDAR_T, (190, 170, 150))
    half = (sy0 + sy1) / 2
    for u0, u1, off in ((sy0, half - 0.02, -0.055), (half + 0.02, sy1, -0.035)):
        m.box((X1 + off - 0.012, u0, F + 0.07), (X1 + off + 0.012, u1, F + 0.42), CEDAR_T, (200, 180, 160))
        m.face([(X1 + off - 0.014, u0, F + 0.42), (X1 + off - 0.014, u1, F + 0.42), (X1 + off - 0.014, u1, F + 2.26), (X1 + off - 0.014, u0, F + 2.26)],
               (-1, 0, 0), SHOJI_T, (255, 252, 244), fit=True, light=1.18)

m.make()

# ---------------------------------------------------------------------------------------------------- windows & real doors
sets.glass(p)
frames = sets.Set(p, 'window frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'window panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner):
    def bar(u0, u1, w0, w1, deep=0.04, at=pane_at):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, CEDAR_T, (185, 165, 145))

    bar(a0, a1, z0, z0 + 0.05)
    bar(a0, a1, z1 - 0.05, z1)
    bar(a0, a1, z1 - 0.48, z1 - 0.43)                  # transom rail matching ws_japwin
    bar(a0, a0 + 0.05, z0, z1)
    bar(a1 - 0.05, a1, z0, z1)
    # Clean mullion divisions so large storefronts feel traditionally proportioned
    n_div = 3 if (a1 - a0) > 3.0 else 2
    for i in range(1, n_div):
        u = a0 + (a1 - a0) * i / n_div
        bar(u - 0.025, u + 0.025, z0, z1, deep=0.03)
    # Clear see-through glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)]
    normal = (1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)
    # Interior cedar windowsill
    low, high = [0, 0, z0 - 0.045], [0, 0, z0 + 0.005]
    low[axis], high[axis] = sorted((inner, inner + (0.07 if axis == 0 else 0.07)))
    low[1 - axis], high[1 - axis] = a0 - 0.04, a1 + 0.04
    frames.mesh.box(low, high, CEDAR_T, (205, 180, 155))


for a, b in (WEST_WIN_1, WEST_WIN_2):
    build_window(0, a, b, SILL, HEAD, WEST_GLASS, X0)
for a, b in (SOUTH_WIN_1, SOUTH_WIN_2):
    build_window(1, a, b, SILL, HEAD, SOUTH_GLASS, Y0)

# Dark cedar jambs, sidelights & transoms filling the 1.54 x 2.53 painted door openings around the 0.95 x 2.10 portal leaves
# Extend jambs/transoms 3.0 cm past the leaf edges so the closed leaf overlaps the frame cleanly on left, right, and top
# West Door: hinge y = -7.02, leaf spans -7.02 .. -6.07
frames.mesh.box((-13.50, WEST_DOOR_RAW[0], -7.45), (X0 - 0.01, WEST_DOOR_H + 0.03, WEST_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)
frames.mesh.box((-13.50, WEST_DOOR_H + DOOR_W - 0.03, -7.45), (X0 - 0.01, WEST_DOOR_RAW[1], WEST_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)
frames.mesh.box((-13.50, WEST_DOOR_H + 0.03, F + DOOR_H - 0.03), (X0 - 0.01, WEST_DOOR_H + DOOR_W - 0.03, WEST_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)
# South Door: hinge x = -7.12, leaf spans -7.12 .. -6.17
frames.mesh.box((SOUTH_DOOR_RAW[0], -15.97, -7.45), (SOUTH_DOOR_H + 0.03, Y0 - 0.01, SOUTH_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)
frames.mesh.box((SOUTH_DOOR_H + DOOR_W - 0.03, -15.97, -7.45), (SOUTH_DOOR_RAW[1], Y0 - 0.01, SOUTH_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)
frames.mesh.box((SOUTH_DOOR_H + 0.03, -15.97, F + DOOR_H - 0.03), (SOUTH_DOOR_H + DOOR_W - 0.03, Y0 - 0.01, SOUTH_DOOR_RAW[2] + 0.01), CEDAR_T, (180, 160, 140), solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# Slim dark-wood-and-brass see-through portal doors (0.95 x 2.10 m) centered in the thick outer wall reveals
west_door = p.door('portal', (-13.38, WEST_DOOR_H, F), 90)
south_door = p.door('portal', (SOUTH_DOOR_H, -15.85, F), 0)

# Exterior hanging dojo sign above the South main entrance (matching the dark facade trim)
_sw, _sh, _sd = 1.68, 0.42, 0.04
_sv = np.array([
    [-_sw / 2, -_sd, 2.28], [_sw / 2, -_sd, 2.28], [_sw / 2, -_sd, 2.28 + _sh], [-_sw / 2, -_sd, 2.28 + _sh],
    [-_sw / 2, 0.005, 2.28], [_sw / 2, 0.005, 2.28], [_sw / 2, 0.005, 2.28 + _sh], [-_sw / 2, 0.005, 2.28 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('ma_extsign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(CEDAR_T, (180, 160, 140, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (-6.60, -15.98, F))

# ---------------------------------------------------------------------------------------------------- cut mission_08_sfs
ROOM_CUT = ((X0 - 0.02, Y0 - 0.02, F - 0.05), (X1 + 0.02, Y1 + 0.02, H + 0.06))
vis_holes = [
    ((-13.60, WEST_DOOR_RAW[0], -7.46), (X0 + 0.02, WEST_DOOR_RAW[1], WEST_DOOR_RAW[2])),
    ((SOUTH_DOOR_RAW[0], -16.07, -7.46), (SOUTH_DOOR_RAW[1], Y0 + 0.02, SOUTH_DOOR_RAW[2])),
]
vis_holes += [((-13.60, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in (WEST_WIN_1, WEST_WIN_2)]
vis_holes += [((a, -16.07, SILL), (b, Y0 + 0.02, HEAD)) for a, b in (SOUTH_WIN_1, SOUTH_WIN_2)]

col_holes = [
    ((-13.70, WEST_DOOR_RAW[0], -7.50), (X0 + 0.02, WEST_DOOR_RAW[1], WEST_DOOR_RAW[2] + 0.02)),
    ((SOUTH_DOOR_RAW[0], -16.17, -7.50), (SOUTH_DOOR_RAW[1], Y0 + 0.02, SOUTH_DOOR_RAW[2] + 0.02)),
]
col_holes += [((-13.70, a, SILL), (X0 + 0.02, b, HEAD)) for a, b in (WEST_WIN_1, WEST_WIN_2)]
col_holes += [((a, -16.17, SILL), (b, Y0 + 0.02, HEAD)) for a, b in (SOUTH_WIN_1, SOUTH_WIN_2)]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_CUT, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Line window & door reveals with dark building stone/trim matching mission_08_sfs
TRIM_TEX = 'ws_apartmentmankyb2'
parts.append(cut.frame((-13.508, WEST_DOOR_RAW[0], -7.45), (X0, WEST_DOOR_RAW[1], WEST_DOOR_RAW[2]), 0, TRIM_TEX, uv=0.5))
parts.append(cut.frame((SOUTH_DOOR_RAW[0], -15.977, -7.45), (SOUTH_DOOR_RAW[1], Y0, SOUTH_DOOR_RAW[2]), 1, TRIM_TEX, uv=0.5))
for a, b in (WEST_WIN_1, WEST_WIN_2):
    parts.append(cut.frame((-13.508, a, SILL), (X0, b, HEAD), 0, TRIM_TEX, uv=0.5))
for a, b in (SOUTH_WIN_1, SOUTH_WIN_2):
    parts.append(cut.frame((a, -15.977, SILL), (b, Y0, HEAD), 1, TRIM_TEX, uv=0.5))

solid = cut.collision(B.collision, *ROOM_CUT, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- dojo furniture & props

def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False, solid_box=None):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        if solid_box is not None:
            s.mesh.solid(solid_box[0], solid_box[1])
        else:
            s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def make_shoe_pair(mesh, x, y, z, yaw_deg, col_upper, col_sole=(232, 228, 218), single=False):
    """Build a crisp real-size pair of 1992 street shoes (0.27 m long, 0.10 m wide) resting neatly on the floor."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)
    offsets = (0.0,) if single else (-0.068, 0.068)
    for lat in offsets:
        cx = x + (-sa) * lat
        cy = y + ca * lat
        # Build oriented shoe box helper via small rotated quads
        for z0, z1, hl, hw, colour in (
            (0.0, 0.022, 0.132, 0.048, col_sole),
            (0.022, 0.072, 0.120, 0.044, col_upper),
            (0.072, 0.095, 0.068, 0.040, col_upper),
        ):
            def rot(u, v):
                return (cx + ca * u - sa * v, cy + sa * u + ca * v)
            # Toe slightly narrower at +u
            p0 = (*rot(-hl, -hw), z + z0)
            p1 = (*rot(hl, -hw * 0.85), z + z0)
            p2 = (*rot(hl, hw * 0.85), z + z0)
            p3 = (*rot(-hl, hw), z + z0)
            q0 = (p0[0], p0[1], z + z1)
            q1 = (p1[0], p1[1], z + z1)
            q2 = (p2[0], p2[1], z + z1)
            q3 = (p3[0], p3[1], z + z1)
            mesh.face([q0, q1, q2, q3], (0, 0, 1), PLASTER_T, colour, 0.3)
            for a0, a1, b1, b0 in ((p0, p1, q1, q0), (p1, p2, q2, q1), (p2, p3, q3, q2), (p3, p0, q0, q3)):
                ex, ey = a1[0] - a0[0], a1[1] - a0[1]
                ln = max(1e-6, math.hypot(ex, ey))
                mesh.face([a0, a1, b1, b0], (ey / ln, -ex / ln, 0), PLASTER_T, colour, 0.3)


# 1) SHRINE (KAMIDANA / TOKONOMA) centered on East wall (X1 = -2.45, y = -10.30)
# Set facing = 180 -> Set local -y points WEST into room, +x points SOUTH, -x points NORTH
# Low authentic 0.24 m tokonoma dais (keeps below seat-detection height & looks dignified!)
DAIS_Z = 0.24
shr = sets.Set(p, 'shrine tokonoma', (X1, -10.30, F), 180, 10)
sm = shr.mesh
# Outer dark cedar alcove posts, lintel, and top frieze
sm.box((-1.62, -0.78, 0.0), (1.62, -0.01, DAIS_Z - 0.04), CEDAR_T, (185, 165, 145))          # raised wooden dais
sm.box((-1.66, -0.82, DAIS_Z - 0.04), (1.66, -0.01, DAIS_Z), CEDAR_T, (210, 185, 160))       # smooth dais cap
sm.box((-1.62, -0.76, DAIS_Z), (-1.48, -0.01, 2.52), CEDAR_T, (180, 160, 140))              # north pillar
sm.box((1.48, -0.76, DAIS_Z), (1.62, -0.01, 2.52), CEDAR_T, (180, 160, 140))                # south pillar
sm.box((-1.62, -0.76, 2.34), (1.62, -0.01, 2.52), CEDAR_T, (180, 160, 140))               # lintel beam
# Warm cream recessed alcove back wall
sm.face([(-1.48, -0.03, DAIS_Z), (1.48, -0.03, DAIS_Z), (1.48, -0.03, 2.34), (-1.48, -0.03, 2.34)],
        (0, -1, 0), PLASTER_T, (244, 236, 214), 1.4, light=1.10)
# Hanging vertical calligraphy scroll centered in alcove (explicit face with exact UVs!)
sm.face([(-0.38, -0.068, 0.88), (0.38, -0.068, 0.88), (0.38, -0.068, 2.18), (-0.38, -0.068, 2.18)],
        (0, -1, 0), SCROLL_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.08)
sm.rod((-0.44, -0.065, 2.18), (0.44, -0.065, 2.18), 0.020, CEDAR_T, (160, 130, 105), sides=8)
sm.rod((-0.44, -0.065, 0.87), (0.44, -0.065, 0.87), 0.022, CEDAR_T, (160, 130, 105), sides=8)
# Gold silk hanger cord on scroll
sm.rod((-0.18, -0.06, 2.18), (0.0, -0.055, 2.28), 0.006, PLASTER_T, GOLD, sides=6)
sm.rod((0.18, -0.06, 2.18), (0.0, -0.055, 2.28), 0.006, PLASTER_T, GOLD, sides=6)
# Stepped dark-lacquer altar stand holding incense, candles, vase, bell & offering tray
ALT_Z = DAIS_Z + 0.42
sm.box((-0.68, -0.58, DAIS_Z), (0.68, -0.18, ALT_Z - 0.04), CEDAR_T, (150, 120, 95))
sm.box((-0.72, -0.62, ALT_Z - 0.04), (0.72, -0.14, ALT_Z), CEDAR_T, (170, 136, 108))
# Brass incense burner (koro) with pale ash + 3 glowing joss sticks + faint wispy smoke curls
sm.rod((0.0, -0.44, ALT_Z), (0.0, -0.44, ALT_Z + 0.10), 0.088, STEEL, BRASS, sides=12, end_radius=0.102)
sm.rod((0.0, -0.44, ALT_Z + 0.09), (0.0, -0.44, ALT_Z + 0.108), 0.082, PLASTER_T, (198, 194, 188), sides=10)
for ix, tilt in ((-0.028, -0.015), (0.0, 0.005), (0.026, 0.018)):
    sm.rod((ix, -0.44, ALT_Z + 0.105), (ix + tilt, -0.44, ALT_Z + 0.31), 0.005, CEDAR_T, (118, 86, 62), sides=6)
    sm.rod((ix + tilt, -0.44, ALT_Z + 0.31), (ix + tilt, -0.44, ALT_Z + 0.324), 0.007, PLASTER_T, (255, 118, 34), sides=6)
for sz, sx, sr in ((ALT_Z + 0.38, -0.01, 0.014), (ALT_Z + 0.48, 0.015, 0.018), (ALT_Z + 0.60, -0.008, 0.022)):
    sm.rod((sx, -0.44, sz), (sx + 0.01, -0.44, sz + 0.07), sr, PLASTER_T, (236, 232, 226), sides=6)
# Pair of brass candlesticks with cream candles & warm flames
for cx in (-0.44, 0.44):
    sm.rod((cx, -0.42, ALT_Z), (cx, -0.42, ALT_Z + 0.025), 0.055, STEEL, BRASS, sides=10)
    sm.rod((cx, -0.42, ALT_Z + 0.025), (cx, -0.42, ALT_Z + 0.08), 0.016, STEEL, BRASS, sides=8)
    sm.rod((cx, -0.42, ALT_Z + 0.08), (cx, -0.42, ALT_Z + 0.23), 0.018, PLASTER_T, (244, 234, 206), sides=8)
    sm.rod((cx, -0.42, ALT_Z + 0.23), (cx, -0.42, ALT_Z + 0.272), 0.010, PLASTER_T, (255, 204, 88), sides=6)
# Turned stoneware vase with slender green bamboo stalks & leaves (south side of dais)
sm.rod((-1.08, -0.42, DAIS_Z), (-1.08, -0.42, DAIS_Z + 0.14), 0.072, PLASTER_T, (214, 222, 214), sides=12, end_radius=0.112)
sm.rod((-1.08, -0.42, DAIS_Z + 0.14), (-1.08, -0.42, DAIS_Z + 0.30), 0.112, PLASTER_T, (224, 230, 222), sides=12, end_radius=0.058)
sm.vessel((-1.08, -0.42, DAIS_Z + 0.30), 0.08, 0.058, 0.068, 0.03, (230, 234, 226), (72, 108, 72))
for bx, by, bh in ((-1.10, -0.40, DAIS_Z + 0.88), (-1.05, -0.44, DAIS_Z + 1.04), (-1.09, -0.45, DAIS_Z + 0.76)):
    sm.rod((bx, by, DAIS_Z + 0.32), (bx + 0.02, by - 0.01, bh), 0.012, PLASTER_T, (78, 122, 68), sides=6)
    sm.box((bx + 0.02, by - 0.05, bh - 0.16), (bx + 0.16, by - 0.01, bh - 0.13), PLASTER_T, (84, 134, 66))
    sm.box((bx - 0.12, by - 0.03, bh - 0.09), (bx + 0.01, by + 0.01, bh - 0.06), PLASTER_T, (94, 144, 72))
# Rounded bronze singing bowl / meditation bell on red silk cushion + wooden striker (north side of dais)
sm.box((0.91, -0.53, DAIS_Z), (1.23, -0.25, DAIS_Z + 0.055), PLASTER_T, CRIMSON)
sm.rod((1.07, -0.39, DAIS_Z + 0.055), (1.07, -0.39, DAIS_Z + 0.09), 0.068, STEEL, BRASS, sides=12, end_radius=0.105)
sm.vessel((1.07, -0.39, DAIS_Z + 0.09), 0.08, 0.105, 0.112, 0.03, BRASS, (86, 68, 34), sides=12)
sm.rod((1.19, -0.55, DAIS_Z + 0.022), (1.30, -0.30, DAIS_Z + 0.022), 0.014, WOODLT_T, (200, 160, 110), sides=6)
# Lacquer offering tray with two rounded tangerines
sm.box((-0.24, -0.69, DAIS_Z), (0.24, -0.47, DAIS_Z + 0.025), PLASTER_T, (48, 22, 20))
for tx, col_t in ((-0.09, (228, 126, 36)), (0.09, (234, 136, 40))):
    sm.rod((tx, -0.58, DAIS_Z + 0.025), (tx, -0.58, DAIS_Z + 0.062), 0.028, PLASTER_T, col_t, sides=10, end_radius=0.044)
    sm.rod((tx, -0.58, DAIS_Z + 0.062), (tx, -0.58, DAIS_Z + 0.096), 0.044, PLASTER_T, col_t, sides=10, end_radius=0.022)
# Subtle warm recessed light sconce bar under lintel illuminating scroll
sm.box((-0.85, -0.50, 2.30), (0.85, -0.38, 2.34), LANT_T, (255, 232, 184), light=1.45)

sm.solid((-1.66, -0.82, 0.0), (1.66, 0.0, 2.52))
shr.occupies((-1.66, -0.82, 0.0), (1.66, 0.0, 2.52))
sm.make()

# 2) VERTICAL BANNERS with invented calligraphy flanking the shrine on East wall + 2 on North wall
def hang_banner(x, y, z_top, facing, tex, width=0.68, height=1.88, name='banner'):
    bs = sets.Set(p, name, (x, y, F), facing, 14)
    bm = bs.mesh
    zt = z_top - F
    zb = zt - height
    bm.face([(-width / 2, -0.055, zb), (width / 2, -0.055, zb), (width / 2, -0.055, zt), (-width / 2, -0.055, zt)],
            (0, -1, 0), tex, (255, 255, 255), fit=True, light=1.08)
    # Back face slightly behind so nothing disappears from oblique angle
    bm.rod((-width / 2 - 0.05, -0.05, zt), (width / 2 + 0.05, -0.05, zt), 0.018, CEDAR_T, (175, 148, 122), sides=8)
    bm.rod((-width / 2 - 0.05, -0.05, zb), (width / 2 + 0.05, -0.05, zb), 0.018, CEDAR_T, (175, 148, 122), sides=8)
    # Small gold silk cord hanger
    bm.rod((-0.24, -0.04, zt), (0.0, -0.03, zt + 0.16), 0.008, PLASTER_T, GOLD, sides=6)
    bm.rod((0.24, -0.04, zt), (0.0, -0.03, zt + 0.16), 0.008, PLASTER_T, GOLD, sides=6)
    bm.make()


hang_banner(X1 - 0.06, -12.60, F + 2.52, 180, BANNER_R, name='banner east south')
hang_banner(X1 - 0.06, -8.00, F + 2.52, 180, BANNER_B, name='banner east north')
hang_banner(-11.35, Y1 - 0.07, F + 2.52, 270, BANNER_B, width=0.62, height=1.74, name='banner north west')
hang_banner(-7.30, Y1 - 0.07, F + 2.52, 270, BANNER_R, width=0.62, height=1.74, name='banner north east')

# Circular crane crest plaque + spare coiled belts on the solid South pillar (x = -8.14)
def hang_flat(x, y, z, facing, tex, w, h, name):
    hs = sets.Set(p, name, (x, y, F), facing, 15)
    hz = z - F
    hs.mesh.face([(-w / 2, -0.03, hz - h / 2), (w / 2, -0.03, hz - h / 2),
                  (w / 2, -0.03, hz + h / 2), (-w / 2, -0.03, hz + h / 2)],
                 (0, -1, 0), tex, (255, 255, 255), fit=True, light=1.08)
    hs.mesh.make()


hang_flat(-8.14, Y0 + 0.01, F + 1.88, 90, CREST_T, 0.72, 0.72, 'south crest')
# Notice board with class schedule & subtle lost-shoe note on the West solid pillar (y = -10.48)
hang_flat(X0 + 0.01, -10.48, F + 1.66, 0, NOTICE_T, 0.96, 0.72, 'west notice')

# 3) WEAPON / STAFF RACKS (hardwood bo staffs & curved practice bokken swords)
def build_staff_rack(x, y, facing, name, count=7):
    rs = sets.Set(p, name, (x, y, F), facing, 18)
    rm = rs.mesh
    w = 1.68
    # Upright dark cedar stand
    rm.box((-w / 2, -0.34, 0.0), (w / 2, -0.04, 0.06), CEDAR_T, (185, 165, 145))          # base foot
    rm.box((-w / 2, -0.26, 0.06), (-w / 2 + 0.06, -0.10, 1.56), CEDAR_T, (185, 165, 145))  # left post
    rm.box((w / 2 - 0.06, -0.26, 0.06), (w / 2, -0.10, 1.56), CEDAR_T, (185, 165, 145))    # right post
    rm.box((-w / 2, -0.26, 0.52), (w / 2, -0.10, 0.58), CEDAR_T, (195, 175, 155))          # mid rail
    rm.box((-w / 2, -0.26, 1.24), (w / 2, -0.10, 1.30), CEDAR_T, (195, 175, 155))          # upper rail
    # Polished hardwood bo staffs standing neatly upright
    for i in range(count):
        sx = -w / 2 + 0.22 + i * ((w - 0.44) / max(1, count - 1))
        col_s = ((196, 150, 98), (168, 118, 72), (144, 96, 56), (210, 168, 116))[i % 4]
        rm.rod((sx, -0.18, 0.06), (sx, -0.18, 1.82 + (i % 2) * 0.06), 0.019, WOODLT_T, col_s, sides=8)
    rm.solid((-w / 2, -0.36, 0.0), (w / 2, 0.0, 1.86))
    rs.occupies((-w / 2, -0.36, 0.0), (w / 2, 0.0, 1.88))
    rm.make()


build_staff_rack(-9.25, Y1, 270, 'north staff rack', count=8)

# Bokken (wooden practice sword) horizontal wall rack on East wall, south of shrine (x=-2.45, y=-13.05)
bk = sets.Set(p, 'bokken rack', (X1, -13.05, F), 180, 19)
bkm = bk.mesh
bkm.box((-0.68, -0.34, 0.0), (0.68, -0.06, 0.06), CEDAR_T, (185, 165, 145))
for px in (-0.48, 0.48):
    bkm.box((px - 0.035, -0.26, 0.06), (px + 0.035, -0.12, 1.28), CEDAR_T, (185, 165, 145))
for idx, bz in enumerate((0.46, 0.72, 0.98, 1.20)):
    # Notched peg + horizontal wooden bokken sword with dark wrapped grip
    for px in (-0.48, 0.48):
        bkm.box((px - 0.025, -0.32, bz - 0.04), (px + 0.025, -0.24, bz + 0.02), CEDAR_T, (170, 145, 120))
    blade_col = (196, 152, 102) if idx % 2 == 0 else (136, 92, 56)
    bkm.rod((-0.60, -0.29, bz + 0.02), (0.34, -0.29, bz + 0.04), 0.022, WOODLT_T, blade_col, sides=7)
    bkm.rod((0.34, -0.29, bz + 0.04), (0.60, -0.29, bz + 0.04), 0.024, PLASTER_T, (38, 34, 32), sides=7)  # wrapped hilt
    bkm.rod((0.33, -0.29, bz + 0.04), (0.36, -0.29, bz + 0.04), 0.046, CEDAR_T, (60, 40, 28), sides=8)    # tsuba guard
bkm.solid((-0.68, -0.36, 0.0), (0.68, 0.0, 1.28))
bk.occupies((-0.68, -0.36, 0.0), (0.68, 0.0, 1.30))
bkm.make()

# 4) TWO WOODEN TRAINING FIGURES (Mook Yan Jong / Wing Chun wooden dummies) on cross-frame bases
def build_wooden_dummy(x, y, facing, name, seed=0):
    ds = sets.Set(p, name, (x, y, F), facing, seed)
    dm = ds.mesh
    # Heavy cross-timber base seated flat on the floor
    dm.box((-0.46, -0.46, 0.0), (0.46, -0.36, 0.075), CEDAR_T, (175, 150, 125))
    dm.box((-0.46, 0.36, 0.0), (0.46, 0.46, 0.075), CEDAR_T, (175, 150, 125))
    dm.box((-0.07, -0.46, 0.0), (0.07, 0.46, 0.075), CEDAR_T, (175, 150, 125))
    # Two vertical support legs + horizontal slat bars holding the trunk
    for lx in (-0.42, 0.42):
        dm.box((lx - 0.045, -0.05, 0.075), (lx + 0.045, 0.05, 1.48), CEDAR_T, (190, 165, 140))
    for sz in (0.72, 1.18):
        dm.box((-0.44, -0.035, sz), (0.44, 0.035, sz + 0.06), CEDAR_T, (185, 160, 135))
    # Main polished hardwood cylindrical trunk (with rounded cap)
    dm.rod((0.0, -0.10, 0.24), (0.0, -0.10, 1.66), 0.115, WOODLT_T, (198, 152, 100), sides=12)
    dm.rod((0.0, -0.10, 1.66), (0.0, -0.10, 1.71), 0.105, WOODLT_T, (214, 168, 114), sides=12, end_radius=0.06)
    # Three protruding tapered wooden arms (upper left, upper right, lower center)
    dm.rod((-0.02, -0.12, 1.32), (-0.18, -0.48, 1.35), 0.034, WOODLT_T, (188, 140, 88), sides=8, end_radius=0.022)
    dm.rod((0.02, -0.12, 1.24), (0.18, -0.48, 1.27), 0.034, WOODLT_T, (188, 140, 88), sides=8, end_radius=0.022)
    dm.rod((0.0, -0.12, 1.02), (0.0, -0.49, 1.04), 0.034, WOODLT_T, (188, 140, 88), sides=8, end_radius=0.022)
    # Bent wooden front leg kicking forward toward the pupil
    dm.rod((0.0, -0.14, 0.64), (0.0, -0.34, 0.44), 0.044, WOODLT_T, (182, 134, 82), sides=8)
    dm.rod((0.0, -0.34, 0.44), (0.0, -0.48, 0.14), 0.040, WOODLT_T, (182, 134, 82), sides=8)
    dm.solid((-0.46, -0.48, 0.0), (0.46, 0.46, 1.72))
    ds.occupies((-0.46, -0.48, 0.0), (0.46, 0.46, 1.75))
    dm.make()


build_wooden_dummy(-6.05, -5.85, 270, 'wooden dummy 1', seed=20)
build_wooden_dummy(-4.20, -5.85, 270, 'wooden dummy 2', seed=21)

# Heavy hanging canvas punching bag in NE corner area (hung cleanly from bottom of dark cedar beam!)
# s.game() places model bottom at z: so z = F + 0.42 puts bottom 0.42 m above floor & top at F + 2.86 = -4.50 (right under BEAM_B = -4.48!)
pb_x, pb_y = -3.45, -7.25
prop(1985, pb_x, pb_y, 0, z=F + 0.42, collide=True, solid_box=((-0.26, -0.26, 0.0), (0.26, 0.26, 2.30)))

# 5) 3-PANEL FOLDING SHOJI SCREEN neatly tucked in SE corner shielding folded extra training mats
fold = sets.Set(p, 'folding shoji', (-3.02, -14.68, F), 135, 25)
fm = fold.mesh
for i, (px0, py0, px1, py1) in enumerate((
    (-0.62, 0.10, -0.21, -0.04),
    (-0.21, -0.04, 0.21, 0.06),
    (0.21, 0.06, 0.62, -0.06),
)):
    dx, dy = px1 - px0, py1 - py0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    # Lower wood kick board + crisp shoji paper face on both sides
    fm.face([(px0, py0, 0.0), (px1, py1, 0.0), (px1, py1, 0.36), (px0, py0, 0.36)], (nx, ny, 0), CEDAR_T, (190, 170, 150), 0.8)
    fm.face([(px1, py1, 0.0), (px0, py0, 0.0), (px0, py0, 0.36), (px1, py1, 0.36)], (-nx, -ny, 0), CEDAR_T, (190, 170, 150), 0.8)
    fm.face([(px0, py0, 0.36), (px1, py1, 0.36), (px1, py1, 1.72), (px0, py0, 1.72)], (nx, ny, 0), SHOJI_T, (255, 252, 244), fit=True, light=1.12)
    fm.face([(px1, py1, 0.36), (px0, py0, 0.36), (px0, py0, 1.72), (px1, py1, 1.72)], (-nx, -ny, 0), SHOJI_T, (255, 252, 244), fit=True, light=1.12)
    fm.rod((px0, py0, 0.0), (px0, py0, 1.74), 0.022, CEDAR_T, (180, 160, 140), sides=6)
    if i == 2:
        fm.rod((px1, py1, 0.0), (px1, py1, 1.74), 0.022, CEDAR_T, (180, 160, 140), sides=6)
    fm.rod((px0, py0, 1.73), (px1, py1, 1.73), 0.022, CEDAR_T, (180, 160, 140), sides=6)
fm.solid((-0.65, -0.10, 0.0), (0.65, 0.12, 1.74))
fold.occupies((-0.65, -0.10, 0.0), (0.65, 0.12, 1.74))
fm.make()

# Folded spare crimson & navy training mats neatly tucked behind the folding shoji screen
spare = sets.Set(p, 'spare mats', (-2.95, -15.22, F), 180, 26)
spare.mesh.box((-0.34, -0.46, 0.0), (0.34, 0.46, 0.12), MAT_T, (220, 220, 220))
spare.mesh.box((-0.32, -0.44, 0.12), (0.32, 0.44, 0.24), PLASTER_T, INDIGO)
spare.mesh.box((-0.30, -0.42, 0.24), (0.30, 0.42, 0.34), MAT_T, (240, 230, 230))
spare.mesh.solid((-0.34, -0.46, 0.0), (0.34, 0.46, 0.34))
spare.mesh.make()

# 6) ROWS OF SHOES AT BOTH DOORS (kept <= 0.30 m high so nothing crosses a window sill at z = -7.02!)
shoes = sets.Set(p, 'shoe racks', (0, 0, 0), 270, 30)
shm = shoes.mesh
# South entry slatted cedar shoe tray (along x = -5.72 .. -3.60, y = -15.48 .. -15.08, clear of folding shoji!)
shm.box((-5.72, -15.52, F), (-3.60, -15.10, F + 0.045), CEDAR_T, (185, 160, 136))
shm.box((-5.72, -15.52, F + 0.045), (-3.60, -15.48, F + 0.12), CEDAR_T, (185, 160, 136))
shoe_cols_south = [
    (46, 48, 52),     # black sneakers
    (226, 222, 212),  # white canvas shoes
    (112, 72, 48),    # brown leather loafers
    (148, 54, 48),    # burgundy trainers
    (68, 86, 112),    # denim canvas
    (92, 98, 76),     # olive slip-ons
]
for i, col in enumerate(shoe_cols_south):
    make_shoe_pair(shm, -5.52 + i * 0.31, -15.30, F + 0.045, 90, col)
# One lone blue left sneaker matching Kenji's note on the notice board!
make_shoe_pair(shm, -3.76, -15.30, F + 0.045, 78, (54, 98, 168), single=True)
shm.solid((-5.72, -15.52, F), (-3.60, -15.10, F + 0.16))

# West entry cedar shoe tray (along x = -13.06 .. -12.64, y = -9.45 .. -7.65, just south of West door!)
shm.box((-13.08, -9.52, F), (-12.66, -7.62, F + 0.045), CEDAR_T, (185, 160, 136))
shm.box((-13.08, -9.52, F + 0.045), (-13.04, -7.62, F + 0.12), CEDAR_T, (185, 160, 136))
shoe_cols_west = [
    (52, 54, 60),
    (218, 212, 200),
    (118, 78, 52),
    (58, 72, 96),
]
for i, col in enumerate(shoe_cols_west):
    make_shoe_pair(shm, -12.86, -9.18 + i * 0.42, F + 0.045, 0, col)
shm.solid((-13.08, -9.52, F), (-12.66, -7.62, F + 0.16))
shm.make()

# Small cedar shoe bench just east of South entrance mat (clear of folding shoji!)
bench = sets.Set(p, 'shoe bench', (-5.05, -14.62, F), 270, 31)
bm = bench.mesh
bm.box((-0.58, -0.18, 0.32), (0.58, 0.18, 0.37), CEDAR_T, (205, 178, 150))
for lx in (-0.50, 0.44):
    bm.box((lx, -0.15, 0.0), (lx + 0.06, 0.15, 0.32), CEDAR_T, (185, 160, 136))
bm.box((-0.48, -0.10, 0.12), (0.48, 0.10, 0.15), CEDAR_T, (185, 160, 136))
bm.solid((-0.58, -0.18, 0.0), (0.58, 0.18, 0.37))
bench.occupies((-0.58, -0.18, 0.0), (0.58, 0.18, 0.45))
bm.make()

# Glazed stoneware umbrella stand on West solid pillar side (between windows, y = -10.48)
umb = sets.Set(p, 'umbrella stand', (X0 + 0.24, -10.48, F), 0, 32)
um = umb.mesh
um.vessel((0.0, 0.0, 0.0), 0.48, 0.125, 0.148, 0.08, (64, 58, 52), (34, 28, 24), sides=12)
um.rod((-0.03, 0.02, 0.08), (-0.06, 0.05, 0.78), 0.016, PLASTER_T, INDIGO, sides=6)
um.rod((0.03, -0.02, 0.08), (0.06, -0.05, 0.74), 0.016, PLASTER_T, (132, 42, 38), sides=6)
um.solid((-0.15, -0.15, 0.0), (0.15, 0.15, 0.78))
umb.occupies((-0.15, -0.15, 0.0), (0.15, 0.15, 0.80))
um.make()

# 7) SUNLIT TEA CORNER (SW corner on the woven straw tatami mat: centered at -11.55, -14.35)
# Side-by-side traditional engawa layout: low walnut chabudai tea table between master (crimson) & guest (indigo) seats,
# both facing north out over the crimson training mat with wide unobstructed approaches!
TEA_X, TEA_Y = -11.55, -14.35
tea = sets.Set(p, 'tea table', (TEA_X, TEA_Y, F + 0.018), 270, 40)
tm = tea.mesh
# Low dark-walnut chabudai tea table (0.68 m x 0.52 m, 0.42 m high)
tm.box((-0.34, -0.26, 0.38), (0.34, 0.26, 0.42), CEDAR_T, (165, 132, 102))
tm.box((-0.29, -0.21, 0.33), (0.29, 0.21, 0.38), CEDAR_T, (145, 114, 88))
for lx in (-0.28, 0.22):
    for ly in (-0.20, 0.14):
        tm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.33), CEDAR_T, (145, 114, 88))
# Dark lacquer tea tray
tm.box((-0.24, -0.17, 0.42), (0.24, 0.17, 0.44), PLASTER_T, (44, 24, 22))
# Cast-iron teapot (kyusu) with curved handle & spout
tm.rod((-0.07, 0.02, 0.44), (-0.07, 0.02, 0.54), 0.080, STEEL, (46, 48, 52), sides=12, end_radius=0.064)
tm.rod((-0.07, 0.02, 0.54), (-0.07, 0.02, 0.562), 0.040, STEEL, (56, 58, 62), sides=10)
tm.rod((-0.07, 0.02, 0.562), (-0.07, 0.02, 0.582), 0.015, STEEL, BRASS, sides=8)
tm.rod((-0.14, 0.02, 0.48), (-0.21, 0.02, 0.535), 0.015, STEEL, (46, 48, 52), sides=8, end_radius=0.009)  # spout
tm.rod((0.01, 0.02, 0.50), (0.09, 0.02, 0.525), 0.012, WOODLT_T, (150, 108, 66), sides=8)                # side handle
# Three small ceramic tea cups (yunomi) filled with green tea
for cx, cy in ((0.13, 0.08), (0.13, -0.08), (-0.14, -0.10)):
    tm.vessel((cx, cy, 0.44), 0.072, 0.028, 0.036, 0.055, (218, 214, 202), (108, 128, 74))
# Small glazed dish with two rice crackers
tm.rod((0.26, -0.02, 0.42), (0.26, -0.02, 0.438), 0.062, PLASTER_T, (226, 224, 214), sides=10)
tm.rod((0.24, -0.04, 0.438), (0.24, -0.04, 0.456), 0.026, WOODLT_T, (214, 172, 106), sides=8)
tm.rod((0.28, 0.01, 0.438), (0.28, 0.01, 0.456), 0.026, WOODLT_T, (204, 158, 92), sides=8)

tm.solid((-0.34, -0.26, 0.0), (0.34, 0.26, 0.44))
tea.occupies((-0.34, -0.26, 0.0), (0.34, 0.26, 0.60))
tm.make()

# Two low cushioned dark-wood tea stools/chairs facing the tea table (north & south sides! Wait:
# Check TEA_Y = -14.37, TY0 = -15.36, TY1 = -13.38 -> north stool at -13.68 facing SOUTH, south stool at -15.02 facing NORTH?
# Wait: better place them EAST and WEST? No, south window is right behind -15.02, north is open room.
# Let's check clearance: north seat y = -13.64 (0.73 m north of table center, 0.38 m from table edge -14.02);
# south seat y = -15.10 (0.73 m south of table center, 0.38 m from table edge -14.72, 0.63 m north of South wall -15.73)!
# Wait: putting the Master on the SOUTH side (y = -15.06) facing NORTH (out over his whole dojo!) is AWESOME!)
def build_tea_stool(x, y, facing, name, cushion_col=INDIGO):
    st = sets.Set(p, name, (x, y, F + 0.018), facing, 42)
    stm = st.mesh
    stm.box((-0.24, -0.22, 0.30), (0.24, 0.22, 0.35), CEDAR_T, (170, 140, 112))
    stm.box((-0.22, -0.20, 0.35), (0.22, 0.20, 0.39), PLASTER_T, cushion_col)
    for lx in (-0.20, 0.16):
        for ly in (-0.18, 0.14):
            stm.box((lx, ly, 0.0), (lx + 0.04, ly + 0.04, 0.30), CEDAR_T, (150, 120, 95))
    # Low curved wooden backrest bar behind the seat (local +y is back, -y is front facing table)
    stm.box((-0.22, 0.18, 0.35), (-0.18, 0.22, 0.64), CEDAR_T, (165, 134, 106))
    stm.box((0.18, 0.18, 0.35), (0.22, 0.22, 0.64), CEDAR_T, (165, 134, 106))
    stm.box((-0.22, 0.18, 0.56), (0.22, 0.22, 0.64), CEDAR_T, (165, 134, 106))
    stm.solid((-0.14, -0.14, 0.0), (0.14, 0.14, 0.39))
    st.occupies((-0.24, -0.22, 0.0), (0.24, 0.22, 0.65))
    stm.make()


# Using facing=90 -> Set local -y points SOUTH? Let's verify Set local frame:
# In sets.py, facing = direction INTO the room from back of set; front is +x? No, let's check village_dillimore:
#   hang(X1-0.005, -1.95, 2.66, 180, ...) has face normal (0, -1, 0) pointing WEST (-x)!
# So facing=90 -> local (0, -1, 0) points NORTH (+y)! Facing=270 -> local (0, -1, 0) points SOUTH (-y)!
# Both tea seats flank the low tea table side-by-side, facing north (90) into the sunny dojo!
build_tea_stool(TEA_X - 0.72, TEA_Y, 90, 'master tea seat', cushion_col=CRIMSON)
build_tea_stool(TEA_X + 0.72, TEA_Y, 90, 'guest tea seat', cushion_col=INDIGO)

# Potted plants grounding the sunlit corners (real floor plants 948 + tabletop fern 2253 on a small cedar stand!)
pstand = sets.Set(p, 'plant stand', (-12.82, -15.22, F), 0, 44)
pstand.mesh.box((-0.24, -0.24, 0.0), (0.24, 0.24, 0.26), CEDAR_T, (170, 140, 112))
pstand.mesh.solid((-0.24, -0.24, 0.0), (0.24, 0.24, 0.26))
pstand.occupies((-0.24, -0.24, 0.0), (0.24, 0.24, 0.26))
pstand.mesh.make()
prop(2253, -12.82, -15.22, 45, z=F + 0.26 + 0.27, collide=False)
prop(948, -12.50, -5.45, 0, z=F, solid_box=((-0.26, -0.26, 0.0), (0.26, 0.26, 1.30)))    # tall floor plant NW
prop(948, -2.95, -5.45, 220, z=F, solid_box=((-0.26, -0.26, 0.0), (0.26, 0.26, 1.30)))   # tall floor plant NE

# 8) HANGING WOOD-AND-PAPER BOX LANTERNS (andon style — NO kb_lightshade!)
lanterns = sets.Set(p, 'paper lanterns', (0, 0, 0), 270, 50)
lm = lanterns.mesh
for lx, ly, lz_bot, w in (
    (-8.85, -11.30, F + 2.34, 0.34),
    (-6.35, -11.30, F + 2.34, 0.34),
    (-8.85, -9.00, F + 2.34, 0.34),
    (-6.35, -9.00, F + 2.34, 0.34),
    (-3.85, -11.30, F + 2.26, 0.24),   # shrine accent lantern south
    (-3.85, -9.00, F + 2.26, 0.24),    # shrine accent lantern north
):
    hh = w * 1.28
    hw = w / 2
    # Hanging slim dark cord up to ceiling beam
    lm.rod((lx, ly, lz_bot + hh), (lx, ly, H - 0.10), 0.010, CEDAR_T, (120, 100, 85), sides=6)
    # Dark cedar top & bottom caps
    lm.box((lx - hw - 0.03, ly - hw - 0.03, lz_bot + hh - 0.025), (lx + hw + 0.03, ly + hw + 0.03, lz_bot + hh + 0.015), CEDAR_T, (165, 140, 120))
    lm.box((lx - hw - 0.025, ly - hw - 0.025, lz_bot - 0.015), (lx + hw + 0.025, ly + hw + 0.025, lz_bot + 0.02), CEDAR_T, (165, 140, 120))
    # Glowing mulberry-paper box faces with dark wood lattice
    lm.box((lx - hw, ly - hw, lz_bot + 0.02), (lx + hw, ly + hw, lz_bot + hh - 0.025), LANT_T, (255, 236, 194), fit=True, light=1.55)
lm.make()

# ---------------------------------------------------------------------------------------------------- people & daily life (life.Home)
# 4 authentic San Fierro dojo regulars with a calm daily schedule:
#   49  OMOKUNG : old master sitting at tea corner, bowing at shrine
#   203 OMYKARA : senior pupil in gi training on the mat & facing the shrine/dummy
#   204 WMYKARA : pupil in gi training on the mat & inspecting staff rack / tea
#   56  OFYST   : student/assistant sharing tea & talking by the mat edge
h = life.Home(p)
h.point('street', -6.64, -17.40, -7.45)          # pavement right outside South door
h.point('corner_s', -2.50, -17.40, -7.45)        # walking east along south sidewalk
h.point('foyer', -6.64, -14.20, F)               # straight inside South door
h.point('mat_s', -6.64, -12.30, MAT_Z)           # south edge of red mat
h.point('mat_c', -7.70, -10.30, MAT_Z)           # center of red mat
h.point('shrine_f', -4.20, -10.30, F)            # standing before the shrine
h.point('tea_edge', -10.83, -12.85, F)           # clear north-east approach to guest tea seat
h.point('tea_nw', -12.27, -12.85, F)             # clear north-west approach to master tea seat
h.point('rack_f', -9.25, -6.10, F)               # before north staff rack
h.point('dummy_f', -6.05, -6.80, F)              # before wooden dummy 1
h.point('mat_n', -7.70, -8.30, MAT_Z)            # north side of red mat

h.link('street', 'foyer', 'mat_s', 'mat_c', 'shrine_f')
h.link('mat_s', 'tea_edge', 'tea_nw')
h.link('mat_c', 'mat_n', 'rack_f')
h.link('mat_n', 'dummy_f')
h.link('street', 'corner_s')

# Out-of-sight arrival/departure point east of the building corner (behind mission_08_sfs / mission_06_sfs gap)
h.away(2.20, -17.40, -7.45)

h.spot('master_tea', 'tea_nw', (TEA_X - 0.72, TEA_Y), (0, 1), 'sit', F + 0.018, up=0.02)
h.spot('guest_tea', 'tea_edge', (TEA_X + 0.72, TEA_Y), (0, 1), 'at_table', F + 0.018, up=0.02)
h.spot('bow_shrine', 'shrine_f', (-3.95, -10.30), (1, 0), 'look', F)
h.spot('train_a', 'mat_c', (-8.40, -10.30), (1, 0), 'stand', MAT_Z)
h.spot('train_b', 'mat_c', (-6.80, -10.30), (-1, 0), 'talk', MAT_Z)
h.spot('train_dummy', 'dummy_f', (-6.05, -6.70), (0, 1), 'look', F)
h.spot('check_staff', 'rack_f', (-9.25, -5.95), (0, 1), 'look', F)
h.spot('mat_bow', 'mat_s', (-7.70, -12.00), (1, 0.3), 'stand', MAT_Z)

# Daily schedules (always populated during daytime & evening, quiet at night)
h.person(49, 'man', {7: 'out', 8: 'master_tea', 11: 'bow_shrine', 12: 'master_tea', 18: 'bow_shrine', 19: 'master_tea', 22: 'out'})
h.person(203, 'man', {8: 'out', 9: 'bow_shrine', 10: 'train_a', 14: 'train_dummy', 17: 'train_a', 21: 'out'})
h.person(204, 'man', {9: 'out', 10: 'train_b', 13: 'check_staff', 16: 'train_b', 20: 'out'})
h.person(56, 'woman', {8: 'out', 9: 'guest_tea', 13: 'mat_bow', 15: 'guest_tea', 19: 'out'})

# ---------------------------------------------------------------------------------------------------- indoor zone, openings & goals
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=0.000'
p.ini = '''[Indoor.MartialArtsSF]
Box=%s
Rotation=0.0000
Sky=4
Windows=1
''' % box

p.street = local(-6.64, -17.40, -7.0)
# Clear doorway openings are 3.0 cm smaller than the 0.95 x 2.10 portal door leaf on left, right, and top
p.opening((-13.508, WEST_DOOR_H + 0.03, F), (X0, WEST_DOOR_H + DOOR_W - 0.03, F + DOOR_H - 0.03), axis=0)
p.opening((SOUTH_DOOR_H + 0.03, -15.977, F), (SOUTH_DOOR_H + DOOR_W - 0.03, Y0, F + DOOR_H - 0.03), axis=1)
for a, b in (WEST_WIN_1, WEST_WIN_2):
    p.opening((-13.508, a, SILL), (X0, b, HEAD), axis=0)
for a, b in (SOUTH_WIN_1, SOUTH_WIN_2):
    p.opening((a, -15.977, SILL), (b, Y0, HEAD), axis=1)

p.explain('ws_japwin is still painted glass',
          'the remaining ws_japwin bays belong to the other shops of this shared corner block and the upper frosted transom row above the dojo ceiling')

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'south door inside': (-6.64, -14.30),
    'west door inside': (-11.90, -6.55),
    'west street outside': (-15.00, -6.55),
    'red mat center': (-7.70, -10.30),
    'shrine front': (-4.20, -10.30),
    'tea corner': (-10.40, -14.15),
    'north staff rack': (-9.25, -6.05),
    'wooden dummy 1': (-6.05, -6.75),
    'wooden dummy 2': (-4.20, -6.75),
    'bokken rack': (-3.65, -13.05),
    'punching bag': (-4.30, -7.25),
    'shoe bench': (-5.05, -14.05),
}.items()}

EYES = [local(*q) for q in (
    (-6.64, -14.30, F + 1.65), (-11.90, -6.55, F + 1.65), (-7.70, -10.30, F + 1.65),
    (-4.20, -10.30, F + 1.65), (-10.95, -13.65, F + 1.65), (-8.85, -6.05, F + 1.65),
    (-5.80, -6.75, F + 1.65), (-3.90, -6.75, F + 1.65), (-3.65, -13.65, F + 1.65),
    (-4.55, -14.10, F + 1.65), (-11.40, -10.30, F + 1.65), (-7.70, -13.60, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-6.60, -29.0, F + 2.2), (-6.60, -15.8, F + 1.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-7.85, -10.32, H + 15.0), (-7.85, -10.30, F), (1280, 800), 58, cut=B.position[2] + H - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-11.60, -13.40, F + 1.68), (-3.80, -8.80, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.60, -12.60, F + 1.68), (-11.60, -13.80, F + 0.92), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    west_view = look((-25.5, -7.8, F + 2.0), (-13.4, -7.8, F + 1.6), (1280, 800), 62)
    west_view.save(os.path.join(folder, 'west_outside.png'))
    shrine_view = look((-6.20, -10.30, F + 1.45), (-2.55, -10.30, F + 1.15), (1280, 800), 66)
    shrine_view.save(os.path.join(folder, 'shrine.png'))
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
