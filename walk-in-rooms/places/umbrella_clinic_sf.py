"""A clinic for umbrellas in a steep street of the Queens, San Fierro.

The building (lowqueens2_sfs) has one long painted shop front under a blue awning. We use only the middle of it: the painted double
door and the two windows beside it become real. The shop is two floors high at the front, with about forty open umbrellas under the
ceiling, and a gallery with the ward at the back, reached by an open stair along the north wall.

Everything is in the frame of the building, which is not turned: x goes east, away from the street, y goes north, z up.
The street is on the west side, towards -x."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import life
import scene
import sets
import stairs
import txd
from place import Place

p = Place('UmbrellaClinicSF', 'lowqueens2_sfs', (-2597, 410), 101140)
B = p.building
ORIGIN = B.position

# ---------------------------------------------------------------------------------------------------------------- measures
FACE = -9.28                      # the painted shop front of the building
F0 = -3.32                        # floor of the shop, 8 cm above the painted door step
F1 = F0 + 2.75                    # floor of the gallery
CEIL = 1.95
X0, X1 = -9.02, -0.62             # inner faces of the front and back wall
Y0, Y1 = -3.45, 3.50              # inner faces of the south and north wall
SILL, HEAD = -2.77, 0.22          # the painted windows
SOUTH = (-3.30, -0.97)            # the two window holes, one on each side of the door
NORTH = (0.97, 3.36)
DOOR = (-0.92, 0.92)              # two leaves of 0.95 m
DOOR_HEAD = F0 + 2.07
SIGN = (F0 + 2.12, F0 + 2.62)     # the board with the name over the door
FAN = (F0 + 2.68, HEAD)           # the glass above the board
HINGE_X = -9.14

GX = -3.60                        # the front edge of the gallery
SY = 2.35                         # the open side of the stair
STEPS, TREAD = 16, 0.27
RISE = (F1 - F0) / STEPS
FOOT = GX - (STEPS - 1) * TREAD   # the first riser


def ramp_z(x):
    return F0 + (F1 - F0) * min(1.0, max(0.0, (x - (FOOT - TREAD)) / (GX - FOOT + TREAD)))


def local(x, y, z):
    return p.world((x, y, z))[0]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def centred(d, x, y, text, size, colour, width, name='georgiab'):
    """Text with its middle at (x, y), made smaller until it has a margin in `width`."""
    while d.textlength(text, font=font(size, name)) > width * 0.9:
        size -= 1
    d.text((x, y), text, font=font(size, name), fill=colour, anchor='mm')


for name, archive in (('mp_diner_wood', 'burg_1'), ('whiteceil_int', 'svvgmid')):
    p.texture(name, like=(archive, name))
for name in ('cj_wood1', 'cj_wood5', 'metalic_64'):
    p.texture(name, like=(sets.TEXTURES[name] if name in sets.TEXTURES else 'cj_office', name))
sets.glass(p, 'a51_glass')
grain = np.random.default_rng(3).normal(0, 5, (64, 64, 1))
p.texture('uc_plaster', Image.fromarray(np.clip(np.array((226, 224, 214)) + grain, 0, 255).astype(np.uint8)), plain=True)
p.texture('uc_paint', Image.fromarray(np.clip(np.array((232, 232, 230)) + grain, 0, 255).astype(np.uint8)), plain=True)

# Eight cloths on one sheet. A cell holds one of the eight panels of a canopy: the tip at the top, the hem at the bottom.
CLOTHS = ((196, 40, 36), (232, 182, 36), (38, 96, 168), (46, 128, 76), (128, 62, 140), (226, 108, 34), (30, 30, 34), (214, 92, 128))
BLACK = 6
canopy_sheet = Image.new('RGB', (512, 256))
for i, colour in enumerate(CLOTHS):
    cell = paper((128, 128), colour, 20 + i, 3)
    d = ImageDraw.Draw(cell)
    dark, light = tuple(int(v * 0.55) for v in colour), tuple(min(255, int(v * 1.25) + 18) for v in colour)
    for x in (2, 125):
        d.line((64, 0, x, 127), fill=dark, width=6)
    d.line((64, 0, 64, 127), fill=light, width=2)
    d.line((0, 121, 127, 121), fill=dark, width=3)
    canopy_sheet.paste(cell, (128 * (i % 4), 128 * (i // 4)))
p.texture('uc_cloth', canopy_sheet, plain=True)

# The tags: who, and what is wrong. The last one hangs on the black umbrella for two.
TAGS = (('Mrs. Abbott', 'inside out on the bridge'), ('Mr. Chu', 'afraid of wind'), ('R. Delgado', 'left on tram 9, twice'),
        ('Fr. Nolan', 'two ribs and the spring'), ('Miss Pike', 'bitten by a dog'), ('T. Sato', 'will not close'),
        ('L. Moreau', 'lost its button'), ('no name', 'found in the rain'), ('J. Okafor', 'squeaks'), ('Mrs. Lind', 'clasp. no hurry'))
tags = Image.new('RGB', (1024, 1024), (214, 196, 150))
d = ImageDraw.Draw(tags)
for i, (who, what) in enumerate(TAGS):
    x, y = 512 * (i % 2), 128 * (i // 2)
    d.rectangle((x + 4, y + 4, x + 507, y + 123), fill=(232, 218, 176), outline=(120, 96, 60), width=4)
    d.ellipse((x + 18, y + 52, x + 42, y + 76), fill=(96, 76, 50))
    centred(d, x + 276, y + 40, who, 52, (26, 34, 92), 440, 'segoepr')
    centred(d, x + 276, y + 92, what, 44, (26, 34, 92), 440, 'segoepr')
p.texture('uc_tags', tags)


def sheet_of(name, size, colour, seed, lines, border=(110, 90, 62)):
    """A paper or a board with centred lines: (y, text, size, colour, font)."""
    im = paper(size, colour, seed, 3)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, size[0] - 7, size[1] - 7), outline=border, width=4)
    for y, text, high, ink, face in lines:
        centred(d, size[0] / 2, y, text, high, ink, size[0] - 24, face)
    p.texture(name, im)


INK, GOLD, TEAL = (40, 32, 28), (232, 200, 110), (24, 66, 78)
sheet_of('uc_sign', (1024, 256), TEAL, 1, ((92, 'UMBRELLA CLINIC', 124, GOLD, 'georgiab'),
                                         (196, 'ribs \u00b7 springs \u00b7 handles \u00b7 new covers', 52, (236, 230, 210), 'georgia')), GOLD)
sheet_of('uc_prices', (512, 512), (238, 232, 214), 2,
         ((62, 'ADMISSIONS', 58, INK, 'georgiab'), (150, 'new rib  . . . . . $2.00', 38, INK, 'courbd'),
          (206, 'spring  . . . . . . $1.50', 38, INK, 'courbd'), (262, 'new cover  . . . . $6.00', 38, INK, 'courbd'),
          (318, 'handle  . . . . . . $4.00', 38, INK, 'courbd'), (390, 'Please leave your name', 36, INK, 'georgiai'),
          (440, 'and the complaint.', 36, INK, 'georgiai')))
sheet_of('uc_indoors', (512, 256), (236, 226, 196), 3, ((56, 'No umbrellas to be', 52, (150, 34, 30), 'segoepr'),
                                                       (120, 'opened indoors.', 52, (150, 34, 30), 'segoepr'),
                                                       (200, 'Ours excepted.', 56, (150, 34, 30), 'segoepr')))
sheet_of('uc_borrow', (512, 256), (232, 222, 190), 4, ((60, 'NOBODY CAME BACK', 46, INK, 'georgiab'),
                                                      (136, 'Borrow one on a rainy day.', 40, (26, 34, 92), 'segoepr'),
                                                      (196, 'Bring it back.', 40, (26, 34, 92), 'segoepr')))

# Who borrowed one, with a tick for who brought it back. All but three did.
BORROWERS = ('Ana R.', 'the postman', 'Mr. Feld', 'Kim', 'Old Pete', 'Sister Joan', 'D. Ruiz', 'a sailor', 'Mrs. Hale', 'Tony W.',
             'the Nguyens', 'Carla', 'Mr. Amis', 'June', 'B. Stone', 'the paper boy')
missing = {3, 7, 12}
lent = paper((512, 512), (240, 236, 220), 5, 3)
d = ImageDraw.Draw(lent)
centred(d, 256, 28, 'lent out', 38, INK, 500, 'segoepr')
for i, who in enumerate(BORROWERS):
    y = 68 + 27 * i
    d.line((24, y + 12, 488, y + 12), fill=(150, 170, 196), width=1)
    d.text((40, y), who, font=font(23, 'segoepr'), fill=(26, 34, 92), anchor='lm')
    if i not in missing:
        d.line((420, y - 2, 432, y + 8, 458, y - 11), fill=(40, 110, 56), width=5)
p.texture('uc_lent', lent)

# The page of the ledger about the umbrella for two.
ledger = paper((1024, 512), (238, 232, 208), 6, 3)
d = ImageDraw.Draw(ledger)
d.line((512, 0, 512, 512), fill=(150, 130, 96), width=8)
for y in range(92, 490, 37):
    d.line((30, y + 17, 994, y + 17), fill=(160, 178, 200), width=1)
centred(d, 256, 46, 'LIND  \u00b7  black, two handles', 36, INK, 470, 'segoepr')
REPAIRS = (('May 79', 'rib', 'Mr & Mrs'), ('Nov 80', 'spring', 'Mr & Mrs'), ('Feb 82', 'two ribs', 'Mr & Mrs'), ('Jan 83', 'cover', 'Mr & Mrs'),
           ('Oct 84', 'handle (his)', 'Mr & Mrs'), ('Mar 86', 'rib', 'Mr & Mrs'), ('Dec 86', 'tip', 'Mr & Mrs'), ('Apr 88', 'runner', 'Mr & Mrs'),
           ('Nov 89', 'rib, same one', 'Mr & Mrs'), ('Jan 91', 'handle (hers)', 'Mr & Mrs'), ('Oct 92', 'clasp', 'Mrs'))
for i, (when, what, who) in enumerate(REPAIRS):
    y = 92 + 37 * i
    for x, text in ((40, when), (170, what), (370, who)):
        d.text((x, y), text, font=font(26, 'segoepr'), fill=(26, 34, 92), anchor='lm')
d.text((550, 92), 'no charge.', font=font(34, 'segoepr'), fill=(26, 34, 92), anchor='lm')
p.texture('uc_ledger', ledger)

# The barometer and the rain at the door.
dial = paper((512, 512), (240, 234, 214), 7, 3)
d = ImageDraw.Draw(dial)
d.rectangle((0, 0, 511, 511), outline=(150, 118, 60), width=4)
for i in range(61):
    a = math.radians(-135 + 4.5 * i)
    r = 214 if i % 5 == 0 else 226
    d.line((256 + r * math.sin(a), 256 - r * math.cos(a), 256 + 242 * math.sin(a), 256 - 242 * math.cos(a)), fill=INK, width=4)
for angle, word in ((-108, 'STORMY'), (-55, 'RAIN'), (0, 'CHANGE'), (55, 'FAIR'), (108, 'DRY')):
    a = math.radians(angle)
    centred(d, 256 + 160 * math.sin(a), 256 - 160 * math.cos(a), word, 34, INK, 130)
needle = math.radians(-58)
d.line((256 - 40 * math.sin(needle), 256 + 40 * math.cos(needle), 256 + 190 * math.sin(needle), 256 - 190 * math.cos(needle)),
       fill=(40, 40, 70), width=10)
d.ellipse((238, 238, 274, 274), fill=(150, 118, 60))
p.texture('uc_dial', dial)
chart = paper((512, 512), (240, 238, 228), 8, 2)
d = ImageDraw.Draw(chart)
centred(d, 256, 46, 'RAIN AT OUR DOOR  1992', 34, INK, 500)
for y in range(130, 440, 56):
    d.line((40, y, 492, y), fill=(170, 190, 210), width=2)
for i, (month, high) in enumerate(zip('JFMAMJJASOND', (196, 214, 164, 96, 52, 20, 10, 14, 30, 78, 150, 208))):
    x = 48 + 37 * i
    d.rectangle((x, 440 - high * 1.4, x + 24, 440), fill=(52, 92, 156))
    d.text((x + 12, 470), month, font=font(26), fill=INK, anchor='mm')
p.texture('uc_chart', chart)


# ---------------------------------------------------------------------------------------------------------------- meshes
def hanging_places():
    """(x, y, height of the hem, radius, cloth) of the open umbrellas under the ceiling, no two of them in each other."""
    rng, out = np.random.default_rng(11), []
    for _ in range(6000):
        r = rng.uniform(0.36, 0.52)
        x, y = rng.uniform(-8.55, GX - 0.55), rng.uniform(Y0 + r + 0.03, Y1 - r - 0.03)
        z = rng.uniform(F0 + 2.62, CEIL - 0.45)
        if y + r > SY and z < ramp_z(x + r) + 2.1:      # the head of someone on the stair
            continue
        if any(math.hypot(x - q[0], y - q[1]) < ((r + q[3]) * 0.95 if abs(z - q[2]) < 0.36 else max(r, q[3]) + 0.04) for q in out):
            continue
        cloth = int(rng.integers(0, len(CLOTHS)))
        if cloth == BLACK and rng.random() < 0.7:
            cloth = int(rng.integers(0, BLACK))
        out.append((x, y, z, r, cloth))
        if len(out) == 42:
            break
    return out


HANGING = hanging_places()
TOPS = np.array([(x, y, z) for x, y, z, _, _ in HANGING])
HUES = np.array([CLOTHS[c] for *_, c in HANGING], float)
LAMPS = ((-7.6, -1.7), (-4.75, 1.1), (-5.2, -2.2), (-7.4, 1.5))
UNDER = ((-2.0, -1.8), (-2.0, 1.4))          # the lamps below the gallery
UPPER = ((-2.0, -0.4),)


def room_light(q):
    """The brightness and the colour of a point of the room. Near the umbrellas, the light takes the colour of their cloth."""
    if q[0] > GX and q[2] < F1 - 0.1:
        lamps, height = UNDER, F1 - 0.15 - q[2]
    elif q[0] > GX:
        lamps, height = UPPER, CEIL - q[2]
    else:
        lamps, height = LAMPS, max(0.0, CEIL - q[2]) * 0.45
    near = min(math.hypot(q[0] - x, q[1] - y) for x, y in lamps)
    bright = 0.78 + 0.22 * math.exp(-(near / 2.2) ** 2) - 0.03 * max(0.0, height - 1.5)
    away = np.linalg.norm(TOPS - q, axis=1)
    weight = np.exp(-(away / 1.25) ** 2)
    hue = (weight[:, None] * HUES).sum(0) / max(weight.sum(), 1e-9)
    hue = 0.45 + 0.75 * hue / max(hue.max(), 1)
    share = min(0.62, float(weight.sum()) * 0.34)
    return bright * ((1 - share) + share * hue)


class Mesh:
    """One model of ours from flat faces, with boxes and faces as its collision."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.normal, self.day, self.night = [], [], [], [], [], [], []
        self.textures, self.boxes, self.solid_v, self.solid_t = [], [], [], []

    def face(self, points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, light=1.0, glow=False, outside=False):
        q, n = np.asarray(points, float), np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        turned = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q))) @ n < 0
        if turned:
            q = q[::-1]
        if uv is None:
            across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
            across = across / np.linalg.norm(across)
            uv = np.stack([q @ across, q @ np.cross(across, n)], 1)
            uv = (uv - uv.min(0)) / np.ptp(uv, axis=0) if fit else uv / tile
        else:
            uv = np.asarray(uv, float)[::-1] if turned else np.asarray(uv, float)
        if texture not in self.textures:
            self.textures.append(texture)
        start, m = len(self.v), self.textures.index(texture)
        side = 1.0 if n[2] > 0.7 else 0.84 if n[2] < -0.7 else 0.97 if abs(n[0]) > 0.7 else 0.9
        for c, t in zip(q, uv):
            self.v.append(c)
            self.uv.append(t)
            self.normal.append(n)
            base = np.asarray(colour, float) / 255
            if outside:       # in daylight and at night like the walls of the street
                self.day.append(base * 150 * light)
                self.night.append(base * np.array((52, 56, 72)) * light)
            else:
                k = np.full(3, light) if glow else room_light(c) * side * light
                self.day.append(base * 192 * k)
                self.night.append(base * np.array((170, 162, 148)) * k)
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)

    def stop(self, low, high):
        self.boxes.append((*np.array(low, float), *np.array(high, float), 0, 0, 187, 0))

    def solid(self, ring, both=False):
        """A flat part of the collision."""
        order = ((0, 1, 2), (0, 2, 3)) + (((2, 1, 0), (3, 2, 0)) if both else ())
        for tri in order:
            self.solid_t.append([len(self.solid_v) + i for i in range(3)])
            self.solid_v += [np.array(ring[i], float) for i in tri]

    def box(self, low, high, texture, colour=(255, 255, 255), skip='', stop=False, **kw):
        """A box between two corners. skip: faces to leave out, of 'xXyYzZ' (small letter for the low side)."""
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            normal = np.zeros(3)
            normal[axis] = 2 * side - 1
            self.face(c, normal, texture, colour, **kw)
        if stop:
            self.stop(low, high)

    def rod(self, start, end, radius, texture='metalic_64', colour=(255, 255, 255), sides=4, end_radius=None, caps=False, **kw):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        far = radius if end_radius is None else end_radius
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        for i, (u, v) in enumerate(zip(ring, ring[1:])):
            self.face([a + u * radius, a + v * radius, b + v * far, b + u * far], u + v, texture, colour,
                      uv=[(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], **kw)
        if caps:
            for centre, r, n in ((a, radius, -axis), (b, far, axis)):
                if r > 0.001:
                    self.face([centre + u * r for u in ring[:-1]], n, texture, colour, **kw)

    def tube(self, points, radius, texture, colour=(255, 255, 255), sides=4):
        """A round bar along the points, which all lie in one vertical plane. Its pieces meet without gaps, and both ends are closed."""
        points = [np.asarray(q, float) for q in points]
        steps = [(b - a) / np.linalg.norm(b - a) for a, b in zip(points, points[1:])]
        across = max((np.cross(points[1] - points[0], q - points[0]) for q in points[2:]), key=np.linalg.norm)
        across /= np.linalg.norm(across)
        rings = []
        for i, q in enumerate(points):
            along = steps[max(i - 1, 0)] + steps[min(i, len(steps) - 1)]
            up = np.cross(across, along / np.linalg.norm(along))
            rings.append([q + (across * math.cos(k) + up * math.sin(k)) * radius
                          for k in np.arange(sides) * 2 * math.pi / sides + math.pi / sides])
        for (a, one), (b, two) in zip(zip(points, rings), zip(points[1:], rings[1:])):
            for k in range(sides):
                q = [one[k], one[(k + 1) % sides], two[(k + 1) % sides], two[k]]
                self.face(q, np.mean(q, 0) - (a + b) / 2, texture, colour)
        self.face(rings[0], -steps[0], texture, colour)
        self.face(rings[-1], steps[-1], texture, colour)

    def ball(self, centre, size, texture, colour, sides=6, rings=4, **kw):
        """A rounded body with the half sizes `size` along x, y and z."""
        c, s = np.asarray(centre, float), np.asarray(size, float)

        def at(i, j):
            a, b = 2 * math.pi * i / sides, -math.pi / 2 + math.pi * j / rings
            return c + s * (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))
        for i in range(sides):
            for j in range(rings):
                q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
                if j == 0:
                    q = q[1:]
                elif j == rings - 1:
                    q = q[:3]
                self.face(q, (np.mean(q, 0) - c) / s ** 2, texture, colour, 0.3, **kw)

    def make(self, name):
        day, night = (np.hstack([np.clip(np.array(k), 0, 255), np.full((len(k), 1), 255)]).astype(np.uint8) for k in (self.day, self.night))
        part = dff.Part(np.array(self.v), self.t, self.mat, [dff.material(n) for n in self.textures], np.array(self.uv),
                        np.array(self.normal), day, night)
        c = col.Collision('new', 0)
        c.boxes = self.boxes
        if self.solid_t:
            c.add_faces(np.array(self.solid_v), np.array(self.solid_t), 0)
        return p.make([part], (0, 0, 0), c, name=name)


