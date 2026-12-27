"""Alhambra Props & Scenery: a crowded 1992 theatre prop warehouse in San Fierro (gen_whouse02_sfs).

Occupying the east end of the red-brick warehouse (13.55 x 18.14 m, open timber king-post trusses up to 5.62 m),
with BOTH painted green double doors turned into real swinging double barn doors (east street sidewalk and south
loading courtyard) and all six painted arched windows cut out with real brick-red arched mullions and clear glass.

Inside: three towering hand-painted stage backdrops on timber flats, a gilded crimson royal throne on a stepped dais
flanked by fluted plaster columns (one cracked column resting on chocks), a stuffed grizzly bear mascot wearing a
bow tie and rental tag ("ACT II - DO NOT FEED"), three rolling pipe racks crowded with period costumes, stacks of
stenciled wooden shipping crates, a cluttered prop-master workbench with tools, paint cans, cash box, ledger and
stage skull, an open A-frame ladder, rolled stage carpet, trunks, and seven hanging bare Edison bulbs on braided cords.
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

p = Place('PropStoreSF', 'gen_whouse02_sfs', (-2111, 7), 102180, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of gen_whouse02_sfs is aligned with world axes (+x east, +y north, +z up).
# Ground / sidewalk / loading courtyard is completely flat at local z = -3.070.
GROUND = -3.07
F = -3.00                          # 7 cm above ground/pavement/old building everywhere
H_WALL = 2.02                      # brick wall top (5.02 m above floor)
H_EAVE = 1.95                      # truss tie-beam soffit (4.95 m above floor)
H_RIDGE = 2.60                     # roof ridge cleanly under flat roof at 2.75

X0, X1 = 0.00, 13.55               # inner faces: west partition, east brick wall (13.55 m wide)
Y0, Y1 = -9.06, 9.08               # inner faces: south courtyard wall, north brick wall (18.14 m long)
OUT_E, OUT_N, OUT_S = 13.781, 9.312, -9.300

# Exact green double-door openings measured from gen_whouse02_sfs ws_whousedoor1 faces
DOOR_E_RAW = (4.969, 7.680, -0.492)   # center y = 6.3245, width 2.711 m
DOOR_E_C = 6.325
DOOR_S_RAW = (0.492, 3.195, -0.492)   # center x = 1.8435, width 2.703 m
DOOR_S_C = 1.844
DOOR_TOP_RAW = -0.492
# Each barn door leaf is 1.20 x 2.19 m -> double door spans 2.40 m wide, clear opening 2.34 x 2.16 m
LEAF_W, LEAF_H = 1.20, 2.19
DOOR_E_CLEAR = (DOOR_E_C - 1.17, DOOR_E_C + 1.17, F + 2.16)
DOOR_S_CLEAR = (DOOR_S_C - 1.17, DOOR_S_C + 1.17, F + 2.16)

# Window arch dimensions measured from ws_oldwarehouse10 UV layout
WIN_SILL = -2.54
WIN_SPRING = -1.69
WIN_RISE = 0.85


def arch(s0, s1, sill=WIN_SILL, spring=WIN_SPRING, rise=WIN_RISE, steps=11):
    """Convex arched window outline [(along, z), ...]."""
    c, r = (s0 + s1) / 2.0, (s1 - s0) / 2.0
    return [(s0, sill), (s1, sill)] + [(c + r * math.cos(a), spring + rise * math.sin(a)) for a in np.linspace(0, math.pi, steps)]


def rectangle(s0, s1, z0, z1):
    return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]


def painted_window(axis, at, span):
    """Exact painted arched window coordinates from the UVs of ws_oldwarehouse10."""
    part = p.building.parts[0]
    side = 1 - axis
    names = [m['texture'] for m in part.materials]
    for f, m in zip(part.t, part.mat):
        v = part.v[f]
        if names[m] == 'ws_oldwarehouse10' and np.ptp(v[:, axis]) < 0.03 and abs(v[0, axis] - at) < 0.05 \
                and v[:, side].min() >= span[0] - 0.1 and v[:, side].max() <= span[1] + 0.1 and np.ptp(v[:, side]) > 1.0:
            u = part.uv[f][:, 0]
            k, b = np.polyfit(v[:, side], u, 1)
            found = []
            for u0, u1 in ((0.1685, 0.3945), (0.6225, 0.8485)):
                if u0 >= u.min() - 0.02 and u1 <= u.max() + 0.02:
                    found.append(tuple(sorted(((u0 - b) / k, (u1 - b) / k))))
            if found:
                return sorted(found)
    raise AssertionError('no painted window at axis=%s at=%s span=%s' % (axis, at, span))


def cut_away(poly, hole, side):
    """Pieces of polygon outside a convex hole in plane (side, z)."""
    out, rest = [], poly
    middle = np.mean(hole, 0)
    for a, b in zip(hole, hole[1:] + hole[:1]):
        a, b = np.array(a), np.array(b)
        n = np.array((b[1] - a[1], a[0] - b[0]))
        if n @ (a - middle) < 0:
            n = -n
        d = rest[:, (side, 2)] @ n - a @ n
        if (d <= 1e-7).all():
            continue
        inside, outside = [], []
        for i in range(len(rest)):
            j = (i + 1) % len(rest)
            if d[i] <= 1e-7:
                inside.append(rest[i])
            if d[i] >= -1e-7:
                outside.append(rest[i])
            if (d[i] > 1e-7 and d[j] < -1e-7) or (d[i] < -1e-7 and d[j] > 1e-7):
                q = rest[i] + (rest[j] - rest[i]) * d[i] / (d[i] - d[j])
                inside.append(q)
                outside.append(q)
        if len(outside) >= 3:
            out.append(np.array(outside))
        rest = np.array(inside)
        if len(rest) < 3:
            break
    return out


def pierce(part, axis, low, high, hole):
    """Cut an arbitrary convex hole out of faces between low and high along axis."""
    side = 1 - axis
    columns = [part.v, part.uv] + [np.asarray(a, float) for a in (part.normal, part.day, part.night) if a is not None]
    table = np.hstack(columns)
    v, t, mat = [], [], []
    for f, m in zip(part.t, part.mat):
        poly = table[f]
        near = poly[:, axis].min() >= low and poly[:, axis].max() <= high
        for piece in cut_away(poly, hole, side) if near else [poly]:
            base = len(v)
            v.extend(piece)
            for k in range(1, len(piece) - 1):
                t.append((base, base + k, base + k + 1))
                mat.append(m)
    v, index = np.unique(np.round(np.array(v), 5), axis=0, return_inverse=True)
    t = index.reshape(-1)[np.array(t)]
    area = np.linalg.norm(np.cross(v[t[:, 1], :3] - v[t[:, 0], :3], v[t[:, 2], :3] - v[t[:, 0], :3]), axis=1)
    t, mat = t[area > 1e-6], np.array(mat)[area > 1e-6]
    o, out = 5, []
    for extra, width in ((part.normal, 3), (part.day, 4), (part.night, 4)):
        out.append(None if extra is None else v[:, o:o + width])
        o += width * (extra is not None)
    byte = lambda a: None if a is None else np.clip(np.round(a), 0, 255).astype(np.uint8)
    new = dff.Part(v[:, :3], t, mat, part.materials, v[:, 3:5], out[0], byte(out[1]), byte(out[2]), part.name, cut._effects(part.extension), part.flags)
    new.render = part.render
    return new


# Measure all 6 real arched windows inside X0..X1, Y0..Y1
east_n = painted_window(0, OUT_E, (0.72, 4.97))
east_m = painted_window(0, OUT_E, (-8.23, -0.70))
north_e = painted_window(1, OUT_N, (5.19, 12.72))
north_m = [w for w in painted_window(1, OUT_N, (-3.76, 3.77)) if w[0] > X0 + 0.15]
WINDOWS = [('E', *w) for w in east_n + east_m] + [('N', *w) for w in north_e + north_m]
assert len(WINDOWS) == 6, WINDOWS

# ---------------------------------------------------------------------------------------------------- cut gen_whouse02_sfs
# Visual + collision cut inside room, plus arched window holes & green door openings
ROOM_CUT = ((X0 + 0.02, Y0 + 0.02, GROUND + 0.01), (X1 - 0.02, Y1 - 0.02, H_RIDGE + 0.10))
WALL_SPEC = {'E': (0, OUT_E, X1), 'N': (1, OUT_N, Y1), 'S': (1, OUT_S, Y0)}
DOORS_RAW_POLY = {
    'E': rectangle(DOOR_E_RAW[0], DOOR_E_RAW[1], GROUND - 0.05, DOOR_TOP_RAW),
    'S': rectangle(DOOR_S_RAW[0], DOOR_S_RAW[1], GROUND - 0.05, DOOR_TOP_RAW),
}

parts = list(B.parts)
solid = cut.collision(B.collision, (X0 + 0.02, Y0 + 0.02, GROUND - 0.05), (X1 - 0.02, Y1 - 0.02, H_RIDGE + 0.10))
for wname, (axis, outer, inner) in WALL_SPEC.items():
    polys = [arch(a, b) for wn, a, b in WINDOWS if wn == wname]
    if wname in DOORS_RAW_POLY:
        polys.append(DOORS_RAW_POLY[wname])
    lo, hi = sorted((outer - 0.55 * np.sign(inner - outer), inner + 0.12 * np.sign(inner - outer)))
    for hole in polys:
        parts = [pierce(q, axis, lo, hi, hole) for q in parts]
        s, z = np.array(hole).T
        low, high = [0, 0, float(z.min())], [0, 0, float(z.max())]
        low[axis], high[axis] = lo, hi
        low[1 - axis], high[1 - axis] = float(s.min()), float(s.max())
        solid = cut.collision(solid, low, high)
solid.name, solid.model = B.collision.name, B.collision.model
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- textures
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(img, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (8, 8), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.07 * amount + rng.normal(0, 4.0 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def make_brick_tex():
    """Warm weathered dusty red-brown SF warehouse brick matching gen_whouse02_sfs exterior."""
    rng = np.random.RandomState(201)
    im = Image.new('RGB', (256, 256), (116, 106, 98))
    d = ImageDraw.Draw(im)
    for row in range(16):
        y0 = row * 16
        off = 16 if row % 2 else 0
        for col in range(-1, 9):
            x0 = col * 32 + off
            v = rng.randint(-16, 16)
            c = (int(138 + v), int(84 + int(v * 0.7)), int(68 + int(v * 0.6)))
            d.rectangle((x0 + 1, y0 + 1, x0 + 30, y0 + 14), fill=c)
    return worn(im, 202, 0.9)


def make_concrete_tex():
    """Aged warehouse concrete floor with faint expansion joints and subtle wear."""
    rng = np.random.RandomState(203)
    im = Image.new('RGB', (256, 256), (104, 100, 94))
    d = ImageDraw.Draw(im)
    for g in (0, 128):
        d.line((0, g, 255, g), fill=(86, 82, 76), width=1)
        d.line((g, 0, g, 255), fill=(86, 82, 76), width=1)
    arr = np.asarray(im, float)
    low = Image.fromarray(rng.randint(0, 255, (6, 6), np.uint8)).resize((256, 256), Image.BICUBIC)
    arr += (np.asarray(low, float)[..., None] - 128) * 0.055
    arr += rng.normal(0, 4.2, (256, 256, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def make_timber_tex(base=(92, 62, 38), seed=204):
    """Dark rough-sawn warehouse timber for trusses, rafters, roof deck, frames."""
    rng = np.random.RandomState(seed)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = base
    for y in range(0, 128, 16):
        arr[y:y + 16, :] += rng.uniform(-10, 10)
        arr[y:y + 1, :] -= 26
    for y in range(128):
        arr[y, :] += math.sin(y * 0.45) * 4.5
    arr += rng.normal(0, 4.5, (128, 128, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def make_crate_atlas():
    """2x2 crisp stenciled pine crate atlas (512x512)."""
    sheet = Image.new('RGB', (512, 512), (176, 140, 94))
    rng = np.random.RandomState(205)
    labels = [
        ('FRAGILE', 'GLASSWARE & LAMPS', 'ACT II - OP. 4'),
        ('WARDROBE', 'PERIOD COSTUMES', 'HANDLE DRY'),
        ('ROMAN SET', 'PLASTER COLUMNS', 'THIS SIDE UP'),
        ('ALHAMBRA', 'PROPS & SCENERY', 'S.F.  CALIF.'),
    ]
    for k, (l1, l2, l3) in enumerate(labels):
        ox, oy = (k % 2) * 256, (k // 2) * 256
        tile = Image.new('RGB', (256, 256), (174 + rng.randint(-12, 12), 138 + rng.randint(-10, 10), 92 + rng.randint(-8, 8)))
        d = ImageDraw.Draw(tile)
        # Horizontal slats
        for y in range(0, 256, 42):
            tone = rng.randint(-10, 10)
            d.rectangle((0, y + 1, 255, y + 40), fill=(170 + tone, 134 + tone, 88 + tone))
            d.line((0, y, 255, y), fill=(96, 70, 42), width=2)
        # Outer diagonal crate bracing + frame
        d.rectangle((0, 0, 255, 255), outline=(146, 112, 70), width=14)
        d.line((14, 242, 242, 14), fill=(138, 104, 64), width=10)
        # Stencil panel in dark ink / faded red
        d.rectangle((36, 62, 220, 194), outline=(42, 34, 26), width=3)
        d.text((128, 98), l1, font=font(30, 'impact'), fill=(36, 28, 22), anchor='mm')
        d.text((128, 138), l2, font=font(17, 'arialbd'), fill=(122, 36, 28) if k in (0, 3) else (36, 28, 22), anchor='mm')
        d.text((128, 170), l3, font=font(15, 'arialbd'), fill=(48, 38, 30), anchor='mm')
        sheet.paste(worn(tile, 210 + k, 0.9), (ox, oy))
    return sheet


def make_backdrops_atlas():
    """3 iconic hand-painted theatre backdrops + canvas back frame in one 1024x1024 texture."""
    sheet = Image.new('RGB', (1024, 1024), (210, 196, 168))

    # Quadrant 0 (0,0)-(512,512): Midnight Forest & Full Moon
    im = Image.new('RGB', (512, 512))
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 511.0
        col = (int(18 + 26 * t), int(26 + 44 * t), int(58 + 56 * t))
        d.line((0, y, 511, y), fill=col)
    # Smooth radial full moon halo (no banding!)
    sky_arr = np.asarray(im, float)
    yy, xx = np.mgrid[0:512, 0:512]
    dist = np.hypot(xx - 256.0, yy - 135.0)
    glow = np.clip(1.0 - (dist - 44.0) / 88.0, 0.0, 1.0) ** 2.2
    sky_arr[:, :, 0] += glow * 64.0
    sky_arr[:, :, 1] += glow * 68.0
    sky_arr[:, :, 2] += glow * 86.0
    im = Image.fromarray(np.clip(sky_arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse((256 - 46, 135 - 46, 256 + 46, 135 + 46), fill=(240, 234, 206))
    # Stars
    rng = np.random.RandomState(301)
    for _ in range(42):
        sx, sy = int(rng.randint(18, 494)), int(rng.randint(16, 220))
        d.ellipse((sx - 1, sy - 1, sx + 1, sy + 1), fill=(238, 236, 218))
    # Painted stage clouds
    for cx, cy, rw, rh in ((120, 180, 95, 22), (390, 150, 110, 26), (275, 225, 130, 18)):
        d.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), fill=(48, 58, 86))
    # Rolling misty hills
    d.polygon([(0, 355), (120, 305), (260, 330), (390, 288), (512, 332), (512, 512), (0, 512)], fill=(28, 46, 52))
    d.polygon([(0, 410), (160, 368), (340, 396), (512, 362), (512, 512), (0, 512)], fill=(20, 32, 34))
    # Tall painted pine silhouettes
    for tx, th, tw in ((48, 230, 44), (112, 200, 38), (186, 165, 32), (336, 185, 36), (402, 225, 42), (464, 245, 46)):
        base = 470
        for tier in range(4):
            y_top = base - th + tier * (th * 0.19)
            y_bot = y_top + th * 0.34
            w = tw * (0.45 + tier * 0.24)
            d.polygon([(tx, y_top), (tx - w, y_bot), (tx + w, y_bot)], fill=(12, 22, 22))
        d.rectangle((tx - 6, base - 24, tx + 6, 512), fill=(16, 14, 14))
    sheet.paste(worn(im, 310, 0.7), (0, 0))

    # Quadrant 1 (512,0)-(1024,512): Venetian Sunset & Classical Arches
    im = Image.new('RGB', (512, 512))
    d = ImageDraw.Draw(im)
    for y in range(340):
        t = y / 339.0
        col = (int(96 + 136 * t), int(84 + 90 * t), int(122 + 26 * (1 - t)))
        d.line((0, y, 511, y), fill=col)
    # Warm golden sun low behind arches
    d.ellipse((206, 196, 306, 296), fill=(248, 214, 128))
    # Reflective lagoon water
    for y in range(340, 512):
        t = (y - 340) / 171.0
        col = (int(56 + 22 * (1 - t)), int(96 - 18 * t), int(112 - 14 * t))
        d.line((0, y, 511, y), fill=col)
    for k in range(14):
        wy = 352 + k * 11
        ww = 36 + k * 3
        d.line((256 - ww, wy, 256 + ww, wy), fill=(238, 196, 120), width=3)
    # Distant terracotta palazzo silhouettes
    d.rectangle((0, 232, 512, 342), fill=(168, 102, 74))
    d.rectangle((0, 220, 512, 236), fill=(138, 78, 54))
    for ax in (54, 158, 262, 366, 468):
        d.rectangle((ax - 34, 264, ax + 34, 342), fill=(224, 174, 118))
        d.ellipse((ax - 34, 236, ax + 34, 294), fill=(224, 174, 118))
    # Flanking painted foreground stone columns + velvet drape
    for sx in (0, 444):
        d.rectangle((sx, 0, sx + 68, 512), fill=(120, 74, 52))
        d.rectangle((sx + 10, 0, sx + 58, 512), fill=(198, 166, 124))
    d.polygon([(0, 0), (512, 0), (512, 74), (256, 36), (0, 74)], fill=(122, 30, 32))
    sheet.paste(worn(im, 311, 0.7), (512, 0))

    # Quadrant 2 (0,512)-(512,1024): Wild West Red-Rock Canyon & Saloon
    im = Image.new('RGB', (512, 512))
    d = ImageDraw.Draw(im)
    for y in range(320):
        t = y / 319.0
        col = (int(96 + 132 * t), int(124 + 48 * t), int(164 - 58 * t))
        d.line((0, y, 511, y), fill=col)
    # Desert floor
    for y in range(320, 512):
        t = (y - 320) / 191.0
        col = (int(192 - 44 * t), int(134 - 36 * t), int(84 - 24 * t))
        d.line((0, y, 511, y), fill=col)
    # Red-rock mesas
    d.polygon([(0, 320), (36, 164), (144, 164), (186, 320)], fill=(156, 76, 48))
    d.polygon([(260, 320), (310, 140), (434, 140), (488, 320)], fill=(144, 68, 44))
    d.polygon([(140, 328), (192, 224), (292, 224), (336, 328)], fill=(182, 98, 62))
    # Tiny distant wooden saloon silhouette
    d.rectangle((184, 344, 286, 412), fill=(112, 72, 42))
    d.rectangle((184, 324, 286, 348), fill=(92, 58, 34))
    d.rectangle((222, 372, 248, 412), fill=(52, 34, 20))
    # Painted saguaro cactus silhouettes
    for cx, cy, s in ((92, 442, 1.0), (424, 434, 0.9)):
        d.rectangle((cx - 8 * s, cy - 92 * s, cx + 8 * s, cy), fill=(58, 86, 48))
        d.rectangle((cx - 30 * s, cy - 58 * s, cx - 8 * s, cy - 44 * s), fill=(58, 86, 48))
        d.rectangle((cx - 30 * s, cy - 82 * s, cx - 16 * s, cy - 44 * s), fill=(58, 86, 48))
        d.rectangle((cx + 8 * s, cy - 68 * s, cx + 28 * s, cy - 54 * s), fill=(58, 86, 48))
        d.rectangle((cx + 14 * s, cy - 88 * s, cx + 28 * s, cy - 54 * s), fill=(58, 86, 48))
    sheet.paste(worn(im, 312, 0.7), (0, 512))

    # Quadrant 3 (512,512)-(1024,1024): Raw canvas reverse of stage flats with bracing marks
    im = Image.new('RGB', (512, 512), (204, 188, 156))
    d = ImageDraw.Draw(im)
    d.rectangle((16, 16, 496, 496), outline=(146, 114, 74), width=18)
    d.line((16, 256, 496, 256), fill=(146, 114, 74), width=16)
    d.line((16, 16, 256, 256), fill=(138, 106, 68), width=12)
    d.line((496, 496, 256, 256), fill=(138, 106, 68), width=12)
    d.text((256, 140), 'FLAT #14 - FRONT TO STAGE', font=font(24, 'arialbd'), fill=(82, 66, 48), anchor='mm')
    d.text((256, 376), 'ALHAMBRA STOCK', font=font(28, 'impact'), fill=(96, 74, 52), anchor='mm')
    sheet.paste(worn(im, 313, 1.0), (512, 512))
    return sheet


def make_paint_tex():
    a = np.random.RandomState(206).normal(232, 5, (64, 64, 1)).repeat(3, 2)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def make_bear_fur_tex():
    rng = np.random.RandomState(207)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (94, 60, 36)
    for _ in range(900):
        x, y = rng.randint(0, 124), rng.randint(0, 124)
        shade = rng.randint(-20, 22)
        arr[y:y + 5, x:x + 2] += shade
    arr += rng.normal(0, 5, (128, 128, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def make_sign(size, bg, border, lines, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle((6, 6, w - 7, h - 7), outline=border, width=max(3, h // 28))
    for y, text, tall, col in lines:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.88 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=col, anchor='mm')
    return worn(img, 230, 0.7)


BRICK_T = p.texture('ps_brick', make_brick_tex(), plain=True)
CONC_T = p.texture('ps_conc', make_concrete_tex(), plain=True)
TIMBER_T = p.texture('ps_timber', make_timber_tex((88, 58, 36), 204), plain=True)
PINE_T = p.texture('ps_pine', make_timber_tex((176, 140, 96), 208), plain=True)
PAINT_T = p.texture('ps_paint', make_paint_tex(), plain=True)
CRATE_T = p.texture('ps_crates', make_crate_atlas())
DROP_T = p.texture('ps_drops', make_backdrops_atlas())
FUR_T = p.texture('ps_fur', make_bear_fur_tex(), plain=True)
p.texture('ps_extsign', make_sign((1024, 256), (34, 62, 48), (218, 182, 102), [
    (0.38, 'ALHAMBRA PROPS', 0.40, (242, 224, 174)),
    (0.75, 'THEATRE SCENERY & RENTALS  -  EST. 1968', 0.16, (206, 198, 174)),
]))
HOURS_T = p.texture('ps_hours', make_sign((256, 256), (34, 40, 38), (186, 152, 92), [
    (0.18, 'PROP HOUSE', 0.16, (238, 214, 148)),
    (0.40, 'Tue - Sat  9 - 6', 0.11, (238, 234, 222)),
    (0.56, 'Load-in: South Bay', 0.10, (214, 188, 128)),
    (0.74, 'Sign out all items', 0.09, (226, 222, 210)),
    (0.87, 'Ask Arthur at desk', 0.09, (186, 206, 188)),
], face='arialbd'))
TAG_T = p.texture('ps_beartag', make_sign((256, 128), (236, 222, 184), (112, 42, 34), [
    (0.34, 'ACT II - BEAR', 0.24, (40, 30, 22)),
    (0.70, 'DO NOT FEED', 0.22, (148, 36, 28)),
], face='arialbd'))
MAT_T = p.texture('ps_mat', make_timber_tex((68, 56, 44), 215), plain=True)

STEEL = sets.STEEL
DOOR_GREEN = (38, 68, 52)          # matches ws_whousedoor1 outside
ARCH_RED = (116, 56, 44)           # matches red window frame outside
STONE = (122, 128, 126)            # matches grey stone arch trim outside
GOLD = (162, 114, 34)              # rich antique gilt wood (deepened against ambient light)
BRONZE = (102, 68, 22)
CRIMSON = (110, 14, 20)            # deep theatrical velvet crimson
BURGUNDY = (78, 12, 16)
PLASTER = (224, 218, 204)

# ---------------------------------------------------------------------------------------------------- room shell, trusses & roof
shell = sets.Set(p, 'warehouse shell', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def brick_wall(axis, at, a0, a1, facing, holes=()):
    """Full-height weathered brick wall with clean rectangular cutouts."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H_WALL + 0.58, H_WALL + 0.58)]:
            z1 = min(g0, H_WALL + 0.58)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, BRICK_T, (242, 232, 222), 1.6)
            z = max(z, g1)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H_RIDGE, H_RIDGE)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.14 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Concrete floor + thresholds bridging to outer sidewalk/courtyard edge
