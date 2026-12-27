"""Jade Root Herbals in San Fierro: the south-west corner unit of smallshop_10_sfs05.

A 1992 corner herbal medicine shop and tea dispensary with single-colour jade-green ceramic floor tiles, continuous
aged lime-plaster walls, dark timber ceiling beams, a full floor-to-ceiling wall of small dark wooden apothecary drawers
with cream paper labels, rows of glass specimen jars filled with dried herbs and blossoms, four red-lacquered timber
pillars with gold collars, warm-glowing ribbed paper lanterns, brass apothecary balance scales and an abacus on a dark
rosewood counter, a central woven-basket market stand overflowing with dried roots, a sunlit low tea table and carved
stools corner, and east-wall apothecary shelving with glazed ceramic crocks and a framed botanical root chart.

Both street entrances (south and west) and both wide 6.1 m corner display windows are real and cut cleanly to match the
exact bays of smallshop_10_sfs05, replacing the building's boarded posters with clear framed shop glass and red-lacquered
fascia signs.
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

p = Place('HerbShopSF', 'smallshop_10_sfs05', (-2147, -50), 102100, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of smallshop_10_sfs05 (aligned with world axes, origin at -2147.297, -49.703, 36.500):
# Flat surrounding sidewalk (roadssfse45, roadssfse46) sits cleanly at local z = -2.180.
F = -2.13                           # 5.0 cm above sidewalk z = -2.180 everywhere under the room
H = 0.80                            # 2.93 m interior ceiling right under the fascia beam (0.805..2.188)
X0, X1 = -9.58, -0.82               # inner west (street) and east (partition) wall faces: 8.76 m wide
Y0, Y1 = -10.22, -1.46              # inner south (street) and north (partition) wall faces: 8.76 m deep

# Exact measured shopfront openings of the SW corner unit of smallshop_10_sfs05:
SOUTH_DOOR_BAY = (-9.539, -6.883, -2.180, 0.805)     # door panel face at y = -10.430
SOUTH_WIN_BAY = (-6.883, -0.766, -1.953, 0.805)      # window face at y = -10.289
WEST_DOOR_BAY = (-4.086, -1.430, -2.180, 0.805)      # door panel face at x = -9.773
WEST_WIN_BAY = (-10.203, -4.086, -1.953, 0.805)      # window face at x = -9.633

# Real swinging 'portal' doors (0.95 x 2.10 m) framed inside each door bay with glazed sidelight + transom
S_DOOR_HINGE = (-9.48, -10.34)       # faces 0 deg (+x) -> leaf spans x = -9.48..-8.53, z = F..F+2.10
W_DOOR_HINGE = (-9.69, -2.47)        # faces 90 deg (+y) -> leaf spans y = -2.47..-1.52, z = F..F+2.10

# ---------------------------------------------------------------------------------------------------- palette & textures
WOOD = sets.WOOD
STEEL = sets.STEEL
CREAM = (242, 232, 206)
INK = (38, 28, 22)
LACQUER_RED = (146, 30, 26)
LACQUER_DARK = (108, 20, 18)
ROSEWOOD = (64, 38, 26)
WALNUT = (82, 50, 32)
EBONY = (36, 26, 22)
BRASS = (196, 154, 68)
BRASS_DARK = (142, 106, 44)
JADE = (66, 104, 84)
PLASTER_COL = (232, 222, 198)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def sign(name, size, background, texts, border=None, inner=None, face='georgiab'):
    w, h = size
    img = Image.new('RGB', size, background)
    d = ImageDraw.Draw(img)
    if border:
        bw = max(3, h // 24)
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=bw)
        if inner:
            d.rectangle((bw + 8, bw + 8, w - bw - 9, h - bw - 9), outline=inner, width=max(2, bw // 2))
    for y, text, tall, colour in texts:
        s = int(tall * h)
        while s > 8 and d.textlength(text, font=font(s, face)) > 0.86 * w:
            s -= 1
        d.text((w / 2, y * h), text, font=font(s, face), fill=colour, anchor='mm')
    return p.texture(name, img)


# 1. Single-colour jade/celadon ceramic floor tile (one muted colour, NOT checked!)
rng = np.random.RandomState(201)
tile = np.zeros((128, 128, 3), dtype=float)
tile[:, :] = (64, 98, 78)
for ry in range(2):
    for rx in range(2):
        y0, x0 = ry * 64, rx * 64
        delta = rng.uniform(-5, 5)
        tile[y0:y0 + 64, x0:x0 + 64, 0] += delta * 0.8
        tile[y0:y0 + 64, x0:x0 + 64, 1] += delta
        tile[y0:y0 + 64, x0:x0 + 64, 2] += delta * 0.85
        # Subtle worn bevel highlights near edges
        tile[y0 + 2:y0 + 4, x0 + 2:x0 + 62] += 7
        tile[y0 + 2:y0 + 62, x0 + 2:x0 + 4] += 5
        tile[y0 + 60:y0 + 62, x0 + 2:x0 + 62] -= 7
        tile[y0 + 2:y0 + 62, x0 + 60:x0 + 62] -= 5
# Thin dark olive-charcoal grout lines
for g in (0, 1, 63, 64, 65, 127):
    tile[g, :] = (38, 52, 44)
    tile[:, g] = (38, 52, 44)
tile += rng.normal(0, 3.0, (128, 128, 1))
FLOOR_T = p.texture('hr_tile', Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)), plain=True)

# 2. Warm aged lime plaster for walls & ceiling bays
p_arr = np.random.RandomState(202).normal(228, 3.5, (128, 128, 1)).repeat(3, 2)
p_arr[..., 1] -= 4
p_arr[..., 2] -= 16
PLASTER_T = p.texture('hr_plaster', Image.fromarray(np.clip(p_arr, 0, 255).astype(np.uint8)), plain=True)

# 3. Dark walnut/rosewood wood grain
rng_w = np.random.RandomState(203)
w_arr = np.zeros((128, 128, 3), dtype=float)
w_arr[:, :] = (76, 46, 30)
for row in range(128):
    w_arr[row, :, :] += math.sin(row * 0.45) * 6 + rng_w.uniform(-3, 3)
w_arr += rng_w.normal(0, 2.5, (128, 128, 1))
DARKWOOD_T = p.texture('hr_wood', Image.fromarray(np.clip(w_arr, 0, 255).astype(np.uint8)), plain=True)

# 4. Warm red lacquer texture (subtle vertical satin sheen)
rng_l = np.random.RandomState(204)
l_arr = np.zeros((64, 64, 3), dtype=float)
l_arr[:, :] = (146, 30, 26)
for x in range(64):
    l_arr[:, x, :] += math.sin(x * math.pi / 32.0) * 10
l_arr += rng_l.normal(0, 2.0, (64, 64, 1))
LACQUER_T = p.texture('hr_lacquer', Image.fromarray(np.clip(l_arr, 0, 255).astype(np.uint8)), plain=True)

# 5. Woven rattan/bamboo basket weave
bask = Image.new('RGB', (128, 128), (154, 114, 66))
db = ImageDraw.Draw(bask)
for y in range(0, 128, 8):
    shade = 10 if (y // 8) % 2 else -10
    db.rectangle((0, y, 127, y + 6), fill=(156 + shade, 116 + shade, 66 + shade // 2))
    db.line((0, y + 7, 127, y + 7), fill=(88, 60, 32), width=1)
    off = 8 if (y // 8) % 2 else 0
    for x in range(off, 128, 16):
        db.line((x, y, x, y + 6), fill=(98, 68, 36), width=2)
        db.rectangle((x + 2, y + 1, x + 13, y + 5), fill=(176 + shade // 2, 134 + shade // 2, 80))
bask_arr = np.asarray(bask, float) + np.random.RandomState(205).normal(0, 3.5, (128, 128, 1))
BASKET_T = p.texture('hr_basket', Image.fromarray(np.clip(bask_arr, 0, 255).astype(np.uint8)), plain=True)

# 6. Warm ribbed paper lantern texture (cream-amber rice paper with bamboo rings)
lant = Image.new('RGB', (128, 128), (242, 198, 118))
dl = ImageDraw.Draw(lant)
for y in range(128):
    # Warmer amber-gold in the middle where the bulb glows
    glow = 1.0 - abs((y - 64) / 64.0) ** 1.6
    r = int(196 + 56 * glow)
    g = int(112 + 104 * glow)
    b = int(48 + 76 * glow)
    dl.line((0, y, 127, y), fill=(r, g, b))
for y in range(12, 128, 16):
    dl.line((0, y, 127, y), fill=(122, 54, 24), width=2)
dl.rectangle((0, 0, 127, 8), fill=(138, 28, 24))
dl.rectangle((0, 119, 127, 127), fill=(138, 28, 24))
LANTERN_T = p.texture('hr_lantern', lant, plain=True)

# Red festival lantern texture for window accents
rlant = Image.new('RGB', (128, 128), (196, 48, 34))
drl = ImageDraw.Draw(rlant)
for y in range(128):
    glow = 1.0 - abs((y - 64) / 64.0) ** 1.5
    drl.line((0, y, 127, y), fill=(int(156 + 76 * glow), int(28 + 54 * glow), int(22 + 24 * glow)))
for y in range(12, 128, 16):
    drl.line((0, y, 127, y), fill=(96, 20, 16), width=2)
drl.line((0, 56, 127, 56), fill=(214, 174, 78), width=2)
drl.line((0, 72, 127, 72), fill=(214, 174, 78), width=2)
RLANTERN_T = p.texture('hr_rlantern', rlant, plain=True)

# 7. Crisp apothecary drawer wall texture (8 x 8 small dark wooden drawers with cream labels & brass pulls!)
HERB_LABELS = [
    'GINSENG', 'GINGER', 'LOTUS', 'LICORICE', 'REISHI', 'GOJI', 'CASSIA', 'PEONY',
    'FENNEL', 'BURDOCK', 'MINT', 'SAGE', 'ANISE', 'CLOVE', 'GINKGO', 'THYME',
    'NETTLE', 'VALERIAN', 'YARROW', 'KELP', 'SENNA', 'RUE', 'MULLEIN', 'MYRRH',
    'FRANK', 'ALOE', 'CHAMOMILE', 'ELDER', 'HAWTHORN', 'BONESET', 'COMFREY', 'HYSSOP',
    'KUDZU', 'ASTRAG', 'BUPLEUR', 'SCHISAN', 'ANGELIC', 'DANDELN', 'GENTIAN', 'HOREHND',
    'JUNIPER', 'LAVENDR', 'LOBELIA', 'MARIGLD', 'MARJORM', 'MEADOW', 'OATSTRW', 'ORRIS',
    'PASSION', 'PLANTN', 'PLEURSY', 'REDBARK', 'ROSEHIP', 'SAFFLR', 'SASSAFR', 'SKULLCP',
    'SORREL', 'TANSY', 'TURMERC', 'VERBENA', 'VETIVER', 'WILLOW', 'WORMWD', 'ZEDOARY',
]
drw = Image.new('RGB', (512, 512), (48, 28, 18))
dd = ImageDraw.Draw(drw)
rng_d = np.random.RandomState(206)
COLS, ROWS = 8, 8
cw, ch = 512 // COLS, 512 // ROWS
lbl_f = font(9, 'arialbd')
for row in range(ROWS):
    for col in range(COLS):
        x0, y0 = col * cw + 3, row * ch + 3
        x1, y1 = (col + 1) * cw - 4, (row + 1) * ch - 4
        # Drawer front with rich dark walnut tone variation
        dv = int(rng_d.randint(-10, 12))
        dd.rectangle((x0, y0, x1, y1), fill=(78 + dv, 46 + dv // 2, 28 + dv // 3), outline=(30, 18, 12), width=2)
        dd.line((x0 + 2, y0 + 2, x1 - 2, y0 + 2), fill=(108 + dv, 68 + dv // 2, 44), width=1)
        # Cream paper label across upper half
        lx0, ly0, lx1, ly1 = x0 + 6, y0 + 8, x1 - 6, y0 + 30
        pv = int(rng_d.randint(-10, 6))
        dd.rectangle((lx0, ly0, lx1, ly1), fill=(232 + pv, 218 + pv, 182 + pv), outline=(124, 40, 32), width=1)
        name_txt = HERB_LABELS[(row * COLS + col) % len(HERB_LABELS)]
        dd.text(((lx0 + lx1) / 2, (ly0 + ly1) / 2 + 1), name_txt, font=lbl_f, fill=(38, 26, 20), anchor='mm')
        # Small dark-brass cup pull handle below label
        mx, my = (x0 + x1) // 2, y1 - 15
        dd.rectangle((mx - 10, my - 4, mx + 10, my + 4), fill=(176, 134, 52), outline=(88, 62, 22), width=1)
        dd.rectangle((mx - 6, my - 2, mx + 6, my + 1), fill=(68, 48, 20))
DRAWERS_T = p.texture('hr_drawers', drw)

# 8. Botanical herb & root wall chart (crisp aged parchment)
chart = Image.new('RGB', (512, 384), (232, 218, 184))
dch = ImageDraw.Draw(chart)
dch.rectangle((8, 8, 503, 375), outline=LACQUER_DARK, width=5)
dch.rectangle((16, 16, 495, 367), outline=JADE, width=2)
dch.text((256, 42), 'MEDICINAL ROOTS & HERBS', font=font(24, 'georgiab'), fill=LACQUER_DARK, anchor='mm')
dch.line((44, 62, 468, 62), fill=LACQUER_DARK, width=2)
specs = [
    (100, 155, 'GINSENG', 'Tonic Root', (196, 164, 108), 'root'),
    (256, 155, 'REISHI', 'Dried Cap', (138, 56, 36), 'cap'),
    (412, 155, 'GINGER', 'Warm Rhizome', (192, 152, 86), 'root'),
    (100, 285, 'LOTUS SEED', 'Calming Tea', (214, 198, 156), 'pod'),
    (256, 285, 'GOJI BERRY', 'Sweet Tonic', (178, 46, 36), 'berry'),
    (412, 285, 'CHRYSANTH.', 'Cooling Bloom', (224, 194, 88), 'flower'),
]
for sx, sy, title, sub, col, kind in specs:
    dch.rectangle((sx - 56, sy - 66, sx + 56, sy + 52), outline=(170, 152, 118), width=1)
    if kind == 'root':
        dch.line((sx, sy - 46, sx - 4, sy - 8), fill=(116, 86, 48), width=9)
        dch.line((sx - 4, sy - 8, sx - 22, sy + 16), fill=col, width=7)
        dch.line((sx - 4, sy - 8, sx + 18, sy + 18), fill=col, width=6)
        dch.line((sx + 10, sy + 4, sx + 28, sy + 10), fill=(116, 86, 48), width=4)
        dch.line((sx - 12, sy + 2, sx - 30, sy - 6), fill=(116, 86, 48), width=4)
    elif kind == 'cap':
        dch.line((sx, sy + 18, sx + 4, sy - 16), fill=(98, 44, 28), width=10)
        dch.ellipse((sx - 34, sy - 42, sx + 34, sy - 6), fill=col, outline=(84, 34, 22), width=3)
    elif kind == 'pod':
        dch.ellipse((sx - 26, sy - 38, sx + 26, sy + 4), fill=(138, 126, 82), outline=(76, 68, 42), width=2)
        for ox, oy in ((-10, -22), (8, -22), (0, -10), (-12, -8), (12, -8)):
            dch.ellipse((sx + ox - 5, sy + oy - 5, sx + ox + 5, sy + oy + 5), fill=col, outline=(88, 72, 46))
    elif kind == 'berry':
        dch.line((sx - 26, sy + 14, sx + 24, sy - 36), fill=(86, 70, 44), width=3)
        for ox, oy in ((-14, 0), (-2, -14), (12, -18), (6, -2), (-6, -26), (18, -6)):
            dch.ellipse((sx + ox - 7, sy + oy - 5, sx + ox + 7, sy + oy + 5), fill=col, outline=(96, 28, 22))
    elif kind == 'flower':
        for k in range(10):
            ang = k * math.pi / 5
            px, py = sx + math.cos(ang) * 18, sy - 16 + math.sin(ang) * 18
            dch.ellipse((px - 8, py - 8, px + 8, py + 8), fill=col, outline=(168, 134, 48))
        dch.ellipse((sx - 9, sy - 25, sx + 9, sy - 7), fill=(186, 124, 36))
    dch.text((sx, sy + 28), title, font=font(12, 'arialbd'), fill=INK, anchor='mm')
    dch.text((sx, sy + 43), sub, font=font(10, 'arial'), fill=(84, 68, 52), anchor='mm')
dch.text((256, 352), 'Prepared daily  -  Whole roots, bark & blossoms', font=font(13, 'arial'), fill=(92, 74, 54), anchor='mm')
CHART_T = p.texture('hr_chart', chart.resize((512, 512), Image.Resampling.LANCZOS))

# 9. Muted sage-olive woven tea mat (calm uniform woven cloth — NOT dirt!)
mat_arr = np.zeros((64, 64, 3), dtype=float)
mat_arr[:, :] = (82, 108, 78)
for i in range(0, 64, 4):
    mat_arr[i, :, :] += 8
    mat_arr[:, i, :] -= 4
mat_arr += np.random.RandomState(207).normal(0, 2.0, (64, 64, 1))
TEAMAT_T = p.texture('hr_teamat', Image.fromarray(np.clip(mat_arr, 0, 255).astype(np.uint8)), plain=True)

# 10. Crisp signs & 1992 wall calendar
sign('hr_ext_south', (512, 128), LACQUER_RED, [
    (0.38, 'JADE ROOT HERBALS', 0.36, (244, 214, 128)),
    (0.75, 'TONICS  -  DRIED ROOTS  -  TEAS', 0.19, CREAM),
], border=(218, 174, 78), inner=(192, 146, 62))

sign('hr_ext_west', (512, 128), LACQUER_RED, [
    (0.38, 'JADE ROOT HERBALS', 0.36, (244, 214, 128)),
    (0.75, 'SAN FIERRO APOTHECARY', 0.19, CREAM),
], border=(218, 174, 78), inner=(192, 146, 62))

sign('hr_banner', (512, 128), LACQUER_DARK, [
    (0.50, 'HOUSE BLENDS & TONICS', 0.42, (244, 214, 128)),
], border=(206, 164, 72))

sign('hr_hours', (256, 256), CREAM, [
    (0.18, 'OPEN DAILY', 0.18, LACQUER_DARK),
    (0.42, 'Mon - Sat   9 - 7', 0.11, INK),
    (0.58, 'Sunday     10 - 5', 0.11, INK),
    (0.76, 'Tea poured fresh', 0.095, JADE),
    (0.89, 'Custom root blends', 0.09, JADE),
], border=LACQUER_DARK, face='arialbd')

sign('hr_joke', (256, 128), CREAM, [
    (0.32, 'No refunds on', 0.21, INK),
    (0.68, 'love potions. - Mr. Chen', 0.17, LACQUER_DARK),
], border=BRASS_DARK, face='arialbd')

# Hand-lettered stake labels for dried root baskets
ROOT_TAG_TEX = {}
for key, label in (('ginger', 'GINGER'), ('ginseng', 'GINSENG'), ('licorice', 'LICORICE'),
                   ('burdock', 'BURDOCK'), ('lotus', 'LOTUS'), ('reishi', 'REISHI')):
    ROOT_TAG_TEX[key] = sign('hr_t_' + key, (128, 64), (232, 216, 176),
                             [(0.50, label, 0.42, INK)], border=ROSEWOOD, face='arialbd')

# Clean 1992 wall calendar (October 1992 started on Thursday, index 4)
cal = Image.new('RGB', (256, 256), (242, 234, 214))
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 72), fill=LACQUER_DARK)
dc.text((128, 28), 'JADE ROOT', font=font(24, 'georgiab'), fill=(244, 214, 128), anchor='mm')
dc.text((128, 54), 'OCTOBER 1992', font=font(17, 'arialbd'), fill=CREAM, anchor='mm')
for i, ch in enumerate(('S', 'M', 'T', 'W', 'T', 'F', 'S')):
    dc.text((22 + i * 35, 92), ch, font=font(15, 'arialbd'), fill=LACQUER_RED if i == 0 else JADE, anchor='mm')
dc.line((10, 105, 246, 105), fill=(182, 172, 150), width=2)
day = 1
for r in range(6):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 22
        if day == 12:
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=LACQUER_RED, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=INK, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=ROSEWOOD, width=4)
CAL_T = p.texture('hr_cal', cal)

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """ONE continuous aged plaster wall from floor to ceiling + slim dark wood baseboard & cornice."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            z1 = min(g0, H)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)], normal, PLASTER_T, (255, 255, 255), 1.4)
            z = max(z, g1)
    # Slim dark rosewood skirting board and ceiling cornice (skip doorway cuts)
    for z0, z1, thick, col in ((F, F + 0.09, 0.02, ROSEWOOD), (H - 0.08, H, 0.03, ROSEWOOD)):
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, DARKWOOD_T, (235, 220, 205))


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(H, H)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.14 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Single-colour jade-green ceramic tile floor + thresholds extending cleanly under both real doors to the sidewalk
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 0.85)
flat(SOUTH_DOOR_BAY[0], -10.46, SOUTH_DOOR_BAY[1], Y0, F, True, FLOOR_T, 0.85)
flat(-9.80, WEST_DOOR_BAY[0], X0, WEST_DOOR_BAY[1], F, True, FLOOR_T, 0.85)
# Aged cream lime-plaster ceiling (2 cm below fascia bottom at 0.805 to prevent z-fighting)
flat(X0, Y0, X1, Y1, H - 0.02, False, PLASTER_T, 1.5, light=1.10)
# Dark timber ceiling beams running north-south and east-west
for bx in (-7.40, -5.12, -2.85):
    m.box((bx - 0.09, Y0, H - 0.16), (bx + 0.09, Y1, H - 0.02), DARKWOOD_T, (220, 204, 186))
