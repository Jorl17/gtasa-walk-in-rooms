"""A cactus nursery in a used site cabin of the Final Build company, west of Hunter Quarry. An old woman grows cacti in it and talks
to them, and she hardly talks to people.

The same cabin model is on the map five times. We give our copy its own model number and replace only this cabin with it, with the
`Swap` line of Open San Andreas. Outside we keep the logo, and the windows and the door stay where they were painted. We add a roof
light, a tin collar around the cactus that has grown through the roof, two boards and a rain gauge. All positions are in the frame
of the building. The door is in the wall at -y, near the +x end."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import checks
import col
import cut
import dff
import life
import scene
import sets
from place import Place

p = Place('CactusHouse', 'portakabin', (325.961, 850.648), 101120)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'CactusHouse')
UP = np.array((0.0, 0.0, 1.0))

F, C = -1.41, 1.30                              # floor and ceiling; the ground is at -1.46
X0, X1, Y0, Y1 = -4.86, 4.88, -1.93, 1.93       # our inner faces
GROUND = -1.46
DOOR = (2.90, 3.79)
DOOR_TOP = F + 2.07
FRAME = (2.80, 3.89, 0.72)                      # the painted door of the cabin: from, to, top
SILL, HEAD = -0.18, 0.72                        # the painted windows
# wall, from, to (along the wall), outer face
WINDOWS = (('front', -0.556, 0.556, -2.06), ('back', -0.556, 0.556, 2.09), ('back', 2.772, 3.884, 2.09), ('west', -0.93, 0.95, -4.99))
SKY = 1.45                                      # half width of the roof light, and half depth
BIG = (2.12, 1.45)                              # where the large cactus stands
HOLE = 0.25                                     # half width of its hole in the roof
ROOF = 1.54                                     # the top of the cabin's frame
TAR = 1.42                                      # the tar of its roof


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, amount, seed=1):
    noise = np.random.default_rng(seed).normal(0, amount, (image.height, image.width, 1))
    return Image.fromarray(np.clip(np.asarray(image, float) + noise, 0, 255).astype(np.uint8))


# ---- textures. One sheet of 4 x 4 cells has the cacti, their pots and everything else that is small.
def cell_skin(d, base, rib, areole, spine, ribs, seed):
    d.rectangle((0, 0, 127, 127), fill=base)
    rng = np.random.default_rng(seed)
    step = 128 / ribs
    for i in range(ribs):
        x = i * step + step / 2
        d.rectangle((x - step / 2, 0, x - step / 2 + 3, 127), fill=rib)
        d.line((x, 0, x, 127), fill=tuple(min(255, int(c * 1.18)) for c in base), width=4)
        for y in range(8 + (i % 2) * 9, 128, 20):
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=areole)
            for _ in range(5):
                a = rng.uniform(0, 2 * math.pi)
                d.line((x, y, x + 10 * math.cos(a), y + 10 * math.sin(a)), fill=spine, width=1)


def kit_sheet():
    sheet = Image.new('RGB', (512, 512))
    cells = {}

    def cell(name, index, draw, amount=5):
        image = Image.new('RGB', (128, 128), (128, 128, 128))
        draw(ImageDraw.Draw(image))
        sheet.paste(grain(image, amount, index + 2), (128 * (index % 4), 128 * (index // 4)))
        cells[name] = index

    cell('ribs', 0, lambda d: cell_skin(d, (84, 122, 62), (44, 74, 36), (214, 200, 150), (236, 228, 190), 6, 3))
    cell('ball', 1, lambda d: cell_skin(d, (112, 138, 82), (68, 92, 54), (232, 222, 190), (250, 246, 225), 8, 4))

    def pad(d):
        d.rectangle((0, 0, 127, 127), fill=(104, 138, 66))
        rng = np.random.default_rng(5)
        for y in range(14, 128, 26):
            for x in range(14 + (y // 26) % 2 * 13, 128, 26):
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(150, 112, 60))
                for _ in range(4):
                    a = rng.uniform(0, 2 * math.pi)
                    d.line((x, y, x + 9 * math.cos(a), y + 9 * math.sin(a)), fill=(232, 222, 180))
    cell('pad', 2, pad)

    def leaf(d):
        d.rectangle((0, 0, 127, 127), fill=(108, 146, 112))
        d.polygon(((0, 0), (127, 0), (64, 40)), fill=(150, 78, 70))
        for y in range(10, 128, 14):
            d.ellipse((4, y, 9, y + 5), fill=(236, 232, 214))
            d.ellipse((118, y + 6, 123, y + 11), fill=(236, 232, 214))
        d.line((64, 0, 64, 127), fill=(78, 112, 82), width=5)
    cell('leaf', 3, leaf)

    def flower(colour, heart):
        def draw(d):
            d.rectangle((0, 0, 127, 127), fill=colour)
            for i in range(10):
                a = 2 * math.pi * i / 10
                d.line((64, 64, 64 + 90 * math.cos(a), 64 + 90 * math.sin(a)), fill=tuple(int(c * 0.72) for c in colour), width=5)
            d.ellipse((40, 40, 88, 88), fill=heart)
        return draw
    cell('pink', 4, flower((226, 50, 128), (250, 214, 60)), 3)
    cell('yellow', 5, flower((248, 204, 32), (226, 106, 26)), 3)
    cell('red', 6, flower((214, 44, 34), (250, 190, 60)), 3)
    cell('white', 7, flower((238, 236, 222), (240, 190, 40)), 3)

    def clay(d):
        d.rectangle((0, 0, 127, 127), fill=(172, 92, 54))
        d.rectangle((0, 0, 127, 26), fill=(198, 116, 72))
        d.line((0, 28, 127, 28), fill=(112, 58, 36), width=4)
        for x, y, r in ((20, 90, 14), (80, 70, 9), (104, 108, 12)):
            d.ellipse((x - r, y - r, x + r, y + r), fill=(188, 140, 108))
    cell('clay', 8, clay, 10)

    def soil(d):
        d.rectangle((0, 0, 127, 127), fill=(152, 124, 90))
        rng = np.random.default_rng(9)
        for _ in range(350):
            x, y, s = rng.integers(0, 128), rng.integers(0, 128), rng.integers(2, 7)
            k = rng.uniform(0.55, 1.4)
            d.ellipse((x, y, x + s, y + s), fill=(int(150 * k), int(122 * k), int(90 * k)))
    cell('soil', 9, soil, 8)

    def painted(d):
        d.rectangle((0, 0, 127, 127), fill=(228, 224, 214))
        rng = np.random.default_rng(11)
        for x in range(0, 128, 21):
            d.line((x, 0, x + 3, 127), fill=(196, 188, 172), width=2)
        for _ in range(9):
            x, y = rng.integers(0, 122), rng.integers(0, 116)
            d.ellipse((x, y, x + rng.integers(2, 4), y + rng.integers(3, 7)), fill=(176, 160, 138))
    cell('paint', 10, painted)

    def tin(d):
        d.rectangle((0, 0, 127, 127), fill=(166, 170, 172))
        for x in range(6, 128, 16):
            d.line((x, 0, x, 127), fill=(198, 202, 204), width=4)
            d.line((x + 7, 0, x + 7, 127), fill=(128, 132, 136), width=3)
        for x, y in ((12, 10), (60, 116), (108, 12)):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(96, 92, 88))
    cell('tin', 11, tin, 6)

    def burlap(d):
        d.rectangle((0, 0, 127, 127), fill=(168, 140, 96))
        for k in range(0, 128, 6):
            d.line((k, 0, k, 127), fill=(140, 114, 76))
            d.line((0, k, 127, k), fill=(184, 158, 112))
    cell('burlap', 12, burlap, 9)

    def leather(d):
        d.rectangle((0, 0, 127, 127), fill=(154, 108, 52))
        for y in (24, 100):
            for x in range(0, 128, 11):
                d.line((x, y, x + 6, y), fill=(222, 196, 140), width=2)
    cell('leather', 13, leather, 12)

    def plastic(d):
        # The plastic cactus is too green, too even and shiny, and has the seam of its mould.
        d.rectangle((0, 0, 127, 127), fill=(40, 186, 82))
        for x in range(0, 128, 21):
            d.rectangle((x, 0, x + 3, 127), fill=(30, 150, 66))
            d.rectangle((x + 8, 0, x + 12, 127), fill=(172, 244, 186))
            for y in range(12, 128, 24):
                d.ellipse((x + 16, y, x + 20, y + 4), fill=(255, 255, 255))
        d.line((55, 0, 55, 127), fill=(206, 250, 214), width=2)
    cell('plastic', 14, plastic, 0)

    def water(d):
        d.rectangle((0, 0, 127, 127), fill=(78, 108, 116))
        d.arc((20, 24, 96, 90), 200, 300, fill=(208, 228, 232), width=6)
    cell('water', 15, water)
    return sheet, cells


sheet, CELLS = kit_sheet()
p.texture('ar_cn_kit', sheet, plain=True)


def planks(colour, seam, size=(256, 256), count=6, seed=2, upright=False):
    image = Image.new('RGB', size, colour)
    d = ImageDraw.Draw(image)
    rng = np.random.default_rng(seed)
    step = size[1] / count
    for i in range(count):
        k = rng.uniform(0.9, 1.08)
        d.rectangle((0, i * step, size[0], (i + 1) * step), fill=tuple(min(255, int(c * k)) for c in colour))
        for _ in range(9):
            y = i * step + rng.uniform(5, step - 5)
            x = rng.uniform(0, size[0])
            d.line((x, y, x + rng.uniform(30, 120), y + rng.uniform(-2, 2)), fill=seam, width=1)
        d.line((0, i * step, size[0], i * step), fill=seam, width=3)
        x = rng.uniform(20, size[0] - 20)
        d.line((x, i * step, x, (i + 1) * step), fill=seam, width=2)
    image = grain(image, 6, seed)
    return image.rotate(90) if upright else image


p.texture('ar_cn_wood', planks((150, 112, 74), (92, 66, 44)), plain=True)
p.texture('ar_cn_wall', Image.blend(planks((214, 203, 178), (176, 162, 136), count=5, seed=4, upright=True), Image.new('RGB', (256, 256), (214, 203, 178)), 0.45), plain=True)
p.texture('ar_cn_floor', planks((134, 112, 88), (84, 68, 52), count=7, seed=6), plain=True)


def signs():
    """Everything with letters, on one sheet of 1024 x 1024."""
    image = Image.new('RGB', (1024, 1024), (200, 180, 140))
    d = ImageDraw.Draw(image)
    where = {}
    ink = (48, 30, 18)

    def centred(box, lines, name, size, fill=ink, face='segoeprb'):
        x0, y0, x1, y1 = box
        where[name] = box
        f = font(size, face)
        while max(d.textlength(t, font=f) for t in lines) > (x1 - x0) * 0.9:
            size -= 2
            f = font(size, face)
        step = size * 1.3
        for i, t in enumerate(lines):
            d.text(((x0 + x1) / 2, (y0 + y1) / 2 + (i - (len(lines) - 1) / 2) * step), t, font=f, fill=fill, anchor='mm')

    def tag(name, k, lines, size=78):
        x, y = 512 * (k % 2), 128 * (k // 2)
        image.paste(planks((204, 172, 120), (150, 118, 78), (512, 128), 1, 20 + k), (x, y))
        d.rectangle((x + 4, y + 4, x + 507, y + 123), outline=(108, 80, 50), width=5)
        centred((x, y, x + 512, y + 128), lines, name, size)

    where['shy'] = (0, 0, 256, 128)
    image.paste(planks((204, 172, 120), (150, 118, 78), (256, 128), 1, 20), (0, 0))
    d.rectangle((4, 4, 251, 123), outline=(108, 80, 50), width=5)
    centred(where['shy'], ['SHY'], 'shy', 78)
    tag('bites', 1, ['BITES'])
    tag('applause', 2, ['FLOWERS ONCE.', 'WANTS APPLAUSE.'], 46)
    tag('sulks', 3, ['SULKS ALL WINTER'])
    tag('old', 4, ['OLD. LEAVE BE.'])
    tag('new', 5, ['NEW. NOT TALKING YET.'])
    tag('sale', 6, ['CACTUS NURSERY'])
    tag('open', 7, ['COME IN. DON\'T FUSS.'])

    # The calendar: the year, with two days that have a ring around them.
    x0, y0 = 0, 512
    where['calendar'] = (x0, y0, x0 + 384, y0 + 512)
    d.rectangle(where['calendar'], fill=(238, 234, 220))
    d.text((192, y0 + 28), '1992', font=font(44), fill=(150, 36, 28), anchor='mm')
    small = font(11, 'arial')
    for m, name in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()):
        mx, my = x0 + 12 + 123 * (m % 3), y0 + 56 + 112 * (m // 3)
        d.text((mx + 56, my + 6), name, font=font(14), fill=ink, anchor='mm')
        first = (2, 5, 6, 2, 4, 0, 2, 5, 1, 3, 6, 1)[m]
        for day in range((31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[m]):
            cx, cy = mx + 7 + 16 * ((day + first) % 7), my + 24 + 14 * ((day + first) // 7)
            d.text((cx, cy), str(day + 1), font=small, fill=(50, 46, 40), anchor='mm')
            if (m, day + 1) in ((3, 15), (9, 3)):
                d.ellipse((cx - 11, cy - 10, cx + 11, cy + 10), outline=(200, 20, 20), width=3)
                d.text((mx + 96, my + 6), 'WATER', font=font(12, 'segoeprb'), fill=(200, 20, 20), anchor='mm')

    # Forty years of rain, drawn by hand.
    x0, y0 = 384, 512
    where['rain'] = (x0, y0, x0 + 640, y0 + 384)
    d.rectangle(where['rain'], fill=(236, 232, 212))
    for x in range(x0 + 20, x0 + 630, 20):
        d.line((x, y0 + 8, x, y0 + 376), fill=(190, 214, 210))
    for y in range(y0 + 16, y0 + 380, 20):
        d.line((x0 + 8, y, x0 + 632, y), fill=(190, 214, 210))
    d.text((x0 + 320, y0 + 36), 'RAIN HERE, INCHES, 1953 - 1992', font=font(28, 'segoeprb'), fill=ink, anchor='mm')
    base = y0 + 330
    d.line((x0 + 46, y0 + 66, x0 + 46, base), fill=ink, width=3)
    d.line((x0 + 46, base, x0 + 620, base), fill=ink, width=3)
    for inches in (2, 4, 6, 8):
        d.text((x0 + 28, base - inches * 30), str(inches), font=font(18, 'segoepr'), fill=ink, anchor='mm')
    rain = np.random.default_rng(40).gamma(5, 0.75, 40).clip(1.1, 7.6)
    rain[16], rain[30] = 8.3, 0.6
    for i, v in enumerate(rain):
        x = x0 + 54 + 14 * i
        d.rectangle((x, base - v * 30, x + 9, base), fill=(44, 72, 150))
    for year in (1953, 1963, 1973, 1983, 1992):
        d.text((x0 + 58 + 14 * (year - 1953), base + 18), str(year % 100), font=font(18, 'segoepr'), fill=ink, anchor='mm')
    d.text((x0 + 54 + 14 * 16 + 30, base - 250), 'THE FLOOD', font=font(19, 'segoeprb'), fill=(180, 30, 30), anchor='lm')
    d.text((x0 + 58 + 14 * 30 - 4, base + 40), '^ nothing', font=font(19, 'segoeprb'), fill=(180, 30, 30), anchor='mm')

    # The note beside the jar of spines.
    where['spines'] = (384, 896, 704, 1024)
    d.rectangle(where['spines'], fill=(240, 236, 214))
    for i, t in enumerate(('PULLED OUT OF VISITORS', '3 May 87  -  thumb', '19 Aug 89  -  the surveyor', '2 Jun 91  -  same surveyor')):
        d.text((394, 912 + 29 * i), t, font=font(20, 'segoeprb' if i == 0 else 'segoepr'), fill=ink, anchor='lm')

    where['jar'] = (704, 896, 1024, 960)
    d.rectangle(where['jar'], fill=(226, 216, 184))
    centred(where['jar'], ['SPINES'], 'jar', 46)
    where['gift'] = (704, 960, 1024, 1024)
    d.rectangle(where['gift'], fill=(244, 240, 226))
    centred(where['gift'], ["for Gran. won't die. Dewey"], 'gift', 30, (30, 40, 130), 'segoepr')
    # The sacking of the sand sack with its print, in the colours of the 'burlap' cell of the other sheet.
    where['sand'] = (256, 16, 512, 112)
    d.rectangle(where['sand'], fill=(168, 140, 96))
    for k in range(0, 256, 12):
        d.line((256 + k, 16, 256 + k, 111), fill=(140, 114, 76), width=2)
    for k in range(0, 96, 12):
        d.line((256, 16 + k, 511, 16 + k), fill=(184, 158, 112), width=2)
    centred(where['sand'], ['WASHED', 'SAND'], 'sand', 36, (90, 36, 24), 'arialbd')
    return image, where


sign_sheet, SIGNS = signs()
p.texture('ar_cn_signs', sign_sheet)


# ---- our own faces
def sunlight(q, normal):
    """Return the factor by which we brighten a point under the roof light."""
    if q[2] > C - 0.05:
        return 1.0
    across = max(abs(q[0] + 0.25) - SKY + 0.3, abs(q[1] - 0.2) - SKY + 0.5, 0)
    return 1.0 + max(0.0, 1 - across / 0.6) * (0.36 if normal[2] > 0.5 else 0.12)


class Mesh:
    """Faces with textures, in the frame of the building, with collision."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def poly(self, points, texture, uv, normal, tint=(255, 255, 255), solid=False):
        points, uv = np.asarray(points, float), np.asarray(uv, float)
        normal = np.asarray(normal, float)
        normal = normal / (np.linalg.norm(normal) + 1e-9)
        n = sum(np.cross(points[i], points[(i + 1) % len(points)]) for i in range(len(points)))
        if n @ normal < 0:
            points, uv = points[::-1], uv[::-1]
        self.faces.setdefault(texture, []).append((points, uv, normal, tint))
        if solid:
            self.collide(points)

    def collide(self, points):
        self.solid.add_faces(np.asarray(points, float), np.array([(0, k, k + 1) for k in range(1, len(points) - 1)]), 0)

    def solid_box(self, low, high):
        """A box that people bump into, without faces to see."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for value, side in ((low[axis], -1), (high[axis], 1)):
                c = np.full((4, 3), value)
                c[:, a], c[:, b] = [low[a], high[a], high[a], low[a]], [low[b], low[b], high[b], high[b]]
                if np.cross(c[1] - c[0], c[2] - c[0])[axis] * side < 0:
                    c = c[::-1]
                self.collide(c)

    def cell(self, points, name, uv, normal, tint=(255, 255, 255), solid=False):
        """A face with a cell of the sheet. uv: from 0 to 1 in the cell."""
        k = CELLS[name]
        corner = np.array((k % 4, k // 4))
        self.poly(points, 'ar_cn_kit', (corner + 0.02 + 0.96 * np.clip(uv, 0, 1)) / 4, normal, tint, solid)

    def sign(self, name, centre, normal, width, height, up=(0, 0, 1)):
        """A sign that is read by someone who looks against `normal`."""
        n, up = np.asarray(normal, float), np.asarray(up, float)
        right = np.cross(up, n) * width / 2
        c, h = np.asarray(centre, float), up * height / 2
        x0, y0, x1, y1 = (v / 1024 for v in SIGNS[name])
        self.poly([c - right + h, c + right + h, c + right - h, c - right - h], 'ar_cn_signs',
                  [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], n)

    def box(self, low, high, name, tint=(255, 255, 255), faces='xXyYzZ', solid=False, rate=None):
        """name: a cell of the sheet, or with rate a texture that repeats `rate` times per metre."""
        low, high = np.asarray(low, float), np.asarray(high, float)
        for face in faces:
            axis, end = 'xyz'.index(face.lower()), face.isupper()
            a, b = [i for i in range(3) if i != axis]
            corners = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                q = np.empty(3)
                q[axis] = (high if end else low)[axis]
                q[a], q[b] = (low, high)[i][a], (low, high)[j][b]
                corners.append(q)
            normal = np.zeros(3)
            normal[axis] = 1 if end else -1
            if rate:
                self.poly(corners, name, [(q[a] * rate, -q[b] * rate) for q in corners], normal, tint)
            else:
                self.cell(corners, name, [(0, 1), (1, 1), (1, 0), (0, 0)], normal, tint)
        if solid:
            self.solid_box(low, high)

    def rod(self, a, b, r, name, tint=(255, 255, 255), sides=4, end=None, caps=False):
        """A bar from a to b. Its ends are open unless caps is true."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, UP if abs(d[2]) < 0.9 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        t = np.cross(d, s)
        ring = [s * math.cos(2 * math.pi * i / sides) + t * math.sin(2 * math.pi * i / sides) for i in range(sides + 1)]
        for i in range(sides):
            q = [a + ring[i] * r, a + ring[i + 1] * r, b + ring[i + 1] * (end or r), b + ring[i] * (end or r)]
            self.cell(q, name, [(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], ring[i] + ring[i + 1], tint)
        if caps:
            for p_, k, n in ((a, r, -d), (b, end or r, d)):
                self.cell([p_ + q * k for q in ring[:-1]], name, [(0.5, 0.5)] * sides, n, tint)

    def part(self):
        out = []
        for texture, group in self.faces.items():
            v, t, uvs, normals, day, night = [], [], [], [], [], []
            for points, uv, normal, tint in group:
                base = len(v)
                k = 1.0 if normal[2] > 0.5 else 0.66 if normal[2] < -0.5 else 0.8 + 0.08 * abs(normal[0])
                for q, st in zip(points, uv):
                    v.append(q)
                    uvs.append(st)
                    normals.append(normal)
                    low = 0.82 + 0.18 * min(1.0, max(0.0, (q[2] - F) / 0.6))
                    sun = sunlight(q, normal)
                    day.append([min(255, c * k * low * sun * m / 255) for c, m in zip((168, 160, 142), tint)] + [255])
                    night.append([min(255, c * k * low * m / 255) for c, m in zip((104, 92, 74), tint)] + [255])
                t += [(base, base + i, base + i + 1) for i in range(1, len(points) - 1)]
            out.append(dff.Part(np.array(v), t, np.zeros(len(t), int), [dff.material(texture)], np.array(uvs), np.array(normals),
                                np.array(day, np.uint8), np.array(night, np.uint8)))
        return out

    def make(self, name):
        return p.make([dff.merge(self.part())], (0, 0, 0), self.solid, name=name)


# ---- the room: walls, floor, ceiling
room = Mesh()
outside = Mesh()


def wall(axis, at, s, e, facing, holes=(), solid=True):
    """holes: (from, to, low, high) along the other axis."""
    stops = sorted({s, e} | {x for h in holes for x in h[:2] if s < x < e} | set(np.arange(s, e, 1.2).round(3)))
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    for a, b in zip(stops, stops[1:]):
        cuts = sorted((h[2], h[3]) for h in holes if h[0] < (a + b) / 2 < h[1])
        z = F
        for low, high in cuts + [(C, C)]:
            if low > z + 0.005:
                q = [point(a, z), point(b, z), point(b, low), point(a, low)]
                room.poly(q, 'ar_cn_wall', [((a if axis else -a) * 0.7, -z * 0.37) for a, z in ((a, z), (b, z), (b, low), (a, low))],
                          normal, solid=solid)
            z = max(z, high)


wall(1, Y0, X0, X1, 1, [(-0.556, 0.556, SILL, HEAD), (*DOOR, F, DOOR_TOP)])
wall(1, Y1, X0, X1, -1, [(-0.556, 0.556, SILL, HEAD), (2.772, 3.884, SILL, HEAD)])
wall(0, X0, Y0, Y1, 1, [(-0.93, 0.95, SILL, HEAD)])
wall(0, X1, Y0, Y1, -1)


def level(x0, y0, x1, y1, z, texture, up, holes=(), step=0.62, solid=True):
    """A floor or ceiling in squares, so that the light can change across it. holes: (x0, y0, x1, y1)."""
    xs = sorted(set(np.arange(x0, x1, step).round(3)) | {x1} | {v for h in holes for v in (h[0], h[2])})
    ys = sorted(set(np.arange(y0, y1, step).round(3)) | {y1} | {v for h in holes for v in (h[1], h[3])})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if any(h[0] <= (a + b) / 2 <= h[2] and h[1] <= (c + d) / 2 <= h[3] for h in holes):
                continue
            q = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
            room.poly(q, texture, [(v[0] * 0.62, v[1] * 0.62) for v in q], (0, 0, up), solid=solid)


SKYLIGHT = (-SKY, -SKY, SKY, SKY)
BIG_HOLE = (BIG[0] - HOLE, BIG[1] - HOLE, BIG[0] + HOLE, BIG[1] + HOLE)
level(X0, Y0, X1, Y1, F, 'ar_cn_floor', 1)
level(DOOR[0], -2.0, DOOR[1], Y0, F, 'ar_cn_floor', 1)
level(X0, Y0, X1, Y1, C, 'ar_cn_wall', -1, holes=(SKYLIGHT, BIG_HOLE), step=1.2)


def shaft(x0, y0, x1, y1, z0, z1):
    """The four faces inside a hole through the roof."""
    for axis, at, facing, s, e in ((0, x0, 1, y0, y1), (0, x1, -1, y0, y1), (1, y0, 1, x0, x1), (1, y1, -1, x0, x1)):
        q = [(at, a, z) if axis == 0 else (a, at, z) for a, z in ((s, z0), (e, z0), (e, z1), (s, z1))]
        room.poly(q, 'ar_cn_wall', [(a * 0.7, -z * 0.37) for a, z in ((s, z0), (e, z0), (e, z1), (s, z1))],
                  (facing, 0, 0) if axis == 0 else (0, facing, 0))


# The roof light: a painted shaft, three tin bars under the glass and a tin frame on the roof.
shaft(*SKYLIGHT, C, ROOF)
for x in (-SKY / 3, SKY / 3):
    room.box((x - 0.025, -SKY, 1.43), (x + 0.025, SKY, 1.47), 'tin', faces='xXz')
room.box((-SKY, -0.025, 1.43), (SKY, 0.025, 1.47), 'tin', faces='yYz')
IN, OUT_ = SKY + 0.004, SKY + 0.08
for low, high in (((-OUT_, -OUT_), (OUT_, -IN)), ((-OUT_, IN), (OUT_, OUT_)), ((-OUT_, -IN), (-IN, IN)), ((IN, -IN), (OUT_, IN))):
    outside.box((*low, TAR), (*high, ROOF + 0.05), 'tin', faces='xXyYZ')
shaft(*BIG_HOLE, C, TAR + 0.006)


def ring(r, n, z, cx, cy, turn=0.0):
    return [np.array((cx + r * math.cos(2 * math.pi * i / n + turn), cy + r * math.sin(2 * math.pi * i / n + turn), z)) for i in range(n)]


def collar(mesh, z, up, r=0.105):
    """A sheet of tin around the trunk that closes the square hole."""
    cx, cy = BIG
    inner = ring(r, 8, z, cx, cy, math.pi / 8)
    k = HOLE + 0.04
    outer = [np.array((cx + x * k, cy + y * k, z)) for x, y in ((1, 0.414), (0.414, 1), (-0.414, 1), (-1, 0.414), (-1, -0.414),
                                                              (-0.414, -1), (0.414, -1), (1, -0.414))]
    for i in range(8):
        j = (i + 1) % 8
        q = [outer[i], outer[j], inner[(i + 1) % 8], inner[i]]
        mesh.cell(q, 'tin', [(0, 0), (1, 0), (0.7, 1), (0.3, 1)], (0, 0, up))
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        q = [np.array((cx + sx * k, cy + sy * k * 0.414, z)), np.array((cx + sx * k, cy + sy * k, z)), np.array((cx + sx * k * 0.414, cy + sy * k, z))]
        mesh.cell(q, 'tin', [(0, 1), (0, 0), (1, 0)], (0, 0, up))


collar(room, C - 0.004, -1)

# the threshold and the door frame, in the green of the door painted on the cabin model
for low, high in (((FRAME[0], -2.06, F), (DOOR[0], Y0, DOOR_TOP)), ((DOOR[1], -2.06, F), (FRAME[1], Y0, DOOR_TOP)),
                  ((FRAME[0], -2.06, DOOR_TOP), (FRAME[1], Y0, FRAME[2]))):
    room.box(low, high, 'paint', (92, 128, 74), faces='xXyYzZ', solid=True)

# ---- the windows of the cabin, now real, with the three bars that the painted ones had
for side, s, e, outer in WINDOWS:
    middle, wide = (s + e) / 2, e - s
    at, facing, inner = {'front': ((middle, Y0, F), 90, Y0), 'back': ((middle, Y1, F), 270, Y1), 'west': ((X0, middle, F), 0, X0)}[side]
    sets.window(p, at, facing, width=wide, sill=SILL - F, height=HEAD - SILL, wall=abs(outer - inner), panes=2 if side == 'west' else 1,
                frame=(206, 204, 196), drapes=None)
    for z in (0.05, 0.28, 0.51):
        bar = outer - 0.015 * np.sign(outer)
        if side == 'west':
            room.box((bar - 0.006, s, z - 0.006), (bar + 0.006, e, z + 0.006), 'tin', (110, 112, 108), faces='xXzZ')
        else:
            room.box((s, bar - 0.006, z - 0.006), (e, bar + 0.006, z + 0.006), 'tin', (110, 112, 108), faces='yYzZ')


# ---- cacti
bench = Mesh()
small = Mesh()
RNG = np.random.default_rng(17)


def pot(mesh, x, y, z, r, h, tint=(255, 255, 255)):
    low, high = ring(r * 0.72, 6, z, x, y), ring(r, 6, z + h, x, y)
    for i in range(6):
        j = (i + 1) % 6
        mesh.cell([low[i], low[j], high[j], high[i]], 'clay', [(i / 6, 1), ((i + 1) / 6, 1), ((i + 1) / 6, 0), (i / 6, 0)],
                  (low[i] + low[j]) / 2 - (x, y, z), tint)
    soil = [q - (0, 0, 0.006) for q in high]
    mesh.cell(soil, 'soil', [(0.5 + 0.5 * math.cos(i * math.pi / 3), 0.5 + 0.5 * math.sin(i * math.pi / 3)) for i in range(6)], UP)


def flower(mesh, x, y, z, r, colour):
    """An open flower: five petals that rise from one point, seen from above and from the side."""
    tips = ring(r, 5, z + r * 0.7, x, y, RNG.uniform(0, 6))
    for i in range(5):
        a, b = tips[i], tips[(i + 1) % 5]
        q = [np.array((x, y, z)), a, b]
        normal = np.cross(a - q[0], b - q[0])
        mesh.cell(q, colour, [(0.5, 0.5), (0, 0), (1, 0)], normal if normal[2] > 0 else -normal)


def round_cactus(mesh, x, y, z, r, sides, name, tint, heights=((0.55, 0.0), (1.0, 0.55), (0.72, 1.3)), top=1.55):
    """A ball, from rings of (share of the radius, height in radii) and a point on top."""
    turn = RNG.uniform(0, 6)
    rings = [ring(r * a, sides, z + r * h, x, y, turn) for a, h in heights]
    for level_, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            out = (low[i] + low[j] + high[i] + high[j]) / 4 - (x, y, z + r * 0.7)
            u0, u1 = i / sides, (i + 1) / sides
            mesh.cell([low[i], low[j], high[j], high[i]], name, [(u0, 1 - level_ * 0.33), (u1, 1 - level_ * 0.33),
                                                              (u1, 0.67 - level_ * 0.33), (u0, 0.67 - level_ * 0.33)], out, tint)
    apex = np.array((x, y, z + r * top))
    for i in range(sides):
        a, b = rings[-1][i], rings[-1][(i + 1) % sides]
        mesh.cell([a, b, apex], name, [(i / sides, 0.33), ((i + 1) / sides, 0.33), ((i + 0.5) / sides, 0)],
                  (a + b) / 2 - (x, y, z), tint)
    return z + r * top


def column(mesh, x, y, z, r, h, name, tint, stops=2, turn=0.0, arm=False):
    """A column with 6 ribs: the cross section is a star."""
    def star(height, size):
        return [np.array((x + r * size * (1 if i % 2 == 0 else 0.68) * math.cos(math.pi * i / 6 + turn),
                          y + r * size * (1 if i % 2 == 0 else 0.68) * math.sin(math.pi * i / 6 + turn), height)) for i in range(12)]
    stars = [star(z + h * k / (stops - 1), 1.0 if k < stops - 1 else 0.86) for k in range(stops)]
    for low, high in zip(stars, stars[1:]):
        for i in range(12):
            j = (i + 1) % 12
            out = (low[i] + low[j]) / 2 - (x, y, low[i][2])
            v0, v1 = 1.0, max(0.0, 1 - (high[i][2] - low[i][2]) * 2.2)
            mesh.cell([low[i], low[j], high[j], high[i]], name, [(i / 12, v0), ((i + 1) / 12, v0), ((i + 1) / 12, v1), (i / 12, v1)],
                      out, tint)
    apex = np.array((x, y, z + h + r * 0.6))
    if arm:
        mesh.cell(stars[0][::2], name, [(0.5, 0.5)] * 6, -UP, tint)
    for i in range(12):
        a, b = stars[-1][i], stars[-1][(i + 1) % 12]
        mesh.cell([a, b, apex], name, [(i / 12, 0.3), ((i + 1) / 12, 0.3), ((i + 0.5) / 12, 0)], (a + b) / 2 - (x, y, z + h - r), tint)
    return z + h + r * 0.6


def paddle(mesh, base, width, height, angle, lean=0.0):
    """One flat joint of a paddle cactus: a hexagon, seen from both sides."""
    side = np.array((math.cos(angle), math.sin(angle), 0.0))
    up = np.array((-side[1] * lean, side[0] * lean, 1.0))
    up /= np.linalg.norm(up)
    shape = ((0, 0), (0.5, 0.3), (0.4, 0.82), (0, 1), (-0.4, 0.82), (-0.5, 0.3))
    q = [np.asarray(base) + side * width * a + up * height * b for a, b in shape]
    normal = np.cross(side, up)
    for n in (normal, -normal):
        mesh.cell(q, 'pad', [(0.5 + a, 1 - b) for a, b in shape], n)
    return [np.asarray(base) + side * width * 0.28 * a + up * height * 0.9 for a in (-1, 1)]


def rosette(mesh, x, y, z, r, tint):
    for i in range(7):
        a = 2 * math.pi * i / 7 + RNG.uniform(-0.2, 0.2)
        d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        rise = 0.35 if i % 2 else 0.8
        base = np.array((x, y, z + 0.004))
        q = [base, base + d * r * 0.55 + s * r * 0.3 + UP * r * rise * 0.45, base + d * r + UP * r * rise,
             base + d * r * 0.55 - s * r * 0.3 + UP * r * rise * 0.45]
        normal = np.cross(q[1] - q[0], q[3] - q[0])
        normal = normal if normal[2] > 0 else -normal
        for n in (normal, -normal):
            mesh.cell(q, 'leaf', [(0.5, 1), (0, 0.5), (0.5, 0), (1, 0.5)], n, tint)


def grow(mesh, x, y, z, kind, r, bloom=None):
    """A potted cactus on the point (x, y, z). r: the radius of its pot."""
    h = r * 1.5
    shade = int(255 * RNG.uniform(0.82, 1.0))
    pot(mesh, x, y, z, r, h, (shade, shade, shade))
    top_z = z + h - 0.006
    tint = (int(RNG.uniform(200, 255)), int(RNG.uniform(225, 255)), int(RNG.uniform(190, 255)))
    top = top_z
    if kind == 'thimble':
        top = round_cactus(mesh, x, y, top_z, r * 0.62, 4, 'ball', tint, ((0.7, 0.0), (1.0, 0.8)), 1.8)
    elif kind == 'ball':
        top = round_cactus(mesh, x, y, top_z, r * 0.8, 6, 'ball', tint)
    elif kind == 'column':
        top = column(mesh, x, y, top_z, r * 0.5, r * RNG.uniform(1.6, 3.0), 'ribs', tint, turn=RNG.uniform(0, 1))
    elif kind == 'paddle':
        angle = RNG.uniform(0, 3.14)
        ends = paddle(mesh, (x, y, top_z), r * 1.1, r * 1.5, angle)
        for k, end in enumerate(ends[:1 + (RNG.random() < 0.6)]):
            paddle(mesh, end, r * 0.75, r * 1.0, angle + RNG.uniform(-0.7, 0.7), (1 if k else -1) * 0.25)
        top = top_z + r * 2.3
    elif kind == 'rosette':
        rosette(mesh, x, y, top_z, r * 1.3, tint)
        top = top_z + r * 0.45
    elif kind == 'branch':
        top = column(mesh, x, y, top_z, r * 0.42, r * 3.2, 'ribs', tint)
        for side, low in ((1, 1.0), (-1, 1.8)):
            elbow = (x + side * r * 0.8, y, top_z + r * (low + 0.15))
            mesh.rod((x, y, top_z + r * low), elbow, r * 0.2, 'ribs', tint)
            column(mesh, elbow[0], elbow[1], elbow[2] - 0.01, r * 0.24, r * 1.2, 'ribs', tint, arm=True)
    if bloom:
        flower(mesh, x, y, top - 0.008, max(0.028, r * 0.5), bloom)
    return top


def row(x0, x1, y, z, kinds, size, blooms=(), share=0.0, mesh=None):
    """Pots side by side from x0 to x1."""
    x = x0
    while True:
        r = RNG.uniform(*size)
        kind = kinds[RNG.integers(len(kinds))]
        if kind == 'thimble':
            r = RNG.uniform(0.032, 0.045)
        wide = r * (2.5 if kind in ('rosette', 'branch', 'paddle') else 2.0)
        if x + wide > x1:
            return
        bloom = blooms[RNG.integers(len(blooms))] if blooms and RNG.random() < share else None
        grow(mesh or small, x + wide / 2, y + RNG.uniform(-0.015, 0.015), z, kind, r, bloom)
        x += wide + RNG.uniform(0.028, 0.055)


# ---- the stepped tables
def shelf(x0, y0, x1, y1, height, front):
    """A board of a stepped table at `height` over the floor. front: the direction of its front along y, -1 or 1."""
    z = F + height
    bench.box((x0, y0, z - 0.04), (x1, y1, z), 'ar_cn_wood', faces='xXyYzZ', rate=1.1)
    fy = y0 if front < 0 else y1
    for x in np.linspace(x0 + 0.04, x1 - 0.04, max(2, int((x1 - x0) / 1.3) + 1)):
        bench.box((x - 0.025, fy - (0.05 if front > 0 else 0), F), (x + 0.025, fy + (0.05 if front < 0 else 0), z - 0.04),
                  'ar_cn_wood', (190, 180, 170), faces='xXyY', rate=1.1)
    bench.solid_box((x0, y0, F), (x1, y1, z))


def tag(name, x, y, height, facing, width=0.42, lines=1):
    """A painted board in front of a step, leaning on its edge."""
    h = 0.15
    width *= 1.35
    z = F + height - 0.045
    bench.sign(name, (x, y, z), (0, facing, 0), width, h)
    bench.box((x - width / 2, y - (0.012 if facing > 0 else -0.001), z - h / 2), (x + width / 2, y - (0.001 if facing > 0 else -0.012), z + h / 2),
              'ar_cn_wood', faces='xXzZ' + ('y' if facing > 0 else 'Y'), rate=2)


# along the back wall: the shy ones and the ones that bite
shelf(-3.6, 1.28, 1.6, 1.62, 0.56, -1)
shelf(-3.6, 1.62, 1.6, Y1, 0.90, -1)
grow(small, -3.47, 1.45, F + 0.56, 'thimble', 0.036)
row(-3.02, -0.95, 1.43, F + 0.56, ('thimble', 'thimble', 'ball', 'ball', 'rosette'), (0.045, 0.075), ('white', 'pink'), 0.12)
row(-0.9, 1.56, 1.43, F + 0.56, ('paddle', 'column', 'paddle', 'ball', 'thimble'), (0.055, 0.085), ('yellow',), 0.18)
row(-3.56, -0.95, 1.77, F + 0.90, ('ball', 'column', 'rosette', 'thimble'), (0.05, 0.07))
row(-0.9, 1.56, 1.77, F + 0.90, ('paddle', 'column', 'branch', 'column'), (0.055, 0.075), ('yellow', 'red'), 0.14)
tag('shy', -1.9, 1.268, 0.56, -1, 0.34)
tag('bites', 0.35, 1.268, 0.56, -1, 0.36)
# under the second window of the back wall: the ones in flower
shelf(2.62, 1.50, 4.5, Y1, 0.56, -1)
row(2.66, 4.46, 1.71, F + 0.56, ('ball', 'ball', 'rosette', 'column'), (0.06, 0.09), ('pink', 'yellow', 'red', 'pink'), 0.85)
tag('applause', 3.25, 1.488, 0.56, -1, 0.46)
# along the front wall: the sulking ones and the young ones
shelf(-3.6, -1.71, 2.45, -1.51, 0.52, 1)
shelf(-3.6, Y0, 2.45, -1.71, 0.82, 1)
row(-3.56, -0.7, -1.61, F + 0.52, ('ball', 'thimble', 'column', 'thimble'), (0.045, 0.07), ('red',), 0.1)
row(-0.65, 2.42, -1.61, F + 0.52, ('thimble', 'thimble', 'rosette', 'ball'), (0.04, 0.062), ('pink', 'white'), 0.15)
row(-3.56, -0.7, -1.82, F + 0.82, ('column', 'ball', 'paddle'), (0.055, 0.075))
row(-0.55, 0.55, -1.82, F + 0.82, ('ball', 'rosette', 'thimble'), (0.045, 0.065), ('yellow',), 0.3)
row(0.62, 2.42, -1.82, F + 0.82, ('column', 'ball', 'branch', 'rosette'), (0.055, 0.075), ('white',), 0.2)
tag('sulks', -2.3, -1.498, 0.52, 1, 0.5)
tag('new', 1.2, -1.498, 0.52, 1, 0.56)
# in the middle, under the roof light: the old ones
ISLAND = (-2.65, 1.10)
shelf(ISLAND[0], -0.45, ISLAND[1], -0.26, 0.56, -1)
shelf(ISLAND[0], 0.01, ISLAND[1], 0.20, 0.56, 1)
shelf(ISLAND[0], -0.26, ISLAND[1], 0.01, 0.84, -1)
bench.solid_box((ISLAND[0], -0.45, F), (ISLAND[1], 0.20, F + 0.84))
row(-2.6, 1.06, -0.355, F + 0.56, ('ball', 'thimble', 'rosette', 'thimble', 'column'), (0.05, 0.075), ('pink', 'yellow'), 0.2)
row(-2.6, 1.06, 0.105, F + 0.56, ('ball', 'thimble', 'column', 'ball'), (0.05, 0.075), ('red', 'white'), 0.15)
row(-2.6, -1.45, -0.125, F + 0.84, ('column', 'branch', 'paddle'), (0.08, 0.10))
grow(small, -1.22, -0.125, F + 0.84, 'ball', 0.125, 'pink')
row(-1.02, 0.2, -0.125, F + 0.84, ('branch', 'column', 'paddle'), (0.075, 0.10), ('yellow',), 0.3)
grow(small, 0.42, -0.125, F + 0.84, 'ball', 0.12, 'red')
row(0.62, 1.06, -0.125, F + 0.84, ('column', 'rosette'), (0.08, 0.095))
tag('old', -1.0, -0.462, 0.56, -1, 0.44)

# The last one of the first row on the back table is plastic. It stands in a wet saucer like the others, with its card.
PX, PY, PZ = -3.22, 1.42, F + 0.56
for i, (a, b) in enumerate(zip(ring(0.095, 6, PZ + 0.012, PX, PY), ring(0.095, 6, PZ + 0.012, PX, PY)[1:] + ring(0.095, 6, PZ + 0.012, PX, PY)[:1])):
    small.cell([(PX, PY, PZ + 0.012), a, b], 'water', [(0.5, 0.5), (0, 0), (1, 0)], UP)
    small.cell([a - (0, 0, 0.012), b - (0, 0, 0.012), b, a], 'clay', [(0, 1), (1, 1), (1, 0.8), (0, 0.8)], (a + b) / 2 - (PX, PY, PZ))
pot(small, PX, PY, PZ + 0.012, 0.072, 0.105)
column(small, PX, PY, PZ + 0.11, 0.038, 0.13, 'plastic', (255, 255, 255))
for side in (1, -1):
    small.rod((PX, PY, PZ + 0.17), (PX + side * 0.058, PY, PZ + 0.19), 0.014, 'plastic')
    column(small, PX + side * 0.058, PY, PZ + 0.182, 0.018, 0.05 + 0.015 * side, 'plastic', (255, 255, 255))
small.sign('gift', (PX + 0.01, 1.272, PZ - 0.045), (0, -1, 0), 0.27, 0.055)

# ---- the one that has grown through the roof, in half a barrel
BX, BY = BIG
barrel_low, barrel_high = ring(0.29, 8, F, BX, BY), ring(0.34, 8, F + 0.42, BX, BY)
for i in range(8):
    j = (i + 1) % 8
    bench.poly([barrel_low[i], barrel_low[j], barrel_high[j], barrel_high[i]], 'ar_cn_wood', [(i / 3, 0.5), ((i + 1) / 3, 0.5), ((i + 1) / 3, 0), (i / 3, 0)],
               (barrel_low[i] + barrel_low[j]) / 2 - (BX, BY, F), (190, 170, 150))
    for z in (0.07, 0.34):
        k = 0.29 + 0.05 * z / 0.42 + 0.005
        a, b = ring(k, 8, F + z, BX, BY)[i], ring(k, 8, F + z, BX, BY)[j]
        bench.cell([a, b, b + (0, 0, 0.035), a + (0, 0, 0.035)], 'tin', [(0, 1), (1, 1), (1, 0), (0, 0)], (a + b) / 2 - (BX, BY, F + z),
                   (110, 100, 92))
bench.cell([q - (0, 0, 0.02) for q in barrel_high], 'soil', [(0.5 + 0.5 * math.cos(i * math.pi / 4), 0.5 + 0.5 * math.sin(i * math.pi / 4))
                                                          for i in range(8)], UP)
bench.solid_box((BX - 0.32, BY - 0.32, F), (BX + 0.32, BY + 0.32, F + 0.42))
bench.solid_box((BX - 0.14, BY - 0.14, F + 0.42), (BX + 0.14, BY + 0.14, C))


def trunk(mesh, z0, z1, stops):
    """The trunk between two heights, open at both ends."""
    def star(z):
        return [np.array((BX + 0.155 * (1 if i % 2 == 0 else 0.72) * math.cos(math.pi * i / 6),
                          BY + 0.155 * (1 if i % 2 == 0 else 0.72) * math.sin(math.pi * i / 6), z)) for i in range(12)]
    zs = np.linspace(z0, z1, stops)
    for a, b in zip(zs, zs[1:]):
        low, high = star(a), star(b)
        for i in range(12):
            j = (i + 1) % 12
            mesh.cell([low[i], low[j], high[j], high[i]], 'ribs', [(i / 12, 1), ((i + 1) / 12, 1), ((i + 1) / 12, 0), (i / 12, 0)],
                      (low[i] + low[j]) / 2 - (BX, BY, a), (232, 240, 214))
    mesh.cell(star(z1)[::2], 'ribs', [(0.5, 0.5)] * 6, UP, (232, 240, 214))


trunk(bench, F + 0.40, C, 6)
for side, low, high in ((-1, -0.2, 0.62), (1, 0.28, 0.45)):
    elbow = (BX + side * 0.30, BY - 0.04, low + 0.08)
    bench.rod((BX + side * 0.08, BY, low), elbow, 0.07, 'ribs', sides=6, caps=True)
    column(bench, elbow[0], elbow[1], elbow[2] - 0.04, 0.085, high, 'ribs', (232, 240, 214), arm=True)
flower(bench, BX - 0.30, BY - 0.04, 0.50, 0.06, 'white')

# ---- the grafting bench at the east wall
GB = (4.24, -0.55, X1, 1.15)
TOP = F + 0.76
bench.box((GB[0], GB[1], TOP - 0.05), (GB[2], GB[3], TOP), 'ar_cn_wood', (236, 224, 206), rate=1.2)
for x, y in ((GB[0] + 0.03, GB[1] + 0.03), (GB[0] + 0.03, GB[3] - 0.09), (GB[2] - 0.07, GB[1] + 0.03), (GB[2] - 0.07, GB[3] - 0.09)):
    bench.box((x, y, F), (x + 0.055, y + 0.055, TOP - 0.05), 'ar_cn_wood', faces='xXyY', rate=1.2)
bench.solid_box((GB[0], GB[1], F), (GB[2], GB[3], TOP))
# thick gloves: a cuff, a palm, three fingers and a thumb
HIDE = (255, 226, 160)
for x, y, turn in ((4.36, -0.36, 1), (4.56, -0.20, -1)):
    bench.box((x - 0.08, y - 0.075, TOP), (x, y + 0.075, TOP + 0.05), 'leather', (150, 190, 215), faces='xXyYZ')
    bench.box((x, y - 0.065, TOP), (x + 0.11, y + 0.065, TOP + 0.04), 'leather', HIDE, faces='XyYZ')
    for k, long in ((-1, 0.075), (0, 0.095), (1, 0.085)):
        bench.box((x + 0.11, y + 0.045 * k - 0.018, TOP), (x + 0.11 + long, y + 0.045 * k + 0.018, TOP + 0.03), 'leather', HIDE, faces='XyYZ')
    bench.rod((x + 0.03, y + 0.06 * turn, TOP + 0.02), (x + 0.11, y + 0.12 * turn, TOP + 0.02), 0.024, 'leather', HIDE, caps=True)
# tongs, a knife with a wooden handle and a ball of thread
for dy in (-0.035, 0.035):
    bench.rod((4.36, 0.76 + dy, TOP + 0.012), (4.66, 0.76, TOP + 0.014), 0.009, 'tin')
    bench.rod((4.36, 0.76 + dy, TOP + 0.012), (4.31, 0.76 + dy * 1.6, TOP + 0.012), 0.011, 'leather')
bench.box((4.34, 0.58, TOP), (4.45, 0.605, TOP + 0.02), 'leather', faces='xXyYZ')
bench.box((4.45, 0.585, TOP + 0.006), (4.57, 0.60, TOP + 0.012), 'tin', faces='XyYZ')
round_cactus(small, 4.70, 0.55, TOP, 0.035, 6, 'burlap', (250, 244, 224), ((0.7, 0.0), (1.0, 0.6), (0.7, 1.3)), 1.5)
# a graft that is healing: a red ball on a green stem, held with thread
pot(small, 4.62, 0.98, TOP, 0.07, 0.10)
column(small, 4.62, 0.98, TOP + 0.094, 0.03, 0.09, 'ribs', (255, 255, 255))
round_cactus(small, 4.62, 0.98, TOP + 0.19, 0.04, 6, 'red', (255, 255, 255))
small.box((4.586, 0.946, TOP + 0.182), (4.654, 1.014, TOP + 0.19), 'paint', faces='xXyY')
for k, (x, y) in enumerate(((4.74, -0.02), (4.72, 0.18), (4.55, 0.2))):
    grow(small, x, y, TOP, ('ball', 'column', 'thimble')[k], 0.05 if k < 2 else 0.038)

# on the wall above the bench: a board for the jar of spines, with its list, and the long tongs on two nails
bench.box((X1 - 0.17, 0.24, F + 1.30), (X1, 0.86, F + 1.33), 'ar_cn_wood', faces='xyYzZ', rate=2)
bench.sign('spines', (X1 - 0.006, -0.16, F + 1.42), (-1, 0, 0), 0.52, 0.21)
for dy in (-0.03, 0.03):
    bench.rod((X1 - 0.02, 1.25 + dy, F + 1.55), (X1 - 0.02, 1.25 + dy * 3, F + 1.05), 0.012, 'tin', (110, 112, 115))
    bench.rod((X1 - 0.02, 1.25 + dy * 2.4, F + 1.17), (X1 - 0.02, 1.25 + dy * 3.3, F + 1.01), 0.018, 'leather', (255, 190, 120), caps=True)
bench.box((X1 - 0.05, 1.22, F + 1.54), (X1, 1.28, F + 1.58), 'tin', (90, 90, 90), faces='xyYzZ')
JAR = (X1 - 0.09, 0.45, F + 1.33)
bench.sign('jar', (JAR[0] - 0.077, JAR[1], JAR[2] + 0.11), (-1, 0, 0), 0.13, 0.05)
lid = ring(0.077, 8, JAR[2] + 0.20, JAR[0], JAR[1])
for n, dz in ((UP, 0.025), (-UP, 0.0)):
    bench.cell([q + (0, 0, dz) for q in lid], 'tin', [(0.5 + 0.5 * math.cos(i * math.pi / 4), 0.5 + 0.5 * math.sin(i * math.pi / 4)) for i in range(8)], n)
for a, b in zip(lid, lid[1:] + lid[:1]):
    bench.cell([a, b, b + (0, 0, 0.025), a + (0, 0, 0.025)], 'tin', [(0, 1), (1, 1), (1, 0.7), (0, 0.7)], (a + b) / 2 - (*JAR[:2], a[2]))
for _ in range(46):
    a = np.array((JAR[0] + RNG.uniform(-0.04, 0.04), JAR[1] + RNG.uniform(-0.04, 0.04), JAR[2] + RNG.uniform(0.005, 0.05)))
    d = RNG.normal(0, 1, 3) * (1, 1, 0.6)
    b = a + d / np.linalg.norm(d) * 0.05
    b[2] = max(b[2], JAR[2] + 0.003)
    side = np.cross(b - a, UP) * 0.09
    for q, n in (([a - side, b, a + side], UP), ([a - side, b, a + side], -UP)):
        small.cell(q, 'white', [(0, 1), (0.5, 0), (1, 1)], n, (130, 92, 50))

# ---- the west end: her table under the window, sacks of sand, watering cans, the calendar and the chart
TX, TY = X0 + 0.24, -0.2


def table(x, y, half, height):
    bench.box((x - half, y - half, F + height - 0.035), (x + half, y + half, F + height), 'ar_cn_wood', (220, 200, 180), rate=1.4)
    for dx in (-1, 1):
        for dy in (-1, 1):
            a = np.array((x + dx * (half - 0.05), y + dy * (half - 0.05), F))
            bench.box(a - (0.022, 0.022, 0), a + (0.022, 0.022, height - 0.035), 'ar_cn_wood', faces='xXyY', rate=1.4)
    bench.solid_box((x - half, y - half, F), (x + half, y + half, F + height))


def chair(x, y, look, tint):
    """A painted wooden chair. look: the direction of the person who sits on it."""
    f = np.array((*look, 0.0))
    s = np.array((-f[1], f[0], 0.0))
    at = np.array((x, y, F))

    def block(side, ahead, low, side_w, ahead_w, high):
        c = at + s * side + f * ahead
        half = abs(s) * side_w / 2 + abs(f) * ahead_w / 2
        bench.box(c - half + UP * low, c + half + UP * high, 'paint', tint)
    block(0, 0, 0.41, 0.42, 0.40, 0.45)
    for side in (-0.18, 0.18):
        block(side, 0.17, 0, 0.04, 0.04, 0.41)
        block(side, -0.18, 0, 0.04, 0.04, 0.92)
    for low, high in ((0.62, 0.70), (0.80, 0.90)):
        block(0, -0.18, low, 0.32, 0.025, high)
    half = abs(s) * 0.21 + abs(f) * 0.20
    bench.solid_box(at - half, at + half + UP * 0.45)


table(TX, TY, 0.22, 0.72)
CHAIR = (TX + 0.84, TY)
chair(*CHAIR, (-1, 0), (96, 150, 168))
STOOL = (GB[0] - 0.42, -0.05)
chair(*STOOL, (1, 0), (168, 58, 40))


def vessel(x, y, z, r0, r1, h, level_, name, tint, filling, sides=8, filling_tint=(255, 255, 255), spread=0.5):
    """An open can or mug with an inner side, a bottom and something in it."""
    low, high = ring(r0, sides, z, x, y), ring(r1, sides, z + h, x, y)
    for i in range(sides):
        j = (i + 1) % sides
        out = (low[i] + low[j]) / 2 - (x, y, z)
        q = [low[i], low[j], high[j], high[i]]
        uv = [(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)]
        small.cell(q, name, uv, out, tint)
        small.cell(q, name, uv, -out, tuple(int(c * 0.6) for c in tint))
    surface = ring(r0 + (r1 - r0) * level_ / h, sides, z + level_, x, y)
    small.cell(surface, filling, [(0.5 + spread * math.cos(2 * math.pi * i / sides), 0.5 + spread * math.sin(2 * math.pi * i / sides))
                                  for i in range(sides)], UP, filling_tint)


def can(x, y, z, turn, tint):
    """A watering can with hardly any water in it."""
    vessel(x, y, z, 0.11, 0.105, 0.23, 0.025, 'tin', tint, 'water')
    d = np.array((math.cos(turn), math.sin(turn), 0))
    base = np.array((x, y, z))
    small.rod(base + d * 0.10 + UP * 0.05, base + d * 0.36 + UP * 0.27, 0.026, 'tin', tint, 6, end=0.016)
    small.rod(base + d * 0.355 + UP * 0.266, base + d * 0.40 + UP * 0.30, 0.018, 'tin', tint, 8, end=0.05, caps=True)
    a, b = base - d * 0.105 + UP * 0.05, base - d * 0.105 + UP * 0.20
    for s, e in ((b, b - d * 0.09), (b - d * 0.09, a - d * 0.09), (a - d * 0.09, a), (base - d * 0.09 + UP * 0.23, base + d * 0.02 + UP * 0.32),
                 (base + d * 0.02 + UP * 0.32, base + d * 0.09 + UP * 0.23)):
        small.rod(s, e, 0.011, 'tin', tint)


can(TX + 0.02, 0.55, F, -1.2, (255, 255, 255))
can(TX + 0.36, 0.80, F, 2.0, (120, 170, 140))
bench.solid_box((X0, 0.40, F), (TX + 0.48, 0.95, F + 0.3))
# her mug and a pot of coffee
vessel(TX + 0.13, TY + 0.10, F + 0.72, 0.038, 0.042, 0.095, 0.075, 'paint', (240, 236, 224), 'leather', filling_tint=(96, 70, 60), spread=0.2)
small.rod((TX + 0.13, TY + 0.142, F + 0.745), (TX + 0.13, TY + 0.172, F + 0.765), 0.007, 'paint')
small.rod((TX + 0.13, TY + 0.172, F + 0.765), (TX + 0.13, TY + 0.142, F + 0.79), 0.007, 'paint')
POT = (TX - 0.10, TY - 0.12, F + 0.72)
ENAMEL = (70, 96, 150)
low, mid, neck = ring(0.07, 8, POT[2], *POT[:2]), ring(0.06, 8, POT[2] + 0.13, *POT[:2]), ring(0.045, 8, POT[2] + 0.17, *POT[:2])
for r0, r1 in ((low, mid), (mid, neck)):
    for i in range(8):
        j = (i + 1) % 8
        small.cell([r0[i], r0[j], r1[j], r1[i]], 'white', [(0.1, 0.2), (0.2, 0.2), (0.2, 0.1), (0.1, 0.1)], (r0[i] + r0[j]) / 2 - (*POT[:2], r0[i][2]), ENAMEL)
small.cell(neck, 'tin', [(0.5, 0.5)] * 8, UP)
small.rod((*POT[:2], POT[2] + 0.17), (*POT[:2], POT[2] + 0.20), 0.012, 'leather', caps=True)
small.rod((POT[0] + 0.055, POT[1], POT[2] + 0.05), (POT[0] + 0.13, POT[1], POT[2] + 0.16), 0.016, 'white', ENAMEL, end=0.008, caps=True)
for s_, e_ in (((-0.05, 0.14), (-0.11, 0.13)), ((-0.11, 0.13), (-0.11, 0.05)), ((-0.11, 0.05), (-0.065, 0.03))):
    small.rod((POT[0] + s_[0], POT[1], POT[2] + s_[1]), (POT[0] + e_[0], POT[1], POT[2] + e_[1]), 0.009, 'white', (40, 40, 48))


def sack(x, y, z, w, d, h, open_=False, printed=False):
    """A sack of sand: its sides bulge, and it is narrower at the ends. With printed, the upper part of the side at -y has the print."""
    shape = lambda k, z_: [np.array((x + sx * w / 2 * k, y + sy * d / 2 * k, z_)) for sx, sy in
                           ((1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6), (-1, -0.6), (-0.7, -1), (0.7, -1), (1, -0.6))]
    rings = [shape(0.82, z), shape(1.0, z + h * 0.45), shape(0.78 if open_ else 0.88, z + h)]
    for band, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(8):
            j = (i + 1) % 8
            if printed and band == 1 and i == 5:
                x0, y0, x1, y1 = (v / 1024 for v in SIGNS['sand'])
                bench.poly([low[i], low[j], high[j], high[i]], 'ar_cn_signs', [(x0, y1), (x1, y1), (x1, y0), (x0, y0)],
                           (low[i] + low[j]) / 2 - (x, y, z))
                continue
            bench.cell([low[i], low[j], high[j], high[i]], 'burlap', [(0, 1), (1, 1), (1, 0), (0, 0)], (low[i] + low[j]) / 2 - (x, y, z))
    top = [q - (0, 0, 0.02 if open_ else 0) for q in rings[-1]]
    bench.cell(top, 'soil' if open_ else 'burlap', [(0.5 + 0.5 * math.cos(i * math.pi / 4), 0.5 + 0.5 * math.sin(i * math.pi / 4)) for i in range(8)],
               UP, (255, 244, 214))
    if open_:
        for i in range(8):
            a, b = top[i], top[(i + 1) % 8]
            bench.cell([a, b, (x, y, z + h + 0.05)], 'soil', [(0, 1), (1, 1), (0.5, 0)], (a + b) / 2 - (x, y, z), (255, 244, 214))


sack(X0 + 0.28, 1.58, F, 0.50, 0.62, 0.26)
sack(X0 + 0.30, 1.55, F + 0.25, 0.46, 0.58, 0.23, printed=True)
sack(X0 + 0.84, 1.62, F, 0.42, 0.42, 0.42, True)
bench.solid_box((X0, 1.2, F), (X0 + 1.1, Y1, F + 0.5))
small.rod((X0 + 0.90, 1.55, F + 0.44), (X0 + 0.98, 1.45, F + 0.62), 0.016, 'leather')  # the scoop in the open sack

bench.sign('rain', (X0 + 0.008, 1.45, F + 1.66), (1, 0, 0), 0.90, 0.54)
bench.sign('calendar', (X0 + 0.008, -1.45, F + 1.52), (1, 0, 0), 0.64, 0.85)
bench.box((X0, -1.47, F + 1.945), (X0 + 0.02, -1.43, F + 1.965), 'tin', faces='XyYzZ')

# spare pots stacked by the door, and large cacti on the floor
for x, y, n in ((4.62, -1.66, 5), (4.34, -1.72, 3)):
    for k in range(n):
        pot(small, x, y, F + k * 0.055, 0.095, 0.11)
grow(small, 4.62, -1.25, F, 'branch', 0.16, 'yellow')
grow(small, 4.55, 1.62, F, 'column', 0.17)
grow(small, -3.95, -1.62, F, 'branch', 0.17, 'red')
grow(small, -4.45, -1.55, F, 'paddle', 0.17)
for x, y in ((4.62, -1.25), (4.55, 1.62), (-3.95, -1.62), (-4.45, -1.55)):
    bench.solid_box((x - 0.17, y - 0.17, F), (x + 0.17, y + 0.17, F + 0.8))
bench.solid_box((4.2, Y0, F), (X1, -1.55, F + 0.4))

# one bare bulb over each end, for the evening
for x in (-3.2, 3.2):
    bench.rod((x, 0, C), (x, 0, C - 0.28), 0.006, 'tin', (90, 90, 90))
    bench.cell(ring(0.16, 8, C - 0.30, x, 0), 'tin', [(0.5 + 0.5 * math.cos(i * math.pi / 4), 0.5 + 0.5 * math.sin(i * math.pi / 4))
                                                    for i in range(8)], -UP, (255, 236, 170))
    for a, b in zip(ring(0.16, 8, C - 0.30, x, 0), ring(0.16, 8, C - 0.30, x, 0)[1:] + ring(0.16, 8, C - 0.30, x, 0)[:1]):
        bench.cell([a, b, (x, 0, C - 0.22)], 'tin', [(0, 1), (1, 1), (0.5, 0)], (a + b) / 2 - (x, 0, C - 0.34), (120, 140, 110))

# ---- outside: the trunk above the roof with its collar, the name of the trade and the rain gauge
collar(outside, TAR + 0.008, 1)
base = ring(0.22, 8, TAR + 0.008, *BIG, math.pi / 8)
neck = ring(0.165, 8, ROOF + 0.13, *BIG, math.pi / 8)
for i in range(8):
    j = (i + 1) % 8
    outside.cell([base[i], base[j], neck[j], neck[i]], 'tin', [(0, 1), (1, 1), (1, 0), (0, 0)], (base[i] + base[j]) / 2 - (*BIG, TAR))
trunk(outside, C, ROOF + 0.45, 3)
column(outside, BX, BY, ROOF + 0.45, 0.155, 0.18, 'ribs', (232, 240, 214))
flower(outside, BX + 0.03, BY, ROOF + 0.71, 0.09, 'pink')
flower(outside, BX - 0.09, BY + 0.05, ROOF + 0.66, 0.06, 'white')
# The board beside the door, and the one under the logo of the company that sold her the cabin.
for name, x, z, w, h in (('sale', -3.3, -0.78, 1.5, 0.375), ('open', 4.45, -0.02, 0.92, 0.23)):
    outside.box((x - w / 2 - 0.03, -2.115, z - h / 2 - 0.03), (x + w / 2 + 0.03, -2.085, z + h / 2 + 0.03), 'ar_cn_wood', faces='xXyzZ', rate=1.5)
    outside.sign(name, (x, -2.117, z), (0, -1, 0), w, h)
# the rain gauge on a bracket beside the front window: a glass with marks
GX, GY = 0.92, -2.14
outside.box((GX - 0.045, -2.19, -0.30), (GX + 0.045, -2.06, -0.27), 'tin')
vessel_low, vessel_high = ring(0.035, 6, -0.27, GX, GY), ring(0.045, 6, 0.12, GX, GY)
for i in range(6):
    j = (i + 1) % 6
    out = (vessel_low[i] + vessel_low[j]) / 2 - (GX, GY, -0.27)
    outside.cell([vessel_low[i], vessel_low[j], vessel_high[j], vessel_high[i]], 'white', [(0, 0.1), (0.1, 0.1), (0.1, 0), (0, 0)], out, (190, 214, 224))
    outside.cell([vessel_low[i], vessel_low[j], vessel_high[j], vessel_high[i]], 'white', [(0, 0.1), (0.1, 0.1), (0.1, 0), (0, 0)], -out, (150, 180, 190))
outside.cell(vessel_low, 'soil', [(0.5, 0.5)] * 6, UP)
for z in np.arange(-0.22, 0.1, 0.06):
    outside.box((GX - 0.02, GY - 0.049, z), (GX + 0.02, GY - 0.045, z + 0.006), 'soil', (60, 50, 40), faces='y')

room.make('ar_cactus_room')
bench.make('ar_cactus_tables')
small.make('ar_cactus_pots')
outside.make('ar_cactus_outside').outside = True

# the glass of the roof light
m = Mesh()
glass_quad = [(-SKY, -SKY, 1.48), (SKY, -SKY, 1.48), (SKY, SKY, 1.48), (-SKY, SKY, 1.48)]
for n in (UP, -UP):
    m.cell(glass_quad, 'water', [(0.1, 0.9), (0.9, 0.9), (0.9, 0.1), (0.1, 0.1)], n)
m.collide(np.array(glass_quad))
m.collide(np.array(glass_quad[::-1]))
for a, b in zip(ring(0.072, 8, JAR[2] + 0.001, *JAR[:2]), ring(0.072, 8, JAR[2] + 0.001, *JAR[:2])[1:] + ring(0.072, 8, JAR[2] + 0.001, *JAR[:2])[:1]):
    for n in (1, -1):
        m.cell([a, b, b + (0, 0, 0.2), a + (0, 0, 0.2)], 'water', [(0.2, 0.9), (0.8, 0.9), (0.8, 0.5), (0.2, 0.5)], n * ((a + b) / 2 - (*JAR[:2], a[2])))
glass_part = m.part()[0]
glass_part.materials = [dff.material('', (170, 205, 215, 45))]
roof_glass = p.make([glass_part], (0, 0, 0), m.solid, name='ar_cactus_skylight')
roof_glass.flags = 0x4

# ---- the doors: the front door opens both ways
p.door('steel', (DOOR[0] - 0.03, -1.99, F), 0, (-95, 95))

# ---- the cabin itself: the openings in its walls and roof. It gets its own number.
holes = [((FRAME[0], -2.3, F - 0.001), (FRAME[1], -1.85, FRAME[2])), ((-SKY, -SKY, 1.2), (SKY, SKY, 1.8)),
         ((BIG_HOLE[0], BIG_HOLE[1], 1.2), (BIG_HOLE[2], BIG_HOLE[3], 1.8))]
for side, s, e, outer in WINDOWS:
    if side == 'west':
        holes.append(((-5.1, s, SILL), (-4.8, e, HEAD)))
    else:
        near, far = sorted((outer - 0.12 * np.sign(outer) * 2, outer + 0.12 * np.sign(outer)))
        holes.append(((s, near, SILL), (e, far, HEAD)))
parts = []
for q in building.parts:
    for low, high in [((X0, Y0, F - 0.3), (X1, Y1, C + 0.04))] + holes:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in [((X0, Y0, F - 0.3), (X1, Y1, C + 0.04))] + holes:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_cactus_cabin')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))


def turned_box(x0, y0, x1, y1):
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + F - 0.2,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + C + 0.2)


