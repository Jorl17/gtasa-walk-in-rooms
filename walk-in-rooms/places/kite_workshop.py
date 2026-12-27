"""The workshop of a kite maker, in the lonely grey house on the hill road above Bayside (model conhoos4).

The wooden shed at the side is the porch with the street door. Behind it is one long, high room under a sloping roof, with kites
under the beams: a dragon of twelve discs, two carps, box kites, a stingray and a red kite with a mended tail. In it are the
cutting table, bamboo, silk, reels of string by weight, a paint bench, kites for sale, a corner where people build their first
one, and a window seat with a telescope. Beside that seat hang the letters of people who found her kites far away.

The model stands many times on the map, so this one gets its own number. All five painted windows are real ones now."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import life
import moving
import scene
import sets
from place import Place

p = Place('KiteWorkshop', 'conhoos4', (-1667.1, 2551.1), 100500)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'KiteWorkshop')
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)
UP = np.array((0.0, 0.0, 1.0))
random.seed(7)

# All positions are in the frame of the building, which is not turned. +y is north. The street door is at the south face of the shed.
F = -1.78
WEST, EAST, SOUTH, NORTH = -1.56, 2.94, -5.30, 5.35     # the inner faces of the main room
CEILING = ((WEST, 1.60), (0.60, 1.23), (EAST, 1.04))    # under the roof, which slopes down to the east
PX0, PX1, PY0, PY1, PZ = -4.08, -1.80, -4.22, -1.05, F + 2.55   # the porch in the shed
SILL, HEAD = -0.74, 0.70
# (name, axis through the wall, inner face, pane, outer face, (from, to) along the wall)
WINDOWS = (('south', 1, SOUTH, -5.40, -5.462, (0.92, 2.03)),
           ('north', 1, NORTH, 5.47, 5.562, (-1.12, 0.00)),
           ('west', 0, WEST, -1.67, -1.728, (1.55, 2.65)),
           ('east south', 0, EAST, 3.03, 3.09, (-3.25, -2.14)),
           ('east north', 0, EAST, 3.03, 3.09, (-0.09, 1.02)))
DOORWAY = (-3.35, -2.25)            # from the porch into the room, along y
DOORWAY_TOP = F + 2.15
STREET_DOOR = (-3.51, -2.62)        # along x
DOOR_Y = -4.20


def height(x):
    """The ceiling above this x."""
    return float(np.interp(x, [a for a, _ in CEILING], [b for _, b in CEILING]))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paint(colour, size=(128, 128), grain=8, draw=None, seed=1):
    image = Image.new('RGB', size, colour)
    if draw:
        draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------------------------------------------------------- textures
def boards(colour, line, count, seed, upright=False):
    def draw(d):
        rng = random.Random(seed)
        step = 128 // count
        for i in range(count):
            tone = rng.randint(-9, 9)
            d.rectangle((0, i * step, 127, i * step + step - 1), fill=tuple(c + tone for c in colour))
            d.line((0, i * step, 127, i * step), fill=line, width=2)
            x = rng.randrange(128)
            d.line((x, i * step, x, i * step + step), fill=line, width=1)
    image = paint(colour, grain=4, draw=draw, seed=seed)
    return image.rotate(90) if upright else image


p.texture('kw_wall', boards((226, 220, 204), (192, 184, 166), 8, 3, upright=True), plain=True)
p.texture('kw_floor', boards((168, 128, 86), (108, 78, 50), 8, 4), plain=True)
p.texture('kw_ceil', boards((208, 176, 130), (150, 118, 80), 6, 5), plain=True)
p.texture('kw_wood', boards((132, 94, 60), (92, 64, 40), 4, 6), plain=True)

# one sheet of plain colours: the name -> the middle of its field
COLOURS = {'white': (240, 236, 224), 'cream': (226, 212, 176), 'red': (196, 40, 34), 'orange': (232, 128, 32), 'yellow': (240, 204, 52),
           'green': (62, 138, 72), 'teal': (40, 150, 150), 'blue': (44, 88, 170), 'sky': (130, 182, 222), 'purple': (110, 66, 140),
           'pink': (226, 128, 152), 'black': (34, 32, 34), 'grey': (128, 130, 132), 'steel': (176, 180, 184), 'bamboo': (206, 172, 100),
           'knot': (150, 116, 62), 'string': (232, 228, 212), 'tin': (130, 150, 140), 'glass': (168, 196, 196), 'brown': (110, 72, 44),
           'darkblue': (32, 44, 92), 'leather': (96, 56, 36), 'brass': (190, 152, 76), 'jar': (190, 214, 214), 'cushion': (164, 62, 52),
           'silkred': (208, 58, 62), 'silkblue': (70, 128, 200), 'silkgold': (232, 180, 70), 'silkjade': (84, 168, 130),
           'silkplum': (146, 80, 150), 'paper': (238, 230, 204), 'cork': (172, 128, 80),
           'coat': (46, 62, 116), 'coatdark': (20, 28, 58), 'leatherlight': (136, 86, 54), 'leatherdark': (62, 34, 22)}
NAMES = list(COLOURS)
sheet = Image.new('RGB', (128, 128))
for i, name in enumerate(NAMES):
    sheet.paste(Image.new('RGB', (16, 16), COLOURS[name]), (16 * (i % 8), 16 * (i // 8)))
p.texture('kw_paint', sheet, plain=True)


def colour(name):
    i = NAMES.index(name)
    u, v = (16 * (i % 8) + 8) / 128, (16 * (i // 8) + 8) / 128
    return [(u, v)] * 4


# ---- the cloth and paper of the kites: 16 fields of 128 pixels on one sheet
K = 256


def tile(base, draw, seed):
    return paint(base, (K, K), 5, draw, seed)


def stripes(colours, slant):
    def draw(d):
        for i in range(-12, 24):
            c = colours[i % len(colours)]
            x = i * 32
            d.polygon([(x, 0), (x + 32, 0), (x + 32 - slant, K), (x - slant, K)], fill=c)
    return draw


def scales(edge, light):
    def draw(d):
        for row in range(-1, 12):
            for col_ in range(-1, 9):
                x, y = col_ * 36 + (18 if row % 2 else 0), row * 26
                d.chord((x, y - 18, x + 36, y + 30), 0, 180, outline=edge, width=4)
                d.arc((x + 8, y - 6, x + 28, y + 22), 20, 160, fill=light, width=3)
    return draw


def disc(ring, middle, dot):
    def draw(d):
        d.ellipse((8, 8, K - 8, K - 8), outline=ring, width=22)
        d.ellipse((58, 58, K - 58, K - 58), fill=middle)
        for a in range(0, 360, 45):
            x, y = K / 2 + 88 * math.cos(math.radians(a)), K / 2 + 88 * math.sin(math.radians(a))
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=dot)
    return draw


def dragon_head(d):
    d.ellipse((10, 10, K - 10, K - 10), outline=(232, 180, 40), width=16)
    for x in (80, 176):
        d.ellipse((x - 34, 62, x + 34, 128), fill=(244, 240, 228), outline=(30, 24, 24), width=5)
        d.ellipse((x - 13, 84, x + 13, 112), fill=(20, 18, 18))
    for x, s in ((80, 1), (176, -1)):
        d.line((x - 40 * s, 40, x + 32 * s, 66), fill=(40, 140, 80), width=14)
    d.pieslice((48, 96, K - 48, 230), 10, 170, fill=(236, 196, 40), outline=(40, 24, 20), width=5)
    d.rectangle((80, 172, 176, 188), fill=(244, 240, 228))
    for x in range(80, 177, 24):
        d.line((x, 172, x, 188), fill=(40, 24, 20), width=3)


def red_kite(d):
    d.line((128, 0, 128, K), fill=(120, 20, 18), width=6)
    d.line((0, 96, K, 96), fill=(120, 20, 18), width=6)
    d.rectangle((146, 120, 190, 166), fill=(226, 190, 70))     # the patch
    for x in range(146, 191, 10):
        d.line((x, 114, x + 4, 122), fill=(40, 30, 20), width=2)
        d.line((x, 164, x + 4, 172), fill=(40, 30, 20), width=2)


def rays(a, b):
    def draw(d):
        for i in range(16):
            d.pieslice((-120, -120, K + 120, K + 120), i * 22.5, i * 22.5 + 11.25, fill=a)
        d.ellipse((64, 64, K - 64, K - 64), fill=b, outline=(250, 244, 220), width=10)
        d.ellipse((104, 104, K - 104, K - 104), fill=a)
    return draw


def bands(colours):
    def draw(d):
        h = K / len(colours)
        for i, c in enumerate(colours):
            d.rectangle((0, i * h, K, (i + 1) * h), fill=c)
    return draw


def quarters(a, b):
    def draw(d):
        d.rectangle((0, 0, 127, 127), fill=a)
        d.rectangle((128, 128, K, K), fill=a)
        d.rectangle((128, 0, K, 127), fill=b)
        d.rectangle((0, 128, 127, K), fill=b)
        d.line((128, 0, 128, K), fill=(60, 40, 30), width=6)
        d.line((0, 128, K, 128), fill=(60, 40, 30), width=6)
    return draw


def wing(d):
    d.ellipse((24, 24, 120, 120), fill=(240, 196, 50), outline=(30, 24, 30), width=8)
    d.ellipse((136, 24, 232, 120), fill=(240, 196, 50), outline=(30, 24, 30), width=8)
    d.ellipse((44, 140, 108, 204), fill=(230, 110, 40), outline=(30, 24, 30), width=6)
    d.ellipse((148, 140, 212, 204), fill=(230, 110, 40), outline=(30, 24, 30), width=6)
    d.line((128, 0, 128, K), fill=(30, 24, 30), width=14)


def ray_skin(d):
    rng = random.Random(9)
    for _ in range(90):
        x, y, r = rng.randrange(K), rng.randrange(K), rng.randint(3, 10)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(208, 196, 232))
    d.line((128, 0, 128, K), fill=(60, 30, 80), width=8)


def crayon(seed):
    def draw(d):
        rng = random.Random(seed)
        inks = ((206, 40, 40), (40, 90, 190), (40, 150, 70), (230, 150, 20), (130, 60, 150))
        for _ in range(7):
            x, y, c = rng.randrange(60, 190), rng.randrange(60, 190), rng.choice(inks)
            pts = [(x + rng.randint(-40, 40), y + rng.randint(-40, 40)) for _ in range(6)]
            d.line(pts, fill=c, width=9, joint='curve')
        d.line((128, 0, 128, K), fill=(170, 130, 80), width=5)
        d.line((0, 100, K, 100), fill=(170, 130, 80), width=5)
    return draw


TILES = {
    'red': tile((204, 36, 30), red_kite, 1),
    'carp_red': tile((214, 66, 40), scales((250, 226, 190), (244, 170, 60)), 2),
    'carp_blue': tile((40, 90, 168), scales((214, 232, 244), (90, 170, 210)), 3),
    'disc_a': tile((224, 160, 36), disc((190, 36, 30), (50, 128, 80), (246, 240, 220)), 4),
    'disc_b': tile((52, 140, 96), disc((232, 180, 40), (196, 44, 36), (246, 240, 220)), 5),
    'head': tile((192, 34, 28), dragon_head, 6),
    'rays': tile((244, 232, 200), rays((204, 50, 40), (40, 80, 150)), 7),
    'rainbow': tile((240, 240, 230), bands(((200, 40, 40), (236, 130, 30), (240, 206, 50), (60, 140, 70), (44, 90, 170), (110, 64, 140))), 8),
    'quarters': tile((240, 232, 210), quarters((240, 204, 52), (40, 130, 150)), 9),
    'wing': tile((44, 100, 180), wing, 10),
    'ray': tile((108, 66, 148), ray_skin, 11),
    'box': tile((236, 232, 220), stripes(((214, 60, 40), (240, 236, 224)), 0), 12),
    'sled': tile((40, 150, 150), stripes(((34, 140, 140), (238, 220, 120), (34, 140, 140), (226, 100, 130)), 128), 13),
    'first_a': tile((242, 236, 214), crayon(14), 14),
    'first_b': tile((236, 228, 200), crayon(23), 15),
    'first_c': tile((240, 232, 222), crayon(31), 16),
}
ORDER = list(TILES)
sheet = Image.new('RGB', (1024, 1024))
for i, name in enumerate(ORDER):
    sheet.paste(TILES[name], (K * (i % 4), K * (i // 4)))
p.texture('kw_kites', sheet, plain=True)


def field(name, u, v):
    """A point (0..1, from the top left) of a field of the sheet of kites."""
    i = ORDER.index(name)
    return (i % 4 + 0.02 + 0.96 * u) / 4, (i // 4 + 0.02 + 0.96 * v) / 4


# ---- papers and signs on one sheet of 1024 x 1024
papers = Image.new('RGB', (1024, 1024), (236, 228, 204))
RECT = {}


def write(d, x, y, text, f, ink, most):
    width = d.textlength(text, font=f)
    assert width <= most, 'the text "%s" is wider than its paper' % text
    d.text((x - width / 2, y), text, font=f, fill=ink)


def paper(name, box, base, lines, seed=1, frame=None):
    """lines: (text, size, font, ink). box: (x, y, w, h) on the sheet."""
    x, y, w, h = box
    image = paint(base, (w, h), 5, seed=seed)
    d = ImageDraw.Draw(image)
    total = sum(int(s * 1.35) for _, s, _, _ in lines)
    at = (h - total) / 2
    for text, size, face, ink in lines:
        write(d, w / 2, at, text, font(size, face), ink, w * 0.92)
        at += int(size * 1.35)
    if frame:
        d.rectangle((2, 2, w - 3, h - 3), outline=frame, width=6)
    papers.paste(image, (x, y))
    RECT[name] = [((x + 1) / 1024, (y + 1) / 1024), ((x + w - 1) / 1024, (y + 1) / 1024),
                  ((x + w - 1) / 1024, (y + h - 1) / 1024), ((x + 1) / 1024, (y + h - 1) / 1024)]


INK, BLUE, RED = (46, 36, 30), (30, 48, 120), (160, 34, 30)
paper('sign', (0, 0, 384, 256), (232, 220, 188), (('ODILE', 74, 'georgiab', RED), ('kites made & mended', 30, 'georgiab', INK),
                                                  ('come up, the wind is free', 26, 'georgiai', INK)), 1, (110, 72, 40))
paper('came_back', (384, 0, 256, 128), (238, 232, 208), (('CAME BACK', 40, 'Inkfree', INK), ('I put our address', 22, 'segoepr', BLUE),
                                                         ('inside every spine.', 22, 'segoepr', BLUE)), 2)
paper('first', (640, 0, 384, 128), (244, 224, 120), (('MY FIRST KITE', 38, 'comicbd', BLUE), ('sticks, paper, paste: $3', 28, 'comic', INK)), 3, (60, 90, 160))
paper('forsale', (640, 128, 384, 128), (232, 220, 188), (('KITES FOR SALE', 32, 'georgiab', RED), ('ready to fly', 26, 'georgiai', INK)), 4, (110, 72, 40))
paper('trees', (384, 128, 256, 128), (240, 236, 222), (('TREE RESCUE  $5', 24, 'arialbd', INK), ('POWER LINES: no.', 24, 'arialbd', RED),
                                                       ('CATTLE: ask first.', 24, 'arialbd', INK)), 5, (60, 50, 40))
for i, price in enumerate(('$6', '$12', '$18', '$45')):
    paper('price%d' % i, (i * 96, 256, 96, 64), (244, 236, 208), ((price, 34, 'Inkfree', INK),), 6 + i, (150, 120, 80))
for i, weight in enumerate(('15 LB', '30 LB', '50 LB', '90 LB', '150 LB')):
    paper('lb%d' % i, (384 + i * 128, 256, 128, 64), (238, 232, 214), ((weight, 34, 'arialbd', INK),), 11 + i, (60, 60, 60))

LETTERS = (('Dear kite lady,', 'your green one sat', 'in my fig tree in', 'Las Venturas.', 'The figs are fine.', 'R. Ortega'),
           ('Hello,', 'I found it on the', 'beach at Santa', 'Maria. My boy', 'will not give it', 'back.  J. Bell'),
           ('Madam,', 'it came down in', 'my beans outside', 'Palomino Creek.', 'I dried it on', 'the stove.  Hank'),
           ('To Odile,', 'we pulled it out', 'of the net off', 'Angel Pine. One', 'stick is broken.', 'Crew of the Bess'),
           ('Hi!', 'I am nine. Your', 'kite was in the', 'snow on Mount', 'Chiliad. Can I', 'keep it?  Dee'),
           ('Friend,', 'fifty miles of', 'desert and it', 'still flies. I', 'tried it first.', 'A trucker'))
for i, lines in enumerate(LETTERS):
    paper('letter%d' % i, (i % 4 * 256, 320 + (i // 4) * 224, 256, 224), ((238, 232, 212), (222, 232, 238), (242, 226, 196))[i % 3],
          tuple((t, 24, ('segoepr', 'Inkfree', 'segoesc')[i % 3] if i % 3 != 2 else 'Inkfree', (BLUE, INK, (90, 40, 30), (26, 80, 70))[i % 4]) for t in lines), 30 + i)


def wind_chart():
    image = paint((230, 224, 200), (384, 448), 4, seed=41)
    d = ImageDraw.Draw(image)
    write(d, 192, 8, 'WIND ON OUR HILL', font(30, 'georgiab'), INK, 370)
    rows = (('0-3', 'smoke goes up', 'wait'), ('4-7', 'leaves move', 'silk, light ones'), ('8-12', 'flags lift', 'everything'),
            ('13-18', 'paper blows', 'boxes, dragon'), ('19-24', 'trees sway', 'the red one'), ('25+', 'hats blow off', 'stay in'))
    for i, (speed, sign, kite) in enumerate(rows):
        y = 56 + 62 * i
        d.rectangle((8, y, 375, y + 58), fill=((214, 232, 240), (232, 240, 214), (248, 236, 190))[i // 2], outline=(120, 110, 90), width=2)
        d.text((16, y + 12), speed, font=font(28), fill=RED)
        d.text((122, y + 3), sign, font=font(23, 'arial'), fill=INK)
        d.text((122, y + 29), kite, font=font(23, 'Inkfree'), fill=BLUE)
    write(d, 192, 424, 'miles per hour', font(18, 'ariali'), INK, 370)
    return image


def dial():
    image = paint((150, 112, 72), (256, 256), 6, seed=43)
    d = ImageDraw.Draw(image)
    d.ellipse((12, 12, 244, 244), fill=(236, 232, 218), outline=(150, 118, 60), width=14)
    for i, n in enumerate(range(0, 45, 5)):
        a = math.radians(135 + i * 270 / 8)
        d.line((128 + 82 * math.cos(a), 128 + 82 * math.sin(a), 128 + 100 * math.cos(a), 128 + 100 * math.sin(a)), fill=INK, width=4)
        write(d, 128 + 64 * math.cos(a), 128 + 64 * math.sin(a) - 10, str(n), font(18), INK, 40)
    a = math.radians(135 + 14 / 40 * 270)
    d.line((128, 128, 128 + 90 * math.cos(a), 128 + 90 * math.sin(a)), fill=RED, width=7)
    d.ellipse((114, 114, 142, 142), fill=INK)
    write(d, 128, 180, 'M.P.H.', font(22), INK, 100)
    return image


for name, image, box in (('chart', wind_chart(), (512, 544, 384, 448)), ('dial', dial(), (0, 768, 256, 256))):
    x, y, w, h = box
    papers.paste(image, (x, y))
    RECT[name] = [(x / 1024, y / 1024), ((x + w) / 1024, y / 1024), ((x + w) / 1024, (y + h) / 1024), (x / 1024, (y + h) / 1024)]
p.texture('kw_papers', papers)


# ---------------------------------------------------------------------------------------------------------------- the mesh
class Mesh:
    """Faces with textures, in the frame of the building (or around the origin of a model of its own)."""

    def __init__(self, day=(196, 192, 182), night=(132, 112, 90), shade=True):
        self.day, self.night, self.shade = day, night, shade
        self.v, self.t, self.uv, self.normal, self.dcol, self.ncol, self.mat, self.textures, self.solid, self.boxes = [], [], [], [], [], [], [], [], [], []

    def poly(self, corners, texture, uv, normal, solid=False, light=1.0):
        c, uv, normal = np.asarray(corners, float), np.asarray(uv, float), np.asarray(normal, float)
        normal = normal / (np.linalg.norm(normal) + 1e-9)
        n = sum(np.cross(c[i] - c[0], c[(i + 1) % len(c)] - c[0]) for i in range(1, len(c) - 1))
        if np.dot(n, normal) < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        # faces that look down or away from the windows are a little darker, so that edges can be seen
        k = light * (1.0 if not self.shade else 1.0 - 0.10 * max(0.0, -normal[2]) - 0.07 * abs(normal[1]) + 0.05 * max(0.0, normal[2]))
        for q, t in zip(c, uv):
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.dcol.append([*np.clip(np.multiply(self.day, k), 0, 255), 255])
            self.ncol.append([*np.clip(np.multiply(self.night, k), 0, 255), 255])
        for i in range(1, len(c) - 1):
            self.t.append((base, base + i, base + i + 1))
            self.mat.append(self.textures.index(texture))
        if solid:
            self.solid.append(c)

    def box(self, low, high, texture, solid=False, rate=1.0, faces='xXyYzZ', light=1.0):
        """texture: a name of a texture, or a name of COLOURS."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        for name in faces:
            axis, end = 'xyz'.index(name.lower()), name.isupper()
            a, b = [i for i in range(3) if i != axis]
            corners = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[a], q[b] = (low, high)[i][a], (low, high)[j][b]
                corners.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            if texture in COLOURS:
                self.poly(corners, 'kw_paint', colour(texture), normal, light=light)
            else:
                self.poly(corners, texture, [((q[a] - low[a]) * rate, (high[b] - q[b]) * rate) for q in corners], normal, light=light)
        if solid:
            self.boxes.append((tuple(low), tuple(high)))

    def rod(self, a, b, radius, name, sides=4, caps=False):
        """A thin round or square bar from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, UP if abs(d[2]) < 0.9 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        t = np.cross(d, s)
        ring = [s * math.cos(2 * math.pi * i / sides) * radius + t * math.sin(2 * math.pi * i / sides) * radius for i in range(sides)]
        for i in range(sides):
            r0, r1 = ring[i], ring[(i + 1) % sides]
            self.poly([a + r0, a + r1, b + r1, b + r0], 'kw_paint', colour(name), r0 + r1)
        if caps:
            for end, n in ((a, -d), (b, d)):
                self.poly([end + r for r in ring], 'kw_paint', [colour(name)[0]] * sides, n)

    def tube(self, x, y, z, radius, high, name, sides=8, top=None):
        """An upright pot, reel or roll."""
        self.rod((x, y, z), (x, y, z + high), radius, name, sides)
        self.poly([(x + radius * math.cos(2 * math.pi * i / sides), y + radius * math.sin(2 * math.pi * i / sides), z + high) for i in range(sides)],
                  'kw_paint', [colour(top or name)[0]] * sides, UP)

    def panel(self, centre, normal, width, high, name, tilt=0.0, texture='kw_papers'):
        """One paper of the sheet, upright, turned by `tilt` degrees in its own plane."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        a = math.radians(tilt)
        right, up = along * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - along * math.sin(a)
        c = [np.asarray(centre, float) + right * width / 2 * i + up * high / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.poly(c, texture, RECT[name], n)

    def part(self, name='kite'):
        materials = [dff.material('' if t == 'none' else t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.dcol, np.uint8),
                        np.array(self.ncol, np.uint8), name)

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, i, i + 1) for i in range(1, len(q) - 1)], 0)
        c.boxes = [(*low, *high, 0, 0, 0, 0) for low, high in self.boxes]
        return c