def rects(u0, u1, v0, v1, holes, step=0.8):
    """The rectangle without the holes, as rectangles no larger than `step`, so that the light can change across it."""
    def cuts(low, high, extra):
        edges = sorted({low, high, *(min(max(q, low), high) for q in extra)})
        out = [edges[0]]
        for a, b in zip(edges, edges[1:]):
            n = max(1, math.ceil((b - a) / step - 1e-6))
            out += [a + (b - a) * (i + 1) / n for i in range(n)]
        return out
    us = cuts(u0, u1, [q for h in holes for q in h[:2]])
    vs = cuts(v0, v1, [q for h in holes for q in h[2:]])
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(m, axis, at, facing, u0, u1, z0, z1, texture, holes=(), colour=(255, 255, 255), **kw):
    normal = np.zeros(3)
    normal[axis] = facing
    for a, b, c, d in rects(u0, u1, z0, z1, holes):
        m.face([(at, u, z) if axis == 0 else (u, at, z) for u, z in ((a, c), (b, c), (b, d), (a, d))], normal, texture, colour, **kw)


def flat(m, x0, x1, y0, y1, z, up, texture, colour=(255, 255, 255), step=0.8, **kw):
    for a, b, c, d in rects(x0, x1, y0, y1, (), step):
        m.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, up), texture, colour, **kw)


