"""The shop of a clockmaker in the north of Downtown, San Fierro, with his room above it.

The building is one long block of Victorian houses (vicstuff_sfe67). We use only the house at its south-west corner: the painted
garage becomes a shop front with a bay window, with a small window of the room upstairs above it, and the painted door beside it
becomes the shop door. Below is the shop with the workbench in the window. A stair along the back wall leads to the room where the
clockmaker sleeps, cooks and repairs the works of the clock of the city hall.

Everything is in the frame of the building, which is not turned: x goes east, away from the street, y goes north, z up.
The street with the shop is on the west side, towards -x."""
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
import moving
import pictures
import scene
import sets
import stairs
import txd
from place import Place

p = Place('ClockmakerSF', 'vicstuff_sfe67', (-1839, 1145), 100320)
B = p.building
ORIGIN = B.position

# ---------------------------------------------------------------------------------------------------------------- measures
FACE = -32.2266                  # the brick front of the building
PAVE = -1.457                    # the pavement
F0 = -1.40                       # floor of the shop
F1 = 1.45                        # floor upstairs
C0, C1 = F1 - 0.15, F1 + 2.45    # the two ceilings
X0, X1 = -31.95, -27.35          # inner faces of the front and back wall
Y0, Y1 = -26.9, -17.9            # inner faces of the south and north wall
GARAGE = (-26.089, -22.223)      # the painted garage, which the shop front takes
PAINTED_DOOR = (-20.347, -18.403)   # both 3 mm wider than the recesses of the building, so no slit stays
RECESS_TOP = 2.51                # the top of both painted things
BAY = (-25.65, -22.65)           # the opening of the bay window in the wall
BAY_FRONT = (-25.3, -23.0)       # its front pane
BAY_X = FACE - 0.47
BAY_SILL, BAY_HEAD = F0 + 0.95, F0 + 2.3
DOOR = (-19.85, -18.96)          # the opening of the shop door
DOOR_HEAD = F0 + 2.07
FAN = (F0 + 2.14, F0 + 2.40)     # the light over the door
UP = (-25.3, -23.0)              # the window upstairs
UP_SILL, UP_HEAD = F1 + 0.6, F1 + 1.4
# The stair: along the back wall, it rises towards the south.
SX = -28.45                      # its open side
STEPS, TREAD = 17, 0.25
RISE = (F1 - F0) / STEPS
FOOT = -19.0                     # the first riser
TOP = FOOT - (STEPS - 1) * TREAD  # the last riser, the floor upstairs starts here
WELL = FOOT                      # the north end of the opening upstairs
RAMP_LOW, RAMP_HIGH = FOOT + TREAD, TOP


def local(x, y, z):
    return p.world((x, y, z))[0]


def ramp_z(y):
    return F0 + (F1 - F0) * min(1.0, max(0.0, (RAMP_LOW - y) / (RAMP_LOW - RAMP_HIGH)))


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


for name, archive in (('ah_wpaper12', 'sweetsmain'), ('mp_diner_wood', 'burg_1'), ('whiteceil_int', 'svvgmid'), ('cj_wood5', 'cj_office')):
    p.texture(name, like=(archive, name))
for name in ('cj_wood1', 'metalic_64', 'ab_rug', 'ah_curtains1'):
    p.texture(name, like=(sets.TEXTURES[name], name))
p.texture('cm_brick', like=(B.archive, 'sl_vicbrikwall01'))
sets.glass(p, 'a51_glass')
p.texture('cm_white', Image.new('RGB', (16, 16), (244, 242, 236)), plain=True)
grain = np.random.default_rng(3).normal(0, 7, (1, 64, 1)) + np.random.default_rng(4).normal(0, 3, (64, 64, 1))
p.texture('cm_paint', Image.fromarray(np.clip(np.array((225, 225, 222)) + grain, 0, 255).astype(np.uint8)), plain=True)
p.texture('cm_brass', Image.fromarray(np.clip(np.array((200, 164, 82)) + grain * 1.6, 0, 255).astype(np.uint8)), plain=True)