shell, furn, goods, kites = Mesh(), Mesh(), Mesh(), Mesh((222, 218, 208), (160, 136, 108), shade=False)


# ---------------------------------------------------------------------------------------------------------------- the shell
def quad(mesh, corners, texture, rate, normal, solid=True):
    c = np.asarray(corners, float)
    n = np.abs(normal)
    a, b = (1, 2) if n[0] > n[1] and n[0] > n[2] else (0, 2) if n[1] > n[2] else (0, 1)
    mesh.poly(c, texture, [(q[a] * rate, -q[b] * rate) for q in c], normal, solid)


def wall(axis, at, span, facing, holes=(), texture='kw_wall', bottom=F, top=None):
    """A wall across `axis` at `at`, from span[0] to span[1] along the other one. top: its height, or None for the sloping ceiling."""
    along = {span[0], span[1]} | {x for h in holes for x in h[:2] if span[0] < x < span[1]}
    if axis == 1:
        along |= {x for x, _ in CEILING if span[0] < x < span[1]}
    along = sorted(along)
    stops = [along[0]]
    for a, b in zip(along, along[1:]):
        n = max(1, math.ceil((b - a) / 1.2))
        stops += [a + (b - a) * (i + 1) / n for i in range(n)]
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    point = lambda s, z: (at, s, z) if axis == 0 else (s, at, z)
    for a, b in zip(stops, stops[1:]):
        ta, tb = (top, top) if top is not None else (height(at), height(at)) if axis == 0 else (height(a), height(b))
        inside = sorted((h[2], h[3]) for h in holes if h[0] < (a + b) / 2 < h[1])
        low = bottom
        for z0, z1 in inside:
            if z0 > low + 0.002:
                quad(shell, [point(a, low), point(b, low), point(b, z0), point(a, z0)], texture, 0.8, normal)
            low = max(low, z1)
        quad(shell, [point(a, low), point(b, low), point(b, tb), point(a, ta)], texture, 0.8, normal)


