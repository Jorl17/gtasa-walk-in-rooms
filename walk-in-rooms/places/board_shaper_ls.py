"""Varela Surfboards: the workshop of a man who has shaped boards by hand since 1959, for a beach with hardly any waves. It is in the
garage under the flats at 915, on the street behind East Beach (`coast_apts`). The north garage bay has a shop front of the same green
boards, with a glass door and a window. The south bay keeps its garage door shut: behind it is the shaping bay, which has no window.

    shop          the finished boards by decade along the north wall, the wooden one above them, broken halves with the name of the wave,
                  the counter with the wax and the tide table, the armchair of the man who only talks
    shaping bay   blue walls, lights at bench height, a board half shaped on its stands, planes, blocks, templates, foam dust
    resin room    cans, rolls of coloured cloth, a board that dries, and under the rack the hill that fifty years of drips have built

The small story, for people who look: the board on the back wall has the name of everybody of the summer of 1971. It was never waxed.

Positions are in the frame of the building: +x is the street, +y is north."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import cut
import life
import music
import pictures
import scene
import sets
from place import Place

p = Place('BoardShaperLS', 'coast_apts', (2850, -1328), 100980)
rng = random.Random(59)

# ------------------------------------------------------------------------------------------------------------- the measures
F = -3.78                      # our floor, 11 cm above the drive
CL = F + 3.02                  # the ceiling, under the slab of the balcony
X0, X1 = -3.7, 4.25            # the back wall and the inner face of the front wall
OUT = 4.37                     # the plane of the painted garage doors
Y0, Y1 = -9.40, -1.02          # the two side walls
SPLIT = -4.95                  # the middle of the wall between the shop and the two work rooms
BAYX = -0.55                   # the middle of the wall between the resin room and the shaping bay
BAY_DOOR = (1.55, 2.60)        # the doorway from the shop into the shaping bay, along x
RESIN_DOOR = (-7.0, -5.95)     # the doorway from the bay into the resin room, along y
HEAD = F + 2.15
DOOR = (-2.72, -1.83)          # the opening of the street door, along y
WINDOW = (-4.78, -3.02)
SILL, WHEAD = F + 0.85, F + 2.12


def font(size, name='ariblk'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def fitted(d, text, size, name, width):
    f = font(size, name)
    while d.textlength(text, font=f) > width:
        size -= 1
        f = font(size, name)
    return f


INK, RED, BLUE, CREAM, PAPER, WHITE = (38, 34, 32), (170, 36, 30), (30, 52, 118), (242, 234, 208), (232, 226, 206), (255, 255, 255)


# ------------------------------------------------------------------------------------------------------------- textures
def noise(size, mean, spread, seed, blur=0.0, colour=(1, 1, 1)):
    r = np.random.default_rng(seed)
    a = np.clip(r.normal(mean, spread, size), 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return Image.merge('RGB', [im.point(lambda v, k=k: int(min(255, v * k))) for k in colour])


def planks(seed, mean, board=32):
    r = np.random.default_rng(seed)
    a = np.zeros((256, 256))
    for k in range(256 // board):
        tone = r.normal(mean, 9)
        grain = np.repeat(r.normal(0, 7, (board, 16)), 16, axis=1)
        a[k * board:(k + 1) * board] = tone + grain
        a[k * board] -= 55
        a[k * board:(k + 1) * board, int(r.integers(256))] -= 45
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


p.texture('bs_plaster', noise((128, 128), 226, 6, 1, 0.7), plain=True)
p.texture('bs_plank', planks(3, 205), plain=True)
p.texture('bs_wood', planks(4, 214, 64), plain=True)
p.texture('bs_plain', Image.new('RGB', (8, 8), (236, 236, 236)), plain=True)
p.texture('bs_conc', like=('int_kbsgarage3', 'bow_abattoir_conc2'))
sets.glass(p)


def footprint(d, at, heading, left, shade):
    """The mark of one shoe in the dust: a sole and a heel."""
    mark = Image.new('L', (64, 128), 0)
    m = ImageDraw.Draw(mark)
    m.ellipse((14, 8, 50, 76), fill=255)
    m.ellipse((17, 86, 47, 120), fill=255)
    for y in range(20, 68, 11):
        m.line((16, y, 48, y + (5 if left else -5)), fill=110, width=4)
    mark = mark.resize((28, 56), Image.LANCZOS).rotate(heading, expand=True, resample=Image.BICUBIC)
    d.paste(shade, (int(at[0] - mark.width / 2), int(at[1] - mark.height / 2)), mark)


def walk(im, points, shade, to_px, stride=0.34):
    """Footprints along a way of local points."""
    k = 0
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        side = np.array((-along[1], along[0]))
        for s in np.arange(0.1, length, stride):
            left = k % 2 == 0
            q = a + along * s + side * (0.09 if left else -0.09) + (rng.uniform(-.03, .03), rng.uniform(-.03, .03))
            footprint(im, to_px(q), math.degrees(math.atan2(along[1], along[0])) - 90 + rng.uniform(-9, 9), left, shade)
            k += 1


# The floor of the shaping bay: white dust, thick under the stands, with the ways that the shaper walks.
BX0, BX1, BY0, BY1 = BAYX + 0.05, X1, Y0, SPLIT - 0.05


def bay_floor():
    size = 1024
    r = np.random.default_rng(11)
    x, y = np.meshgrid(np.linspace(BX0, BX1, size), np.linspace(BY1, BY0, size))
    drift = Image.fromarray(np.clip(r.normal(128, 70, (12, 12)), 0, 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    thick = np.exp(-(((x - 1.8) / 2.2) ** 2 + ((y + 7.3) / 1.4) ** 2))
    dust = np.clip(0.66 + 0.34 * thick + (np.asarray(drift, float) - 128) / 900, 0, 1)
    concrete = r.normal(128, 6, (size, size))
    a = concrete[..., None] * (1 - dust[..., None]) + dust[..., None] * np.array((234, 232, 226))
    a += r.normal(0, 3.5, (size, size))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(700):                                    # shavings
        cx, cy = r.normal(1.8, 0.9), r.normal(-7.3, 0.55)
        u, v = (cx - BX0) / (BX1 - BX0) * size, (BY1 - cy) / (BY1 - BY0) * size
        a0, n = r.uniform(0, 6.3), r.uniform(3, 9)
        d.line((u, v + 2, u + n * math.cos(a0), v + 2 + n * math.sin(a0)), fill=(188, 184, 176), width=2)
        d.line((u, v, u + n * math.cos(a0), v + n * math.sin(a0)), fill=(252, 250, 244), width=3)
    to_px = lambda q: ((q[0] - BX0) / (BX1 - BX0) * size, (BY1 - q[1]) / (BY1 - BY0) * size)
    walk(im, [(2.05, -5.05), (2.0, -6.2), (3.5, -6.5), (3.6, -7.9), (2.6, -8.05), (1.3, -8.0), (0.2, -7.6), (0.15, -6.6),
              (1.1, -6.55), (2.4, -6.6)], (132, 126, 118), to_px)
    walk(im, [(0.3, -6.5), (-0.5, -6.45)], (138, 134, 128), to_px)
    walk(im, [(1.9, -7.95), (1.9, -8.55)], (128, 124, 118), to_px)
    return im


def resin_floor():
    """Old concrete with a skin of spilled resin, thick under the trestles and the rack."""
    r = np.random.default_rng(21)
    a = np.clip(r.normal(112, 7, (512, 512)), 0, 255)
    im = Image.fromarray(a.astype(np.uint8)).convert('RGB')
    layer = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tones = [(188, 132, 44), (52, 122, 128), (158, 74, 100), (70, 90, 140), (190, 166, 70), (176, 92, 52), (188, 170, 130), (150, 108, 60)]
    # the picture: left to right is the room from the back wall to the bay, top to bottom from the shop to the south wall
    for cx, cy, spread, count in ((250, 380, (120, 24), 500), (70, 190, (34, 70), 420), (300, 300, (130, 110), 130)):
        for _ in range(count):
            u, v = r.normal(cx, spread[0]), r.normal(cy, spread[1])
            c = tones[r.integers(len(tones))]
            s = r.exponential(2.2) + 1.2
            d.ellipse((u - s, v - s * 0.8, u + s, v + s * 0.8), fill=(*c, int(r.integers(120, 230))))
    return Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB')


p.texture('bs_dust', bay_floor(), plain=True)
p.texture('bs_drips', resin_floor(), plain=True)

# ---- the boards: eight prints on one sheet, the nose at the top
BOARD_W = 128
boards = Image.new('RGB', (1024, 1024), (220, 214, 200))


def print_wood():
    r = np.random.default_rng(31)
    a = np.zeros((1024, 128))
    for x0 in range(0, 128, 16):
        a[:, x0:x0 + 16] = r.normal(150, 20) + np.repeat(r.normal(0, 10, (64, 1)), 16, axis=0)
        a[:, x0] -= 40
    a[:, 58:70] -= 62
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return Image.merge('RGB', [im, im.point(lambda v: int(v * 0.68)), im.point(lambda v: int(v * 0.40))])


def print_base(colour):
    return Image.new('RGB', (128, 1024), colour)


def stringer(d, colour=(156, 118, 76), width=4):
    d.line((64, 0, 64, 1024), fill=colour, width=width)


def logo(im, y):
    """The shaper's badge: a pale oval that lies over the stringer."""
    d = ImageDraw.Draw(im)
    d.ellipse((34, y - 26, 94, y + 26), fill=(244, 238, 222), outline=INK, width=3)
    d.text((64, y - 6), 'VARELA', font=font(14, 'impact'), fill=INK, anchor='mm')
    d.text((64, y + 10), 'EAST BEACH', font=font(7, 'arialbd'), fill=INK, anchor='mm')


def board_1962():
    im = print_base((238, 232, 214))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 330, 127, 420), fill=(150, 46, 40))
    d.rectangle((0, 438, 127, 452), fill=(30, 70, 90))
    stringer(d)
    logo(im, 250)
    return im


def board_1968():
    """A tinted deck with two thin lines around it."""
    im = print_base((58, 128, 140))
    d = ImageDraw.Draw(im)
    for inset, c in ((12, CREAM), (20, (232, 170, 60))):
        d.rounded_rectangle((inset, inset * 3, 127 - inset, 1023 - inset * 2), 50, outline=c, width=4)
    stringer(d, (40, 90, 100))
    logo(im, 300)
    return im


def board_1973():
    """A sunburst from the airbrush."""
    a = np.zeros((1024, 128, 3))
    y = np.linspace(0, 1, 1024)[:, None]
    stops = [(0.0, (250, 226, 120)), (0.35, (246, 158, 40)), (0.62, (206, 60, 36)), (1.0, (92, 30, 60))]
    for c in range(3):
        a[..., c] = np.interp(y, [s for s, _ in stops], [v[c] for _, v in stops])
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for k in range(9):
        d.line((64, 1010, 64 + (k - 4) * 34, 600), fill=(250, 226, 120), width=5)
    stringer(d, (120, 60, 30), 3)
    logo(im, 260)
    return im


def board_1978():
    im = print_base((236, 232, 220))
    d = ImageDraw.Draw(im)
    for k, c in enumerate(((236, 190, 50), (222, 110, 36), (176, 50, 36))):
        d.polygon([(0, 560 + k * 46), (64, 440 + k * 46), (127, 560 + k * 46), (127, 600 + k * 46), (64, 480 + k * 46), (0, 600 + k * 46)], fill=c)
    stringer(d)
    logo(im, 250)
    return im