ROMAN = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')
ARABIC = ('12', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11')


def dial(size, face, ink, numbers, rim, time, hand=None, seconds=False, small=False):
    """A round clock face with all its numbers and both hands, on a square of the colour of its rim."""
    big = size * 2
    im = Image.new('RGB', (big, big), rim)
    d = ImageDraw.Draw(im)
    c, k = big / 2, big / 512
    d.ellipse((8 * k, 8 * k, big - 8 * k, big - 8 * k), fill=face, outline=tuple(int(v * 0.6) for v in rim), width=int(6 * k))

    def at(angle, r):
        return c + r * k * math.sin(angle), c - r * k * math.cos(angle)
    for i in range(60):
        a = math.radians(6 * i)
        d.line((at(a, 232 if i % 5 else 224), at(a, 240)), fill=ink, width=int((3 if i % 5 else 9) * k))
    for i, text in enumerate(numbers):
        one = 50 if len(text) > 3 else 58 if len(text) > 2 else 72
        d.text(at(math.radians(30 * i), 180), text, font=font(int(one * k), 'arialbd'), fill=ink, anchor='mm')
    hour, minute = time
    for angle, length, wide in ((math.radians(30 * (hour % 12) + minute / 2), 108, 22), (math.radians(6 * minute), 158, 14)):
        d.line((at(angle + math.pi, 30), at(angle, length)), fill=hand or ink, width=int(wide * k))
    d.ellipse((c - 16 * k, c - 16 * k, c + 16 * k, c + 16 * k), fill=hand or ink)
    return im.resize((size, size), Image.LANCZOS)


# Sixteen faces in one texture. The wall clocks all show a different time around a quarter past four.
CREAM, WHITE_FACE, BLACK, GOLD, BLUE = (238, 228, 200), (244, 244, 238), (34, 32, 30), (204, 168, 86), (40, 56, 104)
DARKWOOD, REDWOOD, OAK, BRASSRIM, STEEL = (66, 40, 24), (110, 48, 30), (150, 106, 62), (178, 144, 74), (170, 172, 176)
FACES = [(CREAM, BLACK, ROMAN, DARKWOOD, (4, 12)), (WHITE_FACE, BLACK, ARABIC, BLACK, (4, 21)), (BLACK, CREAM, ARABIC, BRASSRIM, (4, 7)),
         (GOLD, BLACK, ROMAN, REDWOOD, (4, 26)), (WHITE_FACE, BLUE, ROMAN, BRASSRIM, (4, 3)), (CREAM, BLACK, ARABIC, OAK, (4, 31)),
         (WHITE_FACE, BLACK, ARABIC, (150, 40, 34), (4, 15)), (CREAM, REDWOOD, ROMAN, OAK, (4, 9)), (BLUE, WHITE_FACE, ARABIC, STEEL, (4, 24)),
         (WHITE_FACE, BLACK, ROMAN, STEEL, (3, 58)), (CREAM, BLACK, ARABIC, DARKWOOD, (4, 28)), ((206, 214, 196), BLACK, ARABIC, BLACK, (4, 18)),
         (BLACK, GOLD, ROMAN, DARKWOOD, (4, 1))]
TRUE, STOPPED, WATCH = 13, 14, 15     # the regulator, a watch of the earthquake, a watch in the counter
atlas = Image.new('RGB', (1024, 1024))
for i, (face, ink, numbers, rim, time) in enumerate(FACES):
    atlas.paste(dial(256, face, ink, numbers, rim, time), (256 * (i % 4), 256 * (i // 4)))
for i, one in ((TRUE, dial(256, WHITE_FACE, BLACK, ROMAN, BRASSRIM, (4, 17), hand=BLACK)),
               (STOPPED, dial(256, CREAM, BLACK, ROMAN, (150, 140, 120), (5, 12))),
               (WATCH, dial(256, WHITE_FACE, BLACK, ARABIC, GOLD, (10, 8)))):
    atlas.paste(one, (256 * (i % 4), 256 * (i // 4)))
p.texture('cm_faces', atlas)
p.texture('cm_great', dial(512, (232, 224, 198), (30, 26, 22), ROMAN, (60, 70, 66), (11, 38)), plain=False)

sign = paper((1024, 128), (30, 58, 46), 1, 3)
d = ImageDraw.Draw(sign)
d.rectangle((8, 8, 1015, 119), outline=(208, 176, 96), width=5)
centred(d, 512, 40, 'E. MOSS  \u00b7  CLOCKMAKER', 60, (226, 198, 118), 1010)
centred(d, 512, 93, 'EVERYTHING THAT TICKS', 48, (238, 228, 196), 1010)
p.texture('cm_sign', sign)
hours = paper((512, 128), (30, 58, 46), 2, 3)
d = ImageDraw.Draw(hours)
d.rectangle((6, 6, 505, 121), outline=(208, 176, 96), width=4)
centred(d, 256, 48, 'WATCHES \u00b7 CLOCKS', 46, (226, 198, 118), 500)
centred(d, 256, 96, '8 to 6, closed Sunday', 32, (226, 214, 180), 500, 'georgia')
p.texture('cm_hours', hours)

# Tickets on a string, one for each repair: eight in one texture.
TICKETS = (('Mrs. Dahl', 'cuckoo, says 13'), ('L. Brennan', 'mantel, spring'), ('K. Okada', 'alarm, bell'), ('Pat Ruiz', 'wrist, glass'),
           ('Fr. Keane', 'vestry clock'), ('J. Mbeki', 'stop watch'), ('Miss Lund', "mother's brooch"), ('Harbour office', 'barograph'))
tags = Image.new('RGB', (512, 512), (208, 190, 146))
d = ImageDraw.Draw(tags)
for i, (who, what) in enumerate(TICKETS):
    x, y = 256 * (i % 2), 128 * (i // 2)
    d.rectangle((x + 3, y + 3, x + 252, y + 124), fill=(226, 210, 164), outline=(120, 96, 60), width=3)
    d.ellipse((x + 10, y + 54, x + 30, y + 74), fill=(90, 70, 46))
    centred(d, x + 140, y + 44, who, 36, (28, 34, 84), 222, 'segoepr')
    centred(d, x + 140, y + 92, what, 28, (28, 34, 84), 222, 'segoepr')
p.texture('cm_tags', tags)
names = Image.new('RGB', (1024, 256), (44, 26, 34))
d = ImageDraw.Draw(names)
LOST = (('J. Harlan', 'ferry pilot'), ('Clara Vogel', 'piano teacher'), ('A. Ferreira', 'baker'), ('Tom Quill', 'aged nine'),
        ('Mei Chow', 'seamstress'), ('no name', 'Kearny Street'))
for i, (who, what) in enumerate(LOST):
    x, y = 341 * (i % 3), 128 * (i // 3)
    d.rectangle((x + 16, y + 10, x + 324, y + 118), fill=(232, 222, 196))
    centred(d, x + 170, y + 46, who, 44, (24, 26, 60), 300, 'segoepr')
    centred(d, x + 170, y + 92, what, 34, (60, 50, 50), 300, 'georgiai')
p.texture('cm_names', names)
card = paper((512, 256), (236, 228, 204), 7)
d = ImageDraw.Draw(card)
for i, (text, size) in enumerate((('All stopped at 5.12', 50), ('the morning of the quake.', 40), ('Please do not wind them.', 36))):
    centred(d, 256, 58 + 70 * i, text, size, (24, 26, 60), 500, 'segoepr')
p.texture('cm_quake', card)
for name, text in (('cm_right', 'THIS ONE IS RIGHT'), ('cm_sundial', 'NO SUNDIALS')):
    one = paper((256, 64), (236, 228, 204), 8)
    d = ImageDraw.Draw(one)
    d.rectangle((2, 2, 253, 61), outline=(90, 70, 40), width=3)
    centred(d, 128, 33, text, 30, (40, 30, 20), 250)
    p.texture(name, one)
# The fronts of the tiny drawers: each with a label and a knob.
drawers = paper((256, 256), (128, 90, 54), 9, 6)
d = ImageDraw.Draw(drawers)
for i, text in enumerate(('pins', 'screws', 'jewels', 'springs', 'keys', 'glass', 'hands', 'chains', 'pivots', 'wheels', 'bells', 'odd')):
    x, y = 64 * (i % 4), 85 * (i // 4)
    d.rectangle((x + 3, y + 4, x + 60, y + 80), outline=(60, 38, 22), width=3)
    d.rectangle((x + 9, y + 14, x + 54, y + 38), fill=(232, 224, 200))
    centred(d, x + 32, y + 26, text, 15, (30, 30, 50), 46, 'segoepr')
    d.ellipse((x + 24, y + 50, x + 40, y + 66), fill=(206, 170, 90))
p.texture('cm_drawers', drawers)
p.texture('cm_velvet', paper((64, 64), (104, 40, 62), 13, 8), plain=True)
quilt = paper((128, 128), (128, 52, 46), 10, 5)
d = ImageDraw.Draw(quilt)
for i in range(4):
    for j in range(4):
        d.rectangle((32 * i + 2, 32 * j + 2, 32 * i + 30, 32 * j + 30),
                    fill=((128, 52, 46), (190, 160, 110), (70, 92, 84), (150, 90, 60))[(i * 3 + j * 2 + i * j) % 4])
p.texture('cm_quilt', quilt, plain=True)
rug = paper((128, 256), (110, 44, 40), 14, 6)
d = ImageDraw.Draw(rug)
for inset, tint in ((5, (196, 164, 108)), (13, (52, 60, 84)), (21, (196, 164, 108))):
    d.rectangle((inset, inset, 127 - inset, 255 - inset), outline=tint, width=4)
for y in range(50, 220, 40):
    d.polygon([(64, y - 16), (88, y), (64, y + 16), (40, y)], fill=(52, 60, 84), outline=(196, 164, 108))
p.texture('cm_rug', rug, plain=True)
tally = paper((512, 256), (222, 214, 190), 12, 3)
d = ImageDraw.Draw(tally)
centred(d, 256, 30, 'CITY HALL CLOCK', 36, (50, 40, 36), 500, 'segoepr')
for row, years in enumerate((('1981', '1982', '1983', '1984', '1985', '1986'), ('1987', '1988', '1989', '1990', '1991', '1992'))):
    for i, year in enumerate(years):
        x, y = 48 + 83 * i, 92 + 90 * row
        centred(d, x, y, year, 28, (50, 40, 36), 80, 'segoepr')
        if year != '1992':
            d.line((x - 32, y + 8, x + 32, y - 8), fill=(150, 40, 30), width=4)
p.texture('cm_tally', tally)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = {F0: ((-29.9, -24.6), (-29.9, -20.4)), F1: ((-29.8, -24.4), (-30.0, -20.0))}


def lamp_light(q):
    floor = F1 if q[2] > C0 + 0.05 else F0
    d = min(math.hypot(q[0] - x, q[1] - y) for x, y in LAMPS[floor])
    height = (q[2] - floor) / 2.6
    return 0.74 + 0.24 * math.exp(-(d / 2.0) ** 2) - 0.10 * max(0.0, 0.35 - height)


class Mesh:
    """One model of ours from flat faces. Faces with `solid` and the boxes of stop() are its collision."""

    def __init__(self, origin=(0, 0, 0)):
        self.origin = np.array(origin, float)
        self.v, self.t, self.mat, self.uv, self.normal, self.day, self.night = [], [], [], [], [], [], []
        self.textures, self.boxes, self.solid_v, self.solid_t = [], [], [], []

    def face(self, points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, solid=False, light=1.0, glow=False,
             outside=False):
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
        side = 1.0 if n[2] > 0.7 else 0.82 if n[2] < -0.7 else 0.97 if abs(n[0]) > 0.7 else 0.9
        for c, t in zip(q, uv):
            self.v.append(c - self.origin)
            self.uv.append(t)
            self.normal.append(n)
            base = np.asarray(colour, float) / 255
            if outside:       # in daylight and at night like the walls of the street
                self.day.append(base * 150 * light)
                self.night.append(base * np.array((52, 56, 72)) * light)
            else:
                k = 1.3 if glow else lamp_light(c) * side * light
                self.day.append(base * 192 * k)
                self.night.append(base * np.array((168, 160, 146)) * k)
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)
        if solid:
            for k in range(1, len(q) - 1):
                self.solid_t.append([len(self.solid_v) + i for i in range(3)])
                self.solid_v += [q[0] - self.origin, q[k] - self.origin, q[k + 1] - self.origin]

    def stop(self, low, high):
        self.boxes.append((*(np.array(low, float) - self.origin), *(np.array(high, float) - self.origin), 0, 0, 187, 0))

    def box(self, low, high, texture, skip='', stop=False, **kw):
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
            self.face(c, normal, texture, **kw)
        if stop:
            self.stop(low, high)

    def rod(self, start, end, radius, texture='metalic_64', sides=5, end_radius=None, caps=False, inside=False, **kw):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        far = radius if end_radius is None else end_radius
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        for i, (u, v) in enumerate(zip(ring, ring[1:])):
            self.face([a + u * radius, a + v * radius, b + v * far, b + u * far], u + v, texture,
                      uv=[(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], **kw)
            if inside:       # an open shade, also seen from inside
                self.face([a + u * radius, a + v * radius, b + v * far, b + u * far], -(u + v), texture,
                          uv=[(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)], **kw)
        if caps:
            for centre, r, n in ((a, radius, -axis), (b, far, axis)):
                self.face([centre + u * r for u in ring[:-1]], n, texture, **kw)

    def disc(self, centre, normal, radius, texture, sides=14, cell=None, **kw):
        """A round face with the picture on it, upright for who looks at it. cell: which of the sixteen clock faces."""
        c, n = np.asarray(centre, float), np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        up = np.array((0, 0, 1.0)) if abs(n[2]) < 0.9 else np.array((0, 1.0, 0))
        up = up - n * (up @ n)
        up /= np.linalg.norm(up)
        right = np.cross(up, n)
        points, uv = [], []
        for a in np.arange(sides) * 2 * math.pi / sides + math.pi / sides:
            s, t = math.cos(a), math.sin(a)
            points.append(c + (right * s + up * t) * radius)
            u, v = 0.5 + 0.49 * s, 0.5 - 0.49 * t
            if cell is not None:
                u, v = (cell % 4 + u) / 4, (cell // 4 + v) / 4
            uv.append((u, v))
        self.face(points, n, texture, uv=uv, **kw)

    def make(self, name, position=(0, 0, 0)):
        day, night = (np.hstack([np.clip(np.array(k), 0, 255), np.full((len(k), 1), 255)]).astype(np.uint8) for k in (self.day, self.night))
        part = dff.Part(np.array(self.v), self.t, self.mat, [dff.material(n) for n in self.textures], np.array(self.uv),
                        np.array(self.normal), day, night)
        c = col.Collision('new', 0)
        c.boxes = self.boxes
        if self.solid_t:
            c.add_faces(np.array(self.solid_v), np.array(self.solid_t), 0)
        return p.make([part], position, c, name=name)


def rects(u0, u1, v0, v1, holes):
    """The rectangle without the holes, as rectangles."""
    us = sorted({u0, u1, *(min(max(q, u0), u1) for h in holes for q in h[:2])})
    vs = sorted({v0, v1, *(min(max(q, v0), v1) for h in holes for q in h[2:])})
    for a, b in zip(us, us[1:]):
        for c, d in zip(vs, vs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                yield a, b, c, d


def wall(m, axis, at, facing, u0, u1, z0, z1, texture, holes=(), solid=True, **kw):
    normal = np.zeros(3)
    normal[axis] = facing
    for a, b, c, d in rects(u0, u1, z0, z1, holes):
        pts = [(at, u, z) if axis == 0 else (u, at, z) for u, z in ((a, c), (b, c), (b, d), (a, d))]
        m.face(pts, normal, texture, **kw)
        if solid:       # solid from both sides
            ring = [np.array(q, float) - m.origin for q in pts]
            for tri in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)):
                m.solid_t.append([len(m.solid_v) + i for i in range(3)])
                m.solid_v += [ring[i] for i in tri]


def flat(m, x0, x1, y0, y1, z, up, texture, **kw):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), texture, **kw)


# ---------------------------------------------------------------------------------------------------------------- the building
parts = B.parts
CUTS = (((-32.3, GARAGE[0], F0 - 0.06), (-31.9, GARAGE[1], UP_HEAD)),
        ((-32.3, PAINTED_DOOR[0], F0 - 0.06), (-31.9, PAINTED_DOOR[1], RECESS_TOP + 0.006)))
# The brick of our front gets the same place on its texture as the brick around it, and the same colours.
brick = []
for q in B.parts:
    for i, f in enumerate(q.t):
        v = q.v[f]
        if (q.texture(i) or '').lower() == 'sl_vicbrikwall01' and np.all(abs(v[:, 0] - FACE) < 0.2) and v[:, 1].min() < -17:
            brick += [(v[k], q.uv[f[k]], None if q.day is None else q.day[f[k]], None if q.night is None else q.night[f[k]]) for k in range(3)]
A = np.array([(v[1], v[2], 1) for v, *_ in brick])
UVS = np.array([t for _, t, *_ in brick])
FIT_U = np.linalg.lstsq(A[:, [0, 2]], UVS[:, 0], rcond=None)[0]
FIT_V = np.linalg.lstsq(A[:, [1, 2]], UVS[:, 1], rcond=None)[0]
BRICK_DAY = np.median([d for *_, d, _ in brick], 0)[:3]
BRICK_NIGHT = np.median([n for *_, n in brick], 0)[:3]
for low, high in CUTS:
    parts = [cut.part(q, low, high) for q in parts]
solid = cut.collision(B.collision, (-32.45, Y0, F0 - 0.3), (X1, Y1, C1))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
UPWIN = (UP[0], UP[1], UP_SILL, UP_HEAD)
FRONT = [(BAY[0], BAY[1], BAY_SILL, BAY_HEAD), (DOOR[0], DOOR[1], F0, DOOR_HEAD), (DOOR[0], DOOR[1], *FAN), UPWIN]
PAPER = dict(texture='ah_wpaper12', tile=1.6)
for z0, z1 in ((F0, C0), (F1, C1)):
    for axis, at, facing, a, b, holes in ((0, X0, 1, Y0, Y1, FRONT), (0, X1, -1, Y0, Y1, ()), (1, Y0, 1, X0, X1, ()), (1, Y1, -1, X0, X1, ())):
        low = z0 + 0.95 if z0 == F0 else z0
        wall(shell, axis, at, facing, a, b, low, z1, holes=holes, colour=(255, 255, 255) if z0 == F0 else (214, 224, 208), **PAPER)
        if z0 == F0:      # dark panelling up to the rail
            wall(shell, axis, at, facing, a, b, z0, low, 'cj_wood1', holes=holes, tile=1.2, colour=(176, 140, 110))
        side = 1 - axis
        for s0, s1, h0, h1 in rects(a, b, 0, 1, [(h[0], h[1], 0, 1) for h in holes if h[2] <= z0 + 0.01 < h[3]]):
            lo, hi = sorted((at, at + facing * 0.02))
            for h, tall in ((z0, 0.1),) + (((low - 0.03, 0.05),) if z0 == F0 else ()):
                if any(q[0] < (s0 + s1) / 2 < q[1] and q[2] < h + tall / 2 < q[3] for q in holes):
                    continue
                box = [(lo, s0, h), (hi, s1, h + tall)] if axis == 0 else [(s0, lo, h), (s1, hi, h + tall)]
                shell.box(*box, 'cj_wood5', skip='z', tile=0.8)
# Floors and ceilings in pieces, so that the light of the lamps shows.
for a in range(3):
    for b in range(5):
        x0, x1 = X0 + (X1 - X0) * a / 3, X0 + (X1 - X0) * (a + 1) / 3
        y0, y1 = Y0 + (Y1 - Y0) * b / 5, Y0 + (Y1 - Y0) * (b + 1) / 5
        flat(shell, x0, x1, y0, y1, F0, 1, 'mp_diner_wood', tile=1.6, solid=True, colour=(214, 190, 164))
        flat(shell, x0, x1, y0, y1, C1, -1, 'whiteceil_int', tile=2.0, solid=True)
for x0, x1, y0, y1 in rects(X0, X1, Y0, Y1, [(SX, X1, TOP, WELL)]):
    for k in range(3):
        a, b = y0 + (y1 - y0) * k / 3, y0 + (y1 - y0) * (k + 1) / 3
        flat(shell, x0, x1, a, b, F1, 1, 'mp_diner_wood', tile=1.6, solid=True, colour=(176, 146, 122))
        flat(shell, x0, x1, a, b, C0, -1, 'whiteceil_int', tile=2.0, solid=True, colour=(226, 220, 205))
# The edges of the opening upstairs.
for points, n in ((((SX, TOP, C0), (SX, WELL, C0), (SX, WELL, F1), (SX, TOP, F1)), (1, 0, 0)),
                  (((SX, WELL, C0), (X1, WELL, C0), (X1, WELL, F1), (SX, WELL, F1)), (0, -1, 0)),
                  (((SX, TOP, C0), (X1, TOP, C0), (X1, TOP, F1), (SX, TOP, F1)), (0, 1, 0)),
                  (((X1, TOP, C0), (X1, WELL, C0), (X1, WELL, F1), (X1, TOP, F1)), (-1, 0, 0))):
    shell.face(points, n, 'cj_wood5', tile=0.8, solid=True)
# Reveals of the door, the light over it and the two windows, from our wall out to the face of the building.
for y0, y1, z0, z1 in ((DOOR[0], DOOR[1], F0, DOOR_HEAD), (DOOR[0], DOOR[1], *FAN), (BAY[0], BAY[1], BAY_SILL, BAY_HEAD)):
    for y, f in ((y0, 1), (y1, -1)):
        shell.face([(FACE, y, z0), (X0, y, z0), (X0, y, z1), (FACE, y, z1)], (0, f, 0), 'cm_paint', (150, 160, 150), solid=True)
    shell.face([(FACE, y0, z1), (X0, y0, z1), (X0, y1, z1), (FACE, y1, z1)], (0, 0, -1), 'cm_paint', (150, 160, 150), solid=True)
    if z0 != BAY_SILL:
        shell.face([(FACE, y0, z0), (X0, y0, z0), (X0, y1, z0), (FACE, y1, z0)], (0, 0, 1), 'cj_wood5', solid=True)
shell.make('ar_cm_shell')

# ---------------------------------------------------------------------------------------------------------------- the front
front = Mesh()
GREEN = (52, 92, 74)


def brickwork(y0, y1, z0, z1, holes=()):
    for a, b, c, d in rects(y0, y1, z0, z1, holes):
        pts = np.array([(FACE, a, c), (FACE, b, c), (FACE, b, d), (FACE, a, d)])
        uv = np.stack([FIT_U[0] * pts[:, 1] + FIT_U[1], FIT_V[0] * pts[:, 2] + FIT_V[1]], 1)
        start = len(front.v)
        front.face(pts, (-1, 0, 0), 'cm_brick', uv=uv, outside=True, solid=True)
        for i in range(start, len(front.v)):
            front.day[i], front.night[i] = BRICK_DAY, BRICK_NIGHT


def painted(low, high, skip='X', colour=GREEN, **kw):
    front.box(low, high, 'cm_paint', skip=skip, colour=colour, outside=True, tile=0.8, **kw)


def board(y0, y1, z0, z1, x, texture):
    front.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (-1, 0, 0), texture, fit=True, outside=True, light=1.15)


FASCIA = (F0 + 2.44, F0 + 2.94)
brickwork(GARAGE[0], GARAGE[1], FASCIA[1], UP_HEAD + 0.012, holes=[UPWIN])
brickwork(PAINTED_DOOR[0], PAINTED_DOOR[1], FASCIA[1], RECESS_TOP + 0.01)
# Below and above the upper window, a stone sill and lintel.
for z0, z1 in ((UP_SILL - 0.1, UP_SILL), (UP_HEAD, UP_HEAD + 0.14)):
    front.box((FACE - 0.08, UP[0] - 0.12, z0), (FACE, UP[1] + 0.12, z1), 'cm_white', skip='X', colour=(196, 188, 170), outside=True)
# The wooden shop front around the bay window: pilasters, the board with the name and its cornice.
for y0, y1 in ((GARAGE[0], BAY[0]), (BAY[1], GARAGE[1])):
    painted((FACE - 0.05, y0, PAVE), (FACE, y1, FASCIA[0]), skip='Xz', solid=True)
for y0, y1 in ((PAINTED_DOOR[0], DOOR[0]), (DOOR[1], PAINTED_DOOR[1])):
    painted((FACE - 0.05, y0, PAVE), (FACE, y1, FASCIA[0]), skip='Xz', solid=True)
for z0, z1 in ((DOOR_HEAD, FAN[0]), (FAN[1], FASCIA[0])):
    painted((FACE - 0.05, DOOR[0], z0), (FACE, DOOR[1], z1), solid=True)
for (y0, y1), texture in ((GARAGE, 'cm_sign'), (PAINTED_DOOR, 'cm_hours')):
    painted((FACE - 0.07, y0, FASCIA[0]), (FACE, y1, FASCIA[1]))
    board(y0 + 0.07, y1 - 0.07, FASCIA[0] + 0.03, FASCIA[1] - 0.03, FACE - 0.075, texture)
    painted((FACE - 0.14, y0 - 0.06, FASCIA[1]), (FACE, y1 + 0.06, FASCIA[1] + 0.07), colour=(70, 112, 92))
# The bay: the plan of its three sides, the stall board below, the glass between slim posts and its little roof.
BAY_PLAN = [(FACE, BAY[0]), (BAY_X, BAY_FRONT[0]), (BAY_X, BAY_FRONT[1]), (FACE, BAY[1])]
glass, panes = Mesh(), Mesh()     # the bay stands outside the building, the other glass inside
SHINE = [(0.02, 0.02), (0.5, 0.02), (0.5, 0.5), (0.02, 0.5)]
for (xa, ya), (xb, yb) in zip(BAY_PLAN, BAY_PLAN[1:]):
    n = np.array((-(yb - ya), xb - xa, 0.0))
    n = n / np.linalg.norm(n) * (1 if -(yb - ya) < 0 else -1)
    front.face([(xa, ya, PAVE), (xb, yb, PAVE), (xb, yb, BAY_SILL - 0.04), (xa, ya, BAY_SILL - 0.04)], n, 'cm_paint', GREEN, tile=0.8,
               outside=True, solid=True)
    # A raised panel on the stall board.
    mid, along = np.array(((xa + xb) / 2, (ya + yb) / 2, 0)), np.array((xb - xa, yb - ya, 0))
    half = along / 2 * 0.78
    front.face([mid - half + n * 0.012 + (0, 0, PAVE + 0.16), mid + half + n * 0.012 + (0, 0, PAVE + 0.16),
                mid + half + n * 0.012 + (0, 0, BAY_SILL - 0.2), mid - half + n * 0.012 + (0, 0, BAY_SILL - 0.2)], n, 'cm_paint',
               (66, 112, 90), tile=0.8, outside=True)
    for z0, z1 in ((BAY_SILL - 0.04, BAY_SILL + 0.035), (BAY_HEAD - 0.06, BAY_HEAD + 0.02)):
        front.rod((xa, ya, (z0 + z1) / 2), (xb, yb, (z0 + z1) / 2), (z1 - z0) / 2, 'cm_paint', sides=4, colour=(226, 220, 200), outside=True)
    ring = [(xa, ya, BAY_SILL), (xb, yb, BAY_SILL), (xb, yb, BAY_HEAD), (xa, ya, BAY_HEAD)]
    for facing in (n, -n):
        panes.face(ring, facing, 'a51_glass', uv=SHINE, outside=True)
    panes.solid_t += [[len(panes.solid_v) + 3 * k + i for i in range(3)] for k in range(4)]
    panes.solid_v += [np.array(ring[i], float) for i in (0, 1, 2, 0, 2, 3, 2, 1, 0, 3, 2, 0)]
for x, y in BAY_PLAN:
    front.box((x - 0.035, y - 0.035, BAY_SILL), (x + 0.035, y + 0.035, BAY_HEAD), 'cm_paint', skip='zZ', colour=(226, 220, 200), outside=True)
roof = [(x - (0.07 if x < FACE - 0.1 else 0), y, BAY_HEAD + 0.02) for x, y in BAY_PLAN]
top = [(FACE, BAY[0] + 0.1, FASCIA[0] - 0.01), (FACE, BAY[1] - 0.1, FASCIA[0] - 0.01)]
front.face(roof, (0, 0, -1), 'cm_paint', GREEN, outside=True)
for points in ((roof[0], roof[1], top[0]), (roof[1], roof[2], top[1], top[0]), (roof[2], roof[3], top[1])):
    front.face(points, (-1, 0, 1), 'metalic_64', (120, 140, 132), outside=True)
front.face([(FACE, BAY[0], BAY_HEAD), (FACE, BAY[1], BAY_HEAD), (FACE, BAY[1], FASCIA[0]), (FACE, BAY[0], FASCIA[0])], (-1, 0, 0),
           'cm_paint', GREEN, tile=0.8, outside=True, solid=True)
# The ledge of the bay inside, where clocks look at the street.
ledge = [(x, y, BAY_SILL) for x, y in BAY_PLAN]
front.face([(X0, BAY[0], BAY_SILL)] + ledge + [(X0, BAY[1], BAY_SILL)], (0, 0, 1), 'cm_velvet', tile=0.9, solid=True)
# The panes of the light over the door.
ring = [(-32.08, DOOR[0], FAN[0]), (-32.08, DOOR[1], FAN[0]), (-32.08, DOOR[1], FAN[1]), (-32.08, DOOR[0], FAN[1])]
for facing in ((-1, 0, 0), (1, 0, 0)):
    glass.face(ring, facing, 'a51_glass', uv=SHINE, outside=True)
# The step of the threshold.
front.face([(FACE - 0.05, DOOR[0], PAVE), (FACE - 0.05, DOOR[1], PAVE), (FACE - 0.05, DOOR[1], F0), (FACE - 0.05, DOOR[0], F0)], (-1, 0, 0),
           'metalic_64', outside=True)
flat(front, FACE - 0.05, X0, DOOR[0], DOOR[1], F0 - 0.002, 1, 'metalic_64', solid=True, outside=True)
front.make('ar_cm_front').outside = True
panes.make('ar_cm_bay').outside = True

# The window upstairs, with its curtains half open.
sets.window(p, (X0, (UP[0] + UP[1]) / 2, F1), 0, width=UP[1] - UP[0], sill=UP_SILL - F1, height=UP_HEAD - UP_SILL, wall=X0 - FACE,
            panes=3, frame=(226, 220, 200), drapes='half', cloth='ah_curtains1', cloth_colour=(190, 160, 130), seed=5)

# ---------------------------------------------------------------------------------------------------------------- the stair
stair = Mesh()
for k in range(1, STEPS + 1):
    ya, yb, z = FOOT - k * TREAD, FOOT - (k - 1) * TREAD, F0 + k * RISE
    if k < STEPS:
        flat(stair, SX, X1, ya, yb, z, 1, 'cj_wood5', tile=0.9)
    stair.face([(SX, yb, z - RISE), (X1, yb, z - RISE), (X1, yb, z), (SX, yb, z)], (0, 1, 0), 'cj_wood1', (150, 120, 96), tile=0.9)
    # The closed side under the steps, dark wood.
    if k < STEPS:
        stair.face([(SX, ya, F0), (SX, yb, F0), (SX, yb, z), (SX, ya, z)], (-1, 0, 0), 'cj_wood1', (164, 130, 104), tile=1.2)
stair.face([(SX, TOP, F0), (SX, TOP - 0.001, F0), (SX, TOP - 0.001, C0), (SX, TOP, C0)], (-1, 0, 0), 'cj_wood1', (164, 130, 104), tile=1.2)
stair.face([(SX, TOP, F0), (X1, TOP, F0), (X1, TOP, C0), (SX, TOP, C0)], (0, -1, 0), 'cj_wood1', (164, 130, 104), tile=1.2, solid=True)
# What the feet walk on: a ramp through the edges of the steps.
ramp = [(SX, RAMP_LOW, F0), (X1, RAMP_LOW, F0), (X1, RAMP_HIGH, F1), (SX, RAMP_HIGH, F1)]
for tri in ((0, 1, 2), (0, 2, 3)):
    stair.solid_t.append([len(stair.solid_v) + i for i in range(3)])
    stair.solid_v += [np.array(ramp[i], float) for i in tri]
# Nobody walks into the side of the stair.
side = [(SX, FOOT - 0.2, F0), (SX, RAMP_HIGH, F0), (SX, RAMP_HIGH, F1 + 0.95), (SX, FOOT - 0.2, F0 + 1.1)]
for tri in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)):
    stair.solid_t.append([len(stair.solid_v) + i for i in range(3)])
    stair.solid_v += [np.array(side[i], float) for i in tri]
# The rail on the open side, and around the opening upstairs.
RAIL = SX + 0.04
stair.rod((RAIL, FOOT, F0 + RISE + 0.9), (RAIL, TOP, F1 + 0.95), 0.035, 'cj_wood5', sides=6)
for k in range(1, STEPS, 2):
    y = FOOT - (k - 0.5) * TREAD
    stair.rod((RAIL, y, F0 + k * RISE), (RAIL, y, ramp_z(y) + 0.95), 0.016, colour=(70, 62, 56), sides=4)
stair.rod((RAIL, FOOT, F0), (RAIL, FOOT, F0 + 1.15), 0.055, 'cj_wood5', sides=6, caps=True)
for a, b in (((SX - 0.02, TOP, F1), (SX - 0.02, WELL + 0.02, F1)), ((SX - 0.02, WELL + 0.02, F1), (X1, WELL + 0.02, F1))):
    a, b = np.array(a), np.array(b)
    stair.rod(a + (0, 0, 0.95), b + (0, 0, 0.95), 0.035, 'cj_wood5', sides=6)
    for k in np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 0.2) + 1)):
        stair.rod(a + (b - a) * k, a + (b - a) * k + (0, 0, 0.95), 0.018, colour=(70, 62, 56), sides=4)
    ring = [a, b, b + (0, 0, 0.98), a + (0, 0, 0.98)]
    for tri in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)):
        stair.solid_t.append([len(stair.solid_v) + i for i in range(3)])
        stair.solid_v += [ring[i] for i in tri]