def holes_in(axis, at):
    return [(s - 0.012, e + 0.012, SILL - 0.012, HEAD + 0.012) for _, ax, inner, _, _, (s, e) in WINDOWS if ax == axis and inner == at]


wall(0, WEST, (SOUTH, NORTH), 1, holes_in(0, WEST) + [(*DOORWAY, F, DOORWAY_TOP)])
wall(0, EAST, (SOUTH, NORTH), -1, holes_in(0, EAST))
wall(1, SOUTH, (WEST, EAST), 1, holes_in(1, SOUTH))
wall(1, NORTH, (WEST, EAST), -1, holes_in(1, NORTH))

# floor and ceiling
for y0 in np.arange(SOUTH, NORTH - 1e-6, 1.775):
    y1 = min(y0 + 1.775, NORTH)
    for x0, x1 in ((WEST, -0.06), (-0.06, 1.44), (1.44, EAST)):
        quad(shell, [(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], 'kw_floor', 0.6, (0, 0, 1))
    for x0, x1 in ((WEST, -0.48), (-0.48, 0.60), (0.60, 1.77), (1.77, EAST)):
        c = [(x0, y0, height(x0)), (x1, y0, height(x1)), (x1, y1, height(x1)), (x0, y1, height(x0))]
        slope = (height(x1) - height(x0)) / (x1 - x0)
        shell.poly(c, 'kw_ceil', [(q[0] * 0.6, q[1] * 0.6) for q in c], (slope, 0, -1), True)

# the beams across the room
BEAMS = (-3.75, -1.95, -0.15, 1.65, 3.45)
for y in BEAMS:
    for x0, x1 in ((WEST, 0.60), (0.60, EAST)):
        low = [(x0, y - 0.05, height(x0) - 0.09), (x1, y - 0.05, height(x1) - 0.09), (x1, y + 0.05, height(x1) - 0.09), (x0, y + 0.05, height(x0) - 0.09)]
        furn.poly(low, 'kw_wood', [(q[0], q[1]) for q in low], (0, 0, -1))
        for side in (-0.05, 0.05):
            c = [(x0, y + side, height(x0) - 0.09), (x1, y + side, height(x1) - 0.09), (x1, y + side, height(x1)), (x0, y + side, height(x0))]
            furn.poly(c, 'kw_wood', [(q[0], q[2] * 3) for q in c], (0, side, 0))

# the windows: wooden reveals, a white frame with a cross, and clear glass
panes = Mesh((210, 214, 214), (120, 110, 96), shade=False)
GLASS = sets.glass(p)
for _, axis, inner, pane, outer, (s, e) in WINDOWS:
    s, e, z0, z1 = s - 0.012, e + 0.012, SILL - 0.012, HEAD + 0.012
    point = lambda d, a, z, axis=axis: (d, a, z) if axis == 0 else (a, d, z)
    side = lambda v, axis=axis: (0, v, 0) if axis == 0 else (v, 0, 0)
    into = 1 if outer > inner else -1
    for a, f in ((s, 1), (e, -1)):
        quad(shell, [point(inner, a, z0), point(outer, a, z0), point(outer, a, z1), point(inner, a, z1)], 'kw_wood', 1.0, side(f))
    for z, f in ((z0, 1), (z1, -1)):
        quad(shell, [point(inner, s, z), point(outer, s, z), point(outer, e, z), point(inner, e, z)], 'kw_wood', 1.0, (0, 0, f))
    box = lambda d0, d1, a0, a1, b0, b1, name: furn.box(
        np.minimum(point(d0, a0, b0), point(d1, a1, b1)), np.maximum(point(d0, a0, b0), point(d1, a1, b1)), name)
    for a0, a1, b0, b1 in ((s, s + 0.06, z0, z1), (e - 0.06, e, z0, z1), (s, e, z0, z0 + 0.06), (s, e, z1 - 0.06, z1),
                           ((s + e) / 2 - 0.02, (s + e) / 2 + 0.02, z0, z1), (s, e, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02)):
        box(pane - 0.018, pane + 0.018, a0, a1, b0, b1, 'white')
    # a sill board into the room, under the window
    box(inner - 0.06 * into, inner + 0.01 * into, s - 0.04, e + 0.04, z0 - 0.04, z0, 'kw_wood')
    corners = [point(pane, s, z0), point(pane, e, z0), point(pane, e, z1), point(pane, s, z1)]
    for f in (-1, 1):
        n = (f, 0, 0) if axis == 0 else (0, f, 0)
        panes.poly(corners, GLASS, [(0, 1), (1, 1), (1, 0), (0, 0)], n, solid=True)

# the porch in the shed: its boards are the walls of the game, we add the floor, a ceiling, the frames of the doors and solid walls
quad(shell, [(PX0, PY0, F), (PX1, PY0, F), (PX1, PY1, F), (PX0, PY1, F)], 'kw_floor', 0.6, (0, 0, 1))
quad(shell, [(PX1, DOORWAY[0], F), (WEST, DOORWAY[0], F), (WEST, DOORWAY[1], F), (PX1, DOORWAY[1], F)], 'kw_wood', 1.0, (0, 0, 1))
quad(shell, [(PX0, PY0, PZ), (PX1, PY0, PZ), (PX1, PY1, PZ), (PX0, PY1, PZ)], 'kw_ceil', 0.6, (0, 0, -1))
# The black boards of the shed are lined with light ones inside.
wall(0, PX0 + 0.02, (PY0, PY1), 1, top=PZ)
wall(0, PX1 - 0.005, (PY0, PY1), -1, [(*DOORWAY, F, DOORWAY_TOP)], top=PZ)
wall(1, PY0 + 0.02, (PX0, PX1), 1, [(STREET_DOOR[0], STREET_DOOR[1], F, F + 2.07)], top=PZ)
wall(1, PY1 - 0.09, (PX0, PX1), -1, top=PZ)
for y, f in ((DOORWAY[0], 1), (DOORWAY[1], -1)):
    quad(shell, [(PX1, y, F), (WEST, y, F), (WEST, y, DOORWAY_TOP), (PX1, y, DOORWAY_TOP)], 'kw_wood', 1.0, (0, f, 0))
quad(shell, [(PX1, DOORWAY[0], DOORWAY_TOP), (WEST, DOORWAY[0], DOORWAY_TOP), (WEST, DOORWAY[1], DOORWAY_TOP), (PX1, DOORWAY[1], DOORWAY_TOP)],
     'kw_wood', 1.0, (0, 0, -1))
for y0, y1 in ((DOORWAY[0] - 0.07, DOORWAY[0]), (DOORWAY[1], DOORWAY[1] + 0.07)):
    furn.box((PX1 - 0.03, y0, F), (PX1, y1, DOORWAY_TOP + 0.07), 'kw_wood', faces='xyYZ')
furn.box((PX1 - 0.03, DOORWAY[0], DOORWAY_TOP), (PX1, DOORWAY[1], DOORWAY_TOP + 0.07), 'kw_wood', faces='xzZ')
# boards around the street door, in the wide hole of the painted one
for x0, x1, z0, z1 in ((-3.62, STREET_DOOR[0], F, F + 2.11), (STREET_DOOR[1], -2.51, F, F + 2.11), (STREET_DOOR[0], STREET_DOOR[1], F + 2.07, F + 2.11)):
    furn.box((x0, -4.27, z0), (x1, -4.13, z1), 'kw_wood', solid=True, light=0.5)
shell.boxes += [((PX0 - 0.1, PY0 - 0.1, F), (PX0, PY1 + 0.1, PZ)), ((PX0, PY1, F), (PX1, PY1 + 0.1, PZ)),
                ((PX0, PY0 - 0.08, F), (-3.62, PY0, PZ)), ((-2.51, PY0 - 0.08, F), (PX1, PY0, PZ))]


# ---------------------------------------------------------------------------------------------------------------- the kites
def plane(centre, facing, roll=0.0):
    """(centre, right, up, normal) of a kite that looks to `facing`."""
    n = np.asarray(facing, float)
    n = n / np.linalg.norm(n)
    right = np.cross(UP, n)
    if np.linalg.norm(right) < 1e-3:
        right = np.array((1.0, 0, 0))
    right /= np.linalg.norm(right)
    up = np.cross(n, right)
    a = math.radians(roll)
    return np.asarray(centre, float), right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a), n


