"""The white barn on a hill in Flint County (model cw2_weebarn1_01), as the workshop of a woman who makes scarecrows for the farms of
the county. The old ones come back to her when their field is sold.

The barn of the game is an empty shell: walls with inner faces, a shingle roof, and a wide gateway in each long side. We keep the south
gateway open with its two sliding doors pushed aside, and close the north one with a plank wall that has a window and a small door.
Everything inside is ours. All positions are (x, y, z) in the frame of the barn: x to the east, y to the north. The barn leans 3 degrees
with its hill, and so does all of this.

In the north-west corner, behind the coats on the line, one of them sits at a table with a cup before him. He wears her husband's coat,
and he is the only one without a tag."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import flat
import life
import scene
import sets
import txd
from place import Place

p = Place('ScarecrowBarn', 'cw2_weebarn1_01', (-390.2, -1149.8), 100960)
barn = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'ScarecrowBarn')
W = lambda *q: p.world(q)[0]

F = 0.37                                               # our floor: the land under the barn rises to 0.33
X0, X1, Y0, Y1 = -5.62, 5.59, -4.28, 4.32              # inner faces of the barn walls
GATE = (-0.62, 3.80)                                   # both gateways, along x
HEAD = 3.27                                            # and their height
NORTH_DOOR = (-0.45, 0.44)
WINDOW = (2.35, 2.0, 0.95, 1.2)                        # in the north wall: middle x, width, sill, height
BEAM = 3.42
rng = random.Random(7)

for name, archive in (('des_woodslats2', 'cuntwbt'), ('des_greyslats', 'cuntwbt'), ('des_ghotwood1', 'cuntwbt')):
    p.texture(name, like=(archive, name))
p.texture('hay', like=('cuntwf', 'hay'))


def font(name, size):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)



# ---------------------------------------------------------------------------------------------- the light inside the barn
# The inner sides of its walls are nearly black by day and glow almost white at night in the game. We give them, and the underside of
# the roof, an even warm light. Nothing that people see from outside changes.
lit = []
for q in barn.parts:
    day, night = q.day.copy(), q.night.copy()
    for m, material in enumerate(q.materials):
        here = np.unique(q.t[q.mat == m])
        inner = here[(np.abs(q.v[here, 0]) < 5.8) & (np.abs(q.v[here, 1]) < 4.34)]
        if material['texture'] == 'des_woodslats2':
            day[inner, :3], night[inner, :3] = (118, 110, 96), (74, 58, 40)
        elif material['texture'] == 'des_ghotwood1':
            day[inner, :3], night[inner, :3] = (82, 76, 66), (46, 37, 28)
    q = q.keep(np.arange(len(q.t)))
    q.day, q.night = day, night
    lit.append(q)


# ---------------------------------------------------------------------------------------------- the cloth of the scarecrows
# One sheet of 8 x 4 swatches for every scarecrow, coat and hat.
CELL = 128
NAMES = ('red', 'blue', 'denim', 'black', 'tan', 'white', 'flower', 'cord',
         'burlap', 'straw', 'kind', 'strict', 'surprised', 'sleepy', 'felt', 'brass',
         'weave', 'ribbon', 'wood', 'coal', 'petal', 'twig', 'egg', 'button',
         'brown', 'olive', 'rose', 'mustard', 'purple', 'iron', 'rope', 'cream')


def cloth(base, seed, checks=None, stripes=None, dots=None, noise=12):
    g = np.random.default_rng(seed)
    a = np.ones((CELL, CELL, 3)) * np.array(base, float)
    if checks:                                         # a plaid: two darker bands each way, and a thin light thread
        colour, step = checks
        for k in range(0, CELL, step):
            a[k:k + step // 3] = a[k:k + step // 3] * 0.45 + np.array(colour) * 0.55
            a[:, k:k + step // 3] = a[:, k:k + step // 3] * 0.45 + np.array(colour) * 0.55
            a[k + step * 2 // 3:k + step * 2 // 3 + 2] = (215, 205, 180)
            a[:, k + step * 2 // 3:k + step * 2 // 3 + 2] = (215, 205, 180)
    if stripes:
        colour, step = stripes
        for k in range(0, CELL, step):
            a[:, k:k + 2] = colour
    if dots:
        for _ in range(60):
            x, y = g.integers(4, CELL - 4, 2)
            a[y - 3:y + 4, x - 1:x + 2] = dots
            a[y - 1:y + 2, x - 3:x + 4] = dots
    weave = g.normal(0, noise, (CELL, CELL, 1)) + 5 * np.sin(np.arange(CELL) * 1.6)[None, :, None]
    folds = 14 * np.sin(np.arange(CELL) * 0.11 + g.random() * 6)[None, :, None]
    return Image.fromarray(np.clip(a + weave + folds, 0, 255).astype(np.uint8))


def strands(base, seed, light, dark, count=520, spread=0.25):
    g = random.Random(seed)
    im = Image.new('RGB', (CELL, CELL), base)
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = g.uniform(-10, CELL + 10), g.uniform(-20, CELL + 10)
        a, n = math.pi / 2 + g.uniform(-spread, spread), g.uniform(14, 40)
        d.line((x, y, x + n * math.cos(a), y + n * math.sin(a)), fill=g.choice((light, dark, light)), width=g.choice((1, 2, 2)))
    return im


def sack(kind, seed):
    """A head: burlap with a face of black thread and buttons. The middle of the swatch is the nose."""
    im = cloth((170, 136, 88), seed, noise=20)
    d = ImageDraw.Draw(im)
    ink = (38, 28, 20)

    def button(x, y, r, colour=ink):
        d.ellipse((x - r, y - r, x + r, y + r), fill=colour, outline=(20, 14, 10), width=2)
        d.line((x - 3, y - 3, x + 3, y + 3), fill=(200, 188, 160), width=2)
        d.line((x - 3, y + 3, x + 3, y - 3), fill=(200, 188, 160), width=2)

    def stitches(points, width=4):
        d.line(points, fill=ink, width=width, joint='curve')
        for x, y in points[1:-1]:
            d.line((x, y - 6, x, y + 6), fill=ink, width=2)

    if kind == 'kind':
        button(43, 50, 10)
        button(85, 50, 10)
        stitches([(34, 82), (46, 94), (64, 99), (82, 94), (94, 82)])
        for x in (30, 98):
            d.ellipse((x - 9, 66, x + 9, 80), fill=(178, 100, 76))
    elif kind == 'strict':
        button(43, 54, 9)
        button(85, 54, 9)
        d.line((28, 34, 56, 44), fill=ink, width=6)
        d.line((100, 34, 72, 44), fill=ink, width=6)
        stitches([(38, 94), (51, 90), (64, 89), (77, 90), (90, 94)])
    elif kind == 'surprised':
        button(42, 46, 14, (60, 70, 110))
        button(86, 46, 14, (60, 70, 110))
        d.ellipse((52, 80, 76, 108), outline=ink, width=5)
    else:                                              # closed eyes of thread
        for x in (43, 85):
            d.line((x - 12, 52, x, 58), fill=ink, width=4)
            d.line((x, 58, x + 12, 52), fill=ink, width=4)
        stitches([(46, 90), (64, 94), (82, 90)])
    d.polygon([(64, 62), (57, 76), (71, 76)], fill=(150, 75, 45))
    return im


def doll_sheet():
    cells = {
        'red': cloth((150, 42, 36), 1, checks=((45, 20, 20), 32)), 'blue': cloth((62, 92, 138), 2, checks=((22, 30, 60), 32)),
        'denim': cloth((78, 104, 134), 3, stripes=((96, 122, 150), 9)), 'black': cloth((34, 33, 38), 4, noise=5),
        'tan': cloth((172, 146, 100), 5), 'white': cloth((214, 208, 192), 6, noise=7), 'flower': cloth((208, 176, 86), 7, dots=(168, 70, 62)),
        'cord': cloth((76, 104, 62), 8, stripes=((58, 82, 46), 7)), 'burlap': cloth((170, 136, 88), 9, noise=20),
        'straw': strands((150, 118, 52), 10, (232, 204, 112), (182, 146, 62)),
        'kind': sack('kind', 11), 'strict': sack('strict', 12), 'surprised': sack('surprised', 13), 'sleepy': sack('sleepy', 14),
        'felt': cloth((88, 66, 48), 15, noise=6), 'brass': cloth((204, 164, 66), 16, noise=4),
        'weave': strands((168, 136, 66), 17, (226, 198, 116), (128, 100, 48), 300, 1.6), 'ribbon': cloth((168, 40, 40), 18, noise=5),
        'wood': strands((112, 84, 58), 19, (138, 108, 76), (82, 60, 42), 300, 0.04), 'coal': cloth((22, 20, 20), 20, noise=4),
        'petal': cloth((236, 232, 222), 21, noise=5), 'twig': strands((76, 58, 40), 22, (130, 104, 70), (48, 36, 26), 400, 1.6),
        'egg': cloth((170, 205, 200), 23, dots=(110, 120, 100), noise=3), 'button': cloth((120, 70, 50), 24),
        'brown': cloth((100, 66, 44), 25), 'olive': cloth((112, 112, 70), 26, checks=((60, 56, 34), 42)), 'rose': cloth((186, 104, 110), 27),
        'mustard': cloth((184, 136, 46), 28), 'purple': cloth((104, 78, 120), 29, dots=(214, 204, 188)), 'iron': cloth((52, 52, 56), 30, noise=8),
        'rope': strands((150, 124, 82), 31, (190, 164, 112), (104, 84, 54), 500, 0.9), 'cream': cloth((204, 188, 150), 32, stripes=((150, 80, 60), 16)),
    }
    sheet = Image.new('RGB', (CELL * 8, CELL * 4))
    for i, name in enumerate(NAMES):
        sheet.paste(cells[name], ((i % 8) * CELL, (i // 8) * CELL))
    return sheet


p.texture('sc_cloth', doll_sheet(), plain=True)


def cell(name, u, v):
    """The texture point of (u, v), both 0 to 1, in one swatch. v goes down."""
    i = NAMES.index(name)
    return ((i % 8) + 0.02 + 0.96 * u) / 8, ((i // 8) + 0.02 + 0.96 * v) / 4


# ---------------------------------------------------------------------------------------------- the tags
# name, farm, service, the sack and the hand-written line under it
TAGS = [
    ('OLD ABNER', 'Fern Ridge', '11 harvests', 'Field sold. Came home.'),
    ('DOROTHY MAE', 'Blueberry Acres', '6 years', 'Very polite.'),
    ('STRINGBEAN', 'Hilltop Farm', '3 summers', 'Needs new knees.'),
    ('THE WIDOW FAY', 'Leafy Hollow', '8 years', 'Kept the hat.'),
    ('RUFUS', 'Beacon Hill', '14 years', 'Let him rest.'),
    ('PA TURNBULL', 'Flint Range', '12 years', 'Came as a family.'),
    ('MA TURNBULL', 'Flint Range', '12 years', 'Sits by Pa.'),
    ('JUNIE', 'Flint Range', '9 years', 'Sews her own patches.'),
    ('LITTLE PETE', 'Flint Range', '5 years', 'Loses a shoe.'),
    ('THE GROOM', 'Dillimore', '1 season', 'Bride\'s field was sold first.'),
    ('DEPUTY DUDLEY', 'Red County', '10 years', 'Never arrested one crow.'),
    ('OOMPAH OTTO', 'Palomino Creek', '7 years', 'Scared them off by looks.'),
    ('GIDEON', 'Hampton Barns', '1 season', 'Lost to the crows.'),
    ('HANK', 'Easter Basin allotments', '2 years', 'City work.'),
    ('NELL', 'Whetstone', '5 years', 'Hates the rain.'),
    ('COUSIN VIRGIL', 'Shady Creeks', '4 years', 'Smells of the still.'),
    ('MISS CLEMENTINE', 'Montgomery', '15 years', 'Retired with honours.'),
    ('SPROUT', 'Flint Intersection', '1 summer', 'Small field.'),
    ('BONNIE', 'Back o\' Beyond', '9 years', 'Likes it warm.'),
    ('MORTIMER', 'Flint Crossing', '17 years', 'Brought in today.'),
    ('HIGH HORACE', 'Mabry dairy', '6 years', 'Likes it up there.'),
]
TAG_W, TAG_H = 256, 170


def tag_sheet():
    sheet = Image.new('RGB', (1024, 1024), (206, 188, 146))
    d = ImageDraw.Draw(sheet)

    def line(x, y, words, face, size, fill):
        while d.textlength(words, font=font(face, size)) > TAG_W - 26:
            size -= 1
        d.text((x, y), words, font=font(face, size), fill=fill, anchor='mm')

    for i, (name, farm, service, note) in enumerate(TAGS):
        x, y = (i % 4) * TAG_W, (i // 4) * TAG_H
        d.rectangle((x + 3, y + 3, x + TAG_W - 4, y + TAG_H - 4), outline=(120, 92, 56), width=3)
        d.ellipse((x + 117, y + 9, x + 139, y + 31), fill=(70, 52, 34), outline=(150, 40, 34), width=4)
        line(x + 128, y + 52, name, 'courbd', 38, (40, 26, 16))
        line(x + 128, y + 86, farm, 'courbd', 29, (40, 26, 16))
        line(x + 128, y + 116, service, 'courbd', 28, (110, 36, 26))
        line(x + 128, y + 146, note, 'Inkfree', 27, (34, 40, 90))
    return sheet


p.texture('sc_tags', tag_sheet())

# ---------------------------------------------------------------------------------------------- everything from faces
solid_boxes = []                                       # filled as we place things


class Kit:
    """One of our models in the frame of the barn, with faces in the cloth sheet and others."""

    def __init__(self, label):
        self.s = sets.Set(p, label, (0, 0, 0), -90, 0)  # facing -90: the frame of the set is that of the barn
        self.m = self.s.mesh

    def quad(self, points, swatch, out=None, both=False, shade=1.0, uvs=None):
        q = np.asarray(points, float)
        n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
        n = n / (np.linalg.norm(n) + 1e-12)
        if out is not None and n @ np.asarray(out, float) < 0:
            n = -n
        if uvs is None:
            uvs = ((0, 1), (1, 1), (1, 0), (0, 0))[:len(q)] if len(q) <= 4 else [(0.5 + 0.5 * math.cos(2 * math.pi * k / len(q)),
                                                                              0.5 + 0.5 * math.sin(2 * math.pi * k / len(q))) for k in range(len(q))]
        uv = [cell(swatch, *t) for t in uvs]
        light = sets.UP if n[2] > 0.7 else sets.DOWN if n[2] < -0.7 else sets.FRONT if abs(n[1]) > 0.7 else sets.SIDE
        self.m.face(q, n, 'sc_cloth', uv=uv, light=light * shade)
        if both:
            self.m.face(q, -n, 'sc_cloth', uv=uv, light=light * shade * 0.9)

    def tube(self, a, b, ra, rb, swatch, sides=4, end=False, start=False, spin=0.0, both=False):
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = (b - a) / np.linalg.norm(b - a)
        u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        ring = [u * math.cos(t) + v * math.sin(t) for t in spin + np.arange(sides + 1) * 2 * math.pi / sides]
        for i, (p0, p1) in enumerate(zip(ring, ring[1:])):
            self.quad([a + p0 * ra, a + p1 * ra, b + p1 * rb, b + p0 * rb], swatch, out=p0 + p1, both=both)
        if end:
            self.quad([b + q * rb for q in ring[:-1]], swatch, out=axis)
        if start:
            self.quad([a + q * ra for q in ring[:-1]], swatch, out=-axis)

    def box(self, low, high, swatch, skip='', solid=False):
        (x0, y0, z0), (x1, y1, z1) = low, high
        faces = {'x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'X': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
                 'y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'Y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
                 'z': [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], 'Z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]}
        out = {'x': (-1, 0, 0), 'X': (1, 0, 0), 'y': (0, -1, 0), 'Y': (0, 1, 0), 'z': (0, 0, -1), 'Z': (0, 0, 1)}
        for k, q in faces.items():
            if k not in skip:
                self.quad(q, swatch, out=out[k])
        if solid:
            self.m.solid(low, high)

    def done(self):
        self.m.make()


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


class Figure:
    """A straw doll. at: the point on the floor under it. heading: where it looks, degrees, 0 is +x. Its own frame: x to its right,
    y forward, z up."""

    def __init__(self, k, at, heading):
        self.k, self.at = k, np.asarray(at, float)
        a = math.radians(heading)
        self.forward = np.array((math.cos(a), math.sin(a), 0.0))
        self.right = np.array((math.sin(a), -math.cos(a), 0.0))

    def __call__(self, x, y, z):
        return self.at + self.right * x + self.forward * y + np.array((0, 0, z))

    def dir(self, x, y, z):
        return self.right * x + self.forward * y + np.array((0, 0, z))

    def straw(self, where, way, length=0.13, width=0.05):
        """A tuft of straw that comes out of a sleeve, a trouser leg or a neck."""
        way = unit(way)
        u = unit(np.cross(way, (0.3, 0.2, 0.93)))
        v = np.cross(way, u)
        for i, side in enumerate((u, v, -u * 0.7 - v * 0.7)):
            tip = where + way * length * (1.0 - 0.18 * i) + side * width
            self.k.quad([where - np.cross(way, side) * 0.022, where + np.cross(way, side) * 0.022, tip], 'straw', both=True,
                        uvs=((0.2, 0), (0.5, 0), (0.35, 0.9)))

    def head(self, c, look, face, tilt=0.0, r=0.14):
        """A stuffed sack with a face, tied at the neck."""
        c = np.asarray(c, float)
        front = unit(look)
        side = unit(np.cross((0, 0, 1), front))
        up = unit(np.array((0, 0, 1.0)) + side * tilt)
        side = unit(side - up * (side @ up))
        front = np.cross(side, up)
        n = 8
        angle = [2 * math.pi * i / n for i in range(n + 1)]           # 0 is the front
        rings = [(-0.15, 0.065), (-0.075, r), (0.055, r * 1.02), (0.135, r * 0.66)]
        point = lambda a, h, rad: c + up * h + front * math.cos(a) * rad + side * math.sin(a) * rad * 0.92
        for i in range(n):
            a0, a1 = angle[i], angle[i + 1]
            faced = i in (6, 7, 0, 1)                   # the four sides of the front carry the face
            j = {6: 0, 7: 1, 0: 2, 1: 3}.get(i, 0)
            for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
                q = [point(a0, h0, r0), point(a1, h0, r0), point(a1, h1, r1), point(a0, h1, r1)]
                out = (q[0] + q[1] + q[2] + q[3]) / 4 - c
                if faced:
                    vs = [1 - (h + 0.15) / 0.285 for h in (h0, h0, h1, h1)]
                    self.k.quad(q, face, out=out, uvs=list(zip((j / 4, (j + 1) / 4, (j + 1) / 4, j / 4), vs)), shade=1.08)
                else:
                    self.k.quad(q, 'burlap', out=out)
        self.k.quad([point(a, *rings[-1]) for a in angle[:-1]], 'burlap', out=up)
        self.k.quad([point(a, *rings[0]) for a in angle[:-1]], 'burlap', out=-up)
        return up, front, side

    def hat(self, c, up, front, side, kind, colour='felt'):
        k = self.k
        top = c + up * 0.10

        def ring(h, rad, n=8):
            return [top + up * h + front * math.cos(a) * rad + side * math.sin(a) * rad for a in np.arange(n) * 2 * math.pi / n]

        def crown(h0, r0, h1, r1, swatch, lid=True):
            a, b = ring(h0, r0), ring(h1, r1)
            for i in range(8):
                q = [a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]]
                k.quad(q, swatch, out=(q[0] + q[1] + q[2] + q[3]) / 4 - top - up * (h0 + h1) / 2)
            if lid:
                k.quad(b, swatch, out=up)
                k.quad(a, swatch, out=-up, shade=0.7)

        def brim(h, rad, swatch):
            k.quad(ring(h, rad), swatch, out=up)
            k.quad(ring(h - 0.004, rad), swatch, out=-up, shade=0.8)

        if kind in ('straw', 'nest'):
            brim(0.005, 0.27, 'weave')
            crown(0.008, 0.125, 0.11, 0.09, 'weave')
            crown(0.012, 0.128, 0.045, 0.12, 'ribbon', lid=False)
        elif kind == 'felt':
            brim(0.005, 0.22, colour)
            crown(0.008, 0.12, 0.14, 0.095, colour)
        elif kind == 'sheriff':
            brim(0.01, 0.28, 'brown')
            crown(0.012, 0.125, 0.17, 0.085, 'brown')
            crown(0.02, 0.129, 0.055, 0.123, 'coal', lid=False)
        elif kind == 'top':
            brim(0.01, 0.19, 'coal')
            crown(0.012, 0.11, 0.27, 0.115, 'black')
        elif kind == 'cap':
            crown(-0.01, 0.135, 0.09, 0.08, colour)
            k.quad([top + front * 0.11 - side * 0.09, top + front * 0.11 + side * 0.09, top + front * 0.24 + side * 0.06 - up * 0.01,
                    top + front * 0.24 - side * 0.06 - up * 0.01], colour, both=True)
        elif kind == 'bonnet':
            crown(-0.05, 0.155, 0.08, 0.12, colour)
            brim(-0.045, 0.19, colour)
        if kind == 'nest':                              # the crows won: twigs round the crown, three eggs and feathers
            g = random.Random(3)
            for i in range(14):
                a = i * 2 * math.pi / 14
                q = top + up * (0.14 + g.uniform(-0.015, 0.02)) + front * math.cos(a) * 0.11 + side * math.sin(a) * 0.11
                way = -front * math.sin(a) + side * math.cos(a) + up * g.uniform(-0.3, 0.3)
                k.tube(q - way * 0.09, q + way * 0.09, 0.012, 0.006, 'twig', sides=3)
            for dx, dy in ((0.0, 0.035), (0.04, -0.02), (-0.038, -0.018)):
                e = top + up * 0.13 + front * dx + side * dy
                k.tube(e, e + up * 0.03, 0.026, 0.028, 'egg', sides=5, start=True)
                k.tube(e + up * 0.03, e + up * 0.062, 0.028, 0.008, 'egg', sides=5, end=True)
            for a in (0.5, 2.3, 4.4):
                q = top + up * 0.012 + front * math.cos(a) * 0.2 + side * math.sin(a) * 0.2
                k.quad([q, q + front * 0.1 + side * 0.02 + up * 0.02, q + front * 0.11 - side * 0.02 + up * 0.02], 'coal', both=True,
                       uvs=((0, 0), (1, 0.3), (1, 0.7)))

    def body(self, shoulders, hips, shirt, width=0.21):
        """The stuffed shirt, from the hips to the shoulders: two points."""
        s, h = np.asarray(shoulders, float), np.asarray(hips, float)
        up = unit(s - h)
        front = unit(self.forward - up * (self.forward @ up))
        right = self.right
        rows = [(h, width * 0.74, 0.095), (h + (s - h) * 0.6, width * 0.92, 0.12), (s, width, 0.095), (s + up * 0.05, width * 0.45, 0.06)]
        ring = lambda c, w, d: [c + right * w + front * d * 0.6, c + right * w * 0.55 + front * d, c - right * w * 0.55 + front * d,
                                c - right * w + front * d * 0.6, c - right * w - front * d * 0.6, c - right * w * 0.55 - front * d,
                                c + right * w * 0.55 - front * d, c + right * w - front * d * 0.6]
        for (c0, w0, d0), (c1, w1, d1) in zip(rows, rows[1:]):
            a, b = ring(c0, w0, d0), ring(c1, w1, d1)
            for i in range(8):
                q = [a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]]
                self.k.quad(q, shirt, out=(q[0] + q[1] + q[2] + q[3]) / 4 - (c0 + c1) / 2, uvs=((i / 8, 1), ((i + 1) / 8, 1), ((i + 1) / 8, 0), (i / 8, 0)))
        a = ring(*rows[0])
        self.k.quad(a, shirt, out=-up)
        self.k.quad(ring(*rows[-1]), shirt, out=up)
        self.k.tube(h + up * 0.03, h + up * 0.085, width * 0.8, width * 0.8, 'rope', sides=6)  # the string that holds it in
        return front

    def limb(self, a, b, c, swatch, r=0.062, straw=True, hand=False):
        a, b, c = (np.asarray(q, float) for q in (a, b, c))
        self.k.tube(a, b, r, r * 1.05, swatch, start=True, end=True)
        self.k.tube(b, c, r * 1.05, r * 0.82, swatch, start=True, end=True)
        self.k.tube(c - unit(c - b) * 0.05, c - unit(c - b) * 0.015, r * 0.92, r * 0.92, 'rope', sides=4)
        if straw:
            self.straw(c, c - b, 0.15 if hand else 0.11, 0.055)

    def tag(self, number, c, front, w=0.21):
        """A card on the chest with the name."""
        front = unit(front)
        side = unit(np.cross((0, 0, 1), front))
        up = np.cross(front, side)
        h = w * TAG_H / TAG_W
        c = np.asarray(c, float) + front * 0.014
        q = [c - side * w / 2 - up * h / 2, c + side * w / 2 - up * h / 2, c + side * w / 2 + up * h / 2, c - side * w / 2 + up * h / 2]
        u0, v0 = (number % 4) / 4, (number // 4) * TAG_H / 1024
        u1, v1 = u0 + 0.25, v0 + TAG_H / 1024
        self.k.m.face(q, front, 'sc_tags', uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.15)
        for s in (-1, 1):                               # the string over the shoulders
            a, b = c + side * s * w * 0.42 + up * h * 0.45, c + up * 0.17 + side * s * 0.1 - front * 0.015
            self.k.quad([a, a + side * 0.008, b + side * 0.008, b], 'rope', both=True)


def scarecrow(k, at, heading, pose, shirt, legs, face, hat, tag=None, size=1.0, seat=0.45, hatcolour='felt', skirt=None,
              tilt=0.0, arms=None, shirtfront=None, tag_high=0.0):
    """pose: 'post' (arms out on a crossbar), 'stand', 'sit' (on something `seat` high), 'slump' (on the floor, legs out)."""
    f = Figure(k, at, heading)
    s = size
    P = lambda x, y, z: f(x * s, y * s, z * s)
    if pose in ('post', 'stand'):
        lift = 0.17 if pose == 'post' else 0.02
        hip, sh, head = 0.84 + lift, 1.38 + lift, 1.62 + lift
        hips, shoulders = P(0, 0, hip), P(0, 0.01, sh)
        head_c = P(0.012, 0.03, head)
        feet = [(P(side * 0.09, 0.0, hip - 0.04), P(side * 0.11, 0.02, hip - 0.43), P(side * 0.13, 0.03, lift + 0.05 if pose == 'post' else 0.07))
                for side in (-1, 1)]
        if pose == 'post':
            hands = [(P(side * 0.19, 0, sh - 0.04), P(side * 0.45, 0.0, sh - 0.02), P(side * 0.70, 0.02, sh - 0.07)) for side in (-1, 1)]
        else:
            hands = [(P(side * 0.19, 0, sh - 0.05), P(side * 0.30, 0.02, sh - 0.32), P(side * 0.33, 0.08, sh - 0.58)) for side in (-1, 1)]
    elif pose == 'sit':
        hip = seat / s + 0.08
        sh, head = hip + 0.52, hip + 0.76
        hips, shoulders = P(0, 0, hip), P(0, -0.02, sh)
        head_c = P(0.015, 0.02, head)
        feet = [(P(side * 0.09, 0.03, hip - 0.01), P(side * 0.12, 0.42, hip + 0.01), P(side * 0.14, 0.47, max(hip - 0.46, 0.06))) for side in (-1, 1)]
        hands = [(P(side * 0.19, -0.02, sh - 0.05), P(side * 0.26, 0.08, sh - 0.31), P(side * 0.13, 0.34, hip + 0.13)) for side in (-1, 1)]
    else:                                                # slump
        hip, sh, head = 0.12, 0.60, 0.80
        hips, shoulders = P(0, 0, hip), P(0.04, -0.13, sh)
        head_c = P(0.11, -0.09, head)
        feet = [(P(side * 0.09, 0.05, 0.11), P(side * 0.17, 0.42, 0.11), P(side * 0.24, 0.76, 0.08)) for side in (-1, 1)]
        hands = [(P(side * 0.2, -0.11, sh - 0.05), P(side * 0.32, -0.02, 0.33), P(side * 0.39, 0.14, 0.09)) for side in (-1, 1)]
        tilt = tilt or 0.35
    if arms:
        hands = [tuple(P(*q) for q in one) for one in arms]
    front = f.body(shoulders, hips, shirt, 0.21 * s)
    for leg in feet:
        f.limb(*leg, legs, 0.075 * s)
    if skirt:
        up = np.array((0, 0, 1.0))
        top, low = hips + up * 0.09, hips - up * 0.42 * s
        if pose == 'sit':
            a, b = feet[0][1], feet[1][1]
            q = [hips - f.right * 0.18 * s + up * 0.07, hips + f.right * 0.18 * s + up * 0.07, b + f.right * 0.09 + up * 0.09, a - f.right * 0.09 + up * 0.09]
            k.quad(q, skirt, out=up)
            for i, j in ((2, 3), (3, 0), (1, 2)):
                k.quad([q[i], q[j], q[j] - up * 0.3 * s, q[i] - up * 0.3 * s], skirt, both=True)
            k.quad(q, skirt, out=-up)
        else:
            k.tube(top, low, 0.16 * s, 0.29 * s, skirt, sides=8, both=True)
    for arm in hands:                                    # each arm starts inside the body, so no gap shows at the shoulder
        side = np.sign((arm[0] - shoulders) @ f.right)
        joint = shoulders + f.right * side * 0.13 * s - np.array((0, 0, 0.06 * s))
        f.limb(joint, *arm[1:], shirt, 0.062 * s, hand=True)
    neck = shoulders + (head_c - shoulders) * 0.35
    for a in (0.3, 2.4, 4.3):
        f.straw(neck, f.dir(math.cos(a), math.sin(a), -0.45), 0.13 * s, 0.03)
    up, look, side = f.head(head_c, f.forward, face, tilt, 0.14 * min(1.0, s + 0.12))
    if hat:
        f.hat(head_c, up, look, side, hat, hatcolour)
    if shirtfront:                                       # the shirt under an open jacket, and a tie or a flower
        c = hips + (shoulders - hips) * 0.72 + front * 0.128 * s
        top = shoulders + front * 0.108 * s
        k.quad([c - f.right * 0.035, c + f.right * 0.035, top + f.right * 0.085, top - f.right * 0.085], shirtfront, out=front)
    if pose == 'post':
        k.tube(f(0, -0.14, 0), f(0, -0.14, sh * s + 0.02), 0.035, 0.035, 'wood', sides=4, end=True)
        k.tube(f(-0.66 * s, -0.09, sh * s - 0.06), f(0.66 * s, -0.09, sh * s - 0.06), 0.025, 0.025, 'wood', sides=4, end=True, start=True)
    if tag is not None:
        where = hips + (shoulders - hips) * (0.45 + tag_high) + front * 0.125 * s
        f.tag(tag, where, front)
    return f, hips, shoulders, head_c


def block(x, y, w, d, h=1.5, z=F):
    """What CJ cannot walk through."""
    solid_boxes.append(((x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + h)))


def bale(k, x, y, z, along='x', length=0.95):
    lx, ly = (length, 0.46) if along == 'x' else (0.46, length)
    k.m.box((x - lx / 2, y - ly / 2, z), (x + lx / 2, y + ly / 2, z + 0.42), 'hay', tile=0.9, skip='z')
    for t in (-0.28, 0.28):                               # two cords
        if along == 'x':
            k.box((x + t * length - 0.012, y - ly / 2 - 0.006, z), (x + t * length + 0.012, y + ly / 2 + 0.006, z + 0.426), 'rope', skip='z')
        else:
            k.box((x - lx / 2 - 0.006, y + t * length - 0.012, z), (x + lx / 2 + 0.006, y + t * length + 0.012, z + 0.426), 'rope', skip='z')


# ---------------------------------------------------------------------------------------------- the scarecrows
a = Kit('dolls west')
# Along the west wall, three on posts and two that sit against the wall under their arms.
scarecrow(a, (-5.20, -2.35, F), 0, 'post', 'red', 'denim', 'kind', 'straw', 0)
scarecrow(a, (-5.20, -0.68, F), 0, 'post', 'flower', 'cord', 'surprised', 'bonnet', 1, hatcolour='rose', skirt='flower')
scarecrow(a, (-5.20, 1.00, F), 0, 'post', 'cord', 'brown', 'strict', 'cap', 2, hatcolour='mustard')
scarecrow(a, (-5.35, -1.52, F), 8, 'slump', 'olive', 'denim', 'sleepy', 'felt', 4)
scarecrow(a, (-5.35, 0.16, F), -6, 'slump', 'purple', 'black', 'kind', 'bonnet', 14, hatcolour='purple', skirt='purple', tilt=-0.3)
for y in (-2.35, -0.68, 1.00):
    block(-5.2, y, 0.5, 1.45, 1.9)
block(-5.0, -1.52, 0.9, 0.6, 1.0)
block(-5.0, 0.16, 0.9, 0.6, 1.0)
a.done()

b = Kit('dolls family')
# The family of four came together and stays together, on two bales in the south-west corner.
bale(b, -4.62, -3.88, F)
bale(b, -3.62, -3.88, F)
block(-4.12, -3.86, 2.0, 0.55, 1.25)
scarecrow(b, (-4.72, -3.90, F), 90, 'sit', 'blue', 'brown', 'strict', 'felt', 5, seat=0.42)
scarecrow(b, (-4.00, -3.90, F), 90, 'sit', 'rose', 'cream', 'kind', 'bonnet', 6, seat=0.42, hatcolour='cream', skirt='rose')
scarecrow(b, (-3.35, -3.90, F), 93, 'sit', 'flower', 'white', 'surprised', 'straw', 7, size=0.72, seat=0.42, skirt='red')
scarecrow(b, (-3.0, -3.45, F), 75, 'slump', 'red', 'denim', 'kind', 'cap', 8, size=0.62, hatcolour='blue')
block(-3.0, -3.25, 0.5, 0.65, 0.8)
b.done()

c = Kit('dolls door')
# By the gateway: the groom on one side of it, the deputy on the other, and the one that came back today.
scarecrow(c, (-1.05, -3.85, F), 90, 'stand', 'black', 'black', 'kind', 'top', 9, shirtfront='white', tag_high=-0.12)
block(-1.05, -3.85, 0.6, 0.45)
g = Figure(c, (-1.05, -3.85, F), 90)
for dx, dz in ((0, 0.028), (0.028, 0), (0, -0.028), (-0.028, 0)):   # his buttonhole
    q = g(0.12 + dx, 0.135, 1.31 + dz)
    c.quad([q + (0.022, 0, 0), q + (0, 0, 0.022), q - (0.022, 0, 0), q - (0, 0, 0.022)], 'petal', out=(0, 1, 0))
f, hips, shoulders, head = scarecrow(c, (4.22, -3.82, F), 100, 'stand', 'tan', 'brown', 'strict', 'sheriff', 10, tag_high=-0.14)
block(4.22, -3.85, 0.6, 0.45)
star, ahead = f(-0.09, 0.17, 1.29), f(0, 1, 0) - f(0, 0, 0)
ring = [star + (f(math.sin(i * math.pi / 5) * r, 0, math.cos(i * math.pi / 5) * r) - f(0, 0, 0)) for i, r in enumerate((0.075, 0.032) * 5)]
for i in range(0, 10, 2):                                # five points of the star, and its middle
    c.quad([ring[i - 1], ring[i], ring[(i + 1) % 10]], 'brass', out=ahead, shade=1.3)
    c.quad([star, ring[i - 1], ring[(i + 1) % 10]], 'brass', out=ahead, shade=1.3)
bale(c, 4.35, -2.35, F, 'y', 0.9)
block(4.33, -2.35, 0.8, 0.95, 1.35)
scarecrow(c, (4.38, -2.35, F), 178, 'sit', 'mustard', 'olive', 'sleepy', 'straw', 19, seat=0.42, tilt=0.5)
c.done()

d = Kit('dolls bales')
# Straw in the south-east corner, with the tuba player on top of it.
for x, y, z, along in ((5.33, -3.75, F, 'y'), (5.33, -2.75, F, 'y'), (5.33, -3.55, F + 0.42, 'y'), (5.33, -1.75, F, 'y'), (5.33, -3.7, F + 0.84, 'y')):
    bale(d, x, y, z, along)
block(5.27, -2.75, 0.65, 3.0, 1.7)
f, hips, shoulders, head = scarecrow(d, (5.22, -2.65, F), 165, 'sit', 'blue', 'black', 'surprised', 'cap', 11, seat=0.42, hatcolour='red',
                                     arms=(((-0.19, -0.02, 1.0), (-0.34, 0.14, 0.80), (-0.16, 0.33, 0.88)),
                                           ((0.19, -0.02, 1.0), (0.36, 0.12, 0.82), (0.19, 0.30, 1.04))))
tuba = [(-0.14, 0.35, 0.86), (0.02, 0.36, 0.70), (0.19, 0.33, 0.80), (0.20, 0.31, 1.16), (0.06, 0.34, 1.24), (-0.07, 0.36, 1.10), (-0.05, 0.37, 0.92)]
for u, v in zip(tuba, tuba[1:]):
    d.tube(f(*u), f(*v), 0.038, 0.038, 'brass', sides=6, end=True, start=True)
d.tube(f(0.20, 0.31, 1.14), f(0.22, 0.29, 1.42), 0.045, 0.075, 'brass', sides=8)
d.tube(f(0.22, 0.29, 1.42), f(0.23, 0.28, 1.56), 0.075, 0.2, 'brass', sides=10)
d.tube(f(0.23, 0.28, 1.56), f(0.23, 0.28, 1.50), 0.19, 0.06, 'brass', sides=10)  # the inner side of the bell
# Sprout sits on the highest bale.
scarecrow(d, (5.28, -3.7, F + 0.84), 150, 'sit', 'white', 'red', 'surprised', 'straw', 17, size=0.6, seat=0.42)
d.done()

e = Kit('dolls middle')
# The one that lost to the crows stands alone, where the light from the gateway falls.
scarecrow(e, (-2.55, -0.95, F), -45, 'post', 'cream', 'olive', 'surprised', 'nest', 12, tilt=0.28)
block(-2.55, -0.95, 0.75, 0.75, 1.9)
g = Figure(e, (-2.55, -0.95, F), -45)
for x, z, r in ((0.1, 1.45, 0.035), (-0.12, 1.22, 0.045), (0.02, 1.08, 0.03)):    # where the crows pecked it open
    g.straw(g(x, 0.11, z), g.dir(x * 2, 1, -0.5), 0.12, r)
# One on the beam over the way in, one on the edge of the north wall, one by the east wall.
scarecrow(e, (-0.9, -1.72, F), -100, 'sit', 'olive', 'cord', 'kind', 'straw', 20, seat=BEAM + 0.12 - F)
scarecrow(e, (3.7, 3.98, F), -100, 'stand', 'purple', 'denim', 'strict', 'bonnet', 3, hatcolour='olive', skirt='black')
block(3.7, 4.0, 0.6, 0.5)
scarecrow(e, (5.2, -0.95, F), 180, 'stand', 'denim', 'brown', 'kind', 'felt', 15, hatcolour='coal', tag_high=-0.08)
block(5.25, -0.95, 0.45, 0.6)
scarecrow(e, (-3.35, -2.05, F), 25, 'stand', 'rose', 'brown', 'sleepy', 'bonnet', 16, hatcolour='rose', skirt='cord', tilt=-0.25)
block(-3.35, -2.05, 0.5, 0.55)
scarecrow(e, (1.25, 3.95, F), -90, 'sit', 'red', 'olive', 'kind', None, 13, seat=0.42)
bale(e, 1.25, 4.0, F, 'x', 0.75)
block(1.25, 3.82, 0.8, 0.9, 1.3)
e.done()

# ---------------------------------------------------------------------------------------------- the one without a tag
TABLE = (-4.45, 3.25)
TOP = F + 0.74
t = Kit('husband')


def chair(k, x, y, to, solid=True):
    """A plain kitchen chair. to: 1 when it looks to +x, -1 to -x."""
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            k.box((x + dx - 0.022, y + dy - 0.022, F), (x + dx + 0.022, y + dy + 0.022, F + 0.43), 'wood', skip='zZ')
    k.box((x - 0.22, y - 0.22, F + 0.43), (x + 0.22, y + 0.22, F + 0.47), 'wood')
    back = x - to * 0.2
    for dy in (-0.19, 0.19):
        k.box((back - 0.022, y + dy - 0.022, F + 0.47), (back + 0.022, y + dy + 0.022, F + 0.98), 'wood', skip='z')
    for z in (0.66, 0.86):
        k.box((back - 0.015, y - 0.17, F + z), (back + 0.015, y + 0.17, F + z + 0.08), 'wood')
    if solid:
        block(x + to * 0.04, y, 0.54, 0.5, 1.3)


def table(k, x, y, lx, ly, top, swatch='wood'):
    k.box((x - lx / 2, y - ly / 2, top - 0.05), (x + lx / 2, y + ly / 2, top), swatch)
    for dx in (-lx / 2 + 0.06, lx / 2 - 0.06):
        for dy in (-ly / 2 + 0.06, ly / 2 - 0.06):
            k.box((x + dx - 0.03, y + dy - 0.03, F), (x + dx + 0.03, y + dy + 0.03, top - 0.05), 'wood', skip='zZ')
    solid_boxes.append(((x - lx / 2, y - ly / 2, F), (x + lx / 2, y + ly / 2, top)))


table(t, *TABLE, 0.8, 0.9, TOP)
t.box((TABLE[0] - 0.36, TABLE[1] - 0.3, TOP), (TABLE[0] + 0.36, TABLE[1] + 0.3, TOP + 0.004), 'cream', skip='z')
chair(t, TABLE[0] - 0.66, TABLE[1], 1)
chair(t, TABLE[0] + 0.68, TABLE[1], -1, solid=False)  # hers, which she pulls out
husband, *_ = scarecrow(t, (TABLE[0] - 0.66, TABLE[1], F), 0, 'sit', 'brown', 'black', 'kind', 'felt', None, seat=0.47, hatcolour='coal',
                        shirtfront='cream', arms=(((-0.19, -0.02, 1.02), (-0.27, 0.13, 0.80), (-0.15, 0.44, 0.80)),
                                                  ((0.19, -0.02, 1.02), (0.27, 0.13, 0.80), (0.15, 0.44, 0.80))))
pipe = np.array((TABLE[0] - 0.15, TABLE[1] + 0.24, TOP + 0.025))  # his pipe lies by his hand
t.tube(pipe, pipe + (0.15, 0.03, 0.0), 0.009, 0.009, 'coal', sides=5, end=True, start=True)
t.tube(pipe + (0.15, 0.03, -0.022), pipe + (0.155, 0.031, 0.045), 0.024, 0.03, 'brown', sides=6, start=True)
t.tube(pipe + (0.155, 0.031, 0.044), pipe + (0.155, 0.031, 0.046), 0.03, 0.03, 'coal', sides=6, end=True)
for dx, dy in ((-0.08, -0.01), (0.22, 0.1)):              # two cups of coffee: his and hers
    t.m.vessel((TABLE[0] + dx, TABLE[1] + dy, TOP + 0.004), 0.095, 0.04, 0.046, 0.075, (226, 222, 210), (84, 52, 30), texture=sets.WHITE)
    for u, v in (((0.043, 0, 0.075), (0.075, 0, 0.07)), ((0.075, 0, 0.07), (0.072, 0, 0.03)), ((0.072, 0, 0.03), (0.042, 0, 0.022))):
        o = np.array((TABLE[0] + dx, TABLE[1] + dy, TOP + 0.004))
        t.tube(o + u, o + v, 0.008, 0.008, 'petal', sides=4)
t.done()

# ---------------------------------------------------------------------------------------------- coats on a line, and hats to the roof
k = Kit('coats')


def garment(k, x, y, z, width, height, swatch, sleeves=True):
    """A coat or a shirt that hangs by its shoulders from a line along x."""
    w = width / 2
    body = [(x - w * 0.95, y, z - height), (x + w * 0.95, y, z - height), (x + w * 0.75, y, z - 0.2), (x + w, y, z - 0.06), (x + 0.07, y, z),
            (x - 0.07, y, z), (x - w, y, z - 0.06), (x - w * 0.75, y, z - 0.2)]
    for dy in (-0.012, 0.012):
        for piece in ((0, 1, 2, 7), (7, 2, 3, 4, 5, 6)):   # two parts without a corner that points inwards
            q = [(body[i][0], y + dy, body[i][2]) for i in piece]
            k.quad(q, swatch, out=(0, dy, 0), uvs=[((u - x + w) / width, (z - h) / height) for u, v, h in q])
    ring = body[:]                                        # the edge of the cloth, between its two sides
    for p0, p1 in zip(ring, ring[1:] + ring[:1]):
        k.quad([(p0[0], y - 0.012, p0[2]), (p1[0], y - 0.012, p1[2]), (p1[0], y + 0.012, p1[2]), (p0[0], y + 0.012, p0[2])], swatch,
               out=((p0[0] + p1[0]) / 2 - x, 0, (p0[2] + p1[2]) / 2 - (z - height / 2)), shade=0.7)
    if sleeves:
        for s in (-1, 1):
            k.tube((x + s * w * 0.9, y, z - 0.08), (x + s * (w + 0.06), y, z - height * 0.68), 0.052, 0.042, swatch, sides=5, end=True, start=True)
    for dy in (-0.019, 0.019):                           # the collar, the row of buttons and a pocket
        for s in (-1, 1):
            k.quad([(x + s * 0.008, y + dy, z - 0.19), (x + s * 0.1, y + dy, z - 0.02), (x + s * 0.035, y + dy, z - 0.005)], 'coal', out=(0, dy, 0))
        k.quad([(x - 0.008, y + dy, z - height + 0.03), (x + 0.008, y + dy, z - height + 0.03), (x + 0.008, y + dy, z - 0.19), (x - 0.008, y + dy, z - 0.19)],
               'coal', out=(0, dy, 0))
        for i in range(4):
            h = z - 0.26 - i * (height - 0.34) / 4
            k.quad([(x + 0.012 + 0.016 * math.cos(a), y + dy * 1.08, h + 0.016 * math.sin(a)) for a in np.arange(6) * math.pi / 3], 'petal', out=(0, dy, 0))
        k.quad([(x - w * 0.62, y + dy, z - height * 0.7), (x - w * 0.18, y + dy, z - height * 0.7), (x - w * 0.18, y + dy, z - height * 0.68),
                (x - w * 0.62, y + dy, z - height * 0.68)], 'coal', out=(0, dy, 0))
    for s in (-0.12, 0.12):                              # pegs
        k.box((x + s - 0.012, y - 0.025, z - 0.04), (x + s + 0.012, y + 0.025, z + 0.045), 'wood')


LINE = 1.95
k.tube((X0, LINE, F + 1.93), (-3.05, LINE, F + 1.93), 0.008, 0.008, 'rope', sides=4)
k.box((-3.1, LINE - 0.035, F), (-3.02, LINE + 0.035, F + 2.0), 'wood', solid=True)
for x, sw, wide, tall in ((-5.25, 'olive', 0.55, 0.95), (-4.67, 'red', 0.5, 0.72), (-4.08, 'denim', 0.52, 1.05), (-3.5, 'purple', 0.48, 0.85)):
    garment(k, x, LINE, F + 1.9, wide, tall, sw)
block(-4.35, LINE, 2.55, 0.2, 2.0)

# The hat rack: a post up to the roof, with a hat on every peg.
RACK = (-2.05, 2.45)
k.tube((RACK[0], RACK[1], F), (RACK[0], RACK[1], 5.0), 0.055, 0.045, 'wood', sides=6, end=True)
for dx, dy in ((0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
    k.tube((RACK[0], RACK[1], F + 0.03), (RACK[0] + dx, RACK[1] + dy, F + 0.03), 0.03, 0.03, 'wood', sides=4, end=True)
block(RACK[0], RACK[1], 0.4, 0.4, 2.2)
hats = Figure(k, (0, 0, 0), 0)
kinds = (('straw', 'felt'), ('felt', 'brown'), ('cap', 'red'), ('bonnet', 'rose'), ('top', 'felt'), ('straw', 'felt'), ('felt', 'olive'),
         ('cap', 'blue'), ('sheriff', 'felt'), ('bonnet', 'mustard'), ('felt', 'coal'), ('straw', 'felt'), ('cap', 'cord'))
for i, (kind, colour) in enumerate(kinds):
    angle, z = i * 2.4, F + 0.95 + i * 0.27
    out = np.array((math.cos(angle), math.sin(angle), 0.0))
    foot = np.array((RACK[0], RACK[1], z))
    end = foot + out * 0.3 + (0, 0, 0.07)
    k.tube(foot, end, 0.014, 0.012, 'wood', sides=4, end=True)
    up = unit(out * 0.75 + (0, 0, 0.66))
    front = unit(np.cross(up, (-out[1], out[0], 0)))
    hats.hat(end - up * 0.085, up, front, np.cross(up, front), kind, colour)
k.done()

# ---------------------------------------------------------------------------------------------- the workshop
w = Kit('workshop')
# The bench along the east wall: empty sacks, two new heads, twine, shears and straw.
BENCH = (5.22, 0.95)
table(w, *BENCH, 0.72, 2.4, F + 0.9)
w.box((4.9, -0.2, F + 0.22), (5.55, 2.1, F + 0.26), 'wood')
maker = Figure(w, (0, 0, 0), 0)
for i, (y, sw) in enumerate(((0.05, 'burlap'), (0.09, 'burlap'), (0.03, 'burlap'), (0.07, 'burlap'))):
    z = F + 0.9 + i * 0.018
    w.box((5.02 + 0.015 * i, y - 0.17, z), (5.42 - 0.01 * i, y + 0.19, z + 0.017), sw, skip='z')
for y, face in ((0.62, 'surprised'), (1.02, 'strict')):
    maker.head((5.22, y, F + 1.05), (-1, 0.15, 0), face)
    maker.straw(np.array((5.22, y, F + 0.92)), (-0.6, 0.5, 0.1), 0.14, 0.05)
for y, z, r in ((1.45, 0.9, 0.075), (1.62, 0.9, 0.06)):   # balls of twine
    w.tube((5.3, y, F + z), (5.3, y, F + z + 0.05), r * 0.6, r, 'rope', sides=8)
    w.tube((5.3, y, F + z + 0.05), (5.3, y, F + z + 0.12), r, r * 0.4, 'rope', sides=8, end=True)
for s in (-1, 1):                                        # shears
    w.tube((4.98, 1.5 - s * 0.05, F + 0.91), (5.14, 1.5 + s * 0.035, F + 0.91), 0.008, 0.005, 'iron', sides=4, end=True)
    w.tube((4.93, 1.5 - s * 0.075, F + 0.91), (4.98, 1.5 - s * 0.05, F + 0.91), 0.022, 0.022, 'iron', sides=6)
for i in range(26):                                       # loose straw on the bench
    x, y = rng.uniform(4.95, 5.45), rng.uniform(1.75, 2.1)
    way = (rng.uniform(-1, 1), rng.uniform(-1, 1))
    w.quad([(x, y, F + 0.903 + i * 0.0006), (x + 0.012, y, F + 0.903 + i * 0.0006), (x + way[0] * 0.14, y + way[1] * 0.14, F + 0.91)], 'straw', out=(0, 0, 1),
           uvs=((0, 0), (0.1, 0), (0.5, 1)))
# A basket of straw and a bucket of stakes beside the bench.
w.m.vessel((5.15, 2.55, F), 0.42, 0.22, 0.3, 0.34, (158, 124, 80), (214, 184, 98), texture=sets.WOOD, filling_texture='hay')
for i in range(14):
    a_ = i * 0.45
    q = np.array((5.15 + 0.2 * math.cos(a_), 2.55 + 0.2 * math.sin(a_), F + 0.34))
    maker.straw(q, (math.cos(a_) * 0.4, math.sin(a_) * 0.4, 1), 0.2, 0.04)
block(5.15, 2.55, 0.55, 0.55, 0.5)

# A shelf over the bench with the buttons for the eyes, sorted by the look that they give.
for z in (1.52,):
    w.box((5.31, -0.15, F + z - 0.03), (X1, 2.05, F + z), 'wood')
    for y in (-0.05, 0.95, 1.95):
        w.box((5.45, y - 0.015, F + z - 0.18), (X1, y + 0.015, F + z - 0.03), 'wood')
colours = {'KIND': ('brown', 'mustard', 'button'), 'STRICT': ('coal', 'iron', 'black'), 'SURPRISED': ('blue', 'petal', 'egg')}
for n, (label, three) in enumerate(colours.items()):
    y = 1.65 - n * 0.7
    w.box((5.33, y - 0.27, F + 1.52), (5.56, y + 0.27, F + 1.535), 'wood', skip='z')
    w.box((5.33, y - 0.27, F + 1.52), (5.345, y + 0.27, F + 1.57), 'wood', skip='z')
    for i in range(16):
        c_ = np.array((5.38 + 0.14 * ((i * 7) % 16) / 16 + rng.uniform(-0.01, 0.01), y - 0.23 + 0.46 * (i + 0.5) / 16, F + 1.537 + (i % 3) * 0.008))
        r = rng.uniform(0.022, 0.034)
        w.quad([c_ + (r * math.cos(u), r * math.sin(u), 0) for u in np.arange(6) * math.pi / 3], three[i % 3], out=(0, 0, 1))

# The sewing machine on its table with the treadle, under the north window, and her stool.
SEW = (2.45, 3.86)
table(w, *SEW, 1.0, 0.55, F + 0.74)
w.box((2.2, 3.74, F + 0.74), (2.7, 3.94, F + 0.78), 'coal', skip='z')
w.box((2.58, 3.79, F + 0.78), (2.68, 3.89, F + 0.99), 'coal')
w.box((2.22, 3.80, F + 0.93), (2.58, 3.88, F + 1.02), 'coal')
w.box((2.22, 3.80, F + 0.84), (2.29, 3.88, F + 0.93), 'coal')
w.tube((2.255, 3.84, F + 0.78), (2.255, 3.84, F + 0.84), 0.006, 0.006, 'iron', sides=4)
w.tube((2.68, 3.84, F + 0.93), (2.72, 3.84, F + 0.93), 0.065, 0.065, 'iron', sides=10, end=True)
w.tube((2.4, 3.84, F + 1.02), (2.4, 3.84, F + 1.08), 0.022, 0.022, 'ribbon', sides=8, end=True)  # the spool
w.box((1.98, 3.64, F + 0.741), (2.36, 4.05, F + 0.748), 'red', skip='z')  # the shirt that she is sewing
w.box((2.2, 3.72, F + 0.09), (2.7, 3.98, F + 0.12), 'iron')
w.tube((2.82, 3.86, F + 0.34), (2.86, 3.86, F + 0.34), 0.2, 0.2, 'iron', sides=12, end=True, start=True)
for dx in (-0.2, 0.2):                                   # her stool
    for dy in (-0.14, 0.14):
        w.tube((SEW[0] + dx, 3.25 + dy, F), (SEW[0] + dx * 0.7, 3.25 + dy * 0.7, F + 0.43), 0.022, 0.02, 'wood', sides=4)
w.box((SEW[0] - 0.22, 3.07, F + 0.43), (SEW[0] + 0.22, 3.43, F + 0.47), 'wood')

# The stove in the north-east corner, with its pipe through the roof and a coffee pot.
STOVE = (4.95, 3.6)
for dx in (-0.17, 0.17):
    for dy in (-0.17, 0.17):
        w.tube((STOVE[0] + dx, STOVE[1] + dy, F), (STOVE[0] + dx * 0.8, STOVE[1] + dy * 0.8, F + 0.16), 0.03, 0.035, 'iron', sides=4)
for z0, z1, r0, r1 in ((0.16, 0.3, 0.2, 0.29), (0.3, 0.62, 0.29, 0.29), (0.62, 0.78, 0.29, 0.22)):
    w.tube((*STOVE, F + z0), (*STOVE, F + z1), r0, r1, 'iron', sides=10, start=z0 < 0.2)
w.tube((*STOVE, F + 0.78), (*STOVE, F + 0.82), 0.25, 0.25, 'iron', sides=10, end=True, start=True)
w.tube((STOVE[0] + 0.05, STOVE[1], F + 0.8), (STOVE[0] + 0.05, STOVE[1], 4.2), 0.065, 0.065, 'iron', sides=8)
for z in (1.55, 2.45, 3.35):                             # the joints of the pipe
    w.tube((STOVE[0] + 0.05, STOVE[1], z), (STOVE[0] + 0.05, STOVE[1], z + 0.07), 0.082, 0.082, 'coal', sides=8, end=True, start=True)
w.box((STOVE[0] - 0.305, STOVE[1] - 0.11, F + 0.34), (STOVE[0] - 0.27, STOVE[1] + 0.11, F + 0.56), 'coal')
for y in (-0.07, 0.0, 0.07):                             # the fire behind the slots of the door
    w.quad([(STOVE[0] - 0.308, STOVE[1] + y - 0.015, F + 0.39), (STOVE[0] - 0.308, STOVE[1] + y + 0.015, F + 0.39),
            (STOVE[0] - 0.308, STOVE[1] + y + 0.015, F + 0.45), (STOVE[0] - 0.308, STOVE[1] + y - 0.015, F + 0.45)], 'mustard', out=(-1, 0, 0), shade=1.6)
w.tube((STOVE[0] - 0.1, STOVE[1] - 0.06, F + 0.82), (STOVE[0] - 0.1, STOVE[1] - 0.06, F + 1.0), 0.08, 0.06, 'brass', sides=8, end=True)
w.tube((STOVE[0] - 0.16, STOVE[1] - 0.06, F + 0.9), (STOVE[0] - 0.24, STOVE[1] - 0.06, F + 0.99), 0.018, 0.012, 'brass', sides=5)
pot = np.array((STOVE[0] - 0.1, STOVE[1] - 0.06, F + 1.0))
w.tube(pot, pot + (0, 0, 0.025), 0.016, 0.022, 'coal', sides=5, end=True)  # the knob of the lid, and the handle over it
for u, v in (((-0.065, 0, -0.01), (-0.04, 0, 0.075)), ((-0.04, 0, 0.075), (0.04, 0, 0.075)), ((0.04, 0, 0.075), (0.065, 0, -0.01))):
    w.tube(pot + u, pot + v, 0.009, 0.009, 'coal', sides=4, start=True, end=True)
block(*STOVE, 0.62, 0.62, 0.95)
for i in range(3):                                       # fire wood
    for j in range(3 - i):
        x = 4.15 + j * 0.14 + i * 0.07
        w.tube((x, 3.95, F + 0.065 + i * 0.12), (x, 4.3, F + 0.065 + i * 0.12), 0.065, 0.065, 'wood', sides=6, end=True, start=True)
block(4.3, 4.12, 0.45, 0.4, 0.4)

# Her rocking chair by the stove.
ROCK = (4.5, 2.55)
o = Figure(w, (*ROCK, F), 215)
for s in (-0.25, 0.25):
    for y0, z0, y1, z1 in ((-0.42, 0.1, -0.2, 0.025), (-0.2, 0.025, 0.2, 0.025), (0.2, 0.025, 0.4, 0.09)):
        w.tube(o(s, y0, z0), o(s, y1, z1), 0.022, 0.022, 'wood', sides=4)
    for y, z in ((-0.2, 0.45), (0.19, 0.45)):
        w.tube(o(s, y * 0.9, 0.03), o(s, y, z), 0.022, 0.022, 'wood', sides=4)
    w.tube(o(s, -0.2, 0.45), o(s, -0.36, 1.12), 0.025, 0.02, 'wood', sides=4, end=True)
    w.tube(o(s, -0.25, 0.66), o(s, 0.24, 0.64), 0.028, 0.028, 'wood', sides=4, end=True)
    w.tube(o(s, 0.19, 0.45), o(s, 0.2, 0.64), 0.018, 0.018, 'wood', sides=4)
w.quad([o(-0.26, -0.22, 0.45), o(0.26, -0.22, 0.45), o(0.26, 0.22, 0.45), o(-0.26, 0.22, 0.45)], 'cream', both=True)
for z0, z1 in ((0.72, 0.82), (0.93, 1.08)):
    yz = lambda z: -0.2 - 0.16 * (z - 0.45) / 0.67
    w.quad([o(-0.25, yz(z0), z0), o(0.25, yz(z0), z0), o(0.25, yz(z1), z1), o(-0.25, yz(z1), z1)], 'wood', both=True)
block(*ROCK, 0.75, 0.75, 1.3)
# Bonnie has taken it, for the warmth.
scarecrow(w, (ROCK[0], ROCK[1], F), 215, 'sit', 'cream', 'denim', 'sleepy', 'bonnet', 18, size=0.9, seat=0.47, hatcolour='mustard', skirt='olive', tilt=0.3)
w.done()

# ---------------------------------------------------------------------------------------------- the beams and the lanterns
r = Kit('beams')
for x in (-3.25, -0.9, 3.0):
    r.box((x - 0.07, Y0 - 0.05, BEAM - 0.02), (x + 0.07, Y1 + 0.05, BEAM + 0.14), 'wood')
r.done()
for x, y in ((-3.25, 3.05), (-3.25, -2.6), (-0.9, 0.5), (3.0, -1.7), (3.0, 2.2)):
    sets.ceiling_lamps(p, (x, y, F), 0, ceiling=BEAM - 0.02 - F, columns=1, style='bulb')

# ---------------------------------------------------------------------------------------------- floor, north wall, gate doors
shell = flat.Model(p)
shell.rect(2, F, (-5.78, Y0 - 0.02), (5.80, Y1 + 0.02), 1, 'des_ghotwood1', uv=0.45, light=(172, 92), solid=True)
shell.rect(2, F, (GATE[0], -4.50), (GATE[1], Y0 - 0.02), 1, 'des_woodslats2', uv=0.5, light=(170, 100), solid=True)
shell.rect(1, -4.50, (GATE[0], 0.0), (GATE[1], F), -1, 'des_woodslats2', uv=0.5, light=(130, 80))
# The north gateway: a plank wall with the window and the door.
sill, high = F + WINDOW[2], F + WINDOW[2] + WINDOW[3]
win = (WINDOW[0] - WINDOW[1] / 2, WINDOW[0] + WINDOW[1] / 2, sill, high)
door = (NORTH_DOOR[0], NORTH_DOOR[1], F, F + 2.07)
span = (GATE[0] - 0.03, GATE[1] + 0.03)
shell.wall(1, 4.33, span, 3.30, -1, 'des_woodslats2', (win, door), uv=0.45, light=(116, 72))
outer = len(shell.faces.get('des_greyslats', []))
shell.wall(1, 4.50, span, 3.30, 1, 'des_greyslats', (win, door), uv=0.45, light=(44, 46))
# The planks outside read the same way round as those of the barn.
shell.faces['des_greyslats'][outer:] = [(q, n_, lambda pts, uv=uv: uv(pts) * (-1, 1), light) for q, n_, uv, light in shell.faces['des_greyslats'][outer:]]
shell.reveal(1, door, 4.33, 4.50, 'des_ghotwood1', floor='des_woodslats2')
shell.reveal(1, win, 4.33, 4.50, 'des_ghotwood1')
for x in (-0.57, 0.56, 3.55):                              # posts and braces on the inner side
    if not win[0] - 0.1 < x < win[1] + 0.1:
        shell.box((x - 0.05, 4.29, F), (x + 0.05, 4.33, 3.28), 'des_ghotwood1', uv=1.0, solid=False, light=(100, 66))
shell.box((0.6, 4.29, F + 2.2), (3.6, 4.33, F + 2.3), 'des_ghotwood1', uv=1.0, solid=False, light=(100, 66))
shell.make('ar_scarecrow_shell')

door_ = p.door('panel', (NORTH_DOOR[0] - 0.03, 4.39, F), 0)
p.opening((NORTH_DOOR[0], 4.30, F), (NORTH_DOOR[1], 4.52, F + 2.07), 1)
sets.window(p, (WINDOW[0], 4.33, F), 270, width=WINDOW[1], sill=WINDOW[2], height=WINDOW[3], wall=0.19, panes=3, drapes=None,
            frame=(214, 205, 180))
p.opening((GATE[0], -4.48, F), (GATE[1], -4.28, HEAD), 1)
p.opening((0.85, -4.50, 4.28), (2.02, -4.26, 5.62), 1)  # the hay window of the barn, above the gateway

# The two sliding doors of the south gateway, pushed open, on their rail outside.
s = flat.Model(p)
for x0, x1 in ((-2.87, -0.64), (3.83, 6.02)):
    s.box((x0, -4.60, 0.18), (x1, -4.54, 3.36), 'des_greyslats', uv=0.5, solid=True)
    for z in (0.34, 1.70, 3.06):
        s.box((x0 + 0.04, -4.635, z), (x1 - 0.04, -4.60, z + 0.16), 'des_ghotwood1', uv=0.8, solid=False)
    for x in (x0 + 0.04, x1 - 0.20):
        s.box((x, -4.634, 0.34), (x + 0.16, -4.60, 3.22), 'des_ghotwood1', uv=0.8, solid=False)
s.box((-3.0, -4.62, 3.36), (6.15, -4.50, 3.46), 'des_ghotwood1', uv=0.6, solid=False)
s.make('ar_scarecrow_gates')
p.room[-1].outside = True

# ---------------------------------------------------------------------------------------------- what is written


def board():
    """The blackboard with the orders."""
    im = Image.new('RGB', (512, 320), (36, 46, 40))
    d = ImageDraw.Draw(im)
    g = random.Random(5)
    for _ in range(900):
        x, y = g.randrange(512), g.randrange(320)
        d.point((x, y), fill=(74, 86, 78))
    chalk, yellow = (228, 228, 214), (224, 204, 120)
    d.text((256, 34), 'ORDERS  - 1992', font=font('segoepr', 34), fill=yellow, anchor='mm')
    d.line((60, 58, 452, 60), fill=yellow, width=3)
    rows = (('Mabry dairy', '1, kind'), ('Fern Ridge', '2, strict'), ('Blueberry Acres', '3, any'), ('Hampton Barns', '1, VERY strict'),
            ('Gideon', 'new hat'), ('Sunday', 'supper for two'))
    for i, (who, what) in enumerate(rows):
        y = 86 + i * 40
        d.text((26, y), who, font=font('Inkfree', 31), fill=chalk, anchor='lm')
        d.text((486, y), what, font=font('Inkfree', 31), fill=chalk, anchor='rm')
    d.line((24, 106 + 40 * 0, 230, 104), fill=(190, 190, 180), width=3)  # done
    return im


def card(words, size, paper, ink, face='Inkfree'):
    im = Image.new('RGB', size, paper)
    d = ImageDraw.Draw(im)
    step = size[1] / (len(words) + 0.3)
    for i, line in enumerate(words):
        fs = int(step * 0.82)
        while d.textlength(line, font=font(face, fs)) > size[0] - 20:
            fs -= 1
        d.text((size[0] / 2, step * (i + 0.65)), line, font=font(face, fs), fill=ink, anchor='mm')
    return im


full = Image.new('RGB', (512, 512), (36, 46, 40))
full.paste(board(), (0, 0))
p.texture('sc_board', full)
labels = Image.new('RGB', (256, 256))
for i, word in enumerate(colours):
    labels.paste(card([word], (256, 64), (210, 192, 150), (40, 26, 16), 'courbd'), (0, i * 64))
p.texture('sc_labels', labels)
p.texture('sc_crows', card(['CROWS:', 'THIS MEANS YOU.'], (256, 128), (222, 214, 188), (120, 30, 22)))

n = Kit('writing')


def sheet_on(texture, centre, normal, width, height, uv=(0, 0, 1, 1)):
    normal = unit(normal)
    side = unit(np.cross((0, 0, 1), normal))
    c_ = np.asarray(centre, float)
    q = [c_ - side * width / 2 - (0, 0, height / 2), c_ + side * width / 2 - (0, 0, height / 2),
         c_ + side * width / 2 + (0, 0, height / 2), c_ - side * width / 2 + (0, 0, height / 2)]
    u0, v0, u1, v1 = uv
    n.m.face(q, normal, texture, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)], light=1.1)


# The blackboard stands on the north wall, between the hat rack and the door.
BX = -1.55
sheet_on('sc_board', (BX, Y1 - 0.045, F + 1.55), (0, -1, 0), 1.5, 0.94, (0, 0, 1, 320 / 512))
for lo, hi in (((BX - 0.8, F + 1.04), (BX + 0.8, F + 1.08)), ((BX - 0.8, F + 2.02), (BX + 0.8, F + 2.06)),
               ((BX - 0.8, F + 1.08), (BX - 0.75, F + 2.02)), ((BX + 0.75, F + 1.08), (BX + 0.8, F + 2.02))):
    n.box((lo[0], Y1 - 0.06, lo[1]), (hi[0], Y1, hi[1]), 'wood', skip='Y')
n.box((BX - 0.6, Y1 - 0.11, F + 1.01), (BX + 0.6, Y1, F + 1.04), 'wood', skip='Y')
for i in range(3):
    sheet_on('sc_labels', (5.322, 1.65 - i * 0.7, F + 1.46), (-1, 0, 0), 0.4, 0.1, (0, i / 4, 1, (i + 1) / 4))
sheet_on('sc_crows', (4.55, Y0 + 0.012, F + 2.4), (0, 1, 0), 0.52, 0.26)
n.done()

stuff = Kit('floor')
for i in range(90):                                       # loose straw on the floor, thick by the bench and the bales
    near = ((4.3, 1.0), (4.6, -2.8), (1.2, 1.0), (-4.4, -2.9), (2.0, -2.2))[i % 5]
    x, y = near[0] + rng.uniform(-0.8, 0.6), near[1] + rng.uniform(-0.7, 0.7)
    angle = rng.uniform(0, 7)
    dx, dy, z = math.cos(angle) * 0.15, math.sin(angle) * 0.15, F + 0.004 + (i % 9) * 0.0008
    stuff.quad([(x - dy * 0.07, y + dx * 0.07, z), (x + dy * 0.07, y - dx * 0.07, z), (x + dx, y + dy, z)], 'straw', out=(0, 0, 1),
               uvs=((0.3, 0), (0.45, 0), (0.4, 1)))
stuff.done()

# What CJ cannot walk through, in the collision of the model with the dolls.
dolls = p.set_models[False][0]
dolls.collision.boxes += [(*low, *high, 4, 0, 0, 0) for low, high in solid_boxes]

p.change_building(lit, barn.collision)

# ---------------------------------------------------------------------------------------------- what the game needs
ANGLE = math.degrees(math.atan2(barn.rows[0, 1], barn.rows[0, 0]))


def turned_box(x0, y0, x1, y1, z0, z1):
    middle = W((x0 + x1) / 2, (y0 + y1) / 2, z0)
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    return '%.3f,%.3f,%.3f, %.3f,%.3f,%.3f' % (middle[0] - hx, middle[1] - hy, middle[2], middle[0] + hx, middle[1] + hy, middle[2] + z1 - z0)


p.ini = '''[Indoor.ScarecrowBarn]
Box=%s
Rotation=%.2f
Sky=4
Windows=1
''' % (turned_box(X0, Y0, X1, Y1, F - 0.3, 5.5), ANGLE % 180)

# ---------------------------------------------------------------------------------------------- the people
# The maker lives by her day. A farmer comes by to bring one back. In the evening she has her supper at the table behind the coats.
h = life.Home(p)
for name, x, y, z in (('street', 1.6, -5.4, 0.15), ('gate', 1.6, -3.6, F), ('middle', 1.6, -0.6, F), ('bench', 4.15, 0.95, F),
                      ('sew', 1.7, 3.0, F), ('stove', 3.5, 3.25, F), ('north', 0.3, 1.9, F), ('line end', -2.65, 1.45, F),
                      ('corner', -2.6, 3.2, F), ('supper', -3.0, 3.25, F), ('returned', 2.9, -2.35, F), ('look', -1.6, -2.1, F)):
    h.point(name, x, y, z)
h.link('street', 'gate', 'middle', 'bench')
h.link('middle', 'north', 'sew')
h.link('bench', 'stove')
h.link('north', 'line end', 'corner', 'supper')
h.link('gate', 'returned', 'middle')
h.link('middle', 'look', 'gate')
h.spot('sewing', 'sew', (SEW[0], 3.25), (0, 1), 'at_table', F, up=0.1)
h.spot('sacks', 'bench', (4.45, 0.75), (1, 0), 'wash', F)
h.spot('coffee', 'stove', (4.15, 3.35), (1, 0.15), 'stand', F)
h.spot('supper', 'supper', (TABLE[0] + 0.68, TABLE[1]), (-1, 0), 'at_table', F, up=0.1)
h.spot('returned', 'returned', (3.45, -2.35), (1, 0), 'talk', F)
h.spot('admire', 'look', (-2.15, -2.35), (-1, 0.2), 'look', F)
h.away(8.0, -13.0, 0.3)
h.away(-9.0, -12.0, 0.3)
h.person(196, 'woman', {7: 'sewing', 10: 'sacks', 12: 'coffee', 13: 'sewing', 16: 'sacks', 19: 'supper', 22: 'out'})
h.person(158, 'man', {9: 'returned', 11: 'admire', 12: 'out', 15: 'admire', 16: 'returned', 17: 'out'})

p.explain('BCNHL.cs uses a point', 'a passer-by of the mod Urbanize leans on the inner side of the south wall there; the wall stays and we keep the spot free')
p.explain('is turned 115 degrees away from its table', 'the rocking chair stands by the stove and looks into the barn, not at the bench')
p.explain('seats: new at (4.35, -2.35) looks at a wall', 'a straw bale has no back: the doll on it looks the other way, west into the open barn')


class Closed:
    """The barn with the plank wall that we put into its north gateway, for the check that nothing of the room sticks out. Without it,
    a ray from the line between the two gateways leaves on two sides."""
    wall = np.array([W(x, 4.515, z) for x, z in ((GATE[0], 0.0), (GATE[1], 0.0), (GATE[1], HEAD), (GATE[0], HEAD))])
    solid = staticmethod(lambda: np.vstack([p.original.solid(), Closed.wall[[0, 1, 2]][None], Closed.wall[[0, 2, 3]][None]]))
    parts = p.original.parts


p.in_game = Closed
p.street = W(1.6, -5.4, 0.7)
at = lambda x, y: W(x, y, F + 0.5)
p.goals = {'in the gateway': at(1.6, -3.6), 'the middle': at(1.6, -0.6), 'at the bench': at(4.2, 1.0), 'at the sewing machine': at(1.6, 2.4),
           'behind the coats': at(-3.1, 3.2), 'among the family': at(-2.4, -2.9), 'by the crows': at(-3.6, -0.7), 'outside the back door': W(0.0, 5.6, F + 0.5)}
EYES = [W(x, y, F + 1.62) for x, y in ((1.6, -3.5), (1.5, -0.6), (-1.6, -1.5), (-3.8, -0.6), (3.9, 1.0), (0.2, 3.3), (-3.0, 3.3), (2.4, 2.4),
                                        (-4.3, -2.9))]


def shot(eye, target, size=(1600, 1000), fov=80, **options):
    options.setdefault('textures', {'sc_tags': 1024, 'sc_board': 512, 'sc_cloth': 1024, None: 256})
    return scene.picture(p.things(), W(*eye), W(*target), size, fov=fov, **options)


def views():
    Z = F + 1.65
    z0 = barn.position[2]
    return {
        'from_gate': lambda: shot((1.6, -4.2, Z), (0.2, 0.5, F + 0.9), fov=92),
        'west': lambda: shot((-1.3, -0.4, Z), (-5.3, -0.8, F + 0.9), fov=85),
        'family': lambda: shot((-2.6, -1.2, Z), (-4.3, -3.9, F + 0.6), fov=75),
        'door_pair': lambda: shot((1.5, -0.8, Z), (-0.2, -4.0, F + 1.2), fov=75),
        'south_east': lambda: shot((1.8, -0.9, Z), (4.9, -3.2, F + 0.9), fov=80),
        'bench': lambda: shot((2.6, 0.0, Z), (5.4, 1.4, F + 0.9), fov=80),
        'buttons': lambda: shot((4.25, 0.95, Z), (5.45, 0.95, F + 1.45), fov=75),
        'north_east': lambda: shot((1.6, 0.6, Z), (4.0, 3.8, F + 0.8), fov=80),
        'north': lambda: shot((0.6, 0.0, Z), (-0.2, 4.0, F + 1.3), fov=85),
        'board': lambda: shot((BX + 0.1, 2.7, F + 1.6), (BX, 4.3, F + 1.5), fov=65),
        'coats': lambda: shot((-2.5, -0.3, Z), (-4.4, 2.2, F + 1.2), fov=75),
        'corner': lambda: shot((-2.5, 3.0, Z), (-4.9, 3.25, F + 0.8), fov=70),
        'husband': lambda: shot((-3.75, 3.0, F + 1.4), (-5.1, 3.25, F + 0.95), fov=65),
        'rack': lambda: shot((0.4, -0.4, Z), (-2.3, 2.6, F + 2.0), fov=75),
        'crows': lambda: shot((-1.4, -1.9, Z), (-2.6, -0.95, F + 1.5), fov=60),
        'groom': lambda: shot((-0.8, -2.5, Z), (-1.1, -3.85, F + 1.2), fov=60),
        'deputy': lambda: shot((3.6, -2.4, Z), (4.3, -3.9, F + 1.3), fov=65),
        'tuba': lambda: shot((3.6, -1.5, Z), (5.2, -2.8, F + 1.0), fov=65),
        'from_back': lambda: shot((0.0, 3.7, Z), (1.0, -2.0, F + 1.0), fov=92),
        'from_north_east': lambda: shot((4.3, 1.9, Z + 0.2), (-2.5, -1.8, F + 0.8), fov=92),
        'outside_south': lambda: shot((3.0, -12.5, 2.2), (0.8, -3.0, 1.8), fov=65),
        'outside_gate': lambda: shot((1.8, -7.2, 1.9), (0.8, -2.0, 1.2), fov=75),
        'outside_north': lambda: shot((3.5, 11.0, 2.2), (0.8, 3.0, 1.6), fov=65),
        'from_window': lambda: shot((2.3, 6.2, F + 1.6), (1.0, 1.0, F + 0.9), fov=75),
        'plan': lambda: shot((0.0, -0.05, 14.5), (0.0, 0.0, F), (1600, 1300), fov=54, cut=z0 + 3.2, swings=p),
        'table_above': lambda: shot((TABLE[0], TABLE[1] - 0.02, F + 2.6), (TABLE[0], TABLE[1], F), fov=70, cut=z0 + 2.4),
        'sew_above': lambda: shot((SEW[0], 3.45, F + 2.8), (SEW[0], 3.5, F), fov=65, cut=z0 + 2.6),
    }


def sheets(folder):
    all_ = views()
    progress = Image.new('RGB', (1599, 900))
    for i, name in enumerate(('from_gate', 'west', 'crows', 'husband', 'family', 'south_east')):
        picture = all_[name]().crop((207, 0, 1393, 1000)).resize((533, 450), Image.LANCZOS)
        progress.paste(picture, ((i % 3) * 533, (i // 3) * 450))
    progress.save(os.path.join(folder, 'progress.png'))
    all_['plan']().save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'views':
        folder = os.path.join(p.save(), 'tmp')
        os.makedirs(folder, exist_ok=True)
        for name in sys.argv[2:] or list(views()):
            views()[name]().save(os.path.join(folder, name + '.png'))
    elif sys.argv[1:] == ['sheets']:
        sheets(p.save())
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
