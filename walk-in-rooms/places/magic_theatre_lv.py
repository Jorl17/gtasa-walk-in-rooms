"""The small theatre of an ageing magician, in one shop unit of the white streamlined block vgslowbuild1 (lowbuild01_lvs) in Las
Venturas. Nobody could enter the building. We use the second bay from the west, behind its painted double doors and windows.

In the frame of the building (the street is at -y):

    foyer       behind the glass front: the ticket booth, the posters of forty years, a case with the first wand
    auditorium  24 red seats in four rows before a small stage, the velvet curtain half open
    stage       the top hat on its table, the cabinet for the vanishing lady, the sword box, the trap door, a painted moon
    backstage   through a real door beside the stage. From there one sees how the three tricks are made

The story, for those who look: Lottie Marsh is on every poster until 1967 and on none after. Her letter from 1968 hangs beside
the mirror and asks him to keep two seats for her. Two seats in the front row still have their RESERVED cards."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cut
import dff
import flat
import life
import scene
import sets
from place import Place

p = Place('MagicTheatreLV', 'lowbuild01_lvs', (2460.8, 1741.0), 100160)
B = p.building
assert np.allclose(B.rows, np.eye(3)), 'the building is turned now'
rng = random.Random(1953)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -5.12                                   # our floor. The pavement is at -5.2
BAY = (-14.88, -9.08)                       # the painted shop front that we replace
RECESS, PILASTER = -17.58, -17.78           # its plane, and the face of the building around it
YG = -17.52                                 # the glass of our front
YF = -17.40                                 # the inner face of the front wall
XD = -12.06                                 # the middle of the painted double door
X0, X1 = -16.05, -7.90                      # the side walls
XC = (X0 + X1) / 2
Y1, Y1B = -14.30, -14.18                    # the wall between foyer and auditorium
YP, YPB = -8.20, -8.08                      # the front of the stage, and the wall with the backstage door
SX0 = -14.60                                # the west edge of the stage. West of it is the passage to backstage
BY0, BY1 = -5.10, -2.00                     # backstage
HF, HA, HB = 2.89, 3.60, 3.00               # the ceilings: foyer, auditorium and stage, backstage
ST = F + 0.40                               # the floor of the stage
WAY = (XC - 0.75, XC + 0.75)                # the open way from the foyer into the auditorium
STAGE_DOOR = (-15.75, -14.86)               # the opening of the door to backstage
BOOTH_X, BOOTH_Y = -9.95, -15.95            # the west and the south side of the ticket booth
TRAP = (-11.95, -11.15, -6.35, -5.65)       # x, x, y, y
ROWS = (-9.60, -10.65, -11.70, -12.75)      # y of the seats of each row
CEN = -11.50                                # the middle of the hall: the stage is not quite in the middle of the room
LEFT = (CEN - 0.85, CEN - 1.45, CEN - 2.05)  # x of the seats of the two blocks
RIGHT = (CEN + 0.85, CEN + 1.45, CEN + 2.05)

# ------------------------------------------------------------------------------------------------------------- textures
for name, archive, texture in (('mt_wood', 'contachou1_lae2', 'mp_apt1_woodpanel'), ('mt_boards', 'cj_kitchen', 'cj_wood1'),
                               ('mt_carpet', 'carter_block_2', 'mp_motel_carpet1'), ('mt_velvet', 'lee_strip2', 'strip_curtain'),
                               ('mt_ceil', 'rybath', 'mp_apt1_ceiling')):
    p.texture(name, like=(archive, texture))
sets.glass(p)
GLASS = sets.CLEAR_GLASS


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, max(int(size), 8))


def text(d, at, words, face, size, fill, width):
    """Words centred on a point, made smaller until they fit the width."""
    f = font(face, size)
    while d.textlength(words, font=f) > width:
        size -= 2
        f = font(face, size)
    d.text(at, words, font=f, fill=fill, anchor='mm')


def aged(image, seed, strength=14):
    """Paper that has hung for years: stains, grain and darker edges."""
    r = np.random.default_rng(seed)
    a = np.asarray(image.convert('RGB'), float)
    h, w = a.shape[:2]
    stain = np.asarray(Image.fromarray(r.integers(60, 200, (7, 7), np.uint8)).resize((w, h), Image.BICUBIC), float)
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    edge = 1 - 0.18 * np.clip(np.maximum(abs(x), abs(y)) * 3 - 2, 0, 1)
    a = (a + (stain - 128)[..., None] * strength / 100 + r.normal(0, 4, (h, w, 1))) * edge[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def star(d, x, y, r, fill, points=5, inner=0.42):
    q = [(x + r * (1 if k % 2 == 0 else inner) * math.sin(k * math.pi / points),
          y - r * (1 if k % 2 == 0 else inner) * math.cos(k * math.pi / points)) for k in range(2 * points)]
    d.polygon(q, fill=fill)


def top_hat(d, x, y, s, fill, band):
    d.rectangle((x - s * 0.55, y - s * 1.2, x + s * 0.55, y), fill=fill)
    d.rectangle((x - s * 0.55, y - s * 0.3, x + s * 0.55, y - s * 0.08), fill=band)
    d.ellipse((x - s, y - s * 0.16, x + s, y + s * 0.2), fill=fill)


# The eight posters, one for about every five years. Each is 256 x 512 of one atlas.
CREAM, RED, INK, GOLD, NIGHT = (236, 224, 190), (166, 38, 30), (34, 28, 26), (214, 170, 70), (24, 30, 66)


def poster_1953(d):
    d.rectangle((0, 0, 255, 511), fill=CREAM)
    d.rectangle((10, 10, 245, 501), outline=INK, width=4)
    text(d, (128, 44), 'THE TOWN HALL', 'timesbd', 24, INK, 220)
    text(d, (128, 112), 'YOUNG', 'impact', 46, RED, 220)
    text(d, (128, 176), 'AMBROSE', 'impact', 70, RED, 224)
    text(d, (128, 248), 'VALE', 'impact', 92, RED, 224)
    top_hat(d, 128, 366, 52, INK, RED)
    text(d, (128, 402), 'and Miss Lottie Marsh', 'timesi', 26, INK, 220)
    text(d, (128, 446), 'Saturday 8 p.m.  50c', 'timesbd', 24, INK, 220)
    text(d, (128, 480), 'MAY 1953', 'times', 20, INK, 220)


def poster_1958(d):
    d.rectangle((0, 0, 255, 511), fill=NIGHT)
    d.ellipse((58, 118, 198, 258), fill=(240, 222, 150))
    d.ellipse((92, 98, 224, 230), fill=NIGHT)
    for x, y, r in ((40, 120, 9), (214, 280, 12), (60, 290, 7), (206, 90, 6), (130, 190, 14)):
        star(d, x, y, r, GOLD)
    text(d, (128, 42), 'VALE & LOTTIE', 'impact', 44, CREAM, 230)
    text(d, (128, 82), 'present', 'timesi', 24, GOLD, 220)
    text(d, (128, 322), 'The Girl', 'georgiaz', 40, CREAM, 230)
    text(d, (128, 368), 'and the Moon', 'georgiaz', 40, CREAM, 230)
    text(d, (128, 430), 'TWO SHOWS NIGHTLY', 'arialbd', 24, GOLD, 226)
    text(d, (128, 470), 'LAS VENTURAS  1958', 'arial', 20, CREAM, 220)


def poster_1961(d):
    d.rectangle((0, 0, 255, 511), fill=(238, 190, 52))
    for k in range(16):
        a, b = k * math.pi / 8, (k + 0.5) * math.pi / 8
        d.polygon([(128, 250), (128 + 420 * math.cos(a), 250 + 420 * math.sin(a)), (128 + 420 * math.cos(b), 250 + 420 * math.sin(b))], fill=(228, 120, 34))
    d.ellipse((24, 146, 232, 354), fill=CREAM, outline=INK, width=5)
    text(d, (128, 196), 'SEE HER', 'impact', 40, RED, 160)
    text(d, (128, 254), 'VANISH!', 'impact', 66, INK, 186)
    text(d, (128, 308), 'before your eyes', 'timesi', 22, INK, 160)
    d.rectangle((0, 20, 255, 100), fill=INK)
    text(d, (128, 60), 'AMBROSE VALE', 'impact', 46, (238, 190, 52), 236)
    d.rectangle((0, 410, 255, 492), fill=RED)
    text(d, (128, 434), 'with LOTTIE MARSH', 'arialbd', 24, CREAM, 236)
    text(d, (128, 468), 'State Tour - 1961', 'arial', 22, CREAM, 236)


def poster_1967(d):
    d.rectangle((0, 0, 255, 511), fill=(92, 40, 110))
    for k in range(11, 0, -1):
        colour = ((232, 110, 40), (214, 60, 110), (92, 40, 110))[k % 3]
        d.ellipse((128 - k * 24, 236 - k * 24, 128 + k * 24, 236 + k * 24), fill=colour)
    star(d, 128, 236, 62, (250, 220, 90), 8, 0.55)
    text(d, (128, 46), 'VALE AND', 'cooperblack', 40, CREAM, 236) if os.path.exists('C:/Windows/Fonts/cooperblack.ttf') else \
        text(d, (128, 46), 'VALE AND', 'georgiab', 40, CREAM, 236)
    text(d, (128, 90), 'LOTTIE', 'georgiab', 50, (250, 220, 90), 236)
    text(d, (128, 392), 'THE WONDER', 'georgiab', 32, CREAM, 236)
    text(d, (128, 430), 'HAPPENING', 'georgiab', 32, CREAM, 236)
    text(d, (128, 478), 'all summer 1967', 'georgiai', 24, (250, 220, 90), 230)


def poster_1971(d):
    d.rectangle((0, 0, 255, 511), fill=(232, 228, 214))
    d.rounded_rectangle((28, 92, 228, 396), 18, fill=CREAM, outline=INK, width=4)
    for x, y in ((56, 124), (200, 364)):
        star(d, x, y, 14, RED, 4, 0.35)
    for a in (-1, 1):  # two crossed swords behind a red diamond
        d.line((128 - 76 * a, 150, 128 + 66 * a, 338), fill=(120, 124, 132), width=9)
        d.line((128 + 46 * a, 346, 128 + 86 * a, 316), fill=GOLD, width=10)
    d.polygon([(128, 180), (178, 244), (128, 308), (78, 244)], fill=RED)
    text(d, (128, 46), 'VALE', 'ariblk', 64, INK, 230)
    text(d, (128, 432), 'THE SWORD BOX', 'ariblk', 30, RED, 236)
    text(d, (128, 470), 'He works alone - 1971', 'arial', 22, INK, 230)


def poster_1977(d):
    d.rectangle((0, 0, 255, 511), fill=(92, 58, 34))
    for k, colour in enumerate(((222, 150, 46), (204, 94, 34), (150, 52, 28))):
        d.arc((-110 + 26 * k, 120 + 26 * k, 366 - 26 * k, 560 - 26 * k), 180, 360, fill=colour, width=22)
    top_hat(d, 128, 360, 46, INK, (222, 150, 46))
    text(d, (128, 46), 'An evening of', 'georgiai', 30, CREAM, 230)
    text(d, (128, 90), 'WONDERS', 'georgiab', 48, (232, 168, 60), 236)
    text(d, (128, 412), 'Ambrose Vale', 'georgiab', 32, CREAM, 236)
    text(d, (128, 452), 'Wed to Sun. Doves too.', 'georgia', 20, CREAM, 230)
    text(d, (128, 484), '1977', 'georgia', 22, (232, 168, 60), 200)


def poster_1984(d):
    d.rectangle((0, 0, 255, 511), fill=(20, 16, 28))
    for y in range(300, 512, 26):
        d.line((0, y, 255, y), fill=(52, 196, 200), width=2)
    for x in range(-240, 500, 60):
        d.line((128 + (x - 128) * 0.25, 300, x, 511), fill=(52, 196, 200), width=2)
    d.polygon([(128, 130), (206, 270), (50, 270)], outline=(236, 60, 150), width=7)
    star(d, 128, 222, 30, (250, 230, 120))
    text(d, (128, 50), 'STILL', 'ariblk', 52, (236, 60, 150), 230)
    text(d, (128, 100), 'MAGIC', 'ariblk', 52, (52, 196, 200), 230)
    text(d, (128, 350), 'A. VALE', 'impact', 50, CREAM, 230)
    text(d, (128, 410), 'LIVE - NO TAPES', 'arialbd', 26, CREAM, 230)
    text(d, (128, 470), '1984', 'ariblk', 36, (236, 60, 150), 200)


def poster_1992(d):
    d.rectangle((0, 0, 255, 511), fill=(246, 222, 120))
    text(d, (128, 56), "VALE'S", 'impact', 56, INK, 224)
    text(d, (128, 112), 'THEATRE', 'impact', 50, INK, 224)
    d.line((30, 150, 226, 150), fill=INK, width=5)
    text(d, (128, 200), 'TWICE', 'ariblk', 46, INK, 224)
    text(d, (128, 252), 'NIGHTLY', 'ariblk', 46, INK, 224)
    text(d, (128, 330), '7 & 9', 'impact', 90, RED, 224)
    text(d, (128, 410), 'Seats $3', 'arialbd', 32, INK, 224)
    text(d, (128, 450), 'Wed - Sun', 'arialbd', 28, INK, 224)
    text(d, (128, 486), 'autumn 1992', 'arial', 20, INK, 224)


POSTERS = (poster_1953, poster_1958, poster_1961, poster_1967, poster_1971, poster_1977, poster_1984, poster_1992)
atlas = Image.new('RGB', (1024, 1024))
for k, draw in enumerate(POSTERS):
    sheet = Image.new('RGB', (256, 512))
    draw(ImageDraw.Draw(sheet))
    atlas.paste(aged(sheet, k + 1, 8 if k > 5 else 24 - 2 * k), ((k % 4) * 256, (k // 4) * 512))
p.texture('mt_posters', atlas)

# Every other paper and painted board, on one atlas. name -> its rectangle in pixels.
CELLS = {'price': (0, 0, 384, 512), 'letter': (384, 0, 896, 640), 'cabinet': (896, 0, 1024, 384), 'joke': (0, 512, 384, 704),
         'reserved': (0, 704, 256, 832), 'wand': (0, 832, 384, 928), 'collar': (0, 928, 384, 1024), 'note': (384, 640, 640, 768),
         'quiet': (640, 640, 896, 768), 'label': (896, 384, 1024, 512), 'doves': (384, 768, 640, 864), 'lights': (640, 768, 896, 1024)}
papers = Image.new('RGB', (1024, 1024), CREAM)


def cell(name, ground, draw, seed=None, strength=12):
    x0, y0, x1, y1 = CELLS[name]
    im = Image.new('RGB', (x1 - x0, y1 - y0), ground)
    draw(ImageDraw.Draw(im), x1 - x0, y1 - y0)
    papers.paste(im if seed is None else aged(im, seed, strength), (x0, y0))


def price(d, w, h):
    d.rectangle((10, 10, w - 11, h - 11), outline=GOLD, width=6)
    text(d, (w / 2, 60), 'ADMISSION', 'timesbd', 58, GOLD, w - 50)
    for k, (what, cost) in enumerate((('Grown-ups', '$3.00'), ('Children', '$1.50'), ('Over sixty', '$2.00'))):
        d.text((34, 140 + 62 * k), what, font=font('times', 38), fill=CREAM, anchor='lm')
        d.text((w - 34, 140 + 62 * k), cost, font=font('timesbd', 38), fill=CREAM, anchor='rm')
    text(d, (w / 2, 360), 'Shows at 7 and 9', 'timesi', 40, CREAM, w - 50)
    text(d, (w / 2, 416), 'Wednesday to Sunday', 'times', 32, CREAM, w - 50)
    text(d, (w / 2, 468), 'No flash photographs', 'times', 28, GOLD, w - 50)


BLUE_INK = (34, 46, 104)


def letter(d, w, h):
    lines = ('March 1968', '', 'Ambrose,', 'I am not coming back to the act.', 'It is not you. It is the box,', 'the nights, and my knees.',
             'My half of the doves is yours.', 'The spare key to the cabinet', 'is behind the moon.', '', 'Keep two seats at the front.',
             'Some Sunday I may bring', 'somebody to see you.', '', '                     Lottie')
    for k, line in enumerate(lines):
        d.text((34, 34 + 40 * k), line, font=font('Inkfree', 33), fill=BLUE_INK, anchor='lm')


def cabinet(d, w, h):
    d.rectangle((6, 6, w - 7, h - 7), outline=GOLD, width=6)
    d.rectangle((18, 18, w - 19, h - 19), outline=GOLD, width=2)
    d.ellipse((30, 58, 98, 126), fill=GOLD)
    d.ellipse((48, 50, 112, 114), fill=(66, 30, 92))
    for x, y, r in ((94, 160, 14), (38, 200, 10), (66, 250, 22), (92, 320, 11), (36, 338, 14)):
        star(d, x, y, r, GOLD)


def reserved(d, w, h):
    d.rectangle((5, 5, w - 6, h - 6), outline=RED, width=4)
    text(d, (w / 2, 48), 'RESERVED', 'timesbd', 46, RED, w - 24)
    text(d, (w / 2, 96), 'L. M.  -  2 seats', 'Inkfree', 26, BLUE_INK, w - 24)


def two_lines(first, second, face='timesbd', size=38, fill=INK, border=None):
    def draw(d, w, h):
        if border:
            d.rectangle((4, 4, w - 5, h - 5), outline=border, width=4)
        text(d, (w / 2, h * 0.33), first, face, size, fill, w - 28)
        text(d, (w / 2, h * 0.70), second, face, size * 0.8, fill, w - 28)
    return draw


def lights(d, w, h):
    for k, name in enumerate(('HOUSE', 'FOOTS', 'MOON', 'SPOT')):
        x = 32 + 64 * k
        d.text((x, 30), name, font=font('arialbd', 16), fill=CREAM, anchor='mm')
        d.rectangle((x - 5, 56, x + 5, 200), fill=(8, 8, 8))
        level = (90, 150, 70, 170)[k]
        d.rectangle((x - 20, level - 10, x + 20, level + 10), fill=(196, 190, 176))
    text(d, (w / 2, 232), 'MOON UP ON "LOTTIE"', 'Inkfree', 22, (240, 220, 120), w - 16)


cell('price', (46, 24, 30), price, 11)
cell('letter', (232, 226, 204), letter, 12)
cell('cabinet', (66, 30, 92), cabinet, 13, 20)
cell('joke', CREAM, two_lines('SAWN-IN-HALF LADIES', 'pay one admission only', border=RED), 14)
cell('reserved', (226, 212, 170), reserved, 15, 34)
cell('wand', CREAM, two_lines('His first wand', 'bought by mail order, 1951', 'timesi', 40), 16)
cell('collar', CREAM, two_lines('THISTLE  1962 - 1973', 'a patient rabbit', 'timesi', 36), 17)
cell('note', (244, 236, 150), two_lines('Knees up.', 'Count to eleven.', 'Inkfree', 40, BLUE_INK), 18)
cell('quiet', CREAM, two_lines('QUIET', 'the show is on', 'arialbd', 52, RED, RED), 19)
cell('label', (214, 120, 40), two_lines('GRAND', 'TOUR 61', 'ariblk', 32), 20, 30)
cell('doves', CREAM, two_lines('PEARL & OPAL', 'no bread, please', 'Inkfree', 36, BLUE_INK), 21)
cell('lights', (40, 38, 36), lights)
p.texture('mt_papers', papers)

marquee = Image.new('RGB', (1024, 256), (78, 16, 26))
d = ImageDraw.Draw(marquee)
d.rectangle((26, 26, 997, 229), outline=GOLD, width=6)
for x in range(16, 1020, 44):
    for y in (13, 243):
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 236, 168))
for y in range(57, 220, 46):
    for x in (13, 1011):
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 236, 168))
text(d, (512, 100), "VALE'S MAGIC THEATRE", 'georgiab', 92, CREAM, 920)
text(d, (512, 190), 'TWICE NIGHTLY  -  7 AND 9', 'georgia', 50, GOLD, 900)
p.texture('mt_marquee', marquee)


def moon_picture():
    """A moon as a scene painter does it: flat paint, soft craters, strokes of the brush."""
    n = 512
    r = np.random.default_rng(29)
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    away = np.hypot(x, y) / (n / 2)
    a = np.zeros((n, n, 3)) + (238, 224, 168)
    light = np.clip(1.06 - 0.34 * np.hypot(x + 70, y + 80) / (n / 2), 0.6, 1.08)
    a *= light[..., None]
    for cells, deep in ((5, 0.30), (11, 0.18), (29, 0.10)):
        patches = np.asarray(Image.fromarray(r.integers(0, 256, (cells, cells), np.uint8)).resize((n, n), Image.BICUBIC), float) / 255
        a *= (1 - deep * np.clip(patches - 0.45, 0, 1) * 1.8)[..., None]
    for cx, cy, cr in ((-60, 130, 27), (95, -55, 17), (-135, -40, 12), (40, 60, 10), (130, 90, 14), (-20, -150, 15)):
        d = np.hypot(x - cx, y - cy)
        side = ((x - cx) + (y - cy)) / (cr * 1.4)
        ring = np.clip(1 - abs(d - cr) / 6, 0, 1)
        a *= (1 + 0.16 * ring * np.clip(side, -1, 1))[..., None]
        a *= (1 - 0.09 * np.clip((cr - d) / 6, 0, 1))[..., None]
    strokes = np.asarray(Image.fromarray(r.integers(100, 156, (64, 10), np.uint8)).resize((n, n), Image.BICUBIC), float)
    a += (strokes - 128)[..., None] * 0.45
    a[(away > 0.94) & (away <= 0.975)] = (196, 160, 84)
    alpha = np.where(away <= 0.975, 255, 0)
    return Image.fromarray(np.dstack([a.clip(0, 255), alpha]).astype(np.uint8), 'RGBA')


p.texture('mt_moon', moon_picture(), plain=True)

# Stripes of the foyer and a night sky of gold stars in the hall.
a = np.zeros((128, 128, 3)) + (120, 40, 44)
for x in range(128):
    if x % 32 < 12:
        a[:, x] = (146, 58, 56)
    if x % 32 in (12, 13, 30, 31):
        a[:, x] = (190, 148, 92)
a += np.random.default_rng(4).normal(0, 4, (128, 128, 1))
p.texture('mt_stripe', Image.fromarray(a.clip(0, 255).astype(np.uint8)), plain=True)
night = Image.new('RGB', (256, 256), (26, 34, 66))
d = ImageDraw.Draw(night)
for x, y, r in ((34, 40, 9), (150, 22, 5), (96, 108, 6), (214, 92, 10), (50, 180, 5), (164, 168, 7), (232, 226, 5), (112, 232, 9)):
    star(d, x, y, r, (170, 142, 78))
p.texture('mt_night', aged(night, 31, 6), plain=True)

# Backstage: brick under many coats of green-grey paint.
r_ = np.random.default_rng(8)
wall = Image.new('RGB', (256, 256), (84, 88, 76))
d = ImageDraw.Draw(wall)
for row in range(16):
    for k in range(-1, 5):
        x = k * 64 + (row % 2) * 32
        shade = int(r_.integers(-7, 8))
        d.rectangle((x + 2, row * 16 + 2, x + 62, row * 16 + 14), fill=(122 + shade, 126 + shade, 108 + shade))
p.texture('mt_plaster', wall, plain=True)

# One palette for everything that only has a colour.
COLOURS = {'black': (22, 20, 22), 'white': (232, 230, 224), 'cream': (226, 212, 176), 'red': (160, 34, 32), 'wine': (104, 22, 30),
           'gold': (200, 160, 66), 'brass': (170, 132, 62), 'brown': (108, 70, 42), 'dark': (60, 40, 28), 'ply': (182, 148, 100),
           'steel': (150, 154, 160), 'purple': (70, 34, 96), 'blue': (40, 58, 120), 'green': (50, 96, 70), 'grey': (96, 94, 92),
           'alu': (196, 198, 200), 'bulb': (255, 244, 204), 'pink': (206, 118, 128), 'orange': (206, 112, 40), 'felt': (16, 14, 18),
           'velvet': (120, 24, 34), 'silver': (206, 210, 216), 'sky': (124, 168, 190), 'straw': (204, 180, 112), 'ticking': (170, 176, 196)}
NAMES = list(COLOURS)
swatches = Image.new('RGB', (256, 256))
for k, colour in enumerate(COLOURS.values()):
    swatches.paste(colour, ((k % 8) * 32, (k // 8) * 32, (k % 8) * 32 + 32, (k // 8) * 32 + 32))
p.texture('mt_palette', swatches, plain=True)

# ------------------------------------------------------------------------------------------------------------- the mesh
FOYER, HALL, STAGE, BACK, STREET, GLOW = (186, 150), (112, 100), (196, 180), (168, 140), (186, 110), (255, 250)
shell, things, stage, glass = flat.Model(p), flat.Model(p), flat.Model(p), flat.Model(p)


def paint(m, points, normal, colour, light, solid=False):
    k = NAMES.index(colour)
    at = ((k % 8) + 0.5) / 8, ((k // 8) + 0.5) / 8
    m.face(points, normal, 'mt_palette', lambda q: np.tile(at, (len(q), 1)), light, solid)


def block(m, low, high, colour, light, solid=False, skip=''):
    """A box in one colour. skip: faces to leave out, of 'xXyYzZ' for the low and high end of each axis."""
    for axis in range(3):
        a, b = [i for i in range(3) if i != axis]
        for value, side, code in ((low[axis], -1, 'xyz'[axis]), (high[axis], 1, 'XYZ'[axis])):
            if code in skip or code == 'z' and value < F + 1.1:
                continue
            q = np.full((4, 3), value, float)
            q[:, a] = [low[a], high[a], high[a], low[a]]
            q[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = side
            paint(m, q, n, colour, light, solid)


def rod(m, a, b, radius, colour, light, sides=4, solid=False):
    """A round or square bar from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    u = np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(along, u)
    ring = [radius * (u * math.cos(t) + v * math.sin(t)) for t in (np.arange(sides) + 0.5) * 2 * math.pi / sides]
    for k in range(sides):
        s, t = ring[k], ring[(k + 1) % sides]
        paint(m, [a + s, a + t, b + t, b + s], s + t, colour, light, solid)
    if radius > 0.02:
        paint(m, [a + s for s in ring], -along, colour, light)
        paint(m, [b + s for s in ring], along, colour, light)