def at(pl, u, v, out=0.0):
    c, right, up, n = pl
    return c + right * u + up * v + n * out


def sail(pl, shapes, name, wide, tall, frame=True, out=0.0):
    """shapes: convex outlines in units of half the width and half the height."""
    for shape in shapes:
        kites.poly([at(pl, u * wide / 2, v * tall / 2, out) for u, v in shape], 'kw_kites',
                   [field(name, 0.5 + u / 2, 0.5 - v / 2) for u, v in shape], pl[3])
    if frame:
        for sign in (-0.006, 0.006):
            kites.rod(at(pl, 0, -tall * 0.49, sign), at(pl, 0, tall * 0.49, sign), 0.004, 'knot', 3)


def thread(a, b, name='string', r=0.0028):
    kites.rod(a, b, r, name, 3)


def hang(point, spread=0.0, side=(1, 0, 0)):
    """The line from a kite up to the roof."""
    point = np.asarray(point, float)
    thread(point, (point[0], point[1], height(point[0]) - 0.005))


def tail(start, points, name='string', bows=(), wide=0.09):
    """A line through `points` with bows of paper on it."""
    line = [np.asarray(start, float)] + [np.asarray(q, float) for q in points]
    for a, b in zip(line, line[1:]):
        thread(a, b, name)
    for i, c in enumerate(bows):
        q = line[1 + i % (len(line) - 1)]
        d = line[1 + i % (len(line) - 1)] - line[i % (len(line) - 1)]
        side = np.cross(d, (0, 1, 0.3))
        side = side / (np.linalg.norm(side) + 1e-9) * wide / 2
        lift = np.array((0, 0, wide * 0.3))
        for s in (1, -1):
            kites.poly([q, q + s * side + lift, q + s * side - lift], 'kw_paint', [colour(c)[0]] * 3, (0, -1, 0.2))


DIAMOND = ([(0, 1), (1, 0.28), (0, -1), (-1, 0.28)],)
HEX = ([(-0.62, 1), (0.62, 1), (1, 0.45), (0.8, -1), (-0.8, -1), (-1, 0.45)],)
DELTA = ([(0, 1), (-1, -0.55), (0, -0.3)], [(0, 1), (0, -0.3), (1, -0.55)], [(0, -0.3), (-0.18, -1), (0.18, -1)])
SLED = ([(-0.55, 1), (0.55, 1), (1, -0.2), (0.45, -1), (-0.45, -1), (-1, -0.2)],)
BUTTERFLY = ([(0, 0.35), (0.5, 1), (1, 0.8), (0.85, 0.1), (0, -0.05)], [(0, 0.35), (0, -0.05), (-0.85, 0.1), (-1, 0.8), (-0.5, 1)],
             [(0, -0.05), (0.72, -0.2), (0.55, -0.95), (0.1, -0.7)], [(0, -0.05), (-0.1, -0.7), (-0.55, -0.95), (-0.72, -0.2)])
RAY = ([(0, 1), (0.3, 0.45), (0, -0.6), (-0.3, 0.45)], [(0.3, 0.45), (1, -0.05), (0.55, -0.25), (0, -0.6)],
       [(-0.3, 0.45), (0, -0.6), (-0.55, -0.25), (-1, -0.05)])

# the dragon: a head and twelve discs from the south end to the north, on one line that swings from side to side
DRAGON = [(0.55 + 0.62 * math.sin(i * 0.62), -3.45 + i * 0.52, F + 2.56 + 0.10 * math.sin(i * 0.9 + 1)) for i in range(13)]
for i, c in enumerate(DRAGON):
    c = np.array(c)
    c[2] = min(c[2], height(c[0]) - 0.27)
    DRAGON[i] = tuple(c)
for i, c in enumerate(DRAGON):
    c = np.asarray(c)
    radius = 0.29 if i == 0 else 0.19 - 0.006 * i
    pl = plane(c, (0.12 * math.sin(i), -1, -0.18))
    ring = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12)) for k in range(12)]
    sail(pl, (ring,), 'head' if i == 0 else ('disc_a', 'disc_b')[i % 2], radius * 2, radius * 2, frame=False)
    if i == 0:
        for s in (-1, 1):   # horns and long whiskers
            kites.poly([at(pl, s * 0.10, 0.25), at(pl, s * 0.25, 0.40), at(pl, s * 0.21, 0.19)], 'kw_paint', [colour('yellow')[0]] * 3, pl[3])
            thread(at(pl, s * 0.16, -0.12), at(pl, s * 0.52, -0.20, 0.05), 'red', 0.006)
    else:
        spar = (at(pl, -radius - 0.13, 0), at(pl, radius + 0.13, 0))
        thread(spar[0], spar[1], 'knot', 0.007)
        for s, q in zip((-1, 1), spar):     # a feather at each end of the stick
            kites.poly([q, q + pl[1] * s * 0.07 + UP * 0.03, q + pl[1] * s * 0.05 - UP * 0.08], 'kw_paint',
                       [colour(('red', 'green', 'orange')[i % 3])[0]] * 3, pl[3])
    if i in (0, 3, 6, 9, 12):
        hang(at(pl, 0, radius - 0.02))
    if i:
        thread(DRAGON[i - 1], DRAGON[i])
tail(DRAGON[-1], [(DRAGON[-1][0] - 0.25, DRAGON[-1][1] + 0.3, DRAGON[-1][2] - 0.08), (DRAGON[-1][0] - 0.1, DRAGON[-1][1] + 0.6, DRAGON[-1][2] + 0.02)],
     'red', ('red', 'yellow'), 0.12)


def carp(mouth, to, name, big=1.0, fin='red'):
    """A windsock in the form of a carp, from the ring at its mouth to its two tail fins."""
    mouth, to = np.asarray(mouth, float), np.asarray(to, float)
    d = (to - mouth) / np.linalg.norm(to - mouth)
    s = np.cross(d, UP)
    s /= np.linalg.norm(s)
    t = np.cross(s, d)
    length = np.linalg.norm(to - mouth)
    rings = ((0.0, 0.13), (0.18, 0.18), (0.55, 0.14), (0.85, 0.07), (1.0, 0.06))
    point = lambda f, r, k: mouth + d * f * length + (s * math.cos(k * math.pi / 4) * 0.75 + t * math.sin(k * math.pi / 4)) * r * big
    for (f0, r0), (f1, r1) in zip(rings, rings[1:]):
        for k in range(8):
            c = [point(f0, r0, k), point(f0, r0, k + 1), point(f1, r1, k + 1), point(f1, r1, k)]
            u0, u1 = abs(k - 4) / 4, abs(k + 1 - 4) / 4
            kites.poly(c, 'kw_kites', [field(name, u0, f0), field(name, u1, f0), field(name, u1, f1), field(name, u0, f1)],
                       (s * math.cos((k + .5) * math.pi / 4) + t * math.sin((k + .5) * math.pi / 4)))
    for k in range(8):   # the white ring of the mouth
        thread(point(0, 0.13, k), point(0, 0.13, k + 1), 'white', 0.012)
    for side in (1, -1):
        eye = point(0.13, 0.172, 0 if side > 0 else 4) + s * side * 0.006
        for r, c, o in ((0.05, 'white', 0.0), (0.024, 'black', 0.004)):
            kites.poly([eye + s * side * o + (d * math.cos(a) + t * math.sin(a)) * r * big for a in np.arange(8) * math.pi / 4],
                       'kw_paint', [colour(c)[0]] * 8, s * side)
    end = mouth + d * length
    for up in (1, -1):
        kites.poly([end - d * 0.04, end + d * 0.26 * big + t * up * 0.18 * big, end + d * 0.12 * big + t * up * 0.02],
                   'kw_paint', [colour(fin)[0]] * 3, s)
    for f in (0.12, 0.8):
        q = mouth + d * f * length + t * 0.1 * big
        hang(q)


carp((-0.95, 2.05, F + 2.50), (-0.75, 3.55, F + 2.44), 'carp_red', 1.0, 'orange')
carp((2.20, 3.00, F + 2.44), (1.95, 1.55, F + 2.40), 'carp_blue', 0.9, 'sky')


def box_kite(c, size, long, name, lean=0.3, turn=0.6):
    """Two bands of cloth around four sticks."""
    c = np.asarray(c, float)
    d = np.array((math.sin(turn) * math.cos(lean), math.cos(turn) * math.cos(lean), math.sin(lean)))
    s = np.cross(d, UP)
    s /= np.linalg.norm(s)
    t = np.cross(s, d)
    corner = [(s * a + t * b) * size / 2 for a, b in ((1, 0.0), (0.0, 1), (-1, 0.0), (0.0, -1))]
    for k in range(4):
        thread(c + corner[k] - d * long / 2, c + corner[k] + d * long / 2, 'knot', 0.006)
    for f0, f1 in ((-0.5, -0.22), (0.22, 0.5)):
        for k in range(4):
            a, b = corner[k], corner[(k + 1) % 4]
            q = [c + a + d * long * f0, c + b + d * long * f0, c + b + d * long * f1, c + a + d * long * f1]
            kites.poly(q, 'kw_kites', [field(name, 0, 0), field(name, 1, 0), field(name, 1, 0.5), field(name, 0, 0.5)], a + b)
    hang(c + corner[1] - d * long * 0.3)
    hang(c + corner[1] + d * long * 0.3)


box_kite((-0.85, -0.75, F + 2.66), 0.42, 0.75, 'box', 0.25, 0.5)
box_kite((2.20, -0.95, F + 2.40), 0.34, 0.60, 'quarters', -0.15, -0.7)


def kite(c, shape, name, wide, tall, facing=(0, -1, -0.45), roll=0.0, lines=True):
    pl = plane(c, facing, roll)
    sail(pl, shape, name, wide, tall, frame=shape not in (BUTTERFLY, RAY))
    if lines:
        hang(at(pl, 0, tall * 0.42))
    return pl


# the stingray over the south end, and its long tail
pl = kite((-0.35, -3.05, F + 2.66), RAY, 'ray', 1.25, 0.75, (0.1, -0.45, -1))
hang(at(pl, -0.5, 0.0))
hang(at(pl, 0.5, 0.0))
tail(at(pl, 0, -0.22), [at(pl, 0.05, -0.55, 0.05) + (0, 0, -0.08), at(pl, -0.1, -0.85) + (0, 0, -0.12), at(pl, 0.12, -1.1) + (0, 0, -0.05)], 'purple')

# the red one with the mended tail, low at the window
# Its tail lies sideways on two more lines, because people walk below it.
RED = kite((-1.05, 0.85, F + 2.56), DIAMOND, 'red', 0.62, 0.78, (0.55, -0.8, -0.2), 8)
RED_TAIL = [at(RED, 0.18, -0.37), at(RED, 0.36, -0.28), at(RED, 0.54, -0.36), at(RED, 0.72, -0.27)]
tail(at(RED, 0, -0.39), RED_TAIL, 'string', ('white', 'white', 'sky', 'white'), 0.11)
hang(RED_TAIL[-1])

