"""The Kwan family bakery (關記餅家), which bakes fortune cookies, in an alley south of Chinatown, San Fierro, 1992.

The alley runs between two blocks, 3.6 m wide and flat. The north face of the south block (shoppie6_sfs) is blank there. We cut a
door and two windows into it and build the bakery behind: the workshop with the turning baking machine and the table where two women
fold the cookies, the small shop with its counter, and behind a partition the room with the printing press and the writer's desk.

One story for those who look: every Friday the writer types the same sentence, "The light on the stairs is still on.", and it goes
into one cookie of one carton. The slips lie beside the typewriter, the Fridays are circled on the calendar, and one carton is marked.

Everything is laid out in the frame F: x goes along the wall, to the right of someone who looks at it from the alley, y goes into the
building, z is the height over the floor.
"""
import calendar
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import moving
import scene
import sets
import txd
from place import Place

p = Place('CookieBakerySF', 'shoppie6_sfs', (-2201, 348), 100440)

WALL_Y = 366.2                                     # the blank wall of the alley, in the world
F = np.array(((-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)))  # rows: model_point = f @ F + ORIGIN
ORIGIN = p.building.local((-2229.4, WALL_Y, 34.34))
F_ROWS = F @ p.building.rows


def local(f):
    return np.asarray(f, float) @ F + ORIGIN


def world(f):
    return p.world(local(f))[0]


def heading(dx, dy):
    x, y = (world((dx, dy, 0)) - world((0, 0, 0)))[:2]
    return round(float(np.degrees(np.arctan2(-x, y)))) % 360


X0, X1 = 0.0, 8.0                                  # inner faces of the side walls
Y0, Y1 = 0.25, 7.0                                 # inner faces of the front and back wall
H = 3.0                                            # ceiling
PART, THICK = 4.45, 0.1                            # the partition to the back room
GAP = (4.75, 5.8)                                  # its doorway
DOOR = (6.36, 7.25)                                # the street door
DOOR_HIGH = 2.07
BIG = (0.85, 4.45, 0.95, 2.35)                     # the window of the workshop: x from, to, z from, to
SMALL = (5.0, 5.95, 1.05, 2.25)                    # the window beside the door
HOLES = [BIG, SMALL, (DOOR[0], DOOR[1], 0.0, DOOR_HIGH)]


# ---------------------------------------------------------------------------------------------------------------- textures
def font(size, name='simsun'):
    return ImageFont.truetype('C:/Windows/Fonts/%s' % (name + ('.ttc' if name == 'simsun' else '.ttf')), size)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def centred(picture, box, text, size, colour, name='georgia'):
    """Text in the middle of a box, made smaller until it fits with a margin."""
    d = ImageDraw.Draw(picture)
    x0, y0, x1, y1 = box
    while True:
        l, t, r, b = d.textbbox((0, 0), text, font=font(size, name))
        if r - l <= (x1 - x0) * 0.9 and b - t <= (y1 - y0) * 0.92:
            break
        size -= 1
    d.text(((x0 + x1 - r - l) / 2, (y0 + y1 - b - t) / 2), text, font=font(size, name), fill=colour)


p.texture('kb_wood', like=(sets.TEXTURES['cj_wood1'], 'cj_wood1'))
p.texture('kb_metal', like=(sets.TEXTURES['metalic_64'], 'metalic_64'))
sets.glass(p)
p.texture('kb_white', Image.new('RGB', (16, 16), (245, 245, 242)), plain=True)
p.texture('kb_plaster', paper((64, 64), (232, 222, 192), 1, 5), plain=True)

tiles = paper((64, 64), (216, 226, 214), 2, 3)
d = ImageDraw.Draw(tiles)
for k in (0, 32):
    d.line((0, k, 63, k), fill=(150, 156, 146), width=2)
    d.line((k, 0, k, 63), fill=(150, 156, 146), width=2)
p.texture('kb_tiles', tiles, plain=True)

floor = paper((64, 64), (176, 108, 78), 3, 7)
grain = np.random.default_rng(4).normal(0, 7, (32, 32, 1))
cream = Image.fromarray(np.clip(np.array((206, 188, 150)) + grain, 0, 255).astype(np.uint8))
floor.paste(cream, (0, 0))
floor.paste(cream, (32, 32))
p.texture('kb_floor', floor, plain=True)

sack = paper((128, 128), (186, 162, 116), 5, 9)
d = ImageDraw.Draw(sack)
for k in range(0, 128, 4):
    d.line((0, k, 127, k), fill=(170, 146, 102))
    d.line((k, 0, k, 127), fill=(198, 176, 130))
p.texture('kb_sack', sack, plain=True)
card = paper((64, 64), (176, 138, 92), 6, 6)
ImageDraw.Draw(card).rectangle((0, 27, 63, 37), fill=(156, 120, 80))
p.texture('kb_card', card, plain=True)

# Signs and papers, in one texture of 1024 x 1024.
PAPERS = {}

sign = paper((1024, 128), (128, 28, 22), 10, 4)
ImageDraw.Draw(sign).rectangle((6, 6, 1017, 121), outline=(216, 176, 84), width=5)
centred(sign, (16, 6, 376, 122), '關 記 餅 家', 92, (244, 210, 112), 'simsun')
centred(sign, (380, 10, 1012, 82), 'KWAN FAMILY BAKERY', 60, (244, 228, 180), 'georgiab')
centred(sign, (380, 76, 1012, 120), 'Fortune cookies since 1951', 36, (240, 224, 190), 'georgiai')
PAPERS['sign'] = sign
blade = paper((192, 256), (128, 28, 22), 11, 4)
ImageDraw.Draw(blade).rectangle((6, 6, 185, 249), outline=(216, 176, 84), width=5)
centred(blade, (8, 16, 184, 164), '餅', 140, (244, 210, 112), 'simsun')
centred(blade, (8, 168, 184, 244), 'COOKIES', 40, (244, 228, 180), 'georgiab')
PAPERS['blade'] = blade

price = paper((256, 192), (238, 230, 204), 12, 3)
for i, (text, size) in enumerate((('BROKEN COOKIES', 40), ('$1 a bag', 56), ('same fortunes', 30))):
    centred(price, (4, 10 + 58 * i, 252, 68 + 58 * i), text, size, (34, 36, 96), 'segoepr')
PAPERS['price'] = price

month = paper((256, 384), (236, 230, 212), 13, 3)
d = ImageDraw.Draw(month)
d.rectangle((0, 0, 255, 118), fill=(166, 36, 28))
centred(month, (0, 4, 256, 72), '壬申年', 56, (244, 214, 130), 'simsun')
centred(month, (0, 72, 256, 116), '1992', 40, (244, 214, 130), 'georgiab')
centred(month, (0, 124, 256, 160), 'SEPTEMBER', 28, (40, 30, 26))
for row, week in enumerate([['S', 'M', 'T', 'W', 'T', 'F', 'S']] + calendar.Calendar(6).monthdayscalendar(1992, 9)):
    for i, day in enumerate(week):
        if day:
            box = (8 + 34 * i, 166 + 34 * row, 42 + 34 * i, 200 + 34 * row)
            centred(month, box, str(day), 20, (166, 36, 28) if i == 0 else (40, 30, 26))
            if i == 5 and row:
                d.ellipse((box[0] + 1, box[1] + 3, box[2] - 1, box[3] - 1), outline=(196, 40, 30), width=2)
PAPERS['calendar'] = month

stove = paper((128, 320), (184, 36, 28), 14, 4)
ImageDraw.Draw(stove).rectangle((5, 5, 122, 314), outline=(222, 180, 80), width=5)
for i, c in enumerate('定福灶君'):
    centred(stove, (8, 14 + 73 * i, 120, 87 + 73 * i), c, 68, (248, 214, 112), 'simsun')
PAPERS['stove'] = stove

luck = paper((192, 192), (186, 38, 28), 15, 4)
d = ImageDraw.Draw(luck)
d.polygon(((96, 4), (188, 96), (96, 188), (4, 96)), outline=(222, 180, 80), width=4)
centred(luck, (30, 30, 162, 162), '福', 116, (30, 18, 14), 'simsun')
PAPERS['luck'] = luck

# The sentences that were refused, each crossed out in red. One of them is the only joke of the place.
refused = paper((640, 384), (150, 112, 72), 16, 9)
d = ImageDraw.Draw(refused)
d.rectangle((0, 0, 639, 383), outline=(90, 60, 36), width=10)
centred(refused, (20, 8, 620, 58), 'NOT THESE', 38, (30, 20, 16), 'courbd')
SENTENCES = ('A long journey will be long.', 'You will meet a stranger.', 'You will be hungry in one hour.', 'Your shoes will tire.',
             'Wait. Then wait more.', 'Someone thinks you are tall.', 'Good news on a Tuesday.', 'The sea remembers you.')