def drum(m, x, y, z0, z1, radius, colour, light, sides=12, top=None, solid=False, bottom=False):
    ring = [(x + radius * math.cos(t), y + radius * math.sin(t)) for t in np.arange(sides) * 2 * math.pi / sides]
    for k in range(sides):
        a, b = ring[k], ring[(k + 1) % sides]
        paint(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y, 0), colour, light, solid)
    paint(m, [(*q, z1) for q in ring], (0, 0, 1), top or colour, light)
    if bottom:
        paint(m, [(*q, z0) for q in ring], (0, 0, -1), bottom if isinstance(bottom, str) else colour, light)


def card(m, centre, normal, wide, high, texture, rect=(0, 0, 1, 1), light=FOYER):
    """A flat picture that faces `normal` (level), with the part `rect` of the texture, never mirrored."""
    n = np.asarray(normal, float)
    right = np.cross(-n, (0, 0, 1.0))
    c = np.asarray(centre, float)
    up = np.array((0, 0, high / 2))
    q = [c - right * wide / 2 - up, c + right * wide / 2 - up, c + right * wide / 2 + up, c - right * wide / 2 + up]
    u0, v0, u1, v1 = rect
    uv = np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    table = {tuple(np.round(v, 4)): t for v, t in zip(q, uv)}
    m.face(q, n, texture, lambda pts: np.array([table[tuple(np.round(v, 4))] for v in pts]), light)