kite((2.15, -3.35, F + 2.50), HEX, 'rays', 0.72, 0.78, (-0.35, -1, -0.35), -7)
kite((-0.95, -4.55, F + 2.55), DELTA, 'rainbow', 1.05, 0.68, (0.3, -0.5, -1), 10)
kite((1.45, -4.45, F + 2.45), SLED, 'sled', 0.55, 0.62, (0, -1, -0.5), -12)
kite((2.30, 0.55, F + 2.45), BUTTERFLY, 'wing', 0.80, 0.66, (-0.8, -0.6, -0.5))
kite((-0.90, 4.45, F + 2.62), BUTTERFLY, 'quarters', 0.72, 0.58, (0.2, -1, -0.6), 9)
pl = kite((0.45, 4.10, F + 2.50), HEX, 'quarters', 0.6, 0.66, (0, -1, -0.4), 5)
pl = kite((1.85, 4.55, F + 2.48), DIAMOND, 'wing', 0.55, 0.66, (-0.3, -1, -0.3), -15)
tail(at(pl, 0, -0.33), [at(pl, -0.16, -0.30), at(pl, -0.32, -0.34)], 'string', ('yellow', 'red'), 0.1)
kite((1.95, -2.35, F + 2.52), DELTA, 'rays', 0.75, 0.52, (-0.2, -0.6, -1), -20)
kite((-1.05, -1.55, F + 2.45), SLED, 'carp_blue', 0.46, 0.55, (0.7, -0.75, -0.3), 14)


# ---------------------------------------------------------------------------------------------------------------- kites on walls
def on_wall(c, facing, shape, name, wide, tall, roll=0.0):
    pl = plane(c, facing, roll)
    sail(pl, shape, name, wide, tall, frame=False)
    for sign in (0.004,):
        kites.rod(at(pl, 0, -tall * 0.45, sign), at(pl, 0, tall * 0.45, sign), 0.004, 'knot', 3)
    return pl


# for sale, on the west wall, each with its price
x = WEST + 0.02
on_wall((x, -1.45, F + 1.78), (1, 0, 0), DIAMOND, 'disc_b', 0.55, 0.68, 4)
on_wall((x, -0.75, F + 1.72), (1, 0, 0), HEX, 'rainbow', 0.55, 0.62, -5)
on_wall((x + 0.012, -0.03, F + 1.74), (1, 0, 0), BUTTERFLY, 'carp_red', 0.70, 0.56)
on_wall((x, 0.85, F + 1.62), (1, 0, 0), SLED, 'rays', 0.62, 0.66, 6)
for i, y in enumerate((-1.45, -0.75, -0.03, 0.85)):
    furn.panel((WEST + 0.012, y + 0.12, F + 1.20), (1, 0, 0), 0.25, 0.165, 'price%d' % i, (-4, 3, -2, 5)[i])
furn.panel((WEST + 0.012, -0.35, F + 2.36), (1, 0, 0), 0.90, 0.30, 'forsale')

# first kites that people built here, on the north wall
for i, (cx, cz, name, roll) in enumerate(((0.55, F + 1.80, 'first_a', 8), (1.10, F + 1.88, 'first_b', -11), (1.65, F + 1.74, 'first_c', 5),
                                          (2.20, F + 1.86, 'first_a', -6), (2.60, F + 1.62, 'first_b', 13))):
    pl = on_wall((cx, NORTH - 0.02, cz), (0, -1, 0), DIAMOND, name, 0.40, 0.48, roll)
    thread(at(pl, 0, -0.24), at(pl, 0.06, -0.40), 'red', 0.004)
furn.panel((1.55, NORTH - 0.012, F + 1.23), (0, -1, 0), 0.96, 0.32, 'first')


# ---------------------------------------------------------------------------------------------------------------- the workshop
def legs(x0, y0, x1, y1, top, thick=0.07, mesh=furn, name='kw_wood'):
    for x in (x0 + 0.03, x1 - 0.03 - thick):
        for y in (y0 + 0.03, y1 - 0.03 - thick):
            mesh.box((x, y, F), (x + thick, y + thick, top), name, faces='xXyY')


