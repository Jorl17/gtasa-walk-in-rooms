"""Paloma Neon, a sign maker's shop in the south-east of Las Venturas (model vgsebuild12_lvs, a corner building that was derelict).

The owner bends glass tubes into the signs of the casinos, chapels and motels; a helper pumps and wires them. The front room has
the counter, the samples on the walls and the table where a customer chooses; behind a partition with a window is the workshop.
Everything is in the frame of the building model: x runs east, y north. The shop front looks south, two doors look east."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import col
import cut
import life
import moving
import music
import pictures
import scene
import sets
import txd
from place import Place

p = Place('PalomaNeon', 'vgsebuild12_lvs', (2587, 1092), 19320)

F = -1.59                       # our floor, 8 cm above the pavement at -1.67
CEIL = F + 2.95                 # under the flat roof
WEST, EAST = 0.15, 7.62         # the inner faces of the side walls
FRONT, BACK = -8.07, 4.65
GLASS_Y = -8.14                 # the shop front, in the plane of the painted one
EAST_GLASS = 7.72               # the painted doors and windows of the east side
MIDDLE = -1.55, -1.45           # the partition between shop and workshop
DOOR_TOP = F + 2.39             # of the openings; the doors are 3 cm larger on each side
HEAD = 1.05                     # the top of the painted front
SOUTH_DOOR = (4.40, 5.84)
EAST_DOORS = ((-3.765, -2.325), (2.755, 4.195))
# The doorways of the east side are recesses that a door of 1.5 m cannot swing out of. So a narrow door stands in each, with a fixed
# pane beside it and a post at its free side. For each doorway: the hinge, the direction of the leaf, the clear way through, the fixed
# pane, the post. Pane and post reach the sides of the recess of the building.
EAST_LEAVES = ((-3.31, 90, (-3.28, -2.385), (-3.8, -3.28), (-2.385, -2.29)),
               (3.74, 270, (2.815, 3.71), (3.71, 4.23), (2.72, 2.815)))
EAST_WINDOW = (0.03, 2.05, -0.88, 1.05)

WHITE, STEEL, WOOD, LEATHER = sets.WHITE, sets.STEEL, sets.WOOD, sets.LEATHER
INK, CREAM, PAPER = (40, 36, 52), (232, 224, 200), (242, 238, 224)
PINK, CYAN, RED, YELLOW = (255, 70, 160), (60, 225, 255), (255, 48, 40), (255, 214, 60)
GREEN, BLUE, ORANGE, VIOLET, TUBE_WHITE = (70, 240, 120), (80, 110, 255), (255, 130, 30), (180, 90, 255), (240, 246, 255)


# ------------------------------------------------------------------------------------------------ the letters of neon tubes
# A letter is drawn on a grid 4 wide and 6 high. Each string is one bent tube: pairs of digits are its corners.
LETTERS = {
    'A': ('00 04 16 36 44 40', '02 42'), 'B': ('00 06 36 45 44 33 03', '33 42 41 30 00'), 'C': ('45 36 16 05 01 10 30 41',),
    'D': ('00 06 26 44 42 20 00',), 'E': ('46 06 00 40', '03 33'), 'H': ('00 06', '40 46', '03 43'), 'I': ('16 36', '26 20', '10 30'),
    'K': ('00 06', '46 03 40'), 'L': ('06 00 40',), 'M': ('00 06 23 46 40',), 'N': ('00 06 40 46',),
    'O': ('10 01 05 16 36 45 41 30 10',), 'P': ('00 06 36 45 44 33 03',), 'S': ('45 36 16 05 04 13 33 42 41 30 10 01',),
    'T': ('06 46', '26 20'), 'U': ('06 01 10 30 41 46',), 'V': ('06 20 46',), 'Y': ('06 23 46', '23 20'),
    'R': ('00 06 36 45 44 33 03', '23 40'), 'G': ('45 36 16 05 01 10 30 41 43 23',),
}


def word(text, colour, x, y, height, spread=0.3):
    """The tubes of a word: (colour, corners in metres). x: its middle. y: its foot."""
    unit = height / 6
    wide = len(text) * 4 * unit + (len(text) - 1) * spread * height
    out, left = [], x - wide / 2
    for letter in text:
        if letter != ' ':
            for tube in LETTERS[letter]:
                out.append((colour, [(left + int(a) * unit, y + int(b) * unit) for a, b in tube.split()]))
        left += 4 * unit + spread * height
    return out


def ring(colour, x, y, rx, ry, start=0, end=360, steps=14):
    angles = np.radians(np.linspace(start, end, steps + 1))
    return colour, [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in angles]


def line(colour, *corners):
    return colour, list(corners)


def martini(x, y, s):
    return [line(CYAN, (x - 0.5 * s, y + s), (x, y + 0.45 * s), (x + 0.5 * s, y + s), (x - 0.5 * s, y + s)),
            line(CYAN, (x, y + 0.45 * s), (x, y)), line(CYAN, (x - 0.3 * s, y), (x + 0.3 * s, y)),
            line(YELLOW, (x + 0.05 * s, y + 0.75 * s), (x + 0.45 * s, y + 1.3 * s)), ring(GREEN, x, y + 0.76 * s, 0.1 * s, 0.08 * s, steps=8)]


def star(colour, x, y, outer, inner, points=5):
    corners = []
    for k in range(points * 2 + 1):
        a, r = math.pi / 2 + k * math.pi / points, outer if k % 2 == 0 else inner
        corners.append((x + r * math.cos(a), y + r * math.sin(a)))
    return colour, corners


# Each sign: (width, height, tubes), in metres from the lower left corner of its board.
SIGNS = {
    'cocktails': (2.2, 0.95, word('COCKTAILS', PINK, 1.1, 0.14, 0.24, 0.16) + martini(1.1, 0.46, 0.34)),
    'eat': (1.2, 0.72, word('EAT', RED, 0.52, 0.17, 0.38) + [line(YELLOW, (0.08, 0.64), (0.93, 0.64), (0.93, 0.72 - 0.02), (1.14, 0.37),
                                                                  (0.93, 0.04), (0.93, 0.1), (0.08, 0.1), (0.08, 0.64))]),
    'motel': (1.75, 0.95, word('MOTEL', CYAN, 0.875, 0.45, 0.34) + word('VACANCY', ORANGE, 0.875, 0.12, 0.19, 0.2)),
    'dice': (1.0, 0.8, [line(TUBE_WHITE, (0.08, 0.12), (0.46, 0.08), (0.5, 0.48), (0.12, 0.52), (0.08, 0.12)),
                        line(RED, (0.54, 0.3), (0.9, 0.38), (0.82, 0.74), (0.46, 0.66), (0.54, 0.3)),
                        *[ring(TUBE_WHITE, x, y, 0.028, 0.028, steps=6) for x, y in ((0.19, 0.22), (0.29, 0.3), (0.39, 0.38))],
                        *[ring(RED, x, y, 0.028, 0.028, steps=6) for x, y in ((0.61, 0.6), (0.75, 0.44))]]),
    'shoe': (0.85, 0.8, [ring(YELLOW, 0.425, 0.42, 0.3, 0.32, -55, 235), ring(YELLOW, 0.425, 0.42, 0.18, 0.2, -55, 235),
                         line(YELLOW, (0.25, 0.14), (0.32, 0.23)), line(YELLOW, (0.6, 0.14), (0.53, 0.23)), star(GREEN, 0.425, 0.42, 0.11, 0.045)]),
    # The piece that the owner is proud of: a thunderbird over the sun on the mesas.
    'bird': (2.6, 1.7, [
        ring(ORANGE, 1.3, 0.42, 0.62, 0.62, 0, 180, 18), ring(YELLOW, 1.3, 0.42, 0.46, 0.46, 0, 180, 14),
        line(RED, (0.08, 0.42), (0.36, 0.42), (0.48, 0.66), (0.78, 0.66), (0.92, 0.42), (1.68, 0.42), (1.84, 0.58), (2.1, 0.58),
             (2.22, 0.42), (2.52, 0.42)),
        line(VIOLET, (0.2, 0.3), (2.4, 0.3)), line(VIOLET, (0.45, 0.18), (2.15, 0.18)),
        line(CYAN, (1.22, 1.3), (0.9, 1.5), (0.08, 1.62), (0.4, 1.44), (0.2, 1.4), (0.55, 1.28), (0.38, 1.21), (0.75, 1.13),
             (0.64, 1.04), (1.18, 1.08)),
        line(CYAN, (1.38, 1.3), (1.7, 1.5), (2.52, 1.62), (2.2, 1.44), (2.4, 1.4), (2.05, 1.28), (2.22, 1.21), (1.85, 1.13),
             (1.96, 1.04), (1.42, 1.08)),
        line(PINK, (1.18, 1.08), (1.22, 1.3), (1.24, 1.46), (1.34, 1.54), (1.42, 1.48), (1.56, 1.43), (1.38, 1.4), (1.38, 1.3),
             (1.42, 1.08), (1.5, 0.84), (1.3, 0.93), (1.1, 0.84), (1.18, 1.08)),
        line(GREEN, (0.22, 0.42), (0.22, 0.92)), line(GREEN, (0.22, 0.62), (0.11, 0.66), (0.11, 0.8)),
        line(GREEN, (0.22, 0.7), (0.33, 0.74), (0.33, 0.86)), line(GREEN, (2.38, 0.42), (2.38, 0.86)),
        line(GREEN, (2.38, 0.6), (2.49, 0.64), (2.49, 0.76))]),
    'name': (4.8, 0.92, word('PALOMA NEON', PINK, 2.4, 0.3, 0.44, 0.22) + [line(CYAN, (0.22, 0.17), (4.58, 0.17)),
                                                                            star(YELLOW, 0.2, 0.6, 0.15, 0.06), star(YELLOW, 4.6, 0.6, 0.15, 0.06)]),
    'open': (0.9, 0.5, word('OPEN', RED, 0.45, 0.14, 0.22) + [ring(BLUE, 0.45, 0.25, 0.43, 0.23, steps=22)]),
    'glass': (0.7, 0.85, martini(0.35, 0.06, 0.55)),
}


# ------------------------------------------------------------------------------------------------ one picture for all flat art
def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed, amount=1.0):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a + (stains[..., None] - 128) * 0.1 * amount + rng.normal(0, 3 * amount, (h, w, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def centred(d, x, y, text, f, fill, widest):
    while d.textlength(text, font=f) > widest:
        f = ImageFont.truetype(f.path, f.size - 1)
    d.text((x, y), text, font=f, fill=fill, anchor='mm')


def glow(name, pixels):
    """The black board behind a sign, lit by its own tubes."""
    wide, high, tubes = SIGNS[name]
    sx, sy = pixels[0] / wide, pixels[1] / high
    light = Image.new('RGB', pixels)
    d = ImageDraw.Draw(light)
    for colour, corners in tubes:
        d.line([(x * sx, (high - y) * sy) for x, y in corners], fill=colour, width=max(4, int(0.035 * sx)), joint='curve')
    far = np.asarray(light.filter(ImageFilter.GaussianBlur(0.08 * sx)), float)
    near = np.asarray(light.filter(ImageFilter.GaussianBlur(0.022 * sx)), float)
    a = np.array((24, 22, 30), float) + far * 0.75 + near * 0.55
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    ImageDraw.Draw(im).rectangle((0, 0, pixels[0] - 1, pixels[1] - 1), outline=(96, 98, 106), width=3)
    return im


def card(size, rows, ground=PAPER, border=None, seed=1):
    im = Image.new('RGB', size, ground)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, size[0] - 6, size[1] - 6), outline=border, width=4)
    for y, text, points, face, colour in rows:
        centred(d, size[0] / 2, y, text, font(points, face), colour, size[0] * 0.86)
    return worn(im, seed, 0.6)


def order_board():
    im = worn(Image.new('RGB', (384, 256), (164, 126, 84)), 3, 3.0)
    d = ImageDraw.Draw(im)
    centred(d, 192, 20, 'ORDERS', font(28, 'segoeprb'), (50, 30, 20), 300)
    notes = (('CHAPEL', 'winking bride', (246, 238, 170)), ('MOTEL', 'the V is out', PAPER), ('DINER', '"EAT" x2', (214, 232, 210)),
             ('FRIDAY', 'dice, red', (244, 208, 200)), ('BAR', 'glass + olive', (214, 228, 236)), ('PAID', 'horseshoe', PAPER))
    for k, (who, what, ground) in enumerate(notes):
        note = card((112, 92), [(30, who, 25, 'segoeprb', (130, 40, 30)), (64, what, 22, 'segoepr', INK)], ground, seed=10 + k)
        angle = (4, -3, 2, -4, 3, -2)[k]
        mask = Image.new('L', note.size, 255).rotate(angle, expand=True)
        at = (8 + (k % 3) * 124, 38 + (k // 3) * 108)
        im.paste(note.rotate(angle, expand=True), at, mask)
        d.ellipse((at[0] + 54, at[1] + 4, at[0] + 63, at[1] + 13), fill=(170, 36, 36))
    return im


def pattern():
    """The full-size drawing on which the tubes are bent: pencil lines on brown paper."""
    im = worn(Image.new('RGB', (512, 256), (198, 168, 122)), 4, 2.0)
    d = ImageDraw.Draw(im)
    for x in range(32, 512, 48):
        d.line((x, 8, x, 248), fill=(172, 144, 104))
    for y in range(32, 256, 48):
        d.line((8, y, 504, y), fill=(172, 144, 104))
    for _, corners in word('LUCKY', (0, 0, 0), 256, 70, 110, 0.2):
        pts = [(x, 256 - y) for x, y in corners]
        d.line(pts, fill=(56, 50, 54), width=7, joint='curve')
        d.line(pts, fill=(216, 196, 160), width=2)
    centred(d, 256, 218, 'Lucky Seven Lounge  -  red 12 mm  -  face side down', font(19, 'segoepr'), (60, 40, 36), 480)
    centred(d, 256, 28, '1 : 1', font(20, 'segoepr'), (60, 40, 36), 100)
    return im


def price_list():
    im = Image.new('RGB', (256, 320), (36, 40, 52))
    d = ImageDraw.Draw(im)
    centred(d, 128, 30, 'BENT BY HAND', font(27, 'georgiab'), (255, 196, 90), 230)
    for k, (what, price) in enumerate((('Letter, to 1 ft', '$14'), ('Letter, to 2 ft', '$26'), ('Picture, per ft', '$9'), ('Transformer', '$45'),
                                       ('Repair a tube', '$18'), ('Night call', '$60'))):
        y = 78 + k * 36
        d.text((18, y), what, font=font(20, 'arial'), fill=PAPER, anchor='lm')
        d.text((238, y), price, font=font(21), fill=(140, 230, 240), anchor='rm')
    centred(d, 128, 298, 'Half down, half when it lights.', font(17, 'georgiai'), PAPER, 230)
    return worn(im, 5, 0.5)


def swatches():
    """The colours that a customer can choose."""
    im = Image.new('RGB', (256, 192), PAPER)
    d = ImageDraw.Draw(im)
    centred(d, 128, 18, 'TUBE COLOURS', font(21), INK, 230)
    for k, (name, colour) in enumerate((('ruby', RED), ('rose', PINK), ('gold', YELLOW), ('jade', GREEN), ('ice', CYAN), ('cobalt', BLUE),
                                        ('lilac', VIOLET), ('amber', ORANGE))):
        x, y = 14 + (k % 2) * 122, 42 + (k // 2) * 36
        d.rounded_rectangle((x, y, x + 56, y + 14), 7, fill=colour, outline=(90, 90, 96))
        d.text((x + 64, y + 7), name, font=font(17, 'arial'), fill=INK, anchor='lm')
    return worn(im, 6, 0.4)


def sketch():
    im = Image.new('RGB', (192, 144), (246, 244, 236))
    d = ImageDraw.Draw(im)
    for colour, corners in SIGNS['glass'][2]:
        d.line([(30 + x * 120, 138 - y * 140) for x, y in corners], fill=(60, 60, 80), width=3)
    centred(d, 140, 120, 'for Mr. Duarte', font(15, 'segoepr'), (60, 50, 90), 90)
    return worn(im, 7, 0.6)


def calendar():
    im = Image.new('RGB', (192, 256), PAPER)
    d = ImageDraw.Draw(im)
    im.paste(pictures.photo((2120.0, 1360.0, 45.0), (2030.0, 1460.0, 20.0), (176, 108), radius=250), (8, 8))
    centred(d, 96, 132, 'MARCH 1992', font(21, 'georgiab'), INK, 180)
    for n in range(31):
        d.text((20 + (n % 7) * 26, 160 + (n // 7) * 20), str(n + 1), font=font(13), fill=INK, anchor='mm')
    return worn(im, 8, 0.4)


ART = {name: glow(name, size) for name, size in (('cocktails', (384, 166)), ('eat', (224, 134)), ('motel', (288, 156)), ('dice', (176, 141)),
                                               ('shoe', (144, 136)), ('bird', (384, 251)), ('name', (736, 141)))}
ART.update(orders=order_board(), pattern=pattern().resize((384, 192), Image.LANCZOS), prices=price_list(), swatches=swatches(), sketch=sketch(), calendar=calendar(),
           photo=pictures.photo((2040.0, 1010.0, 14.0), (2185.0, 1110.0, 25.0), (192, 132), radius=250, old=True),
           danger=card((192, 128), [(28, 'DANGER', 30, 'arialbd', (180, 30, 30)), (66, '15,000 VOLTS', 24, 'arialbd', INK),
                                    (102, 'one hand in your pocket', 15, 'arial', INK)], (240, 210, 70), (40, 30, 30), 9),
           note=card((192, 112), [(30, 'If it glows and you', 18, 'segoepr', INK), (56, "don't know why,", 18, 'segoepr', INK),
                                  (84, 'DO NOT TOUCH', 20, 'segoeprb', (170, 30, 30))], (246, 238, 170), seed=10),
           hours=card((160, 112), [(28, 'PALOMA NEON', 22, 'georgiab', INK), (58, 'Mon - Sat  9 to 7', 17, 'arial', INK),
                                   (88, 'Come on in', 17, 'georgiai', (160, 40, 40))], PAPER, (160, 40, 40), 11))


def pack(images, size=(1024, 1024)):
    """All pictures on one sheet. Returns the sheet and name -> texture points of (lower left, lower right, upper right, upper left)."""
    sheet, places, rows = Image.new('RGB', size, (30, 28, 36)), {}, []   # rows: [top, height, the next free x]
    for name, im in sorted(images.items(), key=lambda item: (-item[1].height, -item[1].width)):
        row = next((r for r in rows if r[1] >= im.height and r[2] + im.width <= size[0]), None)
        if row is None:
            row = [rows[-1][0] + rows[-1][1] + 2 if rows else 0, im.height, 0]
            assert row[0] + im.height <= size[1], 'the sheet is full at %s' % name
            rows.append(row)
        x, y = row[2], row[0]
        row[2] += im.width + 2
        sheet.paste(im, (x, y))
        a, b, c, d = (x + 1) / size[0], (y + 1) / size[1], (x + im.width - 1) / size[0], (y + im.height - 1) / size[1]
        places[name] = [(a, d), (c, d), (c, b), (a, b)]
    return sheet, places


UV, ON = {}, {}   # for each picture: its texture points, and the sheet that it is on
for sheet_name, members in (('pn_art', {n: ART[n] for n in SIGNS if n in ART}), ('pn_paper', {n: ART[n] for n in ART if n not in SIGNS})):
    sheet, places = pack(members)
    p.texture(sheet_name, sheet)
    UV.update(places)
    ON.update(dict.fromkeys(places, sheet_name))


def tiles(a, b, seed):
    im = Image.new('RGB', (128, 128))
    d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4):
            d.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 31), fill=a if (i + j) % 2 else b)
    return worn(im, seed, 2.2)


def concrete():
    im = Image.new('RGB', (128, 128), (132, 128, 120))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(21)
    for _ in range(60):
        x, y, s = rng.integers(2, 124), rng.integers(2, 124), rng.integers(1, 3)
        d.ellipse((x, y, x + s, y + s), fill=(92, 88, 86))
    return worn(im, 22, 2.6)


p.texture('pn_floor', tiles((52, 48, 56), (176, 166, 148), 23), plain=True)
p.texture('pn_concrete', concrete(), plain=True)
p.texture('pn_white', Image.new('RGB', (16, 16), (244, 244, 240)), plain=True)
p.texture('pn_glass', Image.new('RGBA', (16, 16), (170, 200, 205, 45)), plain=True)
p.texture('pn_stone', like=(p.building.archive, 'vgsderelict03_128'))
W = 'pn_white'


# ------------------------------------------------------------------------------------------------ the building
def open_the_building():
    """Take away the painted shop front, the two painted doors and the first painted window, and the collision inside."""
    parts = []
    for q in p.building.parts:
        gone = []
        for i in range(len(q.t)):
            name, v = q.texture(i), q.v[q.t[i]]
            y = v[:, 1].mean()
            if name in ('vegaswigshop1_256', 'vgsderelictdoor_128') or name == 'vgsderelict02_128' and EAST_WINDOW[0] - 0.1 < y < EAST_WINDOW[1] + 0.1:
                gone.append(i)
        parts.append(q.keep([i for i in range(len(q.t)) if i not in gone]))
    solid = p.building.collision
    solid = cut.collision(solid, (0.0, -8.3, -1.669), (8.05, BACK, CEIL))
    solid.name, solid.model = p.building.collision.name, p.building.collision.model
    p.change_building(parts=parts, collision=solid)


open_the_building()
base = sets.Set(p, 'room', (0, 0, 0), -90, 0)    # its frame is the frame of the building
m = base.mesh
glass = sets.Set(p, 'glass', (0, 0, 0), -90, 0).mesh
neon = sets.Set(p, 'neon', (0, 0, 0), -90, 0).mesh


def box(low, high, texture=W, colour=(255, 255, 255), solid=False, **options):
    m.box(low, high, texture, colour, solid=solid, **options)


def flat_picture(name, at, facing, width, height, lift=0.012, mesh=None):
    """A picture of the sheet flat on a wall. at: its middle, on the face of the wall."""
    n = np.array((facing[0], facing[1], 0.0))
    right = np.cross((0, 0, 1), n)
    at = np.array(at, float) + n * lift
    corners = [at + right * i * width / 2 + np.array((0, 0, j * height / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    (mesh or m).face(corners, n, ON[name], uv=UV[name], light=1.1)


def lying(name, x, y, z, width, depth, turned=0):
    """A paper that lies flat. It reads upright for someone who stands south of it; turned: degrees counter-clockwise from that."""
    a = math.radians(turned)
    right, far = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    at = np.array((x, y, z), float)
    corners = [at + right * i * width / 2 + far * j * depth / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(corners, (0, 0, 1), ON[name], uv=UV[name], light=1.05)


def tube(mesh, corners, colour, radius=0.011, light=1.0):
    """A bent glass tube through these points."""
    for a, b in zip(corners, corners[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if np.linalg.norm(b - a) < 0.004:
            continue
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        a, b = a - axis * radius * 0.7, b + axis * radius * 0.7
        ringed = (x, y, -x, -y, x)
        for u, v in zip(ringed, ringed[1:]):
            mesh.face([a + u * radius, a + v * radius, b + v * radius, b + u * radius], u + v, W, colour, light=light)


def tubes_of(name, at, facing, mesh, radius=0.011):
    """The tubes of a sign in front of its middle `at`."""
    wide, high, strokes = SIGNS[name]
    n = np.array((facing[0], facing[1], 0.0))
    right = np.cross((0, 0, 1), n)
    corner = np.array(at, float) - right * wide / 2 - np.array((0, 0, high / 2))
    for colour, corners in strokes:
        tube(mesh, [corner + right * u + np.array((0, 0, v)) + n * 0.04 for u, v in corners], colour, radius)


def sign(name, at, facing):
    """A finished sign on a wall: its board and its tubes."""
    wide, high, _ = SIGNS[name]
    flat_picture(name, at, facing, wide, high)
    tubes_of(name, at, facing, neon)


# ------------------------------------------------------------------------------------------------ walls, floor, ceiling
def upright(axis, at, low, high, facing, texture, colour, tile=2.0):
    """An upright rectangle at `at` of the axis 0 (x) or 1 (y). low, high: (other axis, z)."""
    other = 1 - axis
    q = np.zeros((4, 3))
    q[:, axis] = at
    q[:, other] = (low[0], high[0], high[0], low[0])
    q[:, 2] = (low[1], low[1], high[1], high[1])
    n = np.zeros(3)
    n[axis] = facing
    m.face(q, n, texture, colour, tile)


def wall(axis, at, span, facing, colour, dado, holes=(), thick=0.1):
    """A wall with a painted lower half. holes: (from, to, bottom, top). The solid part is behind the face."""
    cuts = sorted({*span, *[c for h in holes for c in h[:2]]})
    cuts = [c for a, b in zip(cuts, cuts[1:]) for c in np.linspace(a, b, max(2, math.ceil((b - a) / 2.5) + 1))[:-1]] + [cuts[-1]]
    for a, b in zip(cuts, cuts[1:]):
        bands = [(F, CEIL)]
        for h0, h1, z0, z1 in holes:
            if h0 <= (a + b) / 2 <= h1:
                bands = [(lo, hi) for low, high in bands for lo, hi in ((low, min(high, z0)), (max(low, z1), high)) if hi - lo > 0.001]
        for low, high in bands:
            if low < F + 1.0:
                upright(axis, at, (a, low), (b, min(high, F + 1.0)), facing, W, dado)
            if high > F + 1.0:
                upright(axis, at, (a, max(low, F + 1.0)), (b, high), facing, W, colour)
            back = at - facing * thick
            lo, hi = [0, 0, low], [0, 0, high]
            lo[axis], hi[axis] = sorted((at, back))
            lo[1 - axis], hi[1 - axis] = a, b
            m.solid(lo, hi)


def reveals(axis, a, b, z0, z1, from_, to, colour=(196, 192, 182)):
    """The four inner sides of an opening. axis: the axis through the wall. a, b: its sides along the other axis."""
    other = 1 - axis

    def point(through, along, z):
        q = [0.0, 0.0, z]
        q[axis], q[other] = through, along
        return q
    for along, towards in ((a, 1), (b, -1)):
        n = [0, 0, 0]
        n[other] = towards
        m.face([point(from_, along, z0), point(to, along, z0), point(to, along, z1), point(from_, along, z1)], n, W, colour)
    for z, up in ((z1, -1), (z0, 1)):
        m.face([point(from_, a, z), point(to, a, z), point(to, b, z), point(from_, b, z)], (0, 0, up), W, colour)


SHOP_WALL, SHOP_DADO = (222, 208, 188), (92, 66, 100)
WORK_WALL, WORK_DADO = (196, 204, 198), (86, 108, 112)

SILL = F + 0.16
PANES = ((0.15, 1.87), (1.93, 3.17), (3.23, 4.33), (5.91, 7.56))


def shell():
    # The floors and the ceiling.
    for x0, x1 in zip(np.linspace(WEST, EAST, 4), np.linspace(WEST, EAST, 4)[1:]):
        for y0, y1, name, tile in ((FRONT, -4.8, 'pn_floor', 1.6), (-4.8, MIDDLE[0], 'pn_floor', 1.6), (MIDDLE[0], 2.0, 'pn_concrete', 2.0),
                                   (2.0, BACK, 'pn_concrete', 2.0)):
            m.face([(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], (0, 0, 1), name, tile=tile)
        for y0, y1 in ((-8.17, -4.8), (-4.8, MIDDLE[0]), (MIDDLE[0], 2.0), (2.0, BACK)):
            m.face([(x0, y0, CEIL), (x1, y0, CEIL), (x1, y1, CEIL), (x0, y1, CEIL)], (0, 0, -1), W, (206, 200, 188))
    m.solid((0.0, -8.17, F - 0.1), (8.02, BACK, F))
    m.solid((WEST, -8.17, CEIL), (EAST, BACK, CEIL + 0.05))
    # The side walls.
    wall(0, WEST, (FRONT, MIDDLE[0]), 1, SHOP_WALL, SHOP_DADO)
    wall(0, WEST, (MIDDLE[1], BACK), 1, WORK_WALL, WORK_DADO)
    a, b = EAST_DOORS
    wall(0, EAST, (FRONT, MIDDLE[0]), -1, SHOP_WALL, SHOP_DADO, [(a[0], a[1], F, DOOR_TOP), (a[0], a[1], DOOR_TOP + 0.06, HEAD)], 0.02)
    w0, w1, z0, z1 = EAST_WINDOW
    wall(0, EAST, (MIDDLE[1], BACK), -1, WORK_WALL, WORK_DADO, [(b[0], b[1], F, DOOR_TOP), (b[0], b[1], DOOR_TOP + 0.06, HEAD), EAST_WINDOW], 0.02)
    # What is left of the thickness of the east wall, up to the recesses of the building.
    for y0, y1, low, high in ((-8.17, a[0], F, CEIL), (a[1], w0, F, CEIL), (w0, w1, F, z0), (w0, w1, z1, CEIL), (w1, b[0], F, CEIL),
                              (b[1], BACK, F, CEIL), (a[0], a[1], HEAD, CEIL), (b[0], b[1], HEAD, CEIL)):
        m.solid((EAST + 0.02, y0, low), (8.02, y1, high))
    reveals(0, a[0], a[1], F, DOOR_TOP, EAST, EAST_GLASS)
    reveals(0, a[0], a[1], DOOR_TOP + 0.06, HEAD, EAST, EAST_GLASS)
    reveals(0, b[0], b[1], F, DOOR_TOP, EAST, EAST_GLASS)
    reveals(0, b[0], b[1], DOOR_TOP + 0.06, HEAD, EAST, EAST_GLASS)
    reveals(0, w0, w1, z0, z1, EAST, EAST_GLASS)
    # Glass over the first door, a bar under it, and the window of the workshop.
    for low, high in (a, b):
        box((EAST_GLASS - 0.04, low, DOOR_TOP), (EAST_GLASS + 0.04, high, DOOR_TOP + 0.06), STEEL, (130, 132, 138), solid=True)
        pane(0, EAST_GLASS, low, high, DOOR_TOP + 0.06, HEAD)
    pane(0, EAST_GLASS, w0, w1, z0, z1)
    for _, _, (c, d), (e, g), (i, j) in EAST_LEAVES:
        pane(0, EAST_GLASS, e, g, F + 0.45, F + 2.1)
        for low, high, z0_, z1_ in ((e, g, F, F + 0.45), (i, j, F, F + 2.1), (min(e, i), max(g, j), F + 2.1, F + 2.16)):
            box((EAST_GLASS - 0.04, low, z0_), (EAST_GLASS + 0.04, high, z1_), STEEL, (130, 132, 138), solid=True)
        m.solid((EAST_GLASS - 0.03, e, F), (EAST_GLASS + 0.03, g, F + 2.1))
        pane(0, EAST_GLASS, min(e, i), max(g, j), F + 2.16, DOOR_TOP)
    mid = (w0 + w1) / 2
    box((EAST_GLASS - 0.03, mid - 0.025, z0 + 0.04), (EAST_GLASS + 0.03, mid + 0.025, z1 - 0.04), STEEL, (130, 132, 138))
    box((EAST - 0.07, w0 - 0.04, z0 - 0.04), (EAST, w1 + 0.04, z0), WOOD, (170, 140, 110))
    # The back wall.
    wall(1, BACK, (WEST, EAST), -1, WORK_WALL, WORK_DADO)
    # The partition: a doorway and a window through which customers see the bench.
    holes = [(4.55, 5.75, F, F + 2.2), (1.0, 3.7, F + 1.05, F + 2.15)]
    wall(1, MIDDLE[0], (WEST, EAST), -1, SHOP_WALL, SHOP_DADO, holes, 0.0)
    wall(1, MIDDLE[1], (WEST, EAST), 1, WORK_WALL, WORK_DADO, holes, 0.1)
    reveals(1, 4.55, 5.75, F, F + 2.2, *MIDDLE, (150, 112, 74))
    reveals(1, 1.0, 3.7, F + 1.05, F + 2.15, *MIDDLE, (150, 112, 74))
    pane(1, -1.5, 1.0, 3.7, F + 1.05, F + 2.15, frame=(150, 112, 74))
    front_wall()


def pane(axis, at, a, b, z0, z1, frame=(130, 132, 138)):
    """A window: a frame, clear glass and collision. axis: the axis through it."""
    def point(through, along, z):
        q = [0.0, 0.0, z]
        q[axis], q[1 - axis] = through, along
        return q

    def bar(a0, a1, low, high):
        box(point(at - 0.03, a0, low), point(at + 0.03, a1, high), W, frame)
    bar(a, a + 0.04, z0, z1)
    bar(b - 0.04, b, z0, z1)
    bar(a + 0.04, b - 0.04, z0, z0 + 0.04)
    bar(a + 0.04, b - 0.04, z1 - 0.04, z1)
    n = [0, 0, 0]
    n[axis] = -1
    glass.face([point(at, a + 0.04, z0 + 0.04), point(at, b - 0.04, z0 + 0.04), point(at, b - 0.04, z1 - 0.04), point(at, a + 0.04, z1 - 0.04)],
               n, 'pn_glass', (215, 215, 215))
    m.solid(point(at - 0.03, a, z0), point(at + 0.03, b, z1))


def front_wall():
    frame = (130, 132, 138)
    for a, b in PANES:
        pane(1, GLASS_Y, a, b, SILL, HEAD)
        # The low wall under each pane.
        box((a, -8.17, -1.70), (b, FRONT, SILL), 'pn_stone', tile=1.2, solid=True)
    for a, b in ((0.0, 0.15), (1.87, 1.93), (3.17, 3.23), (4.33, SOUTH_DOOR[0]), (SOUTH_DOOR[1], 5.91), (7.56, 8.02)):
        box((a, -8.17, -1.70), (b, FRONT, HEAD), 'pn_stone' if b - a > 0.2 else W, (255, 255, 255) if b - a > 0.2 else frame,
            tile=1.2, solid=True)
    a, b = SOUTH_DOOR
    box((a, -8.17, DOOR_TOP), (b, -8.11, DOOR_TOP + 0.06), STEEL, frame, solid=True)
    pane(1, GLASS_Y, a, b, DOOR_TOP + 0.06, HEAD)
    # The step before the door and the wall over the front, seen from inside.
    m.face([(a, -8.17, F), (b, -8.17, F), (b, FRONT, F), (a, FRONT, F)], (0, 0, 1), STEEL, (170, 170, 170))
    m.face([(a, -8.17, -1.70), (b, -8.17, -1.70), (b, -8.17, F), (a, -8.17, F)], (0, -1, 0), STEEL, (130, 130, 130))
    upright(1, FRONT, (0.0, HEAD), (8.02, CEIL), 1, W, SHOP_WALL)
    m.face([(0.0, -8.17, HEAD), (8.02, -8.17, HEAD), (8.02, FRONT, HEAD), (0.0, FRONT, HEAD)], (0, 0, -1), W, (160, 156, 148))
    m.solid((0.0, -8.17, HEAD), (8.02, FRONT, CEIL))
    for x in (WEST, EAST):  # the ends of the front wall between the side walls and the glass
        for z0, z1 in ((F, HEAD),):
            m.face([(x, FRONT, z0), (x, -8.17, z0), (x, -8.17, z1), (x, FRONT, z1)], (1 if x == WEST else -1, 0, 0), W, SHOP_WALL)


def lamp(x, y, z=F + 2.55):
    """A long fluorescent lamp on two chains."""
    for dx in (-0.45, 0.45):
        m.rod((x + dx, y, z + 0.08), (x + dx, y, CEIL), 0.006, STEEL, (90, 90, 90), sides=4, caps=False)
    box((x - 0.6, y - 0.13, z), (x + 0.6, y + 0.13, z + 0.08), STEEL, (150, 156, 160))
    neon.face([(x - 0.56, y - 0.1, z - 0.004), (x + 0.56, y - 0.1, z - 0.004), (x + 0.56, y + 0.1, z - 0.004), (x - 0.56, y + 0.1, z - 0.004)], (0, 0, -1), W,
              (255, 250, 228), light=1.0)


# ------------------------------------------------------------------------------------------------ furniture
def chair(x, y, towards, colour=(150, 44, 56)):
    """A chair. towards: the direction in which the person on it looks, a unit step along x or y."""
    fx, fy = towards
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            box((x + dx - 0.02, y + dy - 0.02, F), (x + dx + 0.02, y + dy + 0.02, F + 0.41), STEEL, (170, 172, 180), skip='zZ')
    box((x - 0.22, y - 0.22, F + 0.41), (x + 0.22, y + 0.22, F + 0.46), LEATHER, colour, fit=True)
    bx, by = x - fx * 0.2, y - fy * 0.2
    wide, thin = (0.21, 0.025) if fy else (0.025, 0.21)
    for side in (-1, 1):
        px, py = bx + side * 0.19 * abs(fy), by + side * 0.19 * abs(fx)
        box((px - 0.018, py - 0.018, F + 0.46), (px + 0.018, py + 0.018, F + 0.92), STEEL, (170, 172, 180), skip='z')
    box((bx - wide, by - thin, F + 0.68), (bx + wide, by + thin, F + 0.9), LEATHER, colour, fit=True)
    m.solid((x - 0.22, y - 0.22, F), (x + 0.22, y + 0.22, F + 0.46))
    m.solid((bx - wide, by - thin, F + 0.46), (bx + wide, by + thin, F + 0.92))


def table(x0, x1, y0, y1, height, top=(188, 150, 112), shelf=True):
    z = F + height
    box((x0, y0, z - 0.05), (x1, y1, z), WOOD, top)
    for x in (x0 + 0.04, x1 - 0.1):
        for y in (y0 + 0.04, y1 - 0.1):
            box((x, y, F), (x + 0.06, y + 0.06, z - 0.05), STEEL, (96, 100, 108), skip='zZ')
    if shelf:
        box((x0 + 0.08, y0 + 0.08, F + 0.24), (x1 - 0.08, y1 - 0.08, F + 0.27), WOOD, (160, 124, 92))
    deep = 'x' if x1 - x0 < y1 - y0 else 'y'
    low, high = (x0, x1) if deep == 'x' else (y0, y1)
    cuts = np.linspace(low, high, max(2, math.ceil((high - low) / 0.35) + 1))
    for a, b in zip(cuts, cuts[1:]):
        m.solid((a, y0, F) if deep == 'x' else (x0, a, F), (b, y1, z) if deep == 'x' else (x1, b, z))


def can(x, y, z, radius, height, colour, sides=8, texture=W):
    m.rod((x, y, z), (x, y, z + height), radius, texture, colour, sides=sides)


SKETCH_TABLE = (1.25, -5.85)


def sketch_table():
    """Where the owner draws a sign with a customer: a chair on the west and one on the east."""
    x, y = SKETCH_TABLE
    table(x - 0.42, x + 0.42, y - 0.45, y + 0.45, 0.74, (214, 180, 140), shelf=False)
    chair(x - 0.72, y, (1, 0))
    chair(x + 0.72, y, (-1, 0))
    lying('sketch', x - 0.14, y - 0.05, F + 0.742, 0.34, 0.26, -90)   # upright for the west chair
    lying('swatches', x + 0.18, y + 0.2, F + 0.744, 0.3, 0.22, 90)
    for k, colour in enumerate((PINK, CYAN, YELLOW, GREEN)):
        tube(neon, [(x + 0.02 + 0.05 * k, y - 0.34, F + 0.752), (x + 0.02 + 0.05 * k, y - 0.06, F + 0.752)], colour, 0.009, 0.8)
    can(x - 0.25, y + 0.3, F + 0.74, 0.04, 0.09, (236, 232, 220))
    box((x - 0.06, y + 0.27, F + 0.74), (x + 0.1, y + 0.285, F + 0.752), W, (220, 170, 40))


def shop_front():
    """The two display windows: signs that the street sees."""
    for x0, x1 in ((0.2, 3.9), (6.15, 7.55)):
        box((x0, -8.02, F), (x1, -7.55, F + 0.34), WOOD, (96, 64, 84), solid=True)
        for y0 in (-8.02, -7.75):
            m.solid((x0, y0, F + 0.34), (x1, y0 + 0.27, F + 1.45))   # the signs that stand on it
        box((x0 - 0.02, -8.04, F + 0.34), (x1 + 0.02, -7.53, F + 0.37), WOOD, (196, 164, 120))
    # Open, on two posts.
    for name, x, z in (('open', 0.95, F + 0.82), ('glass', 6.85, F + 0.95)):
        wide, high, _ = SIGNS[name]
        for side in (-0.3, 0.3):
            m.rod((x + side * wide, -7.78, F + 0.37), (x + side * wide, -7.78, z), 0.012, STEEL, (80, 80, 86), sides=4)
        tubes_of(name, (x, -7.74, z), (0, -1), neon, 0.014)
        box((x - 0.14, -7.72, F + 0.37), (x + 0.14, -7.6, F + 0.47), STEEL, (60, 60, 66))   # its transformer
    m.rod((2.75, -7.78, F + 0.37), (2.75, -7.78, F + 0.47), 0.13, STEEL, (70, 70, 78), sides=10)   # the turntable of the star
    for k, x in enumerate((1.75, 3.55)):
        can(x, -7.75, F + 0.37, 0.07, 0.11, (150, 80, 60))
        for dx, dy, h in ((0, 0, 0.3), (0.04, 0.02, 0.22), (-0.04, -0.01, 0.25)):
            m.rod((x, -7.75, F + 0.46), (x + dx * 2, -7.75 + dy * 2, F + 0.46 + h), 0.018, W, (80, 120, 70), sides=4)
    flat_picture('hours', (6.55, GLASS_Y + 0.045, F + 1.55), (0, 1), 0.36, 0.25, 0.0)
    flat_picture('hours', (6.55, GLASS_Y - 0.045, F + 1.55), (0, -1), 0.36, 0.25, 0.0)


def turning_star():
    """A double star that turns in the window."""
    at = (2.75, -7.78, F + 0.86)
    part = sets.Mesh(sets.Set(p, 'star', (0, 0, 0), -90, 0))
    for colour, outer, inner in ((YELLOW, 0.36, 0.15), (PINK, 0.2, 0.085)):
        _, corners = star(colour, 0, 0, outer, inner)
        for turned in (0, 1):
            tube(part, [(0 if turned else x, x if turned else 0, z) for x, z in corners], colour, 0.012)
    tube(part, [(0, 0, -0.39), (0, 0, 0.38)], (150, 152, 160), 0.012, 0.7)
    made = part.part()
    bright(made)
    return p.make([made], at, name='pn_star')


def samples():
    """The signs on the walls of the front room."""
    sign('cocktails', (WEST, -6.45, F + 1.75), (1, 0))
    sign('motel', (WEST, -4.15, F + 1.85), (1, 0))
    sign('eat', (WEST, -2.45, F + 1.65), (1, 0))
    sign('dice', (EAST, -7.05, F + 1.75), (-1, 0))
    sign('shoe', (EAST, -5.75, F + 1.9), (-1, 0))
    flat_picture('photo', (EAST, -4.55, F + 1.65), (-1, 0), 0.6, 0.42)
    flat_picture('prices', (4.15, MIDDLE[0], F + 1.55), (0, -1), 0.56, 0.7)
    flat_picture('orders', (6.6, MIDDLE[0], F + 1.55), (0, -1), 1.35, 0.9)
    flat_picture('calendar', (0.6, MIDDLE[0], F + 1.55), (0, -1), 0.36, 0.48)


def waiting_bench():
    """By the east wall, looking across at the signs."""
    x0, x1, y0, y1 = 7.05, EAST, -6.25, -4.85
    box((x0, y0, F + 0.3), (x1, y1, F + 0.44), LEATHER, (60, 110, 116), fit=True)
    box((x1 - 0.14, y0, F + 0.44), (x1, y1, F + 0.95), LEATHER, (60, 110, 116), fit=True)
    for y in (y0 + 0.04, y1 - 0.1):
        for x in (x0 + 0.04, x1 - 0.1):
            box((x, y, F), (x + 0.06, y + 0.06, F + 0.3), STEEL, (170, 172, 180), skip='zZ')
    m.solid((x0, y0, F), (x1, y1, F + 0.44))
    m.solid((x1 - 0.14, y0, F + 0.44), (x1, y1, F + 0.95))
    base.occupies((x0, y0, 0), (x1, y1, F + 0.9))


def partition_stock():
    """Behind the counter: transformers and cable on a shelf."""
    for z in (0.35, 0.75):
        box((0.2, -1.86, F + z), (0.95, MIDDLE[0], F + z + 0.03), WOOD, (170, 130, 96))
    for x in (0.2, 0.92):
        box((x, -1.86, F), (x + 0.03, MIDDLE[0], F + 0.78), STEEL, (90, 94, 100))
    for k, x in enumerate((0.26, 0.5, 0.74)):
        for z in (0.0, 0.38, 0.78):
            if (k + int(z * 10)) % 4 != 1:
                box((x, -1.82, F + z), (x + 0.17, -1.62, F + z + 0.2), STEEL, ((60, 66, 74), (44, 74, 92), (96, 60, 48))[(k + int(z * 7)) % 3])
    m.solid((0.2, -1.86, F), (0.95, MIDDLE[0], F + 0.8))


def bending_bench():
    """The heart of the shop: the ribbon burner, the hand torch, the asbestos board with a tube on it, the blow hoses. The owner
    stands north of it and looks south, through the window into the shop."""
    x0, x1, y0, y1 = 1.9, 3.95, 0.15, 0.95
    table(x0, x1, y0, y1, 0.92, (110, 108, 104))
    top = F + 0.92
    box((x0 + 0.02, y0 + 0.02, top), (x1 - 0.02, y1 - 0.02, top + 0.006), W, (176, 172, 160), skip='z')
    # The ribbon burner with its row of blue flames.
    box((2.05, 0.48, top), (2.8, 0.62, top + 0.09), STEEL, (84, 80, 76))
    for x in np.arange(2.11, 2.77, 0.055):
        neon.rod((x, 0.55, top + 0.09), (x, 0.55, top + 0.15), 0.018, W, (90, 150, 255), sides=4, caps=False, end_radius=0.002)
    tube(neon, [(1.93, 0.55, top + 0.165), (2.3, 0.55, top + 0.165)], (235, 240, 245), 0.009, 0.95)
    tube(neon, [(2.3, 0.55, top + 0.165), (2.6, 0.55, top + 0.165)], ORANGE, 0.011)
    tube(neon, [(2.6, 0.55, top + 0.165), (2.98, 0.55, top + 0.165)], (235, 240, 245), 0.009, 0.95)
    # The crossfire torch.
    for dy in (-0.14, 0.14):
        m.rod((3.15, 0.55 + dy, top), (3.15, 0.55 + dy, top + 0.12), 0.015, STEEL, (190, 160, 90), sides=6)
        m.rod((3.15, 0.55 + dy, top + 0.12), (3.15, 0.55 + dy * 0.35, top + 0.17), 0.018, STEEL, (190, 160, 90), sides=6)
        neon.rod((3.15, 0.55 + dy * 0.35, top + 0.17), (3.15, 0.55, top + 0.185), 0.012, W, (255, 170, 60), sides=4, caps=False, end_radius=0.002)
    # A letter that is half bent, on the asbestos board, over its drawing.
    lying('pattern', 3.55, 0.55, top + 0.009, 0.7, 0.36, 180)
    tube(m, [(3.8, 0.66, top + 0.025), (3.8, 0.46, top + 0.025), (3.67, 0.44, top + 0.025), (3.61, 0.62, top + 0.025)], (226, 232, 236), 0.009)
    # The blow hose with its mouthpiece, pliers, a file and a mug.
    tube(m, [(2.0, 0.8, top + 0.02), (2.2, 0.87, top + 0.015), (2.6, 0.84, top + 0.015), (2.95, 0.88, top + 0.015), (3.2, 0.8, top + 0.02)],
         (150, 60, 50), 0.012)
    box((3.35, 0.79, top), (3.55, 0.83, top + 0.02), STEEL, (60, 64, 72))
    box((3.37, 0.86, top), (3.6, 0.885, top + 0.015), STEEL, (130, 130, 136))
    can(2.0, 0.28, top, 0.042, 0.095, (60, 110, 116))
    for x in (2.1, 2.4):   # gas bottles under the bench, with their hose to the burner
        can(x, 0.6, F, 0.11, 0.72, (60, 130, 90) if x < 2.2 else (180, 52, 44), 10)
        m.rod((x, 0.6, F + 0.72), (x, 0.6, F + 0.8), 0.04, STEEL, (190, 160, 90), sides=6)
    tube(m, [(2.4, 0.6, F + 0.8), (2.5, 0.56, F + 0.75), (2.56, 0.55, top)], (40, 40, 44), 0.012)
    base.occupies((x0, y0, 0), (x1, y1, top))


def pattern_table():
    """Glass tube letters are laid on the drawing and wired here."""
    x0, x1, y0, y1 = 1.1, 3.5, 2.35, 3.35
    table(x0, x1, y0, y1, 0.88, (176, 138, 100))
    top = F + 0.88
    lying('pattern', 2.25, 2.85, top + 0.004, 1.9, 0.95)
    sx, sy = 1.9 / 512, 0.95 / 256
    for colour, corners in word('LUCKY', RED, 256, 70, 110, 0.2)[:4]:
        tube(m, [(2.25 + (x - 256) * sx, 2.85 + (y - 128) * sy, top + 0.02) for x, y in corners], (222, 226, 232), 0.011)
    for k, x in enumerate((1.2, 1.28, 1.36)):
        tube(m, [(x, 2.42, top + 0.015), (x, 3.28, top + 0.015)], (214, 222, 228), 0.009)
    can(3.35, 2.5, top, 0.05, 0.11, (150, 80, 60))
    for dx in (-0.015, 0.0, 0.02):
        m.rod((3.35 + dx, 2.5, top + 0.06), (3.35 + 2.5 * dx, 2.51, top + 0.22), 0.005, W, (230, 180, 60), sides=4)
    box((3.12, 3.06, top), (3.44, 3.22, top + 0.17), STEEL, (150, 60, 50))   # the radio, its speaker and dial to the south
    box((3.15, 3.052, top + 0.03), (3.28, 3.06, top + 0.14), STEEL, (60, 62, 68), skip='Y')
    box((3.31, 3.052, top + 0.09), (3.41, 3.06, top + 0.13), W, (240, 220, 150), skip='Y')
    m.rod((3.4, 3.18, top + 0.17), (3.55, 3.25, top + 0.6), 0.004, STEEL, (200, 200, 206), sides=4)
    for x in (1.5, 2.3, 3.0):
        box((x, 2.55, F + 0.27), (x + 0.3, 3.15, F + 0.38), W, (176, 142, 100))
    base.occupies((x0, y0, 0), (x1, y1, top))


def pump_station():
    """Where a bent tube is emptied, baked with 15,000 volts and filled with gas. Against the west wall."""
    x0, x1, y0, y1 = WEST, 0.9, -0.95, 1.55
    table(x0, x1, y0, y1, 0.86, (98, 84, 72))
    top = F + 0.86
    # The manifold: a frame on the wall with glass pipes, taps and the gauge.
    box((x0, -0.6, top + 0.35), (x0 + 0.04, 1.2, top + 1.25), WOOD, (120, 88, 64))
    glassy = (200, 225, 235)
    tube(m, [(x0 + 0.09, -0.5, top + 1.05), (x0 + 0.09, 1.1, top + 1.05)], glassy, 0.018)
    for y in (-0.35, 0.05, 0.45, 0.85):
        tube(m, [(x0 + 0.09, y, top + 1.05), (x0 + 0.09, y, top + 0.55), (x0 + 0.3, y, top + 0.45), (x0 + 0.3, y, top + 0.04)], glassy, 0.011)
        box((x0 + 0.07, y - 0.035, top + 0.78), (x0 + 0.15, y + 0.035, top + 0.83), STEEL, (170, 60, 50))
    m.rod((x0 + 0.04, 1.02, top + 0.8), (x0 + 0.1, 1.02, top + 0.8), 0.11, STEEL, (190, 160, 90), sides=12)
    m.rod((x0 + 0.1, 1.02, top + 0.8), (x0 + 0.105, 1.02, top + 0.8), 0.095, W, (240, 236, 220), sides=12)
    m.rod((x0 + 0.11, 1.02, top + 0.8), (x0 + 0.11, 0.97, top + 0.86), 0.005, W, (20, 20, 20), sides=4)
    # A tube on the pump, lit while it is filled.
    tube(neon, [(0.5, -0.4, top + 0.05), (0.5, 0.45, top + 0.05), (0.62, 0.55, top + 0.05), (0.74, 0.45, top + 0.05), (0.74, -0.4, top + 0.05)],
         VIOLET, 0.012)
    # The great transformer and the pump under the table.
    box((x0 + 0.06, -0.8, F + 0.27), (0.75, -0.2, F + 0.72), STEEL, (70, 92, 84))
    for y in (-0.65, -0.35):
        can(0.42, y, F + 0.72, 0.045, 0.1, (232, 226, 210))
    box((x0 + 0.1, 0.55, F + 0.27), (0.7, 1.15, F + 0.55), STEEL, (44, 74, 112))
    m.rod((0.7, 0.85, F + 0.42), (0.78, 0.85, F + 0.42), 0.13, STEEL, (50, 50, 56), sides=10)
    flat_picture('danger', (x0, -0.84, F + 1.55), (1, 0), 0.4, 0.27)
    flat_picture('note', (x0, 1.4, F + 1.6), (1, 0), 0.34, 0.2)
    # Flasks of gas in a rack at its end.
    for k, colour in enumerate(((190, 60, 50), (60, 100, 180), (190, 60, 50))):
        y = 1.72 + 0.17 * k
        can(0.29, y, F, 0.07, 0.85, colour, 10)
        m.rod((0.29, y, F + 0.85), (0.29, y, F + 0.95), 0.025, STEEL, (190, 160, 90), sides=6)
    box((x0, 1.62, F + 0.55), (0.4, 2.16, F + 0.59), STEEL, (90, 94, 100))
    m.solid((x0, 1.64, F), (0.37, 2.14, F + 0.95))
    base.occupies((x0, y0, 0), (x1, y1, top))


def stock_racks():
    """Straight tubes of white and coloured glass in their racks, in the north-west corner."""
    x0, x1, y = 0.3, 3.3, BACK
    for x in (x0, x0 + 1.0, x0 + 2.0, x1):
        box((x - 0.03, y - 0.05, F), (x + 0.03, y, F + 2.45), WOOD, (150, 112, 80))
        for z in (0.6, 1.05, 1.5, 1.95, 2.35):
            box((x - 0.025, y - 0.32, F + z - 0.04), (x + 0.025, y - 0.05, F + z), WOOD, (150, 112, 80))
    rng = np.random.default_rng(31)
    tints = ((222, 232, 236), (222, 232, 236), (230, 170, 190), (180, 220, 190), (180, 200, 236), (236, 220, 170))
    for z in (0.6, 1.05, 1.5, 1.95, 2.35):
        for k in range(8):
            d = 0.07 + 0.033 * k
            a, b = x0 + rng.uniform(-0.05, 0.12), x1 - rng.uniform(-0.05, 0.3)
            tube(m, [(a, y - d, F + z + 0.012), (b, y - d, F + z + 0.012)], tints[int(rng.integers(len(tints)))], 0.009)
    m.solid((x0 - 0.03, y - 0.32, F), (x1 + 0.03, y, F + 2.45))
    base.occupies((x0, y - 0.32, 0), (x1, y, F + 2.4))


def proud_piece():
    """The thunderbird, on the back wall where the doorway of the shop shows it."""
    sign('bird', (5.0, BACK, F + 1.72), (0, -1))
    box((3.9, BACK - 0.22, F + 0.5), (6.1, BACK, F + 0.54), WOOD, (170, 130, 96))
    for k, x in enumerate((4.05, 4.5, 5.05, 5.6)):
        box((x, BACK - 0.2, F + 0.54), (x + 0.3, BACK - 0.03, F + 0.72), STEEL, ((60, 66, 74), (96, 60, 48))[k % 2])
    for x in (3.95, 6.0):
        box((x, BACK - 0.2, F), (x + 0.05, BACK - 0.05, F + 0.5), STEEL, (90, 94, 100))
    m.solid((3.9, BACK - 0.22, F), (6.1, BACK, F + 0.72))
    base.occupies((3.9, BACK - 0.22, 0), (6.1, BACK, F + 0.7))


def shipping():
    """A crate with a finished sign in straw, ready for the delivery door."""
    x0, x1, y0, y1 = 6.55, 7.55, 4.3, 4.63
    box((x0, y0, F), (x1, y1, F + 0.5), WOOD, (206, 176, 128), solid=True)
    for x in (x0 + 0.08, x1 - 0.14):
        box((x, y0 - 0.012, F), (x + 0.06, y0, F + 0.5), WOOD, (190, 150, 110))
    box((x0 + 0.06, y0 + 0.06, F + 0.5), (x1 - 0.06, y1 - 0.06, F + 0.54), W, (200, 170, 90))
    tube(neon, [(x0 + 0.2, 4.4, F + 0.56), (x0 + 0.5, 4.56, F + 0.56), (x0 + 0.8, 4.4, F + 0.56), (x0 + 0.2, 4.4, F + 0.56)], GREEN, 0.012)
    box((x0 + 0.1, 4.34, F + 0.86), (x1 - 0.1, 4.6, F + 1.2), WOOD, (188, 156, 112))
    m.solid((x0, y0, F), (x1, y1, F + 1.2))
    for x in (x0 + 0.14, x1 - 0.2):
        box((x, y0 + 0.06, F + 0.5), (x + 0.06, y1 - 0.06, F + 0.86), WOOD, (160, 124, 92))


def aging_board():
    """Freshly filled tubes burn here for a day, on the back of the partition."""
    y = MIDDLE[1]
    box((5.95, y, F + 0.95), (7.55, y + 0.04, F + 2.3), WOOD, (110, 80, 58))
    for k, colour in enumerate((RED, BLUE, GREEN, PINK, YELLOW, CYAN, VIOLET, ORANGE, TUBE_WHITE)):
        x = 6.1 + 0.165 * k
        tube(neon, [(x, y + 0.09, F + 1.08), (x, y + 0.09, F + 2.16 - 0.12 * (k % 3))], colour, 0.011)
    box((6.0, y, F + 0.82), (7.5, y + 0.14, F + 0.95), STEEL, (60, 66, 74))
    table(6.1, 7.5, -1.42, -0.85, 0.76, (150, 116, 84))
    box((6.25, -1.34, F + 0.76), (6.6, -1.0, F + 0.94), STEEL, (44, 74, 92))
    box((6.8, -1.3, F + 0.76), (7.3, -1.0, F + 0.8), W, (176, 142, 100))


def work_stool(x, y):
    m.rod((x, y, F + 0.56), (x, y, F + 0.62), 0.16, LEATHER, (60, 60, 68), sides=10)
    for dx, dy in ((0.11, 0.11), (-0.11, 0.11), (0.11, -0.11), (-0.11, -0.11)):
        m.rod((x + dx * 1.3, y + dy * 1.3, F), (x + dx * 0.6, y + dy * 0.6, F + 0.57), 0.014, STEEL, (110, 110, 116), sides=4)
    m.solid((x - 0.16, y - 0.16, F), (x + 0.16, y + 0.16, F + 0.62))


def clutter():
    # A bin of broken glass, a broom, and a low crate of old letters under the window.
    for x, y in ((3.85, 0.3), (0.45, 4.3)):
        m.rod((x, y, F), (x, y, F + 0.5), 0.17, STEEL, (96, 108, 104), sides=10, end_radius=0.2, caps=False, inside=True)
        for k in range(5):
            a = k * 1.3
            tube(m, [(x, y, F + 0.1), (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), F + 0.6 + 0.03 * k)], (206, 226, 232), 0.008)
        m.solid((x - 0.2, y - 0.2, F), (x + 0.2, y + 0.2, F + 0.5))
    box((7.1, 0.35, F), (7.58, 1.75, F + 0.34), WOOD, (206, 176, 128))
    m.solid((7.1, 0.35, F), (7.58, 1.75, F + 0.6))
    for k, colour in enumerate(((150, 44, 40), (44, 90, 120), (190, 160, 60), (150, 44, 40))):
        box((7.16, 0.45 + 0.32 * k, F + 0.34), (7.5, 0.53 + 0.32 * k, F + 0.6 - 0.03 * (k % 2)), STEEL, colour)
    m.rod((3.65, BACK - 0.12, F + 0.05), (3.55, BACK - 0.03, F + 1.45), 0.015, WOOD, (200, 160, 110), sides=5)
    box((3.5, BACK - 0.22, F), (3.82, BACK - 0.08, F + 0.1), W, (190, 150, 70))


def marquee():
    """The next job: an old arrow sign on two trestles, half repainted, with some of its bulbs back in."""
    top = F + 0.82
    d = -1.0   # its place along y
    for y in (1.15 + d, 2.45 + d):
        for x, lean in ((4.5, 0.08), (5.45, -0.08)):
            m.rod((x, y - 0.18, F), (x + lean, y, top - 0.05), 0.022, WOOD, (190, 150, 108), sides=4)
            m.rod((x, y + 0.18, F), (x + lean, y, top - 0.05), 0.022, WOOD, (190, 150, 108), sides=4)
        box((4.45, y - 0.04, top - 0.08), (5.5, y + 0.04, top - 0.03), WOOD, (190, 150, 108))
    # The arrow: its shaft and its head, red with a cream middle.
    z = top - 0.03
    box((4.68, 0.75 + d, z), (5.28, 2.15 + d, z + 0.09), W, (160, 44, 40))
    head = [(4.45, 2.15 + d), (5.51, 2.15 + d), (4.98, 2.95 + d)]
    m.face([(x, y, z + 0.09) for x, y in head], (0, 0, 1), W, (160, 44, 40))
    for (ax, ay), (bx, by) in zip(head, head[1:] + head[:1]):
        out = (by - ay, ax - bx, 0)
        m.face([(ax, ay, z), (bx, by, z), (bx, by, z + 0.09), (ax, ay, z + 0.09)], out, W, (130, 36, 34))
    box((4.8, 0.87 + d, z + 0.09), (5.16, 2.15 + d, z + 0.096), W, (232, 220, 186), skip='z')
    for x in (4.74, 5.22):
        for k, y in enumerate(np.arange(0.85 + d, 2.1 + d, 0.2)):
            colour = (255, 226, 130) if (k + int(x * 10)) % 3 else (74, 66, 60)
            m.rod((x, y, z + 0.09), (x, y, z + 0.14), 0.032, W, colour, sides=6, end_radius=0.018)
    tube(m, [(4.86, 1.0 + d, z + 0.12), (4.86, 1.9 + d, z + 0.12), (4.98, 2.1 + d, z + 0.12), (5.1, 1.9 + d, z + 0.12), (5.1, 1.0 + d, z + 0.12)],
         (222, 228, 232), 0.011)
    can(5.02, 0.82 + d, z + 0.09, 0.055, 0.1, (232, 220, 186))
    m.rod((4.9, 0.8 + d, z + 0.1), (5.1, 0.86 + d, z + 0.21), 0.008, WOOD, (170, 130, 95), sides=4)
    for y in (0.75, 1.1, 1.45, 1.8, 2.15, 2.5, 2.9):
        m.solid((4.45, y + d, F), (5.51, y + d + 0.05, top + 0.12))
    m.solid((4.45, 0.75 + d, top - 0.05), (5.51, 2.95 + d, top + 0.12))
    base.occupies((4.45, 0.75 + d, 0), (5.51, 2.95 + d, top + 0.1))


def pegboard():
    """The hand tools, each on its hook, on the west wall between the pump and the tube racks."""
    x = WEST
    box((x, 2.3, F + 1.05), (x + 0.03, 3.95, F + 2.05), WOOD, (196, 164, 118), tile=0.6)
    steel, red, yellow = (120, 122, 130), (170, 52, 44), (220, 170, 40)
    for k, (y, grip) in enumerate(((2.45, red), (2.63, yellow), (2.81, red), (2.99, (44, 74, 112)))):
        for side in (-0.035, 0.035):   # pliers and nippers
            m.rod((x + 0.05, y + side, F + 1.62), (x + 0.05, y - side * 0.4, F + 1.8), 0.012, W, grip, sides=4)
            m.rod((x + 0.05, y - side * 0.4, F + 1.8), (x + 0.05, y + side * 0.3, F + 1.9 - 0.02 * k), 0.009, STEEL, steel, sides=4)
    for y, long in ((3.2, 0.36), (3.35, 0.3), (3.5, 0.25)):   # screwdrivers
        m.rod((x + 0.05, y, F + 1.9), (x + 0.05, y, F + 1.78), 0.02, W, yellow, sides=6)
        m.rod((x + 0.05, y, F + 1.78), (x + 0.05, y, F + 1.9 - long), 0.006, STEEL, steel, sides=4)
    for y, colour in ((2.6, red), (3.05, (40, 40, 44)), (3.55, (240, 236, 224))):   # coils of cable
        _, coil = ring(None, y, F + 1.32, 0.14, 0.15, steps=8)
        tube(m, [(x + 0.05, a, b) for a, b in coil], colour, 0.014)
    box((x + 0.03, 3.74, F + 1.5), (x + 0.07, 3.78, F + 1.9), WOOD, (238, 206, 150))   # the hammer
    box((x + 0.03, 3.68, F + 1.9), (x + 0.09, 3.85, F + 1.96), STEEL, (80, 82, 90))


def pattern_chest():
    """Under the window of the partition, on the shop side: the old drawings, rolled, in their pigeonholes."""
    x0, x1, y0, y1 = 1.15, 3.55, -1.95, MIDDLE[0]
    box((x0, y1 - 0.02, F), (x1, y1, F + 0.9), WOOD, (130, 96, 70))
    for x in np.linspace(x0, x1 - 0.04, 7):
        box((x, y0, F), (x + 0.04, y1 - 0.02, F + 0.86), WOOD, (170, 130, 96))
    for z in (0.06, 0.34, 0.62, 0.86):
        box((x0, y0, F + z), (x1, y1 - 0.02, F + z + 0.04), WOOD, (186, 146, 108))
    rng = np.random.default_rng(41)
    for x in np.linspace(x0, x1 - 0.04, 7)[:-1]:
        for z in (0.1, 0.38, 0.66):
            for k in range(int(rng.integers(1, 4))):
                r = rng.uniform(0.035, 0.05)
                m.rod((x + 0.1 + 0.1 * k, y0 + 0.02, F + z + r), (x + 0.1 + 0.1 * k, y1 - 0.05, F + z + r), r, W,
                      ((226, 208, 164), (198, 168, 122), (236, 232, 220))[int(rng.integers(3))], sides=6)
    m.solid((x0, y0, F), (x1, y1, F + 0.9))
    lying('swatches', 1.55, -1.76, F + 0.902, 0.36, 0.27)
    tube(neon, [(2.2, -1.75, F + 0.912), (3.2, -1.75, F + 0.912)], CYAN, 0.011)
    can(3.4, -1.75, F + 0.9, 0.06, 0.13, (150, 80, 60))
    base.occupies((x0, y0, 0), (x1, y1, F + 0.9))


def cactus(x, y):
    """A neon cactus on a heavy foot: it goes to a motel on Friday."""
    box((x - 0.26, y - 0.16, F), (x + 0.26, y + 0.16, F + 0.12), STEEL, (60, 60, 66))
    m.rod((x, y, F + 0.12), (x, y, F + 0.3), 0.03, STEEL, (90, 90, 96), sides=6)
    for corners in (((-0.09, 0.3), (-0.09, 1.55), (0, 1.68), (0.09, 1.55), (0.09, 0.3)),
                    ((-0.09, 0.82), (-0.36, 0.9), (-0.36, 1.3), (-0.29, 1.36), (-0.23, 1.3), (-0.23, 1.0), (-0.09, 0.96)),
                    ((0.09, 0.64), (0.34, 0.72), (0.34, 1.02), (0.28, 1.08), (0.22, 1.02), (0.22, 0.82), (0.09, 0.78))):
        tube(neon, [(x + a, y, F + b) for a, b in corners], GREEN, 0.018)
    m.solid((x - 0.36, y - 0.14, F), (x + 0.36, y + 0.14, F + 1.7))
    base.occupies((x - 0.36, y - 0.16, 0), (x + 0.36, y + 0.16, F + 1.7))


def rug(x0, x1, y0, y1, colour):
    box((x0, y0, F), (x1, y1, F + 0.006), W, colour, skip='z')
    box((x0 + 0.1, y0 + 0.1, F), (x1 - 0.1, y1 - 0.1, F + 0.008), W, tuple(min(255, int(c * 1.35)) for c in colour), skip='z')


def counter_things():
    """What lies on the counter besides the bell and the papers: the telephone and a stand with sample tubes."""
    top = F + 1.04
    box((1.45, -3.85, top), (1.66, -3.65, top + 0.07), STEEL, (150, 40, 44))
    m.rod((1.44, -3.7, top + 0.1), (1.67, -3.7, top + 0.1), 0.028, W, (40, 36, 40), sides=6)
    box((2.0, -4.1, top), (2.4, -3.98, top + 0.04), WOOD, (120, 86, 62))
    for k, colour in enumerate((RED, YELLOW, GREEN, CYAN, VIOLET)):
        x = 2.04 + 0.08 * k
        tube(neon, [(x, -4.04, top + 0.04), (x, -4.04, top + 0.3)], colour, 0.009)


def thresholds():
    for low, high in EAST_DOORS:
        box((EAST_GLASS - 0.12, low - 0.03, F - 0.1), (8.02, high + 0.03, F), 'pn_stone', tile=1.2, solid=True)


def clock(x, z):
    y = BACK
    m.rod((x, y, z), (x, y - 0.05, z), 0.2, STEEL, (70, 70, 74), sides=14)
    m.rod((x, y - 0.05, z), (x, y - 0.056, z), 0.175, W, (244, 240, 226), sides=14)
    for dx, dz in ((0.07, 0.04), (-0.01, -0.14)):
        m.rod((x, y - 0.062, z), (x + dx, y - 0.062, z + dz), 0.009, W, (20, 20, 20), sides=4)


def outside():
    """The name over the shop front, in neon on the flat front of the roof."""
    at = (4.0, -8.965, 2.22)
    front = sets.Mesh(sets.Set(p, 'front', (0, 0, 0), -90, 0))
    wide, high, _ = SIGNS['name']
    flat_picture('name', at, (0, -1), wide, high, 0.025, mesh=front)
    lights = sets.Mesh(sets.Set(p, 'front_tubes', (0, 0, 0), -90, 0))
    tubes_of('name', (at[0], at[1] + 0.01, at[2]), (0, -1), lights, 0.02)
    for mesh, name, shine in ((front, 'pn_board', False), (lights, 'pn_name', True)):
        made = mesh.part()
        made.v = made.v - at
        if shine:
            bright(made)
        p.wall_sign([made], at, name=name)


def bright(part):
    """Neon gives light of its own: the same colour by day and by night."""
    colours = np.clip(part.day[:, :3].astype(float) * 255 / 185, 0, 255).astype(np.uint8)
    part.day = part.night = np.hstack([colours, part.day[:, 3:]])


shell()
for x, y in ((2.0, -6.0), (5.6, -6.0), (2.0, -3.0), (5.6, -3.0), (2.3, 0.7), (5.6, 0.7), (2.3, 3.0), (5.6, 3.0)):
    lamp(x, y)
sketch_table()
shop_front()
samples()
waiting_bench()
partition_stock()
bending_bench()
pattern_table()
pump_station()
stock_racks()
proud_piece()
shipping()
aging_board()
clutter()
work_stool(0.72, 2.85)
marquee()
pegboard()
pattern_chest()
cactus(7.22, -1.85)
rug(0.3, 2.25, -6.6, -5.1, (96, 40, 56))
rug(3.0, 6.2, -6.2, -3.0, (40, 52, 92))  # the middle of the show room
rug(4.5, 5.75, -8.0, -7.2, (60, 56, 54))
counter_things()
thresholds()
clock(3.5, F + 2.55)
outside()

sets.counter(p, (1.95, -3.45, F), 270, width=2.4, front=WOOD, front_colour=(150, 100, 150), top_colour=(200, 180, 150), style='slats',
             items=('bell', 'papers', 'coffee'), seed=3)

glass.make(glass=True)
m.make()
tubes = neon.part()
bright(tubes)
p.make([tubes], (0, 0, 0), name='pn_tubes')
moving.turn(p, turning_star(), 'z', 45, hours=(0, 24))

# The doors. The handle of each is at the end away from its hinge.
p.door('shop', (SOUTH_DOOR[0] - 0.03, GLASS_Y, F), degrees=0, limits=(-90, 90))
for hinge, degrees, _, _, _ in EAST_LEAVES:
    p.door('shop_narrow', (EAST_GLASS, hinge, F), degrees=degrees, limits=(-90, 90))
p.opening((SOUTH_DOOR[0], -8.17, F), (SOUTH_DOOR[1], FRONT, DOOR_TOP))
p.opening((SOUTH_DOOR[0], -8.17, DOOR_TOP + 0.06), (SOUTH_DOOR[1], FRONT, HEAD))
for a, b in PANES:
    p.opening((a, -8.17, SILL), (b, FRONT, HEAD))
for _, _, (a, b), (c, d), (i, j) in EAST_LEAVES:
    p.opening((EAST, a, F), (8.02, b, F + 2.07), axis=0)
    p.opening((EAST, c, F + 0.45), (8.02, d, F + 2.07), axis=0)
    p.opening((EAST, min(c, i), F + 2.05), (8.02, max(d, j), DOOR_TOP), axis=0)
for a, b in EAST_DOORS:
    p.opening((EAST, a, DOOR_TOP + 0.06), (8.02, b, HEAD), axis=0)
p.opening((EAST, EAST_WINDOW[0], EAST_WINDOW[2]), (8.02, EAST_WINDOW[1], EAST_WINDOW[3]), axis=0)
p.map_lines.append('NoOccluder=2586.23, 1092.61, 0.770373')   # it stands inside the building and would hide the room

music.add(p, 'radio', (3.28, 3.04, F + 0.98), 'K-DST', hours=(9, 19), volume=0.4, reach=14)


# ------------------------------------------------------------------------------------------------ people
def at(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(p.world((x, y, z))[0])


def heading(x, y):
    d = p.world((x, y, 0))[0] - p.world((0, 0, 0))[0]
    return round(math.degrees(math.atan2(-d[0], d[1])) % 360)


h = life.Home(p)
for name, x, y in (('street', 5.1, -9.6), ('door', 5.1, -7.4), ('mid', 5.1, -5.0), ('east', 5.1, -2.6), ('counter', 3.7, -2.9),
                   ('clerk', 1.9, -3.05), ('table', 2.75, -5.3), ('gate', 5.15, -1.0), ('work', 6.15, 2.7), ('around', 6.25, 0.0), ('aisle', 4.15, 2.15), ('north', 4.4, 3.7),
                   ('bench', 2.75, 1.7), ('pumpway', 3.9, -0.6), ('pump', 1.6, -0.5), ('pattern', 3.95, 2.85), ('rack', 2.0, 3.95),
                   ('boards', 5.4, -0.4), ('lounge', 6.1, -5.55)):
    h.point(name, x, y, F)
h.link('street', 'door', 'mid', 'east', 'gate', 'around', 'work', 'north', 'rack')
h.link('east', 'counter', 'clerk')
h.link('mid', 'table')
h.link('mid', 'lounge')
h.link('gate', 'pumpway', 'pump')
h.link('work', 'aisle', 'bench')
h.link('work', 'pattern')
h.link('gate', 'boards')
h.spot('clerk', 'clerk', (1.9, -3.1), (0, -1), 'stand', F)
h.spot('sketch', 'table', (1.45, -5.05), (0, -1), 'stand', F)
h.spot('sofa', 'lounge', (7.22, -5.55), (-1, 0), 'sit', F, up=0.07)
h.spot('bend', 'bench', (2.75, 1.35), (0, -1), 'wash', F)
h.spot('bird', 'north', (4.75, 3.9), (0, 1), 'look', F)
h.spot('pump', 'pump', (1.35, 0.3), (-1, 0), 'stand', F)
h.spot('wire', 'pattern', (3.95, 2.85), (-1, 0), 'stand', F)
h.spot('tubes', 'rack', (1.8, 3.9), (0, 1), 'look', F)
h.spot('aging', 'boards', (6.4, -0.4), (0.3, -1), 'look', F)
h.away(-14.0, -11.0, -1.67)
h.away(22.0, -11.0, -1.67)
h.person(192, 'woman', {9: 'bend', 11: 'clerk', 12: 'sketch', 13: 'bend', 16: 'bird', 17: 'clerk', 19: 'out'})   # the owner
h.person(23, 'man', {9: 'pump', 11: 'wire', 12: 'sofa', 13: 'clerk', 14: 'pump', 15: 'tubes', 16: 'aging', 17: 'wire', 19: 'out'})  # the helper

# A customer now and then: looks at the signs and waits at the counter.
NODES = [(5.1, -9.6), (5.1, -7.4), (5.1, -5.3), (3.3, -4.95), (2.2, -4.95), (5.1, -2.6)]
LINKS = '1-2,2-3,3-4,4-5,3-6'
SPOTS = [(5, (0, 1)), (4, (-1, 0.1)), (6, (0.6, 1))]   # at the counter, the signs of the west wall, the order board
EXITS = [(-16.0, -10.0), (24.0, -10.0)]
p.ini = '''[Indoor.PalomaNeon]
Box=%s, %s
Sky=4
Windows=1
''' % (at(WEST, -8.17, F - 0.5), at(8.02, BACK, CEIL + 0.1))
p.ini += '''
[Shop.PalomaNeon]
Center=%s
Radius=45
PickRadius=30
Max=1
Interval=40,90
Outside=1
%s
%s
Links=%s
%s
''' % (at(4.0, -3.0), '\n'.join('Exit%d=%s' % (i + 1, at(*q)) for i, q in enumerate(EXITS)),
       '\n'.join('Node%d=%s' % (i + 1, at(*q)) for i, q in enumerate(NODES)), LINKS,
       '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)))


# ------------------------------------------------------------------------------------------------ what must work
floor = F + 0.6
p.street = p.world((5.1, -11.0, floor))[0]
p.goals = {name: p.world((*q, floor))[0] for name, q in {
    'inside the front door': (5.1, -6.8), 'at the counter': (2.0, -4.7), 'behind the counter': (1.9, -3.05), 'the sketch table': (2.6, -5.85),
    'the bench in the window': (3.9, -6.9), 'inside the east door': (6.6, -3.0), 'the bending bench': (2.75, 1.6), 'the pump': (1.35, 0.2),
    'the pattern table': (3.9, 2.85), 'the tube racks': (2.0, 3.9), 'the thunderbird': (5.0, 3.9), 'inside the delivery door': (6.6, 3.5),
    'the aging board': (6.3, -0.4)}.items()}
EYES = [p.world((x, y, F + 1.65))[0] for x, y in ((5.1, -7.3), (2.8, -7.0), (6.6, -7.0), (3.8, -4.9), (1.0, -3.0), (6.5, -3.0), (6.6, -2.0),
                                                  (5.1, -0.6), (6.6, 3.5), (6.5, 1.0), (4.2, 1.9), (1.8, 1.7), (1.4, 3.9), (6.4, 3.9),
                                                  (4.0, -0.5), (6.8, -4.4))]


def look(eye, target, size=(1600, 1000), fov=75, **kw):
    return scene.picture(kw.pop('things', p.things()), p.world(eye)[0], p.world(target)[0], size, fov, **kw)


def at_night(thing):
    other = copy.copy(thing)
    other.parts = [copy.copy(part) for part in thing.parts]
    for part in other.parts:
        if part.night is not None:
            part.day = part.night
    return other


VIEWS = {'street': ((9.5, -19.0, F + 2.2), (3.6, -8.6, F + 1.5), 60),
         'street_close': ((6.8, -11.6, F + 1.6), (2.6, -7.5, F + 1.1), 75),
         'east': ((15.0, -6.0, F + 1.9), (8.0, 1.0, F + 1.1), 75),
         'entry': ((5.6, -7.5, F + 1.7), (2.0, -3.0, F + 0.9), 90),
         'counter': ((4.6, -5.8, F + 1.7), (1.2, -2.6, F + 1.0), 80),
         'west_wall': ((6.5, -4.4, F + 1.6), (0.2, -5.2, F + 1.4), 80),
         'east_wall': ((1.2, -3.2, F + 1.7), (7.6, -5.8, F + 1.0), 80),
         'table': ((3.4, -4.6, F + 1.8), (1.0, -6.3, F + 0.6), 75),
         'front_inside': ((3.6, -4.3, F + 1.8), (4.4, -8.1, F + 0.7), 90),
         'order_board': ((3.6, -5.0, F + 1.7), (6.4, -1.5, F + 1.2), 75),
         'bench': ((4.8, 2.4, F + 1.9), (1.6, 0.2, F + 0.8), 75),
         'from_bench': ((2.3, 1.9, F + 1.65), (2.6, -3.5, F + 0.9), 80),
         'pump': ((3.6, 1.9, F + 1.8), (0.2, 0.2, F + 1.0), 80),
         'pattern': ((4.9, 1.7, F + 2.0), (1.8, 3.6, F + 0.7), 75),
         'north': ((5.6, -0.7, F + 1.7), (3.6, 5.2, F + 1.2), 85),
         'bird': ((5.15, 1.2, F + 1.65), (5.0, 5.2, F + 1.4), 60),
         'workshop_east': ((1.6, 2.0, F + 1.9), (7.6, 1.4, F + 0.9), 90),
         'aging': ((4.6, 1.2, F + 1.8), (7.2, -1.4, F + 1.2), 75)}


def views(names):
    folder = p.save()
    for name, (eye, target, fov) in VIEWS.items():
        if not names or name in names:
            look(eye, target, fov=fov).save(os.path.join(folder, 'view_%s.png' % name))
    look((7.0, -7.6, F + 2.5), (1.8, -0.5, F + 0.4), (1600, 900), 90).save(os.path.join(folder, 'progress.png'))
    for name, y in (('above_shop', -4.8), ('above_work', 1.9)):
        look((3.9, y - 0.01, F + 7.6), (3.9, y, F), (1400, 1100), 62, cut=p.world((0, 0, F + 2.3))[0][2]).save(os.path.join(folder, 'view_%s.png' % name))
    look((3.9, -1.51, F + 13.0), (3.9, -1.5, F), (1200, 1400), 66, cut=p.world((0, 0, F + 1.3))[0][2], collision=True).save(
        os.path.join(folder, 'view_collision.png'))
    dark = [at_night(t) for t in p.things()]
    night = Image.new('RGB', (1600, 500))
    night.paste(look(*VIEWS['street'][:2], (800, 500), 60, things=dark), (0, 0))
    night.paste(look(*VIEWS['entry'][:2], (800, 500), 90, things=dark), (800, 0))
    night.save(os.path.join(folder, 'night.png'))
    look((5.0, -2.01, F + 11.0), (5.0, -2.0, F), (1200, 1400), 75, cut=p.world((0, 0, F + 2.3))[0][2], swings=p).save(
        os.path.join(folder, 'view_swings.png'))


if __name__ == '__main__':
    problems = sets.clashes(p) + p.check(EYES) + h.check()
    print('\n'.join(problems) or 'every check passed')
    if '--noviews' not in sys.argv:
        views([a for a in sys.argv[1:] if not a.startswith('-')])