for by in (-8.35, -4.85):
    m.box((X0, by - 0.09, H - 0.16), (X1, by + 0.09, H - 0.02), DARKWOOD_T, (220, 204, 186))

# Solid floor & ceiling slabs
m.solid((X0 - 0.25, Y0 - 0.25, F - 0.14), (X1 + 0.12, Y1 + 0.12, F))
m.solid((X0 - 0.30, Y0 - 0.30, H - 0.02), (X1 + 0.12, Y1 + 0.12, H + 0.15))

south_holes = [(SOUTH_DOOR_BAY[0], SOUTH_DOOR_BAY[1], F, SOUTH_DOOR_BAY[3]),
               (SOUTH_WIN_BAY[0], SOUTH_WIN_BAY[1], SOUTH_WIN_BAY[2], SOUTH_WIN_BAY[3])]
west_holes = [(WEST_DOOR_BAY[0], WEST_DOOR_BAY[1], F, WEST_DOOR_BAY[3]),
              (WEST_WIN_BAY[0], WEST_WIN_BAY[1], WEST_WIN_BAY[2], WEST_WIN_BAY[3])]

wall(1, Y0, X0, X1, 1, south_holes)
wall(0, X0, Y0, Y1, 1, west_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1, west_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X1, Y0, Y1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows, storefront frames & real doors
sets.glass(p)
frames = sets.Set(p, 'storefront frames', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'storefront glass', (0, 0, 0), 270, 0)


def fbox(low, high, col=ROSEWOOD, tex=DARKWOOD_T, solid=False):
    frames.mesh.box(low, high, tex, (255, 255, 255) if tex == LACQUER_T else (228, 210, 192), solid=solid)


def glass_pane(axis, at, u0, u1, z0, z1, normal):
    pt = lambda u, z: (at, u, z) if axis == 0 else (u, at, z)
    q = [pt(u0, z0), pt(u1, z0), pt(u1, z1), pt(u0, z1)]
    glass.mesh.face(q, normal, 'a51_glass', (214, 226, 222), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = at - 0.02, at + 0.02
    low[1 - axis], high[1 - axis] = u0, u1
    glass.mesh.solid(low, high)


def build_display_window(axis, u0, u1, z0, z1, pane_at, inner, normal, outward_sign):
    # Outer dark rosewood perimeter frame
    def rbox(a0, a1, w0, w1, half_d=0.055, at=pane_at, tex=DARKWOOD_T):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - half_d, at + half_d
        low[1 - axis], high[1 - axis] = a0, a1
        fbox(low, high, tex=tex)

    rbox(u0, u1, z0, z0 + 0.07)                     # bottom sill rail
    rbox(u0, u1, z1 - 0.09, z1 + 0.05)              # top head rail (tucks behind concrete fascia)
    rbox(u0, u1, 0.24, 0.30, half_d=0.045)          # transom rail
    rbox(u0 - 0.022, u0 + 0.07, z0, z1)             # left stile (2.2 cm off cut.frame plane, zero flicker!)
    rbox(u1 - 0.07, u1 + 0.022, z0, z1)             # right stile (2.2 cm off cut.frame plane, zero flicker!)
    # 3 wide bays with slim mullions + subtle red-lacquer accent strips in the upper transom
    span = u1 - u0
    for k in (1, 2):
        mu = u0 + span * k / 3.0
        rbox(mu - 0.03, mu + 0.03, z0, z1, half_d=0.04)
    for k in range(3):
        b0 = u0 + span * k / 3.0
        b1 = u0 + span * (k + 1) / 3.0
        bm = (b0 + b1) / 2.0
        rbox(bm - 0.015, bm + 0.015, 0.30, z1 - 0.07, half_d=0.025, tex=LACQUER_T)
    glass_pane(axis, pane_at, u0 + 0.07, u1 - 0.07, z0 + 0.07, z1 - 0.07, normal)
    # Interior warm wooden display sill
    low, high = [0, 0, z0 - 0.05], [0, 0, z0 + 0.02]
    low[axis], high[axis] = sorted((inner, inner - 0.24 * outward_sign))
    low[1 - axis], high[1 - axis] = u0, u1
    fbox(low, high, tex=DARKWOOD_T, solid=True)


# South display window (y = -10.289, faces +y into room)
build_display_window(1, SOUTH_WIN_BAY[0], SOUTH_WIN_BAY[1], SOUTH_WIN_BAY[2], SOUTH_WIN_BAY[3], -10.289, Y0, (0, 1, 0), -1)
# West display window (x = -9.633, faces +x into room)
build_display_window(0, WEST_WIN_BAY[0], WEST_WIN_BAY[1], WEST_WIN_BAY[2], WEST_WIN_BAY[3], -9.633, X0, (1, 0, 0), -1)

# South door bay frame + glazed sidelight + transom (x = -9.539..-6.883, y = -10.34)
# Clear portal door opening 0.89 x 2.05 m so the 0.95 x 2.10 leaf overlaps left, right & top jambs by 3-5 cm!
S_HEAD = F + 2.05  # -0.08
fbox((-9.60, -10.41, F), (-9.45, -10.22, SOUTH_DOOR_BAY[3] + 0.05), solid=True)    # west jamb seals completely into wall
fbox((-8.56, -10.41, F), (-8.46, -10.22, SOUTH_DOOR_BAY[3] + 0.05), solid=True)    # hinge-opposite mullion
fbox((-6.96, -10.41, F), (-6.84, -10.22, SOUTH_DOOR_BAY[3] + 0.05), solid=True)    # east jamb seals cleanly to window bay
fbox((-9.60, -10.41, S_HEAD), (-6.84, -10.22, S_HEAD + 0.10), solid=True)          # transom bar
fbox((-9.60, -10.41, SOUTH_DOOR_BAY[3] - 0.09), (-6.84, -10.22, SOUTH_DOOR_BAY[3] + 0.05), solid=True)
# Sidelight low kick panel with dark rosewood border trim + glazing (x = -8.46..-6.96)
fbox((-8.46, -10.39, F), (-6.96, -10.26, F + 0.56), tex=DARKWOOD_T, solid=True)
fbox((-8.36, -10.40, F + 0.10), (-7.06, -10.25, F + 0.48), tex=LACQUER_T)
fbox((-8.46, -10.41, F + 0.56), (-6.96, -10.25, F + 0.62), solid=True)
fbox((-7.73, -10.38, F + 0.62), (-7.68, -10.30, S_HEAD), tex=DARKWOOD_T)
glass_pane(1, -10.34, -8.46, -6.96, F + 0.62, S_HEAD, (0, 1, 0))
# Upper transom glass + decorative red lacquer lattice bars
for lx in (-9.01, -7.71):
    fbox((lx - 0.02, -10.37, S_HEAD + 0.10), (lx + 0.02, -10.31, SOUTH_DOOR_BAY[3] - 0.09), tex=LACQUER_T)
glass_pane(1, -10.34, -9.45, -6.96, S_HEAD + 0.10, SOUTH_DOOR_BAY[3] - 0.09, (0, 1, 0))

# West door bay frame + glazed sidelight + transom (y = -4.086..-1.430, x = -9.69)
# Clear portal door opening 0.89 x 2.05 m (y = -2.44..-1.55); outer face at -9.753 (2.0 cm recessed from -9.773)
fbox((-9.753, -1.55, F), (-9.565, -1.40, WEST_DOOR_BAY[3] + 0.05), solid=True)      # north jamb seals past reveal
fbox((-9.753, -2.54, F), (-9.565, -2.44, WEST_DOOR_BAY[3] + 0.05), solid=True)      # south mullion beside door
fbox((-9.793, -4.14, F), (-9.565, -4.00, WEST_DOOR_BAY[3] + 0.05), solid=True)      # south jamb seals slit, 2 cm proud of -9.773
fbox((-9.753, -4.14, S_HEAD), (-9.565, -1.40, S_HEAD + 0.10), solid=True)           # transom bar
fbox((-9.753, -4.14, WEST_DOOR_BAY[3] - 0.09), (-9.565, -1.40, WEST_DOOR_BAY[3] + 0.05), solid=True)
# Sidelight low kick panel with dark rosewood border trim + glazing (y = -4.00..-2.54)
fbox((-9.74, -4.00, F), (-9.61, -2.54, F + 0.56), tex=DARKWOOD_T, solid=True)
fbox((-9.75, -3.90, F + 0.10), (-9.60, -2.64, F + 0.48), tex=LACQUER_T)
fbox((-9.76, -4.00, F + 0.56), (-9.60, -2.54, F + 0.62), solid=True)
fbox((-9.73, -3.30, F + 0.62), (-9.65, -3.25, S_HEAD), tex=DARKWOOD_T)
glass_pane(0, -9.69, -4.00, -2.54, F + 0.62, S_HEAD, (1, 0, 0))
for ly in (-3.28, -2.00):
    fbox((-9.72, ly - 0.02, S_HEAD + 0.10), (-9.66, ly + 0.02, WEST_DOOR_BAY[3] - 0.09), tex=LACQUER_T)
glass_pane(0, -9.69, -4.00, -1.55, S_HEAD + 0.10, WEST_DOOR_BAY[3] - 0.09, (1, 0, 0))

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging dark-wood & brass-handled doors ('portal' style fits our apothecary perfectly!)
south_door = p.door('portal', (S_DOOR_HINGE[0], S_DOOR_HINGE[1], F), 0)
west_door = p.door('portal', (W_DOOR_HINGE[0], W_DOOR_HINGE[1], F), 90)


# Exterior red-lacquered fascia signboards mounted cleanly on the concrete fascia band (z = 0.805..2.188)
def ext_sign(tex_name, width, height, depth, face_dir, at):
    # face_dir: (0, -1) for south fascia, (-1, 0) for west fascia
    if face_dir == (0, -1):
        v = np.array([
            [-width / 2, -depth, 0], [width / 2, -depth, 0], [width / 2, -depth, height], [-width / 2, -depth, height],
            [-width / 2, 0.01, 0], [width / 2, 0.01, 0], [width / 2, 0.01, height], [-width / 2, 0.01, height],
        ], float)
        n = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
    else:
        v = np.array([
            [-depth, width / 2, 0], [-depth, -width / 2, 0], [-depth, -width / 2, height], [-depth, width / 2, height],
            [0.01, width / 2, 0], [0.01, -width / 2, 0], [0.01, -width / 2, height], [0.01, width / 2, height],
        ], float)
        n = np.array([[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4, float)
    t = np.array([[0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5], [0, 4, 5], [0, 5, 1],
                  [2, 6, 7], [2, 7, 3], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]])
    mat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
    day = np.full((8, 4), 255, np.uint8)
    mats = [
        dff.material(tex_name, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
        dff.material(LACQUER_T, (146, 30, 26, 255), (1.0, 0.0, 1.0)),
    ]
    p.wall_sign([dff.Part(v, t, mat, mats, uv, n, day, day)], at)


ext_sign('hr_ext_south', 5.20, 1.12, 0.05, (0, -1), (-4.95, -10.86, 0.94))
ext_sign('hr_ext_west', 5.20, 1.12, 0.05, (-1, 0), (-10.20, -6.15, 0.94))

# ---------------------------------------------------------------------------------------------------- cut smallshop_10_sfs05
# Cut visual room volume + both door and window bays; collision cuts reach past outer wall collision box (-9.959, -10.575).
ROOM = ((X0 - 0.02, Y0 - 0.02, -2.17), (X1 + 0.02, Y1 + 0.02, 0.79))
vis_holes = [
    ((SOUTH_DOOR_BAY[0], -10.65, -2.175), (SOUTH_DOOR_BAY[1], Y0 + 0.02, 0.795)),
    ((SOUTH_WIN_BAY[0], -10.65, SOUTH_WIN_BAY[2]), (SOUTH_WIN_BAY[1], Y0 + 0.02, 0.795)),
    ((-10.05, WEST_DOOR_BAY[0], -2.175), (X0 + 0.02, WEST_DOOR_BAY[1], 0.795)),
    ((-10.05, WEST_WIN_BAY[0], WEST_WIN_BAY[2]), (X0 + 0.02, WEST_WIN_BAY[1], 0.795)),
]
col_holes = [
    ((SOUTH_DOOR_BAY[0], -10.72, -2.20), (SOUTH_DOOR_BAY[1], Y0 + 0.02, 0.80)),
    ((SOUTH_WIN_BAY[0], -10.72, SOUTH_WIN_BAY[2]), (SOUTH_WIN_BAY[1], Y0 + 0.02, 0.80)),
    ((-10.12, WEST_DOOR_BAY[0], -2.20), (X0 + 0.02, WEST_DOOR_BAY[1], 0.80)),
    ((-10.12, WEST_WIN_BAY[0], WEST_WIN_BAY[2]), (X0 + 0.02, WEST_WIN_BAY[1], 0.80)),
]
parts = []
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean jamb reveals in matching grey stone/plaster texture so zero raw edges show from the street
REVEAL_TEX = 'ws_apartmentmankyb2'
parts.append(cut.frame((SOUTH_DOOR_BAY[0], -10.430, -2.180), (SOUTH_DOOR_BAY[1], Y0, SOUTH_DOOR_BAY[3]), 1, REVEAL_TEX, uv=0.25))
parts.append(cut.frame((SOUTH_WIN_BAY[0], -10.289, SOUTH_WIN_BAY[2]), (SOUTH_WIN_BAY[1], Y0, SOUTH_WIN_BAY[3]), 1, REVEAL_TEX, uv=0.25))
parts.append(cut.frame((-9.773, WEST_DOOR_BAY[0], -2.180), (X0, WEST_DOOR_BAY[1], WEST_DOOR_BAY[3]), 0, REVEAL_TEX, uv=0.25))
parts.append(cut.frame((-9.633, WEST_WIN_BAY[0], WEST_WIN_BAY[2]), (X0, WEST_WIN_BAY[1], WEST_WIN_BAY[3]), 0, REVEAL_TEX, uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building

# ---------------------------------------------------------------------------------------------------- craft helpers
def prop(number, x, y, facing, z=F, collide=True):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def glass_jar(mesh, cx, cy, z, radius=0.068, height=0.21, fill=(178, 128, 62), lid=(146, 108, 62)):
    """A lidded glass apothecary specimen jar filled with herbs, roots, berries or tea leaves (low-poly)."""
    # Filled botanical body
    mesh.rod((cx, cy, z), (cx, cy, z + height * 0.72), radius * 0.92, PLASTER_T, fill, sides=5)
    # Pale glass upper collar/neck
    mesh.rod((cx, cy, z + height * 0.72), (cx, cy, z + height * 0.94), radius * 0.96, STEEL, (204, 222, 214), sides=5, end_radius=radius * 0.70)
    # Cork/brass lid
    mesh.rod((cx, cy, z + height * 0.94), (cx, cy, z + height + 0.024), radius * 0.66, DARKWOOD_T, lid, sides=5)
    # Tiny cream paper jar label on front
    mesh.box((cx - radius * 0.56, cy - radius * 0.98, z + height * 0.30),
             (cx + radius * 0.56, cy - radius * 0.86, z + height * 0.56), PLASTER_T, (242, 232, 204))


def crock(mesh, cx, cy, z, r=0.11, h=0.24, glaze=(68, 98, 124)):
    """A glazed ceramic apothecary storage jar with narrow neck and dark lid (low-poly)."""
    mesh.rod((cx, cy, z), (cx, cy, z + h * 0.65), r * 0.82, PLASTER_T, glaze, sides=5, end_radius=r)
    mesh.rod((cx, cy, z + h * 0.65), (cx, cy, z + h * 0.88), r, PLASTER_T, glaze, sides=5, end_radius=r * 0.55)
    mesh.rod((cx, cy, z + h * 0.88), (cx, cy, z + h), r * 0.58, DARKWOOD_T, (186, 152, 92), sides=5)


def root_basket(mesh, cx, cy, z, r=0.24, h=0.28, root_col=(168, 122, 68), accent=(108, 68, 36), seed=0, tag=None):
    """A tapered woven rattan basket overflowing with gnarled curved dried roots & botanical pieces."""
    rng_b = np.random.RandomState(seed)
    # Basket outer shell + rim collar
    mesh.rod((cx, cy, z), (cx, cy, z + h), r * 0.78, BASKET_T, (238, 226, 208), sides=8, end_radius=r)
    mesh.rod((cx, cy, z + h - 0.025), (cx, cy, z + h + 0.015), r * 1.05, BASKET_T, (206, 178, 142), sides=8)
    # Low mound of dried bark/herb bedding inside
    mesh.rod((cx, cy, z + h - 0.02), (cx, cy, z + h + 0.045), r * 0.92, PLASTER_T, accent, sides=8, end_radius=r * 0.60)
    # Gnarled two-segment crooked roots draped naturally across the basket mound!
    for k in range(5):
        ang = k * 1.25 + rng_b.uniform(-0.25, 0.25)
        rad0 = rng_b.uniform(0.02, r * 0.55)
        x0, y0 = cx + math.cos(ang) * rad0, cy + math.sin(ang) * rad0
        z0 = z + h + rng_b.uniform(0.0, 0.03)
        ang1 = ang + rng_b.uniform(1.4, 2.2)
        L1 = rng_b.uniform(r * 0.55, r * 0.90)
        xm, ym, zm = x0 + math.cos(ang1) * L1, y0 + math.sin(ang1) * L1, z0 + rng_b.uniform(0.04, 0.09)
        ang2 = ang1 + rng_b.uniform(-0.9, 0.9)
        L2 = rng_b.uniform(r * 0.35, r * 0.60)
        x2, y2, z2 = xm + math.cos(ang2) * L2, ym + math.sin(ang2) * L2, zm + rng_b.uniform(-0.04, 0.05)
        thick = rng_b.uniform(0.020, 0.034)
        col = root_col if k % 3 else accent
        mesh.rod((x0, y0, z0), (xm, ym, zm), thick, PLASTER_T, col, sides=4, end_radius=thick * 0.78)
        mesh.rod((xm, ym, zm), (x2, y2, z2), thick * 0.78, PLASTER_T, col, sides=4, end_radius=thick * 0.42)
    # Optional wooden name stake rising neatly at the front edge of the basket
    if tag:
        mesh.box((cx - 0.008, cy - r * 0.85, z + h), (cx + 0.008, cy - r * 0.83, z + h + 0.16), DARKWOOD_T, (218, 198, 166))
        mesh.box((cx - 0.10, cy - r * 0.88, z + h + 0.13), (cx + 0.10, cy - r * 0.84, z + h + 0.23),
                 DARKWOOD_T, (218, 198, 166), faces={'y': dict(texture=ROOT_TAG_TEX[tag], colour=(255, 255, 255), fit=True)})


def brass_scale(mesh, cx, cy, z, s=1.0):
    """A classic brass apothecary balance scale with dual hanging pans & tiny gram weight block."""
    mesh.box((cx - 0.18 * s, cy - 0.10 * s, z), (cx + 0.18 * s, cy + 0.10 * s, z + 0.045 * s), DARKWOOD_T, (212, 188, 166))
    mesh.box((cx - 0.16 * s, cy - 0.085 * s, z + 0.045 * s), (cx + 0.16 * s, cy + 0.085 * s, z + 0.068 * s), DARKWOOD_T, (238, 214, 188))
    mesh.rod((cx, cy - 0.10 * s, z + 0.023 * s), (cx, cy - 0.118 * s, z + 0.023 * s), 0.012 * s, STEEL, BRASS, sides=4)
    mesh.rod((cx, cy, z + 0.068 * s), (cx, cy, z + 0.37 * s), 0.016 * s, STEEL, BRASS, sides=6, end_radius=0.010 * s)
    mesh.rod((cx - 0.21 * s, cy, z + 0.335 * s), (cx + 0.21 * s, cy, z + 0.355 * s), 0.009 * s, STEEL, BRASS, sides=4)
    for side, dz in ((-1, 0.335), (1, 0.355)):
        bx = cx + side * 0.20 * s
        top_z = z + dz * s
        pan_z = z + (dz - 0.185) * s
        for ang in (0, 2.09, 4.19):
            px, py = bx + math.cos(ang) * 0.068 * s, cy + math.sin(ang) * 0.068 * s
            mesh.rod((bx, cy, top_z), (px, py, pan_z + 0.012 * s), 0.003 * s, STEEL, BRASS_DARK, sides=4)
        mesh.rod((bx, cy, pan_z), (bx, cy, pan_z + 0.018 * s), 0.072 * s, STEEL, BRASS, sides=8, end_radius=0.082 * s)
    mesh.box((cx + 0.22 * s, cy - 0.06 * s, z), (cx + 0.36 * s, cy + 0.05 * s, z + 0.028 * s), DARKWOOD_T, (216, 192, 166))
    for i, (wr, wh) in enumerate(((0.018, 0.036), (0.014, 0.028), (0.011, 0.022))):
        wx = cx + (0.25 + i * 0.04) * s
        mesh.rod((wx, cy - 0.005 * s, z + 0.028 * s), (wx, cy - 0.005 * s, z + (0.028 + wh) * s), wr * s, STEEL, BRASS, sides=6)


def paper_lantern(mesh, cx, cy, z_top, drop=0.42, r=0.22, h=0.42, red=False):
    """A glowing ribbed rice-paper lantern hung on a dark cord with lacquered caps and a gold tassel."""
    tex = RLANTERN_T if red else LANTERN_T
    zc = z_top - drop - h / 2.0
    mesh.rod((cx, cy, z_top - 0.02), (cx, cy, z_top), 0.055, STEEL, BRASS_DARK, sides=6)
    mesh.rod((cx, cy, zc + h / 2.0 + 0.02), (cx, cy, z_top - 0.02), 0.009, STEEL, EBONY, sides=4)
    mesh.rod((cx, cy, zc - h / 2.0), (cx, cy, zc - h * 0.16), r * 0.68, tex, (255, 255, 255), sides=8, end_radius=r)
    mesh.rod((cx, cy, zc - h * 0.16), (cx, cy, zc + h * 0.16), r, tex, (255, 255, 255), sides=8, end_radius=r)
    mesh.rod((cx, cy, zc + h * 0.16), (cx, cy, zc + h / 2.0), r, tex, (255, 255, 255), sides=8, end_radius=r * 0.68)
    mesh.rod((cx, cy, zc + h / 2.0), (cx, cy, zc + h / 2.0 + 0.026), r * 0.72, LACQUER_T, (255, 255, 255), sides=8)
    mesh.rod((cx, cy, zc - h / 2.0 - 0.026), (cx, cy, zc - h / 2.0), r * 0.72, LACQUER_T, (255, 255, 255), sides=8)
    mesh.rod((cx, cy, zc - h / 2.0 - 0.15), (cx, cy, zc - h / 2.0 - 0.026), 0.020, STEEL, (206, 162, 58), sides=4, end_radius=0.010)


# ---------------------------------------------------------------------------------------------------- red lacquered posts & lanterns
posts = sets.Set(p, 'red lacquered posts', (0, 0, 0), 270, 10)
pm = posts.mesh
PILLARS = [(-7.40, -8.35), (-2.85, -8.35), (-7.40, -4.85), (-2.85, -4.85)]
for px, py in PILLARS:
    # Dark carved stone drum plinth base
    pm.box((px - 0.21, py - 0.21, F), (px + 0.21, py + 0.21, F + 0.08), PLASTER_T, (72, 70, 68))
    pm.rod((px, py, F + 0.08), (px, py, F + 0.18), 0.185, PLASTER_T, (86, 84, 80), sides=8, end_radius=0.155)
    # Brass collar ring at base and top
    pm.rod((px, py, F + 0.18), (px, py, F + 0.24), 0.155, STEEL, BRASS, sides=8)
    pm.rod((px, py, H - 0.34), (px, py, H - 0.28), 0.155, STEEL, BRASS, sides=8)
    # Tall round red-lacquered timber shaft
    pm.rod((px, py, F + 0.24), (px, py, H - 0.34), 0.142, LACQUER_T, (255, 255, 255), sides=8, end_radius=0.136)
    # Dark rosewood corbel bracket cap meeting ceiling beams
    pm.box((px - 0.20, py - 0.20, H - 0.28), (px + 0.20, py + 0.20, H - 0.16), DARKWOOD_T, (220, 200, 180))
    pm.solid((px - 0.20, py - 0.20, F), (px + 0.20, py + 0.20, H))
    posts.occupies((px - 0.20, py - 0.20, 0), (px + 0.20, py + 0.20, H - F))

# Paper lanterns hung across the colonnade + two vermilion lanterns glowing inside the big street windows
paper_lantern(pm, -5.12, -6.65, H, drop=0.16, r=0.28, h=0.48, red=False)
paper_lantern(pm, -6.30, -3.55, H, drop=0.20, r=0.21, h=0.40, red=False)
paper_lantern(pm, -3.80, -3.55, H, drop=0.20, r=0.21, h=0.40, red=False)
paper_lantern(pm, -5.12, -8.95, H, drop=0.22, r=0.22, h=0.42, red=False)
paper_lantern(pm, -8.90, -7.15, H, drop=0.24, r=0.20, h=0.38, red=True)
paper_lantern(pm, -3.65, -9.75, H, drop=0.24, r=0.20, h=0.38, red=True)
pm.make()

# ---------------------------------------------------------------------------------------------------- WHOLE WALL of apothecary drawers
# Spans north wall y = -1.46, from x = -7.60 to -1.10 (6.50 m wide!), completely clear of west door!
drw_set = sets.Set(p, 'apothecary drawer wall', (-4.35, Y1, F), 270, 20)
dm = drw_set.mesh
# Outer dark walnut cabinet shell (local x = -3.25..3.25, y = -0.48..0, z = 0..2.52)
dm.box((-3.25, -0.48, 0.0), (3.25, -0.01, 2.52), DARKWOOD_T, (215, 195, 175))
# Recessed plinth toe-kick & projecting crown cornice
dm.box((-3.27, -0.50, 0.0), (3.27, -0.01, 0.14), DARKWOOD_T, (165, 145, 130))
dm.box((-3.30, -0.55, 2.46), (3.30, -0.01, 2.56), DARKWOOD_T, (228, 206, 184))
# Lower wider herb-bin cupboards (z = 0.14..0.64) + middle counter ledge
dm.box((-3.27, -0.53, 0.64), (3.27, -0.01, 0.69), DARKWOOD_T, (238, 216, 192))
# 4 crisp bays of small dark wooden drawers with paper labels (8x8 grid per 1.56 m bay!)
for i in range(4):
    bx0 = -3.18 + i * 1.60
    bx1 = bx0 + 1.52
    # Vertical red-accented stile between bays
    dm.box((bx0 - 0.07, -0.51, 0.14), (bx0, -0.46, 2.46), LACQUER_T, (255, 255, 255))
    # Main drawer bank (z = 0.69..2.46) with our crisp custom hr_drawers texture!
    dm.box((bx0, -0.495, 0.69), (bx1, -0.47, 2.46), DARKWOOD_T, (220, 200, 180),
           faces={'y': dict(texture=DRAWERS_T, colour=(255, 255, 255), fit=True)})
    # Lower storage drawer doors (two larger drawers per bay)
    for dx0, dx1 in ((bx0 + 0.03, bx0 + 0.73), (bx0 + 0.79, bx1 - 0.03)):
        dm.box((dx0, -0.50, 0.17), (dx1, -0.47, 0.61), DARKWOOD_T, (205, 184, 162))
        dm.box(((dx0 + dx1) / 2 - 0.06, -0.52, 0.37), ((dx0 + dx1) / 2 + 0.06, -0.495, 0.41), STEEL, BRASS)
dm.box((3.15, -0.51, 0.14), (3.25, -0.46, 2.46), LACQUER_T, (255, 255, 255))
# Row of large display glass jars & ceramic crocks along the crown shelf above the drawers
jar_fills = [(186, 146, 72), (168, 52, 38), (94, 128, 72), (218, 192, 96), (138, 86, 48), (192, 166, 124)]
for j in range(9):
    jx = -2.80 + j * 0.70
    if j % 3 == 0:
        crock(dm, jx, -0.32, 2.56, r=0.11, h=0.28, glaze=((66, 98, 122), (82, 112, 86))[j % 2])
    else:
        glass_jar(dm, jx, -0.32, 2.56, radius=0.082, height=0.28, fill=jar_fills[j % len(jar_fills)])
dm.solid((-3.28, -0.52, 0.0), (3.28, 0.0, 2.56))
drw_set.occupies((-3.28, -0.52, 0.0), (3.28, 0.0, 2.86))
dm.make()

# ---------------------------------------------------------------------------------------------------- main medicine counter + brass scale
# Runs E-W in front of the drawer wall: x = -6.55 to -1.75 (4.80 m wide), y = -3.45 (front -3.83, back -3.07)
CTR_X, CTR_Y = -4.15, -3.45
cs = sets.Set(p, 'medicine counter', (CTR_X, CTR_Y, F), 270, 30)
cm = cs.mesh
# Dark rosewood counter body with recessed red-lacquered front panels & brass trim
cm.box((-2.40, -0.36, 0.0), (2.40, 0.34, 0.89), DARKWOOD_T, (226, 206, 186))
cm.box((-2.42, -0.38, 0.0), (2.42, -0.35, 0.10), PLASTER_T, EBONY)
for u in (-1.92, -0.96, 0.0, 0.96, 1.92):
    cm.box((u - 0.38, -0.38, 0.16), (u + 0.38, -0.355, 0.80), LACQUER_T, (255, 255, 255))
    cm.box((u - 0.30, -0.39, 0.24), (u + 0.30, -0.375, 0.72), DARKWOOD_T, (218, 194, 168))
# Polished dark wood countertop with slight overhang
cm.box((-2.45, -0.41, 0.89), (2.45, 0.39, 0.94), DARKWOOD_T, (242, 220, 196))

# Brass apothecary balance scale right in the center-west where customers watch herbs weighed!
brass_scale(cm, -0.82, -0.02, 0.94, s=1.08)

# Antique brass cash register box on the east end of the counter (facing clerk at +y!)
cm.box((1.35, -0.18, 0.94), (1.79, 0.22, 1.06), DARKWOOD_T, (206, 182, 156))
cm.box((1.38, -0.15, 1.06), (1.76, 0.16, 1.24), STEEL, BRASS)
cm.box((1.42, -0.18, 1.24), (1.72, 0.04, 1.33), STEEL, BRASS_DARK)
cm.box((1.44, 0.14, 1.06), (1.70, 0.21, 1.16), PLASTER_T, (238, 228, 202))  # brass key face toward clerk

# Traditional wooden abacus lying beside the scale
cm.box((-0.18, -0.22, 0.94), (0.18, 0.02, 0.97), DARKWOOD_T, (200, 174, 144))
for r_i in range(5):
    ax = -0.14 + r_i * 0.07
    cm.rod((ax, -0.20, 0.962), (ax, 0.0, 0.962), 0.004, STEEL, BRASS, sides=4)
    for b_i in range(3):
        by = -0.16 + b_i * 0.055 + (0.015 if (r_i + b_i) % 2 else 0.0)
        cm.rod((ax, by - 0.012, 0.962), (ax, by + 0.012, 0.962), 0.012, LACQUER_T, (255, 255, 255), sides=6)

# Stone mortar & pestle + rolled parchment & tied herb packets
cm.vessel((0.55, -0.06, 0.94), 0.11, 0.09, 0.018, 0.05, (148, 144, 138), (186, 152, 92))
cm.rod((0.58, -0.06, 0.99), (0.65, -0.01, 1.12), 0.016, PLASTER_T, (162, 158, 152), sides=6)
for i in range(3):
    cm.box((-1.82 + i * 0.14, -0.22 + (i % 2) * 0.05, 0.94), (-1.70 + i * 0.14, -0.06 + (i % 2) * 0.05, 1.04),
           PLASTER_T, (226, 206, 168))
# Glass specimen jars lined neatly at west end of counter
for i, fc in enumerate(((196, 152, 68), (178, 52, 42), (88, 128, 72))):
    glass_jar(cm, -2.18 + i * 0.18, 0.12, 0.94, radius=0.062, height=0.20, fill=fc)
# Brass service bell
cm.rod((0.98, -0.24, 0.94), (0.98, -0.24, 0.995), 0.048, STEEL, BRASS, sides=10, end_radius=0.022)
cm.rod((0.98, -0.24, 0.995), (0.98, -0.24, 1.012), 0.012, STEEL, BRASS, sides=6)
# Small framed joke card facing customers ("No refunds on love potions. - Mr. Chen")
cm.box((0.92, -0.35, 0.94), (1.28, -0.325, 1.13), DARKWOOD_T, (216, 194, 168),
       faces={'y': dict(texture='hr_joke', colour=(255, 255, 255), fit=True)})

cm.solid((-2.45, -0.41, 0.0), (2.45, 0.39, 0.94))
cs.occupies((-2.45, -0.41, 0.0), (2.45, 0.39, 1.35))
cm.make()

# ---------------------------------------------------------------------------------------------------- central woven basket stand (dried roots!)
stand = sets.Set(p, 'dried root basket stand', (-5.12, -6.60, F), 270, 40)
sm = stand.mesh
# Low dark-wood slatted table (2.20 x 1.24 m, 0.56 m high)
sm.box((-1.10, -0.62, 0.48), (1.10, 0.62, 0.56), DARKWOOD_T, (226, 206, 184))
for lx in (-1.02, 0.94):
    for ly in (-0.54, 0.46):
        sm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.48), LACQUER_T, (255, 255, 255))
sm.box((-1.00, -0.52, 0.16), (1.00, 0.52, 0.20), DARKWOOD_T, (198, 178, 158))
# 6 brimming woven baskets of dried roots on top with crisp wooden name stakes!
baskets = [
    (-0.70, -0.28, (198, 162, 102), (138, 96, 48), 'ginger', 401),
    (0.00, -0.28, (214, 192, 146), (146, 118, 72), 'ginseng', 402),
    (0.70, -0.28, (124, 88, 52), (76, 52, 30), 'licorice', 403),
    (-0.70, 0.28, (152, 128, 92), (96, 76, 48), 'burdock', 404),
    (0.00, 0.28, (220, 204, 166), (156, 134, 88), 'lotus', 405),
    (0.70, 0.28, (148, 66, 42), (92, 38, 24), 'reishi', 406),
]
for bx, by, rcol, acol, tag, sd in baskets:
    root_basket(sm, bx, by, 0.56, r=0.25, h=0.24, root_col=rcol, accent=acol, seed=sd, tag=tag)
sm.solid((-1.10, -0.62, 0.0), (1.10, 0.62, 1.05))
stand.occupies((-1.10, -0.62, 0.0), (1.10, 0.62, 1.06))
sm.make()

# Extra larger woven floor baskets clustered beside the east corner & west window (both doors & counter ends clear!)
fb = sets.Set(p, 'floor root baskets', (0, 0, 0), 270, 41)
fbm = fb.mesh
for fx, fy, fr, fh, rcol, acol, sd in (
    (-8.85, -6.30, 0.30, 0.42, (196, 158, 98), (132, 92, 46), 411),
    (-8.85, -5.50, 0.28, 0.36, (132, 96, 56), (82, 56, 32), 412),
    (-2.10, -9.75, 0.27, 0.36, (212, 190, 142), (144, 118, 74), 413),
    (-1.42, -2.55, 0.28, 0.38, (156, 68, 44), (96, 38, 24), 414),
):
    root_basket(fbm, fx, fy, F, r=fr, h=fh, root_col=rcol, accent=acol, seed=sd)
    fbm.solid((fx - fr, fy - fr, F), (fx + fr, fy + fr, F + fh + 0.14))
    fb.occupies((fx - fr, fy - fr, F), (fx + fr, fy + fr, F + fh + 0.16))
fbm.make()

# ---------------------------------------------------------------------------------------------------- low tea table & carved stools corner
TEA_X, TEA_Y = -5.12, -8.90
tea_mat = sets.Set(p, 'tea mat', (TEA_X, TEA_Y, F), 270, 50)
tea_mat.mesh.box((-1.35, -0.78, 0.0), (1.35, 0.78, 0.012), TEAMAT_T, (255, 255, 255), tile=0.7)
tea_mat.mesh.make()

tea = sets.Set(p, 'low tea table', (TEA_X, TEA_Y, F), 270, 51)
tm = tea.mesh
# Low carved dark rosewood table (1.08 x 0.68 m, 0.54 m high!)
tm.box((-0.54, -0.34, 0.49), (0.54, 0.34, 0.54), DARKWOOD_T, (236, 214, 190))
tm.box((-0.49, -0.29, 0.42), (0.49, 0.29, 0.49), LACQUER_T, (255, 255, 255))
for lx in (-0.48, 0.40):
    for ly in (-0.28, 0.20):
        tm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.44), DARKWOOD_T, (206, 184, 160))
# Dark slate tea tray on top
tm.box((-0.36, -0.22, 0.54), (0.36, 0.22, 0.562), PLASTER_T, (56, 60, 58))
# Clay Yixing-style teapot (rounded pot body, spout, curved handle, knobbed lid)
tm.rod((-0.10, 0.02, 0.562), (-0.10, 0.02, 0.635), 0.072, PLASTER_T, (132, 62, 42), sides=10, end_radius=0.064)
tm.rod((-0.10, 0.02, 0.635), (-0.10, 0.02, 0.668), 0.056, PLASTER_T, (132, 62, 42), sides=10, end_radius=0.028)
tm.rod((-0.10, 0.02, 0.668), (-0.10, 0.02, 0.688), 0.015, PLASTER_T, (132, 62, 42), sides=8)
tm.rod((-0.03, 0.02, 0.61), (0.04, 0.02, 0.645), 0.014, PLASTER_T, (132, 62, 42), sides=6, end_radius=0.008)  # spout
tm.rod((-0.17, 0.02, 0.63), (-0.21, 0.02, 0.595), 0.010, PLASTER_T, (132, 62, 42), sides=5)  # handle
# Four tiny jade-glazed teacups
for cx, cy in ((0.16, 0.09), (0.24, -0.04), (0.08, -0.10), (-0.24, -0.10)):
    tm.vessel((cx, cy, 0.562), 0.058, 0.038, 0.006, 0.042, (92, 134, 108), (188, 152, 72))
# Small wooden tea canister
tm.rod((0.25, 0.12, 0.562), (0.25, 0.12, 0.66), 0.038, LACQUER_T, (255, 255, 255), sides=10)
tm.solid((-0.54, -0.34, 0.0), (0.54, 0.34, 0.56))
tea.occupies((-0.54, -0.34, 0.0), (0.54, 0.34, 0.70))
tm.make()

# Two carved low wooden tea stools facing east-west toward the table (clear 1.05 m south aisle & clear north aisle!)
for sx, sd in ((-5.96, 52), (-4.28, 53)):
    st = sets.Set(p, 'tea stool %d' % sd, (sx, TEA_Y, F), 270, sd)
    stm = st.mesh
    stm.rod((0, 0, 0.0), (0, 0, 0.05), 0.19, DARKWOOD_T, (206, 182, 158), sides=8)
    stm.rod((0, 0, 0.05), (0, 0, 0.37), 0.165, LACQUER_T, (255, 255, 255), sides=8, end_radius=0.175)
    stm.rod((0, 0, 0.37), (0, 0, 0.42), 0.21, DARKWOOD_T, (238, 214, 188), sides=8)
    stm.solid((-0.21, -0.21, 0.0), (0.21, 0.21, 0.42))
    st.occupies((-0.21, -0.21, 0.0), (0.21, 0.21, 0.45))
    stm.make()

# ---------------------------------------------------------------------------------------------------- east wall apothecary shelves & glass jars
sh = sets.Set(p, 'east jar shelves', (X1, -6.20, F), 180, 60)
shm = sh.mesh
# Open dark rosewood shelving unit (4.00 m wide along Y, 0.44 m deep, 2.28 m high)
shm.box((-2.00, -0.44, 0.0), (2.00, -0.02, 0.12), DARKWOOD_T, (186, 166, 146))
for ux in (-1.98, -0.66, 0.66, 1.98):
    shm.box((ux - 0.03, -0.44, 0.0), (ux + 0.03, -0.02, 2.28), DARKWOOD_T, (218, 198, 178))
shm.box((-2.02, -0.46, 2.28), (2.02, -0.02, 2.34), DARKWOOD_T, (230, 208, 186))
levels = (0.12, 0.62, 1.06, 1.50, 1.92)
fills = [(196, 154, 68), (168, 52, 38), (94, 132, 74), (218, 196, 112), (146, 94, 52), (192, 172, 132)]
for li, sz in enumerate(levels):
    shm.box((-1.98, -0.44, sz), (1.98, -0.02, sz + 0.035), DARKWOOD_T, (226, 204, 182))
    top = sz + 0.035
    if li == 0:
        # Heavy glazed ceramic crocks & rattan baskets on bottom shelf
        for bi, bx in enumerate((-1.58, -1.06, -0.26, 0.26, 1.06, 1.58)):
            if bi % 2 == 0:
                crock(shm, bx, -0.23, top, r=0.14, h=0.34, glaze=((64, 96, 118), (72, 108, 84))[bi // 2 % 2])
            else:
                root_basket(shm, bx, -0.23, top, r=0.17, h=0.22, root_col=fills[bi], seed=600 + bi)
    else:
        # Rows of crisp glass specimen jars & tea tins!
        for bay in (-1.32, 0.0, 1.32):
            for ji, dx in enumerate((-0.42, -0.14, 0.14, 0.42)):
                fc = fills[(li * 3 + ji + int(bay + 2)) % len(fills)]
                if li == 2 and ji in (1, 2):
                    crock(shm, bay + dx, -0.23, top, r=0.078, h=0.22, glaze=(146, 36, 30) if ji == 1 else (72, 108, 86))
                else:
                    glass_jar(shm, bay + dx, -0.23, top, radius=0.068, height=0.21 + ((ji + li) % 2) * 0.04, fill=fc)
shm.solid((-2.02, -0.46, 0.0), (2.02, 0.0, 2.34))
sh.occupies((-2.02, -0.46, 0.0), (2.02, 0.0, 2.45))
shm.make()

# Smaller brass balance scale + teapot & stacked herb tins on low east display bench (clear of south window)
eb = sets.Set(p, 'east side bench', (X1, -9.05, F), 180, 62)
ebm = eb.mesh
ebm.box((-0.62, -0.42, 0.62), (0.62, -0.02, 0.67), DARKWOOD_T, (232, 210, 186))
for lx in (-0.56, 0.48):
    for ly in (-0.36, -0.10):
        ebm.box((lx, ly, 0.0), (lx + 0.08, ly + 0.08, 0.62), DARKWOOD_T, (206, 184, 160))
brass_scale(ebm, -0.18, -0.22, 0.67, s=0.88)
glass_jar(ebm, 0.28, -0.22, 0.67, radius=0.075, height=0.24, fill=(178, 52, 42))
glass_jar(ebm, 0.46, -0.22, 0.67, radius=0.065, height=0.20, fill=(214, 188, 92))
ebm.solid((-0.62, -0.42, 0.0), (0.62, 0.0, 0.72))
eb.occupies((-0.62, -0.42, 0.0), (0.62, 0.0, 0.96))
ebm.make()

# Subtle potted tabletop plants on the low window sills (clear of both doors and swings!)
for px, py in ((-6.00, -10.02), (-1.75, -10.02), (-9.38, -7.80)):
    prop(2253, px, py, 0, z=SOUTH_WIN_BAY[2] + 0.02, collide=False)

# ---------------------------------------------------------------------------------------------------- wall art, signs, calendar, mats
def hang(x, y, z, facing, texture, width, height, name):
    s = sets.Set(p, 'sign ' + name, (x, y, F), facing, 70)
    q = [(-width / 2, -0.025, z - F - height / 2), (width / 2, -0.025, z - F - height / 2),
         (width / 2, -0.025, z - F + height / 2), (-width / 2, -0.025, z - F + height / 2)]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# Crisp botanical root chart & calendar on the east wall (clear of shelves at y = -8.20..-4.20)
hang(X1 - 0.01, -9.05, F + 1.62, 180, CHART_T, 1.04, 0.78, 'herb_chart')
hang(X1 - 0.01, -3.55, F + 1.65, 180, CAL_T, 0.56, 0.56, 'calendar')
hang(X1 - 0.01, -6.20, F + 2.58, 180, 'hr_banner', 1.76, 0.44, 'east_banner')
# Shop hours plaque & SF district map mounted cleanly on the solid north-west interior wall
hang(-7.96, Y1 - 0.01, F + 1.66, 270, 'hr_hours', 0.46, 0.46, 'hours')
sets.picture(p, (-8.88, Y1, F), 270, image=pictures.state_map((-2950, -900), (-1350, 1300), (512, 384)),
             width=0.92, height=0.68, z=1.66, mount=0.035, frame=ROSEWOOD)

# Clean dark woven entrance mats inside both real doors
mats = sets.Set(p, 'doormats', (0, 0, 0), 270, 72)
mats.mesh.box((-9.42, -10.16, F), (-8.50, -9.50, F + 0.012), DARKWOOD_T, (84, 72, 58))
mats.mesh.box((-9.52, -2.42, F), (-8.86, -1.56, F + 0.012), DARKWOOD_T, (84, 72, 58))
mats.mesh.make()

# ---------------------------------------------------------------------------------------------------- people (3 San Fierro locals + shop customers)
CLERK = (-4.15, -2.50)
PAY = (-4.15, -4.25)
NODES = [
    (-9.00, -11.90),    # 1: south sidewalk outside south door
    (-9.00, -9.05),     # 2: inside south door
    (-8.20, -6.65),     # 3: clear west aisle (outside pillars)
    (-8.20, -4.25),     # 4: north-west aisle (clear of NW pillar)
    (-4.15, -4.25),     # 5: checkout spot in front of brass scale
    (-2.05, -4.25),     # 6: east end of counter (clear of NE pillar)
    (-8.35, -2.00),     # 7: straight inside west door (completely clear!)
]
LINKS = '1-2,2-3,3-4,4-5,5-6,4-7'
# Exits tucked out of sight behind the building's east corner wall along the south sidewalk
EXITS = [(2.20, -10.80), (5.50, -10.80)]
SPOTS = [(5, 90), (6, 0), (4, 90), (3, 0)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.HerbShopSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.HerbShopSF]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=57, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=5, %.0f
''' % (box, ANGLE % 360, node(-5.12, -5.90), *local(*CLERK, F + 1.0), turn(270), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(90))

# Two calm San Fierro locals inside: older woman seated at the low tea table, older gentleman admiring the herb jars
CROWD = [
    (53, (-5.96 + 0.42, TEA_Y), 0, 'PED, SEAT_idle'),
    (228, (-2.15, -6.20), 0, 'COP_AMBIENT, Coplook_loop'),
]
p.ini += '\n[Crowd.HerbShopSF]\nRadius=45\nCenter=%s\n' % node(-5.12, -5.90) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(-9.00, -12.60, F + 0.5)
# Door openings sized 0.89 x 2.05 m inside the 0.95 x 2.10 m 'portal' leaves (3-5 cm overlap on left, right, top)
p.opening((-9.45, -10.430, F), (-8.56, Y0, S_HEAD), axis=1)
p.opening((-8.46, -10.430, F + 0.62), (-6.96, Y0, S_HEAD), axis=1)
p.opening((-9.45, -10.430, S_HEAD + 0.10), (-6.96, Y0, SOUTH_DOOR_BAY[3]), axis=1)
p.opening((SOUTH_WIN_BAY[0], -10.289, SOUTH_WIN_BAY[2]), (SOUTH_WIN_BAY[1], Y0, SOUTH_WIN_BAY[3]), axis=1)
p.opening((-9.773, -2.44, F), (X0, -1.55, S_HEAD), axis=0)
p.opening((-9.773, -4.00, F + 0.62), (X0, -2.54, S_HEAD), axis=0)
p.opening((-9.773, -4.00, S_HEAD + 0.10), (X0, -1.55, WEST_DOOR_BAY[3]), axis=0)
p.opening((-9.633, WEST_WIN_BAY[0], WEST_WIN_BAY[2]), (X0, WEST_WIN_BAY[1], WEST_WIN_BAY[3]), axis=0)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'south door inside': (-9.00, -9.20),
    'west door inside': (-8.50, -2.00),
    'counter checkout': PAY,
    'behind counter': CLERK,
    'drawer wall west': (-6.80, -2.50),
    'drawer wall east': (-2.20, -2.50),
    'root basket stand': (-5.12, -5.50),
    'east jar shelves': (-2.15, -6.20),
    'tea table': (-5.12, -7.90),
    'east side bench': (-2.15, -9.05),
}.items()}

EYES = [local(*q) for q in (
    (-9.00, -9.20, F + 1.65), (-8.50, -2.00, F + 1.65), (-5.12, -4.55, F + 1.65),
    (-2.20, -5.20, F + 1.65), (-7.90, -5.80, F + 1.65), (-5.12, -7.85, F + 1.65),
    (-3.30, -9.35, F + 1.65), (-7.85, -9.35, F + 1.65), (-4.15, -2.50, F + 1.65),
    (-2.10, -2.50, F + 1.65), (-6.80, -2.50, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-15.0, -17.0, F + 2.2), (-5.6, -7.2, F + 1.85), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-5.20, -5.85, F + 13.8), (-5.20, -5.82, F), (1280, 800), 50, cut=B.position[2] + H - 0.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-6.95, -7.85, F + 1.62), (-3.65, -2.55, F + 1.18), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.15, -5.05, F + 1.58), (-6.95, -9.25, F + 0.92), (1280, 800), 82)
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