def flat(x0, y0, x1, y1, z, name, turn=0.0):
    """A sheet that lies on a table."""
    c, a = np.array(((x0 + x1) / 2, (y0 + y1) / 2, z)), math.radians(turn)
    w, h = (x1 - x0) / 2, (y1 - y0) / 2
    q = [c + (i * w * math.cos(a) - j * h * math.sin(a), i * w * math.sin(a) + j * h * math.cos(a), 0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    goods.poly(q, 'kw_paint', colour(name), UP)


# the long cutting table, with silk, paper, a half-built kite and the tools
T = F + 0.90
TABLE = (0.38, -0.55, 1.38, 2.05)
furn.box((TABLE[0], TABLE[1], T - 0.05), (TABLE[2], TABLE[3], T), 'kw_wood', rate=0.7)
furn.boxes.append(((TABLE[0], TABLE[1], F), (TABLE[2], TABLE[3], T)))
legs(*TABLE, T - 0.05)
furn.box((TABLE[0] + 0.08, TABLE[1] + 0.08, F + 0.22), (TABLE[2] - 0.08, TABLE[3] - 0.08, F + 0.26), 'kw_wood')
for k, name in enumerate(('silkred', 'silkgold', 'silkblue', 'silkjade', 'silkplum')):   # rolls on the lower shelf
    goods.rod((TABLE[0] + 0.14, -0.35 + k * 0.47, F + 0.34), (TABLE[2] - 0.14, -0.30 + k * 0.47, F + 0.34), 0.075, name, 7, caps=True)
flat(0.46, -0.42, 1.10, 0.42, T + 0.003, 'silkred', 6)
goods.poly([(1.10, -0.40, T + 0.002), (1.385, -0.36, T + 0.002), (1.385, 0.38, T + 0.002), (1.02, 0.42, T + 0.002)], 'kw_paint', colour('silkred'), UP)
goods.poly([(1.386, -0.36, T), (1.40, -0.30, T - 0.34), (1.40, 0.28, T - 0.28), (1.386, 0.38, T)], 'kw_paint', colour('silkred'), (1, 0, 0))
flat(0.55, 0.30, 1.05, 0.95, T + 0.006, 'paper', -9)
half = [np.array((0.90, 0.95, T + 0.02)), np.array((0.90, 1.72, T + 0.02)), np.array((0.57, 1.20, T + 0.02)), np.array((1.23, 1.20, T + 0.02))]
goods.poly([half[0], half[3], half[1]], 'kw_paint', [colour('silkgold')[0]] * 3, UP)
goods.rod(half[0], half[1], 0.008, 'bamboo')
goods.rod(half[2], half[3], 0.008, 'bamboo')
for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
    goods.rod(half[a], half[b], 0.003, 'string', 3)
goods.rod((1.15, 0.55, T + 0.012), (1.32, 0.78, T + 0.012), 0.006, 'steel')     # scissors
goods.rod((1.15, 0.73, T + 0.012), (1.31, 0.57, T + 0.012), 0.006, 'steel')
for cx, cy in ((1.13, 0.53), (1.13, 0.75)):
    for k in range(6):
        a, b = k * math.pi / 3, (k + 1) * math.pi / 3
        goods.rod((cx + 0.035 * math.cos(a), cy + 0.035 * math.sin(a), T + 0.012), (cx + 0.035 * math.cos(b), cy + 0.035 * math.sin(b), T + 0.012), 0.006, 'black', 3)
goods.box((0.45, 0.20, T), (0.49, 0.90, T + 0.008), 'brass')            # the long ruler
goods.tube(1.20, 1.85, T, 0.05, 0.11, 'jar', top='cream')               # the paste
goods.rod((1.20, 1.85, T + 0.08), (1.27, 1.80, T + 0.24), 0.007, 'knot')
goods.tube(0.55, 1.88, T, 0.075, 0.09, 'bamboo', top='string')          # a reel
goods.tube(1.22, -0.45, T, 0.04, 0.095, 'blue', top='brown')            # her mug
for i in range(6):                                                      # spare sticks
    goods.rod((0.50 + i * 0.028, 1.05, T + 0.008), (0.52 + i * 0.028, 1.80, T + 0.008), 0.006, 'bamboo', 3)


def shelf_unit(x0, y0, x1, y1, levels, top, back):
    """An open shelf along a wall. back: 'x' for one that stands on the east or west wall."""
    for y in (y0, y1 - 0.03):
        furn.box((x0, y, F), (x1, y + 0.03, top), 'kw_wood')
    for z in levels:
        furn.box((x0, y0 + 0.03, z - 0.025), (x1, y1 - 0.03, z), 'kw_wood', faces='xXzZ')
    furn.boxes.append(((x0, y0, F), (x1, y1, top)))


# silk and paper in rolls, at the south end of the east wall
ROLLS = ('silkred', 'silkgold', 'silkblue', 'paper', 'silkjade', 'silkplum', 'white', 'orange', 'sky', 'pink', 'yellow', 'teal')
shelf_unit(2.50, -5.00, 2.93, -3.55, (F + 0.12, F + 0.62, F + 1.12, F + 1.62), F + 1.66, 'x')
k = 0
for z in (F + 0.12, F + 0.62, F + 1.12, F + 1.62):
    for y in np.arange(-4.88, -3.65, 0.19):
        r = 0.065 + 0.02 * random.random()
        goods.rod((2.54 + 0.05 * random.random(), y, z + r), (2.91, y, z + r), r, ROLLS[k % len(ROLLS)], 7, caps=True)
        k += 1

# reels of string by weight, under the south window of the east wall
shelf_unit(2.56, -3.28, 2.93, -2.08, (F + 0.20, F + 0.60), F + 0.62, 'x')
for i in range(5):
    y = -3.14 + i * 0.23
    r = 0.055 + 0.008 * i
    goods.tube(2.72, y, F + 0.60, r, 0.03, 'bamboo')
    goods.tube(2.72, y, F + 0.63, r * 0.72, 0.09, ('string', 'cream', 'string', 'yellow', 'white')[i])
    goods.tube(2.72, y, F + 0.72, r, 0.03, 'bamboo')
    furn.panel((2.555, y, F + 0.545), (-1, 0, 0), 0.17, 0.085, 'lb%d' % i)
    goods.tube(2.76, y, F + 0.20, 0.08, 0.20, ('string', 'cream', 'string', 'string', 'yellow')[i], top='bamboo')

# bamboo upright in its racks between the two windows of the east wall
for i in range(34):
    y = -1.86 + 1.44 * (i % 17) / 16 + random.uniform(-0.02, 0.02)
    x = 2.86 - 0.10 * (i // 17) + random.uniform(-0.015, 0.015)
    top = F + 2.0 + 0.55 * random.random()
    lean = random.uniform(-0.04, 0.04)
    goods.rod((x, y, F), (x + 0.02, y + lean, top), random.uniform(0.011, 0.019), 'bamboo' if i % 5 else 'knot', 5, caps=True)
for z in (F + 0.55, F + 1.65):
    furn.box((2.68, -1.95, z), (2.72, -0.30, z + 0.05), 'kw_wood')
    for y in (-1.97, -0.30):
        furn.box((2.68, y, z - 0.02), (2.93, y + 0.03, z + 0.07), 'kw_wood')
furn.boxes.append(((2.68, -1.97, F), (2.93, -0.27, F + 1.9)))

# low drawers under the other window, with her thermos and a tin of pins on top
furn.box((2.50, -0.12, F), (2.93, 1.05, F + 0.82), 'kw_wood', solid=True)
for j in range(3):
    for i in range(2):
        y = -0.08 + i * 0.57
        furn.box((2.485, y, F + 0.08 + j * 0.25), (2.50, y + 0.52, F + 0.30 + j * 0.25), 'kw_wood', light=1.18, faces='xyYzZ')
        furn.box((2.465, y + 0.22, F + 0.19 + j * 0.25), (2.485, y + 0.30, F + 0.215 + j * 0.25), 'brass', faces='xyYzZ')
goods.tube(2.72, 0.12, F + 0.82, 0.06, 0.27, 'red', top='steel')
goods.tube(2.70, 0.45, F + 0.82, 0.07, 0.08, 'tin', top='steel')
goods.tube(2.68, 0.80, F + 0.82, 0.09, 0.10, 'bamboo', top='string')

# tools on the east wall, and two frames that wait for their paper
furn.box((2.90, 1.35, F + 1.00), (2.935, 2.75, F + 1.90), 'kw_wood', light=1.12, faces='xyYzZ')
for i, y in enumerate((1.55, 1.75, 1.95)):      # knives
    goods.rod((2.885, y, F + 1.45), (2.885, y, F + 1.62), 0.008, 'steel')
    goods.rod((2.885, y, F + 1.30), (2.885, y, F + 1.45), 0.016, ('red', 'black', 'brown')[i], 6, caps=True)
goods.rod((2.885, 2.20, F + 1.30), (2.885, 2.35, F + 1.70), 0.008, 'steel')
goods.rod((2.885, 2.35, F + 1.30), (2.885, 2.20, F + 1.70), 0.008, 'steel')
for k in range(12):
    a, b = k * math.pi / 6, (k + 1) * math.pi / 6
    goods.rod((2.885, 2.55 + 0.11 * math.cos(a), F + 1.55 + 0.11 * math.sin(a)), (2.885, 2.55 + 0.11 * math.cos(b), F + 1.55 + 0.11 * math.sin(b)), 0.022, 'string', 4)
for y, z, s in ((1.75, F + 2.28, 1.0), (2.65, F + 2.20, 0.8)):
    q = [(2.91, y, z + 0.34 * s), (2.91, y + 0.30 * s, z + 0.08 * s), (2.91, y, z - 0.38 * s), (2.91, y - 0.30 * s, z + 0.08 * s)]
    goods.rod(q[0], q[2], 0.008, 'bamboo')
    goods.rod(q[1], q[3], 0.008, 'bamboo')
    for i in range(4):
        goods.rod(q[i], q[(i + 1) % 4], 0.003, 'string', 3)

# the paint bench in the north-west corner
B = F + 0.86
furn.box((WEST, 3.65, B - 0.05), (-0.98, 5.30, B), 'kw_wood')
furn.boxes.append(((WEST, 3.65, F), (-0.98, 5.30, B)))
legs(WEST, 3.65, -0.98, 5.30, B - 0.05)
furn.box((WEST, 3.70, F + 0.30), (-1.04, 5.25, F + 0.33), 'kw_wood')
for z in (F + 1.30, F + 1.68):
    furn.box((WEST, 3.70, z - 0.025), (WEST + 0.17, 5.20, z), 'kw_wood', faces='XyYzZ')
POTS = ('red', 'orange', 'yellow', 'green', 'teal', 'blue', 'purple', 'pink', 'white', 'black', 'brown', 'sky')
for j, z in enumerate((F + 1.30, F + 1.68)):
    for i in range(8):
        y = 3.82 + i * 0.18
        goods.tube(WEST + 0.09, y, z, 0.055, 0.13, 'tin' if j else 'jar', top=POTS[(i + j * 5) % 12])
        goods.box((WEST + 0.145, y - 0.022, z + 0.045), (WEST + 0.147, y + 0.022, z + 0.08), POTS[(i + j * 5) % 12], faces='X')
for i in range(5):                                      # open pots on the bench
    x, y = -1.17 - 0.12 * (i % 2), 4.05 + i * 0.22
    goods.tube(x, y, B, 0.06, 0.085, 'tin', top=POTS[(i * 3) % 12])
goods.tube(-1.38, 5.14, B, 0.06, 0.15, 'jar', top='sky')
for i in range(5):
    goods.rod((-1.38 + (i - 2) * 0.012, 5.14, B + 0.08), (-1.38 + (i - 2) * 0.045, 5.14 + (i % 2) * 0.05 - 0.02, B + 0.34), 0.006, 'knot', 3)
    goods.rod((-1.38 + (i - 2) * 0.045, 5.14 + (i % 2) * 0.05 - 0.02, B + 0.34), (-1.38 + (i - 2) * 0.052, 5.14 + (i % 2) * 0.05 - 0.02, B + 0.39), 0.011, POTS[i * 2], 4)
flat(-1.30, 3.75, -1.02, 4.00, B + 0.003, 'paper', 8)
for x, y, c in ((-1.20, 3.83, 'red'), (-1.10, 3.93, 'blue'), (-1.17, 3.95, 'yellow')):
    flat(x - 0.035, y - 0.028, x + 0.035, y + 0.028, B + 0.005, c, 20)
for i in range(3):
    goods.tube(-1.30, 3.95 + i * 0.45, F + 0.33, 0.14, 0.24, ('cream', 'steel', 'tin')[i], 9, top=('cream', 'white', 'grey')[i])

# the wind chart and the dial of the anemometer, on the west wall between the window and the bench
furn.panel((WEST + 0.015, 3.16, F + 1.80), (1, 0, 0), 0.72, 0.84, 'chart')
furn.panel((WEST + 0.035, 3.16, F + 1.08), (1, 0, 0), 0.34, 0.34, 'dial')
furn.box((WEST, 2.98, F + 0.90), (WEST + 0.03, 3.34, F + 1.26), 'kw_wood', faces='yYzZ')
goods.rod((WEST + 0.012, 3.16, F + 1.26), (WEST + 0.012, 3.16, F + 1.36), 0.006, 'black')

# the corner where people build their first kite: a low table, two small stools and the things on it
CT = F + 0.55
TX, TY = 1.95, 4.35
furn.box((TX - 0.45, TY - 0.42, CT - 0.04), (TX + 0.45, TY + 0.42, CT), 'kw_wood', light=1.15)
furn.boxes.append(((TX - 0.45, TY - 0.42, F), (TX + 0.45, TY + 0.42, CT)))
legs(TX - 0.45, TY - 0.42, TX + 0.45, TY + 0.42, CT - 0.04, 0.06)
STOOLS = ((1.22, 4.35, 'red'), (2.02, 3.62, 'blue'))
for sx, sy, c in STOOLS:
    furn.box((sx - 0.16, sy - 0.16, F + 0.33), (sx + 0.16, sy + 0.16, F + 0.37), c)
    for dx in (-0.14, 0.11):
        for dy in (-0.14, 0.11):
            furn.box((sx + dx, sy + dy, F), (sx + dx + 0.035, sy + dy + 0.035, F + 0.33), 'kw_wood', faces='xXyY')
    furn.boxes.append(((sx - 0.16, sy - 0.16, F), (sx + 0.16, sy + 0.16, F + 0.37)))
flat(1.55, 4.15, 2.00, 4.55, CT + 0.003, 'white', 12)
goods.rod((1.60, 4.35, CT + 0.012), (2.00, 4.40, CT + 0.012), 0.006, 'bamboo')
goods.rod((1.80, 4.20, CT + 0.012), (1.77, 4.52, CT + 0.012), 0.006, 'bamboo')
for i, c in enumerate(('red', 'blue', 'green', 'orange', 'purple', 'black')):
    goods.rod((2.08 + i * 0.035, 4.06, CT + 0.009), (2.10 + i * 0.045, 4.22, CT + 0.009), 0.008, c, 4, caps=True)
goods.tube(2.25, 4.55, CT, 0.045, 0.09, 'white', top='cream')
flat(2.00, 4.45, 2.22, 4.70, CT + 0.004, 'yellow', -25)
goods.tube(1.60, 4.65, CT, 0.055, 0.05, 'bamboo', top='string')


def rug(x0, y0, x1, y1, outer, inner):
    for d, c, z in ((0.0, outer, 0.006), (0.12, 'cream', 0.008), (0.17, inner, 0.010)):
        furn.poly([(x0 + d, y0 + d, F + z), (x1 - d, y0 + d, F + z), (x1 - d, y1 - d, F + z), (x0 + d, y1 - d, F + z)], 'kw_paint', colour(c), UP)


rug(0.85, 3.25, 2.85, 5.20, 'green', 'sky')
rug(-0.60, -3.55, 1.30, -1.55, 'darkblue', 'cushion')
# the big six-sided one for the summer, half done, on two trestles
for y in (-3.02, -2.05):
    furn.box((-0.10, y - 0.04, F + 0.68), (0.80, y + 0.04, F + 0.74), 'kw_wood')
    for x in (-0.06, 0.72):
        for s in (-1, 1):
            goods.rod((x, y + s * 0.20, F + 0.01), (x + 0.02, y, F + 0.68), 0.022, 'knot', 4)
furn.boxes.append(((-0.22, -3.35, F), (0.92, -1.72, F + 0.78)))
BIG = [(0.35 + u * 0.57, -2.535 + v * 0.82, F + 0.752) for u, v in HEX[0]]
goods.poly(BIG, 'kw_paint', [colour('paper')[0]] * 6, UP)
goods.poly(BIG, 'kw_paint', [colour('cream')[0]] * 6, (0, 0, -1))
painted = [(0.35 + u * 0.57, -2.535 + v * 0.82, F + 0.755) for u, v in ((-0.62, 1), (0.62, 1), (1, 0.45), (0.93, -0.05), (-0.95, -0.05), (-1, 0.45))]
goods.poly(painted, 'kw_kites', [field('rays', 0.5 + (q[0] - 0.35) / 1.14, 0.62 - (q[1] + 2.535) / 1.4) for q in painted], UP)
for a, b in zip(BIG, BIG[1:] + BIG[:1]):
    goods.rod(a, b, 0.006, 'bamboo', 3)
for a, b in (((0.35, -3.36, 0), (0.35, -1.71, 0)), ((-0.20, -2.17, 0), (0.90, -2.17, 0)), ((-0.14, -2.95, 0), (0.84, -2.95, 0))):
    goods.rod((a[0], a[1], F + 0.766), (b[0], b[1], F + 0.766), 0.009, 'bamboo', 4)
goods.tube(0.05, -2.90, F + 0.77, 0.045, 0.08, 'jar', top='blue')
goods.rod((0.14, -2.86, F + 0.775), (0.33, -2.78, F + 0.775), 0.007, 'knot')

# the window seat under the south window, with cushions, and the telescope beside it
furn.box((0.35, SOUTH, F), (2.02, -4.80, F + 0.40), 'kw_wood', solid=True)
furn.box((0.38, SOUTH + 0.02, F + 0.40), (1.99, -4.82, F + 0.45), 'cushion')
goods.rod((0.52, SOUTH + 0.06, F + 0.55), (0.52, -4.86, F + 0.55), 0.10, 'silkgold', 8, caps=True)     # a bolster at the end
goods.box((1.55, -5.18, F + 0.45), (1.85, -4.96, F + 0.49), 'green')              # a bird book
tri = (2.34, -4.78)
for dx, dy in ((0.24, 0.10), (-0.14, 0.24), (-0.05, -0.27)):
    goods.rod((tri[0] + dx, tri[1] + dy, F), (tri[0], tri[1], F + 1.20), 0.016, 'brown', 4)
a, b = np.array((2.46, -4.52, F + 1.20)), np.array((2.06, -5.12, F + 1.36))
mid = a + (b - a) * 0.62
goods.rod(a, mid, 0.038, 'brass', 8, caps=True)
goods.rod(mid, b, 0.056, 'brass', 8, caps=True)
goods.rod(a, a + (a - b) * 0.14, 0.018, 'black', 6, caps=True)
furn.boxes.append(((2.14, -5.05, F), (2.58, -4.55, F + 1.3)))

# the letters that came back on kites: a cork board on the south wall, and the tin where the older ones are
furn.box((-1.47, SOUTH, F + 0.92), (0.33, SOUTH + 0.025, F + 2.06), 'kw_wood', faces='xXYzZ')
furn.poly([(-1.43, SOUTH + 0.027, F + 0.96), (0.29, SOUTH + 0.027, F + 0.96), (0.29, SOUTH + 0.027, F + 2.02), (-1.43, SOUTH + 0.027, F + 2.02)],
          'kw_paint', colour('cork'), (0, 1, 0))
SPOTS = ((-1.17, 1.75, -5), (-0.62, 1.78, 3), (-0.07, 1.73, -2), (-1.14, 1.23, 4), (-0.58, 1.25, -4), (-0.03, 1.22, 6))
for i, (x, z, tilt) in enumerate(SPOTS):
    y = SOUTH + 0.031 + 0.001 * i
    furn.panel((x, y, F + z), (0, 1, 0), 0.47, 0.41, 'letter%d' % i, tilt)
    goods.box((x - 0.012, y, F + z + 0.17), (x + 0.012, y + 0.012, F + z + 0.195), ('red', 'blue', 'yellow')[i % 3])
furn.panel((-0.57, SOUTH + 0.04, F + 2.17), (0, 1, 0), 0.52, 0.26, 'came_back', -2)
furn.box((-1.20, SOUTH, F + 0.70), (-0.10, SOUTH + 0.26, F + 0.735), 'kw_wood')
goods.box((-1.05, SOUTH + 0.03, F + 0.735), (-0.62, SOUTH + 0.23, F + 0.86), 'tin')
for i in range(5):
    goods.box((-1.02 + i * 0.075, SOUTH + 0.05, F + 0.86), (-0.96 + i * 0.075, SOUTH + 0.21, F + 0.885 + 0.008 * (i % 3)), ('paper', 'white', 'sky')[i % 3])
# the broken green kite that somebody sent back
pl = plane((-0.30, SOUTH + 0.17, F + 0.745), (0, 0.15, 1), 64)
sail(pl, ([(0, 1), (1, 0.28), (0, -0.4), (-1, 0.28)],), 'disc_b', 0.30, 0.38, frame=False)

# a basket of rolled kites by the south-east shelf
goods.tube(2.20, -3.80, F, 0.17, 0.34, 'bamboo', 10, top='brown')
for i, c in enumerate(('silkred', 'white', 'silkblue', 'silkgold', 'silkjade')):
    a = (2.14 + 0.03 * i, -3.84 + 0.04 * (i % 3), F + 0.30)
    b = (a[0] + 0.05 * (i - 2), a[1] + 0.04 * (i % 2), F + 0.95 + 0.07 * (i % 3))
    goods.rod(a, b, 0.028, c, 6, caps=True)
    goods.rod(b, (b[0], b[1], b[2] + 0.09), 0.006, 'bamboo', 3)
furn.boxes.append(((2.03, -3.97, F), (2.37, -3.63, F + 0.6)))

# the sign with the rescue prices, beside the doorway
furn.panel((WEST + 0.014, -3.95, F + 1.60), (1, 0, 0), 0.62, 0.31, 'trees', 2)

# the porch: a bench, pegs with a coat and a reel, and a long kite that is too big for the room
furn.box((PX0 + 0.04, -3.05, F + 0.40), (PX0 + 0.42, -1.45, F + 0.45), 'kw_wood')
for y in (-3.0, -1.55):
    furn.box((PX0 + 0.06, y, F), (PX0 + 0.40, y + 0.05, F + 0.40), 'kw_wood')
furn.boxes.append(((PX0, -3.05, F), (PX0 + 0.42, -1.45, F + 0.45)))
furn.box((PX0, -2.95, F + 1.62), (PX0 + 0.025, -1.50, F + 1.70), 'kw_wood', faces='XyYzZ')
for y in (-2.8, -2.25, -1.7):
    goods.rod((PX0 + 0.02, y, F + 1.66), (PX0 + 0.11, y, F + 1.68), 0.012, 'brass')

def coat(y):
    """Her coat on a peg of the west wall of the porch: a body with folds, two round sleeves, a collar and buttons."""
    levels = ((1.67, 0.05, 0.08), (1.57, 0.19, 0.11), (1.22, 0.14, 0.11), (0.80, 0.22, 0.13))       # height, half width, depth
    rows = [[(PX0 + d - 0.028 * (i % 2), y - w + 2 * w * i / 6, F + h) for i in range(7)] for h, w, d in levels]
    for top, low in zip(rows, rows[1:]):
        for i in range(6):
            goods.poly([top[i], top[i + 1], low[i + 1], low[i]], 'kw_paint', colour('coat'), (1, 0, 0), light=(1.08, 0.78)[i % 2])
        for i, way in ((0, -1), (6, 1)):
            back = [(PX0 + 0.03, q[1], q[2]) for q in (top[i], low[i])]
            goods.poly([top[i], low[i], back[1], back[0]], 'kw_paint', colour('coatdark'), (0, way, 0))
    for side in (-1, 1):
        shoulder, elbow, wrist = ((PX0 + 0.08, y + side * u, F + h) for u, h in ((0.16, 1.55), (0.245, 1.27), (0.25, 1.00)))
        goods.rod(shoulder, elbow, 0.048, 'coat', 7, caps=True)
        goods.rod(elbow, wrist, 0.042, 'coat', 7)
        goods.rod(np.add(wrist, (0, 0, 0.05)), np.subtract(wrist, (0, 0, 0.01)), 0.047, 'coatdark', 7, caps=True)
        goods.poly([(PX0 + 0.118, y, F + 1.50), (PX0 + 0.115, y + side * 0.03, F + 1.66), (PX0 + 0.118, y + side * 0.11, F + 1.57)],
                   'kw_paint', [colour('coatdark')[0]] * 3, (1, 0, 0))
    goods.box((PX0 + 0.09, y - 0.16, F + 1.20), (PX0 + 0.125, y + 0.16, F + 1.25), 'coatdark', faces='XyYzZ')
    for h in (1.42, 1.33, 1.13, 1.04):
        goods.box((PX0 + 0.10, y - 0.012, F + h), (PX0 + 0.138, y + 0.012, F + h + 0.024), 'brass', faces='XyYzZ')


def satchel(y0, y1):
    """A leather bag on the bench, with a flap, two buckles and a handle."""
    x0, x1, z = PX0 + 0.11, PX0 + 0.29, F + 0.45
    shape = ((y0 + 0.02, 0.0), (y1 - 0.02, 0.0), (y1, 0.05), (y1 - 0.015, 0.20), (y1 - 0.06, 0.245), (y0 + 0.06, 0.245),
             (y0 + 0.015, 0.20), (y0, 0.05))
    for x, way in ((x0, -1), (x1, 1)):
        goods.poly([(x, q, z + h) for q, h in shape], 'kw_paint', [colour('leather')[0]] * len(shape), (way, 0, 0))
    middle = np.array(((y0 + y1) / 2, 0.12))
    for a, b in zip(shape, shape[1:] + shape[:1]):
        out = (np.add(a, b) / 2) - middle
        goods.poly([(x0, a[0], z + a[1]), (x1, a[0], z + a[1]), (x1, b[0], z + b[1]), (x0, b[0], z + b[1])], 'kw_paint',
                   colour('leather'), (0, out[0], out[1]))
    flap = ((y0 + 0.015, 0.20), (y0 + 0.02, 0.12), (y0 + 0.07, 0.095), (y1 - 0.07, 0.095), (y1 - 0.02, 0.12), (y1 - 0.015, 0.20),
            (y1 - 0.06, 0.247), (y0 + 0.06, 0.247))
    goods.poly([(x1 + 0.006, q, z + h) for q, h in flap], 'kw_paint', [colour('leatherlight')[0]] * len(flap), (1, 0, 0))
    for q in (y0 + 0.085, y1 - 0.085):
        goods.box((x1, q - 0.018, z + 0.05), (x1 + 0.012, q + 0.018, z + 0.14), 'leatherdark', faces='XyYzZ')
        goods.box((x1 + 0.01, q - 0.026, z + 0.075), (x1 + 0.018, q + 0.026, z + 0.11), 'brass', faces='XyYzZ')
    ym, x = (y0 + y1) / 2, (x0 + x1) / 2
    arch = [(x, ym + u, z + h) for u, h in ((-0.07, 0.24), (-0.055, 0.29), (0.055, 0.29), (0.07, 0.24))]
    for a, b in zip(arch, arch[1:]):
        goods.rod(a, b, 0.012, 'leatherdark', 6, caps=True)


coat(-2.80)
goods.box((PX0 + 0.05, -1.80, F + 1.40), (PX0 + 0.10, -1.62, F + 1.62), 'bamboo')       # a flying reel
satchel(-1.97, -1.60)
for i, c in enumerate(('red', 'yellow', 'green')):
    on_wall((-3.55 + 0.62 * i, PY1 - 0.105, F + 1.55 + 0.1 * (i % 2)), (0, -1, 0), DIAMOND, ('red', 'quarters', 'disc_a')[i], 0.42, 0.55, (-8, 4, 10)[i])

# ---------------------------------------------------------------------------------------------------------------- the outside
outside = Mesh((186, 182, 172), (80, 76, 70))
# the sign beside the door
outside.box((-2.50, -4.29, F + 1.02), (-1.86, -4.255, F + 1.50), 'kw_wood', faces='xXyzZ')
outside.panel((-2.18, -4.292, F + 1.26), (0, -1, 0), 0.60, 0.42, 'sign')
# a red kite nailed to the south wall of the house
pl = plane((-0.50, -5.54, F + 2.05), (0, -1, 0), -14)
for shape in DIAMOND:
    outside.poly([at(pl, u * 0.45, v * 0.56) for u, v in shape], 'kw_kites', [field('red', 0.5 + u / 2, 0.5 - v / 2) for u, v in shape], pl[3])
q = [at(pl, 0, -0.56), at(pl, 0.18, -0.80), at(pl, -0.02, -1.02), at(pl, 0.14, -1.25)]
for i, (a, b) in enumerate(zip(q, q[1:])):
    outside.rod(a, b, 0.006, 'string', 3)
    for s in (-1, 1):
        outside.poly([b, b + (s * 0.11, 0, 0.04), b + (s * 0.11, 0, -0.04)], 'kw_paint', [colour(('white', 'sky', 'yellow')[i])[0]] * 3, (0, -1, 0))
# the mast of the anemometer on the roof
MAST = (1.00, 3.00)
outside.rod((*MAST, 1.15), (*MAST, 2.34), 0.022, 'grey', 6, caps=True)
for dx, dy in ((0.45, 0.0), (-0.35, 0.3), (-0.2, -0.4)):
    outside.rod((MAST[0] + dx, MAST[1] + dy, height(MAST[0] + dx) + 0.14), (*MAST, 1.90), 0.005, 'steel', 3)
rotor = Mesh((190, 186, 178), (80, 76, 70))
rotor.tube(0, 0, -0.03, 0.045, 0.08, 'black')
for k in range(4):
    a = k * math.pi / 2
    d, t = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    rotor.rod(d * 0.03, d * 0.30, 0.008, 'steel', 4)
    c = d * 0.34
    rim = [c + (d * math.cos(b) + UP * math.sin(b)) * 0.07 for b in np.arange(8) * math.pi / 4]
    tip = c - t * 0.075
    for i in range(8):
        tri = [rim[i], rim[(i + 1) % 8], tip]
        out = (tri[0] + tri[1]) / 2 - c - t * 0.03
        rotor.poly(tri, 'kw_paint', [colour('red' if k == 0 else 'white')[0]] * 3, out)


# ---------------------------------------------------------------------------------------------------------------- the models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_kite_shell')
p.make([furn.part()], (0, 0, 0), furn.collision(), name='ar_kite_furn')
p.make([goods.part()], (0, 0, 0), name='ar_kite_goods')
flying = p.make([kites.part()], (0, 0, 0), name='ar_kite_kites')
flying.flags = 0x200000      # a kite is seen from both sides
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_kite_glass')
glass.flags = 0x4 | 0x200000
sign = p.wall_sign([outside.part()], (0, 0, 0), name='ar_kite_outside')
sign.flags = 0x200000
wind = p.wall_sign([rotor.part()], (*MAST, 2.37), name='ar_kite_wind')
wind.flags = 0x200000
moving.turn(p, wind, 'z', 220)

front_door = p.door('shop_narrow', (STREET_DOOR[0] - 0.03, DOOR_Y, F), 0, (-92, 92))

# ---------------------------------------------------------------------------------------------------------------- the building
HOLES = []
for _, axis, inner, _, outer, (s, e) in WINDOWS:
    a, b = sorted((inner, outer + (0.12 if outer > inner else -0.12)))
    lo, hi = (s - 0.014, e + 0.014)
    HOLES.append(((a, lo, SILL - 0.014), (b, hi, HEAD + 0.014)) if axis == 0 else ((lo, a, SILL - 0.014), (hi, b, HEAD + 0.014)))
HOLES.append(((-1.90, DOORWAY[0], F - 0.05), (-1.50, DOORWAY[1], DOORWAY_TOP)))
STREET = ((-3.618, -4.40, F - 0.3), (-2.512, -4.08, F + 2.108))


def painted_door(q, i):
    middle = q.v[q.t[i]].mean(0)
    return -3.70 < middle[0] < -2.40 and -4.30 < middle[1] < -4.10 and middle[2] < 0.45


# The walls and the roof of the shed go on into the house, where nobody could see them before. They leave with everything else below the ceiling.
INSIDE = [((WEST - 0.14, SOUTH - 0.012, F - 0.1), (-0.60, NORTH + 0.012, 1.41)), ((-0.60, SOUTH - 0.012, F - 0.1), (0.35, NORTH + 0.012, 1.27))]
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if not painted_door(q, i)])
    for low, high in INSIDE + HOLES + [STREET]:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in INSIDE + HOLES + [((WEST, SOUTH, F - 0.06), (EAST, NORTH, 0.98)), ((PX0, PY0 + 0.02, F - 0.06), (PX1, PY1 - 0.02, PZ)),
                          ((STREET_DOOR[0], -4.5, F - 0.06), (STREET_DOOR[1], -4.0, F + 2.07))]:
    solid = cut.collision(solid, low, high)

# The model is used many times on the map. This placement gets a copy with its own number, and the map puts the copy here.
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_kite_house')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[building.number][2:])


# ---------------------------------------------------------------------------------------------------------------- Open San Andreas
def zone(x0, y0, x1, y1, top):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    z = building.position[2]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, z + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, z + top)