p.ini = '''[Indoor.CactusHouse]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1
''' % (turned_box(X0, Y0, X1, Y1), ANGLE % 180)

# ---- the two people. She lives by her cacti. He comes to look, and to hear nothing for an hour.
h = life.Home(p)
for name, x, y, z in (('street', 3.35, -4.6, GROUND), ('door', 3.35, -2.7, GROUND), ('inside', 3.35, -1.0, F), ('east', 3.0, -0.2, F),
                      ('east back', 1.6, 0.74, F), ('east front', 1.6, -0.98, F),
                      ('back shy', -1.9, 0.74, F), ('back bites', 0.2, 0.74, F), ('front sulks', -2.3, -0.98, F), ('front new', 0.6, -0.98, F),
                      ('west back', -3.15, 0.74, F), ('west front', -3.15, -0.98, F), ('by her chair', -4.2, -1.0, F), ('at the bench', 3.9, 0.7, F),
                      ('by the barrel', 2.6, 0.62, F)):
    h.point(name, x, y, z)
h.link('street', 'door', 'inside', 'east', 'east back', 'back bites', 'back shy', 'west back', 'west front', 'by her chair')
h.link('east', 'east front', 'front new', 'front sulks', 'west front')
h.link('east back', 'east front')
h.link('east back', 'at the bench')
h.link('east', 'by the barrel')
h.spot('coffee', 'by her chair', CHAIR, (-1, 0), 'at_table', F, up=0.08)
h.spot('graft', 'at the bench', (3.93, 0.72), (1, 0), 'wash', F)
h.spot('to the shy', 'back shy', (-1.9, 0.74), (0, 1), 'talk', F)
h.spot('to the old', 'front new', (-0.4, -0.95), (0, 1), 'talk', F)
h.spot('to the big one', 'by the barrel', (2.45, 0.80), (-0.45, 0.9), 'talk', F)
h.spot('looks at biters', 'back bites', (0.35, 0.74), (0, 1), 'look', F)
h.spot('looks at sulkers', 'front sulks', (-2.3, -0.98), (0, -1), 'look', F)
h.away(11.0, -5.5, GROUND)
h.away(-9.0, -6.0, GROUND)
h.person(129, 'woman', {6: 'coffee', 7: 'to the shy', 9: 'graft', 12: 'coffee', 13: 'to the old', 15: 'graft', 18: 'to the big one', 19: 'coffee',
                        21: 'out'})