stair.make('ar_cm_stair')
stairs.add(p, (( SX + X1) / 2, RAMP_LOW, F0), ((SX + X1) / 2, RAMP_HIGH, F1), X1 - SX, STEPS)

# ---------------------------------------------------------------------------------------------------------------- clocks
clocks = Mesh()
UPVEC = np.array((0, 0, 1.0))


def on_wall(at, normal):
    """Functions for a thing on a wall: a point (right, up, out) of it, for who looks at the wall."""
    n = np.array(normal, float)
    right = np.cross(UPVEC, n)
    origin = np.array(at, float)
    return lambda u, z, d=0.0: origin + right * u + UPVEC * z + n * d, n, right


def slab(m, pt, u0, u1, z0, z1, d0, d1, texture, back=False, **kw):
    """A box on a wall, in the numbers of on_wall()."""
    corners = [pt(u, z, d) for u in (u0, u1) for z in (z0, z1) for d in (d0, d1)]
    low, high = np.min(corners, 0), np.max(corners, 0)
    skip = ''
    if not back:     # leave out the face against the wall
        away = pt(0, 0, 1) - pt(0, 0, 0)
        axis = int(np.argmax(abs(away)))
        skip = 'xXyYzZ'[2 * axis + (0 if away[axis] > 0 else 1)]
    m.box(low, high, texture, skip=skip, **kw)