def card(m, centre, normal, width, height, texture, cell=None, **kw):
    """A flat paper or board with its whole picture, or with one cell (column, row, columns, rows) of it."""
    c, n = np.asarray(centre, float), np.asarray(normal, float)
    n = n / np.linalg.norm(n)
    up = np.array((0, 0, 1.0)) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
    up = up - n * (up @ n)
    up /= np.linalg.norm(up)
    right = np.cross(up, n)
    q = [c - right * width / 2 - up * height / 2, c + right * width / 2 - up * height / 2,
         c + right * width / 2 + up * height / 2, c - right * width / 2 + up * height / 2]
    i, j, columns, rows = cell or (0, 0, 1, 1)
    uv = [((i + u) / columns, (j + v) / rows) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))]
    m.face(q, n, texture, uv=uv, **kw)


# ---------------------------------------------------------------------------------------------------------------- umbrellas
WOOD_COLOURS = ((196, 140, 88), (120, 82, 56), (230, 196, 140), (70, 52, 44))


def crook(m, top, towards, colour, size=1.0):
    """The bent handle below the point `top`, curving towards the direction `towards`."""
    top, side = np.asarray(top, float), np.array((*towards, 0.0))
    side /= np.linalg.norm(side)
    down = np.array((0, 0, -1.0))
    points = [top + (side * (1 - math.cos(a)) + down * math.sin(a)) * 0.055 * size for a in (0, math.pi / 3, 2 * math.pi / 3, math.pi)]
    m.tube(points, 0.016 * size, 'cj_wood5', colour)


