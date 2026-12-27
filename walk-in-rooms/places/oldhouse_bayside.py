"""Captain Halvorsen's House in Bayside: the south parlor and chart room of preshoosbig01_sfn01.

A lived-in 1992 retired sea captain's home overlooking San Fierro Bay:
- Vintage sage-and-cream patterned damask wallpaper from a dark mahogany skirting board up to a moulded picture rail,
  warm cream frieze, moulded plaster ceiling with a stepped cove cornice, coffered frame and ornate plaster ceiling rose.
- Dark walnut herringbone parquet floor with a rich burgundy-navy-gold woven Oriental carpet centered in the parlor
  and a matching hall runner at the front door.
- Carved mahogany fireplace with marble hearth, brick firebox, glowing logs, iron grate, brass fender and fire tools,
  positioned directly beneath the real exterior chimney stack on the south wall, crowned by a wooden ship's wheel.
- Heavy antique mahogany furniture: tufted brown leather sofa and armchair, floral wingback armchair, rocking chair,
  mahogany chart/dining table with hoop-back chairs, tall bookcase packed with leather books, grand sideboard displaying
  a hand-built rigged wooden schooner model, antique grandfather clock, brass-bound sea chest, and low console bench.
- Two tall brass-and-mahogany standard lamps with pleated drum shades and a five-arm brass chandelier hanging from the
  ceiling rose.
- Gallery wall of real vintage sepia photos of Bayside (harbor, lighthouse, street), a framed nautical map of north
  San Fierro Bay, hanging life preserver ring, brass barometer, ship's clock, spyglass, ship-in-a-bottle, coiled rope,
  and one small brass fish trophy joke.
- Real swinging mahogany-and-glass front door (portal) and five real cut multi-pane windows with floor-length burgundy
  drapes flanking (never crossing) the glass.
- Three Bayside locals moving through the house and out to the street on day plans via life.Home.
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

p = Place('OldHouseBayside', 'preshoosbig01_sfn01', (-2588, 2304), 101800, shared=True)
B = p.building


def local(*q):
    return p.world(q)[0]


# Frame of preshoosbig01_sfn01 (south front unit, ground floor):
# Outer porch floor z = -5.219; outer +x wall has slight ~0.43 deg skew (4.719 at y=-11.84 to 4.633 at y=-0.61).
# Terrain slopes up westward: -6.18 at front (x=4.5) to -5.70 at x=-2.6 -> floor F=-5.20 is 0.50 to 0.98 m above all ground.
F = -5.20
H = -2.20                        # 3.00 m tall parlor ceiling (ground floor wall ends at -2.18)
X0, X1 = -2.60, 4.46             # depth 7.06 m (west interior partition to east front inner face)
Y0, Y1 = -11.65, -0.50           # length 11.15 m (south outer wall inner face to north interior partition)

# Exact measured painted door and windows from preshoosbig01_sfn01:
DOOR_RAW = (-4.430, -2.875, -5.219, -2.352)
DOOR_C = -3.652
DOOR_OPEN = (DOOR_C - 0.445, DOOR_C + 0.445, F + 2.07)   # 0.89 x 2.07 clear opening for 0.95 x 2.10 portal door

# East front wall (+x) windows:
EAST_WINDOWS = [
    (-10.355, -8.842, -4.518, -2.376),   # Front W1
    (-8.041, -6.483, -4.517, -2.376),    # Front W2
    (-2.249, -0.781, -4.497, -2.425),    # Porch W2
]
# South side wall (-y) windows:
SOUTH_WINDOWS = [
    (-0.440, 0.997, -4.570, -2.408),     # South W1
    (1.758, 3.238, -4.570, -2.408),      # South W2
]

# Outer wall faces for window glass and frames (accounting for slight ~0.43 deg mesh skew):
EAST_WINDOWS_X = [4.62, 4.60, 4.56]   # Front W1, Front W2, Porch W2
EAST_WINDOWS_OUT = [4.70, 4.68, 4.64]
SOUTH_GLASS_Y = -11.79
SOUTH_OUT_Y = -11.88

# ---------------------------------------------------------------------------------------------------- colours & fonts
MAHOG = (76, 40, 26)
MAHOG_L = (108, 60, 38)
WALNUT = (58, 36, 24)
BRASS = (196, 158, 74)
BRASS_D = (138, 108, 46)
IRON = (42, 42, 46)
CREAM = (238, 230, 210)
FRIEZE_C = (234, 224, 200)
PLASTER_C = (242, 236, 220)
MARBLE_C = (54, 52, 50)
BURGUNDY = (112, 32, 36)
NAVY = (28, 42, 66)
GOLD = (194, 158, 86)
SAGE_DARK = (72, 92, 82)
WHITE_TRIM = (224, 218, 204)
WIN_WOOD = (72, 44, 30)
PAINT = sets.WHITE
STEEL = sets.STEEL
WOOD = sets.WOOD


def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


# ---------------------------------------------------------------------------------------------------- bespoke textures
# 1) Dark walnut herringbone parquet floor (256x256 seamless)
def make_herringbone():
    sz = 256
    rng = np.random.RandomState(101)
    arr = np.zeros((sz, sz, 3), float)
    plank_w, plank_l = 16, 48
    # Draw crisp diagonal herringbone blocks tiling cleanly
    im = Image.new('RGB', (sz, sz), (56, 36, 22))
    d = ImageDraw.Draw(im)
    # Build diagonal herringbone grid on a padded canvas and crop seamless 256x256 center?
    # Simpler exact seamless herringbone: 4x4 repeating stepped chevrons in 256x256 (step = 64 px)
    step = 32
    for row in range(-2, 12):
        for col in range(-2, 12):
            bx = col * step * 2 + (row % 2) * step
            by = row * step
            for horiz in (True, False):
                tone = rng.uniform(-14, 14)
                base = (int(np.clip(82 + tone, 50, 118)),
                        int(np.clip(52 + tone * 0.72, 30, 82)),
                        int(np.clip(32 + tone * 0.50, 18, 54)))
                if horiz:
                    poly = [(bx, by), (bx + step, by - step), (bx + step * 1.5, by - step * 0.5), (bx + step * 0.5, by + step * 0.5)]
                else:
                    px, py = bx + step, by - step
                    poly = [(px, py), (px + step, py + step), (px + step * 0.5, py + step * 1.5), (px - step * 0.5, py + step * 0.5)]
                pts = [(int(x), int(y)) for x, y in poly]
                d.polygon(pts, fill=base, outline=(34, 21, 13))
    arr = np.asarray(im, float)
    # Subtle wood grain streaks + wear
    grain = rng.normal(0, 4.5, (sz, sz, 1))
    arr = np.clip(arr + grain, 0, 255).astype(np.uint8)
    return p.texture('oh_herring', Image.fromarray(arr), plain=True)


# 2) Patterned vintage sage-slate & antique-cream damask/stripe wallpaper (256x256 seamless)
def make_wallpaper():
    sz = 256
    rng = np.random.RandomState(102)
    im = Image.new('RGB', (sz, sz), (168, 174, 158))
    d = ImageDraw.Draw(im)
    # Vertical satin stripes (classic 1890s/early 1900s parlor wallpaper)
    for x in range(0, sz, 64):
        d.rectangle((x, 0, x + 31, sz), fill=(116, 134, 120))      # muted sea-sage wide stripe
        d.rectangle((x + 31, 0, x + 33, sz), fill=(192, 172, 124)) # thin antique gold pinstripe
        d.rectangle((x + 62, 0, x + 63, sz), fill=(192, 172, 124))
        d.rectangle((x + 46, 0, x + 48, sz), fill=(154, 162, 146)) # delicate inner stripe
    # Repeating floral-damask diamond motifs inside each sage band
    for x in range(16, sz, 64):
        for y in range(32, sz, 64):
            # outer diamond
            d.polygon([(x, y - 20), (x + 11, y), (x, y + 20), (x - 11, y)], fill=(138, 154, 138))
            d.polygon([(x, y - 13), (x + 6, y), (x, y + 13), (x - 6, y)], fill=(196, 184, 148))
            # four tiny leaf petals
            for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8)):
                d.ellipse((x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3), fill=(156, 166, 146))
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(108, 124, 110))
    # Subtle tiny sprigs in cream bands
    for x in range(48, sz, 64):
        for y in range(0, sz, 64):
            d.ellipse((x - 3, y + 12, x + 3, y + 20), fill=(140, 152, 136))
            d.polygon([(x, y + 6), (x + 4, y + 12), (x, y + 14), (x - 4, y + 12)], fill=(184, 164, 118))
            d.ellipse((x - 2, y + 44, x + 2, y + 50), fill=(144, 156, 140))
    arr = np.asarray(im, float) + rng.normal(0, 4.0, (sz, sz, 1))
    # Slight age patina so it feels lived-in (1992), never crisp digital print
    arr *= 0.94
    return p.texture('oh_paper', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 3) Rich warm plaster texture for ceiling and frieze
def make_plaster():
    rng = np.random.RandomState(103)
    base = rng.normal(232, 3.8, (128, 128, 1)).repeat(3, 2)
    base[:, :, 0] += 4
    base[:, :, 2] -= 6
    return p.texture('oh_plaster', Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)), plain=True)


# 4) Rich burgundy-navy-gold Oriental / Persian parlor carpet (512x384, crisp borders + medallion + fringe)
def make_carpet(name, size=(512, 384), seed=104):
    w, h = size
    im = Image.new('RGB', size, (118, 34, 34))
    d = ImageDraw.Draw(im)
    # Outer cream/gold guard border & navy main border
    d.rectangle((0, 0, w - 1, h - 1), outline=(42, 46, 62), width=10)
    d.rectangle((10, 10, w - 11, h - 11), outline=(196, 168, 110), width=6)
    d.rectangle((18, 18, w - 19, h - 19), fill=(26, 38, 62))
    # Border floral rosettes
    step = 28
    for x in range(36, w - 30, step):
        for y in (36, h - 36):
            d.polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill=(158, 56, 48))
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(214, 184, 116))
    for y in range(60, h - 55, step):
        for x in (36, w - 36):
            d.polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill=(158, 56, 48))
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(214, 184, 116))
    # Inner field cream-gold pinstripe + deep crimson field
    d.rectangle((54, 54, w - 55, h - 55), fill=(118, 34, 34), outline=(204, 174, 112), width=5)
    d.rectangle((64, 64, w - 65, h - 65), outline=(42, 46, 62), width=3)
    # Corner spandrels
    for cx, cy in ((66, 66), (w - 67, 66), (66, h - 67), (w - 67, h - 67)):
        sx = 1 if cx < w / 2 else -1
        sy = 1 if cy < h / 2 else -1
        d.polygon([(cx, cy), (cx + sx * 68, cy), (cx, cy + sy * 56)], fill=(28, 42, 66), outline=(204, 174, 112))
        d.ellipse((cx + sx * 16 - 8, cy + sy * 14 - 8, cx + sx * 16 + 8, cy + sy * 14 + 8), fill=(196, 160, 92))
    # Central stepped medallion
    mx, my = w // 2, h // 2
    d.polygon([(mx, my - 88), (mx + 128, my), (mx, my + 88), (mx - 128, my)], fill=(28, 42, 66), outline=(212, 182, 114))
    d.polygon([(mx, my - 66), (mx + 96, my), (mx, my + 66), (mx - 96, my)], fill=(194, 166, 112), outline=(88, 28, 28))
    d.polygon([(mx, my - 46), (mx + 64, my), (mx, my + 46), (mx - 64, my)], fill=(118, 34, 34), outline=(228, 206, 154))
    d.polygon([(mx, my - 24), (mx + 34, my), (mx, my + 24), (mx - 34, my)], fill=(28, 42, 66), outline=(214, 184, 116))
    d.ellipse((mx - 12, my - 12, mx + 12, my + 12), fill=(214, 184, 116))
    # Pendants on long axis
    for sx in (-1, 1):
        px = mx + sx * 150
        d.polygon([(px, my - 16), (px + sx * 22, my), (px, my + 16), (px - sx * 10, my)], fill=(28, 42, 66), outline=(204, 174, 112))
        d.ellipse((px - 5, my - 5, px + 5, my + 5), fill=(204, 174, 112))
    # Subtle woven wool texture (clean, NOT dirt!)
    rng = np.random.RandomState(seed)
    arr = np.asarray(im, float)
    warp = (np.arange(w) % 2)[None, :, None] * 6.0 - 3.0
    weft = (np.arange(h) % 2)[:, None, None] * 5.0 - 2.5
    arr += warp + weft + rng.normal(0, 5.0, (h, w, 1))
    return p.texture(name, Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 5) Vintage brick for the fireplace firebox
def make_firebrick():
    im = Image.new('RGB', (128, 128), (64, 58, 54))
    d = ImageDraw.Draw(im)
    rng = np.random.RandomState(105)
    for row in range(8):
        y0 = row * 16
        off = 16 if row % 2 else 0
        for col in range(-1, 5):
            x0 = col * 32 + off
            c = (int(92 + rng.randint(-14, 14)), int(48 + rng.randint(-10, 10)), int(38 + rng.randint(-8, 8)))
            d.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 14), fill=c)
    arr = np.asarray(im, float) + rng.normal(0, 5, (128, 128, 1))
    return p.texture('oh_brick', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 6) Subtle burgundy velvet drape fabric texture
def make_drape_tex():
    rng = np.random.RandomState(106)
    x = np.linspace(0, 8 * math.pi, 128)[None, :]
    fold = 0.84 + 0.16 * np.sin(x)
    arr = np.zeros((128, 128, 3), float)
    arr[:, :] = (116, 36, 38)
    arr *= fold[:, :, None]
    arr += rng.normal(0, 3.0, (128, 128, 1))
    return p.texture('oh_drape', Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), plain=True)


# 7) Ship's clock / barometer dial, compass rose, knot board, nautical chart, and postcard note
def make_dial(name, title='BAYSIDE', sub='1898'):
    im = Image.new('RGB', (256, 256), (238, 228, 202))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 250, 250), fill=(240, 232, 206), outline=BRASS_D, width=10)
    d.ellipse((24, 24, 232, 232), outline=(42, 34, 28), width=3)
    for i in range(60):
        a = math.radians(i * 6 - 90)
        r0 = 92 if i % 5 == 0 else 99
        d.line((128 + r0 * math.cos(a), 128 + r0 * math.sin(a), 128 + 105 * math.cos(a), 128 + 105 * math.sin(a)),
               fill=(36, 30, 26), width=4 if i % 5 == 0 else 1)
    romans = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i, txt in enumerate(romans):
        a = math.radians(i * 30 - 90)
        d.text((128 + 75 * math.cos(a), 128 + 75 * math.sin(a)), txt, font=font(18, 'georgiab'), fill=(36, 30, 26), anchor='mm')
    d.text((128, 92), title, font=font(14, 'georgiab'), fill=NAVY, anchor='mm')
    d.text((128, 166), sub, font=font(13, 'georgia'), fill=(90, 74, 52), anchor='mm')
    # Clock hands (set to 4:15)
    d.line((128, 128, 168, 148), fill=(28, 24, 20), width=7)
    d.line((128, 128, 198, 126), fill=(28, 24, 20), width=4)
    d.ellipse((120, 120, 136, 136), fill=BRASS_D)
    return p.texture(name, im)


def make_barometer():
    im = Image.new('RGB', (256, 256), (236, 226, 198))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 250, 250), fill=(240, 232, 206), outline=BRASS_D, width=10)
    d.ellipse((24, 24, 232, 232), outline=(42, 34, 28), width=2)
    for label, ang in [('STORMY', -135), ('RAIN', -90), ('CHANGE', -45), ('FAIR', 0), ('VERY DRY', 45)]:
        a = math.radians(ang - 90)
        d.text((128 + 72 * math.cos(a), 128 + 72 * math.sin(a)), label, font=font(13, 'arialbd'), fill=(36, 30, 26), anchor='mm')
    for i in range(25):
        a = math.radians(-145 + i * 9 - 90)
        d.line((128 + 90 * math.cos(a), 128 + 90 * math.sin(a), 128 + 102 * math.cos(a), 128 + 102 * math.sin(a)), fill=(36, 30, 26), width=2)
    d.text((128, 178), 'BAROMETER', font=font(14, 'georgiab'), fill=NAVY, anchor='mm')
    # Needle pointing to FAIR
    d.line((128, 128, 132, 42), fill=(112, 28, 28), width=5)
    d.ellipse((118, 118, 138, 138), fill=BRASS_D)
    return p.texture('oh_barom', im)


def make_compass_print():
    im = Image.new('RGB', (256, 256), (232, 220, 192))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 245, 245), outline=NAVY, width=4)
    d.rectangle((18, 18, 237, 237), outline=GOLD, width=2)
    d.ellipse((46, 46, 210, 210), outline=NAVY, width=3)
    d.ellipse((56, 56, 200, 200), outline=(120, 102, 74), width=1)
    for ang, r, col in ((0, 74, NAVY), (90, 74, NAVY), (180, 74, NAVY), (270, 74, NAVY),
                        (45, 52, BURGUNDY), (135, 52, BURGUNDY), (225, 52, BURGUNDY), (315, 52, BURGUNDY)):
        a = math.radians(ang - 90)
        al, ar = a - 0.19, a + 0.19
        d.polygon([(128, 128), (128 + 20 * math.cos(al), 128 + 20 * math.sin(al)),
                   (128 + r * math.cos(a), 128 + r * math.sin(a))], fill=col)
        d.polygon([(128, 128), (128 + r * math.cos(a), 128 + r * math.sin(a)),
                   (128 + 20 * math.cos(ar), 128 + 20 * math.sin(ar))], fill=(214, 196, 154), outline=col)
    for txt, ax, ay in (('N', 128, 30), ('S', 128, 226), ('E', 226, 128), ('W', 30, 128)):
        d.text((ax, ay), txt, font=font(20, 'georgiab'), fill=NAVY, anchor='mm')
    return p.texture('oh_compass', im)


def make_knot_board():
    im = Image.new('RGB', (512, 256), (36, 52, 74))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 503, 247), outline=GOLD, width=5)
    d.text((256, 34), 'MARINER KNOTS', font=font(22, 'georgiab'), fill=CREAM, anchor='mm')
    d.line((64, 52, 448, 52), fill=GOLD, width=2)
    rope = (212, 186, 138)
    for i, label in enumerate(['BOWLINE', 'CLOVE HITCH', 'FIGURE EIGHT', 'REEF KNOT', 'SHEET BEND', 'CLEAT HITCH']):
        cx = 96 + (i % 3) * 160
        cy = 104 + (i // 3) * 86
        d.ellipse((cx - 32, cy - 22, cx + 32, cy + 22), outline=rope, width=6)
        d.line((cx - 38, cy - 10, cx + 38, cy + 10), fill=rope, width=5)
        d.line((cx - 20, cy + 20, cx + 20, cy - 20), fill=(176, 148, 102), width=4)
        d.text((cx, cy + 36), label, font=font(12, 'arialbd'), fill=CREAM, anchor='mm')
    return p.texture('oh_knots', im)


def make_lifebuoy_tex():
    im = Image.new('RGB', (256, 256), (236, 232, 222))
    d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((0, i * 64 + 14, 255, i * 64 + 50), fill=(156, 40, 36))
    return p.texture('oh_buoy', im, plain=True)


def make_logbook():
    im = Image.new('RGB', (256, 256), (236, 228, 206))
    d = ImageDraw.Draw(im)
    d.line((128, 0, 128, 255), fill=(150, 132, 102), width=4)
    d.text((64, 24), 'SHIP LOG', font=font(15, 'georgiab'), fill=NAVY, anchor='mm')
    d.text((192, 24), 'OCTOBER 1992', font=font(12, 'georgia'), fill=(72, 58, 42), anchor='mm')
    for y in range(48, 236, 18):
        d.line((16, y, 114, y), fill=(120, 110, 96), width=1)
        d.line((142, y, 240, y), fill=(120, 110, 96), width=1)
        if y < 185:
            d.line((20, y - 4, 98, y - 4), fill=(52, 58, 72), width=2)
            d.line((146, y - 4, 218, y - 4), fill=(52, 58, 72), width=2)
    return p.texture('oh_logbook', im)


def make_joke_plaque():
    im = Image.new('RGB', (256, 128), (62, 34, 22))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 247, 119), fill=BRASS, outline=BRASS_D, width=4)
    d.text((128, 46), 'CAUGHT IN \'84', font=font(20, 'georgiab'), fill=(38, 26, 16), anchor='mm')
    d.text((128, 84), 'DEFINITELY 6 FEET LONG', font=font(15, 'arialbd'), fill=(54, 34, 20), anchor='mm')
    return p.texture('oh_trophy', im)


def make_ship_painting():
    """Rich moody oil-painting style clipper ship at sunset over choppy sea."""
    w, h = 512, 256
    im = Image.new('RGB', (w, h), (42, 62, 86))
    d = ImageDraw.Draw(im)
    for y in range(156):
        t = y / 156.0
        r = int(48 + 148 * t ** 1.4)
        g = int(68 + 112 * t ** 1.6)
        b = int(98 + 44 * (1 - abs(t - 0.5)))
        d.line((0, y, w, y), fill=(min(255, r), min(255, g), min(255, b)))
    d.ellipse((340, 82, 400, 142), fill=(242, 206, 134))
    for y in range(156, h):
        t = (y - 156) / (h - 156)
        d.line((0, y, w, y), fill=(int(32 - 12 * t), int(58 - 18 * t), int(78 - 16 * t)))
        if y % 6 == 0:
            sx = int(24 * math.sin(y * 0.4))
            d.line((270 + sx, y, 420 - sx, y), fill=(168, 138, 96), width=1)
    # Distant headland
    d.polygon([(0, 156), (0, 132), (62, 124), (124, 140), (170, 156)], fill=(44, 48, 56))
    # Clipper ship silhouette + cream sails
    d.polygon([(148, 162), (312, 160), (294, 174), (162, 174)], fill=(36, 24, 18))
    d.line((312, 160, 352, 142), fill=(36, 24, 18), width=3)  # bowsprit
    for mx, mh in ((198, 72), (252, 54), (290, 84)):
        d.line((mx, 160, mx, mh), fill=(40, 28, 20), width=3)
        for sy, sw in ((mh + 14, 24), (mh + 34, 30), (mh + 54, 32)):
            if sy < 152:
                d.polygon([(mx - sw // 2, sy), (mx + sw // 2, sy - 2), (mx + sw // 2 + 5, sy + 16), (mx - sw // 2 + 2, sy + 15)],
                          fill=(232, 220, 194), outline=(146, 126, 98))
    rng = np.random.RandomState(109)
    arr = np.clip(np.asarray(im, float) + rng.normal(0, 4, (h, w, 1)), 0, 255).astype(np.uint8)
    return p.texture('oh_shipart', Image.fromarray(arr))


HERRING_T = make_herringbone()
PAPER_T = make_wallpaper()
PLASTER_T = make_plaster()
CARPET_T = make_carpet('oh_carpet', (512, 512), seed=104)
RUNNER_T = make_carpet('oh_runner', (512, 256), seed=107)
BRICK_T = make_firebrick()
DRAPE_T = make_drape_tex()
CLOCK_T = make_dial('oh_clock', 'BAYSIDE', '1898')
BAROM_T = make_barometer()
COMPASS_T = make_compass_print()
KNOTS_T = make_knot_board()
BUOY_T = make_lifebuoy_tex()
LOGBOOK_T = make_logbook()
TROPHY_T = make_joke_plaque()
SHIPART_T = make_ship_painting()

# Real vintage photos taken from the Bayside game world (powers of two!)
PHOTO_HARBOR = p.texture('oh_ph_hbr', pictures.photo(local(18, -12, -3), local(80, 15, -6), (256, 256), old=True, fov=62))
PHOTO_LIGHT = p.texture('oh_ph_lt', pictures.photo((-2415, 2258, 18), (-2381, 2216, 20), (256, 256), old=True, fov=55))
PHOTO_STREET = p.texture('oh_ph_str', pictures.photo((-2552, 2322, 9), (-2588, 2304, 10), (256, 256), old=True, fov=60))
PHOTO_TOWN = p.texture('oh_ph_twn', pictures.photo((-2462, 2368, 14), (-2520, 2310, 8), (256, 256), old=True, fov=64))
MAP_BAYSIDE = p.texture('oh_baymap', pictures.state_map((-2950, 1750), (-1950, 2750), (512, 512)))

# ---------------------------------------------------------------------------------------------------- room shell
shell = sets.Set(p, 'walls', (0, 0, 0), 270, 0)
m = shell.mesh


def flat(x0, y0, x1, y1, z, up, texture, tile_sz, light=1.0, colour=(255, 255, 255)):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
           (0, 0, 1 if up else -1), texture, colour, tile_sz, light=light)


def wall(axis, at, a0, a1, facing, holes=()):
    """Patterned wallpaper from skirting (F) to picture rail (F+2.42), warm cream frieze above to H."""
    rail_z = F + 2.42
    bands = (
        (F, rail_z, PAPER_T, 1.35, (242, 238, 228)),
        (rail_z, H, PLASTER_T, 1.4, FRIEZE_C),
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
    # Dark mahogany skirting (0.16 m), picture rail (at 2.42 m), and stepped plaster cornice (top 0.14 m)
    trims = (
        (F, F + 0.16, WOOD, MAHOG, 0.028),
        (rail_z - 0.035, rail_z + 0.035, WOOD, MAHOG_L, 0.030),
        (H - 0.14, H - 0.07, PLASTER_T, (226, 218, 200), 0.045),
        (H - 0.07, H, PLASTER_T, PLASTER_C, 0.085),
    )
    for z0, z1, tex, col, thick in trims:
        for u0, u1 in zip(cuts, cuts[1:]):
            if not any(h[0] <= u0 + 1e-6 and h[1] >= u1 - 1e-6 and h[2] < (z0 + z1) / 2 < h[3] for h in holes):
                v0, v1 = sorted((at, at + thick * facing))
                low, high = ((v0, u0, z0), (v1, u1, z1)) if axis == 0 else ((u0, v0, z0), (u1, v1, z1))
                m.box(low, high, tex, col)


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


# Dark walnut herringbone parquet floor + doorway threshold extending seamlessly to porch (1.9 cm above -5.219)
flat(X0, Y0, X1, Y1, F, True, HERRING_T, 1.35)
flat(X1, DOOR_RAW[0], 4.65, DOOR_RAW[1], F, True, HERRING_T, 1.35)

# Warm plaster ceiling + moulded coffered ceiling beam frame + plaster ceiling rose over center carpet
flat(X0, Y0, X1, Y1, H, False, PLASTER_T, 1.6, light=1.08, colour=PLASTER_C)
m.solid((X0 - 0.14, Y0 - 0.16, F - 0.18), (X1 + 0.24, Y1 + 0.14, F))
# Stepped perimeter ceiling moulding band + center cross divider framing parlor vs chart zone
for (x0, y0, x1, y1, z0) in [
    (X0 + 0.50, -11.15, X1 - 0.50, -11.01, H - 0.06),
    (X0 + 0.50, -5.68, X1 - 0.50, -5.54, H - 0.06),
    (X0 + 0.50, -1.04, X1 - 0.50, -0.90, H - 0.06),
    (X0 + 0.50, -11.15, X0 + 0.64, -0.90, H - 0.06),
    (X1 - 0.64, -11.15, X1 - 0.50, -0.90, H - 0.06),
    # Inner stepped bead around parlor ceiling
    (X0 + 0.58, -11.07, X1 - 0.58, -10.97, H - 0.09),
    (X0 + 0.58, -5.72, X1 - 0.58, -5.62, H - 0.09),
]:
    m.box((x0, y0, z0), (x1, y1, H), PLASTER_T, (212, 204, 186))

# Ornate concentric plaster ceiling rose centered over the parlor carpet (x = 0.25, y = -8.40)
ROSE_X, ROSE_Y = 0.25, -8.40
for rad, dz, col in ((0.52, 0.028, (216, 208, 190)), (0.40, 0.056, PLASTER_C), (0.28, 0.082, (212, 204, 186)), (0.14, 0.112, PLASTER_C)):
    m.rod((ROSE_X, ROSE_Y, H - dz), (ROSE_X, ROSE_Y, H), rad, PLASTER_T, col, sides=12)

# Real carpets laid flat on the herringbone floor (with subtle cream fringe strips along both ends)
def lay_carpet(cx, cy, wx, wy, tex, fringe_axis=0):
    z = F + 0.008
    m.face([(cx - wx / 2, cy - wy / 2, z), (cx + wx / 2, cy - wy / 2, z),
            (cx + wx / 2, cy + wy / 2, z), (cx - wx / 2, cy + wy / 2, z)],
           (0, 0, 1), tex, fit=True)
    # Pale woven fringe bands
    if fringe_axis == 0:
        for sx in (-1, 1):
            fx = cx + sx * (wx / 2 + 0.03)
            m.face([(fx - 0.03, cy - wy / 2, z - 0.001), (fx + 0.03, cy - wy / 2, z - 0.001),
                    (fx + 0.03, cy + wy / 2, z - 0.001), (fx - 0.03, cy + wy / 2, z - 0.001)],
                   (0, 0, 1), PLASTER_T, (214, 202, 178))
    else:
        for sy in (-1, 1):
            fy = cy + sy * (wy / 2 + 0.03)
            m.face([(cx - wx / 2, fy - 0.03, z - 0.001), (cx + wx / 2, fy - 0.03, z - 0.001),
                    (cx + wx / 2, fy + 0.03, z - 0.001), (cx - wx / 2, fy + 0.03, z - 0.001)],
                   (0, 0, 1), PLASTER_T, (214, 202, 178))

lay_carpet(ROSE_X, ROSE_Y, 4.10, 3.00, CARPET_T, fringe_axis=0)
lay_carpet(3.55, DOOR_C, 1.50, 0.96, RUNNER_T, fringe_axis=0)

# Walls with exact holes
east_holes = [(DOOR_OPEN[0], DOOR_OPEN[1], F, DOOR_OPEN[2])] + [(a, b, z0, z1) for a, b, z0, z1 in EAST_WINDOWS]
south_holes = [(a, b, z0, z1) for a, b, z0, z1 in SOUTH_WINDOWS]
wall(0, X1, Y0, Y1, -1, east_holes)
wall(1, Y0, X0, X1, 1, south_holes)
wall(0, X0, Y0, Y1, 1)
wall(1, Y1, X0, X1, -1)
solid_wall(0, X1, Y0, Y1, 1, east_holes)
solid_wall(1, Y0, X0, X1, -1, south_holes)
solid_wall(0, X0, Y0, Y1, -1)
solid_wall(1, Y1, X0, X1, 1)
m.make()

# ---------------------------------------------------------------------------------------------------- windows, drapes & door
sets.glass(p)
frames = sets.Set(p, 'windows', (0, 0, 0), 270, 0)
glass = sets.Set(p, 'panes', (0, 0, 0), 270, 0)


def build_window(axis, a0, a1, z0, z1, pane_at, inner, facing_in):
    """Multi-pane brown mahogany sash window matching preshoosbig01_sfn01, with carved sill and flanking drapes."""
    def box(u0, u1, w0, w1, deep=0.04, at=pane_at, col=WIN_WOOD, tex=WOOD):
        low, high = [0, 0, w0], [0, 0, w1]
        low[axis], high[axis] = at - deep, at + deep
        low[1 - axis], high[1 - axis] = u0, u1
        frames.mesh.box(low, high, tex, col)

    # Outer frame (wide and deep so zero slit appears against the slightly skewed outer wall)
    box(a0 - 0.025, a1 + 0.025, z0 - 0.025, z0 + 0.055, deep=0.09)
    box(a0 - 0.025, a1 + 0.025, z1 - 0.055, z1 + 0.025, deep=0.09)
    box(a0 - 0.025, a0 + 0.055, z0 - 0.025, z1 + 0.025, deep=0.09)
    box(a1 - 0.055, a1 + 0.025, z0 - 0.025, z1 + 0.025, deep=0.09)
    # Meeting rail + vertical muntin bars (matching 4x6 painted panes outside)
    zm = (z0 + z1) / 2
    box(a0, a1, zm - 0.024, zm + 0.024, deep=0.024)
    for k in (1, 2, 3):
        u = a0 + (a1 - a0) * k / 4.0
        box(u - 0.013, u + 0.013, z0 + 0.05, z1 - 0.05, deep=0.016)
    for k in (1, 2):
        zz = z0 + (zm - z0) * k / 3.0
        box(a0 + 0.05, a1 - 0.05, zz - 0.011, zz + 0.011, deep=0.012)
        zz = zm + (z1 - zm) * k / 3.0
        box(a0 + 0.05, a1 - 0.05, zz - 0.011, zz + 0.011, deep=0.012)

    # Clear glass pane
    pt = lambda u, z: (pane_at, u, z) if axis == 0 else (u, pane_at, z)
    q = [pt(a0 + 0.04, z0 + 0.04), pt(a1 - 0.04, z0 + 0.04), pt(a1 - 0.04, z1 - 0.04), pt(a0 + 0.04, z1 - 0.04)]
    normal = (-1, 0, 0) if axis == 0 else (0, 1, 0)
    glass.mesh.face(q, normal, 'a51_glass', (215, 224, 230), uv=[(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)])
    low, high = [0, 0, z0], [0, 0, z1]
    low[axis], high[axis] = pane_at - 0.02, pane_at + 0.02
    low[1 - axis], high[1 - axis] = a0, a1
    glass.mesh.solid(low, high)

    # Deep interior wooden windowsill
    low, high = [0, 0, z0 - 0.055], [0, 0, z0 + 0.01]
    low[axis], high[axis] = sorted((inner, inner + 0.08 * facing_in))
    low[1 - axis], high[1 - axis] = a0 - 0.06, a1 + 0.06
    frames.mesh.box(low, high, WOOD, MAHOG_L)

    # Interior curtain rod + brass finials (mounted above head)
    rod_at = inner + 0.08 * facing_in
    rz = z1 + 0.09
    r0, r1 = a0 - 0.28, a1 + 0.28
    if axis == 0:
        r0, r1 = max(r0, Y0 + 0.04), min(r1, Y1 - 0.04)
        frames.mesh.rod((rod_at, r0, rz), (rod_at, r1, rz), 0.016, WOOD, BRASS, sides=6)
        for ry in (r0, r1):
            frames.mesh.rod((rod_at, ry - 0.02, rz), (rod_at, ry + 0.02, rz), 0.028, WOOD, BRASS_D, sides=6)
    else:
        r0, r1 = max(r0, X0 + 0.04), min(r1, X1 - 0.04)
        frames.mesh.rod((r0, rod_at, rz), (r1, rod_at, rz), 0.016, WOOD, BRASS, sides=6)
        for rx in (r0, r1):
            frames.mesh.rod((rx - 0.02, rod_at, rz), (rx + 0.02, rod_at, rz), 0.028, WOOD, BRASS_D, sides=6)

    # Flanking pleated burgundy drapes (strictly OUTSIDE the window glass opening!)
    for side_u0, side_u1 in ((r0 + 0.02, a0 - 0.01), (a1 + 0.01, r1 - 0.02)):
        if side_u1 - side_u0 > 0.08:
            low, high = [0, 0, F + 0.02], [0, 0, rz - 0.01]
            low[axis], high[axis] = sorted((inner + 0.02 * facing_in, inner + 0.13 * facing_in))
            low[1 - axis], high[1 - axis] = side_u0, side_u1
            frames.mesh.box(low, high, DRAPE_T, (255, 255, 255))
            # Gold tie-back band
            low_t, high_t = list(low), list(high)
            low_t[2], high_t[2] = F + 0.92, F + 0.99
            low_t[axis] -= 0.008
            high_t[axis] += 0.008
            frames.mesh.box(low_t, high_t, WOOD, GOLD)


for (a0, a1, z0, z1), gx in zip(EAST_WINDOWS, EAST_WINDOWS_X):
    build_window(0, a0, a1, z0, z1, gx, X1, -1)
for a0, a1, z0, z1 in SOUTH_WINDOWS:
    build_window(1, a0, a1, z0, z1, SOUTH_GLASS_Y, Y0, 1)

# Classic dark-mahogany paneled front entry surround & transom framing our 0.89 x 2.07 portal door
# Inner recessed jambs sit 1.6 cm behind 4.664; proud outer casing trim sits 1.8 cm in front of 4.664!
frames.mesh.box((X1 + 0.02, DOOR_RAW[0] - 0.02, F - 0.03), (4.648, DOOR_OPEN[0], DOOR_RAW[3] + 0.02), WOOD, MAHOG, solid=True)
frames.mesh.box((X1 + 0.02, DOOR_OPEN[1], F - 0.03), (4.648, DOOR_RAW[1] + 0.02, DOOR_RAW[3] + 0.02), WOOD, MAHOG, solid=True)
frames.mesh.box((X1 + 0.02, DOOR_OPEN[0], DOOR_OPEN[2]), (4.648, DOOR_OPEN[1], DOOR_RAW[3] + 0.02), WOOD, MAHOG, solid=True)
# Subtle raised lighter mahogany sidelight/transom panels
frames.mesh.box((4.644, DOOR_RAW[0] + 0.04, F + 0.14), (4.656, DOOR_OPEN[0] - 0.04, DOOR_OPEN[2] - 0.08), WOOD, MAHOG_L)
frames.mesh.box((4.644, DOOR_OPEN[1] + 0.04, F + 0.14), (4.656, DOOR_RAW[1] - 0.04, DOOR_OPEN[2] - 0.08), WOOD, MAHOG_L)
frames.mesh.box((4.644, DOOR_OPEN[0] + 0.04, DOOR_OPEN[2] + 0.06), (4.656, DOOR_OPEN[1] - 0.04, DOOR_RAW[3] - 0.06), WOOD, MAHOG_L)
# Proud exterior mahogany architrave casing sealing all four edges cleanly against the stucco opening (buried in porch floor -5.219!)
frames.mesh.box((4.648, DOOR_RAW[0] - 0.08, F - 0.035), (4.696, DOOR_RAW[0] + 0.03, DOOR_RAW[3] + 0.08), WOOD, MAHOG)
frames.mesh.box((4.648, DOOR_RAW[1] - 0.03, F - 0.035), (4.696, DOOR_RAW[1] + 0.08, DOOR_RAW[3] + 0.08), WOOD, MAHOG)
frames.mesh.box((4.648, DOOR_RAW[0] - 0.08, DOOR_RAW[3] - 0.03), (4.696, DOOR_RAW[1] + 0.08, DOOR_RAW[3] + 0.08), WOOD, MAHOG)
# Interior dark mahogany door casing architrave
frames.mesh.box((X1 - 0.04, DOOR_OPEN[0] - 0.09, F), (X1 + 0.02, DOOR_OPEN[0], DOOR_OPEN[2] + 0.09), WOOD, MAHOG)
frames.mesh.box((X1 - 0.04, DOOR_OPEN[1], F), (X1 + 0.02, DOOR_OPEN[1] + 0.09, DOOR_OPEN[2] + 0.09), WOOD, MAHOG)
frames.mesh.box((X1 - 0.04, DOOR_OPEN[0] - 0.09, DOOR_OPEN[2]), (X1 + 0.02, DOOR_OPEN[1] + 0.09, DOOR_OPEN[2] + 0.09), WOOD, MAHOG)

frames.mesh.make()
glass.mesh.make(glass=True)

# Real swinging glass-and-mahogany door (0.95 x 2.10 m, brass handles on both sides)
front_door = p.door('portal', (4.56, DOOR_C - 0.475, F), 90)

# ---------------------------------------------------------------------------------------------------- cut preshoosbig01_sfn01
parts = []
vis_holes = [
    ((X1 - 0.01, DOOR_RAW[0], F - 0.015), (4.76, DOOR_RAW[1], DOOR_RAW[3] + 0.01)),
]
vis_holes += [((X1 - 0.01, a0, z0), (4.76, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]
vis_holes += [((a0, -11.95, z0), (a1, Y0 + 0.01, z1)) for a0, a1, z0, z1 in SOUTH_WINDOWS]

col_holes = [
    ((X1 - 0.01, DOOR_RAW[0], F - 0.02), (4.80, DOOR_RAW[1], DOOR_RAW[3] + 0.01)),
]
col_holes += [((X1 - 0.01, a0, z0), (4.80, a1, z1)) for a0, a1, z0, z1 in EAST_WINDOWS]
col_holes += [((a0, -12.00, z0), (a1, Y0 + 0.01, z1)) for a0, a1, z0, z1 in SOUTH_WINDOWS]

ROOM = ((X0 - 0.02, Y0 - 0.02, F + 0.005), (X1 + 0.02, Y1 + 0.02, H + 0.01))
for q in B.parts:
    q = cut.part(q, *ROOM, **p.in_building(B))
    for low, high in vis_holes:
        q = cut.part(q, low, high, **p.in_building(B))
    parts.append(q)

# Clean jamb returns matching building's outer stucco (bottom buried 4.5 cm below F so zero coplanar face with doorway floor!)
parts.append(cut.frame((X1, DOOR_RAW[0], F - 0.045), (4.66, DOOR_RAW[1], DOOR_RAW[3]), 0, 'sl_preswallbot01', uv=0.25))
for (a0, a1, z0, z1), ox in zip(EAST_WINDOWS, EAST_WINDOWS_OUT):
    parts.append(cut.frame((X1, a0, z0), (ox, a1, z1), 0, 'sl_preswallbot01', uv=0.25))
for a0, a1, z0, z1 in SOUTH_WINDOWS:
    parts.append(cut.frame((a0, SOUTH_OUT_Y, z0), (a1, Y0, z1), 1, 'sl_preswallbot01', uv=0.25))

solid = cut.collision(B.collision, *ROOM, **p.in_building(B))
for low, high in col_holes:
    solid = cut.collision(solid, low, high, **p.in_building(B))
p.change_building(parts, solid)
B = p.building
p.explain('sl_preswindbl01 is still painted glass',
          'the remaining painted windows belong to the unused upper floor and the separate north duplex unit')

# ---------------------------------------------------------------------------------------------------- furniture helper
def prop(number, x, y, facing, z=F, collide=True, spin=0, drop_first=False):
    s = sets.Set(p, 'thing %d at %.1f %.1f' % (number, x, y), (x, y, z), facing, number)
    thing = s.game(number, 0, 0, 0, spin=spin, drop_first=drop_first)
    if collide:
        s.solid_game(thing, 0, 0)
        s.mesh.make()
    return thing


def make_picture(x, y, facing, tex, w, h, z, frame_c=MAHOG, mount=True, name='pic', tilt=0.0):
    """Small framed picture with carved wood/brass moulding and optional cream mat mount."""
    s = sets.Set(p, 'pic ' + name, (x, y, F), facing, 12)
    pm = s.mesh
    fz = z - F
    # Outer frame
    b = 0.032
    pm.box((-w / 2 - b, -0.028, fz - h / 2 - b), (w / 2 + b, -0.002, fz + h / 2 + b), WOOD, frame_c)
    if mount:
        m_pad = min(w, h) * 0.11
        pm.face([(-w / 2, -0.030, fz - h / 2), (w / 2, -0.030, fz - h / 2),
                 (w / 2, -0.030, fz + h / 2), (-w / 2, -0.030, fz + h / 2)],
                (0, -1, 0), PLASTER_T, (236, 228, 210))
        iw, ih = w / 2 - m_pad, h / 2 - m_pad
        dy = -0.033
    else:
        iw, ih = w / 2, h / 2
        dy = -0.031
    pm.face([(-iw, dy, fz - ih), (iw, dy, fz - ih), (iw, dy, fz + ih), (-iw, dy, fz + ih)],
            (0, -1, 0), tex, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
    pm.make()


# ---------------------------------------------------------------------------------------------------- fireplace (under chimney!)
# South wall (-y = -11.65), centered at x = -1.68 (directly under roof chimney x=-2.30..-0.30, clears South W1 at -0.44!)
FP_X = -1.68
fp = sets.Set(p, 'fireplace', (FP_X, Y0, F), 90, 30)
fm = fp.mesh
# Dark marble hearth slab extending 0.78 m into the room
fm.box((-0.90, -0.82, 0.0), (0.90, -0.01, 0.055), PLASTER_T, MARBLE_C)
fm.box((-0.94, -0.85, 0.0), (0.94, -0.80, 0.045), WOOD, BRASS_D)
# Brick firebox recess built with real depth: side cheeks, dark back, top lintel, glowing logs
fm.box((-0.82, -0.48, 0.055), (-0.42, -0.01, 1.18), WOOD, MAHOG)
fm.box((0.42, -0.48, 0.055), (0.82, -0.01, 1.18), WOOD, MAHOG)
fm.box((-0.42, -0.14, 0.055), (0.42, -0.01, 0.88), BRICK_T, (220, 210, 200))
fm.box((-0.42, -0.48, 0.055), (0.42, -0.14, 0.12), BRICK_T, (180, 170, 162))
fm.box((-0.42, -0.48, 0.86), (0.42, -0.01, 1.18), WOOD, MAHOG)
# Dark marble surround framing the firebox
fm.box((-0.56, -0.50, 0.055), (-0.42, -0.46, 0.96), PLASTER_T, MARBLE_C)
fm.box((0.42, -0.50, 0.055), (0.56, -0.46, 0.96), PLASTER_T, MARBLE_C)
fm.box((-0.56, -0.50, 0.86), (0.56, -0.46, 0.98), PLASTER_T, MARBLE_C)
# Fluted mahogany pilasters & thick carved mantel shelf
for sx in (-0.70, 0.70):
    fm.box((sx - 0.10, -0.56, 0.055), (sx + 0.10, -0.47, 1.18), WOOD, MAHOG_L)
    fm.box((sx - 0.12, -0.58, 0.055), (sx + 0.12, -0.47, 0.16), WOOD, MAHOG)
fm.box((-0.94, -0.64, 1.18), (0.94, -0.01, 1.25), WOOD, MAHOG_L)
fm.box((-0.88, -0.60, 1.12), (0.88, -0.48, 1.18), WOOD, MAHOG)
# Chimney breast rising cleanly to the ceiling cornice
fm.box((-0.76, -0.34, 1.25), (0.76, -0.01, H - F), PLASTER_T, (218, 212, 198))
fm.box((-0.80, -0.37, 2.38), (0.80, -0.01, 2.46), WOOD, MAHOG_L)
# Cast-iron grate, glowing orange-amber embers, charred fire logs
for gx in (-0.28, -0.14, 0.0, 0.14, 0.28):
    fm.rod((gx, -0.40, 0.12), (gx, -0.40, 0.34), 0.012, STEEL, IRON, sides=6)
fm.box((-0.30, -0.42, 0.22), (0.30, -0.38, 0.25), STEEL, IRON)
for ex, ey, er, col in ((-0.16, -0.28, 0.09, (226, 98, 26)), (0.04, -0.26, 0.11, (246, 138, 38)), (0.20, -0.29, 0.08, (210, 78, 22))):
    fm.box((ex - er, ey - 0.06, 0.12), (ex + er, ey + 0.06, 0.18), PAINT, col, light=1.65)
fm.rod((-0.26, -0.28, 0.21), (0.22, -0.24, 0.28), 0.036, WOOD, (62, 38, 24), sides=7)
fm.rod((-0.20, -0.25, 0.28), (0.24, -0.30, 0.21), 0.032, WOOD, (74, 46, 28), sides=7)
# Brass fender & poker set beside hearth
fm.box((-0.56, -0.78, 0.055), (0.56, -0.75, 0.14), WOOD, BRASS)
fm.box((-0.56, -0.78, 0.055), (-0.53, -0.48, 0.14), WOOD, BRASS)
fm.box((0.53, -0.78, 0.055), (0.56, -0.48, 0.14), WOOD, BRASS)
fm.rod((0.76, -0.66, 0.055), (0.76, -0.66, 0.68), 0.014, WOOD, BRASS, sides=6)
fm.rod((0.76, -0.66, 0.055), (0.76, -0.66, 0.09), 0.075, WOOD, BRASS_D, sides=8)
# Mantel mahogany bracket clock housing + circular brass bezel + dial
fm.box((-0.145, -0.495, 1.25), (0.145, -0.35, 1.495), WOOD, MAHOG)
fm.box((-0.16, -0.50, 1.25), (0.16, -0.345, 1.28), WOOD, MAHOG_L)
fm.box((-0.125, -0.498, 1.495), (0.125, -0.352, 1.525), WOOD, MAHOG_L)
fm.rod((0.0, -0.505, 1.38), (0.0, -0.485, 1.38), 0.105, WOOD, BRASS, sides=10)
fm.face([(-0.088, -0.508, 1.292), (0.088, -0.508, 1.292), (0.088, -0.508, 1.468), (-0.088, -0.508, 1.468)],
        (0, -1, 0), CLOCK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
for sx in (-0.64, 0.64):
    fm.rod((sx, -0.44, 1.25), (sx, -0.44, 1.29), 0.055, WOOD, BRASS_D, sides=8)
    fm.rod((sx, -0.44, 1.29), (sx, -0.44, 1.46), 0.022, WOOD, BRASS, sides=6)
    fm.rod((sx, -0.44, 1.46), (sx, -0.44, 1.59), 0.018, PLASTER_T, (242, 236, 218), sides=6)
# Captain's carved wooden SHIP'S WHEEL mounted proudly on the chimney breast above the mantel!
wc_z = 2.04
wheel_y = -0.38
for k in range(12):
    a0, a1 = math.radians(k * 30), math.radians((k + 1) * 30)
    fm.rod((0.35 * math.cos(a0), wheel_y, wc_z + 0.35 * math.sin(a0)),
           (0.35 * math.cos(a1), wheel_y, wc_z + 0.35 * math.sin(a1)), 0.032, WOOD, MAHOG_L, sides=5)
for k in range(8):
    a = math.radians(k * 45)
    fm.rod((0.0, wheel_y, wc_z), (0.48 * math.cos(a), wheel_y, wc_z + 0.48 * math.sin(a)), 0.018, WOOD, MAHOG, sides=5)
    fm.rod((0.44 * math.cos(a), wheel_y, wc_z + 0.44 * math.sin(a)),
           (0.50 * math.cos(a), wheel_y, wc_z + 0.50 * math.sin(a)), 0.024, WOOD, BRASS, sides=5)
fm.rod((0.0, wheel_y - 0.04, wc_z), (0.0, wheel_y + 0.04, wc_z), 0.095, WOOD, BRASS, sides=8)

fm.solid((-0.94, -0.82, 0), (0.94, 0, 1.25))
fp.occupies((-0.94, -0.84, 0), (0.94, 0, H - F))
fm.make()

# ---------------------------------------------------------------------------------------------------- chandelier & standard lamps
# Small ornate 5-arm brass chandelier hanging from the plaster ceiling rose (no cone shades!)
chan = sets.Set(p, 'chandelier', (ROSE_X, ROSE_Y, F), 270, 31)
chm = chan.mesh
top_z = H - F - 0.112
chm.rod((0, 0, top_z - 0.62), (0, 0, top_z), 0.016, WOOD, BRASS, sides=6)
chm.rod((0, 0, top_z - 0.68), (0, 0, top_z - 0.56), 0.075, WOOD, BRASS_D, sides=8)
chm.rod((0, 0, top_z - 0.74), (0, 0, top_z - 0.68), 0.032, WOOD, BRASS, sides=6)
for k in range(5):
    a = math.radians(k * 72)
    rx, ry = 0.36 * math.cos(a), 0.36 * math.sin(a)
    mx, my = 0.20 * math.cos(a), 0.20 * math.sin(a)
    chm.rod((0, 0, top_z - 0.64), (mx, my, top_z - 0.72), 0.012, WOOD, BRASS, sides=5)
    chm.rod((mx, my, top_z - 0.72), (rx, ry, top_z - 0.58), 0.012, WOOD, BRASS, sides=5)
    chm.rod((rx, ry, top_z - 0.58), (rx, ry, top_z - 0.55), 0.048, WOOD, BRASS_D, sides=6)
    chm.rod((rx, ry, top_z - 0.55), (rx, ry, top_z - 0.45), 0.016, PLASTER_T, (246, 240, 224), sides=6)
    chm.rod((rx, ry, top_z - 0.45), (rx, ry, top_z - 0.38), 0.024, PLASTER_T, (255, 240, 186), sides=6)
chm.make()


def standard_lamp(x, y, seed=0):
    """Tall brass-and-mahogany floor lamp with cylindrical drum pleated shade (no cones!)."""
    s = sets.Set(p, 'floor lamp %d' % seed, (x, y, F), 270, seed)
    lm = s.mesh
    lm.rod((0, 0, 0.0), (0, 0, 0.05), 0.16, WOOD, BRASS_D, sides=8)
    lm.rod((0, 0, 0.05), (0, 0, 0.11), 0.11, WOOD, MAHOG, sides=8)
    lm.rod((0, 0, 0.11), (0, 0, 1.42), 0.022, WOOD, BRASS, sides=6)
    lm.rod((0, 0, 0.78), (0, 0, 0.88), 0.046, WOOD, MAHOG_L, sides=6)
    # Warm pleated drum shade (true cylinder with top/bottom gold trim bands)
    lm.rod((0, 0, 1.38), (0, 0, 1.66), 0.21, PLASTER_T, (252, 236, 196), sides=10)
    lm.rod((0, 0, 1.37), (0, 0, 1.39), 0.215, WOOD, GOLD, sides=10)
    lm.rod((0, 0, 1.65), (0, 0, 1.67), 0.215, WOOD, GOLD, sides=10)
    lm.solid((-0.18, -0.18, 0), (0.18, 0.18, 1.68))
    s.occupies((-0.22, -0.22, 0), (0.22, 0.22, 1.72))
    lm.make()


standard_lamp(-1.95, -6.70, seed=40)
standard_lamp(3.85, -5.65, seed=41)

# ---------------------------------------------------------------------------------------------------- heavy mahogany sideboard + schooner!
# Directly opposite the front door on west wall (x = -2.60, y = -3.65!)
sb = sets.Set(p, 'sideboard', (X0, DOOR_C, F), 0, 50)
sm = sb.mesh
sm.box((-1.15, -0.60, 0.0), (1.15, -0.02, 0.09), WOOD, MAHOG)
sm.box((-1.12, -0.58, 0.09), (1.12, -0.02, 0.90), WOOD, MAHOG)
# Raised cabinet doors & brass knobs
for dx in (-0.72, 0.0, 0.72):
    sm.box((dx - 0.30, -0.605, 0.16), (dx + 0.30, -0.58, 0.80), WOOD, MAHOG_L)
    sm.rod((dx + 0.20, -0.625, 0.48), (dx + 0.20, -0.60, 0.48), 0.020, WOOD, BRASS, sides=8)
sm.box((-1.18, -0.63, 0.90), (1.18, -0.02, 0.95), WOOD, MAHOG_L)

# HAND-BUILT RIGGED WOODEN SCHOONER MODEL on brass cradle stand (local x=-0.15, y=-0.30, z=0.95)
sx0, sy0, sz0 = -0.05, -0.32, 0.95
sm.box((sx0 - 0.30, sy0 - 0.09, sz0), (sx0 + 0.30, sy0 + 0.09, sz0 + 0.03), WOOD, MAHOG)
for px in (-0.18, 0.18):
    sm.rod((sx0 + px, sy0, sz0 + 0.03), (sx0 + px, sy0, sz0 + 0.11), 0.014, WOOD, BRASS, sides=8)
# Hull (tapered mahogany body + cream deck)
sm.box((sx0 - 0.34, sy0 - 0.075, sz0 + 0.10), (sx0 + 0.34, sy0 + 0.075, sz0 + 0.19), WOOD, (62, 30, 18))
sm.box((sx0 - 0.32, sy0 - 0.068, sz0 + 0.19), (sx0 + 0.32, sy0 + 0.068, sz0 + 0.205), WOOD, (182, 146, 102))
# Bowsprit sticking right (+x)
sm.rod((sx0 + 0.30, sy0, sz0 + 0.195), (sx0 + 0.56, sy0, sz0 + 0.29), 0.009, WOOD, (148, 106, 68), sides=6)
# Two tall masts + billowing cream sails (closed thin boxes so no single-sided 'open' warning!)
for mx, mh in ((sx0 - 0.14, 0.72), (sx0 + 0.14, 0.64)):
    sm.rod((mx, sy0, sz0 + 0.20), (mx, sy0, sz0 + 0.20 + mh), 0.011, WOOD, (146, 104, 66), sides=5)
    sm.box((mx - 0.16, sy0 - 0.008, sz0 + 0.30), (mx, sy0 + 0.008, sz0 + 0.60), PLASTER_T, (240, 232, 212))
# Jib sail between foremast and bowsprit (solid thin wedge)
sm.box((sx0 + 0.14, sy0 - 0.007, sz0 + 0.30), (sx0 + 0.42, sy0 + 0.007, sz0 + 0.50), PLASTER_T, (238, 228, 208))
# Brass spyglass lying beside the ship
sm.rod((-0.90, -0.36, 0.975), (-0.56, -0.24, 0.975), 0.022, WOOD, BRASS, sides=6, end_radius=0.015)
# Ship-in-a-bottle on the other end
sm.rod((0.68, -0.30, 1.005), (0.94, -0.30, 1.005), 0.052, PLASTER_T, (176, 212, 206), sides=8)
sm.rod((0.94, -0.30, 1.005), (1.02, -0.30, 1.005), 0.020, PLASTER_T, (176, 212, 206), sides=6)
sm.box((0.72, -0.32, 0.985), (0.86, -0.28, 1.015), WOOD, (86, 48, 28))

sm.solid((-1.18, -0.63, 0), (1.18, 0, 0.95))
sb.occupies((-1.18, -0.65, 0), (1.18, 0, 1.90))
sm.make()

# Small stoneware jugs & pillar candle resting on sideboard corners
prop(2870, X0 + 0.30, DOOR_C - 0.88, 0, z=F + 0.95, collide=False)
prop(2868, X0 + 0.30, DOOR_C + 0.90, 0, z=F + 0.95, collide=False)

# ---------------------------------------------------------------------------------------------------- antique grandfather clock
gc = sets.Set(p, 'grandfather clock', (X0, -1.35, F), 0, 52)
gm = gc.mesh
gm.box((-0.28, -0.36, 0.0), (0.28, -0.02, 0.56), WOOD, MAHOG)
gm.box((-0.22, -0.32, 0.56), (0.22, -0.02, 1.62), WOOD, MAHOG_L)
# Glass-look dark pendulum window + gleaming brass pendulum disc
gm.box((-0.14, -0.33, 0.72), (0.14, -0.31, 1.48), PLASTER_T, (34, 28, 24))
gm.rod((0.0, -0.315, 1.44), (0.0, -0.315, 0.90), 0.008, WOOD, BRASS, sides=6)
gm.rod((0.0, -0.33, 0.90), (0.0, -0.30, 0.90), 0.075, WOOD, BRASS, sides=12)
# Hood & clock dial
gm.box((-0.30, -0.38, 1.62), (0.30, -0.02, 2.08), WOOD, MAHOG)
gm.box((-0.33, -0.40, 2.06), (0.33, -0.02, 2.16), WOOD, MAHOG_L)
gm.rod((0.0, -0.40, 2.16), (0.0, -0.22, 2.28), 0.05, WOOD, BRASS_D, sides=8)
gm.face([(-0.17, -0.385, 1.68), (0.17, -0.385, 1.68), (0.17, -0.385, 2.02), (-0.17, -0.385, 2.02)],
        (0, -1, 0), CLOCK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
gm.solid((-0.33, -0.40, 0), (0.33, 0, 2.18))
gc.occupies((-0.35, -0.42, 0), (0.35, 0, 2.30))
gm.make()

# ---------------------------------------------------------------------------------------------------- tall mahogany bookcase (north wall!)
bc = sets.Set(p, 'bookcase', (-0.30, Y1, F), 270, 54)
bm = bc.mesh
bm.box((-1.32, -0.40, 0.0), (1.32, -0.02, 0.14), WOOD, MAHOG)
# Thin back panel ONLY (-0.06..-0.02) so all shelves, books & trophy are clearly visible!
bm.box((-1.32, -0.06, 0.14), (1.32, -0.02, 2.22), WOOD, (42, 24, 16))
# Side cheeks, two internal dividers, crown cornice
for dx in (-1.30, -0.44, 0.44, 1.30):
    bm.box((dx - 0.03, -0.42, 0.14), (dx + 0.03, -0.02, 2.22), WOOD, MAHOG_L)
bm.box((-1.38, -0.46, 2.22), (1.38, -0.02, 2.32), WOOD, MAHOG_L)
book_cols = [(128, 36, 36), (34, 52, 88), (44, 82, 56), (154, 108, 48), (92, 54, 38), (138, 126, 98)]
rng_b = np.random.RandomState(55)
for sz in (0.16, 0.56, 0.96, 1.36, 1.76):
    bm.box((-1.30, -0.41, sz), (1.30, -0.02, sz + 0.035), WOOD, MAHOG_L)
    for bay_x0, bay_x1 in ((-1.25, -0.49), (-0.39, 0.39), (0.49, 1.25)):
        # Leave middle bay open for our tiny brass fish trophy joke!
        if sz == 1.36 and bay_x0 == -0.39:
            bm.box((-0.24, -0.26, sz + 0.035), (0.24, -0.14, sz + 0.065), WOOD, MAHOG)
            bm.rod((-0.14, -0.20, sz + 0.16), (0.14, -0.20, sz + 0.16), 0.042, WOOD, BRASS, sides=6, end_radius=0.012)
            bm.face([(-0.18, -0.34, sz + 0.035), (0.18, -0.34, sz + 0.035),
                     (0.18, -0.34, sz + 0.215), (-0.18, -0.34, sz + 0.215)],
                    (0, -1, 0), TROPHY_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=1.0)
            continue
        bx = bay_x0 + 0.02
        while bx < bay_x1 - 0.10:
            bw = float(rng_b.uniform(0.08, 0.135))
            bh = float(rng_b.uniform(0.22, 0.32))
            bc_c = book_cols[int(rng_b.randint(0, len(book_cols)))]
            bm.box((bx, -0.36, sz + 0.035), (min(bx + bw - 0.008, bay_x1 - 0.01), -0.08, sz + 0.035 + bh), PLASTER_T, bc_c)
            bx += bw
bm.solid((-1.38, -0.44, 0), (1.38, 0, 2.30))
bc.occupies((-1.38, -0.46, 0), (1.38, 0, 2.36))
bm.make()

# ---------------------------------------------------------------------------------------------------- brass-bound sea chest & coiled rope
sc = sets.Set(p, 'sea chest', (X0, -10.18, F), 0, 56)
cm = sc.mesh
cm.box((-0.52, -0.58, 0.0), (0.52, -0.02, 0.56), WOOD, (68, 38, 22))
cm.box((-0.54, -0.60, 0.56), (0.54, -0.02, 0.64), WOOD, MAHOG_L)
# Brass straps & lock plate
for bx in (-0.40, 0.40):
    cm.box((bx - 0.025, -0.59, 0.0), (bx + 0.025, -0.02, 0.65), WOOD, BRASS_D)
cm.box((-0.07, -0.605, 0.42), (0.07, -0.58, 0.56), WOOD, BRASS)
cm.solid((-0.54, -0.60, 0), (0.54, 0, 0.65))
sc.occupies((-0.54, -0.62, 0), (0.54, 0, 0.72))
cm.make()

# Coiled hemp rope + brass anchor decor beside front door (north-east corner y = -0.85, x = 3.55)
rope_s = sets.Set(p, 'rope and anchor', (3.75, Y1, F), 270, 58)
rm = rope_s.mesh
for k in range(3):
    r_outer = 0.24 - k * 0.015
    for seg in range(8):
        a0, a1 = math.radians(seg * 45), math.radians((seg + 1) * 45)
        rm.rod((-0.25 + r_outer * math.cos(a0), -0.35 + r_outer * math.sin(a0), 0.03 + k * 0.048),
               (-0.25 + r_outer * math.cos(a1), -0.35 + r_outer * math.sin(a1), 0.03 + k * 0.048),
               0.028, PLASTER_T, (188, 162, 118), sides=5)
# Decorative wrought-iron anchor leaning cleanly against north wall
rm.rod((0.28, -0.14, 0.06), (0.28, -0.07, 0.88), 0.026, STEEL, IRON, sides=6)
rm.rod((0.12, -0.08, 0.72), (0.44, -0.08, 0.72), 0.022, STEEL, IRON, sides=6)
rm.rod((0.06, -0.15, 0.20), (0.28, -0.14, 0.06), 0.026, STEEL, IRON, sides=5)
rm.rod((0.50, -0.15, 0.20), (0.28, -0.14, 0.06), 0.026, STEEL, IRON, sides=5)
rm.solid((-0.52, -0.62, 0), (0.52, 0, 0.88))
rope_s.occupies((-0.52, -0.62, 0), (0.52, 0, 0.90))
rm.make()

# Small low console table under the gallery wall on the west wall (y = -8.40)
con = sets.Set(p, 'console table', (X0, -8.40, F), 0, 59)
cnm = con.mesh
cnm.box((-0.82, -0.44, 0.74), (0.82, -0.02, 0.79), WOOD, MAHOG_L)
cnm.box((-0.78, -0.40, 0.64), (0.78, -0.02, 0.74), WOOD, MAHOG)
for lx in (-0.74, 0.68):
    for ly in (-0.38, -0.08):
        cnm.box((lx, ly, 0.0), (lx + 0.06, ly + 0.06, 0.74), WOOD, MAHOG)
cnm.solid((-0.82, -0.44, 0), (0.82, 0, 0.79))
con.occupies((-0.82, -0.46, 0), (0.82, 0, 0.82))
cnm.make()
prop(2870, X0 + 0.24, -8.95, 0, z=F + 0.79, collide=False)

# ---------------------------------------------------------------------------------------------------- heavy parlor & chart furniture
# Center parlor seating group around carpet & fireplace (fireplace at x=-1.68, y=-11.65)
# Coffee table (round wood & iron, 1.17 m) at (0.25, -8.45)
COF_X, COF_Y = 0.25, -8.45
prop(1819, COF_X, COF_Y, 0)
# Porcelain teapot, two mugs & brass compass on coffee table (height 0.52 m)
cof_top = sets.Set(p, 'coffee tray', (COF_X, COF_Y, F + 0.52), 270, 62)
ctm = cof_top.mesh
ctm.rod((-0.06, 0.02, 0.0), (-0.06, 0.02, 0.015), 0.25, WOOD, BRASS_D, sides=10)
ctm.rod((-0.08, 0.04, 0.015), (-0.08, 0.04, 0.115), 0.075, PLASTER_T, (238, 232, 218), sides=8)
ctm.rod((-0.08, 0.04, 0.115), (-0.08, 0.04, 0.138), 0.045, PLASTER_T, NAVY, sides=8)
ctm.rod((-0.08, 0.04, 0.138), (-0.08, 0.04, 0.158), 0.016, WOOD, BRASS, sides=6)
ctm.rod((-0.01, 0.04, 0.07), (0.04, 0.04, 0.125), 0.014, PLASTER_T, (238, 232, 218), sides=5)  # spout
ctm.rod((0.16, -0.10, 0.0), (0.16, -0.10, 0.025), 0.052, WOOD, BRASS, sides=8)
ctm.make()
sets.cup(p, (COF_X + 0.12, COF_Y + 0.14, F + 0.535), 270, CREAM, mug=True, seed=63)
sets.cup(p, (COF_X - 0.18, COF_Y - 0.14, F + 0.535), 90, CREAM, mug=True, seed=64)

# Heavy dark brown leather sofa (1753, 2.90 x 0.97, front -y) facing SOUTH toward coffee table & fireplace
SOFA_X, SOFA_Y = 0.25, -6.70
prop(1753, SOFA_X, SOFA_Y, 270)

# Floral wingback armchair (1735, 0.87 x 0.93, front -y) on west side facing EAST (+x) across coffee table
WING_X, WING_Y = -1.25, -8.45
prop(1735, WING_X, WING_Y, 0)

# Matching dark leather armchair (1754, 0.97 x 0.97, front -y) on east side facing WEST (-x) across coffee table
ARM_X, ARM_Y = 1.85, -8.45
prop(1754, ARM_X, ARM_Y, 180)

# Wooden rocking chair (2096, 0.50 x 0.72, front -y) angled toward the fireplace hearth
ROCK_X, ROCK_Y = -0.35, -9.90
prop(2096, ROCK_X, ROCK_Y, 225)

# Heavy dark mahogany chart / dining table (2080, 1.94 x 0.95 m, z=0.80 m) in north-east study zone
# Note: 2080's long 1.94 m axis is along Y in model space, so facing=90 aligns it EAST-WEST!
TBL_X, TBL_Y = 1.65, -2.55
prop(2080, TBL_X, TBL_Y, 90)

# Unrolled nautical chart, brass lantern, & open leather ship logbook on chart table
cht = sets.Set(p, 'chart items', (TBL_X, TBL_Y, F + 0.80), 270, 68)
chtm = cht.mesh
chtm.face([(-0.56, -0.32, 0.004), (0.28, -0.32, 0.004), (0.28, 0.28, 0.004), (-0.56, 0.28, 0.004)],
          (0, 0, 1), MAP_BAYSIDE, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Open logbook
chtm.box((0.36, -0.22, 0.0), (0.72, 0.08, 0.025), WOOD, BURGUNDY)
chtm.face([(0.37, -0.21, 0.027), (0.71, -0.21, 0.027), (0.71, 0.07, 0.027), (0.37, 0.07, 0.027)],
          (0, 0, 1), LOGBOOK_T, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# Small brass ship's lantern on chart table
chtm.rod((-0.68, 0.16, 0.0), (-0.68, 0.16, 0.03), 0.075, WOOD, BRASS_D, sides=8)
chtm.rod((-0.68, 0.16, 0.03), (-0.68, 0.16, 0.22), 0.058, PLASTER_T, (255, 234, 174), sides=8)
chtm.rod((-0.68, 0.16, 0.22), (-0.68, 0.16, 0.26), 0.08, WOOD, BRASS_D, sides=8)
chtm.make()
sets.cup(p, (TBL_X + 0.42, TBL_Y + 0.26, F + 0.80), 270, (62, 82, 108), mug=True, seed=69)

# 4 hoop-back chairs (2079, front in model is -x!):
#   facing 0   -> model -x points -y (south, into north side of table)
#   facing 180 -> model -x points +y (north, into south side of table)
#   facing 90  -> model -x points +x (east, into west head of table)
prop(2079, TBL_X - 0.36, TBL_Y + 0.86, 0)     # north side, facing south into table
prop(2079, TBL_X + 0.36, TBL_Y + 0.86, 0)     # north side, facing south into table
prop(2079, TBL_X - 0.36, TBL_Y - 0.86, 180)   # south side, facing north into table
prop(2079, TBL_X - 1.38, TBL_Y, 90)           # west head, facing east into table

# Small potted palm/fern in the sunlit south-east corner (2195 plant_pot_3 is centered at z=0, zmin=-0.62!)
prop(2195, 3.85, -10.95, 0, z=F + 0.62)

# ---------------------------------------------------------------------------------------------------- gallery wall & ship items
# Gallery wall on west wall above sideboard (old Bayside photos, barometer, ship painting)
make_picture(X0 + 0.01, DOOR_C, 0, SHIPART_T, 0.96, 0.64, F + 1.88, frame_c=GOLD, name='clipper')
make_picture(X0 + 0.01, DOOR_C - 0.88, 0, PHOTO_HARBOR, 0.44, 0.34, F + 1.98, frame_c=MAHOG, name='harbor1')
make_picture(X0 + 0.01, DOOR_C - 0.88, 0, PHOTO_LIGHT, 0.44, 0.34, F + 1.50, frame_c=MAHOG, name='light1')
make_picture(X0 + 0.01, DOOR_C + 0.88, 0, PHOTO_STREET, 0.44, 0.34, F + 1.98, frame_c=MAHOG, name='street1')
make_picture(X0 + 0.01, DOOR_C + 0.88, 0, PHOTO_TOWN, 0.44, 0.34, F + 1.50, frame_c=MAHOG, name='town1')

# West wall parlor gallery above the console bench (y = -8.40)
make_picture(X0 + 0.01, -8.40, 0, KNOTS_T, 0.86, 0.56, F + 1.72, frame_c=MAHOG, name='knots')
make_picture(X0 + 0.01, -9.28, 0, COMPASS_T, 0.48, 0.48, F + 1.76, frame_c=GOLD, name='compass')
make_picture(X0 + 0.01, -7.52, 0, BAROM_T, 0.42, 0.42, F + 1.76, frame_c=BRASS_D, mount=False, name='barom')

# East wall pier between Front W1 and Front W2 (y = -8.44) — small vintage portrait/photo pair
make_picture(X1 - 0.01, -8.44, 180, PHOTO_LIGHT, 0.42, 0.32, F + 1.72, frame_c=GOLD, name='east_lt')
make_picture(X1 - 0.01, -8.44, 180, COMPASS_T, 0.36, 0.36, F + 1.24, frame_c=MAHOG, name='east_cp')

# North wall right of bookcase: large framed nautical map of Bayside + hanging red-and-cream LIFEBUOY RING
make_picture(2.40, Y1 - 0.01, 270, MAP_BAYSIDE, 1.32, 1.00, F + 1.76, frame_c=MAHOG, name='baymap')
buoy = sets.Set(p, 'lifebuoy', (3.72, Y1 - 0.05, F + 1.78), 270, 74)
bm_r = buoy.mesh
for seg in range(12):
    a0, a1 = math.radians(seg * 30), math.radians((seg + 1) * 30)
    bm_r.rod((0.28 * math.cos(a0), -0.02, 0.28 * math.sin(a0)),
             (0.28 * math.cos(a1), -0.02, 0.28 * math.sin(a1)),
             0.058, BUOY_T, (255, 255, 255), sides=6)
bm_r.make()

# ---------------------------------------------------------------------------------------------------- people who move (life.Home)
h = life.Home(p)
h.away_during('STEAL1')
# Walking path from the room through the front door, across the porch, down the front steps, to the street sidewalk
h.point('street', 9.60, DOOR_C, -6.20)
h.point('step_top', 7.45, DOOR_C, F)
h.point('porch', 5.80, DOOR_C, F)
h.point('door_out', 4.95, DOOR_C, F)
h.point('door_in', 3.45, DOOR_C, F)
h.point('entry', 3.00, DOOR_C, F)
h.point('parlor_n', 3.00, -5.20, F)
h.point('parlor_w', -1.25, -5.20, F)
h.point('parlor_se', 3.00, -8.45, F)
h.point('parlor_s', 3.00, -10.65, F)
h.point('hearth', -0.55, -10.65, F)
h.point('chart_e', 2.95, -2.55, F)
h.point('chart_ne', 2.95, -1.18, F)
h.point('chart_n', 1.29, -1.18, F)
h.point('chart_s', 1.29, -4.15, F)
h.point('chart_w', -0.55, -2.55, F)
h.point('books', -0.30, -1.40, F)

h.link('street', 'step_top', 'porch', 'door_out', 'door_in', 'entry')
h.link('entry', 'chart_e', 'chart_ne', 'chart_n')
h.link('entry', 'chart_s', 'parlor_w')
h.link('chart_w', 'books')
h.link('chart_w', 'parlor_w')
h.link('entry', 'parlor_n', 'parlor_se', 'parlor_s', 'hearth')
h.link('parlor_n', 'parlor_w')

# On the walkway around the corner, where nobody in the house can see it through the front door
h.away(14.0, DOOR_C, -6.72)

# Spots with distinct animations so zero two people share the same action or spot!
h.spot('chart_look_w', 'chart_w', (-0.30, -2.55), (1, 0), 'look', F)
h.spot('chart_read_n', 'chart_n', (1.29, -1.22), (0, -1), 'stand', F)
h.spot('chart_read_s', 'chart_s', (1.29, -3.95), (0, 1), 'look', F)
h.spot('hearth_warm', 'hearth', (-0.55, -10.65), (-0.7, -0.7), 'stand', F)
h.spot('books_look', 'books', (-0.30, -1.18), (0, 1), 'look', F)
h.spot('ship_admire', 'parlor_w', (-1.55, DOOR_C), (-1, 0), 'look', F)
h.spot('window_bay', 'parlor_se', (3.70, -7.25), (1, 0), 'look', F)
h.spot('sideboard_stand', 'parlor_w', (-1.55, -4.15), (-1, 0), 'stand', F)
h.spot('parlor_talk', 'parlor_n', (1.85, -5.00), (0, -1), 'talk', F)
h.spot('porch_watch', 'porch', (6.40, DOOR_C - 0.35), (1, 0), 'look', F)
h.spot('window_south', 'parlor_s', (2.35, -10.75), (0, -1), 'look', F)

# Person 1: Captain Arthur Halvorsen (retired sea captain)
h.person(158, 'man', {
    0: 'out',
    7: 'chart_look_w',
    10: 'out',
    13: 'hearth_warm',
    16: 'window_south',
    19: 'porch_watch',
    21: 'books_look',
    23: 'out',
})

# Person 2: Martha Halvorsen (his wife)
h.person(196, 'woman', {
    0: 'out',
    8: 'sideboard_stand',
    11: 'out',
    14: 'chart_read_n',
    17: 'parlor_talk',
    20: 'window_south',
    22: 'out',
})

# Person 3: Old harbor friend Tom (afternoon & evening visitor)
h.person(35, 'man', {
    0: 'out',
    13: 'chart_read_s',
    16: 'ship_admire',
    18: 'window_bay',
    20: 'hearth_warm',
    22: 'out',
})

# ---------------------------------------------------------------------------------------------------- INI, openings & goals
ANGLE = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
box = '%.1f,%.1f,%.1f, %.1f,%.1f,%.1f' % (*local(X0, Y0, F - 0.3), *local(X1, Y1, H + 0.3))
p.zone_numbers = 'Rotation=%.3f' % (ANGLE % 360)
p.ini = '''[Indoor.OldHouseBayside]
Box=%s
Rotation=%.4f
Sky=4
Windows=1
''' % (box, ANGLE % 360)

p.street = local(5.95, DOOR_C, F)
p.opening((X1, DOOR_OPEN[0], F), (4.66, DOOR_OPEN[1], DOOR_OPEN[2]), axis=0)
for (a0, a1, z0, z1), ox in zip(EAST_WINDOWS, EAST_WINDOWS_OUT):
    p.opening((X1, a0, z0), (ox, a1, z1), axis=0)
for a0, a1, z0, z1 in SOUTH_WINDOWS:
    p.opening((a0, SOUTH_OUT_Y, z0), (a1, Y0, z1), axis=1)

p.goals = {name: local(x, y, F + 0.25) for name, (x, y) in {
    'door inside': (3.45, DOOR_C),
    'fireplace': (-0.55, -10.65),
    'sofa front': (0.25, -7.55),
    'sideboard': (-1.50, DOOR_C),
    'bookcase': (-0.30, -1.25),
    'chart table': (-0.55, -2.55),
    'south window': (2.45, -10.75),
    'east window': (3.55, -7.30),
}.items()}

EYES = [local(*q) for q in (
    (3.45, DOOR_C, F + 1.65),
    (1.80, -4.50, F + 1.65),
    (0.25, -5.20, F + 1.65),
    (2.85, -7.40, F + 1.65),
    (2.85, -9.80, F + 1.65),
    (-0.85, -9.80, F + 1.65),
    (-1.40, -5.80, F + 1.65),
    (-1.40, -2.40, F + 1.65),
    (1.65, -4.00, F + 1.65),
    (1.65, -1.25, F + 1.65),
    (3.45, -1.65, F + 1.65),
)]


def look(eye, target, size=(1280, 800), fov=72, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def pictures_out():
    folder = p.save()
    front = look((18.0, -5.6, -2.6), (4.6, -5.2, -3.4), (1280, 800), 60)
    front.save(os.path.join(folder, 'front.png'))
    above = look((0.95, -6.10, 12.5), (0.95, -6.08, F), (1280, 800), 56, cut=B.position[2] + H - 0.16)
    above.save(os.path.join(folder, 'above.png'))
    inside_1 = look((3.75, -3.85, F + 1.65), (-0.85, -9.35, F + 1.15), (1280, 800), 82)
    inside_1.save(os.path.join(folder, 'inside_1.png'))
    inside_2 = look((3.10, -10.55, F + 1.65), (-0.95, -2.80, F + 1.25), (1280, 800), 82)
    inside_2.save(os.path.join(folder, 'inside_2.png'))
    # Extra close-up views for checking fireplace, chart table, schooner sideboard
    fireplace_v = look((0.40, -8.35, F + 1.45), (-1.68, -11.45, F + 1.20), (1280, 800), 68)
    fireplace_v.save(os.path.join(folder, 'fireplace.png'))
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