flat(X0, Y0, X1, Y1, F, True, CONC_T, 3.2)
flat(X1, DOOR_E_RAW[0] - 0.05, OUT_E + 0.02, DOOR_E_RAW[1] + 0.05, F, True, CONC_T, 1.5)
flat(DOOR_S_RAW[0] - 0.05, OUT_S - 0.02, DOOR_S_RAW[1] + 0.05, Y0, F, True, CONC_T, 1.5)
m.solid((X0 - 0.2, Y0 - 0.26, F - 0.12), (X1 + 0.26, Y1 + 0.26, F))

# Doormats inside both double doors
m.face([(X1 - 1.55, DOOR_E_C - 1.15, F + 0.006), (X1 - 0.08, DOOR_E_C - 1.15, F + 0.006),
        (X1 - 0.08, DOOR_E_C + 1.15, F + 0.006), (X1 - 1.55, DOOR_E_C + 1.15, F + 0.006)],
       (0, 0, 1), MAT_T, (118, 96, 76), 0.8)
m.face([(DOOR_S_C - 1.15, Y0 + 0.08, F + 0.006), (DOOR_S_C + 1.15, Y0 + 0.08, F + 0.006),
        (DOOR_S_C + 1.15, Y0 + 1.55, F + 0.006), (DOOR_S_C - 1.15, Y0 + 1.55, F + 0.006)],
       (0, 0, 1), MAT_T, (118, 96, 76), 0.8)

