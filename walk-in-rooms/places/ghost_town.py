"""The last lesson: a school of one room in the red house above the canyon (des_ruin2_), left empty in May 1931.

The house stands three times on the map, so this one gets its own number and `Swap` puts it here. Desert Rocks has another one.
Everything is in the frame of the building: +x is the front with the door, +y is the end with the back window. The blackboard is on
the blind wall at -y and the children look at it. The floor is 62 cm over the ground, and sand has drifted up to the door.

The day and night colours of every point are computed here: by day the sun falls through the holes in the roof, by night the moon
does, and one candle burns on a table that is set for two. Nothing explains it."""
import math
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import assets
import checks
import col
import cut
import dff
import people
import scene
import txd
import visible
from place import Place

p = Place('LastLesson', 'des_ruin2_', (-794.7, 2261.9), 19580)
B = p.building
assert math.hypot(B.position[0] + 794.7, B.position[1] - 2261.9) < 1
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', p.name)
os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)

F = 0.62                                    # floor
X0, X1, Y0, Y1 = -2.10, 2.12, -3.39, 3.36   # inner faces of the outer walls
RIDGE, SLOPE = 4.33, 0.633                  # the underside of the roof: z = RIDGE - SLOPE * |x|
DOOR = (-0.66, 0.29)                        # y, in the front wall
TOP = F + 2.09
# The painted windows of the building: axis of the wall, plane of the pane, hole (from, to, z from, z to), inner face.
WINDOWS = ((0, 2.16, (-2.66, -1.59, 1.52, 2.31), X1), (0, 2.16, (1.65, 2.37, 1.66, 2.37), X1),
           (0, -2.15, (-2.07, -1.20, 1.42, 2.26), X0), (1, 3.41, (-0.70, 0.06, 1.61, 2.30), Y1))
# Holes in the roof: (x from, x to, y from, y to). Each lies on one slope.
ROOF_HOLES = ((0.30, 1.40, -2.10, -0.90), (-1.55, -0.55, 0.60, 1.90), (-1.20, -0.75, -0.85, -0.35))
# Holes in the floor, between the boards: (x from, x to, y from, y to).
FLOOR_HOLES = ((-0.21, 0.42, -1.62, -0.92), (0.84, 1.26, 1.75, 2.35), (-0.63, -0.21, 0.30, 0.75))
CANDLE = np.array((-0.33, 3.02, F + 1.00))  # the flame


def roof(x):
    return RIDGE - SLOPE * abs(x)


# ---------------------------------------------------------------------------------------------------- textures
def image_of(archive, name, size=256):
    return Image.fromarray(np.asarray(txd.image(archive, name, size)).astype(np.uint8)).convert('RGB').resize((size, size))


def font(size, name):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def toned(picture, colour=1.0, bright=1.0, tint=None, share=0.0):
    out = ImageEnhance.Brightness(ImageEnhance.Color(picture).enhance(colour)).enhance(bright)
    return Image.blend(out, Image.new('RGB', out.size, tint), share) if tint else out


planks = image_of('oldwest', 'des_woodslats2', 512)
wall_planks = toned(planks, 0.7, 1.25, (150, 124, 94), 0.12)
p.texture('ll_wall', wall_planks, plain=True)
p.texture('ll_floor', toned(planks, 0.55, 1.22, (172, 146, 112), 0.30), plain=True)
p.texture('ll_wood', toned(planks, 0.8, 1.05, (128, 88, 54), 0.18).resize((128, 128)), plain=True)
p.texture('ll_beam', like=(B.archive, 'des_ghotwood1'))
p.texture('ll_tin', like=(B.archive, 'ws_corr_metal1'))
p.texture('ll_door', like=(B.archive, 'sw_barndoor2'))
p.texture('ll_sand', toned(image_of('des_n', 'des_dirt1', 256), 1.0, 1.02), plain=True)

COLOURS = dict(iron=(52, 46, 42), rust=(112, 66, 40), white=(232, 228, 214), cloth=(190, 182, 160), china=(236, 236, 230),
               blue=(72, 96, 140), tin=(150, 148, 138), wax=(244, 236, 208), flame=(255, 214, 120), core=(255, 250, 214),
               dark=(26, 20, 16), slate=(48, 54, 56), brass=(172, 136, 70), leather=(96, 52, 34), pages=(206, 190, 152), bread=(176, 124, 66))