h.person(32, 'man', {10: 'looks at biters', 11: 'looks at sulkers', 12: 'out', 16: 'looks at sulkers', 17: 'looks at biters', 18: 'out'})

# ---- what must work
p.explain('seats: new at (-3.78, -0.20) looks at a wall', 'her own chair at her own table, under the window that she looks out of')
p.explain('slit: the wall is open near (324.54, 848.24', 'a line one pixel high where the cut of the roof holes leaves a seam in the roof of the cabin, seen almost level')
p.street = p.world((3.35, -4.6, GROUND + 0.05))[0]
p.opening((DOOR[0], -2.06, F), (DOOR[1], Y0, DOOR_TOP), 1)
p.opening((-SKY, -SKY, C), (SKY, SKY, TAR + 0.01), 2)
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the door': spot(3.35, -1.1), 'back aisle': spot(-1.9, 0.74), 'front aisle': spot(-1.9, -0.98), 'west end': spot(-3.3, 0.1),
           'the bench': spot(3.6, 0.7), 'the big cactus': spot(2.5, 0.7), 'the plastic one': spot(-3.15, 0.9)}
eye = lambda x, y: p.world((x, y, F + 1.62))[0]
EYES = [eye(*q) for q in ((3.3, -1.1), (3.2, 0.3), (1.5, 0.74), (-1.0, 0.74), (-3.2, 0.3), (-1.9, -0.98), (0.8, -0.98), (-4.0, -0.9))]