def paper(m, centre, normal, wide, high, name, light=FOYER):
    x0, y0, x1, y1 = CELLS[name]
    card(m, centre, normal, wide, high, 'mt_papers', ((x0 + 1) / 1024, (y0 + 1) / 1024, (x1 - 1) / 1024, (y1 - 1) / 1024), light)


def poster(m, k, centre, normal, wide, light=FOYER, frame='dark'):
    """Poster k in a thin frame, its back 1 cm before the wall."""
    u, v = (k % 4) / 4, (k // 4) / 2
    card(m, centre, normal, wide, wide * 2, 'mt_posters', (u + 0.002, v + 0.002, u + 0.248, v + 0.498), light)
    n = np.asarray(normal, float)
    side = np.abs(np.cross(n, (0, 0, 1.0)))
    c, deep = np.asarray(centre, float), np.abs(n)
    for offset, half_w, half_h in ((np.array((0, 0, wide + 0.012)), wide / 2 + 0.024, 0.012), (np.array((0, 0, -wide - 0.012)), wide / 2 + 0.024, 0.012),
                                   (side * (wide / 2 + 0.012), 0.012, wide), (-side * (wide / 2 + 0.012), 0.012, wide)):
        mid = c + offset - n * 0.002
        half = side * half_w + deep * 0.008 + np.array((0, 0, half_h))
        block(m, mid - half, mid + half, frame, light)


def surface(m, axis, at, a0, a1, z0, z1, facing, texture, light, repeat=1.0, holes=(), solid=True):
    """An upright wall in pieces of at most 2.5 m, so that its light has points to work with."""
    cuts = list(np.linspace(a0, a1, max(int(math.ceil((a1 - a0) / 2.5)), 1) + 1))
    for s0, s1 in zip(cuts, cuts[1:]):
        m.wall(axis, at, (s0, s1), z1, facing, texture, holes, uv=repeat, base=z0, solid=solid, light=light)


def level(m, x0, x1, y0, y1, z, up, texture, light, repeat=0.5, holes=(), solid=None):
    """A floor (up 1) or a ceiling (up -1). holes: (x, x, y, y)."""
    solid = up > 0 if solid is None else solid
    xs = sorted({x0, x1} | {min(max(h[i], x0), x1) for h in holes for i in (0, 1)} | set(np.arange(x0, x1, 3.0)))
    ys = sorted({y0, y1} | {min(max(h[i], y0), y1) for h in holes for i in (2, 3)} | set(np.arange(y0, y1, 3.0)))
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(ys, ys[1:]):
            if b - a < 1e-4 or e - c < 1e-4 or any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + e) / 2 < h[3] for h in holes):
                continue
            m.rect(2, z, (a, c), (b, e), up, texture, repeat, light, solid)


# ---------------------------------------------------------------------------------------------------- floors, walls, ceilings
# Foyer
level(shell, X0, X1, YF, Y1, F, 1, 'mt_carpet', FOYER, 0.6)
level(shell, *BAY, RECESS - 0.04, YF, F, 1, 'mt_carpet', FOYER, 0.6)
level(shell, X0, X1, YF, Y1, F + HF, -1, 'mt_ceil', (170, 140))
level(shell, *BAY, YG, YF, F + HF, -1, 'mt_ceil', (170, 140))
for a, b in ((X0, BAY[0]), (BAY[1], X1)):
    surface(shell, 1, YF, a, b, F, F + HF, 1, 'mt_stripe', FOYER)
surface(shell, 0, X0, YF, Y1, F, F + HF, 1, 'mt_stripe', FOYER)
surface(shell, 0, X1, YF, Y1, F, F + HF, -1, 'mt_stripe', FOYER)
surface(shell, 1, Y1, X0, X1, F, F + HF, -1, 'mt_stripe', FOYER, holes=[(*WAY, F, F + 2.35)])
shell.reveal(1, (*WAY, F, F + 2.35), Y1, Y1B, 'mt_wood', floor='mt_carpet')

# Auditorium: dark wood below, the night sky above
level(shell, X0, X1, Y1B, YP, F, 1, 'mt_carpet', HALL, 0.6)
level(shell, X0, X1, Y1B, YP, F + HA, -1, 'mt_ceil', (64, 60))
way = [(*WAY, F, F + 2.35)]
door_hole = [(*STAGE_DOOR, F, F + 2.05)]
for z0, z1, texture, light, repeat in ((F, F + 1.1, 'mt_wood', HALL, 0.9), (F + 1.1, F + HA, 'mt_night', (104, 94), 0.55)):
    surface(shell, 1, Y1B, X0, X1, z0, z1, 1, texture, light, repeat, way)
    surface(shell, 0, X0, Y1B, YP, z0, z1, 1, texture, light, repeat)
    surface(shell, 0, X1, Y1B, YP, z0, z1, -1, texture, light, repeat)
    surface(shell, 1, YP, X0, SX0, z0, z1, -1, texture, light, repeat, door_hole)
for low, high in (((X0, Y1B, F + 1.08), (X0 + 0.03, YP, F + 1.14)), ((X1 - 0.03, Y1B, F + 1.08), (X1, YP, F + 1.14))):
    block(shell, low, high, 'brass', HALL)

# The passage beside the stage
level(shell, X0, SX0, YPB, BY0, F, 1, 'mt_boards', BACK)
level(shell, X0, SX0, YPB, BY0, F + HA, -1, 'mt_ceil', (90, 80))
surface(shell, 1, YPB, X0, SX0, F, F + HA, 1, 'mt_plaster', (128, 110), 0.6, door_hole)
shell.reveal(1, (*STAGE_DOOR, F, F + 2.05), YP, YPB, 'mt_wood', floor='mt_boards')
surface(shell, 0, X0, YPB, BY0, F, F + HA, 1, 'mt_plaster', (128, 110), 0.6)
surface(shell, 0, SX0 - 0.12, YPB, -6.2, F, F + HA, -1, 'mt_plaster', (128, 110), 0.6)
surface(shell, 0, SX0, YP, -6.2, ST, F + HA, 1, 'mt_night', (150, 134), 0.55)
shell.rect(1, -6.2, (SX0 - 0.12, F), (SX0, F + HA), 1, 'mt_plaster', 0.6, BACK, True)

# Stage
level(stage, SX0, X1, YP, BY0, ST, 1, 'mt_boards', STAGE, 0.7, [TRAP])
level(stage, SX0, X1, YP, BY0, F + HA, -1, 'mt_ceil', (70, 64))
surface(stage, 1, YP, SX0, X1, F, ST, -1, 'mt_wood', HALL, 1.0)
surface(stage, 0, SX0, -6.2, BY0, F, ST, -1, 'mt_wood', BACK, 1.0)
surface(stage, 0, X1, YP, BY0, ST, F + HA, -1, 'mt_night', (150, 134), 0.55)
block(stage, (SX0, YP - 0.02, ST - 0.03), (X1, YP + 0.02, ST + 0.012), 'brass', STAGE)
# A step up for those who come from the seats, and one along the whole back for those who come from behind.
for x0, x1, y0, y1 in ((-9.05, X1, YP - 0.36, YP), (SX0, X1, BY0, BY0 + 0.34)):
    stage.rect(2, F + 0.2, (x0, y0), (x1, y1), 1, 'mt_boards', 0.7, BACK, True)
    front = y0 if y1 == YP else y1
    stage.rect(1, front, (x0, F), (x1, F + 0.2), -1 if front == y0 else 1, 'mt_wood', 1.0, BACK, True)
    stage.rect(0, x0, (y0, F), (y1, F + 0.2), -1, 'mt_wood', 1.0, BACK, True)
surface(stage, 1, BY0, SX0, X1, F, ST, 1, 'mt_wood', BACK, 1.0)

# Backstage
level(shell, X0, X1, BY0, BY1, F, 1, 'mt_boards', BACK)
level(shell, X0, X1, BY0, BY1, F + HB, -1, 'mt_ceil', (150, 126))
surface(shell, 1, BY1, X0, X1, F, F + HB, -1, 'mt_plaster', BACK, 0.6)
surface(shell, 0, X0, BY0, BY1, F, F + HB, 1, 'mt_plaster', BACK, 0.6)
surface(shell, 0, X1, BY0, BY1, F, F + HB, -1, 'mt_plaster', BACK, 0.6)
# Above the lower ceiling of backstage one sees the end of the higher ceiling of the stage.
for facing, at in ((-1, BY0), ):
    shell.rect(1, at, (X0, F + HB), (X1, F + HA), facing, 'mt_plaster', 0.6, (100, 86))


# The sides of the shop front, 18 cm deep. Painted like its frames.
for x, f in ((BAY[0], 1), (BAY[1], -1)):
    paint(shell, [(x, RECESS, F - 0.08), (x, YF, F - 0.08), (x, YF, F + HF), (x, RECESS, F + HF)], (f, 0, 0), 'alu', FOYER, True)

# ---------------------------------------------------------------------------------------------------- the front to the street
def frame(low, high):
    block(things, (low[0], YG - 0.035, low[1]), (high[0], YG + 0.035, high[1]), 'alu', STREET, solid=True)


def pane(x0, x1, z0, z1):
    for f in (1, -1):
        glass.rect(1, YG, (x0, z0), (x1, z1), f, GLASS, light=(200, 120), fit=True)
    glass.collide([(x0, YG, z0), (x1, YG, z0), (x1, YG, z1), (x0, YG, z1)], both=True)


DL, DR = XD - 0.92, XD + 0.92                   # the opening of the two doors, 3 cm inside each leaf
for x0, x1 in ((BAY[0], BAY[0] + 0.07), (DL - 0.07, DL), (DR, DR + 0.07), (BAY[1] - 0.07, BAY[1])):
    frame((x0, F - 0.08), (x1, F + HF))