def clock(at, normal, r, cell, kind, m=clocks):
    """A wall clock whose dial has its middle at `at`, on a wall that faces `normal`."""
    pt, n, right = on_wall(at, normal)
    wood = {'round': ('cj_wood5', (255, 255, 255)), 'school': ('cj_wood1', (190, 140, 100)), 'square': ('cj_wood1', (150, 110, 80)),
            'brass': ('cm_brass', (255, 255, 255)), 'drop': ('cj_wood5', (200, 170, 150)), 'chalet': ('cj_wood1', (120, 84, 56))}[kind]
    texture, colour = wood
    deep = 0.05 if kind != 'brass' else 0.035
    if kind in ('round', 'brass', 'school', 'drop'):
        rim = r * 1.14
        sides = 8 if kind == 'school' else 12
        m.rod(pt(0, 0, 0), pt(0, 0, deep), rim, texture, sides=sides, colour=colour, caps=m is not clocks)
        ring = [pt(rim * math.cos(a), rim * math.sin(a), deep) for a in np.arange(sides) * 2 * math.pi / sides]
        if m is clocks:       # from a wall, only the front is seen
            m.face(ring, n, texture, colour, tile=0.5)
    if kind == 'drop':
        slab(m, pt, -r * 0.55, r * 0.55, -r * 2.5, -r * 0.9, 0, deep * 0.8, texture, colour=colour, tile=0.5)
        m.disc(pt(0, -r * 1.9, deep * 0.8 + 0.004), n, r * 0.3, 'cm_brass', sides=8)
    if kind == 'square':
        slab(m, pt, -r * 1.18, r * 1.18, -r * 1.18, r * 1.18, 0, deep, texture, back=m is not clocks, colour=colour, tile=0.5)
    if kind == 'chalet':
        slab(m, pt, -r * 1.2, r * 1.2, -r * 1.3, r * 1.15, 0, deep, texture, colour=colour, tile=0.5)
        for side in (-1, 1):
            m.face([pt(0, r * 2.0, deep + 0.02), pt(side * r * 1.6, r * 0.95, deep + 0.02), pt(side * r * 1.6, r * 1.2, deep + 0.02),
                    pt(0, r * 2.28, deep + 0.02)], n, 'cj_wood5', (150, 100, 70), tile=0.5)
            m.rod(pt(side * r * 0.45, -r * 1.3, 0.03), pt(side * r * 0.45, -r * 2.8, 0.03), 0.004, colour=(90, 80, 60), sides=3)
            m.rod(pt(side * r * 0.45, -r * 3.35, 0.03), pt(side * r * 0.45, -r * 2.8, 0.03), 0.012, 'cj_wood5', sides=6, end_radius=0.03, caps=True)
        m.disc(pt(0, r * 1.45, deep + 0.024), n, r * 0.2, 'cm_white', sides=6, colour=(60, 40, 30))
    m.disc(pt(0, 0, deep + 0.004), n, r, 'cm_faces', cell=cell)