p.ini = '''[Indoor.KiteWorkshop]
Box=%s
Rotation=0.00
NameText=Odile's Kites
Sky=4
Windows=1

[Indoor.KiteWorkshopPorch]
Box=%s
Rotation=0.00
Sky=4
''' % (zone(WEST, SOUTH, EAST, NORTH, 1.6), zone(PX0, PY0, PX1, PY1, PZ))

# ---------------------------------------------------------------------------------------------------------------- the two people
h = life.Home(p)
for name, x, y in (('street', -3.07, -5.9), ('porch', -3.07, -3.2), ('doorway', -2.3, -2.8), ('in', -0.9, -2.8), ('west', -0.55, -0.8),
                   ('middle', -0.55, 1.4), ('north', -0.3, 3.4), ('bench', -0.45, 4.4), ('children', 0.55, 4.35), ('low', -0.9, -3.85), ('south', 0.3, -4.05),
                   ('seat', 1.2, -4.25), ('east', 1.7, -3.0), ('table east', 1.95, -0.4), ('aisle', 1.95, 1.4)):
    h.point(name, x, y, F)
h.link('street', 'porch', 'doorway', 'in', 'west', 'middle', 'north', 'bench')
h.link('north', 'children')
h.link('in', 'low', 'south', 'seat', 'east', 'table east', 'aisle')
h.spot('cutting', 'aisle', (1.72, 0.65), (-1, 0), 'stand', F)
h.spot('painting', 'bench', (-0.70, 4.45), (-1, 0), 'wash', F)
h.spot('wind chart', 'middle', (-0.75, 3.10), (-1, 0), 'look', F)
h.spot('window seat', 'seat', (1.25, -4.97), (0, 1), 'sit', F, up=0.08)
h.spot('bamboo', 'table east', (2.00, -1.15), (1, 0), 'look', F)
h.spot('first kite', 'children', (STOOLS[0][0], STOOLS[0][1]), (1, 0), 'at_table', F)
h.spot('for sale', 'west', (-0.75, -0.20), (-1, 0), 'look', F)
h.spot('telescope', 'seat', (2.05, -4.20), (0.25, -1), 'stand', F)
h.spot('letters', 'seat', (-0.45, -4.35), (0, -1), 'look', F)
h.away(-3.07, -14.0, -1.9)
h.person(88, 'woman', {8: 'cutting', 10: 'painting', 12: 'window seat', 13: 'bamboo', 15: 'cutting', 17: 'wind chart', 18: 'window seat', 21: 'out'})
h.person(23, 'man', {10: 'for sale', 11: 'first kite', 13: 'telescope', 14: 'first kite', 16: 'letters', 17: 'for sale', 18: 'out'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = p.world((-3.07, -7.0, -1.85))[0]
p.opening((STREET_DOOR[0], -4.30, F), (STREET_DOOR[1], -4.10, F + 2.07))
for _, axis, inner, _, outer, (s, e) in WINDOWS:
    # The north wall leans, so the check finds only the old painted pane there as a flat face.
    a, b = sorted((inner, min(outer, 5.495)))
    p.opening((s, a, SILL) if axis == 1 else (a, s, SILL), (e, b, HEAD) if axis == 1 else (b, e, HEAD), axis)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'on the porch': spot(-3.07, -3.0), 'inside the doorway': spot(-0.9, -2.8), 'at the window seat': spot(1.2, -4.35),
           'at the letters': spot(-0.45, -4.6), 'at the kites for sale': spot(-0.9, 0.0), 'at the paint bench': spot(-0.6, 4.5),
           'at the low table': spot(0.8, 4.3), 'behind the cutting table': spot(1.9, 0.7), 'past the big kite': spot(1.6, -2.6), 'at the bamboo': spot(2.2, -1.2)}
eye = lambda x, y: p.world((x, y, F + 1.65))[0]
EYES = [eye(*q) for q in ((-3.07, -3.2), (-2.4, -2.8), (-0.8, -2.8), (-0.6, -0.5), (-0.6, 2.1), (-0.4, 4.4), (0.6, 3.2), (1.9, 1.9),
                          (1.9, -0.8), (0.8, -4.0), (-0.6, -4.4))]


def shot(eye_at, target, fov=85, size=(1600, 1000), cut_at=None, night=False, extra=()):
    things = p.things() + list(extra)
    if night:
        for t in p.new:
            for q in t.parts:
                q.day, q.night = q.night, q.day
    image = scene.picture(things, p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at,
                          swings=None)
    if night:
        for t in p.new:
            for q in t.parts:
                q.day, q.night = q.night, q.day
    return image


E = F + 1.65
VIEWS = {
    'from_the_door': ((-1.3, -3.0, E), (1.3, 1.5, F + 1.7), 95),
    'from_south': ((-1.0, -4.9, E), (0.9, 1.0, F + 1.9), 88),
    'from_north': ((-0.9, 5.0, E), (0.9, -1.0, F + 1.8), 90),
    'under_the_kites': ((-0.8, -1.0, F + 1.5), (0.9, 1.6, F + 2.8), 100),
    'table': ((2.45, -0.9, F + 2.0), (0.6, 0.9, F + 0.8), 75),
    'for_sale': ((1.3, -1.6, E), (-1.5, 0.3, F + 1.5), 80),
    'children': ((-0.3, 2.7, E), (2.3, 5.0, F + 0.9), 80),
    'paint': ((0.8, 3.1, E), (-1.5, 4.2, F + 1.0), 75),
    'window_seat': ((-0.3, -2.7, E), (1.7, -5.2, F + 0.9), 78),
    'letters': ((-0.55, -3.9, F + 1.6), (-0.55, -5.3, F + 1.5), 72),
    'east_wall': ((-1.2, -1.4, E), (2.9, -2.6, F + 1.1), 90),
    'porch': ((-2.2, -1.4, E), (-3.5, -4.0, F + 1.0), 95),
    'outside': ((-6.5, -10.5, 0.5), (-1.0, -3.0, -0.4), 62),
    'outside_east': ((10.0, 6.0, 1.6), (0.5, 0.5, -0.3), 60),
    'through_window': ((5.6, -1.4, E), (0.0, 0.2, F + 1.8), 62),
    'roof': ((8.5, 9.5, 5.0), (0.5, 2.0, 1.0), 45),
    'outside_north': ((-5.0, 11.0, 0.4), (0.0, 3.0, -0.3), 60),
    'door_close': ((-3.6, -5.5, E), (-3.0, -4.2, F + 1.2), 70),
    'door_from_inside': ((-2.6, -2.7, E), (-3.2, -4.3, F + 1.2), 70),
    'doorway_close': ((-0.3, -1.7, E), (-1.7, -2.9, F + 1.1), 70),
    'window_close': ((1.7, -1.9, E), (2.95, -2.7, F + 1.7), 70),
    'big_kite': ((-1.1, -0.7, E), (0.6, -2.8, F + 0.6), 75),
}


if __name__ == '__main__':
    # With "views", "night", "plan" or "progress" we only draw pictures, so that each run stays short.
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode in ('views', 'night'):
        for name, (at_, target, fov) in VIEWS.items():
            if len(sys.argv) < 3 or name in sys.argv[2:]:
                shot(at_, target, fov, night=mode == 'night').save(os.path.join(TMP, '%s_%s.png' % (mode, name)))
    elif mode == 'plan':
        shot((-0.55, -0.02, 16.5), (-0.55, 0.0, F), 62, cut_at=F + 1.9, extra=__import__('swings').marks(p)).save(os.path.join(p.save(), 'plan.png'))
    elif mode == 'progress':
        sheet = Image.new('RGB', (1600, 900))
        for i, name in enumerate(('outside', 'from_the_door', 'from_south', 'from_north', 'table', 'window_seat')):
            at_, target, fov = VIEWS[name]
            sheet.paste(shot(at_, target, fov).resize((533, 333)).crop((0, 0, 533, 300)).resize((800, 450)).crop((0, 75, 800, 375)),
                        (800 * (i % 2), 300 * (i // 2)))
        sheet.save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.zone_text())