for x0, x1 in ((BAY[0], DL), (DR, BAY[1])):
    frame((x0, F - 0.08), (x1, F + 0.14))
    frame((x0, F + 1.18), (x1, F + 1.24))
    pane(x0 + 0.07, x1 - 0.07, F + 0.14, F + 2.05)
frame((BAY[0], F + 2.05), (BAY[1], F + 2.15))
frame((BAY[0], F + HF - 0.08), (BAY[1], F + HF))
for x0, x1 in ((BAY[0] + 0.07, DL - 0.07), (DL, XD - 0.03), (XD + 0.03, DR), (DR + 0.07, BAY[1] - 0.07)):
    pane(x0, x1, F + 2.15, F + HF - 0.08)
frame((XD - 0.03, F + 2.15), (XD + 0.03, F + HF - 0.08))
level(shell, DL, DR, RECESS - 0.04, YF, F - 0.001, 1, 'mt_carpet', FOYER, 0.6)
# A bill pasted inside each side window.
for x in ((BAY[0] + DL) / 2, (BAY[1] + DR) / 2):
    for f in (-1, 1):
        u, v = 3 / 4, 1 / 2
        card(things, (x, YG + 0.001 * f, F + 1.63), (0, f, 0), 0.36, 0.72, 'mt_posters', (u + 0.002, v + 0.002, u + 0.248, v + 0.498), STREET)

# Outside: the sign above the canopy, and a poster case on each pilaster.
outside = flat.Model(p)
card(outside, (-11.98, PILASTER - 0.05, -0.02), (0, -1, 0), 5.6, 1.4, 'mt_marquee', light=(235, 235))
block(outside, (-14.83, PILASTER - 0.046, -0.75), (-9.13, PILASTER, 0.71), 'dark', STREET, skip='Y')
for x, k in ((-15.55, 1), (-8.40, 4)):
    block(outside, (x - 0.42, PILASTER - 0.04, F + 0.72), (x + 0.42, PILASTER, F + 2.36), 'brass', STREET, skip='Y')
    u, v = (k % 4) / 4, (k // 4) / 2
    card(outside, (x, PILASTER - 0.045, F + 1.54), (0, -1, 0), 0.76, 1.52, 'mt_posters', (u + 0.002, v + 0.002, u + 0.248, v + 0.498), STREET)

# ---------------------------------------------------------------------------------------------------- the foyer
# The case with the first wand and the rabbit's collar, against the west wall.
CX, CY0, CY1, CZ = X0 + 0.44, -16.55, -15.45, F + 0.86
for x in (X0 + 0.07, CX - 0.04):
    for y in (CY0 + 0.05, CY1 - 0.05):
        rod(things, (x, y, F), (x, y, CZ), 0.03, 'dark', FOYER)
block(things, (X0 + 0.02, CY0, CZ - 0.12), (CX, CY1, CZ), 'dark', FOYER, solid=True)
paint(things, [(X0 + 0.04, CY0 + 0.03, CZ + 0.004), (CX - 0.03, CY0 + 0.03, CZ + 0.004), (CX - 0.03, CY1 - 0.03, CZ + 0.004), (X0 + 0.04, CY1 - 0.03, CZ + 0.004)],
      (0, 0, 1), 'velvet', FOYER)
top = CZ + 0.3
for x in (X0 + 0.03, CX - 0.01):
    for y in (CY0 + 0.01, CY1 - 0.01):
        rod(things, (x, y, CZ), (x, y, top), 0.009, 'brass', FOYER)
for x in (X0 + 0.03, CX - 0.01):
    rod(things, (x, CY0 + 0.01, top), (x, CY1 - 0.01, top), 0.009, 'brass', FOYER)
for y in (CY0 + 0.01, CY1 - 0.01):
    rod(things, (X0 + 0.03, y, top), (CX - 0.01, y, top), 0.009, 'brass', FOYER)
for q, n in (([(X0 + 0.03, CY0, CZ), (CX, CY0, CZ), (CX, CY0, top), (X0 + 0.03, CY0, top)], (0, -1, 0)),
             ([(X0 + 0.03, CY1, CZ), (CX, CY1, CZ), (CX, CY1, top), (X0 + 0.03, CY1, top)], (0, 1, 0)),
             ([(CX, CY0, CZ), (CX, CY1, CZ), (CX, CY1, top), (CX, CY0, top)], (1, 0, 0)),
             ([(X0 + 0.03, CY0, top), (CX, CY0, top), (CX, CY1, top), (X0 + 0.03, CY1, top)], (0, 0, 1))):
    glass.face(q, n, GLASS, lambda pts: np.stack([pts[:, 0] + pts[:, 1], pts[:, 2]], 1), (200, 120))
glass.collide([(CX, CY0, F), (CX, CY1, F), (CX, CY1, top), (CX, CY0, top)], both=True)
rod(things, (X0 + 0.20, -16.42, CZ + 0.05), (X0 + 0.28, -16.00, CZ + 0.05), 0.011, 'black', FOYER, 6)          # the wand
for a, b in (((X0 + 0.20, -16.42), (X0 + 0.213, -16.35)), ((X0 + 0.267, -16.07), (X0 + 0.28, -16.00))):
    rod(things, (*a, CZ + 0.05), (*b, CZ + 0.05), 0.014, 'white', FOYER, 6)
ring = [(X0 + 0.24 + 0.085 * math.cos(t), -15.70 + 0.085 * math.sin(t), CZ + 0.03) for t in np.arange(13) * math.pi / 6]
for a, b in zip(ring, ring[1:]):                                                                                 # the collar
    rod(things, a, b, 0.016, 'red', FOYER)
drum(things, X0 + 0.24, -15.615, CZ + 0.015, CZ + 0.065, 0.026, 'gold', FOYER, 8)
for y, name in ((-16.21, 'wand'), (-15.70, 'collar')):                                                          # their cards
    q = [(CX - 0.035, y - 0.19, CZ + 0.01), (CX - 0.035, y + 0.19, CZ + 0.01), (CX - 0.13, y + 0.19, CZ + 0.075), (CX - 0.13, y - 0.19, CZ + 0.075)]
    x0, y0, x1, y1 = CELLS[name]
    uv = {tuple(np.round(v, 4)): t for v, t in zip(q, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])}
    things.face(q, (1, 0, 1), 'mt_papers', lambda pts, uv=uv: np.array([uv[tuple(np.round(v, 4))] for v in pts]) / 1024, FOYER)

# The posters of forty years, in the order of the years: west wall, then the back wall from left to right.
for k, y in enumerate((-16.42, -15.56)):
    poster(things, k, (X0 + 0.015, y, F + 1.85), (1, 0, 0), 0.54)
for k, x in zip((2, 3, 4), (-15.45, -14.45, -13.45)):
    poster(things, k, (x, Y1 - 0.015, F + 1.62), (0, -1, 0), 0.72)
poster(things, 5, (-10.68, Y1 - 0.015, F + 1.62), (0, -1, 0), 0.70)
poster(things, 6, (-8.55, Y1 - 0.015, F + 1.62), (0, -1, 0), 0.60)      # in her booth

# The ticket booth: a counter with a barred window to the west, a doorway to the south.
BH = F + 2.35
block(things, (BOOTH_X, BOOTH_Y, F), (BOOTH_X + 0.10, Y1, F + 1.0), 'brown', FOYER, solid=True)
block(things, (BOOTH_X - 0.14, BOOTH_Y, F + 1.0), (BOOTH_X + 0.55, Y1, F + 1.05), 'dark', FOYER, solid=True)
for y in (BOOTH_Y + 0.02, Y1 - 0.62, Y1 - 0.02):
    things.box((BOOTH_X + 0.012, y - 0.05, F + 0.1), (BOOTH_X - 0.012, y + 0.05, F + 0.92), 'mt_wood', 1.0, FOYER, False) if y < Y1 - 0.1 else None
for y0, y1 in ((BOOTH_Y, BOOTH_Y + 0.09), (Y1 - 0.09, Y1)):
    block(things, (BOOTH_X, y0, F + 1.05), (BOOTH_X + 0.10, y1, BH), 'brown', FOYER, solid=True)
block(things, (BOOTH_X, BOOTH_Y, F + 2.0), (BOOTH_X + 0.10, Y1, BH), 'brown', FOYER)
for y in np.arange(BOOTH_Y + 0.22, Y1 - 0.12, 0.16):
    low = F + 1.34 if abs(y - (BOOTH_Y + Y1) / 2) < 0.24 else F + 1.05                       # the gap for money and tickets
    rod(things, (BOOTH_X + 0.05, y, low), (BOOTH_X + 0.05, y, F + 2.0), 0.009, 'brass', FOYER)
rod(things, (BOOTH_X + 0.05, BOOTH_Y + 0.09, F + 1.34), (BOOTH_X + 0.05, Y1 - 0.09, F + 1.34), 0.012, 'brass', FOYER)
things.collide([(BOOTH_X + 0.05, BOOTH_Y, F + 1.0), (BOOTH_X + 0.05, Y1, F + 1.0), (BOOTH_X + 0.05, Y1, BH), (BOOTH_X + 0.05, BOOTH_Y, BH)], both=True)
block(things, (-8.33, BOOTH_Y, F), (X1, BOOTH_Y + 0.08, BH), 'brown', FOYER, solid=True)
block(things, (BOOTH_X, BOOTH_Y, F + 2.12), (-8.33, BOOTH_Y + 0.08, BH), 'brown', FOYER)
block(things, (BOOTH_X - 0.05, BOOTH_Y - 0.05, BH), (X1, Y1, BH + 0.07), 'dark', FOYER)
paper(things, (BOOTH_X - 0.004, (BOOTH_Y + Y1) / 2, F + 2.17), (-1, 0, 0), 0.80, 0.27, 'joke')
paper(things, (-8.11, BOOTH_Y - 0.004, F + 1.5), (0, -1, 0), 0.34, 0.45, 'price')
# Her things on the ledge: a roll of tickets, a cash tin, a lamp.
drum(things, BOOTH_X + 0.18, -15.55, F + 1.05, F + 1.10, 0.07, 'orange', FOYER, 10)
block(things, (BOOTH_X + 0.08, -14.62, F + 1.05), (BOOTH_X + 0.28, -14.40, F + 1.13), 'green', FOYER)

# The price board and a coat rack on the east wall.
paper(things, (X1 - 0.012, -16.65, F + 1.62), (-1, 0, 0), 0.66, 0.88, 'price')
block(things, (X1 - 0.02, -17.30, F + 1.68), (X1, -17.00, F + 1.76), 'dark', FOYER)
for y in (-17.24, -17.06):
    rod(things, (X1 - 0.02, y, F + 1.71), (X1 - 0.10, y, F + 1.74), 0.012, 'brass', FOYER)
def coat(points, light=FOYER):
    paint(things, [(X1 - 0.075 - d_, y, F + z) for y, z, d_ in points], (-1, 0, 0), 'brown', light)


coat([(-17.31, 0.80, 0.01), (-17.01, 0.80, 0.01), (-17.05, 1.62, 0.0), (-17.27, 1.62, 0.0)])                      # a forgotten coat
for a_, b_ in ((-17.27, -17.36), (-17.05, -16.96)):
    coat([(a_, 1.60, 0.005), (b_, 1.10, 0.02), (b_ + 0.07 if b_ < -17.2 else b_ - 0.07, 1.08, 0.02), (a_, 1.42, 0.005)], (160, 130))
coat([(-17.23, 1.62, 0.015), (-17.16, 1.45, 0.02), (-17.09, 1.62, 0.015), (-17.16, 1.71, 0.0)], (130, 110))


def drape(m, a, b, z0, z1, y, light, texture='mt_velvet', deep=0.09, facing=None):
    """Folds of velvet along x: a zigzag of narrow faces, seen from both sides."""
    n = max(int(round((b - a) / 0.14)), 2)
    xs = np.linspace(a, b, n + 1)
    ys = [y + (deep if i % 2 else 0) for i in range(n + 1)]
    for i in range(n):
        q = [(xs[i], ys[i], z0), (xs[i + 1], ys[i + 1], z0), (xs[i + 1], ys[i + 1], z1), (xs[i], ys[i], z1)]
        normal = np.array((ys[i + 1] - ys[i], -(xs[i + 1] - xs[i]), 0))
        for f in ((1, -1) if facing is None else (facing,)):
            shade = light if i % 2 else (int(light[0] * 0.75), int(light[1] * 0.75))
            m.face(q, normal * f, texture, lambda pts, z0=z0, z1=z1: np.stack([pts[:, 0] * 0.9, (z1 - pts[:, 2]) / (z1 - z0)], 1), shade)