NAMES = list(COLOURS)
palette = Image.new('RGB', (128, 128))
for i, n in enumerate(NAMES):
    palette.paste(COLOURS[n], (32 * (i % 4), 32 * (i // 4), 32 * (i % 4) + 32, 32 * (i // 4) + 32))
p.texture('ll_pal', palette, plain=True)


def grain(size, colour, seed, amount=7):
    noise = np.random.default_rng(seed).normal(0, amount, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


def stains(picture, seed, count, colour=(118, 82, 44), strength=80):
    rng = np.random.default_rng(seed)
    mask = Image.new('L', picture.size, 0)
    d = ImageDraw.Draw(mask)
    for _ in range(count):
        x, y = rng.uniform(0, picture.width), rng.uniform(0, picture.height)
        r = rng.uniform(picture.width * 0.04, picture.width * 0.2)
        d.ellipse((x - r, y - r * 1.4, x + r, y + r * 1.4), outline=int(strength), width=max(2, int(r / 5)))
        d.ellipse((x - r * .8, y - r, x + r * .8, y + r), fill=int(strength * 0.4))
    return Image.composite(Image.new('RGB', picture.size, colour), picture, mask.filter(ImageFilter.GaussianBlur(3)))


# Wallpaper: faded stripes with a small flower between them, brown rings of water.
wall = grain((256, 512), (184, 172, 140), 3, 6)
d = ImageDraw.Draw(wall)
for x in range(0, 256, 48):
    d.rectangle((x, 0, x + 13, 512), fill=(146, 148, 120))
    d.line((x + 19, 0, x + 19, 512), fill=(150, 116, 90), width=2)
    for k, y in enumerate(range(14, 512, 44)):
        cx, cy = x + 33, y + (22 if (x // 48) % 2 else 0)
        for dx, dy in ((0, -5), (5, 0), (0, 5), (-5, 0)):
            d.ellipse((cx + dx - 4, cy + dy - 4, cx + dx + 4, cy + dy + 4), fill=(160, 112, 96))
        d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(204, 178, 112))
p.texture('ll_paper', stains(wall, 5, 9), plain=True)


def board_picture():
    im = stains(grain((1024, 448), (40, 48, 46), 7, 5), 8, 7, (86, 92, 88), 70)
    d = ImageDraw.Draw(im)
    chalk = (206, 208, 198)
    d.text((512, 58), 'Monday, May 18th, 1931', font=font(58, 'segoepr'), fill=chalk, anchor='mm')
    d.line((250, 98, 776, 94), fill=chalk, width=3)
    for i, t in enumerate(('7 x 8 = 56', '8 x 8 = 64', '9 x 8 = 72', '10 x 8 =')):
        d.text((80, 168 + 66 * i), t, font=font(46, 'Inkfree'), fill=chalk, anchor='lm')
    for i, t in enumerate(('Spell for Friday:', 'harvest   neighbor', 'journey   promise', 'until')):
        d.text((520, 168 + 66 * i), t, font=font(44, 'segoepr'), fill=chalk, anchor='lm')
    # A sleeve has wiped a part of it.
    smear = im.filter(ImageFilter.GaussianBlur(9))
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(((640, 330), (1010, 300), (1000, 430), (690, 440)), fill=200)
    return Image.composite(smear, im, mask.filter(ImageFilter.GaussianBlur(14)))


p.texture('ll_board', board_picture().resize((512, 256), Image.LANCZOS))


def calendar_picture():
    im = stains(grain((256, 384), (214, 198, 158), 11, 6), 12, 3, (140, 100, 54), 70)
    d = ImageDraw.Draw(im)
    ink, red = (48, 36, 28), (140, 42, 30)
    d.text((128, 44), '1931', font=font(58, 'georgiab'), fill=red, anchor='mm')
    d.text((128, 100), 'MAY', font=font(40, 'georgiab'), fill=ink, anchor='mm')
    for k, name in enumerate('SMTWTFS'):
        d.text((26 + 34 * k, 142), name, font=font(20, 'georgiab'), fill=ink, anchor='mm')
    for day in range(1, 32):
        k = day + 4            # May 1st, 1931 was a Friday
        x, y = 26 + 34 * (k % 7), 176 + 34 * (k // 7)
        d.text((x, y), str(day), font=font(20, 'georgia'), fill=red if k % 7 == 0 else ink, anchor='mm')
        if day < 22 and k % 7 not in (0, 6):
            d.line((x - 11, y + 9, x + 11, y - 11), fill=(90, 70, 56), width=2)
    d.rectangle((104, 2, 152, 14), fill=(110, 96, 80))
    return im


p.texture('ll_cal', calendar_picture().resize((256, 512), Image.LANCZOS))

# Names scratched into the planks of the wall. The picture shows the same planks as the wall around it.
NAMES_AT = (-0.95, 1.25, F + 0.72, F + 2.02)      # y from, y to, z from, z to, on the wall at X0
PLANK = 0.55                                        # repeats of the planks in a metre


def names_picture():
    y0, y1, z0, z1 = NAMES_AT
    w, h = 1024, int(1024 * (z1 - z0) / (y1 - y0))
    px = w / (y1 - y0)
    tile = int(px / PLANK)
    base = wall_planks.resize((tile, tile), Image.LANCZOS)
    im = Image.new('RGB', (w, h))
    # u = y * PLANK and v = -z * PLANK, as on the wall
    for x in range(int(-y0 * px) % tile - tile, w, tile):
        for y in range(int(z1 * px) % tile - tile, h, tile):
            im.paste(base, (x, y))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(21)

    def carve(x, y, text, size, face='segoeprb'):
        for dx, dy, colour in ((5, 5, (30, 20, 12)), (0, 0, (206, 186, 146))):
            d.text((x + dx, y + dy), text, font=font(size, face), fill=colour, anchor='lm', stroke_width=1, stroke_fill=colour)
    for x, y, text, size in ((30, 55, 'J. ORTEGA 1919', 62), (590, 75, 'RUTHIE P. 1922', 44), (90, 165, 'E.B. 1924', 56),
                             (440, 185, 'LUIS 1927', 84), (30, 285, 'HANK WAS HERE 28', 48), (600, 295, 'MAE + TOM', 66),
                             (770, 375, '1930', 52), (40, 405, 'CLARA W. 1926', 52), (500, 455, 'W.W. 1929', 56),
                             (20, 530, 'ANNIE BELL 1931', 54), (650, 550, 'PEDRO 1931', 48)):
        carve(x, min(y, h - 40), text, size)
    for k in range(17):
        x = 350 + 17 * k + 18 * (k // 5)
        d.line((x, 325, x - 8 + rng.integers(0, 5), 368), fill=(206, 186, 146), width=7)
    return im


p.texture('ll_names', names_picture().resize((1024, 512), Image.LANCZOS))


# ---------------------------------------------------------------------------------------------------- light
def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


SUN, MOON = unit((0.22, 0.12, 0.96)), unit((-0.20, 0.30, 0.93))


def through_roof(point, towards):
    """Whether a ray from the point to the sky leaves through a hole of the roof."""
    for sign in (1, -1):
        # The plane of this slope: z = RIDGE - SLOPE * sign * x
        down = towards[2] + SLOPE * sign * towards[0]
        t = (RIDGE - SLOPE * sign * point[0] - point[2]) / down
        if t <= 0.02:
            continue
        x, y = point[0] + t * towards[0], point[1] + t * towards[1]
        if x * sign >= -0.02 and any(a <= x <= b and c <= y <= d for a, b, c, d in ROOF_HOLES):
            return True
    return False


OPENINGS_LIGHT = [np.array(((plane, (h[0] + h[1]) / 2, (h[2] + h[3]) / 2) if axis == 0 else ((h[0] + h[1]) / 2, plane, (h[2] + h[3]) / 2)))
                  for axis, plane, h, _ in WINDOWS] + [np.array((X1, sum(DOOR) / 2, F + 1.0))]


def light(point, normal):
    """(day colour, night colour) of a point that faces along normal."""
    window = sum(max(0.0, 1 - np.linalg.norm(point - q) / 2.3) ** 2 for q in OPENINGS_LIGHT)
    window = min(1.0, window)
    sky = max(0.0, 1 - (roof(point[0]) - point[2]) / 4.2)
    low = min(1.0, max(0.0, (point[2] - F) / 1.3))              # corners near the floor are darker
    day = np.array((104, 92, 80), float) + window * np.array((82, 76, 66)) + (low * 16 + sky * 6)
    night = np.array((30, 36, 58), float) + window * np.array((24, 34, 60)) + low * 6
    if point[2] < roof(point[0]) - 0.15:
        if through_roof(point, SUN) and normal @ SUN > -0.1:
            day += np.array((150, 134, 100)) * (0.45 + 0.55 * max(0.0, normal @ SUN))
        if through_roof(point, MOON) and normal @ MOON > -0.1:
            night += np.array((86, 116, 176)) * (0.45 + 0.55 * max(0.0, normal @ MOON))
    to = CANDLE - point
    far = np.linalg.norm(to)
    face = max(0.0, normal @ to / max(far, 1e-3)) * 0.75 + 0.25
    night += np.array((225, 146, 62)) * face / (1 + (far / 0.85) ** 2.4)
    day += np.array((26, 14, 2)) * face / (1 + (far / 0.6) ** 2)
    return np.clip(day, 0, 255), np.clip(night, 0, 255)


class Mesh:
    """Faces of one model with their own colours on every point. Large ones are divided, so that light can fall on a part of them."""

    def __init__(self):
        self.faces, self.solid = {}, col.Collision('new', 0)

    def face(self, points, facing, texture, uv=None, cell=0.0, glow=None, solid=False, shade=1.0):
        """A flat polygon of 3 or 4 points. uv: a function from a point to texture coordinates, or one point for all. glow: fixed
        colours (day, night), for things that shine."""
        q = np.asarray(points, float)
        n = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))
        if n @ np.asarray(facing, float) < 0:
            q = q[::-1]
            n = -n
        if np.linalg.norm(n) < 1e-9:
            return
        n = n / np.linalg.norm(n)
        if solid:
            self.collide(q, both=True)
        data = self.faces.setdefault(texture, {'v': [], 't': [], 'uv': [], 'n': [], 'day': [], 'night': []})
        nu = nv = 1
        if cell and len(q) == 4:
            nu = max(1, int(math.ceil(np.linalg.norm(q[1] - q[0]) / cell - 0.01)))
            nv = max(1, int(math.ceil(np.linalg.norm(q[3] - q[0]) / cell - 0.01)))
        if len(q) == 4:
            grid = [[(q[0] + (q[1] - q[0]) * i / nu) * (1 - j / nv) + (q[3] + (q[2] - q[3]) * i / nu) * (j / nv) for i in range(nu + 1)]
                    for j in range(nv + 1)]
            points, index = [s for row in grid for s in row], []
            for j in range(nv):
                for i in range(nu):
                    a = j * (nu + 1) + i
                    index += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
        else:
            points, index = list(q), [(0, k, k + 1) for k in range(1, len(q) - 1)]
        base = len(data['v'])
        for s in points:
            day, night = glow or light(s, n)
            day, night = np.clip(day * shade, 0, 255), np.clip(night * shade, 0, 255)
            data['v'].append(s)
            data['n'].append(n)
            data['uv'].append(uv(s) if callable(uv) else (uv if uv is not None else (0.5, 0.5)))
            data['day'].append((*day, 255))
            data['night'].append((*night, 255))
        data['t'] += [tuple(base + k for k in tri) for tri in index]

    def collide(self, points, both=False):
        q = np.asarray(points, float)
        t = np.array([(0, k, k + 1) for k in range(1, len(q) - 1)])
        self.solid.add_faces(q, t, 4)
        if both:
            self.solid.add_faces(q, t[:, ::-1], 4)

    def parts(self):
        return [dff.Part(np.array(d['v']), d['t'], np.zeros(len(d['t']), int), [dff.material(texture)], np.array(d['uv']), np.array(d['n']),
                         np.array(d['day']).astype(np.uint8), np.array(d['night']).astype(np.uint8)) for texture, d in self.faces.items()]


def along(axis_u, axis_v, per_u, per_v=None):
    """Texture coordinates from two axes of the point, in repeats per metre."""
    per_v = per_v or per_u
    return lambda s: (s[axis_u] * per_u, -s[axis_v] * per_v)


def swatch(name):
    i = NAMES.index(name)
    return ((i % 4 + 0.5) / 4, (i // 4 + 0.5) / 4)


def turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def box(m, centre, size, texture, degrees=0, tilt=None, solid=False, cell=0.0, colour=None, sides='-x +x -y +y -z +z'):
    """A box from its centre. degrees: turned around z. tilt: a matrix that is applied before."""
    centre, half = np.array(centre, float), np.array(size, float) / 2
    rows = (np.eye(3) if tilt is None else tilt) @ turn(degrees)
    for side in sides.split():
        axis, way = 'xyz'.index(side[1]), 1 if side[0] == '+' else -1
        a, b = [i for i in range(3) if i != axis]
        local = np.zeros((4, 3))
        local[:, axis] = half[axis] * way
        local[:, a] = [-half[a], half[a], half[a], -half[a]]
        local[:, b] = [-half[b], -half[b], half[b], half[b]]
        q = local @ rows + centre
        normal = (np.eye(3)[axis] * way) @ rows
        if colour:
            uv = swatch(colour)
        else:
            long = int(np.argmax(half))
            u_axis = long if long != axis else a
            v_axis = b if u_axis == a else a
            table = {tuple(s.round(4)): (local[k, v_axis] * 1.6 + 0.3, local[k, u_axis] * 0.8) for k, s in enumerate(q)}
            origin, e1, e2 = q[0], q[1] - q[0], q[3] - q[0]

            def uv(s, table=table, q=q, origin=origin, e1=e1, e2=e2):
                i, j = (s - origin) @ e1 / (e1 @ e1), (s - origin) @ e2 / (e2 @ e2)
                t = [np.array(table[tuple(c.round(4))]) for c in q]
                return tuple((t[0] + (t[1] - t[0]) * i) * (1 - j) + (t[3] + (t[2] - t[3]) * i) * j)
        m.face(q, normal, texture, uv, cell)
    if solid:
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for way in (-1, 1):
                local = np.zeros((4, 3))
                local[:, axis] = half[axis] * way
                local[:, a] = [-half[a], half[a], half[a], -half[a]]
                local[:, b] = [-half[b], -half[b], half[b], half[b]]
                c = local @ rows + centre
                n = np.cross(c[1] - c[0], c[2] - c[0])
                m.collide(c if n @ (c.mean(0) - centre) > 0 else c[::-1])


def disc(m, centre, radius, colour, sides=10, high=0.0, side_colour=None, glow=None):
    """A flat round thing, or a low drum when high is not 0."""
    c = np.array(centre, float)
    ring = [c + (math.cos(2 * math.pi * k / sides) * radius, math.sin(2 * math.pi * k / sides) * radius, 0) for k in range(sides)]
    top = c + (0, 0, high)
    for k in range(sides):
        a, b = ring[k], ring[(k + 1) % sides]
        up = np.array((0, 0, high))
        m.face([top, a + up, b + up], (0, 0, 1), 'll_pal', swatch(colour), glow=glow)
        if high:
            m.face([a, b, b + up, a + up], (a + b) / 2 - c, 'll_pal', swatch(side_colour or colour), glow=glow)


# ---------------------------------------------------------------------------------------------------- the floor
rng = np.random.default_rng(1931)
shell = Mesh()
BOARD = 0.211
boards = int(round((X1 - X0) / BOARD))
for k in range(boards):
    a, b = X0 + k * (X1 - X0) / boards, X0 + (k + 1) * (X1 - X0) / boards
    middle = (a + b) / 2
    gaps = []
    for x0, x1, y0, y1 in FLOOR_HOLES:
        if x0 < middle < x1:
            gaps.append((y0 + rng.uniform(-0.16, 0.14), y1 + rng.uniform(-0.14, 0.18)))
    spans, start = [], Y0
    for y0, y1 in sorted(gaps):
        spans.append((start, y0))
        start = y1
    spans.append((start, Y1))
    shift, sag = rng.uniform(0, 1), rng.uniform(0, 0.004)
    uv = lambda s, shift=shift, a=a: ((s[0] - a) * 0.9 + shift, s[1] * 0.42 + shift)
    for y0, y1 in spans:
        ragged = [rng.uniform(-0.07, 0.07) if Y0 < y < Y1 else 0 for y in (y0, y0, y1, y1)]
        shell.face([(a, y0 + ragged[0], F + sag), (b, y0 + ragged[1], F + sag), (b, y1 + ragged[2], F + sag),
                    (a, y1 + ragged[3], F + sag)], (0, 0, 1), 'll_floor', uv, 0.22)
# What one sees between the boards and through the holes: dark, joists, and sand a good way down.
DEEP = ((Y0, 0.20), (-1.3, 0.20), (0.5, 0.31), (2.0, 0.46), (Y1, 0.57))
UNDER = (np.array((30, 22, 16)), np.array((0, 0, 0)))
for (ya, za), (yb, zb) in zip(DEEP, DEEP[1:]):
    shell.face([(X0, ya, za), (X1, ya, za), (X1, yb, zb), (X0, yb, zb)], (0, 0, 1), 'll_sand', along(0, 1, 0.7), 1.0,
               glow=UNDER)
    # The sides of the space under the floor.
    for x, facing in ((X0, 1), (X1, -1)):
        shell.face([(x, ya, za), (x, yb, zb), (x, yb, F), (x, ya, F)], (facing, 0, 0), 'll_beam', along(1, 2, 0.6), glow=UNDER)
for y, z, facing in ((Y0, DEEP[0][1], 1), (Y1, DEEP[-1][1], -1)):
    shell.face([(X0, y, z), (X1, y, z), (X1, y, F), (X0, y, F)], (0, facing, 0), 'll_beam', along(0, 2, 0.6), glow=UNDER)
for x0, x1, y0, y1 in FLOOR_HOLES:
    y = (y0 + y1) / 2 + 0.08
    box(shell, ((x0 + x1) / 2, y, F - 0.07), (x1 - x0 + 0.5, 0.09, 0.09), 'll_beam', sides='-y +y +z')
    # A piece of a board that hangs down into the hole.
    q = [(x0 + 0.03, y1 - 0.02, F - 0.02), (x0 + 0.19, y1 - 0.02, F - 0.02), (x0 + 0.19, y1 - 0.34, F - 0.16), (x0 + 0.03, y1 - 0.30, F - 0.18)]
    shell.face(q, (0, -0.4, 1), 'll_floor', along(0, 1, 0.9, 0.5))
# People walk on an unbroken floor: nobody falls through.
shell.collide([(X0, Y0, F), (X1, Y0, F), (X1, Y1, F), (X0, Y1, F)])


# ---------------------------------------------------------------------------------------------------- walls, gables and windows
def wall_face(axis, at, s0, s1, z0, z1, facing, texture='ll_wall'):
    side = 1 - axis
    q = np.full((4, 3), at, float)
    q[:, side], q[:, 2] = [s0, s1, s1, s0], [z0, z0, z1, z1]
    f = np.eye(3)[axis] * facing
    shell.face(q, f, texture, along(side, 2, PLANK), 0.42)
    shell.collide(q, both=True)


def wall(axis, at, span, height, facing, holes):
    cuts = sorted({span[0], span[1]} | {h[i] for h in holes for i in (0, 1)})
    ups = sorted({F, height} | {h[i] for h in holes for i in (2, 3)})
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in zip(ups, ups[1:]):
            if not any(h[0] <= (s0 + s1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3] for h in holes):
                wall_face(axis, at, s0, s1, z0, z1, facing)


SIDE_TOP = roof(X1) + 0.01
HOLES = {}
for axis, plane, hole, inner in WINDOWS:
    HOLES.setdefault((axis, inner), []).append(hole)
wall(0, X1, (Y0, Y1), SIDE_TOP, -1, HOLES[(0, X1)] + [(*DOOR, F, TOP)])
wall(0, X0, (Y0, Y1), roof(X0) + 0.01, 1, HOLES[(0, X0)])
for y, facing, holes in ((Y0, 1, []), (Y1, -1, HOLES[(1, Y1)])):
    wall(1, y, (X0, X1), SIDE_TOP, facing, holes)
    # The gable above, in two halves up to the ridge.
    for a, b in ((X0, 0.0), (0.0, X1)):
        shell.face([(a, y, SIDE_TOP), (b, y, SIDE_TOP), (b, y, roof(b)), (a, y, roof(a))], (0, facing, 0), 'll_wall', along(0, 2, PLANK), 0.45)
# The doorway: its sides through the thickness of the wall, and a sill of worn wood.
for y, facing in ((DOOR[0], 1), (DOOR[1], -1)):
    wall_face(1, y, X1, 2.26, F, TOP, facing, 'll_beam')
shell.face([(X1, DOOR[0], TOP), (2.26, DOOR[0], TOP), (2.26, DOOR[1], TOP), (X1, DOOR[1], TOP)], (0, 0, -1), 'll_beam', along(0, 1, 1.5), solid=True)
shell.face([(X1, DOOR[0], F + 0.004), (2.27, DOOR[0], F + 0.004), (2.27, DOOR[1], F + 0.004), (X1, DOOR[1], F + 0.004)], (0, 0, 1), 'll_beam',
           along(1, 0, 1.2), solid=True)
for y in (DOOR[0] - 0.07, DOOR[1]):
    box(shell, (X1 - 0.012, y + 0.035, (F + TOP) / 2), (0.024, 0.07, TOP - F), 'll_beam', sides='-x -y +y')
box(shell, (X1 - 0.012, sum(DOOR) / 2, TOP + 0.045), (0.024, DOOR[1] - DOOR[0] + 0.14, 0.09), 'll_beam', sides='-x -z +z')
# The windows: their sides, a frame, the cross of the panes that are left, and two points of glass.
for k, (axis, plane, (s0, s1, z0, z1), inner) in enumerate(WINDOWS):
    side, way = 1 - axis, -1 if inner > 0 else 1
    outer = plane + (0.097 if plane > 0 else -0.09)
    lo, hi = sorted((inner, outer))

    def at(depth, s, z, axis=axis, side=side):
        q = np.zeros(3)
        q[axis], q[side], q[2] = depth, s, z
        return q
    for s, f in ((s0, 1), (s1, -1)):
        shell.face([at(lo, s, z0), at(hi, s, z0), at(hi, s, z1), at(lo, s, z1)], np.eye(3)[side] * f, 'll_beam', along(2, axis, 1.3, 2.0), solid=True)
    for z, f in ((z0, 1), (z1, -1)):
        shell.face([at(lo, s0, z), at(hi, s0, z), at(hi, s1, z), at(lo, s1, z)], (0, 0, f), 'll_beam', along(side, axis, 1.3, 2.0), solid=True)
    middle = inner + way * 0.014

    def plank(sa, sb, za, zb, depth=middle, thick=0.028):
        size = np.zeros(3)
        size[axis], size[side], size[2] = thick, sb - sa, zb - za
        box(shell, at(depth, (sa + sb) / 2, (za + zb) / 2), size, 'll_wood')
    plank(s0 - 0.07, s0, z0 - 0.04, z1 + 0.07)
    plank(s1, s1 + 0.07, z0 - 0.04, z1 + 0.07)
    plank(s0, s1, z1, z1 + 0.07)
    plank(s0 - 0.11, s1 + 0.11, z0 - 0.05, z0, inner + way * 0.04, 0.085)
    plank((s0 + s1) / 2 - 0.018, (s0 + s1) / 2 + 0.018, z0, z1, plane, 0.03)
    plank(s0, (s0 + s1) / 2 - 0.018, z0 + (z1 - z0) * 0.52, z0 + (z1 - z0) * 0.56, plane, 0.03)
    face_at = plane - way * 0.108
    for sa, sb, za, zb in ((s0 - 0.06, s0, z0 - 0.06, z1 + 0.06), (s1, s1 + 0.06, z0 - 0.06, z1 + 0.06), (s0, s1, z1, z1 + 0.06), (s0, s1, z0 - 0.06, z0)):
        size = np.zeros(3)
        size[axis], size[side], size[2] = 0.022, sb - sa, zb - za
        box(shell, at(face_at, (sa + sb) / 2, (za + zb) / 2), size, 'll_wood')
    shell.collide([at(plane, s0, z0), at(plane, s1, z0), at(plane, s1, z1), at(plane, s0, z1)], both=True)

# ---------------------------------------------------------------------------------------------------- the roof from below
CELL_Y, CELL_X = (Y1 - Y0) / 30, 0.212
rows_x = [X0] + [x for x in np.arange(-9, 10) * CELL_X if X0 + 0.05 < x < X1 - 0.05] + [X1]
open_cells = []
ragged = np.random.default_rng(5)
for a, b in zip(rows_x, rows_x[1:]):
    for j in range(30):
        c, d_ = Y0 + j * CELL_Y, Y0 + (j + 1) * CELL_Y
        x, y = (a + b) / 2, (c + d_) / 2
        gone = False
        for x0, x1, y0, y1 in ROOF_HOLES:
            if x0 < x < x1 and y0 < y < y1:
                edge = x - x0 < CELL_X or x1 - x < CELL_X or y - y0 < CELL_Y or y1 - y < CELL_Y
                gone = not edge or ragged.random() < 0.55
        if gone:
            open_cells.append((a, b, c, d_))
            continue
        shell.face([(a, c, roof(a)), (b, c, roof(b)), (b, d_, roof(b)), (a, d_, roof(a))], (SLOPE if x > 0 else -SLOPE, 0, -1),
                   'll_tin', lambda s: (s[1] * 0.75, s[0] * 0.55))
def outer_roof(x, y):
    """The height of the tin that the building already has, above a point of the room."""
    heights = scene.heights(p.original, [p.world((x, y, 0))[0]])
    return max([z - B.position[2] for _, z in heights] + [roof(x)])


# The torn edges of the tin have a side, up to the tin of the building, so that one cannot look between the two.
open_set = {(round(a, 3), round(c, 3)) for a, _, c, _ in open_cells}
for a, b, c, d_ in open_cells:
    wide = b - a
    for beyond, edge, facing in (((a - wide, c), ((a, c), (a, d_)), (1, 0, 0)), ((b, c), ((b, c), (b, d_)), (-1, 0, 0)),
                                 ((a, c - CELL_Y), ((a, c), (b, c)), (0, 1, 0)), ((a, d_), ((a, d_), (b, d_)), (0, -1, 0))):
        if (round(beyond[0], 3), round(beyond[1], 3)) in open_set:
            continue
        low = [(x, y, roof(x)) for x, y in edge]
        high = [(x, y, outer_roof(x, y)) for x, y, _ in reversed(low)]
        shell.face(low + high, facing, 'll_beam', along(1 if facing[0] else 0, 2, 0.7))
# Rafters, the ridge beam and two ties from wall to wall. They cross the holes, so that one sees them against the sky.
for y in (Y0 + 0.07, -2.45, -1.45, -0.45, 0.55, 1.35, 2.35, Y1 - 0.07):
    for x_end in (X0 + 0.02, X1 - 0.02):
        a, b = np.array((x_end, y, roof(x_end) - 0.075)), np.array((0.0, y, roof(0) - 0.075))
        length = np.linalg.norm(b - a)
        angle = math.atan2(b[2] - a[2], b[0] - a[0])
        lean = np.array([[math.cos(angle), 0, math.sin(angle)], [0, 1, 0], [-math.sin(angle), 0, math.cos(angle)]])
        box(shell, (a + b) / 2, (length, 0.07, 0.11), 'll_beam', tilt=lean, sides='-y +y -z')
box(shell, (0, (Y0 + Y1) / 2, RIDGE - 0.16), (0.09, Y1 - Y0, 0.14), 'll_beam', sides='-x +x -z', cell=0.8)
for y in (-0.45, 2.35):
    box(shell, (0.01, y, SIDE_TOP - 0.09), (X1 - X0, 0.11, 0.13), 'll_beam', sides='-y +y -z +z', cell=0.6)
# A sheet of tin that has come loose hangs from the rim of the largest hole.
shell.face([(0.55, -0.93, roof(0.55) - 0.02), (1.20, -0.93, roof(1.20) - 0.02), (1.14, -1.30, 3.12), (0.62, -1.42, 3.02)], (-0.2, -1, 0.3),
           'll_tin', along(0, 1, 0.9, 0.9))
shell.face([(0.55, -0.93, roof(0.55) - 0.02), (1.20, -0.93, roof(1.20) - 0.02), (1.14, -1.30, 3.12), (0.62, -1.42, 3.02)], (0.2, 1, -0.3),
           'll_tin', along(0, 1, 0.9, 0.9))


# ---------------------------------------------------------------------------------------------------- paper on the walls
def strip(axis, at, facing, s, width, z0, z1, seed, curl=0.0):
    """A strip of wallpaper with a torn lower end. curl: how far its upper corner has come off and hangs forward."""
    r = np.random.default_rng(seed)
    side = 1 - axis

    def q(s_, z, out=0.006):
        v = np.zeros(3)
        v[axis], v[side], v[2] = at + facing * out, s_, z
        return v
    f = np.eye(3)[axis] * facing
    uv = lambda v: ((v[side] - s) / width * 0.9, -v[2] * 0.6)
    steps = 5
    low = [z0 + r.uniform(-0.13, 0.22) for _ in range(steps + 1)]
    top = z1
    for i in range(steps):
        a, b = s + width * i / steps, s + width * (i + 1) / steps
        cuts = np.linspace(0, 1, 4)
        for t0, t1 in zip(cuts, cuts[1:]):
            shell.face([q(a, low[i] + (top - low[i]) * t0), q(b, low[i + 1] + (top - low[i + 1]) * t0),
                        q(b, low[i + 1] + (top - low[i + 1]) * t1), q(a, low[i] + (top - low[i]) * t1)], f, 'll_paper', uv)
    if curl:
        a, b = s, s + width
        flap = [q(a, top), q(b, top), q(b - width * 0.15, top - curl * 1.5, curl), q(a + width * 0.3, top - curl * 1.1, curl * 0.7)]
        normal = np.cross(flap[1] - flap[0], flap[2] - flap[0])
        normal *= np.sign(normal @ f) or 1
        shell.face(flap, normal, 'll_paper', lambda v: ((v[side] - s) / width * 0.9, v[2] * 0.6))
        shell.face([v + 0.002 * f for v in flap], -normal, 'll_wall', along(side, 2, PLANK))


H = F + 2.45
# The wall behind the teacher (-y): beside the blackboard.
strip(1, Y0, 1, -2.06, 0.52, F + 0.55, H, 1)
strip(1, Y0, 1, -1.52, 0.30, F + 1.60, H, 2, 0.20)
strip(1, Y0, 1, 1.52, 0.55, F + 0.30, H, 3)
# The long wall without a door (-x), around the window and the names.
strip(0, X0, 1, -3.30, 0.55, F + 0.35, H, 4, 0.24)
strip(0, X0, 1, -2.70, 0.50, F + 0.75, H, 5)
strip(0, X0, 1, -1.05, 0.52, F + 2.12, H, 6, 0.15)
strip(0, X0, 1, 0.20, 0.52, F + 2.10, H, 7)
strip(0, X0, 1, 1.45, 0.54, F + 0.90, H, 8, 0.28)
strip(0, X0, 1, 2.56, 0.56, F + 0.25, H, 9)
# The front wall (+x).
strip(0, X1, -1, -3.34, 0.52, F + 0.40, H, 10)
strip(0, X1, -1, -1.46, 0.50, F + 1.05, H, 11, 0.22)
strip(0, X1, -1, 0.48, 0.52, F + 0.45, H, 12)
strip(0, X1, -1, 1.02, 0.50, F + 1.55, H, 13, 0.18)
strip(0, X1, -1, 2.60, 0.54, F + 0.60, H, 14)
# The end with the back window (+y).
strip(1, Y1, -1, -2.05, 0.52, F + 0.50, H, 15)
strip(1, Y1, -1, -1.45, 0.50, F + 1.20, H, 16, 0.25)
strip(1, Y1, -1, 0.34, 0.52, F + 0.35, H, 17)
strip(1, Y1, -1, 0.90, 0.48, F + 1.75, H, 18, 0.2)

# The names, on their own piece of planks.
y0, y1, z0, z1 = NAMES_AT
for i in range(5):
    for j in range(3):
        a, b = y0 + (y1 - y0) * i / 5, y0 + (y1 - y0) * (i + 1) / 5
        c, d_ = z0 + (z1 - z0) * j / 3, z0 + (z1 - z0) * (j + 1) / 3
        shell.face([(X0 + 0.009, a, c), (X0 + 0.009, b, c), (X0 + 0.009, b, d_), (X0 + 0.009, a, d_)], (1, 0, 0), 'll_names',
                   lambda s: ((s[1] - y0) / (y1 - y0), (z1 - s[2]) / (z1 - z0)))

# ---------------------------------------------------------------------------------------------------- the school
school = Mesh()


def desk(x, y, degrees=0, lean=0.0):
    """A school desk for two with its bench. Its front looks to -y, where the board is, and the bench is behind it at +y."""
    rows = turn(degrees)
    tip = np.eye(3)
    if lean:
        a = math.radians(lean)
        tip = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])

    def part(at, size, texture='ll_wood', colour=None):
        local = np.array(at, float)
        if lean:
            local = (local - (0, -0.3, 0)) @ tip + (0, -0.3, 0)
        box(school, local @ rows + (x, y, F), size, 'll_pal' if colour else texture, degrees, tip if lean else None, colour=colour)
    part((0, -0.17, 0.70), (1.10, 0.40, 0.035))                     # the top
    part((0, -0.355, 0.60), (1.04, 0.022, 0.16))                    # the board in front
    part((0, -0.14, 0.56), (1.02, 0.30, 0.022))                     # the shelf for books
    part((0, 0.27, 0.42), (1.10, 0.25, 0.035))                      # the seat
    part((0, 0.43, 0.72), (1.10, 0.028, 0.15))                      # the back
    for side in (-0.50, 0.50):
        part((side, -0.28, 0.345), (0.035, 0.05, 0.69), colour='iron')
        part((side, 0.19, 0.205), (0.035, 0.05, 0.41), colour='iron')
        part((side, 0.41, 0.40), (0.035, 0.05, 0.80), colour='iron')
        part((side, 0.06, 0.10), (0.035, 0.74, 0.04), colour='iron')
    if not lean:
        corners = np.array(((-0.56, -0.38), (0.56, 0.45)))
        c = (np.array(((corners[0, 0] + corners[1, 0]) / 2, (corners[0, 1] + corners[1, 1]) / 2, 0)) @ rows) + (x, y, F + 0.36)
        box(Solid(school), c, (1.12, 0.82, 0.72), 'll_pal', degrees, solid=True, colour='iron', sides='')


class Solid:
    """Only the collision of a box."""

    def __init__(self, mesh):
        self.collide = mesh.collide


desk(-1.42, -0.98)
desk(-1.40, 0.28, 3)
desk(-1.51, 1.56, -3)
desk(1.46, -1.62, -7)
desk(1.42, 1.02, 2)
# One desk has been pushed over on its front.
desk(0.72, 0.36, 184, lean=74)
# Its collision: the space that the fallen desk takes, measured in the desk's own turned frame.
a_ = math.radians(74)
tipped = np.array([[1, 0, 0], [0, math.cos(a_), math.sin(a_)], [0, -math.sin(a_), math.cos(a_)]])
corners = np.array([(x, y, z) for x in (-0.56, 0.56) for y in (-0.38, 0.45) for z in (0.0, 0.80)])
corners = (corners - (0, -0.3, 0)) @ tipped + (0, -0.3, 0)
low, high = corners.min(0), corners.max(0)
low[2] = max(low[2], 0.0)
box(Solid(school), (low + high) / 2 @ turn(184) + (0.72, 0.36, F), high - low, 'll_pal', 184, solid=True, colour='iron', sides='')
# What the children left: a slate, two books.
box(school, (-1.62, -1.15, F + 0.728), (0.27, 0.20, 0.016), 'll_pal', 14, colour='slate')
box(school, (-1.62, -1.15, F + 0.7245), (0.30, 0.23, 0.012), 'll_wood', 14)
for at, a, colour in (((-1.22, 1.38, F + 0.74), -22, 'leather'), ((1.62, 0.86, F + 0.74), 35, 'blue')):
    box(school, at, (0.17, 0.23, 0.04), 'll_pal', a, colour=colour)
    box(school, (at[0] + 0.004, at[1], at[2]), (0.175, 0.205, 0.026), 'll_pal', a, colour='pages')

# The teacher's desk before the board, with a bell and a book.
for at, size in (((0.0, -2.42, F + 0.76), (1.25, 0.60, 0.045)), ((-0.56, -2.42, F + 0.37), (0.07, 0.52, 0.74)),
                 ((0.40, -2.42, F + 0.37), (0.36, 0.52, 0.74)), ((0.0, -2.17, F + 0.52), (1.06, 0.03, 0.42))):
    box(school, at, size, 'll_wood', cell=0.4)
for z in (0.20, 0.42, 0.62):
    box(school, (0.40, -2.685, F + z), (0.10, 0.018, 0.022), 'll_pal', colour='brass')
box(Solid(school), (0.0, -2.42, F + 0.39), (1.25, 0.60, 0.78), 'll_pal', solid=True, colour='iron', sides='')
disc(school, (-0.38, -2.40, F + 0.785), 0.065, 'brass', 8, 0.06)
disc(school, (-0.38, -2.40, F + 0.845), 0.035, 'brass', 8, 0.035)
box(school, (-0.38, -2.40, F + 0.93), (0.026, 0.026, 0.10), 'll_pal', colour='dark')
box(school, (0.18, -2.45, F + 0.81), (0.34, 0.25, 0.05), 'll_pal', -12, colour='leather')
box(school, (0.19, -2.45, F + 0.81), (0.35, 0.225, 0.034), 'll_pal', -12, colour='pages')
# Her chair lies on its back beside the desk.
for at, size in (((0.98, -2.80, F + 0.06), (0.40, 0.55, 0.05)), ((0.98, -2.49, F + 0.24), (0.40, 0.05, 0.40))):
    box(school, at, size, 'll_wood', 9)
for side in (-0.17, 0.17):
    box(school, (0.98 + side, -2.68, F + 0.24), (0.045, 0.045, 0.38), 'll_wood', 9)
    box(school, (0.98 + side, -2.98, F + 0.24), (0.045, 0.045, 0.38), 'll_wood', 9)

# The blackboard and the calendar.
BX0, BX1, BZ0, BZ1 = -1.18, 1.38, F + 0.95, F + 2.07


def flat_picture(m, q, facing, texture, cell=0.45):
    """A picture on a rectangle, q: bottom left, bottom right, top right, top left as someone sees it."""
    q = np.array(q, float)
    e1, e2 = q[1] - q[0], q[3] - q[0]
    m.face(q, facing, texture, lambda s: ((s - q[0]) @ e1 / (e1 @ e1), 1 - (s - q[0]) @ e2 / (e2 @ e2)), cell)


# Who looks to -y has +x on the left.
flat_picture(school, [(BX1, Y0 + 0.03, BZ0), (BX0, Y0 + 0.03, BZ0), (BX0, Y0 + 0.03, BZ1), (BX1, Y0 + 0.03, BZ1)], (0, 1, 0), 'll_board')
for at, size in ((((BX0 + BX1) / 2, Y0 + 0.028, BZ1 + 0.035), (BX1 - BX0 + 0.14, 0.055, 0.07)),
                 (((BX0 + BX1) / 2, Y0 + 0.05, BZ0 - 0.03), (BX1 - BX0 + 0.14, 0.10, 0.045)),
                 ((BX0 - 0.035, Y0 + 0.028, (BZ0 + BZ1) / 2), (0.07, 0.055, BZ1 - BZ0)), ((BX1 + 0.035, Y0 + 0.028, (BZ0 + BZ1) / 2), (0.07, 0.055, BZ1 - BZ0))):
    box(school, at, size, 'll_wood', cell=0.6)
for x in (-0.72, -0.55, 0.62):
    box(school, (x, Y0 + 0.065, BZ0 - 0.003), (0.075, 0.016, 0.014), 'll_pal', 12, colour='white')
flat_picture(school, [(-1.52, Y0 + 0.012, F + 1.14), (-1.86, Y0 + 0.012, F + 1.14), (-1.86, Y0 + 0.012, F + 1.63), (-1.52, Y0 + 0.012, F + 1.63)],
             (0, 1, 0), 'll_cal', 0)

# The stove in the corner, with its pipe up through the roof.
SX, SY = 1.58, -2.86
for k in range(8):
    a, b = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
    for z0, z1, r0, r1 in ((0.14, 0.30, 0.17, 0.27), (0.30, 0.62, 0.27, 0.27), (0.62, 0.80, 0.27, 0.19), (0.80, 2.80, 0.075, 0.075)):
        q = [(SX + math.cos(a) * r0, SY + math.sin(a) * r0, F + z0), (SX + math.cos(b) * r0, SY + math.sin(b) * r0, F + z0),
             (SX + math.cos(b) * r1, SY + math.sin(b) * r1, F + z1), (SX + math.cos(a) * r1, SY + math.sin(a) * r1, F + z1)]
        school.face(q, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), 'll_pal', swatch('rust' if z0 == 0.80 and k % 3 == 0 else 'iron'))
disc(school, (SX, SY, F + 0.80), 0.20, 'iron', 8, 0.025, 'rust')
for k in (1, 3, 5, 7):
    a = 2 * math.pi * k / 8
    box(school, (SX + math.cos(a) * 0.19, SY + math.sin(a) * 0.19, F + 0.08), (0.05, 0.05, 0.16), 'll_pal', colour='iron')
box(school, (SX - 0.265, SY + 0.02, F + 0.45), (0.03, 0.19, 0.17), 'll_pal', colour='dark')
box(Solid(school), (SX, SY, F + 0.42), (0.56, 0.56, 0.84), 'll_pal', solid=True, colour='iron', sides='')

# ---------------------------------------------------------------------------------------------------- the table for two
table = Mesh()
TX, TY = -0.33, 3.00          # the middle of the table, below the back window
TZ = F + 0.74
box(table, (TX, TY, TZ - 0.02), (0.82, 0.62, 0.035), 'll_wood', cell=0.25)
for dx in (-0.36, 0.36):
    for dy in (-0.26, 0.26):
        box(table, (TX + dx, TY + dy, F + 0.36), (0.05, 0.05, 0.72), 'll_wood')
# A clean white cloth, the only clean thing here.
box(table, (TX, TY, TZ + 0.002), (0.86, 0.66, 0.006), 'll_pal', cell=0.14, colour='cloth', sides='+z')
for way in (-1, 1):
    box(table, (TX + way * 0.43, TY, TZ - 0.03), (0.006, 0.66, 0.064), 'll_pal', colour='cloth', sides='-x +x')
    box(table, (TX, TY + way * 0.33, TZ - 0.03), (0.86, 0.006, 0.064), 'll_pal', colour='cloth', sides='-y +y')
for way in (-1, 1):
    x = TX + way * 0.24
    disc(table, (x, TY - 0.05, TZ + 0.008), 0.125, 'china', 12, 0.012, 'blue')
    disc(table, (x, TY - 0.05, TZ + 0.022), 0.075, 'china', 12, 0.001)
    disc(table, (x - way * 0.03, TY + 0.17, TZ + 0.008), 0.038, 'china', 8, 0.085, 'blue')
    disc(table, (x - way * 0.03, TY + 0.17, TZ + 0.094), 0.030, 'dark', 8, 0.001)
    box(table, (x - way * 0.155, TY - 0.05, TZ + 0.012), (0.018, 0.19, 0.006), 'll_pal', colour='tin')
    box(table, (x + way * 0.145, TY - 0.05, TZ + 0.012), (0.014, 0.19, 0.006), 'll_pal', colour='tin')
disc(table, (TX, TY + 0.02, TZ + 0.008), 0.055, 'tin', 10, 0.016)
FLAME = (np.array((255, 224, 150)), np.array((255, 224, 150)))
disc(table, (TX, TY + 0.02, TZ + 0.024), 0.017, 'wax', 8, 0.25, glow=(np.array((236, 226, 196)), np.array((255, 208, 140))))
box(table, (TX, TY + 0.02, TZ + 0.283), (0.005, 0.005, 0.02), 'll_pal', colour='dark')
tip = np.array((TX, TY + 0.02, TZ + 0.35))
ring = [np.array((TX + math.cos(k * math.pi / 2) * 0.014, TY + 0.02 + math.sin(k * math.pi / 2) * 0.014, TZ + 0.308)) for k in range(4)]
foot = np.array((TX, TY + 0.02, TZ + 0.286))
for k in range(4):
    for end, colour in ((tip, 'flame'), (foot, 'core')):
        middle = (ring[k] + ring[(k + 1) % 4] + end) / 3
        table.face([ring[k], ring[(k + 1) % 4], end], middle - (TX, TY + 0.02, TZ + 0.308), 'll_pal', swatch(colour), glow=FLAME)
CANDLE[:] = (TX, TY + 0.02, TZ + 0.31)
box(Solid(table), (TX, TY, F + 0.38), (0.86, 0.66, 0.76), 'll_pal', solid=True, colour='iron', sides='')


def chair(m, x, y, facing):
    """A plain chair. facing: the direction in which the one who sits looks."""
    rows = turn(facing)

    def part(at, size):
        box(m, np.array(at, float) @ rows + (x, y, F), size, 'll_wood', facing)
    part((0, 0, 0.45), (0.40, 0.40, 0.035))
    for dy in (-0.17, 0.17):
        part((0.17, dy, 0.22), (0.042, 0.042, 0.43))
        part((-0.175, dy, 0.47), (0.042, 0.042, 0.94))
    for z in (0.66, 0.86):
        part((-0.175, 0, z), (0.022, 0.32, 0.08))
    box(Solid(m), np.array((0, 0, 0.3)) @ rows + (x, y, F), (0.42, 0.42, 0.6), 'll_pal', facing, solid=True, colour='iron', sides='')


chair(table, TX - 0.66, TY - 0.05, 0)
chair(table, TX + 0.68, TY - 0.09, 186)

# ---------------------------------------------------------------------------------------------------- the old door
# It hangs on one hinge, swung into the room and against the wall, out of the way.
leaf = Mesh()
HINGE = np.array((X1 - 0.03, DOOR[0] - 0.06, F + 0.03))
direction, up = unit((-0.20, -1.0, -0.012)), unit((-0.03, 0.035, 1.0))
corners = [HINGE, HINGE + direction * 0.93, HINGE + direction * 0.93 + up * 2.04, HINGE + up * 2.04]
normal = unit(np.cross(up, direction))
normal = normal if normal[0] < 0 else -normal
for offset, facing in ((0.02, normal), (-0.02, -normal)):
    q = [c + normal * offset for c in corners]
    table_uv = dict(zip((0, 1, 2, 3), ((0, 1), (1, 1), (1, 0), (0, 0))))
    e1, e2 = q[1] - q[0], q[3] - q[0]
    leaf.face(q, facing, 'll_door', lambda s, q=q, e1=e1, e2=e2: ((s - q[0]) @ e1 / (e1 @ e1), 1 - (s - q[0]) @ e2 / (e2 @ e2)), 0.5)
    leaf.collide(q, both=True)
for a, b, out in ((1, 2, direction), (3, 2, up), (0, 1, -up)):
    leaf.face([corners[a] + normal * 0.02, corners[b] + normal * 0.02, corners[b] - normal * 0.02, corners[a] - normal * 0.02], out, 'll_beam',
              along(1, 2, 1.0))

# ---------------------------------------------------------------------------------------------------- sand
sand, outside = Mesh(), Mesh()


def noise(x, y):
    return 0.5 * math.sin(7.3 * x + 2.1 * y) * math.sin(3.7 * y - 1.9 * x) + 0.25 * math.sin(13.1 * x - 8.7 * y)


def drift(centre, turns, radius, deep, rings=6):
    """A heap of sand on the floor: highest at the centre, and thin at its ragged rim. turns: the directions from the centre, in degrees.
    radius(a): how far it reaches in the direction a, in radians."""
    cx, cy = centre
    spokes = []
    for t in turns:
        a = math.radians(t)
        r = radius(a)
        spoke = []
        for k in range(rings + 1):
            x = min(X1, max(X0, cx + math.cos(a) * r * k / rings))
            y = min(Y1, max(Y0, cy + math.sin(a) * r * k / rings))
            z = F + 0.006 + deep * (0.5 + 0.5 * math.cos(math.pi * (k / rings) ** 0.85)) * (1 + 0.14 * noise(x * 2.3, y * 2.3) * (k > 0))
            spoke.append(np.array((x, y, z)))
        spokes.append(spoke)
    for a, b in zip(spokes, spokes[1:]):
        for k in range(rings):
            for tri in ((a[k], a[k + 1], b[k + 1]), (a[k], b[k + 1], b[k])):
                n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                if np.linalg.norm(n) < 1e-6:
                    continue
                n = unit(n) * (1 if n[2] >= 0 else -1)
                sand.face(tri, (0, 0, 1), 'll_sand', along(0, 1, 0.8), shade=0.96 + 0.20 * float(n @ (0.45, -0.35, 0)) - 0.25 * (1 - n[2]))
                sand.solid.add_faces(np.array(tri), np.array([(0, 1, 2)] if np.cross(tri[1] - tri[0], tri[2] - tri[0])[2] >= 0 else [(0, 2, 1)]), 4)


def heap(cx, cy, deep, along_x, along_y):
    """A heap in a corner. along_x, along_y: how far it reaches along both walls."""
    start = {(True, True): 0, (False, True): 90, (False, False): 180, (True, False): 270}[(cx == X0, cy == Y0)]

    def radius(a):
        r = 1 / math.hypot(math.cos(a) / along_x, math.sin(a) / along_y)
        return r * (1 + 0.09 * noise(a * 1.3 + cx, cy - a))
    drift((cx, cy), np.linspace(start, start + 90, 15), radius, deep, 6)


heap(X0, Y1, 0.62, 1.00, 1.50)
heap(X1, Y1, 0.55, 1.15, 1.00)
heap(X0, Y0, 0.52, 1.00, 1.05)
heap(X1, Y0, 0.40, 0.75, 0.80)
# A tongue of sand that the wind has blown in through the door.
drift((X1, sum(DOOR) / 2), np.linspace(96, 264, 25), lambda a: (0.45 + 1.15 * abs(math.cos(a)) ** 5) * (1 + 0.3 * noise(a * 3, a)), 0.085, 4)
# Outside, the sand lies against the house up to the sill, over the broken step, so that one walks in.
RAMP_END = 4.45


def ramp(x, y):
    """The height over the ground in the frame of the building."""
    t = min(1.0, max(0.0, (RAMP_END - x) / (RAMP_END - 2.40)))
    wide = 0.62 + 0.55 * (1 - t)
    across = max(0.0, abs(y - sum(DOOR) / 2) - wide)
    z = 0.04 + (F - 0.04) * t - across * 0.75 + 0.015 * noise(x, y) * (1 - t)
    return z


xs = [2.26, 2.55, 2.90, 3.25, 3.60, 3.95, 4.20, RAMP_END]
ys = np.linspace(-2.0, 1.65, 22)
for x0, x1 in zip(xs, xs[1:]):
    for y0, y1 in zip(ys, ys[1:]):
        # Below the ground the sand is not seen, so that its rim is where it meets the ground.
        q = [np.array((x, y, max(-0.2, ramp(x, y)))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if max(v[2] for v in q) < 0.0:
            continue
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            outside.face(tri, (0, 0, 1), 'll_sand', along(0, 1, 0.3), glow=(np.array((144, 142, 141)), np.array((5, 5, 7))))
            outside.solid.add_faces(np.array(tri), np.array([(0, 1, 2)]), 4)

# ---------------------------------------------------------------------------------------------------- the building
# The painted door and windows go. Holes open in the tin of the roof.
parts = [q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('sw_cabwin01', 'sw_barndoor2')]) for q in B.parts]
for a, b, c, d_ in open_cells:
    parts = [cut.part(q, (a, c, 2.9), (b, d_, 5.2)) for q in parts]
solid = B.collision
for low, high in [((X0 - 0.012, Y0 - 0.012, F - 0.035), (X1 + 0.012, Y1 + 0.012, 2.98)),
                  ((X1 - 0.02, DOOR[0] - 0.02, F - 0.05), (2.34, DOOR[1] + 0.02, TOP + 0.03))] + \
        [(((plane - 0.3, h[0], h[2]) if axis == 0 else (h[0], plane - 0.3, h[2])),
          ((plane + 0.3, h[1], h[3]) if axis == 0 else (h[1], plane + 0.3, h[3]))) for axis, plane, h, _ in WINDOWS]:
    solid = cut.collision(solid, low, high)
def walls_of_roof():
    out = col.Collision('new', 0)
    for a, b in ((X0 - 0.3, 0.0), (0.0, X1 + 0.3)):
        q = np.array([(a, Y0 - 0.2, roof(a) + 0.09), (b, Y0 - 0.2, roof(b) + 0.09), (b, Y1 + 0.2, roof(b) + 0.09), (a, Y1 + 0.2, roof(a) + 0.09)])
        for t in ((0, 1, 2), (0, 2, 3)):
            out.add_faces(q, np.array([t[::-1]]), 4)  # faces up
            out.add_faces(q - (0, 0, 0.03), np.array([t]), 4)  # its underside, a little lower
    for y in (Y0 - 0.1, Y1 + 0.1):
        q = np.array([(X0 - 0.1, y, 2.98), (X1 + 0.1, y, 2.98), (0.0, y, RIDGE + 0.05)])
        out.add_faces(q, np.array([(0, 1, 2)]), 4)
        out.add_faces(q, np.array([(0, 2, 1)]), 4)
    return out


lid = walls_of_roof()
solid.add_faces(lid.v, lid.t, lid.mat)
ours = scene.Thing(B.name, B.archive, B.position, B.rows, parts, solid, B.number, B.quaternion)
p.model(ours, 'ar_school_house')
p.context[p.context.index(B)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (B.number, ours.number, *B.position))
assets.models()[ours.number] = (ours.name, ours.archive) + tuple(assets.models()[B.number][2:])
B = ours


def candle_glow(part):
    """The light of a lamp of the game, made small and yellow, at the flame. It does not show through walls."""
    bulb = dff.read(assets.files().get(assets.models()[2074][0] + '.dff'))
    source = next(q for q in bulb if dff.effects(q.extension))
    part.extension = cut._effects(source.extension)
    part.extension = dff.move_effects(part, lambda points: np.tile(CANDLE, (len(points), 1)))
    b = bytearray(part.extension)
    for o, kind in dff.effects(part.extension):
        if kind == 0:
            b[o + 20:o + 24] = bytes((255, 170, 70, 180))
            struct.pack_into('<fff', b, o + 24, 60.0, 4.5, 0.11)      # how far it shows, how far it lights, the size of the glow
            struct.pack_into('<f', b, o + 36, 1.2)                     # the spot on the ground
    part.extension = bytes(b)
    part.extension = dff.hide_glow_behind_walls(part)


shell_parts = shell.parts()
p.make([dff.merge(shell_parts)], (0, 0, 0), shell.solid, name='ar_school_room')
p.make([dff.merge(school.parts())], (0, 0, 0), school.solid, name='ar_school_desks')
table_part = dff.merge(table.parts())
candle_glow(table_part)
p.make([table_part], (0, 0, 0), table.solid, name='ar_school_table')
p.make([dff.merge(leaf.parts())], (0, 0, 0), leaf.solid, name='ar_school_door')
p.make([dff.merge(sand.parts())], (0, 0, 0), sand.solid, name='ar_school_sand')
drifted = p.make([dff.merge(outside.parts())], (0, 0, 0), outside.solid, name='ar_school_ramp')
drifted.outside, drifted.group = True, visible.Group.ALWAYS

# ---------------------------------------------------------------------------------------------------- what to find
# A tin box before the teacher's desk, over the broken boards. It is 2 m from every place outside.
CASH = (0.05, -1.62, F + 0.42)
AMOUNT = 1931
p.script('AR LastLessonFind', people.pickups(b'ARSCHL', tuple(p.world((0, 0, F + 1.0))[0]), cash=[(AMOUNT, tuple(p.world(CASH)[0]))]))

# ---------------------------------------------------------------------------------------------------- Open San Andreas
c = p.world(((X0 + X1) / 2, (Y0 + Y1) / 2, 0))[0]
half = abs(np.array(((X1 - X0) / 2, (Y1 - Y0) / 2, 0)))
angle = math.degrees(math.atan2(B.rows[0, 1], B.rows[0, 0]))
p.ini = '''[Indoor.LastLesson]
Box=%.2f,%.2f,%.2f, %.2f,%.2f,%.2f
Rotation=%.3f
Name=SVCUNT
Sky=12
Windows=1
''' % (c[0] - half[0], c[1] - half[1], B.position[2] + F - 0.2, c[0] + half[0], c[1] + half[1], B.position[2] + 4.4, angle % 360)

# ---------------------------------------------------------------------------------------------------- what must work
p.street = p.world((7.0, -0.2, 0.3))[0]
p.opening((X1, DOOR[0] - 0.04, F - 0.02), (2.24, DOOR[1] + 0.04, TOP + 0.04), 0)
for axis, plane, (s0, s1, z0, z1), inner in WINDOWS:
    a, b = sorted((inner, plane + (0.1 if plane > 0 else -0.1)))
    p.opening((a, s0, z0) if axis == 0 else (s0, a, z0), (b, s1, z1) if axis == 0 else (s1, b, z1), axis)
for x0, x1, y0, y1 in ROOF_HOLES:
    # A box that lies in the slope, around the hole.
    side, stretch = (1 if x0 + x1 > 0 else -1), math.hypot(1, SLOPE)
    middle = (x0 + x1) / 2
    slope = np.array(((1, 0, -SLOPE * side), (0, stretch, 0), (SLOPE * side, 0, 1))) / stretch
    half = (x1 - x0) / 2 * stretch + 0.11
    p.openings.append({'low': (-half, y0 - 0.11, -0.04), 'high': (half, y1 + 0.11, 0.02), 'axis': 2, 'rows': slope @ B.rows,
                       'origin': p.world((middle, 0, roof(middle)))[0]})
spot = lambda x, y: p.world((x, y, F + 0.2))[0]
p.goals = {'inside the door': spot(1.45, -0.2), 'before the board': spot(-0.9, -2.2), 'at the names': spot(-0.55, -0.3),
           'at the table': spot(-0.2, 2.25), 'the find': spot(0.05, -1.62)}
eye = lambda x, y: p.world((x, y, F + 1.6))[0]
EYES = [eye(*q) for q in ((1.55, -0.2), (0.1, -0.9), (-0.3, -1.9), (0.1, 1.4), (-0.3, 2.2), (-0.5, -0.2), (1.2, 2.2), (1.0, -2.1))]


# ---------------------------------------------------------------------------------------------------- pictures
def night_world(things):
    """The things as they look at night: their night colours, and the ground and rocks dark and blue."""
    out = []
    for t in things:
        parts = []
        for q in t.parts:
            night = q.night if q.night is not None else (None if q.day is None else np.array(q.day) * (0.20, 0.24, 0.36, 1))
            if night is not None:  # scene.view draws 0.35 + 0.91 * colour / 255, so we take that away
                night = (np.array(night, float) - (89, 89, 89, 0)) / (0.91, 0.91, 0.91, 1)
            parts.append(dff.Part(q.v, q.t, q.mat, q.materials, q.uv, q.normal, night, night, flags=q.flags))
        copy_ = scene.Thing(t.name, t.archive, t.position, t.rows, parts, t.collision, t.number)
        copy_.flags = getattr(t, 'flags', 0)
        out.append(copy_)
    return out


def shot(eye_, target, fov, size=(1600, 1000), night=False, cut_at=None, things=None):
    things = things or p.things()
    if night:
        things = night_world(things)
    kw = dict(size=size, fov=fov)
    if cut_at is not None:
        kw.update(cut=B.position[2] + cut_at, up=tuple(np.array((1, 0, 0)) @ B.rows))
    image, depth = scene.view(things, p.world(eye_)[0], p.world(target)[0], **kw)
    if night:
        image = np.where((depth > 1e8)[..., None], np.array((9, 13, 28), float), image)
    return Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))


VIEWS = {
    'door': ((1.75, -0.15, F + 1.62), (-1.0, 0.0, F + 0.75), 95),
    'board': ((0.25, 0.9, F + 1.75), (-0.1, -3.4, F + 0.85), 82),
    'table': ((0.55, 0.45, F + 1.65), (-0.45, 3.2, F + 0.65), 75),
    'names': ((1.3, 0.3, F + 1.55), (-2.1, 0.1, F + 1.15), 72),
    'front': ((0.0, -2.6, F + 1.85), (0.3, 1.5, F + 0.6), 92),
    'roof': ((-0.2, 2.4, F + 1.5), (0.1, -1.4, F + 2.6), 95),
    'outside': ((8.5, -4.5, 2.2), (0.0, 0.2, 1.9), 62),
    'window': ((-1.6, 6.6, 1.9), (-0.3, 3.2, 1.6), 48),
    'far': ((19.0, -9.0, 4.0), (0.0, 0.0, 2.0), 55),
    'above': ((0.0, -0.02, 12.0), (0.0, 0.0, 0.0), 40),
}


def picture(name, night=False, size=(1600, 1000)):
    eye_, target, fov = VIEWS[name]
    return shot(eye_, target, fov, size, night, cut_at=3.0 if name == 'above' else None)


def sheet(cells, path, cell=(533, 300), columns=3):
    out = Image.new('RGB', (cell[0] * columns, cell[1] * ((len(cells) + columns - 1) // columns)))
    for i, (name, night) in enumerate(cells):
        out.paste(picture(name, night, (cell[0] * 2, cell[1] * 2)).resize(cell, Image.LANCZOS), ((i % columns) * cell[0], (i // columns) * cell[1]))
    out.save(path)


if __name__ == '__main__':
    if 'views' in sys.argv:
        for name in [a for a in sys.argv[2:] if a in VIEWS] or VIEWS:
            for night in (False, True):
                picture(name, night).save(os.path.join(OUT, 'tmp', '%s_%s.png' % (name, 'night' if night else 'day')))
    elif 'sheet' in sys.argv:
        p.save()
        sheet((('outside', False), ('door', False), ('board', False), ('names', False), ('table', False), ('above', False),
               ('far', True), ('door', True), ('table', True)), os.path.join(OUT, 'progress.png'))
    else:
        p.explain('one-sided: a surface near', 'small ones at the jamb of the door and at a torn edge of the tin; drawn with and without backs they look the same')
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        for problem in problems:
            print(problem)
        if not problems:
            print('every check passed')
        print(p.save())
        print(p.ini)