def ticket(at, normal, who, size=0.13):
    """A paper tag on a string under a clock."""
    pt, n, right = on_wall(at, normal)
    clocks.rod(pt(0, size * 0.55, 0.03), pt(0, 0.02, 0.075), 0.003, colour=(160, 140, 110), sides=3)
    u, v = (who % 2) / 2, (who // 2) / 4
    ring = [pt(-size / 2, -size / 2, 0.075), pt(size / 2, -size / 2, 0.075), pt(size / 2, 0.02, 0.075), pt(-size / 2, 0.02, 0.075)]
    clocks.face(ring, n, 'cm_tags', uv=[(u, v + 0.25), (u + 0.5, v + 0.25), (u + 0.5, v), (u, v)], light=1.1)


KINDS = ('round', 'square', 'school', 'brass', 'drop', 'chalet')
number = [0]


def hang(at, normal, r, kind=None, who=None):
    """The next clock. The faces and cases follow each other in such a way that the same style never hangs side by side."""
    i = number[0]
    number[0] += 1
    kind = kind or KINDS[(i * 5 + i // 6) % 6]
    clock(at, normal, r, (i * 5) % len(FACES), kind)
    if who is not None:
        below = {'drop': 3.0, 'chalet': 1.9}.get(kind, 1.5)
        ticket((at[0], at[1], at[2] - r * below), normal, who)


def wall_of_clocks(wall_at, normal, spots):
    for u, z, r, *more in spots:
        at = (u, wall_at, F0 + z) if normal[1] else (wall_at, u, F0 + z)
        hang(at, normal, r, *more)


# The south wall, which one sees from the door across the shop: the regulator in the middle, clocks all around.
wall_of_clocks(Y0, (0, 1, 0), ((-31.55, 2.15, 0.17), (-31.52, 1.55, 0.14, None, 0), (-30.95, 2.3, 0.13), (-30.9, 1.75, 0.2, 'drop'),
                               (-29.05, 2.2, 0.18, None, 1), (-28.45, 1.95, 0.13), (-27.9, 2.28, 0.16), (-27.82, 1.62, 0.2, 'chalet'),
                               (-28.45, 1.42, 0.12, 'round', 2)))
wall_of_clocks(X1, (-1, 0, 0), ((-26.4, 2.1, 0.19), (-25.75, 1.55, 0.15, None, 3), (-25.6, 2.35, 0.12), (-25.05, 1.95, 0.21, 'school'),
                                (-24.35, 2.3, 0.14), (-24.3, 1.45, 0.16, 'square', 4), (-23.65, 1.9, 0.18), (-23.4, 1.3, 0.11, 'brass')))
# Under the stair, on its closed side.
wall_of_clocks(SX, (-1, 0, 0), ((-22.65, 2.2, 0.16, 'round', 5), (-22.6, 1.3, 0.13, 'square'), (-22.0, 1.78, 0.17, 'school'),
                                (-21.5, 1.62, 0.13, 'round', 6), (-20.85, 0.82, 0.1, 'brass')))
# The front wall between the bay and the door, and beside the bay.
wall_of_clocks(X0, (1, 0, 0), ((-21.75, 1.75, 0.2, None, 7), (-21.1, 2.2, 0.14), (-20.55, 1.65, 0.17, 'drop'), (-26.35, 2.0, 0.19),
                               (-26.4, 1.35, 0.13)))
wall_of_clocks(Y1, (0, -1, 0), ((-31.45, 2.15, 0.18), (-31.35, 1.45, 0.14, None, 1), (-30.85, 1.9, 0.13), (-29.2, 2.1, 0.19, 'school'),
                                (-28.6, 1.6, 0.13, 'brass', 4), (-28.55, 2.3, 0.11)))

# The regulator, the one clock that is right.
REG = (-30.0, Y0)
pt, n, right = on_wall((REG[0], REG[1], F0), (0, 1, 0))
slab(clocks, pt, -0.26, 0.26, 1.72, 2.36, 0, 0.16, 'cj_wood5', tile=0.6)
slab(clocks, pt, -0.3, 0.3, 2.36, 2.43, 0, 0.2, 'cj_wood1', colour=(150, 110, 80))
slab(clocks, pt, -0.19, 0.19, 0.98, 1.72, 0, 0.11, 'cj_wood5', tile=0.6)
slab(clocks, pt, -0.13, 0.13, 1.07, 1.66, 0.11, 0.112, 'cm_white', colour=(52, 40, 32))
clocks.rod(pt(0, 1.7, 0.118), pt(0, 1.3, 0.118), 0.006, 'cm_brass', sides=4)
clocks.disc(pt(0, 1.24, 0.124), n, 0.075, 'cm_brass', sides=12)
clocks.disc(pt(0, 2.05, 0.165), n, 0.23, 'cm_faces', cell=TRUE, sides=18)
clocks.face([pt(-0.16, 0.84, 0.02), pt(0.16, 0.84, 0.02), pt(0.16, 0.92, 0.02), pt(-0.16, 0.92, 0.02)], n, 'cm_right', fit=True)
hand_at = (REG[0], Y0 + 0.172, F0 + 2.05)
hand = Mesh(hand_at)
for facing in (1,):
    hand.face([(hand_at[0] - 0.004, hand_at[1], hand_at[2] - 0.05), (hand_at[0] + 0.004, hand_at[1], hand_at[2] - 0.05),
               (hand_at[0] + 0.0015, hand_at[1], hand_at[2] + 0.19), (hand_at[0] - 0.0015, hand_at[1], hand_at[2] + 0.19)], (0, facing, 0),
              'cm_white', (170, 40, 30))
    hand.face([(hand_at[0] - 0.19 * 0, hand_at[1], hand_at[2] - 0.19), (hand_at[0] + 0.004, hand_at[1], hand_at[2] + 0.05),
               (hand_at[0] - 0.004, hand_at[1], hand_at[2] + 0.05)], (0, facing, 0), 'cm_white', (170, 40, 30))
# Only the long side of the hand is seen. The short one makes the middle of the model fit the axis.
seconds = hand.make('ar_cm_second', hand_at)
moving.turn(p, seconds, 'y', -6)

# The grandfather clock at the north wall, with the door of its case open.
GX = -30.15
pt, n, right = on_wall((GX, Y1, F0), (0, -1, 0))
TALL = dict(texture='cj_wood5', colour=(190, 150, 126), tile=0.7)
slab(clocks, pt, -0.28, 0.28, 0, 0.42, 0, 0.34, **TALL)
for u0, u1 in ((-0.22, -0.18), (0.18, 0.22)):
    slab(clocks, pt, u0, u1, 0.42, 1.5, 0, 0.28, **TALL)
slab(clocks, pt, -0.18, 0.18, 0.42, 1.5, 0, 0.02, 'cj_wood1', colour=(96, 70, 52))
slab(clocks, pt, -0.28, 0.28, 1.5, 2.02, 0, 0.34, **TALL)
slab(clocks, pt, -0.31, 0.31, 2.02, 2.09, 0, 0.37, 'cj_wood1', colour=(150, 110, 80))
clocks.face([pt(-0.31, 2.09, 0.36), pt(0.31, 2.09, 0.36), pt(0, 2.24, 0.36)], n, 'cj_wood5', (190, 150, 126), tile=0.6)
clocks.disc(pt(0, 1.76, 0.345), n, 0.2, 'cm_faces', cell=0, sides=18)
clocks.rod(pt(0.02, 1.48, 0.15), pt(-0.03, 0.72, 0.15), 0.008, 'cm_brass', sides=4)
clocks.disc(pt(-0.035, 0.66, 0.16), n, 0.1, 'cm_brass', sides=12)
for u, z in ((-0.11, 0.95), (0.11, 1.12)):
    clocks.rod(pt(u, z + 0.14, 0.1), pt(u, 1.5, 0.1), 0.003, colour=(120, 110, 80), sides=3)
    clocks.rod(pt(u, z - 0.14, 0.1), pt(u, z + 0.14, 0.1), 0.045, 'cm_brass', sides=8, caps=True)
# The door, swung out to the left of who looks at it.
a = math.radians(115)
hinge_u, leaf = -0.22, 0.44


def door_point(t, z, off=0.0):
    return pt(hinge_u + t * math.cos(a) - off * math.sin(a), z, 0.29 + t * math.sin(a) + off * math.cos(a))


for t0, t1, z0, z1 in ((0, 0.07, 0.45, 1.48), (leaf - 0.07, leaf, 0.45, 1.48), (0.07, leaf - 0.07, 0.45, 0.55), (0.07, leaf - 0.07, 1.38, 1.48)):
    ring = [door_point(t0, z0), door_point(t1, z0), door_point(t1, z1), door_point(t0, z1)]
    m = right * math.sin(a) - n * math.cos(a)
    for facing in (m, -m):
        clocks.face(ring, facing, 'cj_wood5', (190, 150, 126), tile=0.7)
clocks.stop((GX - 0.31, Y1 - 0.37, F0), (GX + 0.31, Y1, F0 + 2.1))
ticket((GX + 0.2, Y1 - 0.34, F0 + 1.47), (0, -1, 0), 4)
clocks.make('ar_cm_clocks')

# ---------------------------------------------------------------------------------------------------------------- the shop
shop, goods = Mesh(), Mesh()
# The counter: dark wood, a glass top, and watches on velvet under it.
CY0, CY1, CX1 = -22.42, -21.87, -29.95
shop.box((X0, CY0 + 0.05, F0), (CX1, CY1, F0 + 0.72), 'cj_wood5', skip='xzZ', colour=(206, 180, 160), tile=0.9)
for x in np.arange(X0 + 0.12, CX1 - 0.4, 0.55):       # raised panels towards the customer
    shop.box((x, CY1, F0 + 0.14), (x + 0.42, CY1 + 0.015, F0 + 0.6), 'cj_wood1', skip='yz', colour=(190, 150, 110), tile=0.6)
flat(shop, X0, CX1, CY0, CY1, F0 + 0.74, 1, 'cm_velvet', tile=0.8)
# A thin brass frame holds the glass, on the top and on its three sides.
EDGE = 0.022
for z in (F0 + 0.72, F0 + 0.915):
    for x0, x1, y0, y1 in ((X0, CX1, CY0, CY0 + EDGE), (X0, CX1, CY1 - EDGE, CY1), (CX1 - EDGE, CX1, CY0 + EDGE, CY1 - EDGE)):
        shop.box((x0, y0, z), (x1, y1, z + EDGE), 'cm_brass', skip='x' * (x0 == X0), tile=0.5)
for x, y in ((X0, CY0), (X0, CY1 - EDGE), (CX1 - EDGE, CY0), (CX1 - EDGE, CY1 - EDGE), (X0 + 1.12, CY1 - EDGE)):
    shop.box((x, y, F0 + 0.742), (x + EDGE, y + EDGE, F0 + 0.915), 'cm_brass', skip='zZ', tile=0.5)
for points, n in (([(X0, CY1 - 0.006), (CX1, CY1 - 0.006)], (0, 1, 0)), ([(X0, CY0 + 0.006), (CX1, CY0 + 0.006)], (0, -1, 0)),
                  ([(CX1 - 0.006, CY0), (CX1 - 0.006, CY1)], (1, 0, 0))):
    (xa, ya), (xb, yb) = points
    glass.face([(xa, ya, F0 + 0.742), (xb, yb, F0 + 0.742), (xb, yb, F0 + 0.915), (xa, ya, F0 + 0.915)], n, 'a51_glass', uv=SHINE)
shop.stop((X0, CY0, F0), (CX1, CY1, F0 + 0.95))
for i in range(12):
    x, y = X0 + 0.22 + 0.165 * i, (CY0 + CY1) / 2 + (0.07 if i % 2 else -0.09)
    if x < CX1 - 0.12 and not -31.6 < x < -31.05:
        goods.disc((x, y, F0 + 0.756), (0, 0, 1), 0.043, 'cm_faces', cell=(WATCH, 1, 2, 4, TRUE)[i % 5], sides=10)
        goods.rod((x, y + 0.042, F0 + 0.752), (x + 0.03, y + 0.115, F0 + 0.752), 0.006, 'cm_brass', sides=3)
# The cash box, at the clerk's end of the glass.
goods.box((-31.6, CY0 + 0.05, F0 + 0.94), (-31.22, CY0 + 0.34, F0 + 1.07), 'cj_wood1', colour=(120, 80, 56), tile=0.5)
for x in (-31.57, -31.28):       # brass straps
    goods.box((x, CY0 + 0.045, F0 + 0.94), (x + 0.03, CY0 + 0.345, F0 + 1.074), 'cm_brass', skip='z', tile=0.3)
goods.box((-31.52, CY0 + 0.035, F0 + 0.975), (-31.3, CY0 + 0.05, F0 + 1.04), 'cm_brass', skip='Y', tile=0.3)
goods.rod((-31.47, CY0 + 0.2, F0 + 1.085), (-31.35, CY0 + 0.2, F0 + 1.085), 0.014, 'cm_brass', sides=5, caps=True)
ring = [(X0, CY0, F0 + 0.937), (CX1, CY0, F0 + 0.937), (CX1, CY1, F0 + 0.937), (X0, CY1, F0 + 0.937)]
glass.face(ring, (0, 0, 1), 'a51_glass', uv=SHINE)
shop.face([(CX1 - 0.62, CY1 + 0.02, F0 + 0.64), (CX1 - 0.14, CY1 + 0.02, F0 + 0.64), (CX1 - 0.14, CY1 + 0.02, F0 + 0.71),
           (CX1 - 0.62, CY1 + 0.02, F0 + 0.71)], (0, 1, 0), 'cm_sundial', fit=True)
# The workbench in the window, with a raised back edge.
BX1, BY0, BY1, BZ = X0 + 0.62, -25.6, -23.0, F0 + 0.89
shop.box((X0, BY0, BZ - 0.05), (BX1, BY1, BZ), 'cj_wood1', skip='x', colour=(232, 204, 170), tile=0.9)
for x, y in ((X0 + 0.04, BY0 + 0.04), (BX1 - 0.1, BY0 + 0.04), (X0 + 0.04, BY1 - 0.1), (BX1 - 0.1, BY1 - 0.1)):
    shop.box((x, y, F0), (x + 0.06, y + 0.06, BZ - 0.05), 'cj_wood5', skip='zZ')
shop.stop((X0, BY0, F0), (BX1, BY1, BZ))
# Tiny drawers at both ends.
for y0, y1 in ((BY0, BY0 + 0.46), (BY1 - 0.46, BY1)):
    shop.box((X0 + 0.02, y0, BZ), (X0 + 0.24, y1, BZ + 0.3), 'cj_wood5', skip='Xz')
    shop.face([(X0 + 0.24, y0, BZ), (X0 + 0.24, y1, BZ), (X0 + 0.24, y1, BZ + 0.3), (X0 + 0.24, y0, BZ + 0.3)], (1, 0, 0), 'cm_drawers', fit=True)
# The lamp on a bent arm.
base = np.array((X0 + 0.14, -23.6, BZ))
elbow, head = base + (0.02, -0.1, 0.42), base + (0.2, -0.34, 0.36)
shop.rod(base, base + (0, 0, 0.025), 0.08, sides=8, colour=(60, 90, 70), caps=True)
shop.rod(base, elbow, 0.01, colour=(60, 90, 70))
shop.rod(elbow, head, 0.01, colour=(60, 90, 70))
shop.rod(head + (0, 0, 0.03), head + (0.05, -0.05, -0.07), 0.025, sides=8, end_radius=0.085, colour=(60, 90, 70))
goods.disc(head + (0.047, -0.047, -0.062), (0.3, -0.3, -1), 0.07, 'cm_white', sides=8, glow=True, colour=(255, 232, 180))
# A green cutting mat, the movement of a watch, loupe, tweezers, little screwdrivers, a tray of screws.
flat(shop, X0 + 0.24, BX1 - 0.05, -24.65, -23.95, BZ + 0.003, 1, 'cm_paint', colour=(70, 110, 88))
for x, y, r in ((-31.55, -24.3, 0.055), (-31.45, -24.18, 0.024), (-31.62, -24.19, 0.018), (-31.5, -24.42, 0.02)):
    goods.disc((x, y, BZ + 0.012 + r * 0.1), (0, 0, 1), r, 'cm_brass', sides=12)
    goods.disc((x, y, BZ + 0.016 + r * 0.1), (0, 0, 1), r * 0.3, 'metalic_64', sides=6)
goods.rod((-31.48, -24.02, BZ), (-31.48, -24.02, BZ + 0.05), 0.028, sides=8, end_radius=0.02, colour=(40, 36, 34), caps=True)   # the loupe
for off in (-0.008, 0.008):
    goods.rod((-31.4, -24.5 + off * 2, BZ + 0.008), (-31.62, -24.47, BZ + 0.008), 0.004, sides=3, colour=(220, 224, 230))
for i in range(5):
    y = -24.95 + 0.045 * i
    goods.rod((-31.56, y, BZ + 0.01), (-31.44, y, BZ + 0.01), 0.011, 'cj_wood5', sides=5, caps=True)
    goods.rod((-31.44, y, BZ + 0.01), (-31.37, y, BZ + 0.01), 0.003, sides=3)
goods.box((-31.66, -23.9, BZ), (-31.5, -23.72, BZ + 0.018), 'cm_brass', skip='z')
# Small clocks on the ledge of the bay: they look at the street.
shown = Mesh()
for y, r, cell, kind in ((-25.12, 0.12, 5, 'round'), (-24.55, 0.09, 8, 'square'), (-23.85, 0.13, 3, 'school'), (-23.2, 0.1, 11, 'brass')):
    x = -32.42
    shown.box((x - 0.03, y - r, BAY_SILL), (x + 0.08, y + r, BAY_SILL + 0.025), 'cj_wood1', skip='z')
    clock((x, y, BAY_SILL + 0.03 + r * 1.15), (-1, 0, 0), r, cell, kind, shown)
shown.make('ar_cm_window').outside = True
# The stool of the clockmaker.
STOOL = (-31.0, -24.3)
goods.rod((*STOOL, F0 + 0.46), (*STOOL, F0 + 0.52), 0.18, 'cm_velvet', sides=10, caps=True)
for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    goods.rod((STOOL[0] + dx * 0.15, STOOL[1] + dy * 0.15, F0), (STOOL[0] + dx * 0.09, STOOL[1] + dy * 0.09, F0 + 0.46), 0.018, 'cj_wood5')
# A small table with a cuckoo clock in pieces, at the north wall.
TX, TY, TZ = -29.0, Y1 - 0.27, F0 + 0.74
shop.box((TX - 0.33, TY - 0.24, TZ - 0.04), (TX + 0.33, TY + 0.24, TZ), 'cj_wood1', colour=(200, 165, 130), tile=0.9)
for dx in (-0.28, 0.24):
    for dy in (-0.19, 0.15):
        shop.box((TX + dx, TY + dy, F0), (TX + dx + 0.04, TY + dy + 0.04, TZ - 0.04), 'cj_wood5', skip='zZ')
shop.stop((TX - 0.33, TY - 0.24, F0), (TX + 0.33, TY + 0.24, TZ))
# The little house without its front, its two roof boards beside it.
for low, high in (((-0.24, 0.04, 0), (-0.22, 0.16, 0.24)), ((-0.04, 0.04, 0), (-0.02, 0.16, 0.24)), ((-0.22, 0.14, 0), (-0.04, 0.16, 0.24))):
    goods.box(np.add((TX, TY, TZ), low), np.add((TX, TY, TZ), high), 'cj_wood1', skip='z', colour=(130, 90, 60))
goods.disc((TX - 0.13, TY + 0.138, TZ + 0.13), (0, -1, 0), 0.05, 'cm_brass', sides=10)
for dx, turn in ((0.08, 0.2), (0.11, -0.25)):
    c, s = math.cos(turn), math.sin(turn)
    ring = [(TX + dx + c * u - s * v, TY + 0.06 + s * u + c * v, TZ + 0.012 + 0.012 * (turn < 0)) for u, v in ((-0.1, -0.06), (0.1, -0.06), (0.1, 0.06), (-0.1, 0.06))]
    goods.face(ring, (0, 0, 1), 'cj_wood5', (150, 100, 70))
goods.disc((TX - 0.16, TY - 0.11, TZ + 0.006), (0, 0, 1), 0.07, 'cm_faces', cell=7)
# The bird on its spring, the pine cones and the chain.
goods.rod((TX + 0.02, TY - 0.1, TZ), (TX + 0.02, TY - 0.1, TZ + 0.06), 0.008, sides=4)
goods.rod((TX - 0.005, TY - 0.1, TZ + 0.075), (TX + 0.05, TY - 0.1, TZ + 0.085), 0.024, 'cm_paint', sides=6, end_radius=0.012, colour=(70, 110, 190), caps=True)
goods.rod((TX + 0.05, TY - 0.1, TZ + 0.085), (TX + 0.078, TY - 0.1, TZ + 0.082), 0.008, 'cm_brass', sides=4, end_radius=0.001)
for dx in (0.16, 0.24):
    goods.rod((TX + dx, TY - 0.13, TZ + 0.025), (TX + dx + 0.04, TY - 0.03, TZ + 0.025), 0.028, 'cj_wood5', sides=6, end_radius=0.012, caps=True)
for i in range(7):
    goods.rod((TX + 0.12 + 0.02 * i, TY - 0.17 + 0.006 * (i % 2), TZ + 0.005), (TX + 0.137 + 0.02 * i, TY - 0.17, TZ + 0.005), 0.004, 'cm_brass', sides=3)
goods.face([(TX - 0.3, TY - 0.22, TZ + 0.004), (TX - 0.16, TY - 0.22, TZ + 0.004), (TX - 0.16, TY - 0.15, TZ + 0.004), (TX - 0.3, TY - 0.15, TZ + 0.004)],
           (0, 0, 1), 'cm_tags', uv=[(0, 0.25), (0.5, 0.25), (0.5, 0), (0, 0)])
# The empty perch of a parrot, between the counter and the door.
PX, PY = -31.58, -21.3
shop.rod((PX, PY, F0), (PX, PY, F0 + 0.04), 0.2, 'cj_wood5', sides=10, caps=True)
shop.rod((PX, PY, F0), (PX, PY, F0 + 1.42), 0.022, 'cj_wood5', sides=6)
shop.rod((PX, PY - 0.24, F0 + 1.42), (PX, PY + 0.24, F0 + 1.42), 0.02, 'cj_wood1', sides=6, caps=True)
shop.rod((PX, PY, F0 + 1.05), (PX, PY, F0 + 1.07), 0.17, 'cm_brass', sides=10, caps=True)
for dy in (-0.21, 0.21):
    shop.rod((PX, PY + dy, F0 + 1.34), (PX, PY + dy, F0 + 1.4), 0.035, 'cm_brass', sides=8, end_radius=0.05, caps=True)
shop.stop((PX - 0.1, PY - 0.1, F0), (PX + 0.1, PY + 0.1, F0 + 1.45))
goods.face([(PX + 0.26, PY - 0.02, F0 + 0.004), (PX + 0.32, PY - 0.01, F0 + 0.004), (PX + 0.42, PY + 0.09, F0 + 0.004),
            (PX + 0.35, PY + 0.06, F0 + 0.004)], (0, 0, 1), 'cm_paint', (60, 170, 80))
shop.make('ar_cm_shop')

# The chair for whoever waits.
chair = sets.Set(p, 'chair', (-28.74, -21.55, F0), 270, 4)
waiting = chair.game(2120, 0, 0)

# ---------------------------------------------------------------------------------------------------------------- upstairs
up = Mesh()
# The bed, along the north wall, with its head at the front wall.
up.box((X0 + 0.02, Y1 - 0.98, F1 + 0.25), (-29.9, Y1 - 0.02, F1 + 0.4), 'cj_wood5', skip='xY')
up.box((X0 + 0.05, Y1 - 0.95, F1 + 0.4), (-29.95, Y1 - 0.05, F1 + 0.56), 'cm_white', skip='z', colour=(226, 220, 205))
up.box((-31.2, Y1 - 0.99, F1 + 0.36), (-29.93, Y1 - 0.04, F1 + 0.585), 'cm_quilt', tile=0.9)
up.box((X0 + 0.12, Y1 - 0.85, F1 + 0.56), (-31.42, Y1 - 0.16, F1 + 0.67), 'cm_white', skip='z')
up.box((X0, Y1 - 0.99, F1), (X0 + 0.06, Y1 - 0.01, F1 + 1.05), 'cj_wood5', skip='xY')
up.box((-29.9, Y1 - 0.99, F1), (-29.84, Y1 - 0.01, F1 + 0.7), 'cj_wood5', skip='Y')
up.stop((X0, Y1 - 1.0, F1), (-29.84, Y1, F1 + 0.6))
# A stool beside it with an alarm clock and a glass of water.
up.box((-29.72, Y1 - 0.4, F1 + 0.46), (-29.36, Y1 - 0.04, F1 + 0.5), 'cj_wood1')
for x, y in ((-29.7, Y1 - 0.38), (-29.4, Y1 - 0.38), (-29.7, Y1 - 0.08), (-29.4, Y1 - 0.08)):
    up.box((x, y, F1), (x + 0.02, y + 0.02, F1 + 0.46), 'cj_wood5', skip='zZ')
up.stop((-29.72, Y1 - 0.4, F1), (-29.36, Y1, F1 + 0.5))
clock((-29.55, Y1 - 0.2, F1 + 0.59), (0, -1, 0), 0.075, 6, 'brass', up)
for dx in (-0.05, 0.05):
    up.rod((-29.55 + dx, Y1 - 0.22, F1 + 0.665), (-29.55 + dx * 1.3, Y1 - 0.22, F1 + 0.7), 0.012, 'cm_brass', sides=8, end_radius=0.03, caps=True)
up.face([(-31.0, -23.0, F1 + 0.004), (-29.1, -23.0, F1 + 0.004), (-29.1, -19.2, F1 + 0.004), (-31.0, -19.2, F1 + 0.004)], (0, 0, 1),
        'cm_rug', fit=True)
# The wardrobe at the front wall, its two doors towards the room.
WA, WB = -20.75, -19.65
up.box((X0, WA, F1), (X0 + 0.55, WB, F1 + 1.95), 'cj_wood1', skip='xz', colour=(150, 106, 82), tile=1.0, stop=True)
up.box((X0, WA - 0.03, F1 + 1.95), (X0 + 0.6, WB + 0.03, F1 + 2.02), 'cj_wood5', skip='x')
for y in (WA + 0.04, (WA + WB) / 2 + 0.015):
    up.box((X0 + 0.55, y, F1 + 0.1), (X0 + 0.565, y + (WB - WA) / 2 - 0.055, F1 + 1.86), 'cj_wood5', skip='x', tile=1.0)
for y in (-20.25, -20.15):
    up.rod((X0 + 0.575, y, F1 + 0.95), (X0 + 0.575, y, F1 + 1.08), 0.014, 'cm_brass', sides=5, caps=True)
# A chest of drawers with his books on it and a lamp.
CA, CB = -26.65, -25.85
up.box((X0, CA, F1), (X0 + 0.45, CB, F1 + 0.86), 'cj_wood5', skip='xz', stop=True)
up.box((X0, CA - 0.02, F1 + 0.86), (X0 + 0.48, CB + 0.02, F1 + 0.9), 'cj_wood1', skip='x', colour=(190, 140, 104))
for k in range(3):
    z = F1 + 0.08 + 0.26 * k
    up.box((X0 + 0.45, CA + 0.05, z), (X0 + 0.465, CB - 0.05, z + 0.22), 'cj_wood1', skip='x', colour=(170, 124, 96), tile=0.8)
    for y in (CA + 0.25, CB - 0.25):
        up.rod((X0 + 0.465, y, z + 0.11), (X0 + 0.49, y, z + 0.11), 0.022, 'cm_brass', sides=6, caps=True)
y = CA + 0.06
for i, (wide, tall, tint) in enumerate(((0.05, 0.24, (130, 48, 40)), (0.04, 0.27, (52, 84, 66)), (0.07, 0.23, (60, 62, 104)),
                                        (0.045, 0.25, (150, 112, 60)), (0.055, 0.21, (96, 50, 72)), (0.04, 0.26, (70, 70, 70)))):
    up.box((X0 + 0.04, y, F1 + 0.9), (X0 + 0.23, y + wide, F1 + 0.9 + tall), 'cm_paint', skip='z', colour=tint, tile=0.4)
    y += wide + 0.003
up.rod((X0 + 0.22, CB - 0.2, F1 + 0.9), (X0 + 0.22, CB - 0.2, F1 + 0.93), 0.08, 'cm_brass', sides=8, caps=True)
up.rod((X0 + 0.22, CB - 0.2, F1 + 0.93), (X0 + 0.22, CB - 0.2, F1 + 1.14), 0.012, 'cm_brass', sides=5)
up.rod((X0 + 0.22, CB - 0.2, F1 + 1.12), (X0 + 0.22, CB - 0.2, F1 + 1.3), 0.13, 'cm_white', sides=10, end_radius=0.07,
       colour=(255, 224, 170), glow=True, inside=True)
# A crate of old parts beside the works.
up.box((-28.95, -26.85, F1), (-28.45, -26.4, F1 + 0.34), 'cj_wood1', skip='z', colour=(200, 170, 130), tile=0.6, stop=True)
flat(up, -28.95, -28.45, -26.85, -26.4, F1 + 0.26, 1, 'metalic_64', colour=(110, 110, 110), tile=0.3)
for i, (x, y, r) in enumerate(((-28.83, -26.72, 0.1), (-28.62, -26.6, 0.13), (-28.78, -26.52, 0.07))):
    up.disc((x, y, F1 + 0.29 + 0.012 * i), (0.1, 0.15, 1), r, 'cm_brass', sides=9)

# The watches of the earthquake: a flat case on the north wall, five watches and a sixth, each with a card.
pt, n, right = on_wall((-28.35, Y1, F1), (0, -1, 0))
slab(up, pt, -0.62, 0.62, 0.95, 1.78, 0, 0.035, 'cj_wood5', tile=0.6)
slab(up, pt, -0.57, 0.57, 1.0, 1.73, 0.035, 0.038, 'cm_velvet', colour=(200, 190, 200))
for i in range(6):
    u, z = -0.37 + 0.37 * (i % 3), 1.62 - 0.36 * (i // 3)
    up.disc(pt(u, z, 0.052), n, 0.07, 'cm_faces', cell=STOPPED, sides=14)
    up.rod(pt(u, z, 0.035), pt(u, z, 0.048), 0.079, 'cm_brass', sides=14)
    up.rod(pt(u, z + 0.075, 0.045), pt(u, z + 0.1, 0.045), 0.012, 'cm_brass', sides=6, caps=True)
    cu, cv = (i % 3) / 3, (i // 3) / 2
    up.face([pt(u - 0.14, z - 0.19, 0.042), pt(u + 0.14, z - 0.19, 0.042), pt(u + 0.14, z - 0.085, 0.042), pt(u - 0.14, z - 0.085, 0.042)], n,
            'cm_names', uv=[(cu, cv + 0.5), (cu + 1 / 3, cv + 0.5), (cu + 1 / 3, cv), (cu, cv)], light=1.1)
up.face([pt(-0.24, 0.72, 0.01), pt(0.24, 0.72, 0.01), pt(0.24, 0.92, 0.01), pt(-0.24, 0.92, 0.01)], n, 'cm_quake', fit=True, light=1.1)

# The works of the clock of the city hall, on two trestles in the south. Its front looks north.
WX, WY, WZ = -30.0, -25.45, F1
IRON = (86, 92, 96)
for dx in (-0.68, 0.68):
    for dy in (-0.28, 0.28):
        up.rod((WX + dx * 1.05, WY + dy * 1.25, F1), (WX + dx, WY + dy, F1 + 0.55), 0.035, 'cj_wood5', sides=4)
    up.box((WX + dx - 0.05, WY - 0.34, F1 + 0.53), (WX + dx + 0.05, WY + 0.34, F1 + 0.62), 'cj_wood5')
for y in (WY - 0.26, WY + 0.26):
    for dx in (-0.72, 0.72):
        up.box((WX + dx - 0.04, y - 0.025, F1 + 0.62), (WX + dx + 0.04, y + 0.025, F1 + 1.42), 'metalic_64', colour=IRON)
    for z in (0.62, 0.95, 1.36):
        up.box((WX - 0.68, y - 0.02, F1 + z), (WX + 0.68, y + 0.02, F1 + z + 0.06), 'metalic_64', skip='xX', colour=IRON)
for dx, z, r in ((-0.35, 1.0, 0.2), (0.12, 1.16, 0.12), (0.45, 0.93, 0.17)):
    up.rod((WX + dx, WY - 0.28, F1 + z), (WX + dx, WY + 0.33, F1 + z), 0.022, sides=6, caps=True)
    up.rod((WX + dx - 0.1, WY - 0.08, F1 + z - 0.05), (WX + dx - 0.1, WY + 0.08, F1 + z - 0.05), r * 0.5, 'cm_brass', sides=10, caps=True)
up.rod((WX - 0.55, WY - 0.1, F1 + 0.78), (WX + 0.6, WY - 0.1, F1 + 0.78), 0.1, 'cj_wood5', sides=10, caps=True)     # the drum of the rope
up.rod((WX + 0.3, WY - 0.1, F1 + 0.78), (WX + 0.3, WY - 0.1, F1 + 0.05), 0.012, 'cm_paint', sides=4, colour=(190, 170, 130))
up.rod((WX + 0.3, WY - 0.1, F1 + 0.05), (WX + 0.3, WY - 0.1, F1 + 0.32), 0.11, 'metalic_64', sides=8, colour=IRON, caps=True)
up.stop((WX - 0.8, WY - 0.36, F1), (WX + 0.8, WY + 0.36, F1 + 1.45))
# Its dial leans against the south wall beside them, with the two long hands.
DX = -30.7
up.disc((DX, Y0 + 0.14, F1 + 0.78), (0, 1, 0.12), 0.76, 'cm_great', sides=24)
for u, long_ in ((0.0, 0.95), (0.16, 0.66)):
    a, b = np.array((-28.25 + u, Y0 + 0.2, F1)), np.array((-28.15 + u, Y0 + 0.03, F1 + long_))
    up.rod(a, b, 0.028, 'metalic_64', sides=4, end_radius=0.006, colour=(40, 40, 44))
    up.disc(a + (b - a) * 0.22 + (0, 0.035, 0), (0, 1, 0.15), 0.05 + 0.02 * (u > 0), 'metalic_64', sides=8, colour=(40, 40, 44))
up.stop((DX - 0.78, Y0, F1), (DX + 0.78, Y0 + 0.24, F1 + 1.55))
# The years, crossed out, on the wall over the works.
up.face([(-30.2, Y0 + 0.006, F1 + 1.62), (-29.1, Y0 + 0.006, F1 + 1.62), (-29.1, Y0 + 0.006, F1 + 2.17), (-30.2, Y0 + 0.006, F1 + 2.17)],
        (0, 1, 0), 'cm_tally', fit=True, light=1.1)
# His table, with a pot, a cup and a plate, at the back wall.
KX, KY = -27.75, -24.05
up.box((KX - 0.38, KY - 0.42, F1 + 0.70), (KX + 0.38, KY + 0.42, F1 + 0.74), 'cj_wood1', colour=(214, 180, 140), tile=0.8)
for dx in (-0.34, 0.3):
    for dy in (-0.38, 0.34):
        up.box((KX + dx, KY + dy, F1), (KX + dx + 0.04, KY + dy + 0.04, F1 + 0.70), 'cj_wood5', skip='zZ')
up.stop((KX - 0.38, KY - 0.42, F1), (KX + 0.38, KY + 0.42, F1 + 0.74))
up.rod((KX + 0.1, KY + 0.2, F1 + 0.74), (KX + 0.1, KY + 0.2, F1 + 0.93), 0.075, 'cm_paint', sides=10, end_radius=0.055, colour=(60, 90, 130), caps=True)
up.rod((KX + 0.05, KY + 0.15, F1 + 0.8), (KX - 0.06, KY + 0.09, F1 + 0.9), 0.012, 'cm_paint', sides=5, colour=(60, 90, 130))
up.rod((KX - 0.2, KY - 0.1, F1 + 0.74), (KX - 0.2, KY - 0.1, F1 + 0.83), 0.04, 'cm_white', sides=10, end_radius=0.045, caps=True)
up.disc((KX - 0.14, KY + 0.16, F1 + 0.746), (0, 0, 1), 0.12, 'cm_white', sides=14)
for i, (dx, dy) in enumerate(((0.12, -0.22), (0.2, -0.12), (-0.02, -0.25))):
    up.disc((KX + dx, KY + dy, F1 + 0.745 + 0.002 * i), (0, 0, 1), 0.07 - 0.012 * i, 'cm_brass', sides=10)
# A shelf of spare movements and bottles of oil on the back wall above the table.
for z in (1.35, 1.75):
    up.box((X1 - 0.22, -25.0, F1 + z), (X1, -23.4, F1 + z + 0.03), 'cj_wood5', skip='X')
    for i in range(6):
        y = -24.85 + 0.27 * i
        if (i + int(z * 2)) % 3:
            up.disc((X1 - 0.14, y, F1 + z + 0.11), (-1, 0, 0.1), 0.075, 'cm_brass', sides=10)
            up.disc((X1 - 0.146, y, F1 + z + 0.11), (-1, 0, 0.1), 0.022, 'metalic_64', sides=6)
        else:
            up.rod((X1 - 0.11, y, F1 + z + 0.03), (X1 - 0.11, y, F1 + z + 0.17), 0.04, 'cm_paint', sides=8, colour=(120, 90, 40), caps=True)
up.make('ar_cm_up')

sets.cooker(p, (X1, -26.35, F1), 180, (222, 218, 206), splash=False)
seat = sets.Set(p, 'kitchen chair', (KX, KY - 0.68, F1), 180, 6)   # these chairs look 90 degrees clockwise of this
seat.game(2120, 0, 0)
armchair = sets.Set(p, 'armchair', (-31.35, -21.6, F1), 0, 7)
armchair.game(1735, 0, 0)

# Three wheels of the great clock that turn, in front of its frame.
for i, (dx, z, r, speed) in enumerate(((-0.35, 1.0, 0.27, 9), (0.12, 1.16, 0.17, -15), (0.45, 0.93, 0.23, -11))):
    centre = (WX + dx, WY + 0.305, F1 + z)
    wheel = Mesh(centre)
    teeth = 20
    ring = lambda a, rad: (centre[0] + rad * math.cos(a), centre[1], centre[2] + rad * math.sin(a))
    for k in range(teeth):
        a, b = 2 * math.pi * k / teeth, 2 * math.pi * (k + 1) / teeth
        mid = (a + b) / 2
        for side in (1, -1):
            wheel.face([ring(a, r * 0.78), ring(a, r * 0.92), ring(b, r * 0.92), ring(b, r * 0.78)], (0, side, 0), 'cm_brass', tile=0.3)
            wheel.face([ring(a, r * 0.92), ring(mid - 0.04, r), ring(mid + 0.04, r), ring(b, r * 0.92)], (0, side, 0), 'cm_brass', tile=0.3)
    for k in range(4):
        a = math.pi * k / 2 + 0.4
        d = np.array((-math.sin(a), 0, math.cos(a))) * r * 0.09
        for side in (1, -1):
            wheel.face([np.array(ring(a, r * 0.1)) - d, np.array(ring(a, r * 0.8)) - d, np.array(ring(a, r * 0.8)) + d,
                        np.array(ring(a, r * 0.1)) + d], (0, side, 0), 'cm_brass', tile=0.3, light=0.9)
    for side in (1, -1):
        wheel.disc((centre[0], centre[1] + side * 0.004, centre[2]), (0, side, 0), r * 0.16, 'metalic_64', sides=8)
    moving.turn(p, wheel.make('ar_cm_wheel%d' % i, centre), 'y', speed, hours=(8, 22))

# Photographs: the city hall with its clock, which has stood still since 1981, and the bridge.
hall = pictures.photo((-2712, 374, 24), (-2766, 374, 36), (512, 384), old=True, fov=62)
sets.picture(p, (X1, -21.3, F1), 180, hall, width=0.95, height=0.7, z=1.55, mount=0.05, seed=8)
bridge = pictures.photo((-2560, 1290, 40), (-2680, 1500, 60), (512, 384), old=True)
sets.picture(p, (X0, -26.25, F1), 0, bridge, width=0.62, height=0.46, z=1.55, mount=0.035, seed=9)

# ---------------------------------------------------------------------------------------------------------------- lamps
lamps = Mesh()
for floor, ceiling in ((F0, C0), (F1, C1)):
    for x, y in LAMPS[floor]:
        lamps.rod((x, y, ceiling - 0.22), (x, y, ceiling), 0.008, colour=(60, 56, 50), sides=3)
        lamps.rod((x, y, ceiling - 0.36), (x, y, ceiling - 0.22), 0.2, 'cm_paint', sides=10, end_radius=0.06, colour=(70, 110, 90))
        lamps.disc((x, y, ceiling - 0.358), (0, 0, -1), 0.2, 'cm_white', sides=10, glow=True, colour=(255, 236, 190))
lamps.make('ar_cm_lamps')
goods.make('ar_cm_goods')
glass.make('ar_cm_glass')

# ---------------------------------------------------------------------------------------------------------------- the door
p.door('shop_narrow', (-32.08, DOOR[0] - 0.03, F0), 90)

# ---------------------------------------------------------------------------------------------------------------- the zone
low, high = local(X0, Y0, F0 - 0.3), local(X1, Y1, C1 + 0.2)
p.ini = '''[Indoor.ClockmakerSF]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=E. Moss, Clockmaker
Sky=4
Windows=1
''' % (*np.minimum(low, high), *np.maximum(low, high))

# The game hides what is behind the middle of this block, and the room is inside it.
p.map_lines.append('NoOccluder=-1843.54, 1124.82, -51.1648')

# ---------------------------------------------------------------------------------------------------------------- the people
h = life.Home(p)
for name, x, y, z in (('street', -33.6, -19.4, PAVE), ('doorstep', -32.55, -19.4, F0), ('inside', -31.0, -19.4, F0),
                      ('middle', -29.6, -20.0, F0), ('before the chair', -29.3, -21.55, F0), ('counter', -30.3, -21.3, F0),
                      ('passage', -29.4, -21.6, F0), ('behind', -29.4, -23.1, F0), ('bench', -30.45, -23.6, F0),
                      ('stair side', -29.05, -18.8, F0), ('foot', -27.9, -18.55, F0), ('low', -27.9, -19.2, ramp_z(-19.2)),
                      ('halfway', -27.9, -21.1, ramp_z(-21.1)), ('top', -27.9, -23.45, F1), ('landing', -29.1, -23.45, F1),
                      ('by the works', -29.9, -24.5, F1), ('by the table', -28.65, -23.7, F1), ('cooker side', -28.55, -26.1, F1),
                      ('middle up', -29.6, -21.4, F1), ('before the chair up', -30.6, -21.6, F1), ('beside the bed', -30.6, -19.45, F1),
                      ('watches', -28.4, -18.55, F1), ('north up', -29.3, -18.6, F1)):
    h.point(name, x, y, z)
h.link('street', 'doorstep', 'inside', 'middle', 'before the chair')
h.link('inside', 'counter', 'passage', 'behind', 'bench')
h.link('middle', 'passage')
h.link('middle', 'stair side', 'foot', 'low', 'halfway', 'top', 'landing', 'by the works')
h.link('landing', 'by the table', 'cooker side')
h.link('landing', 'middle up', 'before the chair up')
h.link('middle up', 'beside the bed')
h.link('middle up', 'north up', 'watches')
h.spot('bench', 'bench', (STOOL[0], STOOL[1]), (-1, 0), 'at_table', F0, up=0.14)
h.spot('serving', 'behind', (-30.5, -22.95), (0, 1), 'stand', F0)
h.spot('works', 'by the works', (-29.9, -24.65), (0, -1), 'look', F1)
h.spot('cooker', 'cooker side', (-28.1, -26.3), (1, 0), 'stand', F1)
h.spot('armchair', 'before the chair up', (-31.3, -21.6), (1, 0), 'sit', F1, up=0.1)
h.spot('bed', 'beside the bed', (-30.9, -18.4), (0, -1), 'sleep_left', F1, up=-0.14)
h.spot('customer at the counter', 'counter', (-30.6, -21.35), (0, -1), 'talk', F0)
h.spot('waiting', 'before the chair', (-28.8, -21.55), (-1, 0), 'sit', F0, up=0.08)
h.spot('at the door', 'street', (-33.5, -20.2), (1, 0), 'look', PAVE)
h.away_during('CPRACE', 'FARLIE4')
h.away(-34.5, -5.0, PAVE)
h.away(-34.5, -36.0, PAVE)
h.person(228, 'man', {0: 'bed', 7: 'cooker', 8: 'bench', 10: 'serving', 11: 'bench', 16: 'serving', 18: 'armchair', 19: 'works',
                      23: 'bed'})
# The customer comes before the shop is open, and waits.
h.person(224, 'woman', {0: 'out', 7: 'at the door', 8: 'waiting', 10: 'customer at the counter', 11: 'out', 16: 'customer at the counter', 17: 'out'})

# ---------------------------------------------------------------------------------------------------------------- what must work
p.street = local(-33.8, -19.4, PAVE + 0.1)
# The door and the light over it. The painted door, which the check measures from, lay 17 cm behind the brick.
p.opening((-32.102, DOOR[0], F0), (X0 + 0.02, DOOR[1], DOOR_HEAD), 0)
p.opening((-32.102, DOOR[0], FAN[0]), (X0 + 0.02, DOOR[1], FAN[1]), 0)
p.opening((-32.102, BAY[0], BAY_SILL), (X0 + 0.02, BAY[1], BAY_HEAD), 0)
GROUND = {'inside the door': (-31.0, -19.4), 'at the counter': (-30.4, -21.35), 'behind the counter': (-30.4, -22.9),
          'at the workbench': (-30.55, -24.3), 'south shelves': (-29.0, -25.8), 'at the cuckoo': (-29.0, -18.8),
          'at the grandfather clock': (-30.1, -18.9), 'foot of the stair': (-27.9, -18.55)}
UPPER = {'top of the stair': (-28.2, -23.5), 'at the works': (-29.9, -24.5), 'at the cooker': (-28.4, -26.0),
         'window': (-31.0, -23.8), 'by the bed': (-30.4, -19.4), 'at the watches': (-28.35, -18.5)}
p.goals = {n: local(x, y, F0 + 0.2) for n, (x, y) in GROUND.items()}
p.goals.update({n: local(x, y, F1 + 0.2) for n, (x, y) in UPPER.items()})
EYES = [local(x, y, F0 + 1.6) for x, y in ((-31.2, -19.4), (-30.0, -20.6), (-29.0, -22.2), (-30.4, -23.4), (-28.6, -25.6), (-29.0, -18.8))] \
    + [local(x, y, F1 + 1.6) for x, y in ((-28.0, -23.8), (-30.2, -24.3), (-30.0, -20.5), (-28.5, -18.6), (-31.0, -23.5))]

p.explain('a51_glass is see-through', 'the glass top of the counter')
p.explain('door opening at [-1872.   1125.3] (floor 2)', 'that is the light over the shop door, not a way through')
p.explain('clips: ar_cm_shell', 'the shell is the walls themselves')
p.explain('clips: new at [-1871.4, 1120.6]',
          'one model holds the window upstairs, the stove and the two photos, and only the window frame goes out, through its own hole')
p.explain('through a hole', 'the opening of the stair, with a rail around it')
p.explain('without a visible floor', 'the opening of the stair, with a rail around it')


def look(eye, target, size=(800, 500), fov=80, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


E0, E1 = F0 + 1.7, F1 + 1.65
VIEWS = {'street': ((-39.5, -18.0, 0.3), (-32.2, -22.6, 0.4), 70),
         'front': ((-39.2, -22.3, 0.2), (-32.2, -22.3, 0.45), 62),
         'from the door': ((-31.3, -19.1, E0), (-29.6, -24.5, F0 + 0.9), 88),
         'counter': ((-29.5, -20.3, E0), (-31.0, -23.6, F0 + 0.7), 85),
         'workbench': ((-29.7, -23.5, E0), (-32.0, -24.6, F0 + 0.8), 82),
         'bench close': ((-30.6, -23.7, F0 + 1.5), (-31.7, -24.45, F0 + 0.85), 75),
         'south wall': ((-29.6, -23.0, E0), (-29.8, -26.9, F0 + 1.5), 85),
         'back': ((-31.4, -24.2, E0), (-27.4, -22.5, F0 + 1.3), 88),
         'north': ((-29.9, -20.7, E0), (-29.8, -17.9, F0 + 1.0), 88),
         'door side': ((-28.9, -19.2, E0), (-32.0, -21.3, F0 + 1.1), 90),
         'stair': ((-31.4, -18.8, E0), (-28.0, -21.8, F0 + 1.2), 82),
         'up from the stair': ((-27.9, -23.3, E1), (-31.4, -22.0, F1 + 0.6), 90),
         'works': ((-29.2, -22.8, E1), (-30.2, -26.6, F1 + 0.8), 82),
         'bed': ((-29.0, -20.3, E1), (-31.2, -17.9, F1 + 0.6), 85),
         'watches': ((-28.7, -19.4, F1 + 1.55), (-28.3, -17.9, F1 + 1.25), 72),
         'cooker': ((-30.6, -23.6, E1), (-27.4, -25.6, F1 + 0.9), 82),
         'window up': ((-28.6, -22.6, E1), (-32.0, -24.4, F1 + 0.8), 80),
         'middle up': ((-27.9, -18.8, E1), (-31.6, -23.4, F1 + 0.5), 92),
         'landing': ((-30.9, -23.6, E1), (-27.4, -20.6, F1 + 1.0), 85)}


def plan(z, size):
    return scene.picture(p.things(), local(-29.6, -23.6, z + 8.2), local(-29.6, -22.4, z - 1.0), size, 66, cut=ORIGIN[2] + z)


def pictures_out():
    folder = p.save()
    tmp = os.path.join(folder, 'tmp')
    os.makedirs(tmp, exist_ok=True)
    wanted = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--view=')]
    for name, (eye, target, fov) in VIEWS.items():
        if not wanted or name in wanted[0].split(','):
            look(eye, target, (1600, 1000), fov, swings=p if name in ('from the door', 'north') and '--swings' in sys.argv else None).save(
                os.path.join(tmp, name.replace(' ', '_') + '.png'))
    if wanted:
        return
    out = Image.new('RGB', (1600, 900), (20, 20, 20))
    for i, name in enumerate(('front', 'from the door', 'workbench', 'works', 'up from the stair', 'watches')):
        out.paste(Image.open(os.path.join(tmp, name.replace(' ', '_') + '.png')).resize((533, 450), Image.LANCZOS), (533 * (i % 3), 450 * (i // 3)))
    out.save(os.path.join(folder, 'progress.png'))
    both = Image.new('RGB', (1800, 1300), (20, 20, 20))
    for i, z in enumerate((F0 + 2.2, F1 + 2.0)):
        both.paste(scene.picture(p.things() + door_marks(), local(-29.65, -22.4, z + 8.5), local(-29.65, -22.4, z - 3), (900, 1300), 52,
                                 cut=ORIGIN[2] + z, up=(1, 0, 0)), (900 * i, 0))
    both.save(os.path.join(folder, 'plan.png'))


def door_marks():
    import swings
    return swings.marks(p)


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