# Cut wall holes matching exact window rectangles + door clear openings
east_holes = [(DOOR_E_CLEAR[0], DOOR_E_CLEAR[1], F, DOOR_E_CLEAR[2])] + [(a, b, WIN_SILL, WIN_SPRING + WIN_RISE) for w, a, b in WINDOWS if w == 'E']
north_holes = [(a, b, WIN_SILL, WIN_SPRING + WIN_RISE) for w, a, b in WINDOWS if w == 'N']
south_holes = [(DOOR_S_CLEAR[0], DOOR_S_CLEAR[1], F, DOOR_S_CLEAR[2])]

brick_wall(0, X1, Y0, Y1, -1, east_holes)
brick_wall(1, Y1, X0, X1, -1, north_holes)
brick_wall(1, Y0, X0, X1, 1, south_holes)
brick_wall(0, X0, Y0, Y1, 1)

# Brick interior pilasters along east/north/south/west walls for authentic warehouse rhythm
for py in (-8.30, 0.00, 8.30):
    m.box((X1 - 0.16, py - 0.28, F), (X1, py + 0.28, H_WALL + 0.1), BRICK_T, (226, 214, 202))
    m.box((X0, py - 0.28, F), (X0 + 0.16, py + 0.28, H_WALL + 0.1), BRICK_T, (226, 214, 202))
for px in (4.48,):
    m.box((px - 0.28, Y1 - 0.16, F), (px + 0.28, Y1, H_WALL + 0.1), BRICK_T, (226, 214, 202))
    m.box((px - 0.28, Y0, F), (px + 0.28, Y0 + 0.16, H_WALL + 0.1), BRICK_T, (226, 214, 202))

solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y1, X0, X1, 1, north_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1)

# Pitched dark timber roof deck (under z=2.75 outer flat roof)
X_MID = (X0 + X1) / 2.0
m.face([(X0, Y0, H_EAVE), (X_MID, Y0, H_RIDGE), (X_MID, Y1, H_RIDGE), (X0, Y1, H_EAVE)],
       (0.1, 0, -1), TIMBER_T, (186, 166, 142), 2.4, light=1.05)
m.face([(X_MID, Y0, H_RIDGE), (X1, Y0, H_EAVE), (X1, Y1, H_EAVE), (X_MID, Y1, H_RIDGE)],
       (-0.1, 0, -1), TIMBER_T, (186, 166, 142), 2.4, light=1.05)
# Close gable-to-wall shadow strip along north/south ends above H_WALL
for y_end, ny in ((Y0, 1), (Y1, -1)):
    m.face([(X0, y_end, H_EAVE), (X_MID, y_end, H_RIDGE), (X1, y_end, H_EAVE)], (0, ny, 0), BRICK_T, (192, 180, 168), 1.6)

