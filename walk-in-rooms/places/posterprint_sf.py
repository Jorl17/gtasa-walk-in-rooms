"""Ink & Press — Concert Posters: a 1992 screen-printing workshop in the west ground-floor unit of mission_03_sfs.

A high white-painted brick workshop (4.2 m ceiling) with exposed concrete rafters and steel I-beams, green enamel
industrial dish lamps, two big clear factory windows replacing the boarded poster bays of ws_ed_shop9, overhead drying
lines strung with wet concert posters of six invented bands, two heavy-duty silkscreen printing tables with hinged
wooden frames, squeegees and open ink tins, ink splashes across the concrete floor and walls, industrial shelving
loaded with paint tins, a loud 1992 boombox radio playing Radio X, a double washout sink with leaned screens,
a wooden order counter with cash box and shipping tubes, a multi-tier poster drying rack, and a drafting/break table.

Single instance of mission_03_sfs on the map (sfse_stream5.ipl), shared=True because the model holds three shop units
with apartments above. Only the west unit (ws_ed_shop9) is cut.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cut
import dff
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PosterPrintSF', 'mission_03_sfs', (-2120, -54), 102160, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of mission_03_sfs (axis-aligned, rows = I):
# Origin at world (-2124.695, -60.352, 40.297).
# Sidewalk / roadssfse46 / mission_17_sfs are flat at local_z = -5.9766 (world 34.3203).
# West unit (ws_ed_shop9): outer x = -12.430 to -2.914, south front y = -0.188 to 0.375, upper slab at -1.609.
# Neighbor smallshop_10_sfs05 ends at x = -12.391 on the ground floor, so X0 = -12.18 is well clear.
GROUND_Z = -5.9766
F = -5.92                          # 5.7 cm above flat pavement (well over 4 cm rule, easy step!)
C = -1.72                          # 4.20 m tall loft ceiling, below upper slab at -1.609
X0, X1 = -12.18, -3.14             # 9.04 m interior width
Y0, Y1 = 0.56, 9.40                # 8.84 m interior depth (closes neatly 4 m short of back wall at 13.37)

# Exact storefront bay measurements from ws_ed_shop9:
DOOR_BAY = (-12.055, -9.398, -5.977, -2.992)   # x0, x1, z0, z1 at y=0.234
DOOR_X0, DOOR_X1 = -11.365, -10.485            # 0.88 m clear opening so 0.95 m shop_narrow overlaps 3.5 cm each side
DOOR_C = (DOOR_X0 + DOOR_X1) / 2
DOOR_TOP = F + 2.04                            # 2.04 m clear opening so 2.10 m door overlaps 6 cm at top

WIN_BAY_Y = 0.375
WIN_SILL = F + 0.24                            # -5.68 (just above painted sill ledge at -5.75)
WIN_HEAD = -3.12                               # 2.56 m tall factory windows!
WIN_L = (-9.23, -6.48)                         # 2.75 m wide
WIN_R = (-6.18, -3.43)                         # 2.75 m wide

# ---------------------------------------------------------------------------------------------------- palettes & fonts
CHARCOAL = (34, 36, 40)
STEEL_DARK = (54, 58, 62)
STEEL_MID = (118, 124, 128)
STEEL_LIGHT = (182, 186, 188)
WOOD_WARM = (164, 122, 82)
WOOD_DARK = (96, 68, 44)
BRICK_WHITE = (232, 228, 220)
INK_RED = (196, 48, 42)
INK_BLUE = (42, 92, 178)
INK_TEAL = (34, 146, 134)
INK_YEL = (224, 174, 42)
INK_PURP = (116, 62, 148)
INK_ORG = (214, 102, 40)
CREAM = (242, 236, 220)
ENAMEL_GREEN = (44, 92, 68)
STEEL = sets.STEEL
PAINT_TEX_COL = (255, 255, 255)


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def noisy(w, h, colour, amount, seed, blur=0.6):
    rng = np.random.default_rng(seed)
    a = np.array(colour, float) + rng.normal(0, amount, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


# ---------------------------------------------------------------------------------------------------- textures
# 1. White-painted brick (slightly worn, faint mortar, subtle warm/cool brick variation)
def make_white_brick():
    rng = np.random.default_rng(101)
    img = Image.new('RGB', (256, 256), (194, 190, 182))  # mortar
    d = ImageDraw.Draw(img)
    rows, cols = 16, 8
    bh, bw = 256 // rows, 256 // cols
    for r in range(rows):
        off = (bw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * bw + off, r * bh
            v = int(rng.integers(-11, 10))
            warm = int(rng.integers(-4, 5))
            col = (
                max(0, min(255, 232 + v + warm)),
                max(0, min(255, 229 + v)),
                max(0, min(255, 222 + v - warm // 2)),
            )
            d.rectangle((x0 + 1, y0 + 1, x0 + bw - 2, y0 + bh - 2), fill=col)
    arr = np.asarray(img, float) + rng.normal(0, 4.5, (256, 256, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


WHITE_BRICK_T = p.texture('pp_wbrick', make_white_brick(), plain=True)


# 2. Poured aged concrete floor with baked-in screen-print ink splatters (opaque! no alpha quads, NOT checked!)
def make_concrete_floor():
    rng = random.Random(202)
    img = noisy(512, 512, (124, 122, 116), 8, 202, 0.9)
    d = ImageDraw.Draw(img, 'RGBA')
    # Subtle expansion joints (2x2 concrete slabs per tile)
    for g in (0, 256):
        d.line((0, g, 511, g), fill=(90, 88, 84, 220), width=2)
        d.line((g, 0, g, 511), fill=(90, 88, 84, 220), width=2)
    # Faint scuffs and dust patches
    for _ in range(44):
        x, y, r = rng.randrange(16, 496), rng.randrange(16, 496), rng.randrange(6, 22)
        tone = rng.choice(((96, 94, 88, 38), (146, 144, 138, 30), (74, 72, 70, 28)))
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=tone)
    # Authentic multicolor ink splatters & drips baked straight onto the concrete!
    for col in (INK_RED, INK_BLUE, INK_TEAL, INK_YEL, INK_ORG, CHARCOAL):
        cx, cy = rng.randint(48, 464), rng.randint(48, 464)
        for _ in range(rng.randint(3, 6)):
            ox = cx + rng.randint(-28, 28)
            oy = cy + rng.randint(-24, 24)
            rx, ry = rng.randint(6, 22), rng.randint(5, 18)
            d.ellipse((ox - rx, oy - ry, ox + rx, oy + ry), fill=(*col, 195))
        for _ in range(rng.randint(10, 18)):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(14, 72)
            dx, dy = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist
            r = rng.randint(2, 6)
            if 4 < dx < 508 and 4 < dy < 508:
                d.ellipse((dx - r, dy - r, dx + r, dy + r), fill=(*col, 190))
    return img.convert('RGB')


FLOOR_T = p.texture('pp_floor', make_concrete_floor(), plain=True)


# 3. Exposed concrete loft ceiling
CEIL_T = p.texture('pp_ceil', noisy(128, 128, (152, 150, 144), 8, 303, 0.9), plain=True)

# 4. Neutral matte paint for solid boxes/frames & matte steel for ceiling structure
PAINT_T = p.texture('pp_paint', noisy(64, 64, (236, 234, 228), 3, 404, 0.4), plain=True)
STEEL_T = p.texture('pp_steel', noisy(64, 64, (176, 180, 184), 6, 707, 0.5), plain=True)

# 5. Scuffed workshop wood / butcher block
def make_wood():
    rng = np.random.default_rng(505)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (168, 128, 86)
    for y in range(0, 128, 16):
        arr[y:y + 16, :] += rng.uniform(-10, 10)
        arr[y:y + 1, :] -= 36
    # Subtle lengthwise grain streaks
    for _ in range(40):
        gy = int(rng.integers(0, 128))
        arr[gy:gy + 1, :] += rng.uniform(-14, 6)
    arr += rng.normal(0, 3.5, (128, 128, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


WOOD_T = p.texture('pp_wood', make_wood(), plain=True)


# 6. Opaque ink-splashed textures (baked on wood for tabletops, baked on white brick for sink wall — zero alpha!)
def _add_splatters(base_img, seed, colours):
    rng = random.Random(seed)
    img = base_img.convert('RGBA')
    d = ImageDraw.Draw(img)
    w, h = img.size
    for col in colours:
        cx, cy = rng.randint(w // 5, 4 * w // 5), rng.randint(h // 4, 3 * h // 4)
        for _ in range(rng.randint(4, 7)):
            ox = cx + rng.randint(-30, 30)
            oy = cy + rng.randint(-24, 24)
            rx, ry = rng.randint(8, 26), rng.randint(6, 20)
            d.ellipse((ox - rx, oy - ry, ox + rx, oy + ry), fill=(*col, 235))
        for _ in range(rng.randint(12, 20)):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(16, 78)
            dx, dy = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist
            r = rng.randint(2, 7)
            if 4 < dx < w - 4 and 4 < dy < h - 4:
                d.ellipse((dx - r, dy - r, dx + r, dy + r), fill=(*col, 230))
    return img.convert('RGB')


WOOD_BASE = make_wood().resize((256, 256), Image.Resampling.LANCZOS)
SPLASH_1 = p.texture('pp_splat1', _add_splatters(WOOD_BASE, 601, [INK_RED, CHARCOAL, INK_YEL]), plain=True)
SPLASH_2 = p.texture('pp_splat2', _add_splatters(WOOD_BASE, 602, [INK_BLUE, INK_TEAL, CHARCOAL]), plain=True)
SINK_WALL_T = p.texture('pp_sinkw', _add_splatters(make_white_brick(), 603, [INK_TEAL, INK_BLUE, CHARCOAL]), plain=True)

# 7. Ribbed rubber workshop doormat
mat = Image.new('RGB', (64, 64), (58, 56, 54))
dm = ImageDraw.Draw(mat)
for i in range(2, 64, 8):
    dm.rectangle((0, i, 63, i + 3), fill=(36, 34, 32))
MAT_T = p.texture('pp_mat', mat, plain=True)


# 8. Six original 1992 screen-printed concert posters for invented bands (no real bands/brands!)
def make_poster(name, bg, acc1, acc2, ink, band_top, band_bot, venue, date_str, price_str, motif, seed):
    rng = random.Random(seed)
    w, h = 256, 384
    img = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(img)
    # Screen-print paper border
    d.rectangle((8, 8, w - 9, h - 9), outline=ink, width=4)
    # Graphic center artwork (bold 1992 riso/silkscreen shapes!)
    if motif == 'sunburst':
        cx, cy = w // 2, 185
        for i in range(12):
            a0 = i * 30
            d.pieslice((cx - 105, cy - 105, cx + 105, cy + 105), a0, a0 + 15, fill=acc1)
        d.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), fill=acc2, outline=ink, width=4)
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=ink)
    elif motif == 'waves':
        for j in range(6):
            y0 = 110 + j * 24
            pts = [(20 + k * 24, y0 + (12 if (k + j) % 2 else -12)) for k in range(10)]
            d.line(pts, fill=acc1 if j % 2 == 0 else acc2, width=10)
        d.rectangle((36, 146, w - 36, 224), fill=ink)
        d.polygon([(52, 212), (w // 2, 156), (w - 52, 212)], fill=acc2)
    elif motif == 'fang':
        d.polygon([(20, 96), (w - 20, 128), (w - 20, 272), (20, 240)], fill=acc1)
        for k in range(5):
            x0 = 32 + k * 39
            d.polygon([(x0, 124), (x0 + 19, 206), (x0 + 38, 124)], fill=acc2, outline=ink)
        d.rectangle((28, 220, w - 28, 250), fill=ink)
    elif motif == 'blocks':
        for r in range(4):
            for c in range(4):
                x0, y0 = 28 + c * 50, 108 + r * 38
                col = rng.choice((acc1, acc2, ink, bg))
                d.rectangle((x0, y0, x0 + 44, y0 + 32), fill=col, outline=ink, width=2)
        d.ellipse((78, 134, 178, 234), outline=acc1, width=9)
    elif motif == 'tram':
        d.rectangle((24, 104, w - 24, 266), fill=acc1, outline=ink, width=4)
        for rx in range(44, w - 36, 32):
            d.line((rx, 104, w // 2 + (rx - w // 2) // 3, 266), fill=bg, width=4)
        d.rectangle((62, 148, w - 62, 226), fill=acc2, outline=ink, width=5)
        d.rectangle((78, 162, 118, 194), fill=ink)
        d.rectangle((138, 162, 178, 194), fill=ink)
        d.ellipse((116, 202, 140, 220), fill=bg)
    elif motif == 'wire':
        d.ellipse((32, 104, w - 32, 266), fill=acc1, outline=ink, width=4)
        for k in range(5):
            y0 = 128 + k * 28
            d.line((20, y0, w - 20, y0 + rng.randint(-14, 14)), fill=acc2, width=6)
        d.polygon([(w // 2 - 42, 186), (w // 2, 118), (w // 2 + 42, 186), (w // 2, 254)], fill=bg, outline=ink)
    # Subtle grain specks
    for _ in range(110):
        x, y = rng.randrange(12, w - 12), rng.randrange(12, h - 12)
        d.point((x, y), fill=ink if rng.random() < 0.6 else bg)
    # Bold display typography
    d.rectangle((14, 18, w - 14, 96), fill=ink)
    s1 = 36
    while s1 > 14 and d.textlength(band_top, font=font(s1, 'arialbd')) > w - 44:
        s1 -= 2
    d.text((w // 2, 42), band_top, font=font(s1, 'arialbd'), fill=bg, anchor='mm')
    s2 = 30
    while s2 > 14 and d.textlength(band_bot, font=font(s2, 'arialbd')) > w - 44:
        s2 -= 2
    d.text((w // 2, 76), band_bot, font=font(s2, 'arialbd'), fill=acc2, anchor='mm')
    # Bottom gig info bar
    d.rectangle((14, 286, w - 14, 368), fill=ink)
    d.text((w // 2, 308), venue, font=font(20, 'arialbd'), fill=bg, anchor='mm')
    d.text((w // 2, 336), date_str, font=font(17, 'arialbd'), fill=acc2, anchor='mm')
    d.text((w // 2, 358), price_str, font=font(15, 'arialbd'), fill=bg, anchor='mm')
    return p.texture(name, img.resize((256, 256), Image.Resampling.LANCZOS))


POSTERS = [
    make_poster('pp_p1', CREAM, INK_RED, INK_YEL, (26, 22, 22), 'RUST', 'RADIO', 'THE DOCKLANDS', 'SAT OCT 17 · 9PM', '$5 AT DOOR', 'sunburst', 11),
    make_poster('pp_p2', (234, 232, 220), INK_BLUE, INK_YEL, (24, 26, 36), 'STATIC', 'FOG', 'MISSION LOFT', 'FRI NOV 6 · 9PM', 'ALL AGES · $6', 'waves', 22),
    make_poster('pp_p3', (244, 240, 232), INK_TEAL, (196, 56, 118), (22, 24, 26), 'GLASS', 'FANG', 'BAYVIEW HALL', 'THU OCT 29 · 8PM', '$4 · 1992 TOUR', 'fang', 33),
    make_poster('pp_p4', (236, 224, 198), INK_ORG, (64, 70, 74), (30, 26, 24), 'CONCRETE', 'MICE', 'ALLEY BASEMENT', 'FRI NOV 13 · 10PM', 'FREE SHOW', 'blocks', 44),
    make_poster('pp_p5', CREAM, INK_TEAL, INK_YEL, (26, 32, 28), 'NIGHT', 'TRAM', 'LAST CAR NORTH', 'SAT NOV 21 · 8PM', 'TICKETS $4', 'tram', 55),
    make_poster('pp_p6', (244, 236, 228), INK_PURP, (226, 98, 76), (30, 22, 34), 'COPPER', 'WIRE', 'PIER 9 STAGE', 'SUN OCT 25 · 7PM', 'DOORS 6:30 · $5', 'wire', 66),
]

# 9. Exterior fascia sign (high-res cream/charcoal screen-printed look)
ext_sign = Image.new('RGB', (1024, 256), (34, 38, 42))
de = ImageDraw.Draw(ext_sign)
de.rectangle((8, 8, 1015, 247), outline=CREAM, width=7)
de.rectangle((18, 18, 1005, 237), outline=INK_RED, width=4)
de.text((512, 92), 'INK & PRESS', font=font(104, 'arialbd'), fill=CREAM, anchor='mm')
de.text((512, 188), 'CONCERT POSTERS  ·  SILKSCREEN  ·  EST. 1987', font=font(32, 'arialbd'), fill=CREAM, anchor='mm')
# Decorative ink register marks at ends
for rx in (86, 938):
    de.ellipse((rx - 32, 86, rx + 32, 150), outline=INK_TEAL, width=5)
    de.line((rx - 44, 118, rx + 44, 118), fill=CREAM, width=4)
    de.line((rx, 74, rx, 162), fill=CREAM, width=4)
EXT_SIGN_T = p.texture('pp_extsign', ext_sign)

# 10. Workshop price chalkboard behind counter
menu = Image.new('RGB', (512, 256), (34, 40, 38))
dmu = ImageDraw.Draw(menu)
dmu.rectangle((8, 8, 503, 247), outline=WOOD_DARK, width=7)
dmu.text((256, 38), 'SCREEN PRINT RATES', font=font(28, 'arialbd'), fill=INK_YEL, anchor='mm')
dmu.line((40, 58, 472, 58), fill=CREAM, width=2)
rates = [
    ('50 Posters (1 colour)', '$45'),
    ('100 Posters (2 colour)', '$75'),
    ('250 Posters (3 colour)', '$140'),
    ('Custom Screen Prep', '$20'),
    ('Rush Job (Same Day)', '+$25'),
    ('Single Gig Print', '$3'),
]
for i, (lbl, pr) in enumerate(rates):
    y = 82 + i * 24
    dmu.text((44, y), lbl, font=font(18, 'arialbd'), fill=CREAM, anchor='lm')
    dmu.text((468, y), pr, font=font(18, 'arialbd'), fill=(162, 224, 210), anchor='rm')
dmu.text((256, 226), 'Bring film or camera-ready art  ·  Cash only', font=font(14, 'arial'), fill=(208, 208, 198), anchor='mm')
RATES_T = p.texture('pp_rates', menu)

# 11. Hours sign by door
hrs = Image.new('RGB', (256, 256), CREAM)
dh = ImageDraw.Draw(hrs)
dh.rectangle((6, 6, 249, 249), outline=CHARCOAL, width=5)
dh.rectangle((14, 14, 241, 74), fill=INK_RED)
dh.text((128, 44), 'OPEN', font=font(38, 'arialbd'), fill=CREAM, anchor='mm')
dh.text((128, 108), 'Tue - Sat  10 - 7', font=font(21, 'arialbd'), fill=CHARCOAL, anchor='mm')
dh.text((128, 142), 'Sunday  12 - 5', font=font(21, 'arialbd'), fill=CHARCOAL, anchor='mm')
dh.text((128, 178), 'Monday  Drying Day', font=font(19, 'arialbd'), fill=INK_RED, anchor='mm')
dh.text((128, 216), 'Knock loud if radio on', font=font(15, 'arial'), fill=STEEL_DARK, anchor='mm')
HOURS_T = p.texture('pp_hours', hrs)

# 12. The one small joke/story note!
note = Image.new('RGB', (256, 128), (246, 236, 192))
dn = ImageDraw.Draw(note)
dn.rectangle((4, 4, 251, 123), outline=INK_RED, width=4)
dn.text((128, 30), 'WET RED INK!', font=font(24, 'arialbd'), fill=INK_RED, anchor='mm')
dn.text((128, 64), 'DO NOT LEAN', font=font(20, 'arialbd'), fill=CHARCOAL, anchor='mm')
dn.text((128, 98), 'Ask Dave about his jacket.', font=font(15, 'arialbd'), fill=STEEL_DARK, anchor='mm')
NOTE_T = p.texture('pp_note', note)

# 13. 1992 Wall calendar (October 1992 started on Thursday index 4)
cal = Image.new('RGB', (256, 256), CREAM)
dc = ImageDraw.Draw(cal)
dc.rectangle((0, 0, 255, 70), fill=CHARCOAL)
dc.text((128, 26), 'INK & PRESS · SF', font=font(20, 'arialbd'), fill=INK_YEL, anchor='mm')
dc.text((128, 52), 'OCTOBER 1992', font=font(19, 'arialbd'), fill=CREAM, anchor='mm')
for i, ch in enumerate(['S', 'M', 'T', 'W', 'T', 'F', 'S']):
    dc.text((22 + i * 35, 90), ch, font=font(15, 'arialbd'), fill=INK_RED if i == 0 else CHARCOAL, anchor='mm')
dc.line((10, 102, 246, 102), fill=STEEL_MID, width=2)
day = 1
for r in range(5):
    for c in range(7):
        if r == 0 and c < 4:
            continue
        if day > 31:
            break
        x, y = 22 + c * 35, 122 + r * 24
        if day in (17, 29):
            dc.ellipse((x - 11, y - 9, x + 11, y + 9), outline=INK_RED, width=2)
        dc.text((x, y), str(day), font=font(14, 'arialbd'), fill=CHARCOAL, anchor='mm')
        day += 1
dc.rectangle((2, 2, 253, 253), outline=CHARCOAL, width=3)
CAL_T = p.texture('pp_cal', cal)


# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255), solid=False):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)
    if solid:
        m.solid((x0, y0, z - 0.14), (x1, y1, z))


def wall(axis, at, a0, a1, facing, holes=()):
    """Full-height white-painted brick wall (no wainscoting!), with dark steel kick strip only."""
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(C, C)]:
            z1 = min(g0, C)
            if z1 - z > 0.005:
                pt = lambda u, h: (at, u, h) if axis == 0 else (u, at, h)
                m.face([pt(u0, z), pt(u1, z), pt(u1, z1), pt(u0, z1)],
                       normal, WHITE_BRICK_T, (250, 248, 244), 1.35)
            z = max(z, g1)
    # Minimal industrial 7 cm dark steel floor trim (NOT wainscoting!)
    for u0, u1 in zip(cuts, cuts[1:]):
        if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < F + 0.035 < h[3] for h in holes):
            v0, v1 = sorted((at, at + 0.018 * facing))
            low, high = ((v0, u0, F), (v1, u1, F + 0.07)) if axis == 0 else ((u0, v0, F), (u1, v1, F + 0.07))
            m.box(low, high, PAINT_T, STEEL_DARK)


def solid_wall(axis, at, a0, a1, out, holes=()):
    cuts = sorted({a0, a1, *(v for h in holes for v in h[:2])})
    for u0, u1 in zip(cuts, cuts[1:]):
        gaps = sorted(h[2:] for h in holes if h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6)
        z = F
        for g0, g1 in gaps + [(C, C)]:
            if g0 - z > 0.005:
                w0, w1 = sorted((at, at + 0.14 * out))
                low, high = ((w0, u0, z), (w1, u1, g0)) if axis == 0 else ((u0, w0, z), (u1, w1, g0))
                m.solid(low, high)
            z = max(z, g1)


# Floor + threshold extending cleanly out to the street wall plane
flat(X0, Y0, X1, Y1, F, True, FLOOR_T, 2.8, solid=True)
flat(DOOR_X0 - 0.04, 0.21, DOOR_X1 + 0.04, Y0, F, True, FLOOR_T, 2.8, solid=True)
# Ceiling
flat(X0, Y0, X1, Y1, C, False, CEIL_T, 2.0, light=1.08)

# Four walls (all white-painted brick, full 4.20 m height!)
south_holes = [
    (DOOR_X0, DOOR_X1, F, DOOR_TOP),
    (WIN_L[0], WIN_L[1], WIN_SILL, WIN_HEAD),
    (WIN_R[0], WIN_R[1], WIN_SILL, WIN_HEAD),
]
wall(1, Y0, X0, X1, 1, south_holes)
wall(1, Y1, X0, X1, -1)
wall(0, X0, Y0, Y1, 1)
wall(0, X1, Y0, Y1, -1)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(1, Y1, X0, X1, 1)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(0, X1, Y0, Y1, 1)

# Exposed industrial painted-steel I-beams across the high ceiling + galvanized air duct (STEEL_T avoids plain: pp_paint!)
for by in (1.9, 4.1, 6.3, 8.3):
    m.box((X0, by - 0.09, C - 0.22), (X1, by + 0.09, C - 0.18), STEEL_T, STEEL_DARK)
    m.box((X0, by - 0.025, C - 0.18), (X1, by + 0.025, C - 0.03), STEEL_T, STEEL_DARK)
    m.box((X0, by - 0.09, C - 0.03), (X1, by + 0.09, C), STEEL_T, STEEL_DARK)
m.box((-10.65, Y0, C - 0.30), (-10.15, Y1, C - 0.04), STEEL_T, STEEL_LIGHT)
for dy in (1.5, 3.5, 5.5, 7.5):
    m.box((-10.68, dy - 0.02, C - 0.32), (-10.12, dy + 0.02, C), STEEL_T, STEEL_MID)

# Opaque ink-splashed brick panel right behind the washout sink (no alpha cutout!)
m.face([(-8.90, Y1 - 0.012, F + 0.90), (-6.80, Y1 - 0.012, F + 0.90),
        (-6.80, Y1 - 0.012, F + 1.98), (-8.90, Y1 - 0.012, F + 1.98)],
       (0, -1, 0), SINK_WALL_T, (250, 248, 244), fit=True)

shell.mesh.make()

# ---------------------------------------------------------------------------------------------------- factory windows, door surround & sign
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 1)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 2)


def factory_window(x0, x1, z0, z1, y_pane=WIN_BAY_Y):
    fm = frames.mesh
    # Full-depth industrial steel perimeter casing wrapping tightly from outer reveal to inner brick wall (zero sky slits!)
    fm.box((x0 - 0.01, y_pane - 0.03, z0 + 0.022), (x1 + 0.01, Y0 + 0.01, z0 + 0.068), PAINT_T, CHARCOAL)
    fm.box((x0 - 0.01, y_pane - 0.03, z1 - 0.055), (x1 + 0.01, Y0 + 0.01, z1 + 0.01), PAINT_T, CHARCOAL)
    fm.box((x0 - 0.01, y_pane - 0.03, z0 + 0.022), (x0 + 0.055, Y0 + 0.01, z1 + 0.01), PAINT_T, CHARCOAL)
    fm.box((x1 - 0.055, y_pane - 0.03, z0 + 0.022), (x1 + 0.01, Y0 + 0.01, z1 + 0.01), PAINT_T, CHARCOAL)
    # 3 vertical panes x 2 horizontal rows of slim industrial steel mullions at glass plane
    for f in (1 / 3, 2 / 3):
        xm = x0 + (x1 - x0) * f
        fm.box((xm - 0.022, y_pane - 0.03, z0 + 0.022), (xm + 0.022, y_pane + 0.03, z1), STEEL, CHARCOAL)
    zm = z0 + (z1 - z0) * 0.62
    fm.box((x0, y_pane - 0.03, zm - 0.022), (x1, y_pane + 0.03, zm + 0.022), STEEL, CHARCOAL)
    # Interior steel windowsill lip (2.5 cm above cut.frame bottom so zero coplanar faces!)
    fm.box((x0 - 0.04, y_pane, z0 - 0.025), (x1 + 0.04, Y0 + 0.06, z0 + 0.026), PAINT_T, STEEL_DARK)
    # Clear glass sheet
    glass.mesh.face([(x0 + 0.03, y_pane, z0 + 0.03), (x1 - 0.03, y_pane, z0 + 0.03),
                     (x1 - 0.03, y_pane, z1 - 0.03), (x0 + 0.03, y_pane, z1 - 0.03)],
                    (0, 1, 0), 'a51_glass', (215, 226, 232),
                    uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    glass.mesh.solid((x0, y_pane - 0.02, z0), (x1, y_pane + 0.02, z1))


factory_window(WIN_L[0], WIN_L[1], WIN_SILL, WIN_HEAD)
factory_window(WIN_R[0], WIN_R[1], WIN_SILL, WIN_HEAD)

# Door bay painted steel panels: back stops at Y0 - 0.008 so INSIDE shows authentic white-painted brick!
fm = frames.mesh
fm.box((DOOR_BAY[0] - 0.06, 0.21, GROUND_Z + 0.002), (DOOR_X0, Y0 - 0.008, DOOR_BAY[3] + 0.04), PAINT_T, STEEL_DARK, solid=True)
fm.box((DOOR_X1, 0.21, GROUND_Z + 0.002), (DOOR_BAY[1] + 0.06, Y0 - 0.008, DOOR_BAY[3] + 0.04), PAINT_T, STEEL_DARK, solid=True)
fm.box((DOOR_X0, 0.21, DOOR_TOP), (DOOR_X1, Y0 - 0.008, DOOR_BAY[3] + 0.04), PAINT_T, STEEL_DARK, solid=True)
# Deep side & top cheek returns sealing the entire door bay recess forward to the outer piers (y=0.09)
fm.box((DOOR_BAY[0] - 0.04, 0.09, GROUND_Z + 0.002), (DOOR_BAY[0] + 0.02, 0.23, DOOR_BAY[3] + 0.03), PAINT_T, STEEL_DARK, solid=True)
fm.box((DOOR_BAY[1] - 0.02, 0.09, GROUND_Z + 0.002), (DOOR_BAY[1] + 0.04, 0.23, DOOR_BAY[3] + 0.03), PAINT_T, STEEL_DARK, solid=True)
fm.box((DOOR_BAY[0] - 0.04, 0.09, DOOR_BAY[3] - 0.04), (DOOR_BAY[1] + 0.04, 0.23, DOOR_BAY[3] + 0.04), PAINT_T, STEEL_DARK, solid=True)
# Subtle exterior charcoal steel ribs, poster frame & hours sign on right panel beside door
fm.box((DOOR_X1 + 0.06, 0.19, F), (DOOR_X1 + 0.10, 0.215, DOOR_BAY[3]), PAINT_T, CHARCOAL)
fm.box((DOOR_BAY[1] - 0.06, 0.19, F), (DOOR_BAY[1] - 0.02, 0.215, DOOR_BAY[3]), PAINT_T, CHARCOAL)
fm.box((DOOR_X1 + 0.06, 0.19, DOOR_BAY[3] - 0.10), (DOOR_BAY[1] - 0.02, 0.215, DOOR_BAY[3] - 0.04), PAINT_T, CHARCOAL)
fm.box((DOOR_X1 + 0.06, 0.19, F + 0.22), (DOOR_BAY[1] - 0.02, 0.215, F + 0.27), PAINT_T, CHARCOAL)
# Exterior framed concert poster + hours card on the steel panel beside the door
fm.box((-10.22, 0.185, F + 0.88), (-9.64, 0.21, F + 1.78), PAINT_T, CHARCOAL)
fm.face([(-10.19, 0.182, F + 0.91), (-9.67, 0.182, F + 0.91), (-9.67, 0.182, F + 1.75), (-10.19, 0.182, F + 1.75)],
        (0, -1, 0), POSTERS[0], (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
fm.face([(-10.14, 0.182, F + 1.92), (-9.72, 0.182, F + 1.92), (-9.72, 0.182, F + 2.34), (-10.14, 0.182, F + 2.34)],
        (0, -1, 0), HOURS_T, (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Crisp inner & outer door casing trim
fm.box((DOOR_X0 - 0.05, 0.20, F), (DOOR_X0, Y0 + 0.02, DOOR_TOP + 0.05), PAINT_T, CHARCOAL)
fm.box((DOOR_X1, 0.20, F), (DOOR_X1 + 0.05, Y0 + 0.02, DOOR_TOP + 0.05), PAINT_T, CHARCOAL)
fm.box((DOOR_X0 - 0.05, 0.20, DOOR_TOP), (DOOR_X1 + 0.05, Y0 + 0.02, DOOR_TOP + 0.05), PAINT_T, CHARCOAL)

fm.make()
glass.mesh.make(glass=True)

# Real swinging shop door (0.95 x 2.10, overlaps 0.88 x 2.04 opening by 3.5 cm left/right and 6 cm top!)
front_door = p.door('shop_narrow', (DOOR_X0 - 0.035, 0.34, F), 0)

# Exterior fascia sign mounted cleanly on the blank fascia band of ws_ed_shop9 (y=-0.188)
_sw, _sh, _sd = 6.20, 1.12, 0.05
_sx, _sz = (-12.43 + -2.914) / 2, -2.30
_sv = np.array([
    [_sx - _sw / 2, -0.188 - _sd, _sz - _sh / 2],
    [_sx + _sw / 2, -0.188 - _sd, _sz - _sh / 2],
    [_sx + _sw / 2, -0.188 - _sd, _sz + _sh / 2],
    [_sx - _sw / 2, -0.188 - _sd, _sz + _sh / 2],
    [_sx - _sw / 2, -0.182, _sz - _sh / 2],
    [_sx + _sw / 2, -0.182, _sz - _sh / 2],
    [_sx + _sw / 2, -0.182, _sz + _sh / 2],
    [_sx - _sw / 2, -0.182, _sz + _sh / 2],
], float)
_st = np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2], [3, 2, 6], [3, 6, 7], [0, 4, 5], [0, 5, 1]])
_smat = np.array([0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
_suv = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1], [1, 0], [0, 0]], float)
_sn = np.array([[0, -1, 0]] * 4 + [[0, 1, 0]] * 4, float)
_sday = np.full((8, 4), 255, np.uint8)
_smats = [
    dff.material(EXT_SIGN_T, (255, 255, 255, 255), (1.0, 0.0, 1.0)),
    dff.material(PAINT_T, (*CHARCOAL, 255), (1.0, 0.0, 1.0)),
]
p.wall_sign([dff.Part(_sv, _st, _smat, _smats, _suv, _sn, _sday, _sday)], (0, 0, 0))

# ---------------------------------------------------------------------------------------------------- cut mission_03_sfs
# Cut ONLY the west storefront unit (ws_ed_shop9): door bay, two factory windows, and interior collision box!
vis_holes = [
    ((DOOR_BAY[0], 0.12, GROUND_Z + 0.004), (DOOR_BAY[1], Y0 + 0.02, DOOR_BAY[3])),
    ((WIN_L[0], 0.18, WIN_SILL), (WIN_L[1], Y0 + 0.02, WIN_HEAD)),
    ((WIN_R[0], 0.18, WIN_SILL), (WIN_R[1], Y0 + 0.02, WIN_HEAD)),
]
ROOM_VIS = ((X0 - 0.02, Y0 - 0.02, GROUND_Z + 0.004), (X1 + 0.02, Y1 + 0.02, C + 0.05))
ROOM_COL = ((X0 - 0.02, 0.05, GROUND_Z - 0.05), (X1 + 0.02, Y1 + 0.02, C + 0.05))
col_holes = [
    ((DOOR_BAY[0], -0.10, GROUND_Z - 0.05), (DOOR_BAY[1], Y0 + 0.02, DOOR_BAY[3] + 0.02)),
    ((WIN_L[0], -0.10, WIN_SILL), (WIN_L[1], Y0 + 0.02, WIN_HEAD)),
    ((WIN_R[0], -0.10, WIN_SILL), (WIN_R[1], Y0 + 0.02, WIN_HEAD)),
]

parts = []
for q in B.parts:
    q = cut.part(q, *ROOM_VIS, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)
# Add clean reveal frames around the cut window & door openings (extend past Y0 so zero corner slits!)
parts.append(cut.frame((DOOR_BAY[0], 0.234, GROUND_Z - 0.03), (DOOR_BAY[1], Y0 + 0.005, DOOR_BAY[3]), 1, 'ws_ed_shop9', uv=0.1))
for x0, x1 in (WIN_L, WIN_R):
    parts.append(cut.frame((x0, WIN_BAY_Y + 0.004, WIN_SILL), (x1, Y0 + 0.005, WIN_HEAD), 1, 'ws_ed_shop9', uv=0.1))

solid = cut.collision(B.collision, *ROOM_COL, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building


# ---------------------------------------------------------------------------------------------------- workshop helpers
def prop(number, x, y, facing, z=F, collide=True, spin=0):
    s = sets.Set(p, 'prop %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin)
    if collide:
        s.solid_game(thing, 0, 0)
        if number == 1721:
            # est_chair1 only ships tiny collision spheres with gaps; add a solid box so people don't walk through it.
            w, d, h = thing.size
            s.mesh.solid((-w / 2, -d / 2, 0), (w / 2, d / 2, h))
        s.mesh.make()
    return thing


def paint_tin(mesh, cx, cy, z, colour, r=0.072, h=0.185, open_top=False):
    """A realistic metal screen-printing ink tin with lid rim or open wet ink."""
    mesh.rod((cx, cy, z), (cx, cy, z + h), r, STEEL, STEEL_LIGHT, sides=10)
    # Paper label band around middle
    mesh.rod((cx, cy, z + h * 0.16), (cx, cy, z + h * 0.78), r + 0.003, PAINT_T, colour, sides=10)
    if open_top:
        mesh.rod((cx, cy, z + h - 0.005), (cx, cy, z + h + 0.008), r * 0.88, PAINT_T, colour, sides=10)
    else:
        mesh.rod((cx, cy, z + h), (cx, cy, z + h + 0.015), r + 0.004, STEEL, STEEL_LIGHT, sides=10)


def printing_table(cx, cy, poster_tex, prop_open=False, ink_col=INK_RED, seed=1):
    """Heavy steel-legged 2.20 x 1.15 m silkscreen printing table with clamped wooden frame, squeegee & ink tin."""
    s = sets.Set(p, 'print table %d' % seed, (cx, cy, F), 270, seed)
    tm = s.mesh
    w, d, h = 2.20, 1.15, 0.86
    # Steel legs + stretcher rails
    for lx in (-w / 2 + 0.07, w / 2 - 0.07):
        for ly in (-d / 2 + 0.07, d / 2 - 0.07):
            tm.box((lx - 0.03, ly - 0.03, 0), (lx + 0.03, ly + 0.03, h - 0.045), STEEL, STEEL_DARK)
    tm.box((-w / 2 + 0.05, -d / 2 + 0.05, 0.22), (w / 2 - 0.05, -d / 2 + 0.09, 0.27), STEEL, STEEL_DARK)
    tm.box((-w / 2 + 0.05, d / 2 - 0.09, 0.22), (w / 2 - 0.05, d / 2 - 0.05, 0.27), STEEL, STEEL_DARK)
    # Lower storage shelf with stacked blank cardstock
    tm.box((-w / 2 + 0.08, -d / 2 + 0.08, 0.24), (w / 2 - 0.08, d / 2 - 0.08, 0.27), WOOD_T, (186, 152, 114))
    tm.box((-0.78, -0.34, 0.27), (-0.12, 0.34, 0.40), PAINT_T, CREAM)
    tm.box((0.12, -0.30, 0.27), (0.72, 0.30, 0.36), PAINT_T, (226, 218, 200))
    # Masonite tabletop with ink stains
    tm.box((-w / 2, -d / 2, h - 0.045), (w / 2, d / 2, h), WOOD_T, (176, 148, 116))
    tm.face([(-0.98, -0.42, h + 0.003), (0.18, -0.42, h + 0.003),
             (0.18, 0.42, h + 0.003), (-0.98, 0.42, h + 0.003)],
            (0, 0, 1), SPLASH_1 if seed == 1 else SPLASH_2, (255, 255, 255), fit=True)
    # Fresh concert poster sheet on the bed
    tm.face([(-0.62, -0.36, h + 0.005), (-0.08, -0.36, h + 0.005),
             (-0.08, 0.36, h + 0.005), (-0.62, 0.36, h + 0.005)],
            (0, 0, 1), poster_tex, (255, 255, 255), fit=True)
    # Hinged wooden silkscreen frame
    fx0, fx1, fy0, fy1 = -0.74, 0.04, -0.46, 0.46
    # Heavy metal hinge clamps along back (+y) edge
    for hx in (-0.52, -0.18):
        tm.box((hx - 0.04, fy1, h), (hx + 0.04, fy1 + 0.07, h + 0.09), STEEL, STEEL_MID)
    if not prop_open:
        # Flat ready-to-pull frame
        fz = h + 0.02
        for lo, hi in (
            ((fx0, fy0, fz), (fx1, fy0 + 0.05, fz + 0.045)),
            ((fx0, fy1 - 0.05, fz), (fx1, fy1, fz + 0.045)),
            ((fx0, fy0, fz), (fx0 + 0.05, fy1, fz + 0.045)),
            ((fx1 - 0.05, fy0, fz), (fx1, fy1, fz + 0.045)),
        ):
            tm.box(lo, hi, WOOD_T, (214, 182, 134))
        # Ink streak across screen mesh
        tm.box((fx0 + 0.14, -0.26, fz + 0.008), (fx1 - 0.14, 0.12, fz + 0.015), PAINT_T, ink_col)
        # Wooden-handled rubber squeegee resting diagonally inside frame
        tm.box((fx0 + 0.12, 0.16, fz + 0.015), (fx1 - 0.12, 0.21, fz + 0.115), WOOD_T, (198, 152, 98))
        tm.box((fx0 + 0.12, 0.175, fz + 0.01), (fx1 - 0.12, 0.195, fz + 0.03), PAINT_T, CHARCOAL)
    else:
        # Propped OPEN UPWARD at 32 degrees so you see the stretched mesh frame clearly from the street & inside!
        ang = math.radians(-32)
        pivot_y, pivot_z = fy1, h + 0.04
        def pt(lx, ly, lz):
            dy = ly - pivot_y
            return (lx, pivot_y + dy * math.cos(ang) - lz * math.sin(ang),
                    pivot_z + dy * math.sin(ang) + lz * math.cos(ang))
        # Outer wood frame rails (both sides visible, solid top/bottom edges)
        rails = [
            (fx0, fy0, fx1, fy0 + 0.05),
            (fx0, fy1 - 0.05, fx1, fy1),
            (fx0, fy0, fx0 + 0.05, fy1),
            (fx1 - 0.05, fy0, fx1, fy1),
        ]
        n_up = (0, -math.sin(ang), math.cos(ang))
        n_dn = (0, math.sin(ang), -math.cos(ang))
        n_fr = (0, -math.cos(ang), -math.sin(ang))
        for rx0, ry0, rx1, ry1 in rails:
            for nrm, qs in (
                (n_up, [pt(rx0, ry0, 0.04), pt(rx1, ry0, 0.04), pt(rx1, ry1, 0.04), pt(rx0, ry1, 0.04)]),
                (n_dn, [pt(rx0, ry1, 0), pt(rx1, ry1, 0), pt(rx1, ry0, 0), pt(rx0, ry0, 0)]),
                (n_fr, [pt(rx0, ry0, 0), pt(rx1, ry0, 0), pt(rx1, ry0, 0.04), pt(rx0, ry0, 0.04)]),
                ((-n_fr[0], -n_fr[1], -n_fr[2]), [pt(rx1, ry1, 0), pt(rx0, ry1, 0), pt(rx0, ry1, 0.04), pt(rx1, ry1, 0.04)]),
                ((-1, 0, 0), [pt(rx0, ry1, 0), pt(rx0, ry0, 0), pt(rx0, ry0, 0.04), pt(rx0, ry1, 0.04)]),
                ((1, 0, 0), [pt(rx1, ry0, 0), pt(rx1, ry1, 0), pt(rx1, ry1, 0.04), pt(rx1, ry0, 0.04)]),
            ):
                tm.face(qs, nrm, WOOD_T, (214, 182, 134))
        # Stretched yellow/cream screen mesh visible from BOTH sides!
        tm.face([pt(fx0 + 0.05, fy0 + 0.05, 0.02), pt(fx1 - 0.05, fy0 + 0.05, 0.02),
                 pt(fx1 - 0.05, fy1 - 0.05, 0.02), pt(fx0 + 0.05, fy1 - 0.05, 0.02)],
                n_up, PAINT_T, (236, 224, 178))
        tm.face([pt(fx1 - 0.05, fy0 + 0.05, 0.02), pt(fx0 + 0.05, fy0 + 0.05, 0.02),
                 pt(fx0 + 0.05, fy1 - 0.05, 0.02), pt(fx1 - 0.05, fy1 - 0.05, 0.02)],
                n_dn, PAINT_T, (226, 214, 168))
        # Kick-stand wooden strut bracing the propped frame from the tabletop
        tm.rod((fx1 - 0.02, fy0 + 0.08, h), pt(fx1 - 0.02, fy0 + 0.08, 0.01), 0.016, WOOD_T, WOOD_DARK, sides=6)
        # Squeegee lying beside the bed
        tm.box((0.26, -0.34, h), (0.31, 0.24, h + 0.095), WOOD_T, (198, 152, 98))
        tm.box((0.275, -0.34, h), (0.295, 0.24, h + 0.022), PAINT_T, CHARCOAL)

    # Open paint tins + mixing knife + tape roll on the right side of the table
    paint_tin(tm, 0.66, -0.22, h, ink_col, open_top=True)
    paint_tin(tm, 0.86, 0.06, h, INK_YEL if seed == 1 else INK_TEAL, open_top=False)
    paint_tin(tm, 0.56, 0.26, h, CHARCOAL, r=0.062, h=0.16, open_top=False)
    # Tape roll
    tm.rod((0.88, -0.30, h), (0.88, -0.30, h + 0.055), 0.065, PAINT_T, (228, 214, 172), sides=10)
    tm.rod((0.88, -0.30, h + 0.055), (0.88, -0.30, h + 0.06), 0.036, PAINT_T, (176, 148, 116), sides=8)
    tm.solid((-w / 2, -d / 2, 0), (w / 2, d / 2, h))
    s.occupies((-w / 2, -d / 2, 0), (w / 2, d / 2, h + 0.50))
    tm.make()


# ---------------------------------------------------------------------------------------------------- build workshop furniture
# 1. Two big silkscreen printing tables right behind the factory windows!
printing_table(-7.70, 3.00, POSTERS[0], prop_open=False, ink_col=INK_RED, seed=1)
printing_table(-7.70, 5.20, POSTERS[1], prop_open=True, ink_col=INK_BLUE, seed=2)

# 2. Overhead drying lines with wet concert posters (high enough that CJ walks cleanly underneath!)
dry_lines = sets.Set(p, 'drying lines', (0, 0, 0), 270, 3)
dlm = dry_lines.mesh
rng_dl = random.Random(77)
LINES = [
    (2.90, F + 2.95, -10.50, -5.45, [0, 2, 4, 1]),
    (4.35, F + 3.08, -10.40, -5.45, [3, 1, 0, 4]),
    (5.85, F + 2.86, -10.30, -5.50, [5, 3, 2, 0]),
]
for ly, lz, lx0, lx1, idxs in LINES:
    # Steel cable strung across room with wall eye-bolts
    dlm.rod((lx0, ly, lz), (lx1, ly, lz), 0.008, STEEL, STEEL_DARK, sides=6)
    dlm.rod((lx0, ly, lz), (lx0, ly, C), 0.006, STEEL, STEEL_DARK, sides=5)
    dlm.rod((lx1, ly, lz), (lx1, ly, C), 0.006, STEEL, STEEL_DARK, sides=5)
    n = len(idxs)
    for i, pi in enumerate(idxs):
        px = lx0 + (lx1 - lx0) * (i + 0.5) / n + rng_dl.uniform(-0.10, 0.10)
        pw, ph = 0.46, 0.68
        tilt = math.radians(rng_dl.uniform(-4.5, 4.5))
        sway = rng_dl.uniform(-0.04, 0.04)
        def p_pt(u, v):
            return (px + u * math.cos(tilt) - v * math.sin(tilt),
                    ly + sway * (v / -ph),
                    lz + u * math.sin(tilt) + v * math.cos(tilt))
        c00, c10, c11, c01 = p_pt(-pw / 2, -ph), p_pt(pw / 2, -ph), p_pt(pw / 2, 0), p_pt(-pw / 2, 0)
        # Double-sided hanging wet poster (visible from street AND from inside back!)
        dlm.face([c00, c10, c11, c01], (0, -1, 0), POSTERS[pi], (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        dlm.face([c10, c00, c01, c11], (0, 1, 0), POSTERS[pi], (255, 255, 255), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
        # Two tiny wooden clothespins
        for u in (-pw * 0.34, pw * 0.34):
            dlm.box((px + u - 0.012, ly - 0.018, lz - 0.03), (px + u + 0.012, ly + 0.018, lz + 0.04), WOOD_T, (214, 178, 128))
dlm.make()

# 3. Workshop Order Counter (East side, facing WEST toward customers; clerk stands behind at x=-3.85!)
# Counter x = -5.11 to -4.39, y = 1.65 to 4.25 (2.60 m long x 0.72 m deep x 0.94 m high)
CTR_X, CTR_Y = -4.75, 2.95
ctr = sets.Set(p, 'order counter', (CTR_X, CTR_Y, F), 180, 10)
cm = ctr.mesh
cm.box((-1.30, -0.36, 0.0), (1.30, 0.34, 0.89), WOOD_T, (118, 94, 72))
cm.box((-1.32, -0.38, 0.0), (1.32, -0.35, 0.10), STEEL, CHARCOAL)
for u in (-0.90, -0.30, 0.30, 0.90):
    cm.box((u - 0.27, -0.38, 0.15), (u + 0.27, -0.355, 0.82), WOOD_T, (148, 118, 86))
# Corner angle iron
for ux in (-1.30, 1.26):
    cm.box((ux, -0.38, 0), (ux + 0.04, -0.34, 0.89), STEEL, CHARCOAL)
cm.box((-1.34, -0.40, 0.89), (1.34, 0.38, 0.94), WOOD_T, (206, 172, 130))
# Cardboard shipping tubes bundled on the south end of counter
for tx, ty in ((0.96, -0.14), (1.06, -0.06), (1.15, -0.16), (1.02, 0.04)):
    cm.rod((tx, ty, 0.94), (tx, ty, 1.48), 0.036, PAINT_T, (194, 160, 116), sides=8)
# Invoice clipboard + open poster sample stack
cm.box((0.28, -0.22, 0.94), (0.62, 0.12, 0.96), PAINT_T, CREAM)
cm.box((0.32, -0.20, 0.96), (0.58, 0.08, 0.968), POSTERS[2], (255, 255, 255), fit=True)
# Note box (solid metal cash box instead of generic till 2369 — keeps alike.py at 0!)
cm.solid((-1.34, -0.40, 0), (1.34, 0.38, 0.94))
ctr.occupies((-1.34, -0.40, 0), (1.34, 0.38, 1.40))
cm.make()
# Vintage desk telephone + register 1514 (keys at +y in model space -> facing=180 puts keys east toward clerk!)
prop(1514, CTR_X + 0.04, CTR_Y + 0.72, 180, z=F + 0.94, collide=False)
sets.telephone(p, (CTR_X + 0.08, CTR_Y + 0.12, F + 0.94), 180, CHARCOAL, seed=11)
sets.cup(p, (CTR_X - 0.12, CTR_Y - 0.18, F + 0.94), 180, CREAM, mug=True, seed=12)

# 4. Tall Multi-Tier Poster Drying Rack (East wall, y=4.85..6.45)
rack = sets.Set(p, 'drying rack', (X1 - 0.48, 5.65, F), 180, 15)
rm = rack.mesh
rw, rd, rh = 1.60, 0.88, 1.82
for lx in (-rw / 2 + 0.03, rw / 2 - 0.03):
    for ly in (-rd / 2 + 0.03, rd / 2 - 0.03):
        rm.box((lx - 0.025, ly - 0.025, 0), (lx + 0.025, ly + 0.025, rh), STEEL, STEEL_DARK)
for si in range(7):
    sz = 0.22 + si * 0.24
    rm.box((-rw / 2 + 0.03, -rd / 2 + 0.03, sz), (rw / 2 - 0.03, rd / 2 - 0.03, sz + 0.022), PAINT_T, STEEL_MID)
    # Flat stacked wet gig posters sticking out slightly at organic positions (no coplanar top faces!)
    px = -0.35 + (si % 3) * 0.22
    rm.box((px - 0.34, -0.32, sz + 0.022), (px + 0.34, 0.28, sz + 0.026), PAINT_T, CREAM)
    rm.face([(px - 0.34, -0.32, sz + 0.029), (px + 0.34, -0.32, sz + 0.029),
             (px + 0.34, 0.28, sz + 0.029), (px - 0.34, 0.28, sz + 0.029)],
            (0, 0, 1), POSTERS[si % len(POSTERS)], (255, 255, 255), fit=True)
rm.solid((-rw / 2, -rd / 2, 0), (rw / 2, rd / 2, rh))
rack.occupies((-rw / 2, -rd / 2, 0), (rw / 2, rd / 2, rh))
rm.make()

# 5. West Wall: Heavy Steel Ink & Paint Tin Shelving (y=4.30..7.70) + LOUD RADIO!
shelf = sets.Set(p, 'paint shelves', (X0 + 0.28, 6.00, F), 0, 20)
sm = shelf.mesh
sw, sd, sh = 3.40, 0.56, 2.08
for lx in (-sw / 2 + 0.03, -0.56, 0.56, sw / 2 - 0.03):
    for ly in (-sd / 2 + 0.03, sd / 2 - 0.03):
        sm.box((lx - 0.022, ly - 0.022, 0), (lx + 0.022, ly + 0.022, sh), STEEL, STEEL_DARK)
TIN_COLS = [INK_RED, INK_BLUE, INK_TEAL, INK_YEL, INK_PURP, INK_ORG, CHARCOAL, CREAM]
s_rng = random.Random(22)
for li, sz in enumerate((0.18, 0.68, 1.16, 1.64)):
    sm.box((-sw / 2 + 0.02, -sd / 2 + 0.02, sz), (sw / 2 - 0.02, sd / 2 - 0.02, sz + 0.03), PAINT_T, STEEL_MID)
    for tx in np.linspace(-sw / 2 + 0.22, sw / 2 - 0.22, 11):
        # Leave a clear spot on shelf 2 (z=0.68 -> 0.71+0.25) for the loud boombox radio!
        if li == 1 and -0.42 < tx < 0.42:
            continue
        col = s_rng.choice(TIN_COLS)
        paint_tin(sm, float(tx), s_rng.uniform(-0.10, 0.10), sz + 0.03, col,
                  r=s_rng.uniform(0.062, 0.082), h=s_rng.uniform(0.16, 0.24), open_top=(li == 1 and s_rng.random() < 0.25))
# Custom 1992 Ghetto-Blaster / Loud Radio sitting squarely on the shelf facing EAST into the room!
# Set facing=0 -> local -y points EAST (+x). Wait: let's double-check! sets.Set.__init__ sets yaw = facing + 90 = 90.
# With yaw=90, turn(90) maps local (0, -1) -> (1, 0) = EAST! YES!
rx, ry, rz = 0.0, -0.02, 0.71
sm.box((rx - 0.34, ry - 0.14, rz), (rx + 0.34, ry + 0.10, rz + 0.28), PAINT_T, (42, 44, 48))
# Dual round speaker grilles facing local -y (east into room)
for sx in (-0.21, 0.21):
    sm.rod((sx, ry - 0.14, rz + 0.13), (sx, ry - 0.155, rz + 0.13), 0.105, STEEL, (22, 24, 28), sides=12)
    sm.rod((sx, ry - 0.155, rz + 0.13), (sx, ry - 0.162, rz + 0.13), 0.035, STEEL, STEEL_MID, sides=8)
# Illuminated amber radio tuning dial + cassette deck in center
sm.box((-0.09, ry - 0.15, rz + 0.17), (0.09, ry - 0.135, rz + 0.23), PAINT_T, (242, 188, 72), light=1.5)
sm.box((-0.08, ry - 0.15, rz + 0.06), (0.08, ry - 0.135, rz + 0.15), STEEL, (72, 76, 82))
# Carry handle + angled chrome whip antenna
sm.box((-0.24, ry - 0.03, rz + 0.28), (0.24, ry + 0.03, rz + 0.32), STEEL, STEEL_DARK)
sm.rod((0.28, ry + 0.06, rz + 0.28), (-0.12, ry + 0.06, rz + 0.62), 0.006, STEEL, STEEL_LIGHT, sides=5)

sm.solid((-sw / 2, -sd / 2, 0), (sw / 2, sd / 2, sh))
shelf.occupies((-sw / 2, -sd / 2, 0), (sw / 2, sd / 2, sh))
sm.make()

# Connect the loud radio to music.py (Radio X — unused by any other SF place in BRIEF.md!)
music.add(p, 'radio', (X0 + 0.44, 6.00, F + 0.85), 'Radio X', hours=(9, 20), volume=0.55, reach=16)

# 6. North Wall: Industrial Double Washout Sink + Leaned Silkscreen Frames
sink = sets.Set(p, 'washout sink', (-7.85, Y1 - 0.40, F), 270, 25)
wm = sink.mesh
ww, wd = 2.10, 0.78
# Four galvanized legs
for lx in (-ww / 2 + 0.06, ww / 2 - 0.06):
    for ly in (-wd / 2 + 0.06, wd / 2 - 0.06):
        wm.box((lx - 0.03, ly - 0.03, 0), (lx + 0.03, ly + 0.03, 0.60), STEEL, STEEL_MID)
# Deep basin apron + tall ink-stained splashback
wm.box((-ww / 2, -wd / 2, 0.56), (ww / 2, wd / 2, 0.92), STEEL, STEEL_LIGHT)
wm.box((-ww / 2, wd / 2 - 0.05, 0.92), (ww / 2, wd / 2, 1.48), STEEL, (164, 170, 172))
# Dark recessed double bowl interiors + drains
for bx in (-0.50, 0.50):
    wm.box((bx - 0.42, -0.30, 0.91), (bx + 0.42, 0.26, 0.926), STEEL, (74, 82, 88))
    wm.rod((bx, -0.02, 0.926), (bx, -0.02, 0.932), 0.04, STEEL, CHARCOAL, sides=8)
# Silkscreen frame propped upright inside left basin mid-wash!
wm.box((-0.78, 0.08, 0.92), (-0.22, 0.13, 1.44), WOOD_T, (196, 162, 118))
wm.face([(-0.73, 0.075, 0.97), (-0.27, 0.075, 0.97), (-0.27, 0.075, 1.39), (-0.73, 0.075, 1.39)],
        (0, -1, 0), PAINT_T, (108, 162, 168))
# Cleaning spray bottle + sponge
wm.rod((0.92, -0.22, 0.92), (0.92, -0.22, 1.09), 0.045, PAINT_T, INK_YEL, sides=8)
wm.box((0.76, -0.28, 0.92), (0.86, -0.18, 0.96), PAINT_T, (218, 192, 68))
wm.solid((-ww / 2, -wd / 2, 0), (ww / 2, wd / 2, 0.92))
sink.occupies((-ww / 2, -wd / 2, 0), (ww / 2, wd / 2, 1.50))
wm.make()
# Two chrome taps on the washout sink splashback
sets.tap(p, (-8.35, Y1 - 0.12, F + 0.92), 270, seed=26)
sets.tap(p, (-7.35, Y1 - 0.12, F + 0.92), 270, seed=27)

# Leaned spare silkscreen frames against the north wall (x = -10.55 to -9.35)
screens = sets.Set(p, 'leaned screens', (-9.95, Y1 - 0.16, F), 270, 28)
scm = screens.mesh
for i, (ox, mesh_col) in enumerate(((-0.38, (236, 224, 174)), (-0.12, (206, 118, 112)), (0.14, (132, 176, 212)), (0.40, (226, 218, 196)))):
    y0, y1 = -0.18 + i * 0.045, 0.12
    scm.box((ox - 0.03, y0, 0), (ox + 0.03, y0 + 0.03, 0.92), WOOD_T, (204, 170, 126))
    scm.box((ox - 0.03, y0, 0.03), (ox + 0.03, y1, 0.89), PAINT_T, mesh_col)
screens.occupies((-0.65, -0.25, 0), (0.65, 0.16, 1.0))
scm.solid((-0.65, -0.25, 0), (0.65, 0.16, 0.95))
scm.make()

# 7. North-East Drafting / Break Table + Two Steel Chairs (1721, front is +y!)
TBL_X, TBL_Y = -4.85, 7.95
tbl = sets.Set(p, 'drafting table', (TBL_X, TBL_Y, F), 270, 30)
dtm = tbl.mesh
tw, td, th = 1.40, 0.84, 0.74
dtm.box((-tw / 2, -td / 2, th - 0.04), (tw / 2, td / 2, th), WOOD_T, (198, 166, 124))
for lx in (-tw / 2 + 0.06, tw / 2 - 0.06):
    for ly in (-td / 2 + 0.06, td / 2 - 0.06):
        dtm.box((lx - 0.025, ly - 0.025, 0), (lx + 0.025, ly + 0.025, th - 0.04), STEEL, STEEL_DARK)
# Sketchbook + ruler + draft poster on the table
dtm.box((-0.44, -0.24, th), (0.14, 0.24, th + 0.012), PAINT_T, CREAM)
dtm.face([(-0.40, -0.20, th + 0.015), (0.10, -0.20, th + 0.015), (0.10, 0.20, th + 0.015), (-0.40, 0.20, th + 0.015)],
         (0, 0, 1), POSTERS[5], (255, 255, 255), fit=True)
dtm.box((0.24, -0.32, th), (0.28, 0.30, th + 0.01), STEEL, STEEL_LIGHT)
dtm.solid((-tw / 2, -td / 2, 0), (tw / 2, td / 2, th))
tbl.occupies((-tw / 2, -td / 2, 0), (tw / 2, td / 2, th + 0.20))
dtm.make()
sets.cup(p, (TBL_X + 0.48, TBL_Y + 0.20, F + th), 0, CREAM, mug=True, seed=31)
sets.cup(p, (TBL_X - 0.52, TBL_Y - 0.16, F + th), 180, INK_TEAL, mug=True, seed=32)
# Steel chairs 1721: front is +y in model space!
# South chair at y = TBL_Y - 0.72 faces NORTH (+y): yaw=0 -> facing=270!
# North chair at y = TBL_Y + 0.72 faces SOUTH (-y): yaw=180 -> facing=90!
prop(1721, TBL_X, TBL_Y - 0.72, 270)
prop(1721, TBL_X, TBL_Y + 0.72, 90)

# 8. Grounded workshop props from the game (oil drum, trash bin, crates, mop pail)
prop(2062, -11.55, 8.78, 0)       # steel solvent drum in NW corner
prop(1347, -6.22, 8.88, 270)      # trash bin beside washout sink
prop(1778, -9.28, 7.65, 270)      # mop pail clearly beside washout sink (no clash!)
prop(1355, -11.72, 3.65, 0)       # stacked crates by west wall
prop(1355, -11.72, 3.65, 12, z=F + 0.40)

# 9. Framed concert posters, rates chalkboard, calendar, hours & the one joke note!
def hang(x, y, z, facing, texture, width, height, name, frame=False, tilt=0.0):
    s = sets.Set(p, 'hang ' + name, (x, y, F), facing, 40)
    a = math.radians(tilt)
    if frame:
        s.mesh.box((-width / 2 - 0.03, -0.04, z - F - height / 2 - 0.03),
                   (width / 2 + 0.03, -0.005, z - F + height / 2 + 0.03), PAINT_T, CHARCOAL)
    q = [(u * math.cos(a) - w * math.sin(a), -0.042, z - F + u * math.sin(a) + w * math.cos(a))
         for u, w in ((-width / 2, -height / 2), (width / 2, -height / 2), (width / 2, height / 2), (-width / 2, height / 2))]
    s.mesh.face(q, (0, -1, 0), texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    s.mesh.make()


# West wall (near door & front): framed band posters + hours + the one joke note (clear of paint shelf!)
hang(X0 + 0.005, 1.85, F + 1.80, 0, POSTERS[2], 0.62, 0.92, 'wp1', frame=True)
hang(X0 + 0.005, 2.72, F + 1.85, 0, POSTERS[4], 0.62, 0.92, 'wp2', frame=True, tilt=-1.5)
hang(X0 + 0.005, 3.55, F + 1.72, 0, HOURS_T, 0.42, 0.42, 'hours')
hang(X0 + 0.005, 3.62, F + 2.38, 0, NOTE_T, 0.56, 0.28, 'dave_note', tilt=2.0)

# East wall (behind counter & rack): rates chalkboard, calendar, framed band posters (zero overlap!)
hang(X1 - 0.005, 2.95, F + 2.25, 180, RATES_T, 1.56, 0.78, 'rates')
hang(X1 - 0.005, 1.55, F + 1.75, 180, POSTERS[0], 0.62, 0.92, 'ep1', frame=True)
hang(X1 - 0.005, 4.35, F + 1.75, 180, CAL_T, 0.50, 0.50, 'cal')
hang(X1 - 0.005, 7.60, F + 1.90, 180, POSTERS[3], 0.62, 0.92, 'ep2', frame=True, tilt=1.5)

# North wall: framed band poster above leaned screens + SF neighborhood map
hang(-9.95, Y1 - 0.005, F + 2.15, 270, POSTERS[5], 0.72, 1.08, 'np1', frame=True)
sets.picture(p, (-5.10, Y1, F), 270, image=pictures.state_map((-2900, -1000), (-1300, 1200), (512, 384)),
             width=1.08, height=0.80, z=1.92, mount=0.03, frame=CHARCOAL)

# Doormat inside front door
mats = sets.Set(p, 'doormat', (0, 0, 0), 270, 50)
mats.mesh.face([(DOOR_C - 0.50, 0.64, F + 0.006), (DOOR_C + 0.50, 0.64, F + 0.006),
                (DOOR_C + 0.50, 1.38, F + 0.006), (DOOR_C - 0.50, 1.38, F + 0.006)],
               (0, 0, 1), MAT_T, fit=True)
mats.mesh.make()

# 6 Green Enamel Industrial Dish Lamps hanging on rods from the high 4.20 m ceiling (NOT kb_lightshade!)
sets.ceiling_lamps(p, (-7.65, 5.00, F), 270, C - F, rows=2, columns=3, spacing=(2.60, 3.60),
                   style='dish', colour=(255, 238, 200), seed=60)

# ---------------------------------------------------------------------------------------------------- people (3 SF locals)
CLERK = (-3.88, 3.30)
PAY = (-5.72, 3.30)
# Customer walk nodes: sidewalk -> door -> clear window aisle / straight north aisle -> counter
NODES = [
    (DOOR_C, -1.55),     # 1 outside on sidewalk
    (DOOR_C, 1.25),      # 2 just inside door
    (-10.35, 1.65),      # 3 front aisle turn
    (-10.35, 3.00),      # 4 west aisle south
    (-10.35, 6.45),      # 5 north-west aisle (near radio & shelves!)
    (-6.05, 6.45),       # 6 north-center aisle
    (-5.72, 3.30),       # 7 pay spot before counter
    (-5.95, 1.65),       # 8 front window aisle east (clear of print table 1!)
]
LINKS = '1-2,2-3,3-4,4-5,5-6,6-7,3-8,8-7'
EXITS = [(-22.5, -1.65), (-24.5, -4.50)]   # both down the west sidewalk behind pier/neighbor, out of sight from inside!
SPOTS = [(7, 0), (8, 0), (5, 180), (6, 90)]
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
turn = lambda h: (h + ANGLE) % 360


def node(x, y):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, F + 1.0))


box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, C + 0.2))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
# Note: NO Audio= line because music.add plays Radio X!
p.ini = '''[Indoor.PosterPrintSF]
Box=%s
Rotation=%.4f
Sky=4
Windows=1

[Shop.PosterPrintSF]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=22,48
Clerk=101, %.2f,%.2f,%.2f, %.0f
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %.0f
''' % (box, ANGLE % 360, node(-7.65, 5.00), *local(*CLERK, F + 1.0), turn(180), node(*EXITS[0]), node(*EXITS[1]),
       '\n'.join('Node%d=%s' % (i + 1, node(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %.0f' % (i + 1, n, turn(h)) for i, (n, h) in enumerate(SPOTS)), turn(0))

CROWD = [
    (198, (TBL_X, TBL_Y - 0.72 + 0.50), 0, 'PED, SEAT_idle'),         # artist sitting at south chair facing NORTH (+y) at table
    (180, (-9.25, 5.20), 270, 'COP_AMBIENT, Copbrowse_loop'),         # musician browsing print table 2 (facing EAST +x, clear of aisle!)
]
p.ini += '\n[Crowd.PosterPrintSF]\nRadius=45\nCenter=%s\n' % node(-7.65, 5.00) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %.0f\nPed%dAnim=%s\n' % (i + 1, model, *local(*at, F + 1.0), turn(heading), i + 1, anim)
    for i, (model, at, heading, anim) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------- openings & goals
p.street = local(DOOR_C, -2.50, GROUND_Z + 0.4)
p.opening((DOOR_X0, 0.234, F), (DOOR_X1, Y0, DOOR_TOP), axis=1)
for x0, x1 in (WIN_L, WIN_R):
    p.opening((x0, WIN_BAY_Y, WIN_SILL), (x1, Y0, WIN_HEAD), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (DOOR_C, 1.35),
    'order counter': PAY,
    'behind counter': CLERK,
    'print table 1': (-9.50, 3.00),
    'print table 2': (-9.50, 5.20),
    'radio shelf': (-10.85, 6.00),
    'washout sink': (-7.85, 7.80),
    'drafting table': (-4.85, 6.55),
    'drying rack': (-4.85, 5.65),
    'window aisle': (-7.50, 1.45),
}.items()}

EYES = [local(*q) for q in (
    (DOOR_C, 1.35, F + 1.65), (-9.60, 3.00, F + 1.65), (-9.60, 5.50, F + 1.65),
    (-7.85, 7.20, F + 1.65), (-5.80, 6.40, F + 1.65), (-5.80, 3.20, F + 1.65),
    (-7.60, 1.50, F + 1.65), (-3.88, 3.20, F + 1.65), (-5.80, 4.40, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((-7.8, -11.5, GROUND_Z + 2.3), (-7.8, 0.3, GROUND_Z + 2.2), (1280, 800), 62)
    front.save(os.path.join(folder, 'front.png'))
    above = look((-7.65, 4.95, 13.5), (-7.65, 4.98, F), (1280, 800), 50, cut=B.position[2] + C + 0.05)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((-11.35, 1.45, F + 1.72), (-5.40, 5.20, F + 1.45), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((-3.85, 7.65, F + 1.76), (-9.10, 2.75, F + 1.32), (1280, 800), 82)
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