def canopy(m, tip, radius, cloth, axis=(0, 0, 1), turn=0.0):
    """An open dome of eight panels, seen from above and from below. tip: its highest point. axis: where the tip points."""
    tip, n = np.asarray(tip, float), np.asarray(axis, float)
    n = n / np.linalg.norm(n)
    x = np.cross(n, (0, 1.0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(n, x)
    ring = [x * math.cos(a + turn) + y * math.sin(a + turn) for a in np.arange(9) * math.pi / 4]
    mid = [tip - n * radius * 0.17 + u * radius * 0.66 for u in ring]
    hem = [tip - n * radius * 0.46 + u * radius for u in ring]
    i, j = cloth % 4, cloth // 4

    def uv(u, v):
        return (i + u) / 4, (j + v) / 2
    for k in range(8):
        out = ring[k] + ring[k + 1]
        for q, t in (((tip, mid[k], mid[k + 1]), (uv(0.5, 0.01), uv(0.17, 0.66), uv(0.83, 0.66))),
                     ((mid[k], hem[k], hem[k + 1], mid[k + 1]), (uv(0.17, 0.66), uv(0.01, 0.99), uv(0.99, 0.99), uv(0.83, 0.66)))):
            normal = np.cross(np.asarray(q[1]) - q[0], np.asarray(q[2]) - q[0])
            if normal @ (out + n) < 0:
                normal = -normal
            m.face(q, normal, 'uc_cloth', uv=t, glow=True, light=0.92)
            # From below, the lamps shine through the cloth.
            m.face(q, -normal, 'uc_cloth', uv=t, glow=True, light=1.22)


def open_umbrella(m, x, y, hem, radius, cloth, turn):
    tip = np.array((x, y, hem + radius * 0.46))
    canopy(m, tip, radius, cloth, turn=turn)
    foot = tip - (0, 0, radius * 0.95)
    wood = WOOD_COLOURS[int(turn * 10) % 4]
    m.rod(foot, tip + (0, 0, 0.05), 0.011, 'metalic_64', (150, 150, 155))
    crook(m, foot, (math.cos(turn), math.sin(turn)), wood)
    for n in ((1, 0, 0), (-1, 0, 0)):
        m.face([tip + (0, -0.004, 0.05), tip + (0, 0.004, 0.05), (x, y + 0.004, CEIL), (x, y - 0.004, CEIL)], n, 'metalic_64',
               (90, 90, 94), 0.5)


def shut_umbrella(m, low, high, cloth, towards=(1, 0), colour=WOOD_COLOURS[0]):
    """A closed umbrella from its tip `low` to the top of its stick `high`, where the handle is."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    d = high - low
    i, j = cloth % 4, cloth // 4
    belly, neck = low + d * 0.56, low + d * 0.74
    before = len(m.uv)
    m.rod(low + d * 0.08, belly, 0.012, 'uc_cloth', sides=6, end_radius=0.055)
    m.rod(belly, neck, 0.055, 'uc_cloth', sides=6, end_radius=0.014)
    for k in range(before, len(m.uv)):
        u, v = m.uv[k]
        m.uv[k] = ((i + 0.08 + 0.84 * u) / 4, (j + 0.1 + 0.8 * v) / 2)
    m.rod(low, low + d * 0.08, 0.007)
    m.rod(neck, high, 0.011, 'cj_wood5', colour)
    u = d / np.linalg.norm(d)
    side = np.array((*towards, 0.0))
    side /= np.linalg.norm(side)
    points = [high + (side * (1 - math.cos(a)) + u * math.sin(a)) * 0.05 for a in (0, math.pi / 3, 2 * math.pi / 3, math.pi)]
    for a, b in zip(points, points[1:]):
        m.rod(a, b, 0.015, 'cj_wood5', colour)


def tag(m, at, who, normal=(-1, 0, 0), wide=0.2):
    """A tag on a string below the point `at`."""
    at = np.asarray(at, float)
    n = np.asarray(normal, float)
    middle = at - (0, 0, 0.09)
    m.rod(at, middle + (0, 0, 0.02), 0.002, colour=(60, 56, 50))
    card(m, middle + n * 0.004, n, wide, wide / 4, 'uc_tags', cell=(who % 2, who // 2, 2, 8), light=1.15)
    m.face([middle + (0, -wide / 2, -wide / 8), middle + (0, wide / 2, -wide / 8), middle + (0, wide / 2, wide / 8),
            middle + (0, -wide / 2, wide / 8)], -n, 'uc_paint', (222, 206, 164))


# ---------------------------------------------------------------------------------------------------------------- the building
parts = B.parts
for low, high in (((-9.6, -3.34, SILL), (-8.6, 3.42, HEAD)), ((-9.6, -1.352, F0 - 0.07), (-8.6, 1.312, SILL + 0.001))):
    parts = [cut.part(q, low, high) for q in parts]
solid = cut.collision(B.collision, (-9.36, Y0, F0 - 0.3), (X1, Y1, CEIL))
solid = cut.collision(solid, (-9.6, -3.34, F0 + 0.01), (-9.359, 3.42, CEIL))
# The collision of the four painted steps before the door is a slope. We replace it with steps, which people can walk up.
solid = cut.collision(solid, (-10.35, -1.352, F0 - 1.5), (-9.359, 1.312, F0 + 0.01))
for i in range(4):
    x = -10.32 + 0.28 * i
    solid.boxes.append((x, -1.35, F0 - 1.3, -9.36 if i == 3 else x + 0.28, 1.31, F0 - 0.59 + 0.17 * i, 0, 0, 187, 0))
p.change_building(parts, solid)

# The building has no walls below the ground at its back and at its north end: the land behind it is 3 m higher than our floor, and the
# next house stands against its north end. The check for points outside the building needs walls on three sides of a point, so we give
# it these two.
low_x, high_x, south, north = -9.3, 11.3, -10.15, 10.15
closing = p.world([(high_x, south, F0 - 0.4), (high_x, north, F0 - 0.4), (high_x, north, 1.8), (high_x, south, 1.8),
                   (low_x, north, F0 - 0.4), (high_x, north, F0 - 0.4), (high_x, north, 1.8), (low_x, north, 1.8)])
before, closed = p.in_game, copy.copy(p.in_game)
walls = np.array([closing[[a + 4 * i, b + 4 * i, c + 4 * i]] for i in range(2) for a, b, c in ((0, 1, 2), (0, 2, 3))])
closed.solid = lambda: np.vstack([before.solid(), walls])
p.in_game = closed

# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
HOLES = [(*SOUTH, SILL, HEAD), (*NORTH, SILL, HEAD), (*DOOR, F0, DOOR_HEAD), (*DOOR, *FAN)]
SAGE, DARKWOOD = (206, 218, 204), (168, 134, 108)
RAIL_Z = F0 + 0.95
for axis, at, facing, a, b, holes in ((0, X0, 1, Y0, Y1, HOLES), (0, X1, -1, Y0, Y1, ()), (1, Y0, 1, X0, X1, ()), (1, Y1, -1, X0, X1, ())):
    wall(shell, axis, at, facing, a, b, RAIL_Z, CEIL, 'uc_plaster', holes, SAGE, tile=1.5)
    wall(shell, axis, at, facing, a, b, F0, RAIL_Z, 'cj_wood1', holes, DARKWOOD, tile=1.2)
# The dado rail, and a skirting on the gallery.
for axis, at, facing, a, b, z in ((0, X1, -1, Y0, Y1, RAIL_Z), (1, Y0, 1, X0, X1, RAIL_Z), (1, Y1, -1, X0, X1, RAIL_Z)):
    lo, hi = sorted((at, at + facing * 0.025))
    shell.box((lo, a, z - 0.03) if axis == 0 else (a, lo, z - 0.03), (hi, b, z + 0.02) if axis == 0 else (b, hi, z + 0.02), 'cj_wood5')
for low, high in (((X1 - 0.02, Y0, F1), (X1, Y1, F1 + 0.12)), ((GX, Y0, F1), (X1, Y0 + 0.02, F1 + 0.12)), ((GX, Y1 - 0.02, F1), (X1, Y1, F1 + 0.12))):
    shell.box(low, high, 'cj_wood1', (130, 100, 80), skip='z')
shell.stop((X0 - 0.2, Y0 - 0.15, F0), (X1 + 0.15, Y0, CEIL))
shell.stop((X0 - 0.2, Y1, F0), (X1 + 0.15, Y1 + 0.15, CEIL))
shell.stop((X1, Y0, F0), (X1 + 0.15, Y1, CEIL))
# The front wall around the holes.
for a, b, c, d in rects(Y0, Y1, F0, CEIL, HOLES, 20):
    shell.stop((FACE + 0.01, a, c), (X0, b, d))
flat(shell, X0, X1, Y0, Y1, F0, 1, 'mp_diner_wood', (222, 196, 168), tile=1.6)
shell.stop((X0 - 0.3, Y0, F0 - 0.2), (X1, Y1, F0))
flat(shell, X0, X1, Y0, Y1, CEIL, -1, 'whiteceil_int', (236, 232, 222), tile=2.0)
shell.stop((X0, Y0, CEIL), (X1, Y1, CEIL + 0.1))
# The gallery: its floor, its ceiling below and its front edge.
flat(shell, GX, X1, Y0, Y1, F1, 1, 'mp_diner_wood', (190, 160, 134), tile=1.6)
flat(shell, GX, X1, Y0, Y1, F1 - 0.15, -1, 'whiteceil_int', (224, 218, 204), tile=2.0)
wall(shell, 0, GX, -1, Y0, Y1, F1 - 0.15, F1, 'cj_wood5', tile=0.8)
shell.stop((GX, Y0, F1 - 0.15), (X1, Y1, F1))
# Reveals from our front wall out to the painted front of the building.
for (y0, y1), z0, z1 in ((SOUTH, SILL, HEAD), (NORTH, SILL, HEAD), (DOOR, F0, DOOR_HEAD), (DOOR, *FAN)):
    for y, f in ((y0, 1), (y1, -1)):
        shell.face([(FACE, y, z0), (X0, y, z0), (X0, y, z1), (FACE, y, z1)], (0, f, 0), 'uc_paint', (150, 170, 176))
    shell.face([(FACE, y0, z1), (X0, y0, z1), (X0, y1, z1), (FACE, y1, z1)], (0, 0, -1), 'uc_paint', (150, 170, 176))
    shell.face([(FACE, y0, z0), (X0, y0, z0), (X0, y1, z0), (FACE, y1, z0)], (0, 0, 1), 'cj_wood5')
# A sill board inside each window.
for y0, y1 in (SOUTH, NORTH):
    shell.box((X0, y0 - 0.04, SILL - 0.035), (X0 + 0.07, y1 + 0.04, SILL + 0.005), 'cj_wood5', skip='x')
# Lamps: flat ones below the gallery, shades on cords above the umbrellas and in the ward.
for x, y in UNDER:
    shell.box((x - 0.22, y - 0.22, F1 - 0.19), (x + 0.22, y + 0.22, F1 - 0.15), 'metalic_64', (170, 170, 170), skip='Z')
    shell.face([(x - 0.18, y - 0.18, F1 - 0.192), (x + 0.18, y - 0.18, F1 - 0.192), (x + 0.18, y + 0.18, F1 - 0.192),
                (x - 0.18, y + 0.18, F1 - 0.192)], (0, 0, -1), 'uc_paint', (255, 238, 190), glow=True, light=1.3)
for x, y, z in [(x, y, CEIL - 0.12) for x, y in LAMPS] + [(x, y, CEIL - 0.3) for x, y in UPPER]:
    shell.rod((x, y, z), (x, y, CEIL), 0.008, colour=(60, 56, 52))
    shell.rod((x, y, z - 0.1), (x, y, z), 0.2, 'uc_paint', (78, 110, 96), sides=8, end_radius=0.06, caps=True)
    shell.face([(x + 0.18 * math.cos(a), y + 0.18 * math.sin(a), z - 0.102) for a in np.arange(8) * math.pi / 4], (0, 0, -1),
               'uc_paint', (255, 238, 190), glow=True, light=1.3)
# The doormat.
flat(shell, -9.0, -8.3, -0.6, 0.6, F0 + 0.004, 1, 'uc_paint', (86, 74, 60), step=2)
shell.make('ar_uc_shell')

# ---------------------------------------------------------------------------------------------------------------- the front
front, panes = Mesh(), Mesh()
BLUE = (92, 140, 168)         # the paint of the building
FRAME = (196, 200, 204)
SHINE = [(0.02, 0.02), (0.5, 0.02), (0.5, 0.5), (0.02, 0.5)]


def skin(y0, y1, z0, z1, colour=BLUE, x=FACE):
    front.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (-1, 0, 0), 'uc_paint', colour, outside=True)
    front.stop((x, y0, z0), (x + 0.02, y1, z1))


# What the cut takes away besides the holes.
for y0, y1, z0, z1 in ((-3.36, SOUTH[0], SILL, HEAD), (SOUTH[1], DOOR[0], F0 - 0.07, HEAD), (DOOR[1], NORTH[0], F0 - 0.07, HEAD),
                       (NORTH[1], 3.44, SILL, HEAD), (DOOR[0], DOOR[1], DOOR_HEAD, FAN[0]), (-1.352, SOUTH[1], F0 - 0.07, SILL),
                       (NORTH[0], 1.312, F0 - 0.07, SILL)):
    if z1 - z0 > 0.001 and y1 - y0 > 0.001:
        skin(y0, y1, z0, z1)


# The ledge on the low wall below the windows, and the sides of that wall beside the door.
for y0, y1 in ((-3.36, -1.34), (1.30, 3.44)):
    flat(front, -9.49, FACE, y0, y1, SILL, 1, 'uc_paint', BLUE, step=4, outside=True)
for y, f in ((-1.351, 1), (1.311, -1)):
    front.face([(-9.49, y, F0 - 0.07), (FACE, y, F0 - 0.07), (FACE, y, SILL), (-9.49, y, SILL)], (0, f, 0), 'uc_paint', BLUE,
               outside=True)


skin(3.36, 3.52, SILL, HEAD, x=FACE + 0.02)


def pane(y0, y1, z0, z1, bars=()):
    ring = [(X0 - 0.14, y0, z0), (X0 - 0.14, y1, z0), (X0 - 0.14, y1, z1), (X0 - 0.14, y0, z1)]
    for n in ((-1, 0, 0), (1, 0, 0)):
        panes.face(ring, n, 'a51_glass', uv=SHINE, outside=True)
    panes.stop((X0 - 0.15, y0, z0), (X0 - 0.13, y1, z1))
    edge = 0.045
    frame = [((y0, z0), (y1, z0 + edge)), ((y0, z1 - edge), (y1, z1)), ((y0, z0 + edge), (y0 + edge, z1 - edge)),
             ((y1 - edge, z0 + edge), (y1, z1 - edge))] + [((y - 0.025, z0 + edge), (y + 0.025, z1 - edge)) for y in bars]
    for (a, c), (b, d) in frame:
        front.box((X0 - 0.19, a, c), (X0 - 0.11, b, d), 'uc_paint', FRAME, outside=True)


pane(*SOUTH, SILL, HEAD, bars=(-1.38,))
pane(*NORTH, SILL, HEAD, bars=(1.38,))
pane(*DOOR, *FAN, bars=(0.0,))
# The board with the name over the door.
front.box((FACE - 0.05, DOOR[0] - 0.04, SIGN[0]), (FACE, DOOR[1] + 0.04, SIGN[1]), 'uc_paint', (200, 170, 100), skip='X', outside=True)
card(front, (FACE - 0.055, 0, (SIGN[0] + SIGN[1]) / 2), (-1, 0, 0), 1.84, 0.46, 'uc_sign', outside=True, light=1.25)
card(front, (X0 + 0.005, 0, (SIGN[0] + SIGN[1]) / 2), (1, 0, 0), 0.84, 0.42, 'uc_indoors')
# The threshold between the painted step and the floor. It ends where the reveal of the door begins.
front.face([(-9.48, DOOR[0], F0 - 0.09), (-9.48, DOOR[1], F0 - 0.09), (-9.48, DOOR[1], F0), (-9.48, DOOR[0], F0)], (-1, 0, 0),
           'metalic_64', outside=True)
flat(front, -9.48, FACE, DOOR[0], DOOR[1], F0, 1, 'metalic_64', step=2, outside=True)
front.solid([(-9.48, DOOR[0], F0), (X0, DOOR[0], F0), (X0, DOOR[1], F0), (-9.48, DOOR[1], F0)])
# A red umbrella on an iron arm below the awning, as the sign that people see along the street.
front.rod((FACE, 2.25, -0.02), (-10.25, 2.25, -0.02), 0.022, colour=(50, 46, 44), outside=True)
front.rod((-10.05, 2.25, -0.02), (-10.05, 2.25, -0.2), 0.006, colour=(50, 46, 44), outside=True)
start = len(front.v)
canopy(front, (-10.05, 2.25, -0.2), 0.5, 0)
for i in range(start, len(front.v)):
    front.day[i] = front.day[i] * 0.8
    front.night[i] = front.night[i] * 0.45
front.rod((-10.05, 2.25, -0.72), (-10.05, 2.25, -0.18), 0.012, outside=True)
crook(front, (-10.05, 2.25, -0.72), (0, 1), WOOD_COLOURS[0])
front.make('ar_uc_front').outside = True
panes.make('ar_uc_panes').outside = True
for t in p.room[-1:]:
    t.flags = 0x200004

# ---------------------------------------------------------------------------------------------------------------- hanging umbrellas
sky = Mesh()
for i, (x, y, z, r, cloth) in enumerate(HANGING):
    open_umbrella(sky, x, y, z, r, cloth, 0.37 * i)
sky.make('ar_uc_sky')

# ---------------------------------------------------------------------------------------------------------------- the stair
stair = Mesh()
for k in range(1, STEPS + 1):
    xa, xb, z = FOOT + (k - 1) * TREAD, FOOT + k * TREAD, F0 + k * RISE
    if k < STEPS:
        flat(stair, xa, xb, SY, Y1, z, 1, 'cj_wood5', step=2)
        stair.face([(xa, SY, F0), (xb, SY, F0), (xb, SY, z), (xa, SY, z)], (0, -1, 0), 'cj_wood1', (150, 120, 98), 1.2)
    stair.face([(xa, SY, z - RISE), (xa, Y1, z - RISE), (xa, Y1, z), (xa, SY, z)], (-1, 0, 0), 'cj_wood1', (150, 120, 96), 0.9)
stair.face([(GX - TREAD, SY, F0), (GX, SY, F0), (GX, SY, F1 - RISE), (GX - TREAD, SY, F1 - RISE)], (0, -1, 0), 'cj_wood1',
           (150, 120, 98), 1.2)
stair.face([(GX, SY, F0), (GX, Y1, F0), (GX, Y1, F1 - 0.15), (GX, SY, F1 - 0.15)], (1, 0, 0), 'cj_wood1', (150, 120, 98), 1.2)
stair.solid([(GX, SY, F0), (GX, Y1, F0), (GX, Y1, F1 - 0.15), (GX, SY, F1 - 0.15)], both=True)
ramp = [(FOOT - TREAD, SY, F0), (GX, SY, F1), (GX, Y1, F1), (FOOT - TREAD, Y1, F0)]
stair.solid(ramp)
stair.solid([(FOOT, SY, F0), (GX, SY, F0), (GX, SY, F1 + 0.9), (FOOT, SY, F0 + 1.1)], both=True)
RY = SY - 0.035
stair.rod((FOOT, RY, F0 + RISE + 0.9), (GX, RY, F1 + 0.93), 0.032, 'cj_wood5', sides=6)
for k in range(1, STEPS, 2):
    x = FOOT + (k - 0.5) * TREAD
    stair.rod((x, RY, F0 + k * RISE - 0.05), (x, RY, ramp_z(x) + 0.93), 0.014, colour=(70, 62, 56))
for x, z in ((FOOT, F0), (GX + 0.01, F0)):
    top = z + 1.15 if x == FOOT else F1 + 1.05
    stair.rod((x, RY, z), (x, RY, top), 0.05, 'cj_wood5', sides=6, caps=True)
# The rail of the gallery.
stair.rod((GX + 0.04, Y0, F1 + 0.95), (GX + 0.04, SY, F1 + 0.95), 0.035, 'cj_wood5', sides=6)
for y in np.arange(Y0 + 0.1, SY - 0.1, 0.19):
    stair.rod((GX + 0.04, y, F1), (GX + 0.04, y, F1 + 0.95), 0.014, colour=(70, 62, 56))
stair.solid([(GX + 0.04, Y0, F1), (GX + 0.04, SY, F1), (GX + 0.04, SY, F1 + 1.0), (GX + 0.04, Y0, F1 + 1.0)], both=True)
# A door to the cupboard under the stair.
stair.box((-4.62, SY - 0.02, F0), (-3.86, SY, F0 + 1.5), 'cj_wood5', (190, 150, 120), skip='Yz')
stair.ball((-3.96, SY - 0.035, F0 + 0.95), (0.025, 0.02, 0.025), 'metalic_64', (200, 180, 120))
stair.make('ar_uc_stair')
stairs.add(p, (FOOT - TREAD, (SY + Y1) / 2, F0), (GX, (SY + Y1) / 2, F1), Y1 - SY, STEPS)


# ---------------------------------------------------------------------------------------------------------------- furniture
def table(m, x0, x1, y0, y1, top, floor, colour=(176, 130, 92), legs=0.05):
    m.box((x0, y0, top - 0.045), (x1, y1, top), 'cj_wood5', colour)
    for x in (x0 + 0.03, x1 - 0.03 - legs):
        for y in (y0 + 0.03, y1 - 0.03 - legs):
            m.box((x, y, floor), (x + legs, y + legs, top - 0.045), 'cj_wood1', (140, 104, 78), skip='zZ')
    m.stop((x0, y0, floor), (x1, y1, top))


def chair(m, x, y, floor, facing, colour):
    """A painted wooden chair. facing: the direction in which someone on it looks, as (x, y)."""
    f = np.array((*facing, 0.0))
    s = np.array((-f[1], f[0], 0.0))
    at = lambda a, b, z: np.array((x, y, floor + z)) + s * a + f * b

    def block(a0, a1, b0, b1, z0, z1):
        q = np.array([at(a0, b0, z0), at(a1, b1, z1)])
        m.box(q.min(0), q.max(0), 'uc_paint', colour)
    block(-0.22, 0.22, -0.22, 0.22, 0.41, 0.45)
    for a in (-0.2, 0.16):
        block(a, a + 0.04, 0.17, 0.21, 0, 0.41)
        block(a, a + 0.04, -0.22, -0.18, 0, 0.92)
    block(-0.16, 0.16, -0.215, -0.185, 0.74, 0.9)
    for a in (-0.07, 0.05):
        block(a, a + 0.025, -0.21, -0.19, 0.45, 0.74)
    m.stop((x - 0.23, y - 0.23, floor), (x + 0.23, y + 0.23, floor + 0.92))


shop = Mesh()
# The counter where umbrellas are admitted.
CX0, CX1, CY0, CY1 = -4.95, -4.35, -2.35, 0.05
TOP = F0 + 0.95
shop.box((CX0 + 0.04, CY0, F0), (CX1, CY1, TOP - 0.05), 'cj_wood1', (150, 112, 86), skip='zZ')
shop.box((CX0 - 0.04, CY0 - 0.04, TOP - 0.05), (CX1 + 0.02, CY1 + 0.04, TOP), 'cj_wood5')
for k in range(3):
    y = CY0 + 0.1 + 0.77 * k
    shop.box((CX0 + 0.025, y, F0 + 0.14), (CX0 + 0.04, y + 0.66, TOP - 0.18), 'uc_paint', (70, 112, 104), skip='X')
shop.stop((CX0, CY0, F0), (CX1, CY1, TOP))
# Three that came in today lie on it, the handle over the front edge, each with its tag.
for y, cloth, who in ((-1.98, 2, 0), (-1.2, 1, 1), (-0.42, 3, 2)):
    shut_umbrella(shop, (CX0 + 0.55, y + 0.24, TOP + 0.05), (CX0 - 0.09, y - 0.06, TOP + 0.05), cloth, (0, -1), WOOD_COLOURS[who])
    tag(shop, (CX0 - 0.11, y - 0.08, TOP + 0.02), who, wide=0.26)
# The bell and the admission book.
shop.ball((CX0 + 0.2, -1.6, TOP + 0.015), (0.055, 0.055, 0.04), 'metalic_64', (232, 200, 120))
shop.box((-4.62, -0.95, TOP), (-4.4, -0.62, TOP + 0.04), 'cj_wood1', (110, 50, 44), skip='z')
card(shop, (-4.51, -0.785, TOP + 0.042), (0, 0, 1), 0.3, 0.2, 'uc_paint')

# The iron stand of the healed ones, ready to be fetched.
IRON = (52, 50, 52)
SX0, SX1, SY0, SY1 = -4.95, -4.6, 0.35, 1.27
for z in (F0 + 0.12, F0 + 0.62):
    for a, b in (((SX0, SY0), (SX1, SY0)), ((SX1, SY0), (SX1, SY1)), ((SX1, SY1), (SX0, SY1)), ((SX0, SY1), (SX0, SY0))):
        shop.rod((*a, z), (*b, z), 0.012, colour=IRON)
for x in (SX0, SX1):
    for y in (SY0, SY1):
        shop.rod((x, y, F0), (x, y, F0 + 0.66), 0.016, colour=IRON)
for i in range(5):
    y = SY0 + 0.1 + 0.18 * i
    x = SX0 + (0.1 if i % 2 else 0.22)
    shut_umbrella(shop, (x, y, F0 + 0.1), (x, y, F0 + 1.02), (i * 3 + 4) % 8, (-1, 0), WOOD_COLOURS[i % 4])
    if i % 2 == 0:
        tag(shop, (x - 0.1, y, F0 + 1.02), 5 + i // 2, wide=0.17)
shop.stop((SX0, SY0, F0), (SX1, SY1, F0 + 1.05))

# The repair bench along the south wall, with ribs, springs, silk and a vice.
BX0, BX1, BY = -7.45, -5.3, -2.95
BTOP = F0 + 0.76
table(shop, BX0, BX1, Y0 + 0.02, BY, BTOP, F0)
for i in range(7):
    y = -3.35 + 0.035 * i
    shop.rod((-7.35, y, BTOP + 0.008), (-6.75, y + 0.06, BTOP + 0.008), 0.004, colour=(170, 172, 178))
for i, x in enumerate((-6.55, -6.45, -6.36, -6.28)):
    shop.rod((x, -3.25, BTOP), (x, -3.25, BTOP + 0.05 + 0.01 * i), 0.022, colour=(186, 170, 130), sides=6, caps=True)
canopy(shop, (-5.72, -3.12, BTOP + 0.2), 0.3, 4, axis=(0.25, 0.25, 1))
shop.box((-5.48, -3.02, BTOP), (-5.36, -2.9, BTOP + 0.09), 'metalic_64', (90, 96, 110), skip='z')
for i, cloth in enumerate((0, 2, 5)):
    c = CLOTHS[cloth]
    shop.rod((-7.36, -3.05 + 0.075 * i, BTOP + 0.036), (-6.86, -3.05 + 0.075 * i, BTOP + 0.036), 0.035, 'uc_paint', c, sides=6, caps=True)
chair(shop, -6.35, -2.1, F0, (0, -1), (74, 116, 150))

# The wall of handles above the bench: carved heads and a hand, and rows of plain crooks.
WY = Y0 + 0.03
shop.box((BX0, Y0, F0 + 1.15), (BX1, WY, F0 + 2.35), 'cj_wood1', (196, 160, 124), skip='y')
EYE, BILL = (24, 20, 18), (232, 148, 38)
HZ = F0 + 2.02


def peg(x, z, colour):
    """The neck of a carved handle: a short shaft with a brass ring, on a hook of the board."""
    shop.rod((x, WY + 0.05, z - 0.3), (x, WY + 0.05, z - 0.06), 0.017, 'cj_wood5', colour, sides=6)
    shop.rod((x, WY + 0.05, z - 0.12), (x, WY + 0.05, z - 0.09), 0.022, 'metalic_64', (232, 196, 110), sides=6)
    shop.rod((x, WY, z - 0.22), (x, WY + 0.06, z - 0.22), 0.008)


# Each head looks towards +x, so we see it from the side.
x = -7.12                                       # a duck
peg(x, HZ, (150, 104, 70))
shop.ball((x, WY + 0.05, HZ), (0.07, 0.05, 0.062), 'uc_paint', (58, 118, 82))
shop.rod((x + 0.05, WY + 0.05, HZ - 0.012), (x + 0.15, WY + 0.05, HZ - 0.028), 0.028, 'uc_paint', BILL, sides=4, end_radius=0.012, caps=True)
shop.ball((x + 0.02, WY + 0.098, HZ + 0.015), (0.011, 0.008, 0.011), 'uc_paint', EYE, rings=2)
x = -6.63                                       # a dog
peg(x, HZ, (110, 80, 58))
shop.ball((x, WY + 0.05, HZ), (0.066, 0.052, 0.062), 'uc_paint', (170, 118, 72))
shop.ball((x + 0.075, WY + 0.05, HZ - 0.022), (0.052, 0.032, 0.03), 'uc_paint', (196, 150, 102))
shop.ball((x + 0.125, WY + 0.05, HZ - 0.012), (0.014, 0.018, 0.014), 'uc_paint', EYE)
shop.ball((x - 0.025, WY + 0.1, HZ - 0.02), (0.028, 0.012, 0.062), 'uc_paint', (92, 58, 36))
shop.ball((x + 0.028, WY + 0.098, HZ + 0.018), (0.01, 0.008, 0.01), 'uc_paint', EYE, rings=2)
x = -6.12                                       # a horse
peg(x, HZ, (92, 62, 44))
BAY_COAT = (138, 82, 46)
shop.rod((x - 0.01, WY + 0.05, HZ - 0.09), (x + 0.02, WY + 0.05, HZ + 0.04), 0.038, 'uc_paint', BAY_COAT, sides=6, end_radius=0.034, caps=True)
shop.ball((x + 0.03, WY + 0.05, HZ + 0.045), (0.05, 0.038, 0.046), 'uc_paint', BAY_COAT)
shop.rod((x + 0.04, WY + 0.05, HZ + 0.045), (x + 0.135, WY + 0.05, HZ - 0.035), 0.036, 'uc_paint', BAY_COAT, sides=6, end_radius=0.021, caps=True)
for off in (-0.022, 0.022):
    shop.rod((x + 0.005, WY + 0.05 + off, HZ + 0.075), (x - 0.005, WY + 0.05 + off * 1.2, HZ + 0.135), 0.014, 'uc_paint', BAY_COAT, end_radius=0.001)
shop.rod((x - 0.045, WY + 0.05, HZ - 0.08), (x - 0.02, WY + 0.05, HZ + 0.09), 0.016, 'uc_paint', (46, 30, 22), end_radius=0.01)
shop.ball((x + 0.05, WY + 0.086, HZ + 0.06), (0.009, 0.007, 0.009), 'uc_paint', EYE, rings=2)
x = -5.6                                        # a hand
peg(x, HZ, (64, 46, 38))
IVORY = (232, 216, 184)
shop.ball((x, WY + 0.05, HZ - 0.01), (0.048, 0.026, 0.055), 'uc_paint', IVORY)
for i in range(4):
    a = (-0.033 + 0.022 * i)
    shop.rod((x + a, WY + 0.05, HZ + 0.025), (x + a * 1.25, WY + 0.05, HZ + 0.115 - 0.012 * abs(i - 1.4)), 0.011, 'uc_paint', IVORY, sides=5, caps=True)
shop.rod((x + 0.035, WY + 0.05, HZ - 0.03), (x + 0.085, WY + 0.05, HZ + 0.035), 0.012, 'uc_paint', IVORY, sides=5, caps=True)
for i in range(9):
    x = -7.25 + 0.235 * i
    top = np.array((x, WY + 0.04, F0 + 1.55))
    bend = [top + (np.array((1, 0, 0)) * (1 - math.cos(a)) + np.array((0, 0, 1)) * math.sin(a)) * 0.05 for a in np.arange(5) * math.pi / 4]
    shop.tube([top - (0, 0, 0.22), *bend], 0.015, 'cj_wood5', WOOD_COLOURS[i % 4], sides=5)

# The bench for those who wait, under the south window.
shop.box((-9.0, -3.15, F0 + 0.4), (-8.6, -1.45, F0 + 0.45), 'cj_wood5', skip='')
for y in (-3.1, -2.32, -1.55):
    shop.box((-8.98, y, F0), (-8.62, y + 0.05, F0 + 0.4), 'cj_wood1', (130, 96, 72), skip='zZ')
shop.stop((-9.0, -3.15, F0), (-8.6, -1.45, F0 + 0.45))
# Under the north window: a low zinc tray where wet ones drip.
ZINC = (150, 158, 164)
for low, high in (((-8.98, 1.45, F0), (-8.55, 2.2, F0 + 0.02)), ((-8.98, 1.45, F0), (-8.95, 2.2, F0 + 0.12)),
                  ((-8.58, 1.45, F0), (-8.55, 2.2, F0 + 0.12)), ((-8.98, 1.45, F0), (-8.55, 1.48, F0 + 0.12)),
                  ((-8.98, 2.17, F0), (-8.55, 2.2, F0 + 0.12))):
    shop.box(low, high, 'metalic_64', ZINC, skip='z')
shut_umbrella(shop, (-8.88, 1.55, F0 + 0.06), (-8.68, 2.1, F0 + 0.1), 5, (1, 0))
shut_umbrella(shop, (-8.66, 1.6, F0 + 0.06), (-8.9, 2.12, F0 + 0.11), 7, (-1, 0), WOOD_COLOURS[2])
shop.stop((-8.98, 1.45, F0), (-8.55, 2.2, F0 + 0.12))

# The corner of those that nobody came back for: a half barrel full of them.
BAR = (-1.25, -2.85)
shop.rod((*BAR, F0), (*BAR, F0 + 0.55), 0.34, 'cj_wood1', (150, 112, 84), sides=10, end_radius=0.4)
for z in (F0 + 0.1, F0 + 0.48):
    shop.rod((*BAR, z), (*BAR, z + 0.04), 0.352 + 0.06 * (z - F0), 'metalic_64', IRON, sides=10, end_radius=0.355 + 0.06 * (z - F0))
around = [np.array((math.cos(a), math.sin(a), 0)) for a in np.arange(11) * math.pi / 5]
for u, v in zip(around, around[1:]):
    foot, rim = np.array((*BAR, F0 + 0.2)), np.array((*BAR, F0 + 0.55))
    shop.face([foot + u * 0.33, foot + v * 0.33, rim + v * 0.37, rim + u * 0.37], -(u + v), 'cj_wood1', (96, 72, 54))
    shop.face([rim + u * 0.37, rim + v * 0.37, rim + v * 0.4, rim + u * 0.4], (0, 0, 1), 'cj_wood1', (150, 112, 84))
shop.face([(BAR[0] + 0.33 * u[0], BAR[1] + 0.33 * u[1], F0 + 0.2) for u in around[:-1]], (0, 0, 1), 'cj_wood1', (60, 44, 32))
for i in range(9):
    a = 2.4 * i
    r = 0.09 + 0.022 * i
    low = (BAR[0] + 0.5 * r * math.cos(a), BAR[1] + 0.5 * r * math.sin(a), F0 + 0.3)
    high = (BAR[0] + r * 1.25 * math.cos(a), BAR[1] + r * 1.25 * math.sin(a), F0 + 1.0 + 0.04 * (i % 3))
    shut_umbrella(shop, low, high, (i * 5 + 2) % 8, (math.cos(a), math.sin(a)), WOOD_COLOURS[i % 4])
shop.stop((BAR[0] - 0.4, BAR[1] - 0.4, F0), (BAR[0] + 0.4, BAR[1] + 0.4, F0 + 1.1))
card(shop, (-1.3, Y0 + 0.03, F0 + 1.55), (0, 1, 0), 0.8, 0.4, 'uc_borrow')
card(shop, (X1 - 0.012, -2.75, F0 + 1.45), (-1, 0, 0), 0.52, 0.65, 'uc_lent')

# The back wall: prices, the barometer, shelves of spare parts.
card(shop, (X1 - 0.012, -0.95, F0 + 1.65), (-1, 0, 0), 0.8, 0.8, 'uc_prices')
shop.rod((X1, 0.45, F0 + 1.68), (X1 - 0.05, 0.45, F0 + 1.68), 0.26, 'cj_wood5', sides=12, caps=True)
ring = [(X1 - 0.058, 0.45 + 0.21 * math.cos(a), F0 + 1.68 + 0.21 * math.sin(a)) for a in np.arange(16) * math.pi / 8]
shop.face(ring, (-1, 0, 0), 'uc_dial', uv=[(0.5 - 0.49 * math.cos(a), 0.5 - 0.49 * math.sin(a)) for a in np.arange(16) * math.pi / 8], light=1.1)
shop.box((X1 - 0.04, 0.41, F0 + 1.1), (X1, 0.49, F0 + 1.43), 'cj_wood5', skip='X')
# The rain chart hangs on the side of the stair.
card(shop, (-5.45, SY - 0.014, F0 + 0.95), (0, -1, 0), 0.62, 0.62, 'uc_chart')
for z in (F0 + 0.55, F0 + 1.05, F0 + 1.55):
    shop.box((X1 - 0.3, 1.2, z), (X1, 3.0, z + 0.035), 'cj_wood5', skip='X')
for y in (1.2, 2.96):
    shop.box((X1 - 0.3, y, F0), (X1, y + 0.04, F0 + 1.585), 'cj_wood1', (130, 100, 80), skip='Xz')
rng = np.random.default_rng(5)
for z in (F0 + 0.585, F0 + 1.085, F0 + 1.585):
    y = 1.28
    while y < 2.75:
        wide, high = rng.uniform(0.14, 0.3), rng.uniform(0.09, 0.2)
        if rng.random() < 0.55:
            tint = [(176, 146, 108), (150, 160, 150), (120, 70, 56), (196, 184, 150)][int(rng.integers(4))]
            shop.box((X1 - 0.26, y, z), (X1 - 0.05, min(y + wide, 2.92), z + high), 'uc_paint', tint, skip='zX')
        else:
            for k in range(2):
                shop.rod((X1 - 0.16, y + 0.06 + 0.11 * k, z), (X1 - 0.16, y + 0.06 + 0.11 * k, z + high), 0.045, 'uc_paint',
                         CLOTHS[int(rng.integers(8))], sides=6, caps=True)
            wide = 0.24
        y += wide + 0.05
shop.stop((X1 - 0.3, 1.2, F0), (X1, 3.0, F0 + 1.6))
shop.make('ar_uc_shop')

# ---------------------------------------------------------------------------------------------------------------- the ward
ward = Mesh()
# The table where the doctor operates: a sheet, and one with its cover off.
table(ward, -3.0, -1.6, Y0 + 0.02, -2.75, F1 + 0.82, F1)
ward.box((-2.95, Y0 + 0.05, F1 + 0.82), (-1.65, -2.78, F1 + 0.828), 'uc_paint', (236, 236, 230), skip='z')
hub = np.array((-2.3, -3.08, F1 + 1.02))
ward.rod((-2.8, -3.08, F1 + 0.85), (-1.9, -3.08, F1 + 1.14), 0.012)
for k in range(8):
    a = k * math.pi / 4 + 0.2
    ward.rod(hub + (0.12, 0, 0.04), hub + (-0.13, 0.27 * math.cos(a), 0.2 * math.sin(a) - 0.02), 0.005, colour=(60, 60, 64))
# Healing ones hang by their handles from a rail at the back.
ward.rod((X1 - 0.08, -2.3, F1 + 1.55), (X1 - 0.08, -0.5, F1 + 1.55), 0.015, colour=IRON)
for y in (-2.3, -0.5):
    ward.rod((X1, y, F1 + 1.55), (X1 - 0.1, y, F1 + 1.55), 0.012, colour=IRON)
for i, y in enumerate((-2.1, -1.75, -1.4, -1.05, -0.72)):
    shut_umbrella(ward, (X1 - 0.08, y, F1 + 0.62), (X1 - 0.08, y, F1 + 1.54), (i * 3 + 1) % 8, (0, 1), WOOD_COLOURS[(i + 1) % 4])
    if i in (1, 3):
        tag(ward, (X1 - 0.16, y, F1 + 1.45), 3 if i == 1 else 8, wide=0.17)
# The desk with the ledger.
DESK = F1 + 0.74
table(ward, -1.1, X1 - 0.01, 0.3, 1.55, DESK, F1)
card(ward, (-0.83, 0.92, DESK + 0.006), (0, 0, 1), 0.56, 0.35, 'uc_ledger', light=1.1)
ward.rod((-0.75, 1.38, DESK), (-0.75, 1.38, DESK + 0.3), 0.012, colour=(150, 128, 80))
ward.rod((-0.75, 1.38, DESK + 0.28), (-0.75, 1.38, DESK + 0.4), 0.11, 'uc_paint', (78, 110, 96), sides=8, end_radius=0.05, caps=True)
chair(ward, -1.68, 0.92, F1, (1, 0), (162, 66, 56))
# The black umbrella for two: one wide cover, two sticks, two handles, and one name on the tag.
TWO = np.array((-3.0, -0.65, F1))
ward.rod(TWO, TWO + (0, 0, 0.04), 0.3, 'cj_wood1', (120, 90, 70), sides=8, caps=True)
ward.rod(TWO + (0, 0, 0.04), TWO + (0, 0, 0.55), 0.025, colour=IRON)
ward.box(TWO + (-0.05, -0.2, 0.55), TWO + (0.05, 0.2, 0.6), 'cj_wood1', (120, 90, 70))
canopy(ward, TWO + (0, 0, 2.43), 0.66, BLACK)      # its hem is above the head of anyone who walks under it
for side in (-1, 1):
    ward.rod(TWO + (0, 0.12 * side, 0.6), TWO + (0, 0.05 * side, 2.45), 0.013, colour=(150, 150, 155))
    crook(ward, TWO + (0, 0.12 * side, 0.62), (0, side), WOOD_COLOURS[1 if side < 0 else 0], 1.2)
tag(ward, TWO + (0.07, 0.13, 0.55), 9, (1, 0, 0), wide=0.26)
ward.stop(TWO + (-0.3, -0.3, 0), TWO + (0.3, 0.3, 0.6))
# The stove with the kettle.
ward.box((-1.22, 2.75, F1), (X1 - 0.02, 3.4, F1 + 0.8), 'uc_paint', (212, 214, 208), skip='z', stop=True)
for y in (2.92, 3.22):
    ward.rod((-0.93, y, F1 + 0.8), (-0.93, y, F1 + 0.815), 0.11, 'metalic_64', (60, 60, 64), sides=10, caps=True)
ward.rod((-0.93, 2.92, F1 + 0.815), (-0.93, 2.92, F1 + 0.97), 0.1, 'metalic_64', (170, 60, 50), sides=10, end_radius=0.07, caps=True)
ward.rod((-1.0, 2.92, F1 + 0.89), (-1.11, 2.92, F1 + 0.99), 0.015, colour=(170, 60, 50))
for z in (F1 + 0.62, F1 + 0.66):
    ward.rod((-1.235, 2.85, z), (-1.235, 3.3, z), 0.008)
# A shelf of silk on the north wall.
ward.box((-2.6, Y1 - 0.28, F1 + 1.3), (-1.5, Y1, F1 + 1.335), 'cj_wood5', skip='Y')
for i in range(7):
    x = -2.5 + 0.15 * i
    ward.rod((x, Y1 - 0.27, F1 + 1.4), (x, Y1 - 0.02, F1 + 1.4), 0.062, 'uc_paint', CLOTHS[(i * 3) % 8], sides=8, caps=True)
ward.make('ar_uc_ward')
sets.cup(p, (-0.72, 0.45, DESK), 180, colour=(236, 232, 220), mug=True, seed=3)

# ---------------------------------------------------------------------------------------------------------------- doors
p.door('shop_narrow', (HINGE_X, -0.95, F0), 90)
p.door('shop_narrow', (HINGE_X, 0.95, F0), -90)

# ---------------------------------------------------------------------------------------------------------------- settings
low, high = local(X0 - 0.2, Y0, F0 - 0.2), local(X1, Y1, CEIL + 0.3)
# The crown of the elm at the corner would reach into the room.
p.move('elmsparse_hi', (-2572.30, 414.40), (0, -2.5, 0))
p.ini = '''[Indoor.UmbrellaClinicSF]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Umbrella Clinic
Sky=4
Windows=1
''' % (*np.minimum(low, high), *np.maximum(low, high))

# ---------------------------------------------------------------------------------------------------------------- people
h = life.Home(p)
for name, x, y, z in (('street', -10.9, 0.45, F0 - 0.69), ('step', -9.45, 0.45, F0 - 0.08), ('inside', -8.3, 0.45, F0),
                      ('middle', -7.2, 0.4, F0), ('by the bench', -7.3, -2.0, F0), ('bench side', -7.0, -2.62, F0), ('desk side', -1.5, 0.15, F1), ('at the counter', -5.55, -1.0, F0),
                      ('passage', -5.5, 1.75, F0), ('past', -3.9, 1.75, F0), ('behind', -3.85, -1.0, F0), ('corner', -2.1, -1.9, F0),
                      ('foot', -8.35, 2.9, F0), ('low', FOOT, 2.9, ramp_z(FOOT)), ('halfway', -5.6, 2.9, ramp_z(-5.6)),
                      ('top', -3.15, 2.9, F1), ('up', -2.55, 1.9, F1), ('by the desk', -2.45, 0.35, F1), ('ward', -1.9, -1.7, F1)):
    h.point(name, x, y, z)
h.link('street', 'step', 'inside', 'middle', 'passage', 'past', 'behind', 'corner')
h.link('inside', 'by the bench', 'bench side')
h.link('by the desk', 'desk side')
h.link('middle', 'by the bench', 'at the counter', 'middle')
h.link('middle', 'foot', 'low', 'halfway', 'top', 'up', 'by the desk', 'ward')
h.spot('bench', 'bench side', (-6.35, -2.1), (0, -1), 'at_table', F0, up=0.08)
h.spot('serving', 'behind', (-3.95, -1.0), (-1, 0), 'stand', F0)
h.spot('admitting', 'at the counter', (-5.35, -1.2), (1, 0), 'talk', F0)
h.spot('waiting', 'by the bench', (-8.8, -2.2), (1, 0), 'sit', F0, up=0.08)
h.spot('borrowing', 'corner', (-1.6, -2.15), (0.4, -1), 'look', F0)
h.spot('handles', 'by the bench', (-7.25, -2.3), (0.3, -1), 'look', F0)
h.spot('ledger', 'desk side', (-1.68, 0.92), (1, 0), 'at_table', F1, up=0.08)
h.spot('operating', 'ward', (-2.3, -2.35), (0, -1), 'stand', F1)
h.spot('for two', 'ward', (-2.45, -0.65), (-1, 0), 'look', F1)
h.spot('weather', 'street', (-10.8, -0.9), (-1, 0), 'stand', F0 - 0.92)
h.away(-11.2, -21.0, F0 - 3.9)
h.away(-11.2, 19.0, F0 + 0.0)
h.person(70, 'man', {0: 'out', 7: 'weather', 8: 'serving', 11: 'operating', 13: 'ledger', 14: 'serving', 19: 'for two', 20: 'ledger',
                     22: 'out'})
h.person(59, 'man', {0: 'out', 8: 'bench', 12: 'out', 13: 'bench', 16: 'operating', 17: 'bench', 19: 'out'})
# Customers come when the shop opens and again after work.
h.person(55, 'woman', {0: 'out', 8: 'admitting', 9: 'waiting', 10: 'out', 15: 'borrowing', 16: 'out', 17: 'admitting', 18: 'borrowing',
                       19: 'out'})
h.person(14, 'man', {0: 'out', 8: 'waiting', 9: 'admitting', 10: 'handles', 11: 'out', 17: 'waiting', 18: 'admitting', 19: 'out'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = local(-10.9, 0.0, F0 - 0.5)
p.opening((-9.49, DOOR[0], F0), (X0 + 0.02, DOOR[1], DOOR_HEAD), 0)
p.opening((FACE - 0.01, DOOR[0], FAN[0]), (X0 + 0.02, DOOR[1], FAN[1]), 0)
for y0, y1 in (SOUTH, NORTH):
    p.opening((FACE - 0.01, y0, SILL), (X0 + 0.02, y1, HEAD), 0)
GROUND = {'inside the door': (-8.3, 0.0), 'at the counter': (-5.45, -1.0), 'behind the counter': (-3.9, -1.0), 'at the bench': (-6.9, -2.3),
          'at the barrel': (-1.9, -2.3), 'at the back wall': (-1.4, -0.3), 'at the stand': (-5.4, 0.8), 'foot of the stair': (-8.2, 2.9),
          'at the shelves': (-1.45, 2.1)}
ABOVE = {'top of the stair': (-3.2, 2.9), 'at the desk': (-1.9, 0.7), 'at the table': (-2.3, -2.3), 'at the umbrella for two': (-2.1, -0.55),
         'at the stove': (-1.8, 2.9)}
p.goals = {n: local(x, y, F0 + 0.2) for n, (x, y) in GROUND.items()}
p.goals.update({n: local(x, y, F1 + 0.2) for n, (x, y) in ABOVE.items()})
EYES = [local(x, y, F0 + 1.6) for x, y in ((-8.4, 0.0), (-7.0, -1.5), (-6.5, 1.0), (-5.4, -1.0), (-3.0, -1.5), (-2.0, 1.5))] \
    + [local(x, y, F1 + 1.6) for x, y in ((-3.0, 2.8), (-2.0, -1.5), (-1.8, 1.8))]


p.explain('without a visible floor', 'the shop is two floors high, and the gallery looks down into it over a rail')
p.explain('through a hole of 30', 'the shop is two floors high, and the gallery has a rail all along its open edge')
p.explain('sill: no floor or ground is visible in or before the door opening', 'the street door, seen from the height of the gallery')
p.explain('people walk through ar_uc_sky', 'the umbrellas hang from the ceiling, higher than the head of someone on the floor')


def look(eye, target, size=(1600, 1000), fov=80, **kw):
    kw.setdefault('textures', {'uc_tags': 1024, 'uc_ledger': 1024, 'uc_lent': 512, 'uc_prices': 512, 'uc_sign': 1024, 'uc_indoors': 512,
                               'uc_borrow': 512, 'uc_chart': 512, 'uc_dial': 512, None: 256})
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


E0, E1 = F0 + 1.65, F1 + 1.65
VIEWS = {'street': ((-21.0, -8.0, -1.0), (-9.3, 0.3, -1.4), 62),
         'front': ((-17.5, 0.0, -2.0), (-9.3, 0.0, -1.3), 58),
         'from the door': ((-8.7, 0.3, E0), (-3.0, -0.5, F0 + 1.6), 92),
         'umbrellas': ((-8.6, -0.3, F0 + 1.6), (-5.0, 0.3, 0.9), 92),
         'counter': ((-6.7, 0.7, E0), (-3.5, -1.4, F0 + 0.8), 75),
         'tags': ((-5.75, -1.2, F0 + 1.55), (-4.95, -1.2, F0 + 0.8), 70),
         'bench': ((-5.6, -0.9, E0), (-6.7, -3.4, F0 + 1.1), 75),
         'handles': ((-6.35, -1.9, F0 + 1.8), (-6.35, -3.4, F0 + 1.7), 70),
         'waiting': ((-6.6, 0.2, E0), (-8.9, -2.3, F0 + 0.6), 80),
         'window north': ((-6.6, 0.0, E0), (-9.0, 2.3, F0 + 0.7), 80),
         'under gallery': ((-4.0, 1.7, E0), (-0.7, -0.7, F0 + 1.1), 90),
         'barrel': ((-3.3, -0.9, F0 + 1.6), (-0.9, -3.0, F0 + 0.9), 80),
         'shelves': ((-3.6, 0.2, F0 + 1.6), (-0.8, 2.4, F0 + 1.0), 80),
         'stair': ((-8.6, 0.6, E0), (-4.6, 2.9, F0 + 1.6), 82),
         'rain chart': ((-5.3, 0.7, F0 + 1.5), (-5.0, 2.4, F0 + 0.9), 75),
         'down': ((-3.35, 0.4, E1), (-7.0, -0.8, F0 + 0.8), 92),
         'ward': ((-3.0, 2.6, E1), (-1.4, -2.0, F1 + 0.7), 90),
         'for two': ((-1.3, -1.6, F1 + 1.55), (-2.8, -0.45, F1 + 0.85), 75),
         'desk': ((-2.4, 1.9, E1), (-0.7, 0.6, F1 + 0.7), 72),
         'ledger': ((-1.35, 0.92, F1 + 1.45), (-0.9, 0.92, F1 + 0.72), 65),
         'stove': ((-3.0, 0.6, E1), (-1.0, 3.2, F1 + 0.9), 80),
         'door inside': ((-5.6, -0.6, E0), (-9.1, 0.2, F0 + 1.5), 85)}


def plan(z, size=(900, 900)):
    return scene.picture([t for t in p.things() if t.name != 'ar_uc_sky'] + door_marks(), local(-5.0, 0.0, z + 9.0), local(-5.0, 0.0, z - 3), size, 56, cut=ORIGIN[2] + z,
                         up=(1, 0, 0))


def door_marks():
    import swings
    return swings.marks(p)


def pictures_out():
    folder = p.save()
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    wanted = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--view=')]
    for name, (eye, target, fov) in VIEWS.items():
        if not wanted or name in wanted[0].split(','):
            look(eye, target, (1600, 1000), fov).save(os.path.join(tmp, name.replace(' ', '_') + '.png'))
    if wanted:
        return
    out = Image.new('RGB', (1600, 668), (20, 20, 20))
    for i, name in enumerate(('front', 'from the door', 'counter', 'down', 'handles', 'for two')):
        out.paste(Image.open(os.path.join(tmp, name.replace(' ', '_') + '.png')).resize((533, 333), Image.LANCZOS),
                  (533 * (i % 3), 335 * (i // 3)))
    out.save(os.path.join(folder, 'progress.png'))
    both = Image.new('RGB', (1800, 900), (20, 20, 20))
    for i, z in enumerate((F0 + 2.2, F1 + 2.0)):
        both.paste(plan(z), (900 * i, 0))
    both.save(os.path.join(folder, 'plan.png'))


if __name__ == '__main__':
    for thing in p.things():     # txd fails when two threads unpack the same new texture
        for part in thing.parts:
            for material in part.materials:
                if material['texture']:
                    txd.image(thing.archive, material['texture'])
    if '--quick' not in sys.argv:
        print('\n'.join(p.check(EYES)) or 'every check passed')
    pictures_out()
    print(p.save(), 'numbers used:', p.used)