# The red curtain in the way into the hall, tied back.
for a, b in ((WAY[0] + 0.01, WAY[0] + 0.22), (WAY[1] - 0.22, WAY[1] - 0.01)):
    drape(things, a, b, F, F + 2.3, Y1 + 0.02, (150, 130))
for x in (WAY[0] + 0.115, WAY[1] - 0.115):
    block(things, (x - 0.115, Y1 - 0.01, F + 1.05), (x + 0.115, Y1 + 0.13, F + 1.12), 'gold', FOYER)
block(things, (WAY[0], Y1 - 0.03, F + 2.3), (WAY[1], Y1, F + 2.47), 'velvet', FOYER)


def lamp(x, y, z, light=GLOW):
    """A round lamp flat under a ceiling."""
    drum(things, x, y, z - 0.06, z, 0.18, 'bulb', light, 10, bottom=True)


for x, y in ((-14.3, -15.8), (-10.9, -15.8)):
    lamp(x, y, F + HF)
lamp(-8.6, -14.9, BH, (255, 240))

# ---------------------------------------------------------------------------------------------------- the seats
seats = flat.Model(p)


def seat(x, y):
    """A red folding seat that looks at the stage (+y)."""
    light = (128, 112)
    block(seats, (x - 0.25, y - 0.20, F + 0.36), (x + 0.25, y + 0.22, F + 0.45), 'red', light)
    for z0, z1, inset, lean in ((0.40, 0.90, 0.0, 0.0), (0.90, 0.97, 0.05, 0.0)):
        block(seats, (x - 0.25 + inset, y - 0.30, F + z0), (x + 0.25 - inset, y - 0.20, F + z1), 'red', light)
    for x0, x1, z0, z1 in ((-0.19, -0.015, 0.50, 0.89), (0.015, 0.19, 0.50, 0.89)):        # two folds of the cloth, on the back
        q = [(x + x0, y - 0.303, F + z0), (x + x1, y - 0.303, F + z0), (x + x1, y - 0.303, F + z1), (x + x0, y - 0.303, F + z1)]
        paint(seats, q, (0, -1, 0), 'wine', light)
    block(seats, (x - 0.04, y - 0.18, F), (x + 0.04, y - 0.02, F + 0.36), 'black', light)
    seats.collide([(x - 0.28, y - 0.27, F), (x + 0.28, y - 0.27, F), (x + 0.28, y - 0.27, F + 0.95), (x - 0.28, y - 0.27, F + 0.95)], both=True)
    seats.collide([(x - 0.28, y - 0.25, F + 0.45), (x + 0.28, y - 0.25, F + 0.45), (x + 0.28, y + 0.2, F + 0.45), (x - 0.28, y + 0.2, F + 0.45)])


for y in ROWS:
    for xs in (LEFT, RIGHT):
        for x in xs:
            seat(x, y)
        for x in [min(xs) - 0.29] + [q + 0.29 for q in sorted(xs)]:      # the arms between the seats
            block(seats, (x - 0.035, y - 0.24, F + 0.60), (x + 0.035, y + 0.14, F + 0.66), 'dark', (140, 120))
            block(seats, (x - 0.022, y - 0.16, F), (x + 0.022, y - 0.04, F + 0.60), 'black', (110, 96))
for x in LEFT[:2]:                                                        # the two seats that are kept
    paper(seats, (x, ROWS[0] - 0.306, F + 0.76), (0, -1, 0), 0.34, 0.17, 'reserved', (190, 170))
    q = [(x - 0.17, ROWS[0] - 0.04, F + 0.456), (x + 0.17, ROWS[0] - 0.04, F + 0.456), (x + 0.17, ROWS[0] + 0.13, F + 0.456), (x - 0.17, ROWS[0] + 0.13, F + 0.456)]
    x0, y0, x1, y1 = CELLS['reserved']
    uv = {tuple(np.round(v, 4)): t for v, t in zip(q, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])}
    seats.face(q, (0, 0, 1), 'mt_papers', lambda pts, uv=uv: np.array([uv[tuple(np.round(v, 4))] for v in pts]) / 1024, (180, 160))

# ---------------------------------------------------------------------------------------------------- the walls of the hall
# Lamps with a warm shade, and between them posters of the best years.
for x, f in ((X0, 1), (X1, -1)):
    for y in (-13.2, -10.2):
        block(things, sorted_low := (min(x, x + 0.06 * f), y - 0.04, F + 1.95), (max(x, x + 0.06 * f), y + 0.04, F + 2.05), 'brass', HALL)
        drum(things, x + 0.11 * f, y, F + 2.03, F + 2.09, 0.045, 'brass', HALL, 8, bottom=True)
        drum(things, x + 0.11 * f, y, F + 2.09, F + 2.27, 0.09, 'straw', (255, 245), 10, top='bulb', bottom='bulb')  # the light under the shade
poster(things, 1, (X0 + 0.015, -12.0, F + 1.95), (1, 0, 0), 0.66, (150, 134), 'gold')
poster(things, 3, (X1 - 0.015, -11.7, F + 1.95), (-1, 0, 0), 0.66, (150, 134), 'gold')
# The piano that played for the act, against the west wall, and its stool.
PY0, PY1 = -11.25, -9.75
block(things, (X0, PY0, F), (X0 + 0.34, PY1, F + 1.22), 'dark', HALL, solid=True)
block(things, (X0 + 0.34, PY0, F + 0.62), (X0 + 0.58, PY1, F + 0.72), 'dark', HALL, solid=True)
for y in (PY0 + 0.02, PY1 - 0.08):
    block(things, (X0 + 0.50, y, F), (X0 + 0.56, y + 0.06, F + 0.62), 'dark', HALL)
    block(things, (X0 + 0.34, y, F + 0.72), (X0 + 0.58, y + 0.06, F + 0.78), 'brown', HALL)
block(things, (X0 + 0.36, PY0 + 0.09, F + 0.72), (X0 + 0.55, PY1 - 0.09, F + 0.735), 'white', HALL)
for k in range(28):
    if k % 7 not in (2, 6):
        y = PY0 + 0.115 + 0.047 * k
        block(things, (X0 + 0.36, y, F + 0.735), (X0 + 0.47, y + 0.024, F + 0.752), 'black', HALL)
paper(things, (X0 + 0.342, (PY0 + PY1) / 2, F + 1.0), (1, 0, 0), 0.34, 0.45, 'price', HALL) if False else None
q_ = [(X0 + 0.344, -10.68, F + 0.86), (X0 + 0.344, -10.32, F + 0.86), (X0 + 0.344, -10.32, F + 1.12), (X0 + 0.344, -10.68, F + 1.12)]
paint(things, q_, (1, 0, 0), 'cream', HALL)                                                                    # an open score
drum(things, X0 + 0.18, -10.0, F + 1.22, F + 1.36, 0.06, 'velvet', HALL, 8, top='gold')
for dx in (-0.11, 0.11):
    for dy in (-0.2, 0.2):
        rod(things, (X0 + 0.80 + dx, -10.5 + dy, F), (X0 + 0.80 + dx, -10.5 + dy, F + 0.45), 0.022, 'dark', HALL)
block(things, (X0 + 0.66, -10.75, F + 0.45), (X0 + 0.94, -10.25, F + 0.52), 'velvet', HALL, solid=True)
for y in (-10.75, -10.25):
    things.collide([(X0 + 0.66, y, F), (X0 + 0.94, y, F), (X0 + 0.94, y, F + 0.5), (X0 + 0.66, y, F + 0.5)], both=True)
things.collide([(X0 + 0.94, -10.75, F), (X0 + 0.94, -10.25, F), (X0 + 0.94, -10.25, F + 0.5), (X0 + 0.94, -10.75, F + 0.5)], both=True)

# A follow spot on its stand in the corner behind the last row.
SPX, SPY = -8.45, -13.65
for a in (0.3, 2.4, 4.5):
    rod(things, (SPX + 0.28 * math.cos(a), SPY + 0.28 * math.sin(a), F), (SPX, SPY, F + 0.45), 0.018, 'black', HALL)
rod(things, (SPX, SPY, F + 0.4), (SPX, SPY, F + 1.25), 0.025, 'steel', HALL)
rod(things, (SPX + 0.12, SPY - 0.22, F + 1.33), (SPX - 0.16, SPY + 0.28, F + 1.45), 0.13, 'black', HALL, 8)
rod(things, (SPX - 0.158, SPY + 0.277, F + 1.45), (SPX - 0.17, SPY + 0.30, F + 1.455), 0.11, 'bulb', (255, 220), 8)
things.collide([(SPX - 0.25, SPY, F), (SPX + 0.25, SPY, F), (SPX + 0.25, SPY, F + 1.5), (SPX - 0.25, SPY, F + 1.5)], both=True)

# ---------------------------------------------------------------------------------------------------- the stage
# The curtain, half open, with a valance above it.
drape(stage, SX0 + 0.02, -13.70, ST, F + 3.2, YP + 0.04, (170, 150))
drape(stage, -8.85, X1 - 0.02, ST, F + 3.2, YP + 0.04, (170, 150))
drape(stage, SX0 + 0.02, X1 - 0.02, F + 3.02, F + HA - 0.01, YP - 0.06, (140, 122), deep=0.07)
block(stage, (SX0, YP - 0.10, F + 2.98), (X1, YP + 0.02, F + 3.04), 'gold', (170, 150))
for x, s in ((-13.9, 1), (-8.65, -1)):
    block(stage, (x - 0.22, YP + 0.0, ST + 0.95), (x + 0.22, YP + 0.16, ST + 1.03), 'gold', STAGE)
for a_, b_ in ((SX0 + 0.02, -13.70), (-8.85, X1 - 0.02), (SX0 + 0.02, -13.95), (-8.45, X1 - 0.02)):
    y_ = YP + 0.08 if b_ in (-13.70,) or a_ == -8.85 else -6.18
    stage.collide([(a_, y_, ST), (b_, y_, ST), (b_, y_, ST + 2.6), (a_, y_, ST + 2.6)], both=True)
# Dark side curtains further back hide what is behind them.
for a, b in ((SX0 + 0.02, -13.95), (-8.45, X1 - 0.02)):
    drape(stage, a, b, ST, F + 3.2, -6.22, (60, 50))
# Black-red cloth across the back of the stage, so that the seats do not see into backstage. One gets through at both sides.
for a_, b_ in ((SX0 + 0.02, -14.25), (-13.20, -13.13), (-10.47, -9.20), (-8.30, X1 - 0.02)):
    if b_ - a_ > 0.2:
        drape(stage, a_, b_, ST, F + HA, -5.23, (58, 46))
    stage.collide([(a_, -5.14, ST), (b_, -5.14, ST), (b_, -5.14, ST + 2.6), (a_, -5.14, ST + 2.6)], both=True)
for a_, b_ in ((-14.35, -13.15), (-9.30, -8.20)):
    drape(stage, a_, b_, F + 2.6, F + HA, -5.23, (58, 46))
# Footlights: a tin shade towards the seats and a bulb behind it.
for x in np.arange(-13.2, -9.3, 0.62):
    block(stage, (x - 0.11, YP + 0.015, ST), (x + 0.11, YP + 0.045, ST + 0.10), 'brass', HALL)
    drum(stage, x, YP + 0.10, ST, ST + 0.075, 0.035, 'bulb', GLOW, 8)

# The moon, painted on a flat of black cloth at the back.
MY = -5.30
for f, colour, light in ((-1, 'felt', (120, 108)), (1, 'ply', BACK)):
    at = MY if f < 0 else MY + 0.06
    paint(stage, [(-13.12, at, ST), (-10.48, at, ST), (-10.48, at, ST + 2.75), (-13.12, at, ST + 2.75)], (0, f, 0), colour, light)
for x in (-13.15, -10.45):
    block(stage, (x - 0.03, MY, ST), (x + 0.03, MY + 0.06, ST + 2.75), 'ply', BACK)
block(stage, (-13.18, MY, ST + 2.75), (-10.42, MY + 0.06, ST + 2.81), 'ply', BACK)
card(stage, (-11.8, MY - 0.008, ST + 1.66), (0, -1, 0), 2.1, 2.1, 'mt_moon', light=(250, 235))
stage.collide([(-13.15, MY + 0.03, ST), (-10.45, MY + 0.03, ST), (-10.45, MY + 0.03, ST + 2.7), (-13.15, MY + 0.03, ST + 2.7)], both=True)
# Its back: the wooden frame, the braces, and the spare key of the cabinet on a nail.
for a, b in (((-13.1, ST + 0.15), (-10.5, ST + 0.15)), ((-13.1, ST + 1.4), (-10.5, ST + 1.4)), ((-13.1, ST + 2.62), (-10.5, ST + 2.62)),
             ((-13.1, ST + 0.15), (-11.8, ST + 1.4)), ((-11.8, ST + 1.4), (-10.5, ST + 2.62))):
    rod(stage, (a[0], MY + 0.08, a[1]), (b[0], MY + 0.08, b[1]), 0.035, 'brown', BACK)