# 4 massive rough-sawn timber King-Post Roof Trusses + longitudinal ridge & purlin beams
TRUSS_YS = (-6.0, -2.0, 2.0, 6.0)
for ty in TRUSS_YS:
    # Bottom tie beam (spanning full 13.55 m!)
    m.box((X0, ty - 0.14, H_EAVE - 0.24), (X1, ty + 0.14, H_EAVE + 0.04), TIMBER_T, (176, 148, 118))
    # Wall timber corbels
    m.box((X0, ty - 0.12, H_EAVE - 0.58), (X0 + 0.34, ty + 0.12, H_EAVE - 0.24), TIMBER_T, (166, 138, 108))
    m.box((X1 - 0.34, ty - 0.12, H_EAVE - 0.58), (X1, ty + 0.12, H_EAVE - 0.24), TIMBER_T, (166, 138, 108))
    # Vertical king post + iron strap plates
    m.box((X_MID - 0.12, ty - 0.12, H_EAVE), (X_MID + 0.12, ty + 0.12, H_RIDGE - 0.04), TIMBER_T, (170, 142, 114))
    m.box((X_MID - 0.16, ty - 0.15, H_EAVE - 0.26), (X_MID + 0.16, ty + 0.15, H_EAVE + 0.08), STEEL, (54, 56, 60))
    # Sloped principal rafters
    m.rod((X0 + 0.05, ty, H_EAVE + 0.02), (X_MID, ty, H_RIDGE - 0.06), 0.13, TIMBER_T, (172, 144, 114), sides=4)
    m.rod((X1 - 0.05, ty, H_EAVE + 0.02), (X_MID, ty, H_RIDGE - 0.06), 0.13, TIMBER_T, (172, 144, 114), sides=4)
    # Queen posts & diagonal struts
    for sgn in (-1, 1):
        m.rod((X_MID + sgn * 0.12, ty, H_EAVE - 0.04), (X_MID + sgn * 2.55, ty, H_EAVE + 0.38), 0.09, TIMBER_T, (166, 138, 110), sides=4)
        m.rod((X_MID + sgn * 3.15, ty, H_EAVE - 0.04), (X_MID + sgn * 4.85, ty, H_EAVE + 0.18), 0.08, TIMBER_T, (166, 138, 110), sides=4)
# Ridge beam + two purlins running N-S tying all 4 trusses together
m.box((X_MID - 0.10, Y0, H_RIDGE - 0.16), (X_MID + 0.10, Y1, H_RIDGE + 0.02), TIMBER_T, (162, 134, 106))
for px in (3.40, 10.15):
    pz = H_EAVE + (H_RIDGE - H_EAVE) * (1.0 - abs(px - X_MID) / (X_MID - X0))
    m.box((px - 0.09, Y0, pz - 0.16), (px + 0.09, Y1, pz + 0.02), TIMBER_T, (162, 134, 106))

# Interior brick-to-outer closing cap for west edge of east/north/south walls so zero crack leaks light
m.make()

# ---------------------------------------------------------------------------------------------------- arched windows & green doors
sets.glass(p)
frames = sets.Set(p, 'window and door frames', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'window panes', (0, 0, 0), 270, 2)


def build_arched_window(wall, s0, s1):
    """Red wooden arched window frame + 4-pane cross mullions + stone sill + clear curved glass."""
    axis = 0 if wall == 'E' else 1
    outer = OUT_E if wall == 'E' else OUT_N
    inner = X1 if wall == 'E' else Y1
    pane_at = (outer + inner) / 2.0 + (0.04 if wall == 'E' else 0.04)
    c, r = (s0 + s1) / 2.0, (s1 - s0) / 2.0
    z_top = WIN_SPRING + WIN_RISE

    def fbox(u0, u1, w0, w1, at=pane_at, deep=0.055, col=ARCH_RED):
        lo, hi = [0, 0, w0], [0, 0, w1]
        lo[axis], hi[axis] = at - deep, at + deep
        lo[1 - axis], hi[1 - axis] = u0, u1
        frames.mesh.box(lo, hi, PAINT_T, col)

    # Outer brick-red sill & reveal lining
    s_lo, s_hi = sorted((outer + 0.02, inner - 0.02))
    lo, hi = [0, 0, WIN_SILL - 0.055], [0, 0, WIN_SILL + 0.03]
    lo[axis], hi[axis] = s_lo, s_hi
    lo[1 - axis], hi[1 - axis] = s0 - 0.05, s1 + 0.05
    frames.mesh.box(lo, hi, PAINT_T, STONE)

    # Side jambs (bottom to spring line)
    fbox(s0 - 0.02, s0 + 0.055, WIN_SILL, WIN_SPRING + 0.02)
    fbox(s1 - 0.055, s1 + 0.02, WIN_SILL, WIN_SPRING + 0.02)
    # Deep brick/stone reveal jamb liners spanning inner wall face -> outer wall face (solid box seals both sides!)
    j_lo, j_hi = sorted((inner - 0.02, outer + 0.03))
    for s_side, s_thick in ((s0 - 0.025, 0.025), (s1, 0.025)):
        lo, hi = [0, 0, WIN_SILL - 0.02], [0, 0, z_top + 0.02]
        lo[axis], hi[axis] = j_lo, j_hi
        lo[1 - axis], hi[1 - axis] = s_side, s_side + s_thick
        frames.mesh.box(lo, hi, PAINT_T, STONE)
    # Flat horizontal top reveal cap sealing top of rectangular hole between inner and outer wall
    lo_t, hi_t = [0, 0, z_top], [0, 0, z_top + 0.025]
    lo_t[axis], hi_t[axis] = j_lo, j_hi
    lo_t[1 - axis], hi_t[1 - axis] = s0 - 0.025, s1 + 0.025
    frames.mesh.box(lo_t, hi_t, PAINT_T, STONE)
    # Slim 4-pane cross mullions (matching exterior red warehouse window frame — crystal clear glass!)
    fbox(c - 0.032, c + 0.032, WIN_SILL, z_top - 0.03, deep=0.04)
    fbox(s0, s1, WIN_SPRING - 0.035, WIN_SPRING + 0.035, deep=0.04)
    fbox(s0, s1, WIN_SILL + 0.42, WIN_SILL + 0.455, deep=0.025)
    # Arched head segments + top corner spandrel masks (so rectangular room hole shows clean arch!)
    ring = [(c + r * math.cos(a), WIN_SPRING + WIN_RISE * math.sin(a)) for a in np.linspace(0, math.pi, 11)]
    for (u0, z0), (u1, z1) in zip(ring, ring[1:]):
        a_pt = (pane_at, u0, z0) if axis == 0 else (u0, pane_at, z0)
        b_pt = (pane_at, u1, z1) if axis == 0 else (u1, pane_at, z1)
        frames.mesh.rod(a_pt, b_pt, 0.048, PAINT_T, ARCH_RED, sides=6)
        # Small brick spandrel triangle on inner wall face AND outer reveal closing upper square corners
        corner_u = s1 if (u0 + u1) / 2.0 > c else s0
        pt_in = lambda u, z: (inner, u, z) if axis == 0 else (u, inner, z)
        normal = (-1, 0, 0) if axis == 0 else (0, -1, 0)
        frames.mesh.face([pt_in(u0, z0), pt_in(u1, z1), pt_in(corner_u, z_top)], normal, BRICK_T, (226, 214, 202), 1.6)
        # Seal arch soffit thickness full depth inner -> outer (both sides!)
        pt_o = lambda u, z: (outer + 0.02, u, z) if axis == 0 else (u, outer + 0.02, z)
        frames.mesh.face([pt_o(u0, z0), pt_o(u1, z1), pt_in(u1, z1), pt_in(u0, z0)], (0, 0, -1), PAINT_T, STONE, 1.0)
        frames.mesh.face([pt_in(u0, z0), pt_in(u1, z1), pt_o(u1, z1), pt_o(u0, z0)], (0, 0, 1), PAINT_T, STONE, 1.0)
        # Seal the corner triangle at inner+0.02 too so zero slit leaks at angled views
        frames.mesh.face([pt_in(u0, z0), pt_in(u1, z1), pt_in(corner_u, z_top)],
                         (1, 0, 0) if axis == 0 else (0, 1, 0), PAINT_T, STONE, 1.0)

    # Solid arched glass pane (stops walk-through, clear sight both ways)
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    normal = (-1, 0, 0) if axis == 0 else (0, -1, 0)
    poly = [pt(*q) for q in arch(s0, s1)]
    uvs = [(0.02 + 0.12 * (q[0] - s0) / (s1 - s0), 0.14 - 0.12 * (q[1] - WIN_SILL) / (z_top - WIN_SILL)) for q in arch(s0, s1)]
    glass.mesh.face(poly, normal, 'a51_glass', (214, 224, 228), uv=uvs)
    glo, ghi = [0, 0, WIN_SILL], [0, 0, z_top]
    glo[axis], ghi[axis] = pane_at - 0.02, pane_at + 0.02
    glo[1 - axis], ghi[1 - axis] = s0, s1
    glass.mesh.solid(glo, ghi)


for wn, a, b in WINDOWS:
    build_arched_window(wn, a, b)