def board_1984():
    im = print_base((242, 242, 238))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (127, 0), (127, 230), (0, 390)], fill=(40, 70, 150))
    d.polygon([(0, 410), (127, 250), (127, 300), (0, 460)], fill=(210, 40, 40))
    d.polygon([(0, 1023), (127, 1023), (127, 760), (0, 900)], fill=(30, 30, 40))
    logo(im, 560)
    return im


def board_1992():
    """Neon, because the customers of this year want it."""
    r = random.Random(92)
    im = print_base((250, 232, 40))
    d = ImageDraw.Draw(im)
    for _ in range(46):
        x, y = r.randrange(128), r.randrange(1024)
        c = r.choice(((255, 40, 150), (30, 220, 210), (130, 40, 210), (255, 120, 20)))
        if r.random() < 0.5:
            d.polygon([(x, y), (x + r.randint(30, 70), y + r.randint(-20, 30)), (x + r.randint(-10, 30), y + r.randint(30, 80))], fill=c)
        else:
            d.line([(x - 40 + 20 * k, y + 16 * (k % 2)) for k in range(5)], fill=c, width=9)
    logo(im, 420)
    return im


def print_half_shaped():
    """A blank in work: the lower part still has its brown skin, the upper part is planed white, with the lines of the pencil."""
    r = np.random.default_rng(41)
    a = np.clip(r.normal(242, 4, (1024, 128)), 0, 255)
    im = Image.merge('RGB', [Image.fromarray(a.astype(np.uint8))] * 2 + [Image.fromarray(np.clip(a - 8, 0, 255).astype(np.uint8))])
    skin = noise((1024, 128), 208, 9, 42, 0.6, (1.04, 0.86, 0.58))
    mask = Image.new('L', (128, 1024), 0)
    m = ImageDraw.Draw(mask)
    m.polygon([(0, 470), (30, 520), (55, 505), (92, 600), (127, 560), (127, 1023), (0, 1023)], fill=255)
    im.paste(skin, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for x0, x1 in ((24, 6), (104, 122)):
        d.line([(x0, 90), (x1, 320), (x1, 480)], fill=(90, 90, 100), width=2)
    stringer(d, (170, 128, 80), 4)
    for y, text in ((170, "7'10"), (215, '21 3/4')):
        d.text((92, y), text, font=font(17, 'Inkfree'), fill=(70, 70, 90), anchor='mm')
    return im


for k, im in enumerate((print_wood(), board_1962(), board_1968(), board_1973(), board_1978(), board_1984(), board_1992(),
                        print_half_shaped())):
    boards.paste(im, (k * BOARD_W, 0))
p.texture('bs_boards', boards)
WOODEN, B62, B68, B73, B78, B84, B92, BLANK = range(8)


def signatures():
    """The board of the summer of 1971, with a name for everybody who was there."""
    r = random.Random(71)
    im = Image.new('RGB', (256, 1024), (240, 234, 214))
    d = ImageDraw.Draw(im)
    d.line((128, 0, 128, 1024), fill=(156, 118, 76), width=4)
    d.text((128, 196), 'SUMMER', font=font(40, 'impact'), fill=RED, anchor='mm')
    d.text((128, 240), "OF '71", font=font(40, 'impact'), fill=RED, anchor='mm')
    names = ['Dutch', 'Lorna', 'Big Ray', 'Kimo', 'Sandy', 'J.T.', 'Marisol', 'Pete', 'Teddy', 'Annie B.', 'Chuy', 'Frank', 'Dolores',
             'Moose', 'Gary', 'Little Ray', 'Connie', 'Hector', 'Wen', 'Bonnie', 'Skip', 'Raul', 'Peggy', 'Augie', 'Nan', 'Curtis',
             'Lupe', 'Mitch', 'Dee Dee', 'Sal', 'Rosie', 'Buddy']
    faces = ('Inkfree', 'segoesc', 'LHANDW', 'segoepr')
    inks = [(34, 40, 110), (30, 30, 30), (150, 36, 36), (30, 100, 70), (110, 40, 110)]
    for k, name in enumerate(names):
        column, row = k % 2, k // 2
        face, size, ink = r.choice(faces), r.randint(23, 29), r.choice(inks)
        while d.textlength(name, font=font(size, face)) > 82:          # no name reaches into the other column or over the edge
            size -= 1
        text = Image.new('RGBA', (100, 46), (0, 0, 0, 0))
        ImageDraw.Draw(text).text((50, 23), name, font=font(size, face), fill=(*ink, 255), anchor='mm')
        text = text.rotate(r.uniform(-7, 7), expand=True, resample=Image.BICUBIC)
        x, y = 82 + column * 92 + r.randint(-3, 3), 288 + row * 39 + r.randint(-3, 3)
        im.paste(text, (x - text.width // 2, y - text.height // 2), text)
    d.text((128, 924), 'never to be waxed', font=font(21, 'Inkfree'), fill=INK, anchor='mm')
    return im


p.texture('bs_signed', signatures())


def name_board():
    """The sign over the shut garage door: a board that lies on its side."""
    im = Image.new('RGB', (1024, 256), (238, 228, 200))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 40), fill=(46, 110, 122))
    d.rectangle((0, 214, 1023, 255), fill=(46, 110, 122))
    d.text((512, 104), 'VARELA SURFBOARDS', font=fitted(d, 'VARELA SURFBOARDS', 90, 'impact', 790), fill=(150, 46, 40), anchor='mm')
    d.text((512, 180), 'SHAPED BY HAND SINCE 1959', font=fitted(d, 'SHAPED BY HAND SINCE 1959', 44, 'arialbd', 740), fill=INK, anchor='mm')
    return im


p.texture('bs_name', name_board())

# ---- papers and cards, on one sheet
sheet = Image.new('RGB', (1024, 1024), CREAM)
CELLS = {}


def cell(name, x, y, image):
    sheet.paste(image, (x, y))
    CELLS[name] = (x, y, image.width, image.height)


def card(w, h, ground, lines, border=None):
    """lines: (text, height of its middle, size, colour, font)."""
    im = Image.new('RGB', (w, h), ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=max(3, w // 90))
    for text, at, size, colour, face in lines:
        d.text((w / 2, at), text, font=fitted(d, text, size, face, w * 0.88), fill=colour, anchor='mm')
    return im


def tide_table():
    """The printed table of the pier, with the few good days circled by hand."""
    im = Image.new('RGB', (512, 640), (236, 238, 232))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 511, 92), fill=(30, 70, 120))
    d.text((256, 34), 'TIDE TABLE 1992', font=font(42, 'impact'), fill=WHITE, anchor='mm')
    d.text((256, 72), 'EAST BEACH PIER, LOS SANTOS', font=font(20, 'arialbd'), fill=WHITE, anchor='mm')
    good = {0: (14,), 1: (2,), 2: (27,), 4: (9,), 7: (21, 22), 8: (3,), 10: (18,), 11: (6,)}      # nine days
    months = ('JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC')
    r = random.Random(9)
    for m, name in enumerate(months):
        y = 118 + m * 36
        if m % 2 == 0:
            d.rectangle((8, y - 17, 503, y + 17), fill=(218, 226, 230))
        d.text((42, y), name, font=font(20, 'arialbd'), fill=INK, anchor='mm')
        for day in range(1, 32):
            x = 78 + day * 13.6
            h = 4 + 6 * abs(math.sin((day + m * 2.6) * math.pi / 14.7))
            d.line((x, y + 8, x, y + 8 - h), fill=(120, 132, 150), width=5)
        for day in good.get(m, ()):
            x = 78 + day * 13.6 + r.randint(-2, 2)
            d.ellipse((x - 15, y - 16, x + 15, y + 15), outline=(190, 30, 24), width=4)
            d.text((x, y - 7), str(day), font=font(15, 'arialbd'), fill=(190, 30, 24), anchor='mm')
    d.text((256, 570), 'good ones this year: 9', font=font(40, 'Inkfree'), fill=(190, 30, 24), anchor='mm')
    d.text((256, 616), "(1991: 14.  1959: who counted?)", font=font(26, 'Inkfree'), fill=INK, anchor='mm')
    return im


cell('tide', 0, 0, tide_table())
cell('since', 512, 0, card(512, 150, (46, 110, 122), [('VARELA', 56, 84, CREAM, 'impact'), ('BY HAND SINCE 1959', 118, 34, CREAM, 'arialbd')], CREAM))
cell('wax', 512, 152, card(256, 196, (250, 240, 170), [('WAX', 46, 56, RED, 'ariblk'), ('cold water  75c', 108, 30, INK, 'Inkfree'),
                                                      ('warm water  75c', 146, 30, INK, 'Inkfree')], INK))
cell('cash', 768, 152, card(256, 196, PAPER, [('DINGS', 36, 38, BLUE, 'ariblk'), ('small  $8', 88, 34, INK, 'Inkfree'),
                                             ('big  $20', 128, 34, INK, 'Inkfree'), ('snapped: sorry', 168, 30, INK, 'Inkfree')], BLUE))
for k, year in enumerate((1959, 1962, 1968, 1973, 1978, 1984, 1988, 1992)):
    cell('y%d' % year, 512 + (k % 4) * 128, 352 + (k // 4) * 66, card(126, 62, PAPER, [(str(year), 32, 44, INK, 'Inkfree')], INK))
for k, (name, lines) in enumerate((('wave1', ('THE PIER SET', 'Feb. 1969')), ('wave2', ('THE ONLY ONE', 'of 1977')), ('wave3', ('THE JETTY', 'Aug. 1983')))):
    cell(name, k * 256, 660, card(254, 120, CREAM, [(lines[0], 42, 38, INK, 'Inkfree'), (lines[1], 88, 36, RED, 'Inkfree')], INK))
cell('cat1', 768, 660, card(256, 120, (190, 40, 40), [('CATALYST', 40, 44, WHITE, 'ariblk'), ('a few drops!', 90, 36, WHITE, 'Inkfree')], WHITE))
cell('resin', 0, 792, card(256, 150, (210, 214, 220), [('LAMINATING', 36, 34, BLUE, 'ariblk'), ('RESIN', 78, 44, BLUE, 'ariblk'),
                                                      ('5 GAL.', 122, 30, INK, 'arialbd')], BLUE))
cell('note', 260, 792, card(300, 220, (248, 238, 160), [('Nico:', 34, 36, INK, 'Inkfree'), ('sweep the bay', 84, 36, INK, 'Inkfree'),
                                                       ('NOT the prints', 130, 36, INK, 'Inkfree'), ("I can see where I've been", 180, 27, INK, 'Inkfree')]))
p.texture('bs_signs', sheet)


def old_photo(eye, target, caption):
    im = Image.new('RGB', (384, 320), (236, 230, 214))
    im.paste(pictures.photo(eye, target, (356, 254), radius=200, old=True, lod=True), (14, 14))
    ImageDraw.Draw(im).text((192, 294), caption, font=font(32, 'Inkfree'), fill=INK, anchor='mm')
    return im


def beach_photo(eye, target, caption, fov=60):
    """An old photo of the beach. The sea of the game is no model, so it is painted where a view meets the water first."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    middle = (eye + target) / 2
    things = [t for t in scene.around(middle[0], middle[1], 450, lod=True) if t.parts]
    w, h = 712, 508
    colour, depth = scene.view(things, eye, target, (w, h), fov)
    forward = (target - eye) / np.linalg.norm(target - eye)
    right = np.cross(forward, (0, 0, 1))
    right /= np.linalg.norm(right)
    focal = w / 2 / math.tan(math.radians(fov) / 2)
    across, up = np.meshgrid(np.arange(w) + 0.5 - w / 2, h / 2 - np.arange(h) - 0.5)
    ray = forward * focal + right * across[..., None] + np.cross(right, forward) * up[..., None]
    falls = ray[..., 2] < -1e-6
    reach = np.where(falls, -eye[2] / np.where(falls, ray[..., 2], -1), 1e9)
    far = np.where(falls, reach * focal, 1e9)
    water = falls & (far < depth)
    x, y = eye[0] + ray[..., 0] * reach, eye[1] + ray[..., 1] * reach
    ripple = np.sin(x * 0.55 + np.sin(y * 0.13) * 3) * np.sin(y * 0.31 + np.sin(x * 0.07) * 4)
    sea = np.array((62, 100, 124)) + ripple[..., None] * 8 + np.clip(far / 900, 0, 1)[..., None] * np.array((70, 60, 50))
    foam = water & (depth < 1e8) & (depth - far < np.clip(far * 0.02, 0.8, 5))
    a = np.where(water[..., None], np.where(foam[..., None], (232, 236, 238), sea), colour).astype(float)
    down = np.linspace(0, 1, h)[:, None, None]
    a = np.where((~water & (depth > 1e8))[..., None], (95, 140, 195) * (1 - down) + np.array((225, 230, 232)) * down, a)
    picture_ = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((356, 254), Image.LANCZOS)
    picture_ = ImageEnhance.Contrast(ImageEnhance.Brightness(picture_).enhance(1.15)).enhance(1.12)
    picture_ = ImageOps.colorize(ImageOps.grayscale(picture_), (45, 30, 18), (242, 226, 190)).filter(ImageFilter.GaussianBlur(0.6))
    im = Image.new('RGB', (384, 320), (236, 230, 214))
    im.paste(picture_, (14, 14))
    ImageDraw.Draw(im).text((192, 294), caption, font=font(32, 'Inkfree'), fill=INK, anchor='mm')
    return im


photos = Image.new('RGB', (1024, 512))
photos.paste(beach_photo((470, -1860, 12), (360, -2010, 2), "opening day, flat", 55), (0, 0))
photos.paste(old_photo((2930, -1700, 7), (2905, -1630, 8), "the pier road '64"), (512, 0))
p.texture('bs_photos', photos)

# ------------------------------------------------------------------------------------------------------------- the building
# The door and the window go through the painted garage door of the north bay, and the room behind both bays is opened.
parts, solid = list(p.building.parts), p.building.collision
solid = cut.collision(solid, (X0, Y0, F - 0.01), (X1, Y1, CL))
for y0, y1, z0, z1 in ((DOOR[0], DOOR[1], F - 0.08, F + 2.07), (WINDOW[0], WINDOW[1], SILL, WHEAD)):
    parts = [cut.part(q, (X1 - 0.05, y0 + 0.002, z0 + 0.002), (OUT + 0.08, y1 - 0.002, z1 - 0.002)) for q in parts]
    solid = cut.collision(solid, (X1 - 0.05, y0, max(z0, F - 0.01)), (OUT + 0.08, y1, z1))
p.change_building(parts, solid)

S = sets.Set(p, 'shell', (0, 0, 0), 270, 0)        # turned like this, a set has the coordinates of the building
m = S.mesh
GM = sets.Set(p, 'panes', (0, 0, 0), 270, 0)
g = GM.mesh


def collide(points):
    t = [(0, k, k + 1) for k in range(1, len(points) - 1)]
    pts = np.asarray(points, float)
    m.collision.add_faces(pts, t, 4)
    m.collision.add_faces(pts, [q[::-1] for q in t], 4)


def block(low, high):
    m.solid(tuple(low), tuple(high))


def box(low, high, texture='bs_plain', colour=WHITE, skip='', solid=False, tile=1.0, light=1.0):
    if low[2] < F + 1.1 and 'z' not in skip:
        skip += 'z'
    m.box(tuple(low), tuple(high), texture, colour, tile, solid, skip, light=light)


def rod(a, b, radius, colour=WHITE, texture='bs_plain', sides=6, caps=True, end=None):
    m.rod(a, b, radius, texture, colour, sides=sides, caps=caps, end_radius=end)


def wall(axis, at, a0, a1, facing, colour, holes=(), z0=F, z1=CL, texture='bs_plaster', tile=2.0, solid=True):
    """An upright wall at `at` of axis 0 or 1, from a0 to a1 along the other axis, with holes (a0, a1, z0, z1)."""
    along = sorted({a0, a1} | {min(max(h[i], a0), a1) for h in holes for i in (0, 1)})
    up = sorted({z0, z1} | {min(max(h[i], z0), z1) for h in holes for i in (2, 3)})
    for s0, s1 in zip(along, along[1:]):
        for t0, t1 in zip(up, up[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (t0 + t1) / 2 < h[3] for h in holes):
                continue
            c = np.full((4, 3), at, float)
            c[:, 1 - axis] = [s0, s1, s1, s0]
            c[:, 2] = [t0, t0, t1, t1]
            n = np.zeros(3)
            n[axis] = facing
            m.face(c, n, texture, colour, tile=tile, light=0.96 if axis else 0.88)
            if solid:
                collide(c)


def reveal(axis, a, b, c0, c1, z1, colour=(150, 110, 76)):
    """The two jambs and the head of a doorway through a wall of ours. axis: the axis through the wall, from a to b."""
    side = 1 - axis
    for s, f in ((c0, 1), (c1, -1)):
        q = np.zeros((4, 3))
        q[:, axis] = [a, b, b, a]
        q[:, side] = s
        q[:, 2] = [F, F, z1, z1]
        n = np.zeros(3)
        n[side] = f
        m.face(q, n, 'bs_wood', colour, tile=1.0)
        collide(q)
    q = np.zeros((4, 3))
    q[:, axis] = [a, a, b, b]
    q[:, side] = [c0, c1, c1, c0]
    q[:, 2] = z1
    m.face(q, (0, 0, -1), 'bs_wood', colour, tile=1.0)


def floor(x0, x1, y0, y1, z, texture, tile=2.0, colour=WHITE, fit=False, up=1, solid=True):
    q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    m.face(q, (0, 0, up), texture, colour, tile=tile, fit=fit, light=1.0 if up > 0 else 0.86)
    if solid and up > 0:
        collide(q)


def paper(name, centre, width, normal, height=None, texture='bs_signs', size=(1024, 1024), cell_=None, light=1.0):
    """A paper or a sign that is read from the side that `normal` points to."""
    x, y, w, h = cell_ or CELLS[name]
    height = height or width * h / w
    normal = np.asarray(normal, float)
    right = np.cross((0, 0, 1), normal)
    right /= np.linalg.norm(right)
    up = np.cross(normal, right)
    c = np.asarray(centre, float)
    q = [c + right * sx * width / 2 + up * sz * height / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    u0, v0, u1, v1 = (x + 0.5) / size[0], (y + 0.5) / size[1], (x + w - 0.5) / size[0], (y + h - 0.5) / size[1]
    m.face(q, normal, texture, WHITE, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=light)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# The half width of a board along its length, from the tail (0) to the nose (1), as a share of the widest place.
STATIONS = (0.0, 0.05, 0.15, 0.30, 0.45, 0.60, 0.74, 0.86, 0.95, 1.0)
OUTLINES = {'long': (0.50, 0.66, 0.84, 0.97, 1.0, 0.99, 0.92, 0.77, 0.52, 0.16),
            'pin': (0.06, 0.28, 0.62, 0.90, 1.0, 0.97, 0.85, 0.62, 0.32, 0.02),
            'short': (0.56, 0.72, 0.90, 1.0, 0.99, 0.91, 0.76, 0.54, 0.28, 0.02),
            'plank': (0.62, 0.80, 0.93, 0.99, 1.0, 1.0, 0.97, 0.90, 0.72, 0.36)}


def board(tail, along, deck, length, width, outline, art, thick=0.075, rocker=0.09, span=(0.0, 1.0), jag=False, texture='bs_boards',
          uv_of=None, rail=(228, 224, 212), tone=WHITE):
    """A surfboard. tail: the middle of its tail end. along: to the nose. deck: where its top looks. art: the number of the print.
    span: the part of the length that is there, for broken halves. Returns nothing."""
    tail = np.asarray(tail, float)
    along = unit(along)
    deck = unit(np.asarray(deck, float) - along * np.dot(deck, along))
    side = np.cross(along, deck)
    half = width / 2
    if uv_of is None:
        uv_of = lambda s, t: ((art * BOARD_W + 64 + s / half * 62) / 1024, (1 - t) * 1023 / 1024 + 0.0005)
    shape = OUTLINES[outline]
    stations = [t for t in STATIONS if span[0] < t < span[1]]
    stations = [span[0]] + stations + [span[1]]
    rows = []
    for t in stations:
        w = half * float(np.interp(t, STATIONS, shape))
        lift = rocker * max(0, t - 0.55) ** 2 / 0.2025 + rocker * 0.35 * max(0, 0.25 - t) ** 2 / 0.0625
        th = thick * (0.45 + 0.55 * math.sin(math.pi * (0.12 + 0.76 * t)))
        shift = [0.0, 0.0, 0.0]
        row = []
        for k, s in enumerate((-w, 0.0, w)):
            base = tail + along * (t * length + shift[k]) + deck * lift + side * s
            tt = min(max(t + shift[k] / length, 0), 1)
            row.append((base + deck * (th * (0.5 if k == 1 else 0.22)), base - deck * th * 0.42, uv_of(s, tt), uv_of(-s, tt)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i, j in ((0, 1), (1, 2)):               # the deck
            m.face([a[i][0], a[j][0], b[j][0], b[i][0]], deck + side * (-0.18 if i == 0 else 0.18), texture, tone,
                   uv=[a[i][2], a[j][2], b[j][2], b[i][2]], light=1.0 if deck[2] > 0.5 else 0.92 if i == 0 else 0.99)
        m.face([a[0][1], a[2][1], b[2][1], b[0][1]], -deck, texture, WHITE, uv=[a[0][3], a[2][3], b[2][3], b[0][3]], light=0.7)
        for k, out in ((0, -side), (2, side)):
            m.face([a[k][1], a[k][0], b[k][0], b[k][1]], out, 'bs_plain', rail, tile=1.0, light=0.82)
    for row, out, t in ((rows[0], -along, span[0]), (rows[-1], along, span[1])):
        if row[2][0] @ side - row[0][0] @ side < 0.04:
            continue
        if jag and (t == span[1] or t == span[0] > 0):     # where it snapped: splinters of different lengths
            points = [row[0], row[1], row[2]]
            edge = [(a[0] + (b[0] - a[0]) * f, np.add(a[2], np.subtract(b[2], a[2]) * np.array(f))) for a, b in
                    zip(points, points[1:]) for f in (0.0, 0.5)] + [(row[2][0], np.array(row[2][2]))]
            way = along if t == span[1] else -along
            for k, ((qa, ua), (qb, ub)) in enumerate(zip(edge, edge[1:])):
                reach = (0.16, 0.05, 0.11, 0.07)[k] if t == span[1] else (0.06, 0.15, 0.04, 0.12)[k]
                apex = qa + (qb - qa) * 0.3 + way * reach
                um = (np.array(ua) + np.array(ub)) / 2 - np.array((0, np.sign(way @ along) * reach / length))
                m.face([qa, qb, apex], deck, texture, tone, uv=[tuple(ua), tuple(ub), tuple(um)])
                m.face([qa - deck * 0.012, qb - deck * 0.012, apex], way + deck * 0.3, 'bs_plaster', (236, 214, 150), tile=0.3)
        broken = jag and (t == span[1] or t == span[0] > 0)
        for i, j in ((0, 1), (1, 2)):
            m.face([row[i][1], row[i][0], row[j][0], row[j][1]], out, 'bs_plaster' if broken else 'bs_plain',
                   (236, 214, 150) if broken else rail, tile=0.3, light=0.9)


# ------------------------------------------------------------------------------------------------------------- the shell
SHOP, BLUE_WALL, RESIN_WALL = (222, 210, 182), (58, 100, 148), (176, 184, 164)
T = 0.05
door_hole = (DOOR[0], DOOR[1], F, F + 2.07)
window_hole = (WINDOW[0], WINDOW[1], SILL, WHEAD)
bay_hole = (BAY_DOOR[0], BAY_DOOR[1], F, HEAD)
resin_hole = (RESIN_DOOR[0], RESIN_DOOR[1], F, HEAD)
# shop
floor(X0, X1, SPLIT + T, Y1, F, 'bs_plank', 2.2, (176, 142, 110))
wall(1, Y1, X0, X1, -1, SHOP)
wall(1, SPLIT + T, X0, X1, 1, SHOP, [bay_hole])
wall(0, X0, SPLIT + T, Y1, 1, SHOP)
wall(0, X1, SPLIT + T, Y1, -1, SHOP, [door_hole, window_hole])
# shaping bay
floor(BAYX + T, X1, Y0, SPLIT - T, F, 'bs_dust', fit=True)
wall(1, Y0, BAYX + T, X1, 1, BLUE_WALL)
wall(1, SPLIT - T, BAYX + T, X1, -1, BLUE_WALL, [bay_hole])
wall(0, X1, Y0, SPLIT - T, -1, BLUE_WALL)
wall(0, BAYX + T, Y0, SPLIT - T, 1, BLUE_WALL, [resin_hole])
# resin room
floor(X0, BAYX - T, Y0, SPLIT - T, F, 'bs_drips', fit=True)
wall(1, Y0, X0, BAYX - T, 1, RESIN_WALL)
wall(1, SPLIT - T, X0, BAYX - T, -1, RESIN_WALL)
wall(0, X0, Y0, SPLIT - T, 1, RESIN_WALL)
wall(0, BAYX - T, Y0, SPLIT - T, -1, RESIN_WALL, [resin_hole])
floor(*BAY_DOOR, SPLIT - T, SPLIT + T, F, 'bs_wood', 1.0, (150, 116, 84))
floor(BAYX - T, BAYX + T, *RESIN_DOOR, F, 'bs_wood', 1.0, (150, 116, 84))
reveal(1, SPLIT - T, SPLIT + T, *BAY_DOOR, HEAD)
reveal(0, BAYX - T, BAYX + T, *RESIN_DOOR, HEAD)
floor(X0, X1, Y0, Y1, CL, 'bs_plaster', 2.0, (214, 208, 196), up=-1, solid=False)

# The way of the shaper goes on in the shop: white prints that fade.
for k in range(6):
    x, y = (1.93 if k % 2 else 2.17) + rng.uniform(-.02, .02), -4.72 + k * 0.3
    tone = tuple(int(232 - (232 - c) * k / 7) for c in (176, 142, 110))
    for dy, long, wide in ((0.0, 0.055, 0.045), (0.14, 0.085, 0.056)):
        m.face([(x + wide * math.cos(q), y + dy + long * math.sin(q), F + 0.004) for q in np.arange(8) * math.pi / 4], (0, 0, 1), 'bs_plaster',
               tone, tile=0.3, light=1.0)

# A skirting of boards around the shop, as high as a knee.
for a, b in ((X0, BAY_DOOR[0]), (BAY_DOOR[1], X1)):
    box((a, SPLIT + T, F), (b, SPLIT + T + 0.02, F + 0.14), 'bs_wood', (130, 96, 68), skip='y')
box((X0, SPLIT + T, F), (X0 + 0.02, Y1, F + 0.14), 'bs_wood', (130, 96, 68), skip='x')
box((X0, Y1 - 0.02, F), (X1, Y1, F + 0.14), 'bs_wood', (130, 96, 68), skip='Y')

# ---- the street front: the reveals of the door and the window, the green frames, and the glass
GREEN, PALE = (122, 140, 108), (222, 224, 210)
for y0, y1, z0, z1 in (door_hole, window_hole):
    for y, f in ((y0, 1), (y1, -1)):
        m.face([(X1, y, z0), (OUT, y, z0), (OUT, y, z1), (X1, y, z1)], (0, f, 0), 'bs_wood', PALE, tile=1.0)
    for z, f in ((z0, 1), (z1, -1)):
        q = [(X1, y0, z), (OUT, y0, z), (OUT, y1, z), (X1, y1, z)]
        m.face(q, (0, 0, f), 'bs_wood', PALE, tile=1.0)
        if f > 0:
            collide(q)
y0, y1 = WINDOW
for low, high in (((4.34, y0 - 0.07, SILL - 0.07), (4.41, y1 + 0.07, SILL)), ((4.34, y0 - 0.07, WHEAD), (4.41, y1 + 0.07, WHEAD + 0.07)),
                  ((4.34, y0 - 0.07, SILL), (4.41, y0, WHEAD)), ((4.34, y1, SILL), (4.41, y1 + 0.07, WHEAD)),
                  ((4.29, (y0 + y1) / 2 - 0.02, SILL), (4.35, (y0 + y1) / 2 + 0.02, WHEAD))):
    box(low, high, colour=PALE)
for y in (DOOR[0] - 0.07, DOOR[1]):
    box((4.34, y, F), (4.41, y + 0.07, F + 2.14), colour=PALE)
box((4.34, DOOR[0], F + 2.07), (4.41, DOOR[1], F + 2.14), colour=PALE)
g.face([(4.31, y0, SILL), (4.31, y1, SILL), (4.31, y1, WHEAD), (4.31, y0, WHEAD)], (1, 0, 0), sets.CLEAR_GLASS, fit=True)
g.solid((4.29, y0, SILL), (4.33, y1, WHEAD))
box((X1 - 0.16, y0 - 0.03, SILL - 0.05), (X1, y1 + 0.03, SILL), 'bs_wood', (168, 130, 94), skip='X')
# In the window: a small fin collection and a row of wax.
for k, (y, colour) in enumerate(((-4.55, (196, 60, 44)), (-4.28, (40, 110, 150)), (-4.01, (232, 180, 50)))):
    z = SILL
    m.face([(4.14, y - 0.08, z), (4.14, y + 0.09, z), (4.14, y + 0.075, z + 0.2), (4.14, y + 0.015, z + 0.16)], (1, 0, 0), 'bs_plain', colour)
    m.face([(4.14, y - 0.08, z), (4.14, y + 0.09, z), (4.14, y + 0.075, z + 0.2), (4.14, y + 0.015, z + 0.16)], (-1, 0, 0), 'bs_plain', colour)
for k in range(5):
    box((4.11, -3.6 + k * 0.1, SILL), (4.19, -3.52 + k * 0.1, SILL + 0.035), colour=((236, 232, 222), (240, 190, 200), (180, 220, 200))[k % 3], skip='z')

# ------------------------------------------------------------------------------------------------------------- the boards of the shop
WALL_Y = Y1
# The wooden one, as long as a car, on two pegs above the others.
board((-3.05, WALL_Y - 0.09, F + 2.62), (1, 0, 0), (0, -1, 0), 4.3, 0.56, 'plank', WOODEN, thick=0.09, rocker=0.0, rail=(150, 100, 60))
for x in (-2.3, 0.3):
    rod((x, WALL_Y, F + 2.32), (x, WALL_Y - 0.17, F + 2.32), 0.022, (120, 88, 60))
paper('y1959', (1.55, WALL_Y - 0.015, F + 2.62), 0.34, (0, -1, 0))
STANDING = (('y1962', -3.20, 2.18, 0.57, 'long', B62), ('y1968', -2.24, 2.12, 0.55, 'long', B68), ('y1973', -1.28, 2.04, 0.50, 'pin', B73),
            ('y1978', -0.32, 1.96, 0.52, 'pin', B78), ('y1984', 0.64, 1.82, 0.50, 'short', B84), ('y1988', 1.60, 1.78, 0.48, 'short', B68),
            ('y1992', 2.56, 1.68, 0.46, 'short', B92))
for year, x, length, width, outline, art in STANDING:
    board((x, WALL_Y - 0.34, F + 0.06), (0, 0.1, 1), (0, -1, 0.1), length, width, outline, art)
    paper(year, (x, WALL_Y - 0.512, F + 0.17), 0.26, (0, -1, 0))
box((-3.6, WALL_Y - 0.5, F + 0.04), (2.95, WALL_Y - 0.44, F + 0.11), 'bs_wood', (140, 104, 72))
box((-3.6, WALL_Y - 0.5, F + 0.11), (2.95, WALL_Y - 0.49, F + 0.24), 'bs_wood', (140, 104, 72))
box((X0, WALL_Y - 0.07, F + 1.0), (2.95, WALL_Y, F + 1.08), 'bs_wood', (140, 104, 72), skip='Y')
block((X0, WALL_Y - 0.52, F), (2.95, WALL_Y, F + 2.2))

# ---- the broken ones, on the wall to the bay, each in two halves with its card
for k, (x, art, outline, wave) in enumerate(((-3.05, B68, 'long', 'wave1'), (-2.05, B78, 'pin', 'wave2'), (-1.05, B84, 'short', 'wave3'))):
    y = SPLIT + T + 0.06
    board((x - 0.05, y, F + 0.28), (-0.07, 0, 1), (0, 1, 0), 1.9, 0.48, outline, art, rocker=0.0, span=(0.0, 0.46), jag=True)
    board((x - 0.02, y, F + 0.74), (0.13, 0, 1), (0, 1, 0), 1.9, 0.48, outline, art, rocker=0.0, span=(0.50, 1.0), jag=True)
    paper(wave, (x + 0.02, SPLIT + T + 0.012, F + 1.4), 0.6, (0, 1, 0))
    for z in (0.7, 1.95):
        box((x - 0.34, SPLIT + T, F + z), (x + 0.38, SPLIT + T + 0.025, F + z + 0.06), 'bs_wood', (110, 82, 58), skip='y')
block((X0, SPLIT, F), (-0.6, SPLIT + T + 0.12, F + 2.4))

# ---- the board of the summer of 1971, on the back wall
def signed_uv(s, t):
    return (0.5 + s / 0.30 * 0.49, (1 - t) * 0.998 + 0.001)


board((X0 + 0.1, -2.75, F + 0.32), (0, 0, 1), (1, 0, 0), 2.45, 0.60, 'long', 0, rocker=0.0, texture='bs_signed', uv_of=signed_uv)
for z in (0.9, 2.1):
    for side in (-1, 1):
        rod((X0, -2.75 + side * 0.33, F + z), (X0 + 0.16, -2.75 + side * 0.33, F + z), 0.018, (110, 82, 58))
block((X0, -3.1, F), (X0 + 0.2, -2.4, F + 2.6))
# Two old photographs, and the name of the shop over the way into the bay.
paper(None, (X0 + 0.012, -4.1, F + 1.95), 0.66, (1, 0, 0), texture='bs_photos', size=(1024, 512), cell_=(0, 0, 384, 320))
paper(None, (X0 + 0.012, -4.1, F + 1.3), 0.66, (1, 0, 0), texture='bs_photos', size=(1024, 512), cell_=(512, 0, 384, 320))
paper('since', ((BAY_DOOR[0] + BAY_DOOR[1]) / 2, SPLIT + T + 0.012, F + 2.52), 1.45, (0, 1, 0))

# ---- the counter with the wax, the price of repairs and the tide table
sets.counter(p, (-0.2, -3.95, F), 0, width=1.5, front='bs_wood', front_colour=(108, 156, 164), top='bs_wood', top_colour=(190, 150, 110),
             style='slats', items=(), seed=59)
CT = F + 1.04
for k, colour in enumerate(((244, 240, 228), (240, 180, 196), (170, 220, 200), (250, 214, 110))):
    for j in range(3 - k % 2):
        x, y = 0.06 + (k % 2) * 0.12, -3.62 + (k // 2) * 0.13
        box((x, y, CT + 0.034 * j), (x + 0.09, y + 0.11, CT + 0.03 + 0.034 * j), colour=colour, skip='z')
        box((x + 0.025, y - 0.001, CT + 0.034 * j), (x + 0.065, y + 0.111, CT + 0.031 + 0.034 * j), colour=(60, 100, 150), skip='z')
box((0.36, -3.66, CT), (0.38, -3.38, CT + 0.2), 'bs_plain', (90, 66, 46), skip='z')
paper('wax', (0.384, -3.52, CT + 0.115), 0.22, (1, 0, 0))
paper('cash', (0.51, -4.1, F + 0.66), 0.34, (1, 0, 0))
paper('tide', (0.98, SPLIT + T + 0.014, F + 1.62), 0.84, (0, 1, 0))
paper('note', (0.85, SPLIT - T - 0.012, F + 1.62), 0.34, (0, -1, 0))
m.vessel((0.2, -3.92, CT), 0.095, 0.038, 0.044, 0.075, (236, 232, 224), (96, 58, 30), texture='bs_plain')

# ------------------------------------------------------------------------------------------------------------- the shaping bay
BY = -7.3
STAND_Z = F + 0.92
for x in (1.05, 2.55):
    box((x - 0.16, BY - 0.3, F), (x + 0.16, BY + 0.3, F + 0.07), colour=(70, 72, 80))
    rod((x, BY, F + 0.07), (x, BY, STAND_Z - 0.09), 0.045, (96, 100, 112), sides=8)
    box((x - 0.05, BY - 0.3, STAND_Z - 0.11), (x + 0.05, BY + 0.3, STAND_Z - 0.05), colour=(96, 100, 112))
    for side in (-1, 1):
        box((x - 0.05, BY + side * 0.29 - 0.03, STAND_Z - 0.05), (x + 0.05, BY + side * 0.29 + 0.03, STAND_Z + 0.05), colour=(96, 100, 112))
        box((x - 0.07, BY + side * 0.29 - 0.04, STAND_Z + 0.05), (x + 0.07, BY + side * 0.29 + 0.04, STAND_Z + 0.09), 'bs_plaster', (70, 90, 120), tile=0.3)
    block((x - 0.17, BY - 0.33, F), (x + 0.17, BY + 0.33, STAND_Z))
board((0.45, BY, STAND_Z + 0.04), (1, 0, 0), (0, 0, 1), 2.45, 0.55, 'long', BLANK, thick=0.1, rocker=0.07, rail=(238, 234, 222))
block((0.45, BY - 0.29, STAND_Z - 0.05), (2.9, BY + 0.29, STAND_Z + 0.1))
# An electric planer and a block lie on the blank.
BZ = STAND_Z + 0.09
box((1.62, BY - 0.07, BZ), (1.92, BY + 0.05, BZ + 0.075), colour=(150, 156, 168))
box((1.68, BY - 0.04, BZ + 0.075), (1.83, BY + 0.02, BZ + 0.13), colour=(46, 96, 130))
rod((1.7, BY - 0.01, BZ + 0.13), (1.7, BY - 0.01, BZ + 0.17), 0.018, INK)
rod((1.7, BY - 0.01, BZ + 0.17), (1.84, BY - 0.01, BZ + 0.15), 0.018, INK)
# Its cable lies over the edge of the blank, hangs down to the floor and runs to a socket on the east wall.
cable = [(1.92, BY - 0.01, BZ + 0.05), (2.02, BY + 0.12, BZ + 0.016), (2.06, BY + 0.29, BZ + 0.008), (2.07, BY + 0.32, BZ - 0.1),
         (2.06, BY + 0.37, F + 0.14), (2.1, BY + 0.44, F + 0.008), (2.75, BY + 0.66, F + 0.008), (3.55, BY + 0.54, F + 0.008),
         (X1 - 0.06, BY + 0.6, F + 0.008), (X1 - 0.035, BY + 0.6, F + 0.3)]
for a, b in zip(cable, cable[1:]):
    rod(a, b, 0.007, INK, caps=False)
box((X1 - 0.02, BY + 0.53, F + 0.24), (X1, BY + 0.67, F + 0.38), 'bs_plain', (226, 222, 210), skip='X')
box((X1 - 0.055, BY + 0.57, F + 0.27), (X1 - 0.02, BY + 0.63, F + 0.34), 'bs_plain', (52, 56, 64), skip='')
box((2.34, BY - 0.14, BZ), (2.52, BY - 0.04, BZ + 0.05), colour=(70, 140, 96))

# Foam dust in small soft heaps under the stands.
for x, y, r in ((0.8, -7.0, 0.19), (1.5, -7.55, 0.25), (2.2, -7.15, 0.17), (2.9, -7.6, 0.14), (1.9, -6.85, 0.11)):
    sides = 12
    edge = [rng.uniform(.8, 1.2) for _ in range(sides)]
    rings = [[(x + r * t * edge[i] * math.cos(i * math.tau / sides), y + r * t * edge[i] * math.sin(i * math.tau / sides) * 0.85,
               F + 0.006 + r * 0.5 * (1 - t * t) ** 1.3) for i in range(sides)] for t in (1.0, 0.8, 0.55, 0.28)]
    for k in range(len(rings)):
        for i in range(sides):
            j = (i + 1) % sides
            lit = 1.0 + 0.1 * math.cos(i * math.tau / sides) - 0.07 * (k == 0)
            top = (x, y, F + 0.006 + r * 0.52)
            points = [rings[k][i], rings[k][j]] + ([rings[k + 1][j], rings[k + 1][i]] if k + 1 < len(rings) else [top])
            m.face(points, (math.cos((i + .5) * math.tau / sides), math.sin((i + .5) * math.tau / sides), 1.5), 'bs_plaster',
                   (255, 254, 250), tile=0.2, light=lit)

# The bench along the south wall, with the tools.
box((0.25, Y0, F + 0.86), (3.55, Y0 + 0.5, F + 0.91), 'bs_wood', (176, 138, 98), skip='y')
for x in (0.3, 1.9, 3.45):
    box((x, Y0 + 0.4, F), (x + 0.06, Y0 + 0.46, F + 0.86), 'bs_wood', (130, 98, 70))
box((0.3, Y0, F + 0.32), (3.5, Y0 + 0.44, F + 0.35), 'bs_wood', (140, 108, 78), skip='y')
block((0.25, Y0, F), (3.55, Y0 + 0.5, F + 0.91))
TOP = F + 0.91
# two hand planes: a wooden body, an iron and a knob
for x, length in ((0.55, 0.34), (1.05, 0.22)):
    box((x, Y0 + 0.14, TOP), (x + length, Y0 + 0.23, TOP + 0.07), 'bs_wood', (190, 130, 80), skip='z')
    rod((x + length * 0.55, Y0 + 0.185, TOP + 0.07), (x + length * 0.45, Y0 + 0.185, TOP + 0.16), 0.012, (150, 156, 164))
    rod((x + 0.05, Y0 + 0.185, TOP + 0.07), (x + 0.05, Y0 + 0.185, TOP + 0.11), 0.028, (90, 56, 34))
for k, (x, y, colour) in enumerate(((1.45, 0.12, (80, 130, 180)), (1.7, 0.2, (190, 70, 50)), (1.95, 0.1, (222, 180, 70)), (1.55, 0.3, (120, 120, 126)))):
    box((x, Y0 + y, TOP), (x + 0.18, Y0 + y + 0.09, TOP + 0.05), colour=colour, skip='z')
    box((x, Y0 + y, TOP + 0.05), (x + 0.18, Y0 + y + 0.09, TOP + 0.062), 'bs_plaster', (196, 180, 150), skip='z', tile=0.2)
# a spokeshave, a ruler, calipers of wood and a pencil
rod((2.25, Y0 + 0.2, TOP + 0.02), (2.65, Y0 + 0.2, TOP + 0.02), 0.014, (150, 100, 60))
box((2.4, Y0 + 0.17, TOP), (2.5, Y0 + 0.23, TOP + 0.03), colour=(140, 146, 156), skip='z')
box((2.15, Y0 + 0.36, TOP), (3.25, Y0 + 0.4, TOP + 0.008), 'bs_wood', (240, 206, 130), skip='z')
rod((2.8, Y0 + 0.1, TOP + 0.012), (3.1, Y0 + 0.3, TOP + 0.012), 0.012, (170, 120, 76))
rod((2.8, Y0 + 0.1, TOP + 0.012), (3.14, Y0 + 0.16, TOP + 0.012), 0.012, (170, 120, 76))
rod((2.0, Y0 + 0.43, TOP + 0.007), (2.14, Y0 + 0.45, TOP + 0.007), 0.006, (240, 180, 40))
# the small radio, on a shelf of its own
box((0.3, Y0, F + 1.56), (0.95, Y0 + 0.2, F + 1.59), 'bs_wood', (150, 112, 80), skip='y')
box((0.42, Y0 + 0.03, F + 1.59), (0.83, Y0 + 0.14, F + 1.82), colour=(150, 60, 44))
box((0.45, Y0 + 0.14, F + 1.62), (0.64, Y0 + 0.146, F + 1.79), colour=(196, 190, 170), skip='y')
box((0.67, Y0 + 0.14, F + 1.71), (0.80, Y0 + 0.146, F + 1.78), colour=(240, 200, 100), skip='y', light=1.2)
for x in (0.70, 0.77):
    rod((x, Y0 + 0.14, F + 1.65), (x, Y0 + 0.165, F + 1.65), 0.022, (50, 50, 54))
rod((0.8, Y0 + 0.08, F + 1.82), (1.06, Y0 + 0.08, F + 2.18), 0.005, (200, 204, 210), sides=3)
# Sandpaper and rasps hang over the bench on nails.
for x, colour in ((1.35, (150, 100, 60)), (1.6, (60, 62, 70)), (1.85, (60, 62, 70))):
    rod((x, Y0 + 0.02, F + 1.62), (x, Y0 + 0.02, F + 1.45), 0.014, (150, 100, 60))
    rod((x, Y0 + 0.02, F + 1.45), (x, Y0 + 0.02, F + 1.27), 0.01, colour)
for x in (2.2, 2.5):
    m.face([(x, Y0 + 0.012, F + 1.36), (x + 0.23, Y0 + 0.012, F + 1.36), (x + 0.23, Y0 + 0.012, F + 1.66), (x, Y0 + 0.012, F + 1.66)], (0, 1, 0),
           'bs_plaster', (190, 160, 110) if x < 2.4 else (90, 90, 100), tile=0.2)


def side_light(x0, x1, y, facing):
    """A long lamp at the height of the board, which makes the shadows that the shaper reads."""
    box((x0, min(y, y + 0.05 * facing), F + 1.14), (x1, max(y, y + 0.05 * facing), F + 1.3), colour=(60, 70, 90), skip='y' if facing > 0 else 'Y')
    face_y = y + 0.052 * facing
    m.face([(x0 + 0.04, face_y, F + 1.17), (x1 - 0.04, face_y, F + 1.17), (x1 - 0.04, face_y, F + 1.27), (x0 + 0.04, face_y, F + 1.27)],
           (0, facing, 0), 'bs_plain', (255, 250, 230), light=1.4)


side_light(0.05, 1.45, SPLIT - T, -1)
side_light(2.72, 4.12, SPLIT - T, -1)
side_light(1.05, 2.45, Y0, 1)
side_light(2.6, 4.0, Y0, 1)


def template(y, z, length, width, outline, tone):
    """A pattern of thin plywood, flat on the east wall of the bay."""
    board((X1 - 0.018, y, z), (0, 0, 1), (-1, 0, 0), length, width, outline, 0, thick=0.012, rocker=0.0, rail=(130, 100, 70),
          texture='bs_wood', uv_of=lambda s, t: (s * 0.4 + 0.5, t * length * 0.5), tone=tone)
    rod((X1, y, z + length * 0.82), (X1 - 0.05, y, z + length * 0.82), 0.014, INK)


template(-6.0, F + 0.55, 2.3, 0.30, 'long', (240, 196, 128))
template(-6.45, F + 0.75, 1.95, 0.26, 'pin', (214, 168, 110))
template(-6.85, F + 0.95, 1.7, 0.24, 'short', (240, 196, 128))
# Two blanks wait in the corner.
for k, (y, x, length) in enumerate(((-8.55, 3.92, 2.5), (-9.02, 3.98, 2.3))):
    board((x - 0.12, y, F + 0.02), (0.11, 0.0, 1), (-1, 0, 0.11), length, 0.42, 'long', BLANK, thick=0.08, rocker=0.04, rail=(232, 214, 160))
block((3.62, Y0, F), (X1, -8.3, F + 2.4))
# Two dust masks on nails and a canvas apron by the resin room.
AX = BAYX + T


def dome(y, z, colour):
    """The cup of a dust mask on the wall, a little taller than wide."""
    sides = 12
    rings = [[(AX + depth, y + r * math.cos(i * math.tau / sides), z + r * 1.15 * math.sin(i * math.tau / sides)) for i in range(sides)]
             for r, depth in ((0.085, 0.004), (0.078, 0.038), (0.056, 0.066), (0.028, 0.082))]
    for k in range(len(rings)):
        for i in range(sides):
            j, q = (i + 1) % sides, (i + .5) * math.tau / sides
            points = [rings[k][i], rings[k][j]] + ([rings[k + 1][j], rings[k + 1][i]] if k + 1 < len(rings) else [(AX + 0.087, y, z)])
            m.face(points, (0.4 + 0.5 * k, math.cos(q), math.sin(q)), 'bs_plaster', colour, tile=0.2,
                   light=0.92 + 0.14 * math.sin(q) + 0.03 * k)


for y, z, colour in ((-7.42, 1.62, (244, 244, 240)), (-7.72, 1.54, (222, 218, 206))):
    dome(y, F + z, colour)
    rod((AX + 0.08, y, F + z - 0.02), (AX + 0.1, y, F + z - 0.02), 0.024, (90, 94, 104), sides=10)
    nail = (AX + 0.02, y, F + z + 0.23)
    for side in (-1, 1):
        way = [(AX + 0.012, y + side * 0.08, F + z + 0.03), (AX + 0.016, y + side * 0.066, F + z + 0.14), nail]
        for a, b in zip(way, way[1:]):
            rod(a, b, 0.006, (232, 196, 70), caps=False)
    rod((AX, y, nail[2]), nail, 0.01, INK)

CANVAS = (168, 134, 88)


def cloth(rows, lift, colour, waves=0.014):
    """Canvas that hangs in soft folds. rows: (height over the floor, left edge, right edge), from the top down."""
    columns = 8
    grid = [[(AX + lift + waves * math.sin(i * 1.7) * min(1, (1.62 - z) * 1.3), a + (b - a) * i / columns, F + z)
             for i in range(columns + 1)] for z, a, b in rows]
    for top, low in zip(grid, grid[1:]):
        for i in range(columns):
            m.face([low[i], low[i + 1], top[i + 1], top[i]], (1, 0, 0), 'bs_plaster', colour, tile=0.4,
                   light=1.0 + 0.09 * math.cos(i * 1.7 + 0.85))


# the bib with its round armholes, the skirt with round corners, and the pocket
cloth(((1.52, -8.32, -8.08), (1.49, -8.35, -8.05), (1.40, -8.34, -8.06), (1.30, -8.36, -8.04), (1.22, -8.40, -8.00),
       (1.17, -8.46, -7.94), (1.00, -8.47, -7.93), (0.75, -8.49, -7.91), (0.64, -8.47, -7.93), (0.59, -8.43, -7.97),
       (0.57, -8.36, -8.04)), 0.03, CANVAS)
cloth(((1.03, -8.37, -8.03), (0.86, -8.37, -8.03), (0.82, -8.35, -8.05), (0.80, -8.30, -8.10)), 0.047, (132, 102, 66), 0.006)
STRAP = (112, 86, 56)
for way in ([(-8.31, 1.52, .035), (-8.29, 1.61, .03), (-8.25, 1.67, .02), (-8.2, 1.69, .02), (-8.15, 1.67, .02), (-8.11, 1.61, .03),
             (-8.09, 1.52, .035)],
            [(-8.45, 1.18, .035), (-8.53, 1.05, .03), (-8.55, 0.85, .03), (-8.52, 0.7, .035)],
            [(-7.95, 1.18, .035), (-7.89, 1.07, .03), (-7.9, 0.9, .03), (-7.86, 0.76, .035)]):
    for (y0, z0, d0), (y1, z1, d1) in zip(way, way[1:]):
        rod((AX + d0, y0, F + z0), (AX + d1, y1, F + z1), 0.009, STRAP, caps=False)
rod((AX, -8.2, F + 1.69), (AX + 0.05, -8.2, F + 1.69), 0.016, INK)
# White on white: what has been planed off and brushed off the apron.
for y, z in ((-8.3, 0.75), (-8.12, 0.7), (-8.22, 0.98), (-8.06, 1.34)):
    m.face([(AX + 0.062, y + 0.022 * math.cos(q), F + z + 0.012 * math.sin(q)) for q in np.arange(6) * math.pi / 3], (1, 0, 0),
           'bs_plaster', (222, 216, 204), tile=0.2)

# ------------------------------------------------------------------------------------------------------------- the resin room
AMBER, TEAL, ROSE, COBALT, LEMON = (214, 150, 40), (34, 146, 150), (200, 70, 112), (52, 84, 170), (232, 204, 56)
RX = X0 + 0.46
for y in (-8.55, -7.05, -5.55):
    for x in (X0 + 0.03, RX - 0.05):
        box((x, y, F), (x + 0.035, y + 0.035, F + 2.0), colour=(96, 100, 112), skip='')
for z in (0.82, 1.38, 1.94):
    box((X0, -8.6, F + z - 0.03), (RX, -5.48, F + z), 'bs_wood', (150, 130, 104), skip='x')
block((X0, -8.6, F), (RX, -5.48, F + 2.0))


def can(x, y, z, r, h, colour):
    """An open can of resin: a rolled rim, and what has run over it and dried there in round tongues."""
    sides, metal = 10, (176, 180, 190)
    m.vessel((x, y, z), h, r, r, h * 0.8, metal, colour, texture='bs_plain', sides=sides)
    out = lambda a, d, up: (x + d * math.cos(a), y + d * math.sin(a), z + up)
    for i in range(sides):
        a, b = i * math.tau / sides, (i + 1) * math.tau / sides
        normal = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        for low, high in ((h - 0.012, h), (0.0, 0.014)):
            m.face([out(a, r + 0.006, low), out(b, r + 0.006, low), out(b, r + 0.006, high), out(a, r + 0.006, high)], normal,
                   'bs_plain', (206, 210, 218))
        m.face([out(a, r - 0.004, h), out(b, r - 0.004, h), out(b, r + 0.006, h), out(a, r + 0.006, h)], (0, 0, 1),
               'bs_plain', (222, 226, 232))
    front = rng.uniform(-0.9, 0.1)
    for a, long in ((front, rng.uniform(.6, .9)), (front + rng.uniform(.5, .8), rng.uniform(.25, .5)),
                    (front + rng.uniform(1.1, 1.4), rng.uniform(.35, .65))):
        wide = 0.017 / r / 0.9 * 0.9
        # over the rim, then down the side with a bead at the end
        path = [(h + 0.003, 1.5), (h - 0.014, 1.0), (h - h * long * 0.55, 0.45), (h - h * long * 0.82, 0.75),
                (h - h * long * 0.94, 0.62), (h - h * long, 0.2)]
        for (z0, w0), (z1, w1) in zip(path, path[1:]):
            normal = (math.cos(a), math.sin(a), 0.2)
            for side0, side1 in ((-1, 0), (0, 1)):
                m.face([out(a + side0 * wide * w1, r + 0.008 + 0.004 * (side0 == 0), z1),
                        out(a + side1 * wide * w1, r + 0.008 + 0.004 * (side1 == 0), z1),
                        out(a + side1 * wide * w0, r + 0.008 + 0.004 * (side1 == 0), z0),
                        out(a + side0 * wide * w0, r + 0.008 + 0.004 * (side0 == 0), z0)],
                       normal, 'bs_plain', colour, light=1.1 if side0 else 0.9)
        m.face([out(a - wide * 1.5, r - 0.02, h + 0.003), out(a + wide * 1.5, r - 0.02, h + 0.003),
                out(a + wide * 1.5, r + 0.008, h + 0.003), out(a - wide * 1.5, r + 0.008, h + 0.003)], (0, 0, 1), 'bs_plain', colour)


for k, y in enumerate(np.arange(-8.35, -5.6, 0.36)):
    can(X0 + 0.24, y, F + 0.82, 0.09, 0.2, (AMBER, TEAL, ROSE, COBALT, LEMON)[k % 5])
    can(X0 + 0.22, y + 0.1, F + 1.38, 0.065, 0.15, (ROSE, LEMON, AMBER, TEAL, COBALT)[k % 5])
for y in (-8.2, -7.5, -6.6):
    rod((X0 + 0.2, y, F + 1.94), (X0 + 0.2, y, F + 2.2), 0.1, (206, 212, 220), sides=9)
    paper('resin', (X0 + 0.306, y, F + 2.07), 0.18, (1, 0, 0))
for y in (-6.15, -5.95):
    rod((X0 + 0.2, y, F + 1.94), (X0 + 0.2, y, F + 2.12), 0.045, (190, 44, 40))
    rod((X0 + 0.2, y, F + 2.12), (X0 + 0.2, y, F + 2.16), 0.018, WHITE)
paper('cat1', (RX + 0.002, -6.05, F + 1.9), 0.3, (1, 0, 0))


# Under the rack the drops of fifty years have grown into a hill. It is long like the rack, it is highest under the cans,
# and in three places it has reached the lowest shelf.
HY0, HY1 = -7.78, -5.72
CANS = {y: (AMBER, TEAL, ROSE, COBALT, LEMON)[k % 5] for k, y in enumerate(np.arange(-8.35, -5.6, 0.36))}
PEAKS = [(y, high, tone) for (y, tone), high in zip(CANS.items(), (0, 0, 0.12, 0.2, 0.27, 0.3, 0.2, 0.1)) if high]


def hill_texture():
    """The hill from above: runs of colour that came down from each peak, the newest on top."""
    r = np.random.default_rng(31)
    w, h = 256, 512
    im = Image.new('RGB', (w, h), (146, 98, 46))
    d = ImageDraw.Draw(im)
    tones = [(188, 126, 36), (30, 128, 134), (176, 60, 98), (46, 74, 150), (206, 178, 48), (78, 134, 74), (212, 108, 40)]
    for _ in range(260):
        u, v, size = r.uniform(0, w), r.uniform(0, h), r.uniform(6, 26)
        c = tones[r.integers(len(tones))]
        d.ellipse((u - size, v - size, u + size, v + size), fill=tuple((a + b) // 2 for a, b in zip(c, (146, 98, 46))))
    for turn in range(5):
        for y, _, own in PEAKS:
            cu, cv = 0.43 * w, (y - HY0) / (HY1 - HY0) * h
            for _ in range(7):
                c = own if turn > 2 and r.random() < 0.6 else tones[r.integers(len(tones))]
                a, u, v, width = r.uniform(0, math.tau), cu, cv, r.uniform(4, 10)
                points = [(u, v)]
                for _ in range(int(r.integers(4, 11))):
                    a += r.uniform(-.45, .45)
                    u, v = u + 14 * math.cos(a), v + 14 * math.sin(a)
                    points.append((u, v))
                d.line(points, fill=c, width=int(width), joint='curve')
                d.ellipse((u - width * .8, v - width * .8, u + width * .8, v + width * .8), fill=c)
                d.line([(q - 2, t - 2) for q, t in points[:4]], fill=tuple(min(q + 45, 255) for q in c), width=2)
            d.ellipse((cu - 13, cv - 13, cu + 13, cv + 13), fill=own)
            d.ellipse((cu - 7, cv - 8, cu - 1, cv - 2), fill=(255, 236, 196))
    return im.filter(ImageFilter.GaussianBlur(1.2))


def hill_point(x, y):
    """A point of the hill over (x, y). Outside of its edge it comes back onto the edge."""
    cx, cy = X0 + 0.34, -6.74
    dx, dy = (x - cx) / 0.55, (y - cy) / 0.98
    a = math.atan2(dy, dx)
    edge = 1 + 0.11 * math.sin(3 * a + 1.3) + 0.08 * math.sin(7 * a)
    e = math.hypot(dx, dy) / edge
    if e > 1:
        x, y, e = cx + (x - cx) / e, cy + (y - cy) / e, 1.0
    x = max(x, X0 + 0.01)
    high = 0.2 * (1 - e * e) ** 0.6 if e < 1 else 0.0
    peak = max(tall * math.exp(-((x - (RX - 0.03)) ** 2 / 0.05 + (y - q) ** 2 / 0.026)) for q, tall, _ in PEAKS)
    high += peak * min(1, (1 - e) * 2.5)
    # layer on layer: flat ledges with round edges
    layer = high / 0.075
    part = min(max((layer - math.floor(layer) - 0.45) / 0.55, 0), 1)
    return np.array((x, y, F + 0.004 + 0.075 * (math.floor(layer) + part * part * (3 - 2 * part)) * 0.8 + high * 0.2))


def layered(im):
    """Darkens the hill's picture under each ledge, so that the layers can be told apart, and yellows the old ones."""
    w, h = 128, 256
    high = np.array([[hill_point(X0 + u / (w - 1), HY0 + v / (h - 1) * (HY1 - HY0))[2] - F for u in range(w)] for v in range(h)])
    layer = (high / 0.06) % 1
    shade = np.where(high > 0.02, 0.7 + 0.42 * np.clip(layer * 1.6, 0, 1), 0.85)
    shade = np.asarray(Image.fromarray((shade * 200).astype(np.uint8)).resize(im.size, Image.BICUBIC), float) / 200
    age = np.array((0.98, 0.9, 0.76))
    return Image.fromarray(np.clip(np.asarray(im, float) * shade[..., None] * age, 0, 255).astype(np.uint8))


p.texture('bs_resin', layered(hill_texture()), plain=True)
NX, NY = 15, 34
grid = [[hill_point(x, y) for y in np.linspace(HY0, HY1, NY)] for x in np.linspace(X0 + 0.01, X0 + 0.93, NX)]
for i in range(NX - 1):
    for j in range(NY - 1):
        for points in ((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1]), (grid[i][j], grid[i + 1][j + 1], grid[i][j + 1])):
            normal = np.cross(points[1] - points[0], points[2] - points[0])
            if np.linalg.norm(normal) < 2e-5:
                continue
            normal = normal / np.linalg.norm(normal) * (1 if normal[2] >= 0 else -1)
            m.face(list(points), normal, 'bs_resin', WHITE, uv=[((q[0] - X0), (q[1] - HY0) / (HY1 - HY0)) for q in points],
                   light=0.62 + 0.5 * normal[2] + 0.14 * normal[0] + 0.1 * normal[1])


def drop(x, y, z0, z1, radii, tone):
    """A thread of resin from z0 to z1, thick and thin along the way."""
    for k, (a, b) in enumerate(zip(radii, radii[1:])):
        m.rod((x, y, z0 + (z1 - z0) * k / (len(radii) - 1)), (x, y, z0 + (z1 - z0) * (k + 1) / (len(radii) - 1)), a, 'bs_plain', tone,
              sides=7, caps=False, end_radius=b)


SHELF = F + 0.79
for y, tall, tone in PEAKS:
    top = hill_point(RX - 0.03, y)[2]
    if tall >= 0.27 or y == PEAKS[1][0]:                 # thin columns that have reached the shelf
        drop(RX - 0.025, y, top - 0.04, SHELF, (0.06, 0.022, 0.013, 0.017, 0.011, 0.034), tone)
    else:                                                # the others are still on their way
        drop(RX - 0.012, y, SHELF, SHELF - 0.2 * rng.uniform(.6, 1.2), (0.028, 0.012, 0.009, 0.015, 0.002), tone)
    # where it came over the front of the shelf
    for dy, down, wide in ((0.0, 0.055, 0.04), (0.07, 0.03, 0.022), (-0.06, 0.022, 0.018)):
        m.face([(RX + 0.002, y + dy - wide, F + 0.822), (RX + 0.002, y + dy - wide * 0.6, F + 0.822 - down * 0.7),
                (RX + 0.002, y + dy, F + 0.822 - down), (RX + 0.002, y + dy + wide * 0.6, F + 0.822 - down * 0.7),
                (RX + 0.002, y + dy + wide, F + 0.822)], (1, 0, 0), 'bs_plain', tone)
block((RX, -7.45, F), (X0 + 0.85, -6.05, F + 0.45))

# Rolls of cloth on the south wall, one colour each.
for x in (X0 + 0.55, -0.85):
    for z in (0.62, 1.12, 1.62, 2.12):
        rod((x, Y0, F + z - 0.14), (x, Y0 + 0.26, F + z - 0.14), 0.022, (96, 100, 112))
for k, (z, tone) in enumerate(((0.62, (232, 230, 222)), (1.12, TEAL), (1.62, ROSE), (2.12, LEMON))):
    rod((X0 + 0.45, Y0 + 0.16, F + z), (-0.75, Y0 + 0.16, F + z), 0.11, tone, 'bs_plaster', sides=10)
    rod((X0 + 0.4, Y0 + 0.16, F + z), (-0.7, Y0 + 0.16, F + z), 0.03, (170, 130, 90))
    hang = 0.34 if k else 0.2
    x = X0 + 0.7 + 0.5 * k
    m.face([(x, Y0 + 0.272, F + z - hang), (x + 0.55, Y0 + 0.272, F + z - hang + 0.04), (x + 0.55, Y0 + 0.272, F + z), (x, Y0 + 0.272, F + z)],
           (0, 1, 0), 'bs_plaster', tone, tile=0.4)
block((X0 + 0.4, Y0, F), (-0.7, Y0 + 0.3, F + 2.25))

def extractor(x, z, pipe_to):
    """An extractor fan high on the south wall, with its pipe along the wall to pipe_to and up through the ceiling."""
    metal, dark = (176, 182, 190), (52, 56, 64)
    box((x - 0.24, Y0, z - 0.24), (x + 0.24, Y0 + 0.07, z + 0.24), 'bs_plain', metal, skip='y')
    face = Y0 + 0.072
    m.face([(x + 0.2 * math.cos(i * math.tau / 14), face, z + 0.2 * math.sin(i * math.tau / 14)) for i in range(14)], (0, 1, 0),
           'bs_plain', dark)
    for k in range(5):
        a = k * math.tau / 5
        m.face([(x + r * math.cos(a + q), face + 0.004 + 0.012 * (q > 0.4), z + r * math.sin(a + q))
                for r, q in ((0.03, 0), (0.18, -0.1), (0.19, 0.45), (0.11, 0.85))], (0, 1, 0), 'bs_plain', (148, 154, 166))
    rod((x, face, z), (x, face + 0.05, z), 0.04, metal, sides=10)
    for r in (0.1, 0.2):
        for i in range(14):
            a, b = i * math.tau / 14, (i + 1) * math.tau / 14
            rod((x + r * math.cos(a), face + 0.055, z + r * math.sin(a)), (x + r * math.cos(b), face + 0.055, z + r * math.sin(b)),
                0.005, metal, sides=4, caps=False)
    for a in (0.0, math.pi / 2):
        rod((x - 0.21 * math.cos(a), face + 0.062, z - 0.21 * math.sin(a)), (x + 0.21 * math.cos(a), face + 0.062, z + 0.21 * math.sin(a)),
            0.005, metal, sides=4)
    side = 1 if pipe_to > x else -1
    elbow = (pipe_to, Y0 + 0.11, z)
    rod((x + side * 0.24, Y0 + 0.11, z), elbow, 0.085, metal, sides=10)
    rod(elbow, (pipe_to, Y0 + 0.11, CL), 0.085, metal, sides=10)
    for at, way in (((x + side * 0.28, Y0 + 0.11, z), (side, 0, 0)), (elbow, (0, 0, 1)), ((pipe_to, Y0 + 0.11, CL - 0.04), (0, 0, 1))):
        rod(np.subtract(at, np.multiply(way, 0.03)), np.add(at, np.multiply(way, 0.03)), 0.098, (146, 152, 164), sides=10)


extractor(-1.75, F + 2.62, -2.75)          # for the fumes of the resin
extractor(3.0, F + 2.55, 3.85)             # for the dust of the bay

# The board that dries, on two trestles, in yesterday's colour.
LY = -8.25
for x in (-2.6, -1.35):
    for side in (-1, 1):
        rod((x, LY + side * 0.26, F), (x, LY + side * 0.1, F + 0.82), 0.028, (150, 116, 84))
    box((x - 0.04, LY - 0.28, F + 0.8), (x + 0.04, LY + 0.28, F + 0.86), 'bs_wood', (160, 122, 90))
    block((x - 0.07, LY - 0.29, F), (x + 0.07, LY + 0.29, F + 0.86))
board((-3.05, LY, F + 0.905), (1, 0, 0), (0, 0, 1), 2.1, 0.52, 'short', B73, thick=0.08, rocker=0.08, rail=(214, 120, 50))
block((-3.05, LY - 0.27, F + 0.8), (-0.95, LY + 0.27, F + 0.95))
# A stool with cups, squeegees and a brush in a pot.
SX, SY = -0.88, -9.0
rod((SX, SY, F + 0.55), (SX, SY, F + 0.6), 0.2, (150, 116, 84), 'bs_wood', sides=10)
for a in (0.5, 2.6, 4.7):
    rod((SX + 0.17 * math.cos(a), SY + 0.17 * math.sin(a), F), (SX + 0.08 * math.cos(a), SY + 0.08 * math.sin(a), F + 0.55), 0.022, (120, 92, 66))
for x, y, tone in ((SX - 0.08, SY - 0.05, AMBER), (SX + 0.05, SY + 0.08, ROSE)):
    m.vessel((x, y, F + 0.6), 0.1, 0.035, 0.045, 0.07, (240, 238, 230), tone, texture='bs_plain', sides=8)
m.vessel((SX + 0.08, SY - 0.07, F + 0.6), 0.12, 0.05, 0.05, 0.03, (150, 154, 164), (110, 90, 60), texture='bs_plain', sides=8)
for dx in (-0.02, 0.025):
    rod((SX + 0.08 + dx, SY - 0.07, F + 0.62), (SX + 0.08 + dx * 3, SY - 0.07, F + 0.86), 0.01, (190, 150, 100))
box((SX - 0.12, SY + 0.04, F + 0.6), (SX, SY + 0.14, F + 0.607), colour=(232, 120, 40), skip='z')
block((SX - 0.22, SY - 0.22, F), (SX + 0.22, SY + 0.22, F + 0.62))
# Two more pails stand by the wall to the shop.
for x, tone in ((-3.0, TEAL), (-2.6, (236, 232, 214))):
    m.vessel((x, -5.25, F), 0.34, 0.13, 0.15, 0.27, (210, 212, 218), tone, texture='bs_plain', sides=10)
    block((x - 0.15, -5.4, F), (x + 0.15, -5.1, F + 0.34))

# ------------------------------------------------------------------------------------------------------------- outside
# The name, on a board that lies on its side over the shut garage door.
SG = sets.Set(p, 'name', (0, 0, 0), 270, 0)
outer, m = m, SG.mesh
board((OUT + 0.07, -9.0, F + 2.35), (0, 1, 0), (1, 0, 0), 3.6, 0.74, 'long', 0, thick=0.06, rocker=0.0, texture='bs_name',
      uv_of=lambda s, t: (t * 0.998 + 0.001, 0.5 + s / 0.37 * 0.49), rail=(46, 110, 122))
m = outer
p.wall_sign([SG.mesh.part()], (0, 0, 0), name='ar_bs_name')

# ------------------------------------------------------------------------------------------------------------- models
m.make()
g.make(glass=True)
sets.ceiling_lamps(p, (0.2, -3.0, F), 270, CL - F, rows=1, columns=2, spacing=(3.6, 2.0), style='shade', colour=(232, 190, 110))
sets.ceiling_lamps(p, (1.8, -7.3, F), 270, CL - F, rows=1, columns=1, style='panel', colour=(220, 235, 255))
sets.ceiling_lamps(p, (-2.1, -7.2, F), 270, CL - F, rows=1, columns=1, style='panel', colour=(255, 236, 200))
# The armchair of the man who only talks, by the window, turned to the boards.
CHAIR = (3.55, -4.3)
A = sets.Set(p, 'armchair', (CHAIR[0], CHAIR[1], F), 90, 3)
A.game(1755, 0, 0, spin=0)
A.mesh.solid((-0.45, -0.45, 0), (0.45, 0.45, 0.8))
A.mesh.make()
A.occupies((-0.5, -0.5, 0), (0.5, 0.5, 0.9))

shop_door = p.door('shop_narrow', (4.31, DOOR[1] + 0.03, F), 270)
p.opening((X1, DOOR[0], F), (OUT, DOOR[1], F + 2.07), axis=0)
p.opening((X1, WINDOW[0], SILL), (OUT, WINDOW[1], WHEAD), axis=0)

# ------------------------------------------------------------------------------------------------------------- Open San Andreas
low, high = p.world((X0 - 0.3, Y0 - 0.2, F - 0.3))[0], p.world((OUT + 0.1, Y1 + 0.2, CL + 0.3))[0]
corners = np.array([p.world((x, y, 0))[0] for x in (X0 - 0.3, OUT + 0.1) for y in (Y0 - 0.2, Y1 + 0.2)])
p.ini = '''[Indoor.BoardShaperLS]
; a garage that never had an enex
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
NameText=Varela Surfboards
Sky=4
Windows=1
''' % (*corners.min(0)[:2], low[2], *corners.max(0)[:2], high[2])

# K-DST plays the music that an old surfer keeps.
music.add(p, 'radio', (0.62, Y0 + 0.2, F + 1.7), 'K-DST', hours=(8, 19), volume=0.35, reach=14)

# ------------------------------------------------------------------------------------------------------------- the three
OUTSIDE = -3.87
h = life.Home(p)
for name, x, y, z in (('street', 6.4, -2.28, OUTSIDE), ('door', 3.5, -2.28, F), ('shop', 2.05, -2.6, F), ('by the bay', 2.05, -4.3, F),
                      ('bay', 2.05, -6.2, F), ('north of the board', 0.15, -6.45, F), ('east of the board', 3.45, -6.5, F),
                      ('south of the board', 3.45, -8.0, F), ('behind the board', 1.8, -8.1, F), ('resin door', -0.95, -6.45, F),
                      ('resin', -1.1, -5.6, F), ('laminating', -2.0, -7.4, F), ('wall', 0.6, -2.3, F),
                      ('round the counter', -1.2, -2.6, F), ('behind the counter', -1.0, -3.95, F), ('at the counter', 1.25, -3.6, F),
                      ('by the chair', 3.45, -3.4, F)):
    h.point(name, x, y, z)
h.link('street', 'door', 'shop', 'by the bay', 'bay', 'north of the board', 'resin door', 'resin', 'laminating')
h.link('bay', 'east of the board', 'south of the board', 'behind the board')
h.link('shop', 'wall', 'round the counter', 'behind the counter')
h.link('shop', 'at the counter', 'by the bay')
h.link('shop', 'by the chair', 'door')
h.spot('plane', 'behind the board', (1.75, -7.85), (0, 1), 'wash', F)
h.spot('sight', 'east of the board', (3.4, -7.3), (-1, 0), 'look', F)
h.spot('bench', 'behind the board', (1.8, -8.45), (0, -1), 'stand', F)
h.spot('laminate', 'laminating', (-2.05, -7.72), (0, -1), 'stand', F)
h.spot('till', 'behind the counter', (-0.6, -3.95), (1, 0), 'stand', F)
h.spot('boards', 'wall', (0.2, -2.25), (0, 1), 'look', F)
h.spot('armchair', 'by the chair', CHAIR, (0, 1), 'sit', F, up=0.07)
h.spot('counter talk', 'at the counter', (1.1, -3.9), (-1, 0), 'talk', F)
h.spot('bay talk', 'bay', (2.1, -5.55), (-0.2, -1), 'talk', F)
h.away(9.2, -22.0, -3.9)
h.away(7.6, 12.0, -2.6)
h.away_during('FINALEC')
h.person(95, 'man', {8: 'plane', 11: 'sight', 12: 'bench', 13: 'plane', 17: 'sight', 18: 'boards', 20: 'out'})     # Dutch Varela
h.person(23, 'man', {10: 'laminate', 13: 'till', 15: 'laminate', 17: 'till', 19: 'out'})                          # Nico
h.person(14, 'man', {10: 'armchair', 12: 'bay talk', 13: 'counter talk', 15: 'armchair', 18: 'counter talk', 19: 'out'})

# ------------------------------------------------------------------------------------------------------------- what must work
W = lambda x, y, z: p.world((x, y, z))[0]
p.street = W(6.6, -2.3, F + 0.3)
p.goals = {name: W(x, y, F + 0.1) for name, (x, y) in (
    ('inside the door', (3.5, -2.3)), ('at the boards', (0.3, -2.2)), ('at the signed board', (-2.9, -2.6)), ('behind the counter', (-0.7, -3.9)),
    ('before the counter', (1.2, -3.8)), ('by the chair', (3.4, -3.3)), ('in the bay', (2.0, -6.2)), ('behind the blank', (1.8, -8.2)),
    ('in the resin room', (-1.1, -5.6)), ('at the drips', (-2.4, -6.7)))}
EYES = [W(x, y, F + 1.7) for x, y in ((3.6, -2.3), (1.5, -2.0), (-1.0, -2.2), (-3.0, -2.6), (-2.6, -4.2), (-0.8, -3.8), (2.6, -3.6), (3.6, -3.3),
                                      (2.05, -5.5), (3.6, -6.0), (3.4, -8.0), (1.0, -8.2), (0.1, -6.4), (-1.0, -6.4), (-2.6, -5.6), (-2.3, -7.4))]

VIEWS = {   # name: (eye, target) in the frame of the building
    'from_the_street': ((11.5, -1.6, -1.9), (4.3, -5.0, -2.9)),
    'front_close': ((7.6, -3.6, -2.2), (4.3, -3.3, -2.8)),
    'from_the_door': ((3.95, -2.25, F + 1.68), (-2.0, -2.9, F + 1.1)),
    'the_boards': ((1.6, -4.75, F + 1.75), (-0.9, -1.0, F + 1.25)),
    'broken_and_signed': ((0.4, -1.75, F + 1.7), (-3.0, -4.4, F + 1.3)),
    'counter_and_tide': ((2.2, -2.3, F + 1.65), (0.3, -4.9, F + 1.2)),
    'from_the_back': ((-3.2, -2.0, F + 1.75), (2.6, -4.4, F + 1.0)),
    'into_the_bay': ((2.05, -4.2, F + 1.65), (1.8, -7.6, F + 0.8)),
    'the_bay': ((-0.2, -5.4, F + 1.85), (2.9, -8.2, F + 0.6)),
    'the_bay_east': ((0.0, -8.2, F + 1.75), (4.2, -6.4, F + 1.0)),
    'the_bench': ((3.6, -6.0, F + 1.75), (1.3, -9.2, F + 0.9)),
    'resin_room': ((-0.85, -5.3, F + 1.85), (-3.0, -8.2, F + 0.7)),
    'the_drips': ((-1.6, -5.6, F + 1.5), (-3.5, -6.9, F + 0.4)),
}

def picture(name, size=(960, 600), fov=75, **options):
    options.setdefault('textures', {'bs_signs': 1024, 'bs_boards': 1024, 'bs_signed': 1024, 'bs_name': 1024, 'bs_dust': 1024, 'bs_photos': 1024, None: 256})
    return scene.picture(p.things(), W(*VIEWS[name][0]), W(*VIEWS[name][1]), size, fov, **options)


def plan(size=(1500, 1500), swings=True):
    """The place from above, cut below the ceiling."""
    return scene.picture(p.things(), W(0.3, -5.2, F + 17), W(0.299, -5.2, F), size, 40, cut=p.world((0, 0, CL - 0.3))[0][2],
                         swings=p if swings else None, textures=256, up=tuple(p.world((0, 1, 0))[0] - p.world((0, 0, 0))[0]))


def contact(images, columns=2):
    w_, h_ = images[0].size
    out = Image.new('RGB', (w_ * columns, h_ * ((len(images) + columns - 1) // columns)))
    for i, im in enumerate(images):
        out.paste(im, (w_ * (i % columns), h_ * (i // columns)))
    return out


if __name__ == '__main__':
    folder = p.save()
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    wanted = [q for q in sys.argv[1:] if q in VIEWS or q == 'plan']
    if wanted:
        for name in wanted:
            (plan() if name == 'plan' else picture(name, (1600, 1000))).save(os.path.join(tmp, name + '.png'))
    else:
        if 'pictures' not in sys.argv[1:]:
            problems = sets.clashes(p) + p.check(EYES)
            print('\n'.join(problems) or 'every check passed')
            folder = p.save()
        contact([picture(n, (800, 450)) for n in ('from_the_street', 'from_the_door', 'the_boards', 'into_the_bay', 'the_bay', 'the_drips')]).save(
            os.path.join(folder, 'progress.png'))
        plan().save(os.path.join(folder, 'plan.png'))
    print(folder)