ring = [(-12.55 + 0.035 * math.cos(t), MY + 0.125, ST + 1.30 + 0.035 * math.sin(t)) for t in np.arange(9) * math.pi / 4]
for a, b in zip(ring, ring[1:]):
    rod(stage, a, b, 0.008, 'brass', (210, 180))
rod(stage, (-12.55, MY + 0.125, ST + 1.265), (-12.55, MY + 0.125, ST + 1.15), 0.01, 'brass', (210, 180))
rod(stage, (-12.55, MY + 0.125, ST + 1.165), (-12.50, MY + 0.125, ST + 1.165), 0.009, 'brass', (210, 180))

# The table with the top hat. Between its front legs stands the mirror that makes people believe that one can see under it.
TX, TY = -12.1, -7.35
for x in (TX - 0.38, TX + 0.38):
    for y in (TY - 0.27, TY + 0.27):
        rod(stage, (x, y, ST), (x, y, ST + 0.76), 0.022, 'gold', STAGE)
block(stage, (TX - 0.43, TY - 0.32, ST + 0.76), (TX + 0.43, TY + 0.32, ST + 0.81), 'purple', STAGE, solid=True)
block(stage, (TX - 0.43, TY - 0.33, ST + 0.71), (TX + 0.43, TY - 0.30, ST + 0.77), 'gold', STAGE)
q = [(TX - 0.36, TY - 0.245, ST + 0.01), (TX + 0.36, TY - 0.245, ST + 0.01), (TX + 0.36, TY - 0.245, ST + 0.75), (TX - 0.36, TY - 0.245, ST + 0.75)]
half = [q[0], q[1], (q[1][0], q[1][1], ST + 0.34), (q[0][0], q[0][1], ST + 0.34)]
stage.face(half, (0, -1, 0), 'mt_boards', lambda pts: np.stack([pts[:, 0] * 0.7, -pts[:, 2] * 0.7], 1), (150, 134))   # it shows the floor again
paint(stage, [half[3], half[2], q[2], q[3]], (0, -1, 0), 'felt', (150, 134))                                          # and the dark cloth behind
paint(stage, [(x, y + 0.012, z) for x, y, z in q], (0, 1, 0), 'ply', BACK)
for x in (-0.36, 0.33):
    block(stage, (TX + x, TY - 0.235, ST + 0.01), (TX + x + 0.03, TY - 0.20, ST + 0.75), 'brown', BACK)