# Painted dark-green warehouse timber jambs & transoms filling gap between raw 2.71 m opening and double barn door
# Overlap inner wall by 1 cm to seal any sliver between wall and door frame
frames.mesh.box((X1 - 0.01, DOOR_E_RAW[0] - 0.02, GROUND - 0.01), (OUT_E + 0.02, DOOR_E_CLEAR[0], DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)
frames.mesh.box((X1 - 0.01, DOOR_E_CLEAR[1], GROUND - 0.01), (OUT_E + 0.02, DOOR_E_RAW[1] + 0.02, DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)
frames.mesh.box((X1 - 0.01, DOOR_E_CLEAR[0], DOOR_E_CLEAR[2]), (OUT_E + 0.02, DOOR_E_CLEAR[1], DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)
# South courtyard double door jambs
frames.mesh.box((DOOR_S_RAW[0] - 0.02, OUT_S - 0.02, GROUND - 0.01), (DOOR_S_CLEAR[0], Y0 + 0.01, DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)
frames.mesh.box((DOOR_S_CLEAR[1], OUT_S - 0.02, GROUND - 0.01), (DOOR_S_RAW[1] + 0.02, Y0 + 0.01, DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)
frames.mesh.box((DOOR_S_CLEAR[0], OUT_S - 0.02, DOOR_E_CLEAR[2]), (DOOR_S_CLEAR[1], Y0 + 0.01, DOOR_TOP_RAW + 0.02), PAINT_T, DOOR_GREEN, solid=True)

frames.mesh.make()
glass.mesh.make(glass=True)

# TWO real swinging DOUBLE barn doors (each leaf 1.20 m x 2.19 m, ±90° swing both ways!)
door_e_s = p.door('barn', (13.66, DOOR_E_C - 1.201, F), 90)
door_e_n = p.door('barn', (13.66, DOOR_E_C + 1.201, F), 270)
door_s_w = p.door('barn', (DOOR_S_C - 1.201, -9.17, F), 0)
door_s_e = p.door('barn', (DOOR_S_C + 1.201, -9.17, F), 180)

# Exterior sign mounted right above the East street green double door (matching green & gold!)
_sw, _sh, _sd = 2.68, 0.64, 0.045
_sv = np.array([
    [_sd, -_sw / 2, 2.64], [_sd, _sw / 2, 2.64], [_sd, _sw / 2, 2.64 + _sh], [_sd, -_sw / 2, 2.64 + _sh],
    [-0.01, -_sw / 2, 2.64], [-0.01, _sw / 2, 2.64], [-0.01, _sw / 2, 2.64 + _sh], [-0.01, -_sw / 2, 2.64 + _sh],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [1, 1], [0, 1], [0, 0], [1, 0]], float)
_sn = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]], float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material('ps_extsign', (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT_T, (*DOOR_GREEN, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (OUT_E + 0.005, DOOR_E_C, F))

# ---------------------------------------------------------------------------------------------------- hero props & theatre clutter
# Combined into ONE mesh (`props`) for minimal draw calls!
props = sets.Set(p, 'theatre props', (0, 0, F), 270, 10)
pm = props.mesh


def quad_uv(corners, normal, tex, uv, colour=(255, 255, 255), light=1.0):
    pm.face(corners, normal, tex, colour, uv=uv, light=light)


def crate(cx, cy, z, w, d, h, qidx=0, yaw=0.0):
    """Wooden shipping crate with crisp stenciled face from 2x2 atlas."""
    u0, v0 = (qidx % 2) * 0.5 + 0.01, (qidx // 2) * 0.5 + 0.01
    u1, v1 = u0 + 0.48, v0 + 0.48
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hw, hd = w / 2.0, d / 2.0

    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z + lz)

    # 4 vertical faces (stenciled) + top/bottom pine
    sides = [
        ([pt(-hw, -hd, 0), pt(hw, -hd, 0), pt(hw, -hd, h), pt(-hw, -hd, h)], (sa, -ca, 0)),
        ([pt(hw, -hd, 0), pt(hw, hd, 0), pt(hw, hd, h), pt(hw, -hd, h)], (ca, sa, 0)),
        ([pt(hw, hd, 0), pt(-hw, hd, 0), pt(-hw, hd, h), pt(hw, hd, h)], (-sa, ca, 0)),
        ([pt(-hw, hd, 0), pt(-hw, -hd, 0), pt(-hw, -hd, h), pt(-hw, hd, h)], (-ca, -sa, 0)),
    ]
    for corners, n in sides:
        quad_uv(corners, n, CRATE_T, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    quad_uv([pt(-hw, -hd, h), pt(hw, -hd, h), pt(hw, hd, h), pt(-hw, hd, h)], (0, 0, 1), PINE_T, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # Collision box aligned roughly to footprint
    rx = abs(hw * ca) + abs(hd * sa)
    ry = abs(hw * sa) + abs(hd * ca)
    pm.solid((cx - rx, cy - ry, z), (cx + rx, cy + ry, z + h))


def backdrop_flat(x, y, yaw, w, h, qidx, lean=0.0):
    """Tall painted theatre backdrop flat on timber A-frame bracing. Front faces local +x before yaw."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    u0, v0 = (qidx % 2) * 0.5 + 0.008, (qidx // 2) * 0.5 + 0.008
    u1, v1 = u0 + 0.484, v0 + 0.484
    bu0, bv0, bu1, bv1 = 0.508, 0.508, 0.992, 0.992

    def pt(depth, along, z):
        # Lean top backward slightly (-depth)
        ld = depth - lean * (z / h)
        return (x + ld * ca - along * sa, y + ld * sa + along * ca, z)

    hw = w / 2.0
    # Painted front face (+x)
    quad_uv([pt(0.05, -hw, 0.0), pt(0.05, hw, 0.0), pt(0.05, hw, h), pt(0.05, -hw, h)], (ca, sa, 0), DROP_T, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    # Canvas reverse with timber X-brace stencil (-x)
    quad_uv([pt(-0.04, hw, 0.0), pt(-0.04, -hw, 0.0), pt(-0.04, -hw, h), pt(-0.04, hw, h)], (-ca, -sa, 0), DROP_T, [(bu0, bv1), (bu1, bv1), (bu1, bv0), (bu0, bv0)])
    # Perimeter pine frame & rear A-frame kickers
    for sa_off in (-hw, hw):
        pm.rod(pt(0.0, sa_off, 0.0), pt(0.0, sa_off, h), 0.048, PINE_T, (164, 132, 92), sides=4)
    pm.rod(pt(0.0, -hw, h), pt(0.0, hw, h), 0.048, PINE_T, (164, 132, 92), sides=4)
    pm.rod(pt(0.0, -hw, 0.04), pt(0.0, hw, 0.04), 0.048, PINE_T, (164, 132, 92), sides=4)
    for k_y in (-hw * 0.62, hw * 0.62):
        pm.rod(pt(-0.04, k_y, 1.55), pt(-0.62, k_y, 0.02), 0.036, PINE_T, (148, 118, 82), sides=4)
    rx = abs(0.16 * ca) + abs(hw * sa)
    ry = abs(0.16 * sa) + abs(hw * ca)
    pm.solid((x - rx, y - ry, 0.0), (x + rx, y + ry, h))


def plaster_column(cx, cy, z=0.0, height=3.15, r=0.22, horizontal=False, yaw=0.0):
    """Fluted classical white plaster column with square plinth, torus base, fluted shaft, Ionic capital."""
    if not horizontal:
        # Base plinth + stepped torus
        pm.box((cx - r * 1.45, cy - r * 1.45, z), (cx + r * 1.45, cy + r * 1.45, z + 0.18), PAINT_T, PLASTER)
        pm.rod((cx, cy, z + 0.18), (cx, cy, z + 0.30), r * 1.24, PAINT_T, (226, 220, 206), sides=12)
        pm.rod((cx, cy, z + 0.30), (cx, cy, z + height - 0.34), r, PAINT_T, PLASTER, sides=12, end_radius=r * 0.90)
        # Necking ring + flared echinus + square abacus capital
        pm.rod((cx, cy, z + height - 0.34), (cx, cy, z + height - 0.14), r * 0.96, PAINT_T, (224, 218, 204), sides=12, end_radius=r * 1.28)
        pm.box((cx - r * 1.45, cy - r * 1.45, z + height - 0.14), (cx + r * 1.45, cy + r * 1.45, z + height), PAINT_T, PLASTER)
        # Ionic scroll volutes on east/west faces
        for sy in (-1, 1):
            pm.rod((cx - r * 1.25, cy + sy * r * 1.15, z + height - 0.22), (cx + r * 1.25, cy + sy * r * 1.15, z + height - 0.22),
                   0.075, PAINT_T, (220, 214, 198), sides=8)
        pm.solid((cx - r * 1.4, cy - r * 1.4, z), (cx + r * 1.4, cy + r * 1.4, z + height))
    else:
        # Resting cracked plaster column on two timber chocks!
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        hl = height * 0.42
        a_pt = (cx - hl * ca, cy - hl * sa, z + 0.29)
        b_pt = (cx + hl * ca, cy + hl * sa, z + 0.29)
        pm.rod(a_pt, b_pt, r * 0.92, PAINT_T, PLASTER, sides=12)
        # Timber chocks under both ends
        for off in (-hl * 0.65, hl * 0.65):
            chx, chy = cx + off * ca, cy + off * sa
            pm.box((chx - 0.28, chy - 0.14, z), (chx + 0.28, chy + 0.14, z + 0.11), TIMBER_T, (156, 126, 92))
        rx = abs(hl * ca) + r
        ry = abs(hl * sa) + r
        pm.solid((cx - rx, cy - ry, z), (cx + rx, cy + ry, z + 0.56))


def costume_rack(cx, cy, yaw=0.0, length=2.45, seed=1):
    """Rolling galvanized-pipe garment rack packed with colorful hanging period theatre costumes."""
    rng = np.random.RandomState(seed)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)

    hl = length / 2.0
    # Base casters + T-feet
    for lx in (-hl, hl):
        pm.rod(pt(lx, -0.30, 0.08), pt(lx, 0.30, 0.08), 0.022, STEEL, (162, 166, 170), sides=6)
        pm.rod(pt(lx, 0.0, 0.08), pt(lx, 0.0, 1.82), 0.022, STEEL, (162, 166, 170), sides=6)
        for ly in (-0.26, 0.26):
            pm.rod(pt(lx, ly, 0.0), pt(lx, ly, 0.08), 0.04, STEEL, (46, 48, 52), sides=6)
    pm.rod(pt(-hl, 0.0, 1.82), pt(hl, 0.0, 1.82), 0.024, STEEL, (186, 190, 194), sides=8)
    pm.rod(pt(-hl, 0.0, 0.22), pt(hl, 0.0, 0.22), 0.018, STEEL, (150, 154, 158), sides=6)

    # Row of richly colored velvet coats, gowns, capes, tunics on wooden hangers with shoulders & collars!
    palette = [
        (114, 22, 28), (26, 46, 86), (28, 72, 46), (144, 102, 30),
        (76, 30, 64), (178, 162, 132), (38, 40, 48), (128, 52, 28),
        (152, 128, 86), (62, 18, 24), (44, 72, 82),
    ]
    n_items = int(length / 0.21)
    for i in range(n_items):
        lx = -hl + 0.14 + i * ((length - 0.28) / max(1, n_items - 1))
        col = palette[(i + seed * 3) % len(palette)]
        trim_col = (212, 198, 168) if i % 3 == 0 else (158, 114, 38) if i % 3 == 1 else tuple(max(0, c - 24) for c in col)
        g_len = float(rng.uniform(0.92, 1.42))
        g_wid = float(rng.uniform(0.46, 0.58))
        tilt = float(rng.uniform(-0.04, 0.04))
        thick = 0.048
        # Wooden hanger bar & wire hook
        pm.rod(pt(lx, 0.0, 1.82), pt(lx, 0.0, 1.74), 0.008, STEEL, (190, 184, 168), sides=5)
        pm.rod(pt(lx, -g_wid * 0.42, 1.70), pt(lx, g_wid * 0.42, 1.70), 0.014, PINE_T, (158, 122, 78), sides=5)
        # Upper bodice/jacket shoulders (slightly narrower than skirt/coat hem)
        p0 = pt(lx - thick, -g_wid * 0.44, 1.70)
        p1 = pt(lx + thick, -g_wid * 0.44, 1.70)
        p2 = pt(lx + thick, g_wid * 0.44, 1.70)
        p3 = pt(lx - thick, g_wid * 0.44, 1.70)
        # Waist pinch (gives unmistakable garment silhouette!)
        w_hw = g_wid * 0.36
        z_waist = 1.28
        w0 = pt(lx - thick * 1.1, -w_hw, z_waist)
        w1 = pt(lx + thick * 1.1, -w_hw, z_waist)
        w2 = pt(lx + thick * 1.1, w_hw, z_waist)
        w3 = pt(lx - thick * 1.1, w_hw, z_waist)
        # Flared skirt / coat hem
        b_hw = g_wid * float(rng.uniform(0.50, 0.64))
        z_bot = max(0.28, 1.70 - g_len)
        b0 = pt(lx - thick * 1.35 + tilt, -b_hw, z_bot)
        b1 = pt(lx + thick * 1.35 + tilt, -b_hw, z_bot)
        b2 = pt(lx + thick * 1.35 + tilt, b_hw, z_bot)
        b3 = pt(lx - thick * 1.35 + tilt, b_hw, z_bot)
        for quad, n in (
            ([w0, w1, p1, p0], (-sa, -ca, 0)), ([w2, w3, p3, p2], (sa, ca, 0)),
            ([w1, w2, p2, p1], (ca, sa, 0)), ([w3, w0, p0, p3], (-ca, -sa, 0)),
            ([b0, b1, w1, w0], (-sa, -ca, 0)), ([b2, b3, w3, w2], (sa, ca, 0)),
            ([b1, b2, w2, w1], (ca, sa, 0)), ([b3, b0, w0, w3], (-ca, -sa, 0)),
            ([p0, p1, p2, p3], (0, 0, 1)),
        ):
            quad_uv(quad, n, PAINT_T, [(0, 0), (1, 0), (1, 1), (0, 1)], colour=col)
        # Contrasting lapel/collar band at neck
        pm.rod(pt(lx, -0.10, 1.705), pt(lx, 0.10, 1.705), 0.045, PAINT_T, trim_col, sides=6)
    rx = abs(hl * ca) + abs(0.32 * sa)
    ry = abs(hl * sa) + abs(0.32 * ca)
    pm.solid((cx - rx, cy - ry, 0.0), (cx + rx, cy + ry, 1.85))


def stuffed_bear(cx, cy, yaw=0.0):
    """Standing taxidermy grizzly bear mascot on a bolted timber rolling dolly, crimson bow tie & rental tag!"""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(lx, ly, lz):
        # Front of bear faces +x before yaw
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)

    # Slatted rolling dolly plinth (1.0 x 0.9 m)
    for dy in (-0.38, -0.19, 0.0, 0.19, 0.38):
        pm.rod(pt(-0.46, dy, 0.16), pt(0.46, dy, 0.16), 0.05, PINE_T, (158, 124, 82), sides=4)
    for lx in (-0.36, 0.36):
        for ly in (-0.36, 0.36):
            pm.rod(pt(lx, ly, 0.0), pt(lx, ly, 0.12), 0.05, STEEL, (48, 50, 54), sides=6)
    # Hind legs + planted paws
    for sy in (-0.21, 0.21):
        pm.rod(pt(0.08, sy, 0.20), pt(-0.02, sy, 0.90), 0.16, FUR_T, (226, 210, 194), sides=9)
        pm.rod(pt(0.02, sy, 0.21), pt(0.24, sy, 0.21), 0.10, FUR_T, (186, 168, 152), sides=7)
    # Chunky upright torso & broad shoulders
    pm.rod(pt(-0.04, 0.0, 0.72), pt(0.04, 0.0, 1.56), 0.38, FUR_T, (238, 224, 210), sides=11, end_radius=0.33)
    pm.rod(pt(0.02, 0.0, 1.48), pt(0.06, 0.0, 1.82), 0.31, FUR_T, (238, 224, 210), sides=11, end_radius=0.22)
    # Raised dramatic roaring forelegs
    for sy in (-0.32, 0.32):
        pm.rod(pt(0.06, sy, 1.58), pt(0.32, sy * 1.18, 1.38), 0.115, FUR_T, (230, 214, 198), sides=8)
        pm.rod(pt(0.32, sy * 1.18, 1.38), pt(0.46, sy * 1.05, 1.18), 0.095, FUR_T, (214, 196, 178), sides=7)
    # Bear head + rounded ears + tan snout + black nose + glossy glass eyes
    pm.rod(pt(-0.04, 0.0, 1.82), pt(0.18, 0.0, 1.98), 0.20, FUR_T, (238, 224, 210), sides=10, end_radius=0.17)
    pm.rod(pt(0.14, 0.0, 1.91), pt(0.38, 0.0, 1.88), 0.105, PAINT_T, (158, 118, 84), sides=8, end_radius=0.068)
    pm.rod(pt(0.36, 0.0, 1.91), pt(0.41, 0.0, 1.91), 0.04, PAINT_T, (24, 20, 18), sides=7)
    for sy in (-0.14, 0.14):
        pm.rod(pt(0.02, sy, 2.08), pt(0.06, sy * 1.25, 2.15), 0.055, FUR_T, (196, 178, 162), sides=7)
        pm.rod(pt(0.22, sy * 0.62, 1.99), pt(0.25, sy * 0.62, 1.99), 0.022, PAINT_T, (18, 16, 16), sides=6)
    # Askew crimson velvet bow tie!
    pm.rod(pt(0.24, -0.02, 1.66), pt(0.26, -0.15, 1.71), 0.045, PAINT_T, CRIMSON, sides=6)
    pm.rod(pt(0.24, 0.02, 1.66), pt(0.26, 0.15, 1.62), 0.045, PAINT_T, CRIMSON, sides=6)
    # Hanging rental tag on chest: "ACT II - BEAR / DO NOT FEED" (pushed cleanly ahead of fur!)
    quad_uv([pt(0.46, -0.22, 1.18), pt(0.46, 0.22, 1.18), pt(0.46, 0.22, 1.40), pt(0.46, -0.22, 1.40)],
            (ca, sa, 0), TAG_T, [(0, 1), (1, 1), (1, 0), (0, 0)])
    # Reverse backing card so tag looks real from side/behind too
    quad_uv([pt(0.45, 0.22, 1.18), pt(0.45, -0.22, 1.18), pt(0.45, -0.22, 1.40), pt(0.45, 0.22, 1.40)],
            (-ca, -sa, 0), PAINT_T, [(0, 0), (1, 0), (1, 1), (0, 1)], colour=(214, 198, 162))
    pm.rod(pt(0.24, 0.0, 1.64), pt(0.46, 0.0, 1.40), 0.008, PAINT_T, (226, 214, 186), sides=4)
    pm.solid((cx - 0.50, cy - 0.50, 0.0), (cx + 0.50, cy + 0.50, 2.18))


def royal_throne(cx, cy, yaw=0.0):
    """Stepped crimson-and-gold dais + towering carved gilt-wood & velvet royal throne facing +x (yaw rotates)."""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, lz)

    def tbox(x0, y0, z0, x1, y1, z1, tex, col):
        c0 = pt(x0, y0, z0)
        c1 = pt(x1, y0, z0)
        c2 = pt(x1, y1, z0)
        c3 = pt(x0, y1, z0)
        d0 = pt(x0, y0, z1)
        d1 = pt(x1, y0, z1)
        d2 = pt(x1, y1, z1)
        d3 = pt(x0, y1, z1)
        for q, n in (
            ([c0, c1, d1, d0], (sa, -ca, 0)),
            ([c1, c2, d2, d1], (ca, sa, 0)),
            ([c2, c3, d3, d2], (-sa, ca, 0)),
            ([c3, c0, d0, d3], (-ca, -sa, 0)),
            ([d0, d1, d2, d3], (0, 0, 1)),
        ):
            quad_uv(q, n, tex, [(0, 0), (1, 0), (1, 1), (0, 1)], colour=col)

    # Stepped dais (2.2 x 2.0 m, 0.26 m tall) in deep royal burgundy velvet & antique brass nosing
    tbox(-1.05, -1.00, 0.0, 1.05, 1.00, 0.14, TIMBER_T, (86, 20, 22))
    tbox(-0.92, -0.84, 0.14, 0.92, 0.84, 0.26, PAINT_T, BURGUNDY)
    tbox(-1.07, -1.02, 0.12, 1.07, 1.02, 0.15, PAINT_T, GOLD)
    tbox(-0.94, -0.86, 0.24, 0.94, 0.86, 0.27, PAINT_T, GOLD)

    # Throne base, carved bronze legs, deep crimson velvet seat cushion
    tbox(-0.46, -0.46, 0.27, 0.36, 0.46, 0.66, PAINT_T, BRONZE)
    tbox(-0.36, -0.38, 0.66, 0.34, 0.38, 0.78, PAINT_T, CRIMSON)
    # Carved armrests with gilt finial knobs
    for sy in (-1, 1):
        tbox(-0.42, sy * 0.38 - 0.06, 0.66, 0.32, sy * 0.38 + 0.06, 1.02, PAINT_T, GOLD)
        pm.rod(pt(0.30, sy * 0.38, 1.02), pt(0.30, sy * 0.38, 1.12), 0.065, PAINT_T, GOLD, sides=8)
    # Towering arched velvet & antique-gilt backrest (reaches 2.52 m!)
    tbox(-0.48, -0.48, 0.78, -0.32, 0.48, 2.08, PAINT_T, GOLD)
    tbox(-0.34, -0.38, 0.82, -0.26, 0.38, 2.02, PAINT_T, BURGUNDY)
    # Side gilt posts
    for sy in (-0.45, 0.45):
        pm.rod(pt(-0.32, sy, 0.27), pt(-0.32, sy, 2.28), 0.062, PAINT_T, GOLD, sides=8)
    # Crown arch + central finial
    pm.rod(pt(-0.40, -0.40, 2.08), pt(-0.40, 0.0, 2.38), 0.08, PAINT_T, GOLD, sides=8)
    pm.rod(pt(-0.40, 0.40, 2.08), pt(-0.40, 0.0, 2.38), 0.08, PAINT_T, GOLD, sides=8)
    pm.rod(pt(-0.40, 0.0, 2.36), pt(-0.40, 0.0, 2.52), 0.09, PAINT_T, GOLD, sides=8)
    # Golden tassel throw pillow on seat
    tbox(-0.22, -0.20, 0.78, 0.06, 0.20, 0.90, PAINT_T, GOLD)

    pm.solid((cx - 1.08, cy - 1.02, 0.0), (cx + 1.08, cy + 1.02, 0.27))
    pm.solid((cx - 0.50, cy - 0.50, 0.27), (cx + 0.38, cy + 0.50, 2.50))


# ---- Place HERO BACKDROPS (west wall, framing the throne!) ----
backdrop_flat(0.68, 4.35, 0.0, 3.25, 3.65, 0, lean=0.14)    # Midnight forest & moon
backdrop_flat(0.68, -0.50, 0.0, 3.55, 3.85, 1, lean=0.12)   # Venetian sunset arches right behind throne!
backdrop_flat(0.68, -4.75, 0.0, 3.25, 3.65, 2, lean=0.14)   # Wild West canyon
# Extra leaning flat angled in the SW corner showing real braced timber canvas reverse!
backdrop_flat(4.55, -8.35, 118.0, 2.40, 3.10, 0, lean=0.12)

# ---- Place ROYAL THRONE ON DAIS + PLASTER COLUMNS ----
THRONE_AT = (3.45, -0.50)
royal_throne(*THRONE_AT, yaw=0.0)
plaster_column(2.15, 1.55, 0.0, height=3.20, r=0.22)
plaster_column(2.15, -2.55, 0.0, height=3.20, r=0.22)
plaster_column(1.85, 6.75, 0.0, height=3.10, r=0.21)
# Cracked spare column resting on wooden chocks between N2 and throne!
plaster_column(5.55, 4.15, 0.0, height=2.95, r=0.21, horizontal=True, yaw=18.0)

# ---- Place STUFFED BEAR MASCOT (greets visitors entering East street door!) ----
stuffed_bear(8.05, 5.15, yaw=22.0)

# ---- Place COSTUME RACKS (3 rolling pipe racks with period coats & gowns!) ----
costume_rack(6.85, -3.95, yaw=0.0, length=2.65, seed=11)
costume_rack(6.85, -5.85, yaw=0.0, length=2.65, seed=17)
costume_rack(6.95, -8.25, yaw=0.0, length=2.40, seed=23)
# Tailor's mannequin dummy on turned wood tripod beside Rack 1
pm.rod((4.75, -4.15, 0.0), (4.75, -4.15, 1.48), 0.025, TIMBER_T, (112, 78, 48), sides=6)
for ang in (0, 120, 240):
    pm.rod((4.75, -4.15, 0.34), (4.75 + 0.24 * math.cos(math.radians(ang)), -4.15 + 0.24 * math.sin(math.radians(ang)), 0.0),
           0.022, TIMBER_T, (112, 78, 48), sides=6)
pm.rod((4.75, -4.15, 0.92), (4.75, -4.15, 1.46), 0.16, PAINT_T, CRIMSON, sides=10, end_radius=0.20)
pm.rod((4.75, -4.15, 1.46), (4.75, -4.15, 1.56), 0.055, TIMBER_T, (186, 154, 114), sides=8)
pm.solid((4.52, -4.38, 0.0), (4.98, -3.92, 1.58))

# ---- Place WORKBENCH (check-in / repair desk near East street entrance, facing North!) ----
WB_X, WB_Y = 9.95, 2.05
pm.box((WB_X - 1.55, WB_Y - 0.44, 0.84), (WB_X + 1.55, WB_Y + 0.44, 0.90), TIMBER_T, (186, 148, 108), solid=True)
for lx in (-1.42, 1.42):
    for ly in (-0.34, 0.34):
        pm.box((WB_X + lx - 0.05, WB_Y + ly - 0.05, 0.0), (WB_X + lx + 0.05, WB_Y + ly + 0.05, 0.84), STEEL, (62, 66, 70))
pm.box((WB_X - 1.42, WB_Y - 0.36, 0.24), (WB_X + 1.42, WB_Y + 0.36, 0.28), PINE_T, (158, 128, 92))
# Under-bench supply crates & paint cans
crate(WB_X - 0.72, WB_Y, 0.28, 0.62, 0.48, 0.42, qidx=0, yaw=4)
pm.rod((WB_X + 0.65, WB_Y - 0.08, 0.28), (WB_X + 0.65, WB_Y - 0.08, 0.48), 0.09, STEEL, (192, 72, 54), sides=10)
pm.rod((WB_X + 0.90, WB_Y + 0.06, 0.28), (WB_X + 0.90, WB_Y + 0.06, 0.46), 0.08, STEEL, (64, 112, 146), sides=10)
# Workbench top clutter: steel cash box (NO till 2369!), ledger book, paint cans, hammer, desk lamp, stage skull!
pm.box((WB_X + 0.72, WB_Y - 0.14, 0.90), (WB_X + 1.06, WB_Y + 0.14, 1.06), STEEL, (74, 88, 94))
pm.box((WB_X + 0.84, WB_Y - 0.03, 1.06), (WB_X + 0.94, WB_Y + 0.03, 1.09), STEEL, (186, 190, 194))
# Open rental ledger
pm.box((WB_X + 0.12, WB_Y - 0.18, 0.90), (WB_X + 0.56, WB_Y + 0.16, 0.935), PAINT_T, (238, 232, 214))
pm.box((WB_X + 0.33, WB_Y - 0.18, 0.935), (WB_X + 0.35, WB_Y + 0.16, 0.942), PAINT_T, (96, 46, 42))
# Paint cans & brushes on repair side
for ox, oy, col in ((-1.18, -0.10, (196, 68, 52)), (-0.98, 0.12, (218, 178, 72)), (-0.78, -0.18, (64, 98, 134))):
    pm.rod((WB_X + ox, WB_Y + oy, 0.90), (WB_X + ox, WB_Y + oy, 1.08), 0.07, STEEL, col, sides=10)
    pm.rod((WB_X + ox, WB_Y + oy, 1.08), (WB_X + ox, WB_Y + oy, 1.09), 0.072, STEEL, (192, 196, 200), sides=10)
# Prop hammer
pm.rod((WB_X - 0.42, WB_Y - 0.08, 0.92), (WB_X - 0.08, WB_Y + 0.16, 0.92), 0.018, PINE_T, (184, 144, 96), sides=6)
pm.box((WB_X - 0.12, WB_Y + 0.10, 0.90), (WB_X - 0.02, WB_Y + 0.24, 0.96), STEEL, (64, 66, 70))
# Stage skull prop (Hamlet!)
pm.rod((WB_X - 0.56, WB_Y + 0.18, 0.90), (WB_X - 0.56, WB_Y + 0.18, 1.08), 0.085, PAINT_T, (226, 220, 202), sides=9, end_radius=0.07)
# Warm brass gooseneck desk lamp on east corner
pm.rod((WB_X + 1.30, WB_Y - 0.22, 0.90), (WB_X + 1.30, WB_Y - 0.22, 0.95), 0.09, STEEL, GOLD, sides=9)
pm.rod((WB_X + 1.30, WB_Y - 0.22, 0.95), (WB_X + 1.18, WB_Y - 0.10, 1.32), 0.016, STEEL, GOLD, sides=6)
pm.rod((WB_X + 1.18, WB_Y - 0.10, 1.32), (WB_X + 1.12, WB_Y - 0.04, 1.24), 0.095, STEEL, (48, 86, 66), sides=9, end_radius=0.03)
pm.solid((WB_X - 1.56, WB_Y - 0.45, 0.0), (WB_X + 1.56, WB_Y + 0.45, 0.92))

# ---- Place CRATES WITH STENCILS (multiple stacked islands with narrow winding >= 1.15 m paths!) ----
# 1. South-East Crate Cluster (kept well clear of East windows E2/E3!)
crate(11.15, -7.85, 0.0, 1.35, 1.15, 0.95, qidx=3, yaw=-4)
crate(11.18, -7.82, 0.95, 1.05, 0.95, 0.78, qidx=0, yaw=8)
crate(9.80, -7.92, 0.0, 1.10, 1.00, 0.85, qidx=2, yaw=2)
crate(9.75, -7.88, 0.85, 0.88, 0.82, 0.68, qidx=1, yaw=-10)
crate(11.35, -5.95, 0.0, 1.12, 1.08, 0.92, qidx=1, yaw=6)
crate(11.32, -5.92, 0.92, 0.86, 0.82, 0.66, qidx=3, yaw=-8)
# 2. North-West Crate Stack (near NW backdrop & plaster column, clear of window N3!)
crate(2.25, 4.95, 0.0, 1.25, 1.12, 0.94, qidx=2, yaw=5)
crate(2.22, 4.98, 0.94, 0.96, 0.88, 0.72, qidx=0, yaw=-7)
crate(3.65, 5.20, 0.0, 1.05, 0.98, 0.80, qidx=1, yaw=-4)
crate(2.65, 3.65, 0.0, 1.02, 0.88, 0.74, qidx=3, yaw=11)
# 3. Central Low Crate Island (creates dramatic winding aisle between workbench, east windows, and throne!)
crate(9.45, -1.35, 0.0, 1.28, 0.96, 0.78, qidx=0, yaw=-3)
crate(9.38, -1.32, 0.78, 0.86, 0.72, 0.56, qidx=2, yaw=14)
crate(10.85, -1.25, 0.0, 0.98, 0.92, 0.68, qidx=3, yaw=6)
# 4. Small Steamer Trunks & Crates beside South Courtyard Door (keeps door ±90° swing completely clear!)
crate(4.25, -6.75, 0.0, 1.02, 0.68, 0.56, qidx=1, yaw=-8)
crate(4.25, -6.75, 0.56, 0.82, 0.56, 0.44, qidx=3, yaw=5)
# Rolled-up burgundy stage carpet leaning near SE crates
pm.rod((9.05, -8.35, 0.16), (9.35, -8.82, 2.25), 0.15, PAINT_T, (118, 30, 34), sides=9)
# Open wooden A-frame stage ladder near backdrops / north pier
for sx in (-0.28, 0.28):
    pm.rod((5.65 + sx, 7.65, 0.0), (5.65 + sx, 7.20, 2.08), 0.032, PINE_T, (168, 134, 88), sides=4)
    pm.rod((5.65 + sx, 6.65, 0.0), (5.65 + sx, 7.20, 2.08), 0.030, PINE_T, (156, 122, 78), sides=4)
for k in range(5):
    z_st = 0.36 + k * 0.34
    y_st = 7.65 - (z_st / 2.08) * 0.45
    pm.box((5.37, y_st - 0.06, z_st), (5.93, y_st + 0.06, z_st + 0.035), PINE_T, (176, 142, 96))
pm.solid((5.32, 6.60, 0.0), (5.98, 7.72, 2.10))
# Hanging coil of hemp rigging rope on west pilaster + hand truck near south door
pm.rod((0.18, 0.0, 1.38), (0.30, 0.0, 1.38), 0.24, PINE_T, (192, 168, 118), sides=12)
pm.rod((0.20, 0.0, 1.38), (0.31, 0.0, 1.38), 0.14, BRICK_T, (124, 70, 56), sides=10)
# Hand truck / dolly resting against south wall east of courtyard door
pm.box((3.72, -8.88, 0.04), (4.18, -8.46, 0.08), STEEL, (148, 52, 42))
pm.rod((3.76, -8.88, 0.08), (3.76, -8.98, 1.32), 0.022, STEEL, (148, 52, 42), sides=6)
pm.rod((4.14, -8.88, 0.08), (4.14, -8.98, 1.32), 0.022, STEEL, (148, 52, 42), sides=6)
pm.rod((3.76, -8.98, 1.30), (4.14, -8.98, 1.30), 0.022, STEEL, (148, 52, 42), sides=6)
pm.rod((3.68, -8.90, 0.12), (3.75, -8.90, 0.12), 0.11, STEEL, (38, 40, 42), sides=9)
pm.rod((4.15, -8.90, 0.12), (4.22, -8.90, 0.12), 0.11, STEEL, (38, 40, 42), sides=9)
pm.solid((3.66, -9.02, 0.0), (4.24, -8.44, 1.34))

# Small framed hours board inside east door (north pier) — right-reading UVs facing -x!
quad_uv([(X1 - 0.02, 8.05, 1.48), (X1 - 0.02, 8.55, 1.48), (X1 - 0.02, 8.55, 1.98), (X1 - 0.02, 8.05, 1.98)],
        (-1, 0, 0), HOURS_T, [(1, 1), (0, 1), (0, 0), (1, 0)])

# ---- Hanging bare Edison bulbs on braided cords (dropping from the 4 timber trusses!) ----
# NOTE: props origin is at z = F (-3.00), so tie-beam soffit is (H_EAVE - 0.24) - F = 4.71 m above floor!
TIE_Z = (H_EAVE - 0.24) - F
BULB_SPOTS = [
    (10.2, 6.0, 3.45), (10.0, 2.0, 3.20), (4.2, 2.0, 3.45),
    (4.6, -2.0, 3.45), (10.2, -2.0, 3.35), (6.9, -6.0, 3.30), (2.2, -6.0, 3.40),
]
for bx, by, bz in BULB_SPOTS:
    # Braided black cloth cord up to tie beam soffit
    pm.rod((bx, by, bz + 0.14), (bx, by, TIE_Z + 0.02), 0.012, PAINT_T, (34, 32, 30), sides=5)
    # Brass socket collar
    pm.rod((bx, by, bz + 0.05), (bx, by, bz + 0.14), 0.036, STEEL, GOLD, sides=8)
    # Warm glowing bare bulb globe
    pm.rod((bx, by, bz - 0.06), (bx, by, bz + 0.05), 0.072, PAINT_T, (255, 240, 186), sides=9, end_radius=0.044)

props.mesh.make()

# Real game props on workbench & floor: telephone + coffee mug + wooden shop chair behind workbench
sets.telephone(p, (WB_X + 1.05, WB_Y + 0.28, F + 0.90), 90, (44, 48, 52), seed=41)
sets.cup(p, (WB_X + 0.05, WB_Y + 0.28, F + 0.90), 90, (238, 230, 212), mug=True, seed=42)
# Wooden chair (1720, front is -y -> facing 90 looks NORTH +y toward the workbench!)
chair_s = sets.Set(p, 'workbench chair', (WB_X + 0.95, WB_Y - 0.98, F), 90, 43)
ch = chair_s.game(1720, 0, 0, 0)
chair_s.solid_game(ch, 0, 0)
chair_s.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (life.Home)
h = life.Home(p)
h.point('street', 15.10, DOOR_E_C, GROUND)
h.point('door_e', 11.80, DOOR_E_C, F)
h.point('hall_n', 9.95, 4.30, F)
h.point('wb_east', 12.35, 2.05, F)
h.point('wb_se', 12.35, 0.05, F)
h.point('desk_s', WB_X + 0.05, 0.05, F)
h.point('desk', WB_X + 0.05, WB_Y - 1.00, F)
h.point('center_n', 7.35, 2.35, F)
h.point('bear', 9.65, 5.15, F)
h.point('throne_view', 6.35, -0.50, F)
h.point('aisle_e', 12.15, -2.50, F)
h.point('aisle_mid', 8.95, -2.95, F)
h.point('rack1', 6.85, -2.85, F)
h.point('rack_w', 3.85, -2.95, F)
h.point('rack_w2', 3.85, -4.90, F)
h.point('rack2', 6.85, -4.90, F)
h.point('aisle_s', 3.45, -4.90, F)
h.point('door_s', DOOR_S_C, -7.25, F)
h.point('crates_se', 11.20, -4.35, F)
h.link('street', 'door_e', 'hall_n', 'bear')
h.link('door_e', 'wb_east', 'wb_se', 'desk_s', 'desk')
h.link('hall_n', 'center_n', 'throne_view')
h.link('wb_east', 'aisle_e', 'crates_se')
h.link('aisle_e', 'aisle_mid', 'rack1')
h.link('throne_view', 'rack1', 'rack_w', 'rack_w2', 'rack2')
h.link('rack_w2', 'aisle_s', 'door_s')
h.link('aisle_mid', 'throne_view')

# Working spots for the 3 San Fierro theatre crew members (no uniform models!)
h.spot('at_desk', 'desk', (WB_X + 0.05, WB_Y - 0.90), (0, 1), 'stand', F)
h.spot('at_bear', 'bear', (9.25, 5.15), (-1, 0), 'look', F)
h.spot('at_throne', 'throne_view', (6.15, -0.50), (-1, 0), 'look', F)
h.spot('at_racks', 'rack2', (6.85, -4.90), (0, -1), 'look', F)
h.spot('at_crates', 'crates_se', (11.20, -4.65), (0, -1), 'look', F)
h.spot('talk_bench', 'hall_n', (9.95, 3.85), (0, -1), 'talk', F)
h.away(15.20, 17.50, GROUND)
h.away_during('RIOT2', 'CESAR1')
h.person(170, 'man', {7: 'out', 9: 'at_desk', 13: 'at_throne', 15: 'at_desk', 19: 'out'})
h.person(215, 'woman', {8: 'out', 10: 'at_racks', 13: 'talk_bench', 15: 'at_racks', 18: 'out'})
h.person(240, 'man', {9: 'out', 11: 'at_crates', 13: 'at_bear', 15: 'at_crates', 18: 'out'})

# ---------------------------------------------------------------------------------------------------- indoor zone, openings & goals
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.2), *local(X1, Y1, H_RIDGE + 0.2))
p.ini = '''[Indoor.PropStoreSF]
Box=%s
Rotation=0.0000
Sky=4
Windows=1
''' % box

p.street = local(15.80, DOOR_E_C, GROUND + 0.5)
p.opening((X1, DOOR_E_CLEAR[0], F), (OUT_E, DOOR_E_CLEAR[1], DOOR_E_CLEAR[2]), axis=0)
p.opening((DOOR_S_CLEAR[0], OUT_S, F), (DOOR_S_CLEAR[1], Y0, DOOR_S_CLEAR[2]), axis=1)
for wn, a, b in WINDOWS:
    if wn == 'E':
        p.opening((X1, a, WIN_SILL), (OUT_E, b, WIN_SPRING + WIN_RISE), axis=0)
    else:
        p.opening((a, Y1, WIN_SILL), (b, OUT_N, WIN_SPRING + WIN_RISE), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'east door inside': (11.80, DOOR_E_C),
    'south door inside': (DOOR_S_C, -7.25),
    'courtyard outside': (DOOR_S_C, -10.80),
    'workbench front': (9.95, 3.65),
    'workbench back': (10.25, 0.72),
    'stuffed bear': (9.45, 5.15),
    'throne front': (6.15, -0.50),
    'backdrop forest': (2.60, 2.75),
    'costume aisle': (6.85, -4.90),
    'se crates': (11.20, -4.35),
    'nw crates': (4.60, 5.05),
    'east windows': (12.15, -2.50),
}.items()}

EYES = [local(*q) for q in (
    (11.80, DOOR_E_C, F + 1.65),
    (DOOR_S_C, -7.25, F + 1.65),
    (9.95, 4.30, F + 1.65),
    (6.35, -0.50, F + 1.65),
    (6.85, -4.90, F + 1.65),
    (12.15, -2.50, F + 1.65),
    (10.25, 0.72, F + 1.65),
    (3.45, -4.90, F + 1.65),
    (11.20, -4.35, F + 1.65),
    (5.55, 6.20, F + 1.65),
    (8.65, -7.05, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((26.5, 4.2, -1.0), (13.6, 5.0, -0.8), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((6.8, -0.1, 28.5), (6.8, 0.0, -3.0), (1280, 800), 56, cut=B.position[2] + H_WALL - 0.15)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((12.40, 6.25, F + 1.72), (2.40, -0.20, F + 1.45), (1280, 800), 80)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((4.10, -7.40, F + 1.75), (9.80, 3.20, F + 1.40), (1280, 800), 80)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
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