tilt = np.random.default_rng(17)
for i, text in enumerate(SENTENCES):
    slip = paper((300, 56), (240, 236, 222), 20 + i, 3)
    centred(slip, (4, 4, 296, 52), text, 24, (30, 28, 30), 'cour')
    s = ImageDraw.Draw(slip)
    s.line((14, 34 + int(tilt.integers(-5, 6)), 286, 26 + int(tilt.integers(-5, 6))), fill=(186, 36, 30), width=3)
    s.ellipse((145, 3, 155, 13), fill=(60, 70, 150))
    turned = slip.convert('RGBA').rotate(float(tilt.uniform(-4, 4)), expand=True, resample=Image.BICUBIC)
    refused.paste(turned, (14 + 312 * (i % 2), 60 + 77 * (i // 2)), turned)
PAPERS['refused'] = refused

same = paper((384, 64), (244, 240, 228), 30, 2)
centred(same, (4, 4, 380, 60), 'The light on the stairs is still on.', 24, (30, 28, 30), 'courbd')
PAPERS['same'] = same
fri = paper((128, 64), (236, 214, 120), 31, 3)
centred(fri, (0, 0, 128, 64), 'Fridays', 34, (34, 36, 96), 'segoepr')
PAPERS['fri'] = fri

for i, (who, where, note) in enumerate((('THE FOUR DRAGONS', 'Las Venturas', '10 gross'), ('PALOMINO CREEK', 'General Store', '2 gross'),
                                        ('ANGEL PINE', 'Cafeteria, Main Road', '1 gross'), ('Mrs. L. Fong', 'Bayside', 'Fri.  top left'))):
    one = paper((256, 160), (236, 232, 218), 40 + i, 3)
    s = ImageDraw.Draw(one)
    s.rectangle((3, 3, 252, 156), outline=(60, 50, 40), width=2)
    centred(one, (6, 8, 250, 52), 'KWAN BAKERY, SAN FIERRO', 18, (120, 30, 24), 'georgiab')
    centred(one, (6, 54, 250, 92), who, 28, (30, 28, 40), 'courbd')
    centred(one, (6, 90, 250, 124), where, 24, (30, 28, 40), 'cour')
    centred(one, (6, 122, 250, 154), note, 24, (30, 40, 120), 'segoepr')
    if i == 3:
        s.ellipse((14, 122, 40, 148), fill=(190, 36, 28))
    PAPERS['addr%d' % i] = one

for name, text in (('flour', 'FLOUR  50 LB'), ('sugar', 'SUGAR  50 LB')):
    one = paper((256, 96), (226, 214, 180), 50, 6)
    s = ImageDraw.Draw(one)
    s.rectangle((4, 4, 251, 91), outline=(150, 46, 34) if name == 'flour' else (40, 60, 130), width=6)
    centred(one, (8, 8, 248, 88), text, 40, (150, 46, 34) if name == 'flour' else (40, 60, 130), 'georgiab')
    PAPERS[name] = one
for i, years in enumerate(('1951 - 1963', '1964 - 1974', '1975 - 1983', '1984 - now')):
    one = paper((192, 64), (232, 226, 206), 60 + i, 3)
    centred(one, (0, 0, 192, 64), years, 32, (34, 36, 96), 'segoepr')
    PAPERS['years%d' % i] = one
dollar = paper((192, 128), (242, 226, 132), 66, 4)
for i, line in enumerate(('Hot plates.', 'Do not touch.')):
    centred(dollar, (0, 14 + 52 * i, 192, 66 + 52 * i), line, 30, (32, 40, 96), 'segoepr')
PAPERS['hot'] = dollar
one = paper((96, 64), (244, 240, 230), 67, 3)
centred(one, (0, 0, 96, 64), '$1', 54, (170, 40, 30), 'georgiab')
PAPERS['dollar'] = one

clock = Image.new('RGB', (160, 160), (214, 208, 190))
d = ImageDraw.Draw(clock)
d.ellipse((6, 6, 153, 153), fill=(240, 236, 222), outline=(60, 60, 66), width=7)
for hour in range(1, 13):
    a = np.radians(hour * 30)
    x, y = 80 + 56 * np.sin(a), 80 - 56 * np.cos(a)
    centred(clock, (x - 12, y - 12, x + 12, y + 12), str(hour), 18, (30, 24, 20))
d.line((80, 80, 110, 98), fill=(20, 16, 14), width=6)
d.line((80, 80, 80, 28), fill=(20, 16, 14), width=4)
PAPERS['clock'] = clock

for name, size in (('calendar', (200, 300)), ('refused', (560, 336)), ('addr0', (200, 125)), ('addr1', (200, 125)), ('addr2', (200, 125)),
                   ('addr3', (200, 125)), ('price', (208, 156)), ('clock', (128, 128)), ('luck', (160, 160)), ('flour', (192, 72)), ('sugar', (192, 72))):
    PAPERS[name] = PAPERS[name].resize(size, Image.LANCZOS)
atlas, BOXES = Image.new('RGB', (1024, 1024), (60, 40, 30)), {}
taken = np.zeros(1024, int)  # how far down each column of the texture is used
for name, picture in sorted(PAPERS.items(), key=lambda q: (-q[1].height, -q[1].width)):
    y, x = min((int(taken[x:x + picture.width].max()), x) for x in range(0, 1025 - picture.width, 4))
    assert y + picture.height <= 1024, 'the papers do not fit into their texture'
    atlas.paste(picture, (x, y))
    BOXES[name] = (x / 1024, y / 1024, (x + picture.width) / 1024, (y + picture.height) / 1024)
    taken[x:x + picture.width + 3] = y + picture.height + 3
p.texture('kb_papers', atlas)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(2.0, 1.5), (2.3, 3.6), (6.3, 1.9), (2.6, 5.7), (6.6, 5.6)]
LAMP_Z = 2.55
SURFACE = int(p.original.collision.mat[0]) if len(p.original.collision.mat) else 4


def lamp_light(points):
    """Pools of light under the lamps, on a darker ground."""
    d = np.stack([np.linalg.norm((points - (x, y, LAMP_Z)) * (1, 1, 0.55), axis=1) for x, y in LAMPS], 1)
    return np.clip(0.72 + 0.30 * np.exp(-(d / 1.7) ** 2).sum(1), 0.72, 1.12)


class Mesh:
    """Flat faces in F. We put the colours in the vertices, not in the materials, so that each texture needs only one draw call."""

    def __init__(self, name, outside=False):
        self.name, self.outside, self.faces, self.boxes, self.tris = name, outside, [], [], []

    def stop(self, low, high):
        self.boxes.append((np.array(low, float), np.array(high, float)))

    def stop_face(self, points):
        for tri in ((0, 1, 2), (0, 2, 3)):
            q = [np.array(points[i], float) for i in tri]
            self.tris += [q, q[::-1]]

    def quad(self, points, uv, texture, colour=(255, 255, 255), light=1.0, solid=False, glow=False):
        """Add a flat face. Give the points counter-clockwise as seen from the front."""
        points = np.array(points, float)
        light = np.broadcast_to(light, 4).astype(float)
        if not glow and not self.outside:
            light = light * lamp_light(points)
        self.faces.append((points, np.array(uv, float), texture, colour, light, glow))
        if solid:
            self.stop_face(points)

    def wall(self, corner, along, up, texture, uv=None, **kw):
        """A rectangle from `corner`, spanned by `along` and `up`. Its front is along x up. uv: (left, top, right, bottom)."""
        c, a, b = np.array(corner, float), np.array(along, float), np.array(up, float)
        if uv is None:
            uv = (0, 0, np.linalg.norm(a), np.linalg.norm(b))
        u0, v0, u1, v1 = uv
        self.quad([c, c + a, c + a + b, c + b], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], texture, **kw)

    def box(self, low, high, texture, scale=1.0, skip='', uv=None, solid=False, **kw):
        """A box from `low` to `high`. skip: faces to leave out, of 'xXyYzZ'."""
        low, high = np.array(low, float), np.array(high, float)
        centre, h = (low + high) / 2, (high - low) / 2
        if solid:
            self.stop(low, high)
        for axis in range(3):
            for sign in (1, -1):
                if 'xXyYzZ'[2 * axis + (sign > 0)] in skip:
                    continue
                n = np.zeros(3)
                n[axis] = sign
                up = np.array((0, 0, 1.0)) if axis < 2 else np.array((0, 1.0, 0))
                right = np.cross(up, n)
                w, t = abs(right) @ h, abs(up) @ h
                c = centre + n * h - right * w - up * t
                shade = kw.get('light', 1.0) * (1.0, 0.92, 0.86)[0 if axis == 2 else 1 if axis == 1 else 2]
                self.wall(c, 2 * w * right, 2 * t * up, texture, uv=uv or (0, 0, 2 * w * scale, 2 * t * scale), **dict(kw, light=shade))

    def round(self, x, y, z0, z1, r, texture='kb_white', sides=8, colour=(255, 255, 255), uv=None, r1=None, lid=None, top=0, glow=False,
              inside=False):
        """An upright round thing, r wide at z0 and r1 at z1. lid: the colour of its top, which rises by `top` in the middle."""
        r1 = r if r1 is None else r1
        ring = [np.array((np.cos(a), np.sin(a), 0)) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        c = np.array((x, y, 0.0))
        u0, v0, u1, v1 = uv or (0, 0, 1, 1)
        for i in range(sides):
            a, b = ring[i], ring[i + 1]
            points = [c + a * r + (0, 0, z0), c + b * r + (0, 0, z0), c + b * r1 + (0, 0, z1), c + a * r1 + (0, 0, z1)]
            s0, s1 = u0 + (u1 - u0) * i / sides, u0 + (u1 - u0) * (i + 1) / sides
            shade = 1.0 if glow else 0.8 + 0.28 * abs(np.cos(2 * np.pi * (i + 0.5) / sides + 0.6))
            coords = [(s0, v1), (s1, v1), (s1, v0), (s0, v0)]
            if inside:
                points, coords = points[::-1], coords[::-1]
            self.quad(points, coords, texture, colour=colour, light=shade, glow=glow)
            if lid is not None:
                middle = c + (0, 0, z1 + top)
                self.quad([middle, c + a * r1 + (0, 0, z1), c + b * r1 + (0, 0, z1), middle],
                          [(0.5, 0.5), (0.5 + a[0] / 2, 0.5 - a[1] / 2), (0.5 + b[0] / 2, 0.5 - b[1] / 2), (0.5, 0.5)], texture,
                          colour=lid, glow=glow)

    def rod(self, start, end, radius, texture='kb_white', sides=4, colour=(255, 255, 255), caps=False):
        start, end = np.array(start, float), np.array(end, float)
        axis = (end - start) / np.linalg.norm(end - start)
        x = np.cross(axis, (0, 0, 1.0) if abs(axis[2]) < 0.9 else (1.0, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * np.cos(a) + y * np.sin(a) for a in np.linspace(0, 2 * np.pi, sides + 1)]
        for i in range(sides):
            a, b = ring[i] * radius, ring[i + 1] * radius
            self.quad([start + a, start + b, end + b, end + a], [(0, 1), (1, 1), (1, 0), (0, 0)], texture, colour=colour)
        if caps:
            for k in range(1, sides - 1):       # a fan of triangles at each end
                for centre, turned in ((start, -1), (end, 1)):
                    corners = [centre + ring[i] * radius for i in (0, k, k + 1)][::turned]
                    self.quad([*corners, corners[0]], [(0, 0), (1, 0), (1, 1), (0, 0)], texture, colour=colour)

    def flat(self, x, y, z, wide, deep, name, angle=0.0, light=1.1):
        """A paper that lies flat. Its top is away from someone who looks to +y, turned by `angle` degrees."""
        a = np.radians(angle)
        r, u = np.array((np.cos(a), np.sin(a), 0)) * wide, np.array((-np.sin(a), np.cos(a), 0)) * deep
        self.wall(np.array((x, y, z)) - r / 2 - u / 2, r, u, 'kb_papers', uv=BOXES[name], light=light)

    def hang(self, x, y, z, facing, wide, high, name, light=1.1):
        """A paper on a wall. (x, y) is on the wall, z the middle. facing: 'x', '-x', 'y' or '-y'."""
        n = np.array({'x': (1, 0, 0), '-x': (-1, 0, 0), 'y': (0, 1, 0), '-y': (0, -1, 0)}[facing], float)
        right = np.cross((0, 0, 1.0), n)
        c = np.array((x, y, z), float) + n * 0.014
        self.wall(c - right * wide / 2 - (0, 0, high / 2), right * wide, (0, 0, high), 'kb_papers', uv=BOXES[name], light=light)

    def make(self, at=(0, 0, 0)):
        at = np.array(at, float)
        v, t, mat, uv, normal, day, night, materials, keys = [], [], [], [], [], [], [], [], {}
        warm = np.array((1.0, 0.91, 0.77))
        for points, q_uv, texture, colour, light, glow in self.faces:
            if texture not in keys:
                keys[texture] = len(materials)
                materials.append(dff.material(texture))
            base = len(v)
            v += list(points - at)
            uv += list(q_uv)
            n = np.cross(points[1] - points[0], points[2] - points[0]) + np.cross(points[2] - points[0], points[3] - points[0])
            normal += [n / (np.linalg.norm(n) + 1e-12)] * 4
            tint = np.array(colour, float) / 255
            for k in light:
                if self.outside:          # in daylight and at night like the walls of the alley
                    day.append([int(min(255, 140 * k * c)) for c in tint] + [255])
                    night.append([int(min(255, k * w * c)) for w, c in zip((56, 54, 62), tint)] + [255])
                else:
                    day.append([int(min(255, 168 * k * w * c * (1.5 if glow else 1))) for w, c in zip(warm, tint)] + [255])
                    night.append([int(min(255, 140 * k * w * c * (1.6 if glow else 1))) for w, c in zip(warm, tint)] + [255])
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = points[list(tri)]
                if np.linalg.norm(np.cross(b - a, c - a)) < 1e-6:
                    continue
                t.append([base + i for i in tri])
                mat.append(keys[texture])
        part = dff.Part(np.array(v), t, mat, materials, uv, np.array(normal), np.array(day, np.uint8), np.array(night, np.uint8), self.name)
        collision = None
        if self.tris or self.boxes:
            collision = col.Collision('new', 0)
            collision.boxes = [(*(low - at), *(high - at), SURFACE, 0, 0, 0) for low, high in self.boxes]
            if self.tris:
                tri = np.array(self.tris, float).reshape(-1, 3) - at
                collision.add_faces(tri, np.arange(len(tri)).reshape(-1, 3), SURFACE)
        return p.make([part], local(at), collision, rows=F_ROWS)


def pieces(a, b, step=1.3):
    n = max(1, int(np.ceil((b - a) / step - 1e-6)))
    return list(np.linspace(a, b, n + 1))


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh('shell')
DADO = 1.3


def panel(axis, at, facing, a, b, z0, z1, holes=(), mesh=shell):
    """A wall at `at` of axis 0 (x) or 1 (y), from a to b along the other one, seen from `facing`. Tiles below, paint above.
    holes: (from, to, z from, z to)."""
    along = sorted({*pieces(a, b), *(q for h in holes for q in h[:2] if a < q < b)})
    up = sorted({z0, z1, *((DADO,) if z0 < DADO < z1 else ()), *(q for h in holes for q in h[2:] if z0 < q < z1)})
    for s0, s1 in zip(along, along[1:]):
        for h0, h1 in zip(up, up[1:]):
            if any(h[0] < (s0 + s1) / 2 < h[1] and h[2] < (h0 + h1) / 2 < h[3] for h in holes):
                continue
            # along x up must point to `facing`
            start, end = (s0, s1) if (facing < 0) == (axis == 1) else (s1, s0)
            corner, step = np.zeros(3), np.zeros(3)
            corner[axis], corner[1 - axis], corner[2] = at, start, h0
            step[1 - axis] = end - start
            low = h1 <= DADO + 1e-6
            k = 3.3 if low else 0.8
            mesh.wall(corner, step, (0, 0, h1 - h0), 'kb_tiles' if low else 'kb_plaster', uv=(start * k, -h1 * k, end * k, -h0 * k),
                      light=(0.9, 0.9, 1.0, 1.0) if h0 == 0 else (1.0, 1.0, 0.9, 0.9) if h1 == H else 1.0, solid=True)


for y0, y1 in zip(pieces(Y0, Y1, 1.15), pieces(Y0, Y1, 1.15)[1:]):
    for x0, x1 in zip(pieces(X0, X1, 1.15), pieces(X0, X1, 1.15)[1:]):
        near = lambda x, y: 0.84 if x in (X0, X1) or y in (Y0, Y1) else 1.0
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        shell.quad([(x, y, 0) for x, y in corners], [(x / 0.6, y / 0.6) for x, y in corners], 'kb_floor',
                   light=[near(x, y) for x, y in corners], solid=True)
        shell.quad([(x, y, H) for x, y in corners[::-1]], [(x, y) for x, y in corners[::-1]], 'kb_plaster', colour=(246, 240, 226),
                   solid=True)
panel(1, Y0, 1, X0, X1, 0, H, holes=HOLES)
panel(1, Y1, -1, X0, X1, 0, H)
panel(0, X0, 1, Y0, PART, 0, H)
panel(0, X0, 1, PART + THICK, Y1, 0, H)
panel(0, X1, -1, Y0, PART, 0, H)
panel(0, X1, -1, PART + THICK, Y1, 0, H)
panel(1, PART, -1, X0, X1, 0, H, holes=[(GAP[0], GAP[1], 0, 2.2)])
panel(1, PART + THICK, 1, X0, X1, 0, H, holes=[(GAP[0], GAP[1], 0, 2.2)])
WOOD = (150, 104, 74)
for x, f in ((GAP[0], 1), (GAP[1], -1)):
    shell.wall((x, PART if f > 0 else PART + THICK, 0), (0, THICK * f, 0), (0, 0, 2.2), 'kb_wood', colour=WOOD, solid=True)
    for y0, y1 in ((PART - 0.015, PART), (PART + THICK, PART + THICK + 0.015)):
        shell.box((x - 0.04, y0, 0), (x + 0.04, y1, 2.24), 'kb_wood', colour=WOOD, skip='z')
shell.wall((GAP[0], PART + THICK, 2.2), (GAP[1] - GAP[0], 0, 0), (0, -THICK, 0), 'kb_wood', colour=WOOD)
for y0, y1 in ((PART - 0.015, PART), (PART + THICK, PART + THICK + 0.015)):
    shell.box((GAP[0] - 0.04, y0, 2.2), (GAP[1] + 0.04, y1, 2.28), 'kb_wood', colour=WOOD)
# The reveals of the door and the windows, from the face of the building to our wall.
for x0, x1, z0, z1 in HOLES:
    wood = dict(texture='kb_wood', colour=(132, 92, 66), solid=True)
    shell.wall((x0, 0.0, z0), (0, Y0, 0), (0, 0, z1 - z0), uv=(0, 0, 0.3, z1 - z0), **wood)
    shell.wall((x1, Y0, z0), (0, -Y0, 0), (0, 0, z1 - z0), uv=(0, 0, 0.3, z1 - z0), **wood)
    shell.wall((x0, Y0, z1), (x1 - x0, 0, 0), (0, -Y0, 0), uv=(0, 0, x1 - x0, 0.3), **wood)
    shell.wall((x0, 0.0, z0 if z0 else 0.004), (x1 - x0, 0, 0), (0, Y0, 0), uv=(0, 0, x1 - x0, 0.3), **wood)
# The wall from the alley: the faces of the building have no collision of their own after the cut.
for x0, x1, z0, z1 in ((-0.15, DOOR[0], 0, H + 0.1), (DOOR[1], 8.15, 0, H + 0.1), (DOOR[0], DOOR[1], DOOR_HIGH, H + 0.1)):
    shell.stop_face([(x0, 0.005, z0), (x1, 0.005, z0), (x1, 0.005, z1), (x0, 0.005, z1)])
shell.make()

# ---------------------------------------------------------------------------------------------------------------- windows and the front
front, glass = Mesh('front', outside=True), Mesh('glass')
RED = (170, 60, 48)
for x0, x1, z0, z1 in (BIG, SMALL):
    glass.quad([(x1, 0.08, z0), (x0, 0.08, z0), (x0, 0.08, z1), (x1, 0.08, z1)], [(0.02, 0.14), (0.14, 0.14), (0.14, 0.02), (0.02, 0.02)],
               'a51_glass', colour=(200, 210, 210), solid=True)
    n = 3 if x1 - x0 > 2 else 1
    for a, b in ((x0 - 0.07, x0 + 0.02), (x1 - 0.02, x1 + 0.07)):
        front.box((a, -0.035, z0 - 0.02), (b, 0.0, z1 + 0.02), 'kb_white', colour=RED)
    front.box((x0 - 0.07, -0.035, z1), (x1 + 0.07, 0.0, z1 + 0.09), 'kb_white', colour=RED)
    front.box((x0 - 0.1, -0.09, z0 - 0.07), (x1 + 0.1, 0.0, z0 + 0.01), 'kb_wood', colour=(190, 140, 100))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        front.box((x - 0.022, 0.05, z0), (x + 0.022, 0.11, z1), 'kb_white', colour=RED, skip='zZ')
# The threshold closes the slot between the door and the alley.
front.box((DOOR[0] - 0.05, -0.02, -0.05), (DOOR[1] + 0.05, 0.16, 0.006), 'kb_metal', colour=(130, 124, 116), skip='z')
# The frame of the door.
for a, b in ((DOOR[0] - 0.08, DOOR[0]), (DOOR[1], DOOR[1] + 0.08)):
    front.box((a, -0.035, 0.0), (b, 0.0, DOOR_HIGH), 'kb_white', colour=RED, skip='Yz')
front.box((DOOR[0] - 0.08, -0.035, DOOR_HIGH), (DOOR[1] + 0.08, 0.0, DOOR_HIGH + 0.1), 'kb_white', colour=RED)
# The name over the windows, and a sign that sticks out into the alley, for people who look in from the street.
front.box((0.85, -0.05, 2.5), (7.25, 0.0, 3.3), 'kb_white', colour=(110, 40, 30), skip='Y')
front.wall((0.89, -0.056, 2.52), (6.32, 0, 0), (0, 0, 0.79), 'kb_papers', uv=BOXES['sign'], light=1.2)
front.rod((7.72, 0.0, 3.14), (7.72, -0.66, 3.14), 0.016, 'kb_metal', 5, colour=(90, 90, 96))
front.box((7.7, -0.62, 2.45), (7.74, -0.14, 3.09), 'kb_white', colour=(150, 40, 30), skip='xX')
for x, way in ((7.7, -1), (7.74, 1)):
    front.wall((x, -0.14 if way < 0 else -0.62, 2.45), (0, 0.48 * way, 0), (0, 0, 0.64), 'kb_papers', uv=BOXES['blade'], light=1.25)
# The pipe of the hood comes out of the wall high up.
front.rod((0.45, 0.0, 2.9), (0.45, -0.16, 2.9), 0.09, 'kb_metal', 8, colour=(130, 130, 134), caps=True)
front.rod((0.45, -0.16, 2.86), (0.45, -0.16, 3.6), 0.09, 'kb_metal', 8, colour=(130, 130, 134), caps=True)
front.round(0.45, -0.16, 3.6, 3.7, 0.15, 'kb_metal', 8, r1=0.02, colour=(100, 100, 104))
front.make().outside = True

# ---------------------------------------------------------------------------------------------------------------- the machine
IRON, BRIGHT, DOUGH, BAKED = (62, 60, 64), (172, 172, 178), (244, 222, 160), (208, 146, 66)
AXIS = (1.95, 3.3)
wheel = Mesh('wheel')
wheel.round(*AXIS, 0.86, 0.92, 0.68, 'kb_metal', 24, colour=(150, 144, 140), lid=(128, 122, 120))
for i in range(12):
    a = i * np.pi / 6
    cx, cy = AXIS[0] + 0.51 * np.cos(a), AXIS[1] + 0.51 * np.sin(a)
    wheel.round(cx, cy, 0.92, 0.955, 0.12, 'kb_white', 10, colour=IRON, lid=(80, 76, 78))
    if i not in (0, 1):     # two plates are empty, just emptied by the women
        tone = tuple(int(DOUGH[k] + (BAKED[k] - DOUGH[k]) * (i - 2) / 9) for k in range(3))
        wheel.round(cx, cy, 0.956, 0.962, 0.088, 'kb_white', 10, colour=tone, lid=tone)
    wheel.rod((cx - 0.1 * np.sin(a), cy + 0.1 * np.cos(a), 0.95), (cx - 0.2 * np.sin(a), cy + 0.2 * np.cos(a), 0.985), 0.01,
              'kb_white', 4, colour=(120, 40, 30))
    wheel.rod((*AXIS, 0.93), (cx, cy, 0.93), 0.012, 'kb_metal', 4, colour=(100, 96, 96))
wheel.round(*AXIS, 0.92, 1.02, 0.17, 'kb_metal', 10, colour=BRIGHT, lid=BRIGHT)
wheel = wheel.make(at=(*AXIS, 0.92))
moving.turn(p, wheel, 'z', 16, hours=(5, 19))

base = Mesh('base')
base.round(*AXIS, 0.0, 0.08, 0.5, 'kb_white', 12, colour=(44, 42, 44), lid=(44, 42, 44))
base.round(*AXIS, 0.08, 0.72, 0.4, 'kb_white', 12, colour=(84, 112, 96))
base.round(*AXIS, 0.72, 0.845, 0.62, 'kb_metal', 24, colour=(116, 112, 112), lid=(70, 66, 68))
for i in range(10):     # the blue flames of the gas under the plates
    a = i * np.pi / 5 + 0.3
    base.round(AXIS[0] + 0.56 * np.cos(a), AXIS[1] + 0.56 * np.sin(a), 0.845, 0.858, 0.035, 'kb_white', 4, r1=0.01, colour=(90, 140, 250),
               glow=True)
base.stop((AXIS[0] - 0.72, AXIS[1] - 0.72, 0), (AXIS[0] + 0.72, AXIS[1] + 0.72, 1.0))
# The batter tank on its arm, with the spout over one plate, and the hood with its pipe.
base.rod((0.95, 3.55, 0.0), (0.95, 3.55, 1.55), 0.03, 'kb_metal', 6, colour=BRIGHT)
base.round(0.95, 3.55, 1.25, 1.55, 0.14, 'kb_metal', 10, r1=0.2, colour=BRIGHT, lid=DOUGH)
base.rod((1.0, 3.52, 1.27), (1.48, 3.36, 1.12), 0.022, 'kb_metal', 6, colour=BRIGHT)
base.rod((1.48, 3.36, 1.12), (1.48, 3.36, 1.03), 0.016, 'kb_metal', 6, colour=BRIGHT)
HOOD = (*AXIS, 2.1, 2.5, 0.72, 'kb_metal', 16)
base.round(*HOOD, r1=0.18, colour=(140, 136, 130), lid=(110, 106, 102))
base.round(*HOOD, r1=0.001, colour=(70, 66, 64), inside=True)
base.round(*AXIS, 2.5, H, 0.11, 'kb_metal', 8, colour=(130, 130, 134))
base.hang(X0, 2.2, 1.7, 'x', 0.34, 0.23, 'hot')
base.make()

# ---------------------------------------------------------------------------------------------------------------- the folding table
wood_m, small = Mesh('wood'), Mesh('small')
solid_boxes = []


def solid_thing(what, low, high):
    wood_m.stop(low, high)
    solid_boxes.append((what, np.array(low, float), np.array(high, float)))


DARK, MID, LIGHTWOOD = (132, 88, 62), (176, 128, 92), (232, 196, 150)
TOP = 0.76
TX0, TX1, TY0, TY1 = 1.42, 2.62, 1.3, 1.9
solid_thing('folding table', (TX0, TY0, 0), (TX1, TY1, TOP))
wood_m.box((TX0, TY0, TOP - 0.05), (TX1, TY1, TOP), 'kb_wood', colour=LIGHTWOOD)
for x in (TX0 + 0.04, TX1 - 0.09):
    for y in (TY0 + 0.04, TY1 - 0.09):
        wood_m.box((x, y, 0), (x + 0.05, y + 0.05, TOP - 0.05), 'kb_wood', colour=DARK, skip='zZ')
# The steel rod over which the hot cookies are folded: one at each end, before the two women.
for x in (TX0 + 0.09, TX1 - 0.09):
    for y in (1.46, 1.74):
        small.box((x - 0.012, y - 0.012, TOP), (x + 0.012, y + 0.012, TOP + 0.09), 'kb_metal', colour=BRIGHT, skip='z')
    small.rod((x, 1.44, TOP + 0.092), (x, 1.76, TOP + 0.092), 0.009, 'kb_metal', 6, colour=(235, 235, 240))


def cookie(x, y, z, turn, mesh=small):
    """A folded fortune cookie: two plump horns that meet at a bend."""
    a = np.radians(turn)
    u, v = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0))
    bend = np.array((x, y, z + 0.042))
    for side, tone in ((1, (226, 168, 84)), (-1, (212, 150, 72))):
        tip = np.array((x, y, z + 0.011)) + u * 0.046 * side + v * 0.035
        axis = (tip - bend) / np.linalg.norm(tip - bend)
        p1 = np.cross(axis, (0, 0, 1.0))
        p1 /= np.linalg.norm(p1)
        p2 = np.cross(p1, axis)
        middle = (bend + tip) / 2
        ring = [middle + p1 * 0.023, middle + p2 * 0.019, middle - p1 * 0.023, middle - p2 * 0.014]
        for q0, q1 in zip(ring, ring[1:] + ring[:1]):
            for end, shade in ((bend, 1.08), (tip, 0.96)):
                tri = (end, q0, q1) if np.dot(np.cross(q0 - end, q1 - end), (q0 + q1) / 2 - middle) > 0 else (end, q1, q0)
                mesh.quad([*tri, tri[0]], [(0, 0), (1, 0), (1, 1), (0, 0)], 'kb_white', colour=tone, light=shade)


rng = np.random.default_rng(5)


def heap(x, y, z, wide, deep, count, mesh=small):
    for k in range(count):
        cookie(x + rng.uniform(-wide, wide) / 2, y + rng.uniform(-deep, deep) / 2, z + 0.012 * (k * 3 // max(count, 1)),
               rng.uniform(0, 180), mesh)


def tray(x0, y0, x1, y1, z, mesh=small, count=0, colour=BRIGHT):
    mesh.box((x0, y0, z), (x1, y1, z + 0.012), 'kb_metal', colour=colour)
    for low, high in (((x0, y0), (x1, y0 + 0.012)), ((x0, y1 - 0.012), (x1, y1)), ((x0, y0), (x0 + 0.012, y1)), ((x1 - 0.012, y0), (x1, y1))):
        mesh.box((*low, z + 0.012), (*high, z + 0.035), 'kb_metal', colour=colour, skip='z')
    if count:
        heap((x0 + x1) / 2, (y0 + y1) / 2, z + 0.012, x1 - x0 - 0.09, y1 - y0 - 0.09, count, mesh)


tray(1.8, 1.34, 2.24, 1.62, TOP, count=26)
tray(1.84, 1.65, 2.2, 1.87, TOP)
for i, (x, y) in enumerate(((1.9, 1.72), (2.04, 1.79), (2.13, 1.71))):     # flat rounds, waiting
    small.round(x, y, TOP + 0.014 + 0.003 * i, TOP + 0.018 + 0.003 * i, 0.055, 'kb_white', 8, colour=(232, 190, 104), lid=(232, 190, 104))
# The slips in two little boxes between them.
for x in (1.72, 2.33):
    small.box((x - 0.06, 1.74, TOP), (x + 0.06, 1.85, TOP + 0.04), 'kb_card', skip='z')
    small.box((x - 0.045, 1.755, TOP + 0.04), (x + 0.045, 1.835, TOP + 0.052), 'kb_white', colour=(250, 246, 230), skip='z')


def chair(x, y, look, mesh=wood_m):
    """A plain kitchen chair. look: the direction of the person on it, (1, 0), (-1, 0), (0, 1) or (0, -1)."""
    look = np.array((*look, 0.0))
    side = np.cross((0, 0, 1.0), look)
    c = np.array((x, y, 0.0))

    def box(u0, u1, w0, w1, z0, z1, colour=MID, skip=''):
        a, b = c + look * u0 + side * w0, c + look * u1 + side * w1
        mesh.box((*np.minimum(a[:2], b[:2]), z0), (*np.maximum(a[:2], b[:2]), z1), 'kb_wood', colour=colour, skip=skip)
    box(-0.21, 0.21, -0.21, 0.21, 0.41, 0.46)
    for u in (-0.2, 0.16):
        for w in (-0.2, 0.16):
            box(u, u + 0.04, w, w + 0.04, 0.0, 0.41, DARK, 'zZ')
    for w in (-0.2, 0.16):
        box(-0.21, -0.17, w, w + 0.04, 0.46, 0.94, DARK, 'z')
    box(-0.21, -0.175, -0.16, 0.16, 0.72, 0.9)
    mesh.stop((x - 0.21, y - 0.21, 0), (x + 0.21, y + 0.21, 0.94))


SEAT1, SEAT2 = (1.05, 1.6), (2.99, 1.6)
chair(*SEAT1, (1, 0))
chair(*SEAT2, (-1, 0))

# ---- a tall rack of trays where the folded cookies cool, against the partition.
RX0, RX1 = 3.2, 4.45
solid_thing('rack', (RX0, PART - 0.5, 0), (RX1, PART, 1.75))
for x in (RX0, RX1 - 0.035):
    for y in (PART - 0.5, PART - 0.05):
        small.box((x, y, 0), (x + 0.035, y + 0.035, 1.75), 'kb_metal', colour=BRIGHT, skip='z')
for k, z in enumerate((0.25, 0.65, 1.05, 1.45)):
    tray(RX0 + 0.04, PART - 0.48, RX1 - 0.04, PART - 0.03, z, count=(14, 22, 34, 30)[k])
# ---- the left wall: a shelf with eggs and bottles, a work table with mixing bowls, a clock over it.
solid_thing('mixing table', (X0, 0.35, 0), (0.55, 1.75, 0.9))
wood_m.box((X0, 0.35, 0.84), (0.55, 1.75, 0.9), 'kb_wood', colour=LIGHTWOOD, skip='x')
for y in (0.38, 1.66):
    wood_m.box((0.02, y, 0), (0.5, y + 0.06, 0.84), 'kb_wood', colour=DARK, skip='xzZ')
wood_m.box((0.02, 0.44, 0.22), (0.5, 1.66, 0.26), 'kb_wood', colour=MID, skip='x')
for y, r in ((0.66, 0.17), (1.12, 0.14)):
    small.round(0.28, y, 0.9, 1.05, r * 0.6, 'kb_metal', 12, r1=r, colour=BRIGHT)
    small.round(0.28, y, 0.9, 1.05, r * 0.6, 'kb_metal', 12, r1=r, colour=(132, 132, 138), inside=True)
    small.round(0.28, y, 1.0, 1.02, r * 0.84, 'kb_white', 12, colour=DOUGH, lid=DOUGH)
small.rod((0.28, 0.66, 1.0), (0.45, 0.78, 1.24), 0.012, 'kb_wood', 5, colour=MID)
for i in range(3):
    for j in range(4):
        x, y = 0.14 + 0.09 * i, 1.38 + 0.08 * j
        small.round(x, y, 0.9, 0.955, 0.032, 'kb_white', 6, r1=0.012, colour=(244, 226, 200))
small.box((0.08, 1.33, 0.9), (0.38, 1.67, 0.915), 'kb_card', skip='z')
wood_m.box((X0, 0.45, 1.56), (0.24, 1.75, 1.59), 'kb_wood', colour=DARK, skip='x')
for k, y in enumerate((0.58, 0.76, 0.94, 1.14, 1.34, 1.56)):
    if k < 3:
        small.round(0.12, y, 1.59, 1.8, 0.05, 'kb_white', 8, colour=(92, 56, 30))
        small.round(0.12, y, 1.8, 1.87, 0.018, 'kb_white', 6, colour=(200, 170, 80), lid=(200, 170, 80))
    else:
        small.round(0.12, y, 1.59, 1.82, 0.085, 'kb_metal', 10, colour=(200, 196, 190), lid=(150, 40, 30))
u0, v0, u1, v1 = BOXES['clock']
for k in range(16):     # the round clock
    a, b = (np.array((np.cos(t), np.sin(t))) for t in (k * np.pi / 8, (k + 1) * np.pi / 8))
    at = lambda q: (0.03, 1.1 + 0.17 * q[0], 2.3 + 0.17 * q[1])
    uv = lambda q: ((u0 + u1) / 2 + q[0] * (u1 - u0) * 0.47, (v0 + v1) / 2 - q[1] * (v1 - v0) * 0.47)
    small.quad([(0.03, 1.1, 2.3), at(a), at(b), (0.03, 1.1, 2.3)], [uv((0, 0)), uv(a), uv(b), uv((0, 0))], 'kb_papers', light=1.2)
    small.quad([at(a), (0.0, 1.1 + 0.18 * a[0], 2.3 + 0.18 * a[1]), (0.0, 1.1 + 0.18 * b[0], 2.3 + 0.18 * b[1]), at(b)],
               [(0, 0), (1, 0), (1, 1), (0, 1)], 'kb_white', colour=(70, 70, 76))
# Tubs under the hood pipe in the far corner, and aprons on their hooks.
for y in (3.95, 4.2):
    small.round(0.28 if y > 4 else 0.7, 4.15, 0, 0.55, 0.2, 'kb_white', 10, r1=0.23, colour=(186, 196, 204), lid=(240, 236, 220))
wood_m.stop((0.06, 3.9, 0), (0.94, 4.4, 0.55))
solid_boxes.append(('tubs', np.array((0.06, 3.9, 0.0)), np.array((0.94, 4.4, 0.55))))
for y, tone in ((2.85, (232, 232, 226)), (3.25, (120, 150, 190))):
    small.rod((0.0, y, 1.72), (0.07, y, 1.72), 0.012, 'kb_metal', 5)
    for z0, z1, w0, w1 in ((0.85, 1.12, 0.17, 0.16), (1.12, 1.3, 0.16, 0.085), (1.3, 1.52, 0.085, 0.07)):
        small.quad([(0.03, y - w0, z0), (0.03, y + w0, z0), (0.03, y + w1, z1), (0.03, y - w1, z1)], [(0, 1), (1, 1), (1, 0), (0, 0)],
                   'kb_white', colour=tone)
    small.wall((0.034, y - 0.09, 0.98), (0, 0.18, 0), (0, 0, 0.012), 'kb_white', colour=(110, 110, 110))
    for d in (-0.06, 0.06):
        small.rod((0.035, y + d, 1.51), (0.055, y, 1.72), 0.007, 'kb_white', 3, colour=tone)

# ---------------------------------------------------------------------------------------------------------------- the shop
CX0, CX1, CY0, CY1, CTOP = 5.12, 5.62, 0.95, 2.95, 0.98
solid_thing('counter', (CX0, CY0, 0), (CX1, CY1, CTOP))
wood_m.box((CX0 - 0.03, CY0 - 0.04, CTOP - 0.05), (CX1 + 0.05, CY1 + 0.04, CTOP), 'kb_wood', colour=(214, 160, 112))
wood_m.box((CX0, CY0, 0), (CX1, CY1, CTOP - 0.05), 'kb_wood', colour=DARK, skip='zZ')
for i in range(3):
    y = CY0 + 0.09 + i * (CY1 - CY0 - 0.09) / 3
    wood_m.wall((CX1 + 0.006, y, 0.14), (0, (CY1 - CY0) / 3 - 0.12, 0), (0, 0, 0.7), 'kb_wood', colour=(196, 146, 108))


def bag(x, y, z, mesh=small):
    """An open paper bag of broken cookies."""
    low, high, tall = 0.04, 0.062, 0.14
    corner = lambda d, w, h: [(x - d, y - w, z + h), (x + d, y - w, z + h), (x + d, y + w, z + h), (x - d, y + w, z + h)]
    bottom, top = corner(low, high, 0), corner(low * 1.25, high * 1.05, tall)
    for i in range(4):
        j = (i + 1) % 4
        mesh.quad([bottom[i], bottom[j], top[j], top[i]], [(0, 1), (0.5, 1), (0.5, 0.5), (0, 0.5)], 'kb_card',
                  colour=(250, 232, 210), light=(1.0, 0.85, 0.9, 0.8)[i])
        mesh.quad([bottom[j], bottom[i], top[i], top[j]], [(0, 1), (0.5, 1), (0.5, 0.5), (0, 0.5)], 'kb_card', colour=(180, 150, 120))  # inside
    mesh.quad([(a, b, c - 0.015) for a, b, c in top], [(0, 0), (0.2, 0), (0.2, 0.2), (0, 0.2)], 'kb_card', colour=(120, 90, 60))
    for k in range(3):
        cookie(x + rng.uniform(-0.015, 0.015), y - 0.035 + 0.035 * k, z + tall - 0.022, rng.uniform(0, 180), mesh)
    mesh.wall((x + low * 1.14, y - 0.035, z + 0.04), (0.008, 0.07, 0), (0, 0, 0.06), 'kb_papers', uv=BOXES['dollar'], light=1.2)


for i in range(4):
    for j in range(2):
        bag(5.26 + 0.14 * j, 1.1 + 0.19 * i, CTOP)
# A cash tin, a scale and a bowl of samples.
small.box((5.24, 2.1, CTOP), (5.46, 2.4, CTOP + 0.11), 'kb_white', colour=(60, 96, 84), skip='z')
small.box((5.33, 2.2, CTOP + 0.11), (5.37, 2.3, CTOP + 0.125), 'kb_metal', colour=BRIGHT, skip='z')
small.round(5.38, 2.68, CTOP, CTOP + 0.06, 0.07, 'kb_white', 10, r1=0.14, colour=(80, 110, 160))
small.round(5.38, 2.68, CTOP, CTOP + 0.06, 0.07, 'kb_white', 10, r1=0.14, colour=(62, 84, 122), inside=True)
small.round(5.38, 2.68, CTOP, CTOP + 0.004, 0.07, 'kb_white', 10, colour=(62, 84, 122), lid=(62, 84, 122))
heap(5.38, 2.68, CTOP + 0.035, 0.14, 0.14, 12)
# The bags also stand on the sill of the small window, with the price for the alley.
for x in (5.14, 5.34):
    bag(x, 0.19, SMALL[2])
small.wall((5.46, 0.1, SMALL[2] + 0.02), (0.44, 0, 0), (0, 0, 0.33), 'kb_papers', uv=BOXES['price'], light=1.25)
small.wall((5.9, 0.104, SMALL[2] + 0.02), (-0.44, 0, 0), (0, 0, 0.33), 'kb_card', colour=(200, 190, 160))

# ---- the right wall: shelves with the white boxes of the bakery, and a bench for the one who waits.
solid_thing('box shelves', (X1 - 0.34, 2.45, 0), (X1, 4.2, 1.9))
for z in (0.1, 0.55, 1.0, 1.45, 1.9):
    wood_m.box((X1 - 0.32, 2.45, z - 0.03), (X1, 4.2, z), 'kb_wood', colour=MID, skip='X')
for y in (2.45, 3.3, 4.17):
    wood_m.box((X1 - 0.32, y, 0), (X1, y + 0.03, 1.9), 'kb_wood', colour=DARK, skip='Xz')
for level, z in enumerate((0.1, 0.55, 1.0, 1.45)):
    for i, y in enumerate((2.66, 2.94, 3.14, 3.52, 3.8, 4.02)):
        if (level + i) % 5 == 0:
            continue
        tall = (0.2, 0.28, 0.16)[(level + i) % 3]
        small.box((X1 - 0.28, y - 0.11, z), (X1 - 0.05, y + 0.09, z + tall), 'kb_white', colour=(236, 232, 222), skip='Xz')
        small.box((X1 - 0.284, y - 0.11, z + tall * 0.35), (X1 - 0.28, y + 0.09, z + tall * 0.6), 'kb_white', colour=(170, 46, 34), skip='X')
solid_thing('bench', (X1 - 0.38, 0.85, 0), (X1, 1.95, 0.45))
wood_m.box((X1 - 0.38, 0.85, 0.4), (X1 - 0.02, 1.95, 0.45), 'kb_wood', colour=MID)
for y in (0.9, 1.84):
    wood_m.box((X1 - 0.34, y, 0), (X1 - 0.06, y + 0.06, 0.4), 'kb_wood', colour=DARK, skip='zZ')
small.hang(X1, 1.4, 1.75, '-x', 0.5, 0.5, 'luck')

# ---- the little altar of the kitchen god, on the partition, seen from the door.
AX = 6.85
wood_m.box((AX - 0.42, PART - 0.3, 1.08), (AX + 0.42, PART, 1.13), 'kb_white', colour=(150, 36, 28), skip='Y')
for x in (AX - 0.34, AX + 0.3):
    wood_m.box((x, PART - 0.2, 0.86), (x + 0.04, PART, 1.08), 'kb_white', colour=(110, 28, 22), skip='Y')
small.hang(AX, PART, 1.68, '-y', 0.28, 0.7, 'stove', light=1.25)
for x in (AX - 0.18, AX + 0.155):
    small.box((x, PART - 0.02, 1.3), (x + 0.025, PART, 2.03), 'kb_white', colour=(200, 160, 70), skip='Y')
small.box((AX - 0.2, PART - 0.03, 2.02), (AX + 0.2, PART, 2.06), 'kb_white', colour=(200, 160, 70), skip='Y')
# Incense in a bronze pot, three oranges on a plate and three small cups.
small.round(AX, PART - 0.13, 1.13, 1.21, 0.05, 'kb_white', 10, r1=0.07, colour=(150, 112, 52), lid=(150, 140, 128))
for i, dx in enumerate((-0.025, 0.0, 0.028)):
    small.rod((AX + dx * 0.5, PART - 0.13, 1.2), (AX + dx, PART - 0.13, 1.36 - i * 0.012), 0.0035, 'kb_white', 3, colour=(150, 70, 46))
small.round(AX - 0.26, PART - 0.15, 1.13, 1.145, 0.09, 'kb_white', 10, r1=0.12, colour=(230, 232, 236), lid=(230, 232, 236))
for dx, dy, dz in ((-0.305, -0.17, 0.0), (-0.215, -0.17, 0.0), (-0.26, -0.13, 0.062)):
    for z0, z1, a, b in ((0, 0.02, 0.025, 0.045), (0.02, 0.055, 0.045, 0.045), (0.055, 0.075, 0.045, 0.018)):
        small.round(AX + dx, PART + dy, 1.145 + dz + z0, 1.145 + dz + z1, a, 'kb_white', 8, r1=b, colour=(244, 140, 28),
                    lid=(244, 140, 28) if z0 > 0.05 else None)
for i in range(3):
    small.round(AX + 0.18 + 0.08 * i, PART - 0.18, 1.13, 1.18, 0.02, 'kb_white', 8, r1=0.03, colour=(236, 238, 232), lid=(150, 110, 50))
# The calendar, with its Fridays circled.
small.hang(6.12, PART, 1.6, '-y', 0.4, 0.6, 'calendar')

# ---------------------------------------------------------------------------------------------------------------- the back room
B0 = PART + THICK
# ---- sacks of flour and sugar.


def big_sack(x, y, z, turn_x, name=None, mesh=small):
    """A full sack that lies on its side: the sides bulge and the top sags in."""
    w, d = (0.28, 0.2) if turn_x else (0.2, 0.28)

    def ring(part, h):
        corners = ((1, 0.6), (0.75, 1), (-0.75, 1), (-1, 0.6), (-1, -0.6), (-0.75, -1), (0.75, -1), (1, -0.6))
        return [np.array((x + a * w * part, y + b * d * part, z + h)) for a, b in corners]
    rings = [ring(0.86, 0.0), ring(1.0, 0.08), ring(0.96, 0.2), ring(0.74, 0.27)]
    for low, high, shade in zip(rings, rings[1:], (0.82, 0.96, 1.08)):
        for i in range(8):
            j = (i + 1) % 8
            mesh.quad([low[i], low[j], high[j], high[i]], [(i * 0.25, 1), (i * 0.25 + 0.25, 1), (i * 0.25 + 0.25, 0.5), (i * 0.25, 0.5)],
                      'kb_sack', light=shade * (0.93 if i % 2 else 1.0))
    middle = np.array((x, y, z + 0.255))
    for i in range(8):
        mesh.quad([middle, rings[3][i], rings[3][(i + 1) % 8], middle], [(0.5, 0.5), (0, 0), (1, 0), (0.5, 0.5)], 'kb_sack', light=1.05)
    if name:
        mesh.hang(x, y - d - 0.002, z + 0.13, '-y', 0.32, 0.12, name)


solid_thing('sacks', (0.05, 6.35, 0), (1.85, Y1, 1.1))
for i, (x, z, name) in enumerate(((0.36, 0.0, 'flour'), (0.96, 0.0, 'flour'), (1.56, 0.0, 'sugar'), (0.5, 0.27, None), (1.3, 0.27, 'sugar'),
                                  (0.62, 0.54, 'flour'))):
    big_sack(x, 6.7 - 0.02 * (i % 2), z, True, name)
for y, z in ((5.3, 0.0), (5.75, 0.0), (5.45, 0.27)):
    big_sack(0.3, y, z, False)
wood_m.stop((0.05, 5.0, 0), (0.55, 6.05, 0.55))
solid_boxes.append(('sacks', np.array((0.05, 5.0, 0.0)), np.array((0.55, 6.05, 0.55))))

# ---- the printing press for the slips: a heavy iron stand, the bed, the platen and the flywheel.
PX = 2.55
solid_thing('press', (PX - 0.45, 6.28, 0), (PX + 0.5, Y1, 1.35))
INK = (40, 40, 44)
for x in (PX - 0.3, PX + 0.24):
    small.box((x, 6.4, 0), (x + 0.06, 6.9, 0.8), 'kb_white', colour=INK, skip='z')
small.box((PX - 0.33, 6.36, 0.8), (PX + 0.33, 6.94, 0.88), 'kb_white', colour=INK)
small.box((PX - 0.25, 6.72, 0.88), (PX + 0.25, 6.82, 1.3), 'kb_white', colour=INK, skip='z')
small.box((PX - 0.17, 6.705, 0.98), (PX + 0.17, 6.72, 1.2), 'kb_metal', colour=(120, 120, 126), skip='Y')
small.box((PX - 0.22, 6.42, 0.88), (PX + 0.22, 6.64, 0.93), 'kb_metal', colour=BRIGHT, skip='z')
small.box((PX - 0.13, 6.46, 0.93), (PX + 0.13, 6.6, 0.935), 'kb_white', colour=(246, 242, 230), skip='z')
small.round(PX, 6.84, 1.3, 1.34, 0.17, 'kb_metal', 14, colour=(90, 90, 96), lid=(30, 30, 34))
for k in range(16):     # the flywheel on the right side
    a, b = k * np.pi / 8, (k + 1) * np.pi / 8
    q = lambda t: (PX + 0.38, 6.65 + 0.27 * np.cos(t), 0.78 + 0.27 * np.sin(t))
    small.rod(q(a), q(b), 0.022, 'kb_white', 5, colour=(130, 36, 28))
    if k % 4 == 0:
        small.rod((PX + 0.38, 6.65, 0.78), q(a), 0.012, 'kb_white', 4, colour=(130, 36, 28))
small.rod((PX + 0.3, 6.65, 0.78), (PX + 0.44, 6.65, 0.78), 0.025, 'kb_metal', 6)
small.rod((PX - 0.33, 6.42, 0.9), (PX - 0.45, 6.33, 1.22), 0.014, 'kb_metal', 5)
small.round(PX - 0.45, 6.33, 1.2, 1.27, 0.025, 'kb_white', 6, colour=(120, 60, 30), lid=(120, 60, 30))

# ---- the tower of paper slips, on a stool beside the press.
TWX = 3.5
solid_thing('slip table', (TWX - 0.27, 6.4, 0), (TWX + 0.27, Y1, 1.35))
wood_m.box((TWX - 0.27, 6.42, 0.56), (TWX + 0.27, 6.96, 0.62), 'kb_wood', colour=MID)
for x in (TWX - 0.24, TWX + 0.19):
    for y in (6.45, 6.88):
        wood_m.box((x, y, 0), (x + 0.05, y + 0.05, 0.56), 'kb_wood', colour=DARK, skip='zZ')
for i in range(46):
    z, a = 0.62 + 0.014 * i, rng.uniform(-0.35, 0.35) + (np.pi / 2) * (i // 3 % 2)
    u, v = np.array((np.cos(a), np.sin(a), 0)) * 0.09, np.array((-np.sin(a), np.cos(a), 0)) * 0.04
    c = np.array((TWX, 6.68, z)) + (*rng.uniform(-0.012, 0.012, 2), 0)
    tone = ((250, 246, 232), (246, 232, 150), (240, 196, 188), (250, 246, 232))[i // 3 % 4]
    ring = [c - u - v, c + u - v, c + u + v, c - u + v]
    small.quad([q + (0, 0, 0.012) for q in ring], [(0, 0), (1, 0), (1, 1), (0, 1)], 'kb_white', colour=tone)
    for q0, q1 in zip(ring, ring[1:] + ring[:1]):
        small.quad([q0, q1, q1 + (0, 0, 0.012), q0 + (0, 0, 0.012)], [(0, 1), (1, 1), (1, 0), (0, 0)], 'kb_white', colour=tone, light=0.82)

# ---- the boxes of old sentences on two shelves over the press.
for z in (1.62, 2.12):
    wood_m.box((2.0, Y1 - 0.3, z - 0.035), (3.95, Y1, z), 'kb_wood', colour=DARK, skip='Y')
    for x in (2.05, 3.86):
        wood_m.box((x, Y1 - 0.24, z - 0.2), (x + 0.04, Y1, z - 0.035), 'kb_wood', colour=DARK, skip='Y')
for k, (x, z) in enumerate(((2.27, 1.62), (2.75, 1.62), (3.23, 1.62), (3.71, 1.62), (2.32, 2.12), (2.84, 2.12), (3.55, 2.12))):
    small.box((x - 0.21, Y1 - 0.28, z), (x + 0.21, Y1 - 0.02, z + 0.24), 'kb_card', scale=2, skip='Yz',
              colour=((255, 255, 255), (220, 230, 210), (240, 220, 220))[k % 3])
    if k < 4:
        small.hang(x, Y1 - 0.28, z + 0.12, '-y', 0.27, 0.09, 'years%d' % k)

# ---- the packing table, behind the partition: flat cartons, one that is being filled, tape and string.
solid_thing('packing table', (1.55, B0, 0), (3.6, B0 + 0.55, 0.82))
wood_m.box((1.55, B0, 0.77), (3.6, B0 + 0.55, 0.82), 'kb_wood', colour=LIGHTWOOD, skip='y')
for x in (1.6, 3.5):
    wood_m.box((x, B0 + 0.45, 0), (x + 0.05, B0 + 0.5, 0.77), 'kb_wood', colour=DARK, skip='zZ')
    wood_m.box((x, B0 + 0.02, 0), (x + 0.05, B0 + 0.07, 0.77), 'kb_wood', colour=DARK, skip='zZ')
for i in range(5):
    small.box((1.65 + 0.008 * i, B0 + 0.06, 0.82 + 0.018 * i), (2.15 + 0.008 * i, B0 + 0.46, 0.836 + 0.018 * i), 'kb_card', scale=2, skip='z')
for low, high in (((2.35, B0 + 0.1), (2.85, B0 + 0.12)), ((2.35, B0 + 0.43), (2.85, B0 + 0.45)), ((2.35, B0 + 0.12), (2.37, B0 + 0.43)),
                  ((2.83, B0 + 0.12), (2.85, B0 + 0.43))):
    small.box((*low, 0.82), (*high, 0.99), 'kb_card', scale=2, skip='z')
heap(2.6, B0 + 0.275, 0.9, 0.4, 0.24, 30)
small.round(3.1, B0 + 0.3, 0.82, 0.87, 0.07, 'kb_card', 10, lid=(140, 104, 70))
small.round(3.38, B0 + 0.24, 0.82, 0.93, 0.05, 'kb_white', 10, colour=(196, 170, 120), lid=(176, 150, 104))
for z in (1.55, 1.95):
    wood_m.box((1.7, B0, z - 0.03), (3.45, B0 + 0.22, z), 'kb_wood', colour=DARK, skip='y')
    for k in range(5 if z < 1.7 else 4):
        small.round(1.9 + 0.34 * k, B0 + 0.11, z, z + 0.26, 0.085, 'kb_white', 10, colour=(246, 240, 222) if z < 1.7 else (240, 220, 150),
                    lid=(150, 110, 80))

# ---- the cartons with their addresses, between the press and the doorway.
def carton(x0, y0, z, w, d, h, label=None, mesh=small):
    mesh.box((x0, y0, z), (x0 + w, y0 + d, z + h), 'kb_card', scale=2.2, skip='z')
    if label:
        mesh.hang(x0 + w / 2, y0, z + h / 2, '-y', 0.3, 0.19, label)


solid_thing('cartons', (4.02, 6.35, 0), (5.45, Y1, 1.05))
carton(4.05, 6.45, 0.0, 0.62, 0.5, 0.36, 'addr0')
carton(4.72, 6.48, 0.0, 0.66, 0.46, 0.34, 'addr1')
carton(4.12, 6.48, 0.36, 0.5, 0.44, 0.32, 'addr2')
carton(4.74, 6.5, 0.34, 0.46, 0.4, 0.3, 'addr3')
carton(4.3, 6.55, 0.68, 0.4, 0.36, 0.26)

# ---- the desk of the writer: a typewriter, a lamp, the slips of Fridays, the full basket and the refused sentences.
DX0, DX1, DY0, DTOP = 6.4, 7.9, 6.35, 0.74
solid_thing('desk', (DX0, DY0, 0), (DX1, Y1, DTOP))
wood_m.stop((7.45, 6.55, DTOP), (7.8, Y1, 1.2))        # the lamp
wood_m.box((DX0, DY0, DTOP - 0.045), (DX1, Y1, DTOP), 'kb_wood', colour=MID, skip='Y')
for x in (DX0 + 0.03, DX1 - 0.09):
    wood_m.box((x, DY0 + 0.04, 0), (x + 0.06, Y1, DTOP - 0.045), 'kb_wood', colour=DARK, skip='zZY')
wood_m.box((DX1 - 0.42, DY0 + 0.03, 0.4), (DX1 - 0.09, Y1, DTOP - 0.045), 'kb_wood', colour=DARK, skip='ZY')
WX = 7.1
small.box((WX - 0.19, 6.46, DTOP), (WX + 0.19, 6.75, DTOP + 0.06), 'kb_white', colour=(96, 120, 108), skip='z')
small.box((WX - 0.17, 6.62, DTOP + 0.06), (WX + 0.17, 6.75, DTOP + 0.11), 'kb_white', colour=(96, 120, 108), skip='z')
for row in range(3):
    for k in range(9):
        x, y = WX - 0.14 + 0.035 * k + 0.008 * row, 6.485 + 0.04 * row
        small.box((x - 0.012, y - 0.012, DTOP + 0.06), (x + 0.012, y + 0.012, DTOP + 0.074 + 0.006 * row), 'kb_white', colour=(36, 34, 34), skip='z')
small.rod((WX - 0.22, 6.71, DTOP + 0.135), (WX + 0.22, 6.71, DTOP + 0.135), 0.028, 'kb_white', 8, colour=(34, 32, 32))
small.wall((WX - 0.09, 6.72, DTOP + 0.14), (0.18, 0, 0), (0, 0.04, 0.17), 'kb_white', colour=(250, 248, 238))
# The same sentence, typed again and again: a small neat row beside the machine.
for i in range(4):
    small.flat(6.64, 6.5 + 0.065 * i, DTOP + 0.003 + 0.0005 * i, 0.3, 0.05, 'same', angle=float(rng.uniform(-4, 4)))
small.flat(6.64, 6.79, DTOP + 0.003, 0.13, 0.065, 'fri', angle=-7)
# A cup, a pencil and the lamp of the desk.
small.round(7.42, 6.5, DTOP, DTOP + 0.09, 0.04, 'kb_white', 10, colour=(236, 238, 232), lid=(70, 46, 28))
small.rod((7.38, 6.65, DTOP + 0.006), (7.52, 6.74, DTOP + 0.006), 0.005, 'kb_white', 4, colour=(226, 180, 50))
small.round(7.7, 6.82, DTOP, DTOP + 0.025, 0.09, 'kb_white', 10, colour=(46, 86, 66), lid=(46, 86, 66))
small.rod((7.7, 6.82, DTOP + 0.02), (7.62, 6.72, DTOP + 0.38), 0.012, 'kb_metal', 5)
small.round(7.58, 6.68, DTOP + 0.3, DTOP + 0.4, 0.11, 'kb_white', 10, r1=0.04, colour=(46, 86, 66), lid=(46, 86, 66))
small.round(7.58, 6.68, DTOP + 0.305, DTOP + 0.312, 0.1, 'kb_white', 10, colour=(255, 230, 170), lid=(255, 230, 170), glow=True)
chair(7.1, 5.98, (0, 1))
small.hang(7.12, Y1, 1.55, '-y', 1.2, 0.72, 'refused', light=1.15)
# The waste basket, full, with what did not get into it.
BX, BY = 6.15, 6.72
small.round(BX, BY, 0, 0.36, 0.13, 'kb_metal', 10, r1=0.17, colour=(120, 124, 120))
small.round(BX, BY, 0, 0.36, 0.13, 'kb_metal', 10, r1=0.17, colour=(70, 74, 72), inside=True)
small.round(BX, BY, 0, 0.006, 0.13, 'kb_metal', 10, colour=(60, 62, 62), lid=(60, 62, 62))
solid_thing('basket', (BX - 0.17, BY - 0.17, 0), (BX + 0.17, BY + 0.17, 0.4))


def ball(x, y, z, r, mesh=small):
    """A crumpled sheet: a ball with uneven corners."""
    c = np.array((x, y, z + r))
    ends = [c + np.array(d, float) * r * rng.uniform(0.7, 1.25) for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for k in range(4):
        a, b = ends[k], ends[(k + 1) % 4]
        for tri in ((ends[4], a, b), (ends[5], b, a)):
            mesh.quad([*tri, tri[0]], [(0, 0), (1, 0), (1, 1), (0, 0)], 'kb_white', colour=(244, 240, 228), light=float(rng.uniform(0.82, 1.08)))


for k in range(12):
    a = k * 2.4
    ball(BX + 0.09 * np.cos(a) * (k % 3 > 0), BY + 0.09 * np.sin(a) * (k % 3 > 0), 0.24 + 0.009 * k, 0.042)
for x, y in ((6.28, 6.42), (5.98, 6.5), (6.55, 6.2)):
    ball(x, y, 0.0, 0.036)

# ---------------------------------------------------------------------------------------------------------------- lamps
for x, y in LAMPS:
    if (x, y) != (2.3, 3.6):    # that light is under the hood of the machine
        small.rod((x, y, LAMP_Z + 0.12), (x, y, H), 0.006, 'kb_white', 4, colour=(60, 56, 54))
        small.round(x, y, LAMP_Z, LAMP_Z + 0.12, 0.19, 'kb_white', 10, r1=0.045, colour=(226, 222, 206), lid=(120, 120, 110))
        ring = [(x + 0.185 * np.cos(a), y + 0.185 * np.sin(a), LAMP_Z + 0.003) for a in np.linspace(0, -2 * np.pi, 11)]
        for a, b in zip(ring, ring[1:]):
            small.quad([(x, y, LAMP_Z + 0.003), a, b, (x, y, LAMP_Z + 0.003)], [(0, 0), (1, 0), (1, 1), (0, 0)], 'kb_white',
                       colour=(255, 232, 176), light=1.1, glow=True)

glass.make().flags = 0x200004  # seen from both sides, and drawn last
wood_m.make()
small.make()

# ---------------------------------------------------------------------------------------------------------------- door
p.door('shop_narrow', local((DOOR[1] + 0.03, 0.1, 0.0)), 0)

# ---------------------------------------------------------------------------------------------------------------- the building
parts = []
for q in p.building.parts:
    for x0, x1, z0, z1 in HOLES:
        q = cut.part(q, (x0, -0.3, z0 - (0.05 if not z0 else 0)), (x1, 0.3, z1), rows=F, origin=ORIGIN)
    parts.append(q)
solid = cut.collision(p.building.collision, (-0.2, -0.3, -0.05), (8.2, Y1 + 0.2, H + 0.1), rows=F, origin=ORIGIN)
p.change_building(parts, solid)
# We remove the occluder of the game in the middle of this block, because with it people cannot see the room from some places.
p.map_lines.append('NoOccluder=-2199.68, 350.132, 15.116')

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), look, animation, what they do)
CROWD = [(53, SEAT1, (1, 0), 'INT_OFFICE, OFF_Sit_Read', 'Mrs. Kwan, who folds at the left end of the table'),
         (54, SEAT2, (-1, 0), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'her sister, who folds at the right end'),
         (49, (7.1, 5.98), (0, 1), 'INT_OFFICE, OFF_Sit_Type_Loop', 'the writer of the fortunes at his typewriter'),
         (56, (6.2, 1.9), (-1, 0), 'COP_AMBIENT, Coplook_think', 'a customer at the counter')]

corners = np.array([world((x, y, z)) for x in (X0 - 0.1, X1 + 0.1) for y in (0.0, Y1 + 0.1) for z in (-0.3, H + 0.2)])
low, high = corners.min(0), corners.max(0)
p.ini = '''[Indoor.CookieBakerySF]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
NameText=Kwan Family Bakery
Sky=4
Windows=1
''' % (*low, *high)
p.ini += '\n[Crowd.CookieBakerySF]\nCenter=%.2f,%.2f,%.2f\n' % tuple(world((4.0, 3.0, 1.0))) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world((*at, 1.0)), heading(*look), i + 1, anim)
    for i, (model, at, look, anim, _) in enumerate(CROWD))

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
MIDDLE = (DOOR[0] + DOOR[1]) / 2
p.street = world((MIDDLE, -1.2, 1.0))
p.goals = {name: world((*at, 0.5)) for name, at in {
    'inside the door': (MIDDLE, 1.0), 'at the counter': (6.2, 2.4), 'behind the counter': (4.55, 1.8), 'at the machine': (3.2, 3.0),
    'at the mixing table': (0.95, 0.9), 'at the altar': (6.9, 3.7), 'in the doorway': (5.27, 4.5), 'at the press': (2.6, 5.7),
    'at the sacks': (1.2, 5.6), 'at the desk': (6.4, 5.6)}.items()}
for x0, x1, z0, z1 in HOLES:
    p.openings.append({'low': (x0, -0.002, z0), 'high': (x1, Y0 + 0.02, z1), 'axis': 1, 'rows': F_ROWS, 'origin': world((0, 0, 0))})
EYES = [world((*f, 1.65)) for f in ((MIDDLE, 1.0), (6.9, 2.6), (5.9, 4.0), (4.4, 1.2), (4.0, 3.2), (0.9, 2.3), (3.3, 0.8), (0.9, 0.9),
                                    (3.6, 2.4), (5.3, 5.2), (3.0, 5.4), (1.0, 5.4), (7.4, 5.2), (4.5, 5.8))]


def views():
    folder = p.save()
    things = p.things()

    around = [t for t in p.context if t is not p.building]
    # In the pictures of the kit, textures are 128 pixels wide. In the game they have their full size, so we draw our signs at full size.
    for t in things:
        if any(m['texture'] == 'kb_papers' for part in t.parts for m in part.materials):
            txd.image.kept[t.archive, 'kb_papers', txd.SMALL] = txd._unpacked(t.archive, 'kb_papers', 1024)

    def eye(e, t, size=(1600, 1000), fov=75, **kw):
        return scene.picture(things + (around if e[1] < 0 else []), world(e), world(t), size, fov, **kw)

    shots = {
        'door': eye((MIDDLE, 0.7, 1.7), (2.8, 4.2, 0.9), fov=95),
        'workshop': eye((4.7, 0.8, 1.9), (1.2, 3.4, 0.8), fov=80),
        'table': eye((2.0, 0.45, 1.6), (2.0, 2.2, 0.75), fov=80),
        'shop': eye((5.0, 0.6, 1.9), (7.4, 4.4, 1.0), fov=80),
        'counter': eye((7.5, 2.7, 1.65), (4.9, 1.5, 0.9), fov=75),
        'left': eye((3.6, 2.0, 1.7), (0.0, 1.8, 1.2), fov=80),
        'rack': eye((4.6, 1.6, 1.7), (2.8, 4.45, 1.0), fov=70),
        'back': eye((5.3, 4.75, 1.9), (1.0, 7.0, 0.8), fov=90),
        'press': eye((3.0, 4.8, 1.6), (3.3, 7.0, 1.0), fov=70),
        'desk': eye((5.6, 4.9, 1.8), (7.2, 7.0, 0.8), fov=70),
        'fridays': eye((6.75, 5.9, 1.45), (6.75, 6.65, 0.74), fov=55),
        'calendar': eye((6.5, 3.2, 1.6), (6.5, 4.45, 1.45), fov=60),
        'alley': eye((9.3, -2.7, 1.7), (3.0, 0.0, 1.5), fov=85),
        'window': eye((2.6, -2.4, 1.65), (2.6, 2.0, 1.1), fov=75),
        'front': eye((4.4, -3.3, 1.7), (4.4, 0.0, 1.7), fov=100),
        'packing': eye((3.8, 6.4, 1.8), (2.2, 4.6, 1.0), fov=75),
        'bags': eye((6.4, 1.9, 1.5), (5.3, 1.45, 1.0), fov=65),
        'out': eye((2.4, 3.0, 1.7), (6.0, -1.0, 1.3), fov=80),
        'mouth': eye((17.0, -1.8, 1.8), (6.0, -0.6, 1.8), fov=60),
    }
    for name, shot in shots.items():
        shot.save(os.path.join(folder, 'view_%s.png' % name))
    top = scene.picture(things, world((4.0, 3.4, 30)), world((4.0, 3.45, 0)), (1400, 1200), 20, cut=world((0, 0, 2.05))[2],
                        up=tuple(world((0, 1, 0)) - world((0, 0, 0))), swings=p)
    top.save(os.path.join(folder, 'plan.png'))
    scene.picture(things, world((4.0, 3.4, 30)), world((4.0, 3.45, 0)), (1400, 1200), 20, collision=True, cut=world((0, 0, 1.3))[2],
                  up=tuple(world((0, 1, 0)) - world((0, 0, 0)))).save(os.path.join(folder, 'plan_collision.png'))
    sheet = Image.new('RGB', (1600, 900))
    for i, (name, left, top) in enumerate((('front', 30, 50), ('door', 89, 100), ('back', 89, 60), ('desk', 89, 0))):
        sheet.paste(shots[name].crop((left, top, left + 1422, top + 800)).resize((800, 450), Image.LANCZOS), (800 * (i % 2), 450 * (i // 2)))
    sheet.save(os.path.join(folder, 'progress.png'))


if __name__ == '__main__':
    views()
    if '--views' not in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        for model, at, look, anim, what in CROWD:
            print('person %d at %s heading %d: %s (%s)' % (model, np.round(world((*at, 1.0)), 2).tolist(), heading(*look), what, anim))
        print('door', np.round(world((MIDDLE, 0, 0)), 2).tolist())
        print('triangles', sum(len(q.t) for t in p.room for q in t.parts), 'box', np.round(low, 1).tolist(), np.round(high, 1).tolist())