stage.collide(q, both=True)
block(stage, (TX - 0.34, TY - 0.23, ST + 0.30), (TX + 0.34, TY + 0.14, ST + 0.33), 'ply', BACK)          # the shelf behind it
drum(stage, TX - 0.18, TY - 0.03, ST + 0.33, ST + 0.47, 0.085, 'black', BACK, 10)                          # a second hat
for k, colour in enumerate(('red', 'orange', 'pink', 'blue', 'cream', 'red', 'orange')):                   # paper flowers
    x, y, z = TX + 0.10 + 0.05 * (k % 3), TY - 0.08 + 0.05 * (k // 3), ST + 0.40 + 0.03 * (k % 2)
    rod(stage, (TX + 0.18, TY - 0.02, ST + 0.34), (x, y, z), 0.006, 'green', BACK)
    drum(stage, x, y, z, z + 0.035, 0.035, colour, (210, 180), 6, bottom=True)
drum(stage, TX, TY, ST + 0.81, ST + 0.83, 0.17, 'black', STAGE, 14, bottom=True)                          # the hat
drum(stage, TX, TY, ST + 0.83, ST + 0.885, 0.112, 'red', STAGE, 14)
drum(stage, TX, TY, ST + 0.885, ST + 1.04, 0.11, 'black', STAGE, 14, top='felt')

# The sword box on two trestles.
SWX, SWY = -13.6, -6.9
for x in (SWX - 0.52, SWX + 0.52):
    for y in (SWY - 0.19, SWY + 0.19):
        rod(stage, (x, y + (0.07 if y > SWY else -0.07), ST), (x, y, ST + 0.60), 0.025, 'brown', STAGE)
    block(stage, (x - 0.04, SWY - 0.24, ST + 0.60), (x + 0.04, SWY + 0.24, ST + 0.65), 'brown', STAGE)
block(stage, (SWX - 0.75, SWY - 0.23, ST + 0.65), (SWX + 0.75, SWY + 0.23, ST + 1.08), 'blue', STAGE, solid=True)
for x in (SWX - 0.76, SWX - 0.02, SWX + 0.72):
    block(stage, (x, SWY - 0.24, ST + 0.645), (x + 0.04, SWY + 0.24, ST + 1.085), 'gold', STAGE)
for x in (SWX - 0.40, SWX + 0.36):
    star_ = [(x + (0.11 if k % 2 == 0 else 0.045) * math.sin(k * math.pi / 5), SWY - 0.235, ST + 0.87 + (0.11 if k % 2 == 0 else 0.045) * math.cos(k * math.pi / 5)) for k in range(10)]
    for k in range(10):
        paint(stage, [(x, SWY - 0.235, ST + 0.87), star_[k], star_[(k + 1) % 10]], (0, -1, 0), 'gold', STAGE)
for x, lean in ((SWX - 0.55, 0.10), (SWX - 0.22, -0.09), (SWX + 0.16, 0.08), (SWX + 0.55, -0.11)):
    a, b = np.array((x + lean, SWY, ST + 1.40)), np.array((x - lean, SWY, ST + 0.36))
    along = (b - a) / np.linalg.norm(b - a)
    rod(stage, a + along * 0.19, b, 0.011, 'silver', (220, 200))                     # the blade, out of the bottom
    rod(stage, a, a + along * 0.20, 0.018, 'dark', STAGE, 6)                          # the grip
    guard = a + along * 0.21
    rod(stage, guard - (0.08, 0, 0), guard + (0.08, 0, 0), 0.014, 'brass', STAGE)

# The cabinet for the vanishing lady. Its back is double: the outer one stands open and shows the space behind the inner one.
VX, VY = -10.05, -6.95
x0, x1, y0, y1 = VX - 0.48, VX + 0.48, VY - 0.40, VY + 0.38
block(stage, (x0, y0, ST + 2.05), (x1, y1, ST + 2.12), 'gold', STAGE)
block(stage, (x0 - 0.04, y0 - 0.04, ST), (x1 + 0.04, y1 + 0.02, ST + 0.09), 'gold', STAGE)
for a, b in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
    block(stage, (a, y0, ST + 0.09), (b, y1, ST + 2.05), 'purple', STAGE, solid=True)
paper(stage, (VX, y0, ST + 1.07), (0, -1, 0), 0.86, 1.96, 'cabinet', STAGE)
for x, f in ((x0 - 0.004, -1), (x1 + 0.004, 1)):
    paper(stage, (x, (y0 + y1) / 2, ST + 1.07), (f, 0, 0), 0.68, 1.96, 'cabinet', STAGE)
drum(stage, VX + 0.34, y0 - 0.02, ST + 1.05, ST + 1.11, 0.025, 'brass', STAGE, 8)
inner = y0 + 0.34                                                                # the inner back
paint(stage, [(x0 + 0.05, inner, ST + 0.09), (x1 - 0.05, inner, ST + 0.09), (x1 - 0.05, inner, ST + 2.05), (x0 + 0.05, inner, ST + 2.05)], (0, 1, 0), 'velvet', BACK)
paint(stage, [(x0 + 0.05, y0 + 0.01, ST + 0.09), (x0 + 0.05, inner, ST + 0.09), (x1 - 0.05, inner, ST + 0.09), (x1 - 0.05, y0 + 0.01, ST + 0.09)], (0, 0, 1), 'velvet', BACK)
block(stage, (x0 + 0.12, inner + 0.02, ST + 0.09), (x1 - 0.12, y1 - 0.04, ST + 0.22), 'straw', BACK)      # a cushion to kneel on
rod(stage, (VX - 0.18, inner + 0.05, ST + 1.25), (VX + 0.18, inner + 0.05, ST + 1.25), 0.018, 'brass', (210, 180))
paper(stage, (VX + 0.05, inner + 0.006, ST + 1.52), (0, 1, 0), 0.34, 0.17, 'note', (210, 180))
# The open back, turned on its hinge at the east side.
a = math.radians(102)
hinge = np.array((x1, y1, 0))
end = hinge + 0.90 * np.array((-math.cos(a), math.sin(a), 0))
q = [hinge + (0, 0, ST + 0.09), end + (0, 0, ST + 0.09), end + (0, 0, ST + 2.05), hinge + (0, 0, ST + 2.05)]
normal = np.cross(q[1] - q[0], (0, 0, 1))
paint(stage, q, normal, 'ply', BACK)
paint(stage, q, -normal, 'purple', STAGE)
stage.collide(q, both=True)
stage.collide([(x0, inner, ST), (x1, inner, ST), (x1, inner, ST + 2.05), (x0, inner, ST + 2.05)], both=True)
stage.collide([(x0, y0, ST), (x1, y0, ST), (x1, y0, ST + 2.05), (x0, y0, ST + 2.05)], both=True)

# The trap door: open, with the mattress below.
tx0, tx1, ty0, ty1 = TRAP
for axis, at, lo, hi, f in ((0, tx0, ty0, ty1, 1), (0, tx1, ty0, ty1, -1), (1, ty0, tx0, tx1, 1), (1, ty1, tx0, tx1, -1)):
    stage.rect(axis, at, (lo, F), (hi, ST), f, 'mt_wood', 1.0, (110, 96), True)
level(stage, tx0, tx1, ty0, ty1, F + 0.02, 1, 'mt_boards', (80, 70))
block(stage, (tx0 + 0.03, ty0 + 0.03, F + 0.02), (tx1 - 0.03, ty1 - 0.03, F + 0.17), 'ticking', (150, 130), solid=True, skip='')
for x in np.arange(tx0 + 0.1, tx1 - 0.08, 0.14):
    paint(stage, [(x, ty0 + 0.03, F + 0.172), (x + 0.035, ty0 + 0.03, F + 0.172), (x + 0.035, ty1 - 0.03, F + 0.172), (x, ty1 - 0.03, F + 0.172)],
          (0, 0, 1), 'blue', (150, 130))
paint(stage, [(tx0 + 0.03, ty0 + 0.03, F + 0.17), (tx1 - 0.03, ty0 + 0.03, F + 0.17), (tx1 - 0.03, ty1 - 0.03, F + 0.17), (tx0 + 0.03, ty1 - 0.03, F + 0.17)],
      (0, 0, 1), 'ticking', (150, 130), True)
lean = math.radians(100)
up = np.array((0, -math.cos(lean), math.sin(lean))) * (ty1 - ty0)
q = [np.array((tx0, ty1, ST)), np.array((tx1, ty1, ST)), np.array((tx1, ty1, ST)) + up, np.array((tx0, ty1, ST)) + up]
normal = np.cross(q[1] - q[0], q[2] - q[1])
normal *= -1 if normal[1] > 0 else 1
stage.face(q, normal, 'mt_wood', lambda pts: np.stack([pts[:, 0], -pts[:, 2]], 1), STAGE)        # the underside of the lid
stage.face([v + (0, 0.035, 0) for v in q], -normal, 'mt_boards', lambda pts: np.stack([pts[:, 0] * 0.7, -pts[:, 2] * 0.7], 1), BACK)
thick = np.array((0, 0.035, 0))
for i, j, side in ((2, 3, up), (1, 2, (1, 0, 0)), (3, 0, (-1, 0, 0))):                                        # its edges
    paint(stage, [q[i], q[j], q[j] + thick, q[i] + thick], side, 'brown', BACK)
for x in (tx0 + 0.12, tx1 - 0.12):
    block(stage, (x - 0.03, ty1 - 0.03, ST), (x + 0.03, ty1 + 0.05, ST + 0.02), 'steel', BACK)
rod(stage, (tx0 + 0.02, ty1, ST + 0.02), np.array((tx0 + 0.02, ty1, ST)) + up * 0.6, 0.012, 'steel', BACK)
stage.collide(q, both=True)

# ---------------------------------------------------------------------------------------------------- backstage
# The dressing table with bulbs around its mirror, against the north wall.
MX, MZ0, MZ1 = -13.0, F + 0.92, F + 1.72
block(things, (MX - 0.70, -2.50, F + 0.70), (MX + 0.70, BY1, F + 0.75), 'brown', BACK, solid=True)
for x in (MX - 0.66, MX + 0.66):
    for y in (-2.46, -2.05):
        rod(things, (x, y, F), (x, y, F + 0.70), 0.025, 'dark', BACK)
block(things, (MX - 0.60, -2.14, F + 0.75), (MX + 0.60, BY1, F + 0.86), 'dark', BACK)
for a, b in (((MX - 0.62, MZ0 - 0.11), (MX + 0.62, MZ0)), ((MX - 0.62, MZ1), (MX + 0.62, MZ1 + 0.11)), ((MX - 0.62, MZ0), (MX - 0.50, MZ1)),
             ((MX + 0.50, MZ0), (MX + 0.62, MZ1))):
    block(things, (a[0], BY1 - 0.07, a[1]), (b[0], BY1, b[1]), 'cream', BACK)
bulbs = [(x, MZ1 + 0.055) for x in np.linspace(MX - 0.56, MX + 0.56, 6)] + [(x, z) for x in (MX - 0.56, MX + 0.56) for z in np.linspace(MZ0 + 0.04, MZ1 - 0.16, 3)]
for x, z in bulbs:
    rod(things, (x, BY1 - 0.07, z), (x, BY1 - 0.12, z), 0.032, 'bulb', GLOW, 6)
    paint(things, [(x + 0.032 * math.cos(t), BY1 - 0.121, z + 0.032 * math.sin(t)) for t in np.arange(6) * math.pi / 3], (0, -1, 0), 'bulb', GLOW)
paint(things, [(MX - 0.50, BY1 - 0.02, MZ0), (MX + 0.50, BY1 - 0.02, MZ0), (MX + 0.50, BY1 - 0.02, MZ1), (MX - 0.50, BY1 - 0.02, MZ1)], (0, -1, 0), 'sky', (190, 160))
for x, colour, r, h in ((-0.48, 'white', 0.05, 0.07), (-0.37, 'red', 0.035, 0.09), (-0.27, 'pink', 0.045, 0.05), (0.30, 'sky', 0.03, 0.16), (0.42, 'black', 0.05, 0.06)):
    drum(things, MX + x, -2.30, F + 0.75, F + 0.75 + h, r, colour, BACK, 8)
drum(things, MX + 0.56, -2.20, F + 0.75, F + 0.92, 0.035, 'sky', BACK, 8)
for k in range(3):
    rod(things, (MX + 0.56, -2.20, F + 0.9), (MX + 0.56 + 0.05 * (k - 1), -2.22, F + 1.04), 0.006, 'green', BACK)
    drum(things, MX + 0.56 + 0.05 * (k - 1), -2.22, F + 1.04, F + 1.075, 0.028, 'red', BACK, 6, bottom=True)
rod(things, (MX - 0.15, -2.42, F + 0.765), (MX + 0.08, -2.36, F + 0.765), 0.012, 'brass', BACK)                  # a brush
# Her letter, pinned beside the mirror.
paper(things, (-11.95, BY1 - 0.012, F + 1.45), (0, -1, 0), 0.48, 0.60, 'letter', (200, 176))
drum(things, -11.95, BY1 - 0.022, F + 1.725, F + 1.745, 0.012, 'red', BACK, 6)

# The capes on their rail along the east wall.
rail = F + 1.85
rod(things, (X1 - 0.28, -4.60, rail), (X1 - 0.28, -2.35, rail), 0.018, 'steel', BACK, 6)
for y in (-4.60, -2.35):
    rod(things, (X1 - 0.28, y, rail), (X1 - 0.28, y, F), 0.022, 'steel', BACK)
    block(things, (X1 - 0.50, y - 0.03, F), (X1 - 0.06, y + 0.03, F + 0.05), 'steel', BACK)
for y, colour, lining, long in ((-4.28, 'black', 'red', 1.45), (-3.76, 'purple', 'gold', 1.35), (-3.20, 'velvet', 'black', 1.50), (-2.68, 'blue', 'silver', 1.30)):
    rod(things, (X1 - 0.28, y, rail), (X1 - 0.28, y, rail - 0.07), 0.006, 'steel', BACK)
    ys = np.linspace(-0.21, 0.21, 7)
    head = [(X1 - 0.28 + (0.035 if i % 2 else -0.035), y + q * 0.85, rail - 0.08) for i, q in enumerate(ys)]
    foot = [(X1 - 0.28 + (0.13 if i % 2 else -0.11), y + q * 1.15, rail - long) for i, q in enumerate(ys)]
    for i in range(6):
        q = [head[i], head[i + 1], foot[i + 1], foot[i]]
        shade = BACK if i % 2 else (132, 110)
        paint(things, q, (-1, 0, 0), colour, shade)
        paint(things, q, (1, 0, 0), lining, shade)
    block(things, (X1 - 0.33, y - 0.14, rail - 0.10), (X1 - 0.23, y + 0.14, rail - 0.055), lining, BACK)
things.collide([(X1 - 0.45, -4.62, F), (X1 - 0.45, -2.33, F), (X1 - 0.45, -2.33, rail), (X1 - 0.45, -4.62, rail)], both=True)

# The doves' cage on its stand, half under a cloth for the night.
DX, DY = -15.45, -2.55
drum(things, DX, DY, F, F + 0.04, 0.22, 'dark', BACK, 10)
rod(things, (DX, DY, F), (DX, DY, F + 0.80), 0.03, 'dark', BACK, 6)
drum(things, DX, DY, F + 0.80, F + 0.86, 0.34, 'brass', BACK, 14, bottom=True, solid=True)
bars = [(DX + 0.31 * math.cos(t), DY + 0.31 * math.sin(t)) for t in np.arange(16) * math.pi / 8]
for x, y in bars:
    rod(things, (x, y, F + 0.86), (x, y, F + 1.40), 0.006, 'brass', (210, 180))
    rod(things, (x, y, F + 1.40), (DX, DY, F + 1.64), 0.006, 'brass', (210, 180))
for a, b in zip(bars, bars[1:] + bars[:1]):
    rod(things, (*a, F + 1.40), (*b, F + 1.40), 0.008, 'brass', (210, 180))
rod(things, (DX - 0.26, DY, F + 1.10), (DX + 0.26, DY, F + 1.10), 0.012, 'brown', BACK)
drum(things, DX + 0.14, DY - 0.10, F + 0.86, F + 0.90, 0.06, 'sky', BACK, 8, top='straw')
for k in range(1, 6):                                                          # the cloth, pushed to the side of the wall
    s, t = bars[k % 16], bars[(k + 1) % 16]
    n = ((s[0] + t[0]) / 2 - DX, (s[1] + t[1]) / 2 - DY, 0)
    big = lambda q: (DX + (q[0] - DX) * 1.04, DY + (q[1] - DY) * 1.04)
    for f in (1, -1):
        m_ = (n[0] * f, n[1] * f, 0)
        paint(things, [(*big(s), F + 1.02), (*big(t), F + 1.02), (*big(t), F + 1.41), (*big(s), F + 1.41)], m_, 'purple', BACK)
        paint(things, [(*big(s), F + 1.41), (*big(t), F + 1.41), (DX, DY, F + 1.66)], (n[0] * f, n[1] * f, 0.6 * f), 'purple', BACK)
drum(things, DX, DY, F + 1.65, F + 1.72, 0.025, 'gold', BACK, 8)
for x, y, turn in ((DX - 0.11, DY, 0.5), (DX + 0.09, DY - 0.01, -2.4)):                                        # Pearl and Opal
    ahead = np.array((math.cos(turn), math.sin(turn), 0))
    c = np.array((x, y, F + 1.175))
    rod(things, c - ahead * 0.07, c + ahead * 0.05, 0.048, 'white', (230, 200), 6)
    rod(things, c + ahead * 0.035 + (0, 0, 0.055), c + ahead * 0.095 + (0, 0, 0.065), 0.028, 'white', (230, 200), 6)
    rod(things, c + ahead * 0.095 + (0, 0, 0.062), c + ahead * 0.125 + (0, 0, 0.055), 0.008, 'orange', (230, 200))
    rod(things, c - ahead * 0.07, c - ahead * 0.16 + (0, 0, -0.03), 0.022, 'cream', (230, 200))
paper(things, (X0 + 0.012, -2.55, F + 1.95), (1, 0, 0), 0.40, 0.15, 'doves', BACK)

# The trunk of the old tours.
block(things, (X0 + 0.04, -4.35, F), (X0 + 0.60, -3.35, F + 0.52), 'dark', BACK, solid=True)
for y in (-4.36, -3.88, -3.40):
    block(things, (X0 + 0.035, y, F), (X0 + 0.612, y + 0.06, F + 0.535), 'brass', BACK)
for y, z, w in ((-4.10, 0.30, 0.24), (-3.62, 0.24, 0.20)):
    paper(things, (X0 + 0.605, y, F + z), (1, 0, 0), w, w * 0.85, 'label', BACK)
drum(things, X0 + 0.32, -3.95, F + 0.535, F + 0.555, 0.17, 'black', BACK, 12)                                   # a hat box
drum(things, X0 + 0.32, -3.95, F + 0.555, F + 0.76, 0.14, 'cream', BACK, 12, top='wine')

# The box for sawing somebody in half, parted, on its bench against the north wall. The saw leans on it.
for x0_, x1_ in ((-10.55, -9.78), (-9.62, -8.85)):
    for x in (x0_ + 0.06, x1_ - 0.06):
        for y in (-2.48, -2.10):
            rod(things, (x, y, F), (x, y, F + 0.55), 0.025, 'dark', BACK)
    block(things, (x0_ + 0.005, -2.54, F + 0.55), (x1_ - 0.005, -2.06, F + 0.98), 'red', BACK, solid=True)     # the gold ends close it
    for x in (x0_, x1_ - 0.035):
        block(things, (x, -2.55, F + 0.545), (x + 0.035, -2.05, F + 0.985), 'gold', BACK)
for x, f in ((-10.554, -1), (-8.846, 1)):                                                           # the holes for head and feet
    paint(things, [(x, -2.30 + 0.11 * math.cos(t), F + 0.78 + 0.11 * math.sin(t)) for t in np.arange(10) * math.pi / 5], (f, 0, 0), 'felt', BACK)
paint(things, [(-9.77, -2.62, F + 0.02), (-9.62, -2.62, F + 0.02), (-9.57, -2.56, F + 0.90), (-9.66, -2.56, F + 0.90)], (0, -1, 0), 'silver', (210, 180))
for a_, b_ in (((-9.68, F + 0.88), (-9.70, F + 1.08)), ((-9.70, F + 1.08), (-9.55, F + 1.09)), ((-9.55, F + 1.09), (-9.54, F + 0.89)),
               ((-9.54, F + 0.89), (-9.68, F + 0.88))):
    rod(things, (a_[0], -2.565, a_[1]), (b_[0], -2.565, b_[1]), 0.018, 'brown', BACK)
poster(things, 0, (-10.55, BY1 - 0.015, F + 1.75), (0, -1, 0), 0.42, BACK)
poster(things, 1, (-9.95, BY1 - 0.015, F + 1.75), (0, -1, 0), 0.42, BACK)
# A coil of rope on a hook, and a spare piece of scenery.
block(things, (-8.82, BY1 - 0.08, F + 1.95), (-8.74, BY1, F + 2.02), 'dark', BACK)
for radius, y in ((0.23, -2.06), (0.19, -2.085)):
    loop = [(-8.78 + radius * math.cos(t), y, F + 1.74 + radius * math.sin(t)) for t in np.arange(13) * math.pi / 6]
    for a_, b_ in zip(loop, loop[1:]):
        rod(things, a_, b_, 0.018, 'straw', BACK)

# In the passage: the light board and a card for those who wait.
block(things, (X0, -6.75, F + 0.95), (X0 + 0.14, -5.95, F + 1.75), 'grey', BACK, solid=True)
paper(things, (X0 + 0.142, -6.35, F + 1.35), (1, 0, 0), 0.70, 0.70, 'lights', (210, 190))
rod(things, (X0 + 0.06, -6.35, F + 1.75), (X0 + 0.06, -6.35, F + HA), 0.02, 'black', BACK)
paper(things, (SX0 - 0.13, -7.3, F + 1.65), (-1, 0, 0), 0.44, 0.22, 'quiet', BACK)

for x, y, z in ((-15.35, -5.6, F + HA), (-14.4, -3.6, F + HB), (-9.8, -3.6, F + HB)):
    lamp(x, y, z, (255, 230))
for x, y in ((-12.0, -11.2),):
    drum(things, x, y, F + HA - 0.16, F + HA - 0.04, 0.22, 'bulb', (220, 190), 12, bottom=True)
    rod(things, (x, y, F + HA - 0.04), (x, y, F + HA), 0.02, 'brass', HALL)

# ---------------------------------------------------------------------------------------------------- the models
shell.make('ar_mtshell')
things.make('ar_mtthings')
stage.make('ar_mtstage')
seats.make('ar_mtseats')
glass_thing = glass.make('ar_mtglass')
glass_thing.flags = 0x200004
p.wall_sign([dff.merge(outside.parts())], (0, 0, 0), name='ar_mtsign')


def game_thing(number, at, turn):
    """A model of the game, turned counter-clockwise against the building, standing with its lowest point at `at`."""
    t = p.add(number, at)
    a_ = math.radians(turn)
    t.rows = np.array([[math.cos(a_), math.sin(a_), 0], [-math.sin(a_), math.cos(a_), 0], [0, 0, 1]]) @ B.rows
    t.position = t.position + (0, 0, B.position[2] + at[2] - min(t.world(q.v)[:, 2].min() for q in t.parts))
    return t


CHAIR = (MX, -3.18)
game_thing(2121, (*CHAIR, F), 180)                    # his chair looks at the mirror
BOOTH_SEAT = (-8.45, -15.05)
game_thing(2121, (*BOOTH_SEAT, F), 270)               # her chair looks at the ticket window
game_thing(2369, (BOOTH_X + 0.51, -15.79, F + 1.05), 270)          # the till, its keys to her. The origin of the model is at a corner

# A real mirror on the dressing table.
p.mirror('MagicTheatreLV', [p.world((x, BY1 - 0.045, z))[0] for x, z in ((MX - 0.50, MZ0), (MX + 0.50, MZ0), (MX + 0.50, MZ1), (MX - 0.50, MZ1))], 2.2)

# The doors: two of glass to the street, one of wood to backstage.
p.door('shop_narrow', (XD - 0.95, YG, F - 0.02), 0)
p.door('shop_narrow', (XD + 0.95, YG, F - 0.02), 180)
p.door('panel', (STAGE_DOOR[0] - 0.03, YP + 0.06, F - 0.02), 0)

# ---------------------------------------------------------------------------------------------------- the building
done = [q.keep([i for i in range(len(q.t)) if q.texture(i) != 'vgnmetalwall3_256']) for q in B.parts]      # the painted shop front goes
solid = B.collision
for low, high in (((X0, YF - 0.001, F - 0.06), (X1, BY1, F + HA)), ((BAY[0], PILASTER - 0.1, F - 0.06), (BAY[1], YF, F + HF))):
    solid = cut.collision(solid, low, high)
p.change_building(done, solid)
# Two occluders of the game stand inside this block, and would hide the room.
p.map_lines += ['NoOccluder=2459.43, 1734.57, 0.770373', 'NoOccluder=2464.62, 1745.28, 0.770373']

# ---------------------------------------------------------------------------------------------------- the zone and the people
centre = p.world((XC, (YF + BY1) / 2, F))[0]
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (centre[0] - (X1 - X0) / 2 - 0.2, centre[1] - (BY1 - YF) / 2 - 0.4, centre[2] - 0.9,
                                          centre[0] + (X1 - X0) / 2 + 0.2, centre[1] + (BY1 - YF) / 2 + 0.2, centre[2] + HA + 0.3)
p.ini = '''[Indoor.MagicTheatreLV]
Box=%s
Rotation=0.0000
NameText=Vale's Magic Theatre
Sky=4
Windows=1
''' % box

h = life.Home(p)
for name, x, y, z in (('street', XD, -19.0, F - 0.06), ('in', XD, -16.6, F), ('foyer', XC, -15.2, F), ('look', -10.6, -15.15, F),
                      ('booth_door', -8.90, -16.45, F), ('booth_in', -8.90, -15.62, F), ('aisle', XC, -13.6, F), ('aisle_in', CEN, -13.55, F),
                      ('row2', CEN, ROWS[1] + 0.51, F), ('row3', CEN, ROWS[2] + 0.51, F), ('west_back', -14.6, -13.6, F),
                      ('west_front', -14.6, -8.9, F), ('before_door', -15.3, -8.75, F), ('door', -15.3, -7.6, F), ('lights_way', -15.1, -6.35, F), ('passage', -15.2, -4.6, F),
                      ('back', -13.6, -4.3, F), ('mirror_turn', -12.0, -3.9, F), ('mirror_way', -12.0, -2.74, F), ('wing', -13.55, -5.6, ST), ('upstage', -12.6, -6.4, ST)):
    h.point(name, x, y, z)
h.link('street', 'in', 'foyer', 'aisle', 'aisle_in', 'row3', 'row2')
h.link('foyer', 'look')
h.link('in', 'booth_door', 'booth_in')
h.link('aisle', 'west_back', 'west_front', 'before_door', 'door', 'lights_way', 'passage', 'back', 'mirror_turn', 'mirror_way')
h.link('back', 'wing', 'upstage')
h.spot('booth', 'booth_in', BOOTH_SEAT, (-1, 0), 'at_table', F, up=0.08)
h.spot('lights', 'lights_way', (-15.45, -6.35), (-1, 0), 'look', F)
h.spot('mirror', 'mirror_way', CHAIR, (0, 1), 'at_table', F, up=0.08)
h.spot('stage', 'upstage', (-12.1, -6.78), (0, -1), 'talk', ST)
h.spot('posters', 'look', (-10.6, -14.95), (0, 1), 'look', F)
h.spot('seat_a', 'row2', (RIGHT[0], ROWS[1]), (0, 1), 'sit', F, up=0.08)
h.spot('seat_b', 'row3', (LEFT[0], ROWS[2]), (0, 1), 'at_table', F, up=0.08)
h.away(XD - 19.0, -19.0, F - 0.06)
h.away(XD + 19.0, -19.0, F - 0.06)
h.person(57, 'man', {0: 'out', 16: 'mirror', 19: 'stage', 20: 'mirror', 21: 'stage', 22: 'mirror', 23: 'out'})     # Ambrose Vale
h.person(196, 'woman', {0: 'out', 17: 'booth', 19: 'lights', 20: 'booth', 21: 'lights', 22: 'booth', 23: 'out'})    # tickets and lights
h.person(94, 'man', {0: 'out', 18: 'seat_a', 22: 'out'})
h.person(89, 'woman', {0: 'out', 18: 'posters', 19: 'seat_b', 22: 'out'})

# ---------------------------------------------------------------------------------------------------- what must work
p.opening((DL, RECESS - 0.02, F), (DR, YF, F + 2.05))
for a_, b_ in ((BAY[0], DL - 0.07), (DR + 0.07, BAY[1])):
    p.opening((a_, RECESS - 0.02, F + 0.14), (b_, YF, F + 2.05))
p.opening((BAY[0], RECESS - 0.02, F + 2.15), (BAY[1], YF, F + HF - 0.08))
p.opening((STAGE_DOOR[0], YP, F), (STAGE_DOOR[1], YPB, F + 2.05))
p.street = p.world((XD, -19.3, F + 0.5))[0]
p.goals = {name: p.world(q)[0] for name, q in {
    'foyer': (XC, -15.5, F + 0.3), 'at the case': (-15.1, -16.0, F + 0.3), 'in the booth': (-8.9, -15.6, F + 0.3),
    'ticket window': (-10.5, -15.1, F + 0.3), 'middle aisle': (CEN, -11.0, F + 0.3), 'before the stage': (CEN, -8.8, F + 0.3),
    'back of the hall': (-9.4, -13.6, F + 0.3), 'passage': (-15.3, -6.0, F + 0.3), 'dressing table': (-11.9, -3.0, F + 0.3),
    'by the capes': (-9.1, -3.6, F + 0.3), 'on the stage': (-11.2, -7.4, ST + 0.3), 'behind the cabinet': (-9.4, -5.7, ST + 0.3)}.items()}
EYES = [p.world(q)[0] for q in ((XD, -16.4, F + 1.65), (-13.9, -14.9, F + 1.65), (-9.9, -16.5, F + 1.65), (-8.7, -15.0, F + 1.4),
                                (XC, -13.6, F + 1.65), (-15.2, -10.5, F + 1.65), (-8.7, -10.5, F + 1.65), (XC, -8.9, F + 1.65),
                                (-15.3, -8.9, F + 1.65), (-15.3, -6.6, F + 1.65), (-14.0, -3.6, F + 1.65), (-9.6, -3.2, F + 1.65),
                                (-11.2, -7.4, ST + 1.65), (-9.2, -5.6, ST + 1.65), (-13.7, -5.7, ST + 1.65), (XD, -17.0, F + 1.65))]

# ---------------------------------------------------------------------------------------------------- pictures
STILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'MagicTheatreLV')