def shot(eye_at, target, fov=80, size=(1600, 1000), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at,
                         textures={'ar_cn_signs': 1024, 'ar_cn_kit': 512, None: 256})


VIEWS = {
    'door': ((3.6, -0.9, 0.25), (-1.0, 0.5, -0.75), 90),
    'back': ((1.9, 0.75, 0.3), (-3.0, 0.9, -0.8), 80),
    'front': ((2.6, -0.95, 0.3), (-3.0, -1.05, -0.8), 80),
    'west': ((-2.95, -0.85, 0.35), (-4.9, 0.55, -0.45), 90),
    'sacks': ((-3.2, 0.2, 0.4), (-4.9, 1.6, -0.7), 70),
    'mug': ((-4.2, -0.35, -0.3), (-4.5, -0.08, -0.65), 40),
    'sack': ((-4.35, 0.3, -0.45), (-4.6, 1.4, -1.0), 55),
    'bench': ((2.9, -0.35, 0.3), (4.8, 0.4, -0.6), 80),
    'big': ((0.5, -0.9, 0.35), (2.4, 1.5, 0.1), 80),
    'flowers': ((3.3, 0.35, 0.3), (3.4, 1.9, -0.8), 70),
    'plastic': ((-3.0, 0.75, -0.15), (-3.3, 1.5, -0.85), 60),
    'jar': ((4.0, 0.2, 0.2), (4.88, 0.2, -0.05), 60),
    'calendar': ((-4.0, -1.0, 0.15), (-4.9, -1.42, 0.1), 60),
    'roof': ((-0.3, -1.0, -0.2), (0.2, 0.3, 1.5), 90),
    'out_front': ((5.0, -9.0, 1.2), (0.6, -1.0, -0.2), 72),
    'out_west': ((-9.0, -5.0, 1.0), (-2.0, 0.0, 0.0), 60),
    'out_back': ((-2.0, 8.0, 2.4), (0.8, 0.0, 0.2), 65),
    'out_roof': ((7.0, -4.0, 4.6), (1.0, 0.5, 0.8), 55),
}

if __name__ == '__main__':
    if 'views' in sys.argv:
        os.makedirs(os.path.join(OUT, 'views'), exist_ok=True)
        for name in [a for a in sys.argv[2:]] or VIEWS:
            if name == 'plan':
                import swings
                image = scene.picture(p.things(), p.world((0, -0.01, 12.0))[0], p.world((0, 0, -1))[0], (1600, 1000), 52, swings=p,
                                      cut=building.position[2] + 1.0, textures=256)
                image.save(os.path.join(OUT, 'plan.png'))
                continue
            shot(*VIEWS[name]).save(os.path.join(OUT, 'views', name + '.png'))
        if not sys.argv[2:]:
            progress = Image.new('RGB', (1600, 900))
            for i, name in enumerate(('door', 'big', 'west', 'out_front')):
                view = Image.open(os.path.join(OUT, 'views', name + '.png')).resize((800, 500)).crop((0, 25, 800, 475))
                progress.paste(view, ((i % 2) * 800, (i // 2) * 450))
            progress.save(os.path.join(OUT, 'progress.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