def sharpen():
    """The kit draws textures at 128 pixels, which makes every sign unreadable. Our pictures use more."""
    import txd
    small = txd.image
    scene.txd.image = lambda archive, texture: small(archive, texture, 1024 if archive == p.archive else 256)


def look(eye, target, size=(1600, 1000), fov=78, **kw):
    return scene.picture(p.things(), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


VIEWS = {'street': ((-9.0, -27.5, -3.2), (-12.2, -17.5, -2.6)), 'front': ((XD, -22.4, -3.5), (XD, -17.5, -3.4)),
         'foyer': ((-9.6, -17.1, F + 1.75), (-14.4, -14.6, F + 1.1)), 'booth': ((-12.9, -17.0, F + 1.7), (-8.6, -15.0, F + 1.2)),
         'case': ((-14.4, -15.3, F + 1.75), (-16.0, -16.05, F + 1.0)), 'hall': ((-9.3, -13.9, F + 2.2), (-12.6, -7.8, F + 0.9)),
         'stage': ((XC, -11.2, F + 1.9), (XC, -7.0, F + 1.2)), 'from_stage': ((-9.3, -7.6, ST + 1.7), (-13.2, -12.6, F + 0.4)),
         'tricks': ((-13.0, -5.4, ST + 2.0), (-11.5, -7.1, ST + 0.15)), 'piano': ((-13.3, -12.6, F + 1.8), (-16.0, -10.3, F + 0.8)), 'tricks2': ((-13.9, -5.55, ST + 1.75), (-10.6, -6.9, ST + 0.35)),
         'behind': ((-10.3, -5.42, ST + 1.75), (-9.95, -7.0, ST + 0.8)), 'window': ((-13.5, -14.6, F + 1.7), (-9.0, -17.5, F + 1.2)),
         'dressing': ((-10.4, -4.4, F + 1.75), (-13.3, -2.2, F + 1.05)), 'capes': ((-12.6, -4.6, F + 1.7), (-8.2, -3.0, F + 1.0)),
         'doves': ((-13.6, -4.7, F + 1.7), (-15.6, -2.8, F + 0.9)), 'passage': ((-15.3, -5.0, F + 1.7), (-15.4, -8.1, F + 1.1)),
         'letter': ((-11.95, -2.75, F + 1.5), (-11.95, -2.0, F + 1.44)), 'rows': ((-15.4, -13.8, F + 2.3), (-11.5, -10.0, F + 0.4))}


def plan():
    """The floor from above, with the ways of the doors."""
    mid = (XC, -9.7)
    return look((mid[0], mid[1] - 0.01, F + 17.0), (*mid, F), (900, 1600), 34, cut=B.position[2] + F + 2.05, swings=p)


def progress():
    """For the owner: the best views and the plan."""
    canvas = Image.new('RGB', (1600, 900), (20, 20, 20))
    canvas.paste(plan().resize((506, 900), Image.LANCZOS), (0, 0))
    for k, name in enumerate(('street', 'foyer', 'hall', 'stage', 'tricks', 'dressing')):
        im = look(*VIEWS[name], size=(1094, 684)).resize((547, 342), Image.LANCZOS).crop((0, 21, 547, 321))
        canvas.paste(im, (506 + (k % 2) * 547, (k // 2) * 300))
    canvas.save(os.path.join(STILL, 'progress.png'))


if __name__ == '__main__':
    print(p.save(), 'zone box:', box)
    if '--views' in sys.argv:
        sharpen()
        os.makedirs(os.path.join(STILL, 'tmp'), exist_ok=True)
        for name in sys.argv[sys.argv.index('--views') + 1:]:
            if name == 'plan':
                plan().save(os.path.join(STILL, 'tmp', 'plan.png'))
            elif name == 'progress':
                progress()
            elif name != '--check':
                look(*VIEWS[name]).save(os.path.join(STILL, 'tmp', name + '.png'))
    if '--views' not in sys.argv or '--check' in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        if '--views' not in sys.argv:
            progress()
