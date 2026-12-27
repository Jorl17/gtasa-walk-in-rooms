"""Tuff Nut Donuts in San Fierro, behind the door FDDONUT: a busy city doughnut shop with white and red tiles, a long glass
counter, a row of high stools at each window, booths, and behind it the bakery with a corner for the stock, and a restroom.

The building is 20 x 24 m and has two windows and a door, all in its east face. The shop is the strip behind that face. We close
off the rest of the building with walls, because nobody sees it from outside. Everything
in this file is in the frame of the building model, which has no turn: x runs east (towards the street), y north, z up.

The original room has one mod on it, Rusty Brown's Ring Donuts Overhaul (RBRD): it puts a seller behind the counter and sells
three meals. In our room the seller and the three meals of Rusty Brown come from the doughnut counter of Open San Andreas
(kit/donuts.py), which puts CJ 2.5 m in front of the seller. The original room also has a fire extinguisher behind the counter,
and we put one behind ours."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import donuts
import music
import pictures
import people as people_
import scene
import txd
from place import Place
import sets

p = Place('TuffNutDonuts', 'donuts_sfw', (-2767, 789), 19040)

FL = 0.21  # our floor. The pavement before the door is at 0.19.
CZ = FL + 3.55  # the ceiling. The heads of the windows are at 3.66, and the white band of the roof starts at 4.07.
X1 = 15.60  # the inner face of the front wall. The windows are 0.95 m deep in it, their glass at 15.75.
Y1 = 9.41  # the inner face of the north wall
FACADE, GLASS_AT = 16.70, 15.75
WINDOWS = ((-2.33, 0.20), (5.15, 7.67))  # y from, y to. Their sill and head:
SILL, HEAD = 1.33, 3.66
DOOR = (2.05, 3.47, 2.66)  # y from, y to and the top of the opening of the street door, 3 cm inside the door
WALL = 0.06  # half of an inner wall
SHOP_W, SHOP_S = 7.0, -7.0  # the walls of the shop to the bakery and to the closed part in the south
BK_X0, BK_Y0, BK_Y1 = 0.94, -6.6, 1.4  # the bakery, 6 x 8 m, behind the west wall of the shop
WC_X0, WC_X1, WC_Y0 = 12.5, 14.3, -9.2  # the restroom, 1.8 x 2.2 m, behind the south wall of the shop
ROOMS = ((SHOP_W, SHOP_S, X1, Y1), (BK_X0, BK_Y0, SHOP_W, BK_Y1), (WC_X0, WC_Y0, WC_X1, SHOP_S))  # x0, y0, x1, y1

# The counter, and where the shop script puts the seller and, 2.5 m in front of him, CJ.
COUNTER = (8.97, 9.95)
CASE_S, TILL_S, TILL_N, CASE_N = -4.3, 1.85, 3.70, 6.8
VENDOR = np.array((8.72, 2.80))
BUY = VENDOR + (2.5, 0.0)


def world(x, y, z):
    return p.world((x, y, z))[0]


def heading(dx, dy):
    """The heading of the game for a direction in the frame of the building."""
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# ---------------------------------------------------------------------------------------------------------------- textures
for name, archive in (('tile_test3', 'genintintfastd'), ('tile_test3red', 'genintintfastd'), ('ceiling_256', 'genintintfastd'),
                      ('cj_wood1', 'genintintfastd'), ('cj_chrome2', 'genintintfastd'), ('sw_door07', 'genintintfastd'),
                      ('donut2_rb', 'donut_tray'), ('donut3_rb', 'donut_tray'), ('bagel_rb', 'donut_tray'), ('btdeck256', 'donut_tray'),
                      ('cj_sheetmetal2', 'cj_ff_acc1'), ('newspaper1', 'cuntcuts')):
    p.texture(name, like=(archive, name))
sets.glass(p)  # clear glass, not the wavy one of the game
p.texture('tn_white', Image.new('RGB', (16, 16), (246, 246, 243)), plain=True)


def font(size, name='impact'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def centred(d, width, y, text, size, colour, name='impact', left=0):
    while d.textlength(text, font=font(size, name)) > width * 0.9:
        size -= 2
    d.text((left + (width - d.textlength(text, font=font(size, name))) / 2, y), text, font=font(size, name), fill=colour)


def paper(size, colour, seed, grain=4):
    noise = np.random.default_rng(seed).normal(0, grain, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.array(colour, float) + noise, 0, 255).astype(np.uint8))


# The menu over the back counter, with the three meals that the shop script sells, and their prices.
menu = paper((1024, 256), (52, 34, 26), 1)
d = ImageDraw.Draw(menu)
d.rectangle((8, 8, 1015, 247), outline=(230, 190, 90), width=5)
for i, (title, price, note) in enumerate((('COFFEE & MUFFIN', '$2', 'the small tray'), ('COFFEE & DONUT', '$5', 'the usual'),
                                          ('DONUT SAMPLER', '$10', 'the whole tray'))):
    left = 20 + 328 * i
    centred(d, 328, 34, title, 58, (246, 232, 196), left=left)
    centred(d, 328, 104, price, 92, (240, 180, 60), left=left)
    centred(d, 328, 196, note, 42, (232, 222, 200), 'arialbd', left)
p.texture('tn_menu', menu)
sign = paper((1024, 256), (232, 222, 196), 2)
d = ImageDraw.Draw(sign)
d.rectangle((10, 10, 1013, 245), outline=(150, 40, 30), width=10)
centred(d, 1024, 22, 'TUFF NUT DONUTS', 130, (150, 40, 30))
centred(d, 1024, 178, 'BAKED HERE ALL NIGHT', 46, (70, 56, 40), 'arialbd')
p.texture('tn_sign', sign)
# The top of a stool: red vinyl with a light spot and a dark, stitched rim.
away = np.hypot(*(np.mgrid[0:64, 0:64] - 31.5)) / 32
vinyl = np.array((196, 44, 36)) * np.clip(1.12 - 0.55 * away ** 3, 0, 1)[..., None] + 46 * np.exp(-((away / 0.35) ** 2))[..., None]
vinyl[(away > 0.74) & (away < 0.8)] *= 0.6
p.texture('tn_seat', Image.fromarray(np.clip(vinyl, 0, 255).astype(np.uint8)))

# The label of a tin, three times around it, between two metal rims. The colour of the tin tints it.
label = Image.new('RGB', (256, 128), (255, 255, 255))
d = ImageDraw.Draw(label)
for y in (0, 114):
    d.rectangle((0, y, 256, y + 13), fill=(160, 164, 170))
for x in (0, 85, 170):
    d.rectangle((x + 5, 32, x + 80, 96), fill=(250, 246, 232), outline=(70, 50, 40), width=3)
    centred(d, 75, 46, 'SUGAR', 30, (110, 40, 30), left=x + 5)
p.texture('tn_tin', label)

sack_name = Image.new('RGB', (128, 64), (236, 226, 200))
d = ImageDraw.Draw(sack_name)
d.rectangle((3, 3, 124, 60), outline=(150, 40, 30), width=4)
centred(d, 128, 14, 'FLOUR', 34, (150, 40, 30))
p.texture('tn_flour', sack_name)

# The lid of a doughnut box.
lid = paper((256, 128), (240, 214, 214), 11)
d = ImageDraw.Draw(lid)
d.rectangle((0, 40, 255, 92), fill=(170, 46, 38))
centred(d, 256, 46, 'TUFF NUT', 40, (246, 232, 196))
p.texture('tn_box', lid)
# The one joke: a note by hand on the till, for the regulars in blue.
note = paper((256, 256), (240, 236, 220), 3)
d = ImageDraw.Draw(note)
for i, text in enumerate(('Officers:', 'the last box', 'is NOT', 'evidence.')):
    centred(d, 256, 36 + 50 * i, text, 40, (28, 44, 100), 'segoepr')
d.rectangle((94, 0, 162, 22), fill=(200, 190, 150))
p.texture('tn_note', note)
for name, text, colour in (('tn_wc', 'RESTROOM', (40, 70, 120)), ('tn_staff', 'STAFF ONLY', (140, 36, 30))):
    plate = paper((256, 64), (228, 228, 222), 5)
    centred(ImageDraw.Draw(plate), 256, 12, text, 36, colour, 'arialbd')
    p.texture(name, plate)
clock = paper((128, 128), (236, 234, 226), 6, 2)
d = ImageDraw.Draw(clock)
d.ellipse((4, 4, 123, 123), outline=(40, 40, 40), width=7)
for k in range(12):
    a = math.radians(30 * k)
    d.line((64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 53 * math.sin(a), 64 - 53 * math.cos(a)), fill=(40, 40, 40), width=3)
d.line((64, 64, 64, 30), fill=(20, 20, 20), width=5)
d.line((64, 64, 86, 76), fill=(20, 20, 20), width=6)
p.texture('tn_clock', clock)

# Two posters with a doughnut of the game on them, and two photos of the city.
def doughnut_picture(name):
    b = txd.image('donut_tray', name, 256)
    a = np.asarray(b.convert('RGB') if isinstance(b, Image.Image) else Image.fromarray(np.asarray(b).astype(np.uint8)).convert('RGB'))
    mask = Image.new('L', (256, 256), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((10, 10, 245, 245), fill=255)
    d.ellipse((104, 104, 152, 152), fill=0)
    return Image.fromarray(a), mask


for name, ring, top, bottom, ground, ink in (('tn_poster1', 'donut3_rb', 'FRESH', 'ALL NIGHT', (236, 190, 70), (110, 30, 24)),
                                             ('tn_poster2', 'donut2_rb', 'A DOZEN', 'FOR THE ROAD', (170, 46, 38), (246, 232, 196))):
    poster = paper((256, 320), ground, 8)
    d = ImageDraw.Draw(poster)
    centred(d, 256, 6, top, 54, ink)
    centred(d, 256, 268, bottom, 40, ink)
    picture, mask = doughnut_picture(ring)
    poster.paste(picture.resize((190, 190)), (33, 74), mask.resize((190, 190)))
    p.texture(name, poster.resize((256, 256)))
PHOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, 'photos')
for name, eye_, target in (('tn_photo1', (-2400, 560, 90), (-2660, 790, 60)), ('tn_photo2', (-2600, 1210, 75), (-2680, 1450, 45))):
    path = os.path.join(PHOTOS, name + '.png')
    if not os.path.exists(path):
        os.makedirs(PHOTOS, exist_ok=True)
        pictures.photo(eye_, target, (512, 384), radius=420, lod=True).save(path)
    frame = Image.new('RGB', (512, 384), (240, 236, 224))
    frame.paste(Image.open(path).convert('RGB').resize((476, 348), Image.LANCZOS), (18, 18))
    p.texture(name, frame.resize((512, 512), Image.LANCZOS))
for name, text, colour in (('tn_cold', 'COLD DRINKS', (34, 66, 130)),):
    plate = paper((256, 64), (232, 232, 226), 9)
    centred(ImageDraw.Draw(plate), 256, 8, text, 42, colour)
    p.texture(name, plate)

# ---------------------------------------------------------------------------------------------------------------- meshes
LAMPS = [(x, y) for x in (9.0, 13.0) for y in (-4.6, -1.0, 2.8, 6.8)] + [(x, y) for x in (2.6, 5.3) for y in (-4.4, -0.9)] + \
        [(13.4, -8.1)]


def lamp_light(q):
    d = min(math.hypot((q[0] - x), (q[1] - y)) for x, y in LAMPS)
    height = (q[2] - FL) / (CZ - FL)
    return 0.80 + 0.20 * math.exp(-(d / 2.4) ** 2) - 0.10 * max(0.0, 0.35 - height)


class Mesh:
    """One model of ours from flat faces. Faces with `solid` and the boxes of stop() are its collision."""

    def __init__(self):
        self.v, self.t, self.mat, self.uv, self.normal, self.light = [], [], [], [], [], []
        self.textures, self.boxes, self.solid_v, self.solid_t = [], [], [], []

    def face(self, points, normal, texture, colour=(255, 255, 255), tile=1.0, fit=False, uv=None, solid=False, light=1.0, glow=False):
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
        elif turned:
            uv = np.asarray(uv, float)[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        start, m = len(self.v), self.textures.index(texture)
        side = 1.0 if n[2] > 0.7 else 0.8 if n[2] < -0.7 else 0.96 if abs(n[0]) > 0.7 else 0.9
        for c, t in zip(q, uv):
            self.v.append(c)
            self.uv.append(t)
            self.normal.append(n)
            self.light.append(np.asarray(colour, float) / 255 * (1.25 if glow else lamp_light(c) * side * light))
        for k in range(1, len(q) - 1):
            self.t.append((start, start + k, start + k + 1))
            self.mat.append(m)
        if solid:
            for k in range(1, len(q) - 1):
                self.solid_t.append([len(self.solid_v) + i for i in range(3)])
                self.solid_v += [q[0], q[k], q[k + 1]]

    def stop(self, low, high):
        self.boxes.append((*map(float, low), *map(float, high), 0, 0, 187, 0))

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

    def rod(self, start, end, radius, texture='cj_chrome2', sides=5, end_radius=None, caps=False, **kw):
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
        if caps:
            for centre, r, n in ((a, radius, -axis), (b, far, axis)):
                self.face([centre + u * r for u in ring[:-1]], n, texture, fit=True, **kw)

    def doughnut(self, at, kind, size=0.078, sides=6):
        """A ring with a raised middle, with the picture of a doughnut of the game on it, seen from above."""
        texture, colour = DOUGHNUTS[kind]
        centre = np.asarray(at, float)
        rings = ((size * 0.36, 0.012, 0.12), (size * 0.68, 0.036, 0.29), (size, 0.004, 0.46))  # radius, height, radius in the picture
        points = [[(centre + (r * math.cos(a), r * math.sin(a), h), (0.5 + u * math.cos(a), 0.5 - u * math.sin(a)))
                   for r, h, u in rings] for a in np.arange(sides) * 2 * math.pi / sides]
        for i in range(sides):
            a, b = points[i], points[(i + 1) % sides]
            out = np.array((math.cos((i + 0.5) * 2 * math.pi / sides), math.sin((i + 0.5) * 2 * math.pi / sides), 0))
            for k, lean in ((0, -0.7), (1, 0.7)):
                quad = [a[k], a[k + 1], b[k + 1], b[k]]
                self.face([q for q, _ in quad], out * lean + (0, 0, 1), texture, colour, uv=[t for _, t in quad], light=1.12)

    def make(self):
        light = np.array(self.light)
        alpha = np.full((len(light), 1), 255)
        day, night = (np.hstack([np.clip(light * k, 0, 255), alpha]).astype(np.uint8) for k in (196, 168))
        part = dff.Part(np.array(self.v), self.t, self.mat, [dff.material(n) for n in self.textures], np.array(self.uv),
                        np.array(self.normal), day, night)
        c = col.Collision('new', 0)
        c.boxes = self.boxes
        if self.solid_t:
            c.add_faces(np.array(self.solid_v), np.array(self.solid_t), 0)
        return p.make([part], (0, 0, 0), c)


DOUGHNUTS = {'glazed': ('bagel_rb', (255, 255, 255)), 'chocolate': ('donut3_rb', (255, 255, 255)),
             'sugar': ('donut2_rb', (255, 255, 255)), 'pink': ('donut2_rb', (255, 150, 172)),
             'lemon': ('donut2_rb', (255, 226, 105)), 'mocha': ('donut3_rb', (230, 190, 170)),
             'berry': ('donut2_rb', (175, 140, 235))}
WHITE, RED, CREAM, STEEL = (255, 255, 255), (214, 62, 48), (244, 232, 205), (205, 210, 214)


def cuts(a, b, step):
    n = max(1, int(math.ceil((b - a) / step - 1e-6)))
    return np.linspace(a, b, n + 1)


# ---------------------------------------------------------------------------------------------------------------- the shell
shell = Mesh()
DADO, TILES = FL + 1.05, FL + 2.45


def wall(axis, at, a, b, facing, holes=(), low=FL, high=CZ, red=True):
    """A side of a wall in the plane axis = at, from a to b along the other axis, with openings (from, to, bottom, top). Red tiles
    below, white tiles above, and paint under the ceiling. facing: 1 or -1 along the axis."""
    bands = [(FL, DADO, 'tile_test3red' if red else 'tile_test3', WHITE, 0.5), (DADO, DADO + 0.08, 'cj_wood1', WHITE, 0.5),
             (DADO + 0.08, TILES, 'tile_test3', WHITE, 0.6), (TILES, CZ, 'tn_white', CREAM, 1.0)]
    normal = np.zeros(3)
    normal[axis] = facing
    along = sorted({a, b, *(v for h in holes for v in h[:2] if a < v < b), *cuts(a, b, 4.0)})
    for z0, z1, texture, colour, tile in bands:
        heights = sorted({max(z0, low), min(z1, high), *(v for h in holes for v in h[2:] if max(z0, low) < v < min(z1, high))})
        for s0, s1 in zip(along, along[1:]):
            for h0, h1 in zip(heights, heights[1:]):
                if h1 - h0 < 0.01 or any(q[0] < (s0 + s1) / 2 < q[1] and q[2] < (h0 + h1) / 2 < q[3] for q in holes):
                    continue
                c = np.zeros((4, 3))
                c[:, axis] = at
                c[:, 1 - axis] = [s0, s1, s1, s0]
                c[:, 2] = [h0, h0, h1, h1]
                shell.face(c, normal, texture, colour, tile, solid=True)


def partition(axis, at, a, b, doors=(), sides=(True, True), lintel=FL + 2.07):
    """An inner wall 12 cm thick in the plane axis = at, from a to b, with doorways (from, to). sides: red tiles below on the side
    towards minus and towards plus."""
    holes = [(q0, q1, FL, lintel) for q0, q1 in doors]
    wall(axis, at - WALL, a, b, -1, holes, red=sides[0])
    wall(axis, at + WALL, a, b, 1, holes, red=sides[1])
    for q0, q1 in doors:  # the insides of the doorway
        for q, facing in ((q0, 1), (q1, -1)):
            low, high = np.array((at - WALL, q, FL)), np.array((at + WALL, q, lintel))
            if axis == 1:
                low, high = low[[1, 0, 2]], high[[1, 0, 2]]
            c = np.array((low, (high[0], high[1], low[2]), high, (low[0], low[1], high[2])))
            n = np.zeros(3)
            n[1 - axis] = facing
            shell.face(c, n, 'cj_wood1', tile=0.5, solid=True)
        c = np.array([(at - WALL, q0, lintel), (at + WALL, q0, lintel), (at + WALL, q1, lintel), (at - WALL, q1, lintel)])
        shell.face(c if axis == 0 else c[:, [1, 0, 2]], (0, 0, -1), 'cj_wood1', tile=0.5, solid=True)


# The doorways: the hole of a door of kit/doors.py is 0.89 m, the hinge 3 cm before it.
KITCHEN_HOLE = (-6.02, -5.13)
WC_HOLE = (13.00, 13.89)

FRONT_HOLES = [(a, b, SILL, HEAD) for a, b in WINDOWS] + [(DOOR[0], DOOR[1], FL, DOOR[2])]
# The shop. Behind its west wall north of the bakery, and behind its south wall beside the restroom, there is no room.
wall(0, X1, SHOP_S, Y1, -1, FRONT_HOLES)
wall(1, Y1, SHOP_W + WALL, X1, -1)
partition(0, SHOP_W, SHOP_S, BK_Y1, [KITCHEN_HOLE], sides=(False, True))
wall(0, SHOP_W + WALL, BK_Y1, Y1, 1)
wall(1, SHOP_S + WALL, SHOP_W + WALL, WC_X0, 1)
partition(1, SHOP_S, WC_X0, WC_X1, [WC_HOLE], sides=(False, True))
wall(1, SHOP_S + WALL, WC_X1, X1, 1)
# The bakery.
wall(0, BK_X0, BK_Y0, BK_Y1, 1, red=False)
wall(1, BK_Y0, BK_X0, SHOP_W - WALL, 1, red=False)
wall(1, BK_Y1, BK_X0, SHOP_W - WALL, -1, red=False)
# The restroom.
wall(0, WC_X0, WC_Y0, SHOP_S - WALL, 1, red=False)
wall(0, WC_X1, WC_Y0, SHOP_S - WALL, -1, red=False)
wall(1, WC_Y0, WC_X0, WC_X1, 1, red=False)

# The window reveals and the door frame between the inner face and the glass.
for a, b in WINDOWS:
    for points, n in (([(X1, a, SILL), (GLASS_AT, a, SILL), (GLASS_AT, a, HEAD), (X1, a, HEAD)], (0, 1, 0)),
                      ([(X1, b, SILL), (GLASS_AT, b, SILL), (GLASS_AT, b, HEAD), (X1, b, HEAD)], (0, -1, 0)),
                      ([(X1, a, HEAD), (GLASS_AT, a, HEAD), (GLASS_AT, b, HEAD), (X1, b, HEAD)], (0, 0, -1))):
        shell.face(points, n, 'tn_white', CREAM, solid=True)
    shell.face([(X1, a, SILL), (GLASS_AT, a, SILL), (GLASS_AT, b, SILL), (X1, b, SILL)], (0, 0, 1), 'cj_wood1', solid=True)
for y, n in ((DOOR[0], 1), (DOOR[1], -1)):
    shell.face([(X1, y, FL), (GLASS_AT, y, FL), (GLASS_AT, y, DOOR[2]), (X1, y, DOOR[2])], (0, n, 0), 'tn_white', (196, 198, 200), solid=True)
shell.face([(X1, DOOR[0], DOOR[2]), (GLASS_AT, DOOR[0], DOOR[2]), (GLASS_AT, DOOR[1], DOOR[2]), (X1, DOOR[1], DOOR[2])], (0, 0, -1),
           'tn_white', (196, 198, 200), solid=True)

# Floor and ceiling in squares of about 3 m, so that the light of the lamps shows.
for rx0, ry0, rx1, ry1 in ROOMS:
    public = rx0 == SHOP_W
    xs, ys = cuts(rx0, rx1, 2.9), cuts(ry0, ry1, 3.0)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            floor = [(x0, y0, FL), (x1, y0, FL), (x1, y1, FL), (x0, y1, FL)]
            shell.face(floor, (0, 0, 1), 'tile_test3', (255, 255, 255) if public else (196, 190, 182), 0.8, solid=True)
            shell.face([(x, y, CZ) for x, y, _ in floor], (0, 0, -1), 'ceiling_256', tile=1.2, solid=True)
# The floor under the door, out to the pavement.
shell.face([(X1, DOOR[0], FL), (FACADE, DOOR[0], FL), (FACADE, DOOR[1], FL), (X1, DOOR[1], FL)], (0, 0, 1), 'cj_sheetmetal2',
           tile=0.6, solid=True)
# Bands of red tiles in the floor of the shop, along the counter and inside the door.
for x0, y0, x1, y1 in ((10.05, -6.9, 10.3, Y1 - 0.1), (12.9, DOOR[0] - 0.1, X1 - 0.02, DOOR[0] + 0.02), (12.9, DOOR[1] - 0.02, X1 - 0.02, DOOR[1] + 0.1)):
    shell.face([(x0, y0, FL + 0.004), (x1, y0, FL + 0.004), (x1, y1, FL + 0.004), (x0, y1, FL + 0.004)], (0, 0, 1), 'tile_test3red', tile=0.5)
shell_name = shell.make().name

lamps = Mesh()
for x, y in LAMPS:
    lamps.box((x - 0.6, y - 0.3, CZ - 0.05), (x + 0.6, y + 0.3, CZ), 'cj_chrome2', skip='Zz', tile=0.6)
    lamps.face([(x - 0.6, y - 0.3, CZ - 0.05), (x + 0.6, y - 0.3, CZ - 0.05), (x + 0.6, y + 0.3, CZ - 0.05), (x - 0.6, y + 0.3, CZ - 0.05)],
               (0, 0, -1), 'tn_white', (255, 250, 228), glow=True)

# ---------------------------------------------------------------------------------------------------------------- the windows
frames, glass = Mesh(), Mesh()
for a, b in WINDOWS:
    for y, wide in ((a, 0.07), (b - 0.07, 0.07), ((a + b) / 2 - 0.035, 0.07)):
        frames.box((GLASS_AT - 0.06, y, SILL), (GLASS_AT + 0.02, y + wide, HEAD), 'cj_chrome2', tile=0.5)
    for z in (SILL, HEAD - 0.07):
        frames.box((GLASS_AT - 0.06, a + 0.07, z), (GLASS_AT + 0.02, b - 0.07, z + 0.07), 'cj_chrome2', skip='yY', tile=0.5)
    for n in (1, -1):
        glass.face([(GLASS_AT, a, SILL), (GLASS_AT, b, SILL), (GLASS_AT, b, HEAD), (GLASS_AT, a, HEAD)], (n, 0, 0), 'a51_glass',
                   (200, 214, 218), uv=[(0.02, 0.02), (0.14, 0.02), (0.14, 0.14), (0.02, 0.14)], solid=n < 0)
    # The narrow counter at the window, with the stools before it, and its two legs.
    frames.box((14.98, a - 0.12, FL + 1.04), (X1, b + 0.12, FL + 1.09), 'cj_wood1', tile=0.8, stop=True)
    for y in (a + 0.15, b - 0.15):
        frames.rod((15.3, y, FL), (15.3, y, FL + 1.04), 0.025)
    frames.rod((15.02, a - 0.1, FL + 0.25), (15.02, b + 0.1, FL + 0.25), 0.02)

# ---------------------------------------------------------------------------------------------------------------- the counter
counter, case = Mesh(), Mesh()
CX0, CX1 = COUNTER
BASE, SHELF, TOP = FL + 0.52, FL + 0.82, FL + 1.16
for a, b in ((CASE_S, TILL_S), (TILL_N, CASE_N)):
    counter.box((CX0, a, FL), (CX1, b, BASE), 'tile_test3red', skip='zZ', tile=0.5)
    counter.box((CX0 - 0.02, a, BASE), (CX1 + 0.02, b, BASE + 0.035), 'cj_chrome2', skip='z', tile=0.5)
    counter.box((CX0, a, BASE + 0.035), (CX0 + 0.04, b, TOP - 0.03), 'cj_chrome2', skip='zZx' if False else 'z', tile=0.6)
    counter.box((CX0 + 0.04, a + 0.02, SHELF - 0.015), (CX1 - 0.05, b - 0.02, SHELF), 'tn_white', tile=0.6)
    counter.box((CX0 + 0.04, a + 0.02, BASE + 0.035), (CX1 - 0.05, b - 0.02, BASE + 0.038), 'tn_white', skip='zxXyY', tile=0.6)
    for y in (a, b - 0.03):
        counter.box((CX1 - 0.04, y, BASE), (CX1, y + 0.03, TOP), 'cj_chrome2', tile=0.5)
    counter.box((CX0, a, TOP - 0.03), (CX0 + 0.06, b, TOP), 'cj_chrome2', tile=0.5)
    counter.box((CX1 - 0.06, a, TOP - 0.03), (CX1, b, TOP), 'cj_chrome2', tile=0.5)
    for points, n in (([(CX1, a, BASE + 0.035), (CX1, b, BASE + 0.035), (CX1, b, TOP - 0.02), (CX1, a, TOP - 0.02)], (1, 0, 0)),
                      ([(CX0, a, TOP - 0.01), (CX1, a, TOP - 0.01), (CX1, b, TOP - 0.01), (CX0, b, TOP - 0.01)], (0, 0, 1)),
                      ([(CX0, a, BASE), (CX1, a, BASE), (CX1, a, TOP), (CX0, a, TOP)], (0, -1, 0)),
                      ([(CX0, b, BASE), (CX1, b, BASE), (CX1, b, TOP), (CX0, b, TOP)], (0, 1, 0))):
        case.face(points, n, 'a51_glass', (206, 222, 226), uv=[(0.02, 0.02), (0.1, 0.02), (0.1, 0.1), (0.02, 0.1)])
    counter.stop((CX0, a, FL), (CX1, b, TOP))
# Three rows of doughnuts in trays, a kind in each tray.
rng = np.random.default_rng(7)
for row, (x, z, order) in enumerate(((9.73, SHELF, ('chocolate', 'pink', 'glazed', 'berry', 'sugar', 'lemon', 'mocha')),
                                     (9.40, SHELF, ('sugar', 'mocha', 'lemon', 'chocolate', 'glazed', 'pink', 'berry')),
                                     (9.66, BASE + 0.035, ('glazed', 'sugar', 'chocolate', 'lemon', 'pink', 'mocha', 'berry')))):
    k = row
    for a, b in ((CASE_S, TILL_S), (TILL_N, CASE_N)):
        for y0, y1 in zip(cuts(a + 0.05, b - 0.05, 0.9), cuts(a + 0.05, b - 0.05, 0.9)[1:]):
            counter.box((x - 0.13, y0 + 0.03, z), (x + 0.13, y1 - 0.03, z + 0.012), 'cj_chrome2', skip='z', colour=(255, 255, 255), tile=0.6)
            for y in np.arange(y0 + 0.15, y1 - 0.08, 0.29):
                counter.doughnut((x + rng.uniform(-0.012, 0.012), y + rng.uniform(-0.012, 0.012), z + 0.012), order[k % len(order)], sides=8)
            k += 1
# The part with the till, where CJ buys.
counter.box((CX0, TILL_S, FL), (CX1, TILL_N, FL + 1.0), 'tile_test3red', skip='zZ', tile=0.5)
counter.box((CX0 - 0.04, TILL_S, FL + 1.0), (CX1 + 0.05, TILL_N, FL + 1.05), 'cj_wood1', tile=0.8)
counter.stop((CX0, TILL_S, FL), (CX1, TILL_N, FL + 1.05))
counter.rod((CX1 + 0.09, CASE_S, FL + 0.18), (CX1 + 0.09, CASE_N, FL + 0.18), 0.022)
# The note on the front of the till counter.
counter.face([(CX1 + 0.003, 1.93, FL + 0.62), (CX1 + 0.003, 2.19, FL + 0.62), (CX1 + 0.003, 2.19, FL + 0.9), (CX1 + 0.003, 1.93, FL + 0.9)],
             (1, 0, 0), 'tn_note', fit=True)

# The back counter with the coffee machines, and on the wall the racks of fresh trays, the sign and the menu.
BX = SHOP_W + WALL  # the wall behind it
counter.box((BX, -3.6, FL), (BX + 0.5, 6.6, FL + 0.9), 'cj_sheetmetal2', skip='zZx', tile=0.9)
counter.box((BX, -3.62, FL + 0.9), (BX + 0.54, 6.62, FL + 0.95), 'cj_wood1', skip='x', tile=0.8)
counter.stop((BX, -3.6, FL), (BX + 0.52, 6.6, FL + 0.95))
for k, (a, b) in enumerate(((-3.4, -1.0), (4.0, 6.4))):
    for z in (FL + 1.4, FL + 1.85):
        counter.box((BX, a, z), (BX + 0.36, b, z + 0.035), 'cj_wood1', skip='x', tile=0.6)
        for i, y in enumerate(np.arange(a + 0.14, b - 0.1, 0.3)):
            counter.doughnut((BX + 0.22, y, z + 0.035), list(DOUGHNUTS)[(int(i / 2) + 3 * k + int(z * 5)) % 7], size=0.105, sides=5)


def flat(mesh, x, facing, y, z, wide, high, texture, lift=0.012, colour=WHITE):
    """A picture on a wall that runs along y. (x, y) is on the wall, z the middle. facing: 1 or -1."""
    q = x + facing * lift
    mesh.face([(q, y - wide / 2, z - high / 2), (q, y + wide / 2, z - high / 2), (q, y + wide / 2, z + high / 2), (q, y - wide / 2, z + high / 2)],
              (facing, 0, 0), texture, colour, fit=True)


flat(counter, BX, 1, 1.55, FL + 2.78, 3.4, 0.85, 'tn_menu')
flat(counter, BX, 1, 5.4, FL + 2.62, 2.4, 0.6, 'tn_sign')
flat(counter, BX, 1, -2.2, FL + 2.72, 0.5, 0.5, 'tn_clock', 0.03)
flat(counter, BX, 1, -4.6, FL + 2.35, 0.6, 0.15, 'tn_staff')
# Two aprons on hooks between the door to the bakery and the back counter, each with its neck strap, bib, skirt and pocket.
for y, colour in ((-4.68, (235, 232, 222)), (-4.0, (170, 46, 38))):
    hook = (BX + 0.06, y, FL + 1.86)
    counter.rod((BX, y, FL + 1.86), hook, 0.015, sides=4)
    for side in (-1, 1):
        counter.rod(hook, (BX + 0.05, y + side * 0.11, FL + 1.55), 0.01, 'tn_white', sides=4, colour=colour)
    for lift, top, bottom, above, below, shade in ((0.05, 1.56, 1.22, 0.12, 0.14, 1.0), (0.05, 1.22, 0.62, 0.24, 0.29, 1.0),
                                                   (0.056, 1.02, 0.84, 0.15, 0.15, 0.82), (0.056, 1.25, 1.2, 0.27, 0.27, 0.7)):
        counter.face([(BX + lift, y - above, FL + top), (BX + lift, y + above, FL + top), (BX + lift, y + below, FL + bottom),
                      (BX + lift, y - below, FL + bottom)], (1, 0, 0), 'tn_white', tuple(int(c * shade) for c in colour))
# The wall of empty boxes, north of the back counter.
for y in (6.74, 8.62):
    counter.box((BX, y, FL), (BX + 0.4, y + 0.03, FL + 2.45), 'cj_wood1', skip='xz', tile=0.6)
for k, z in enumerate((0.05, 0.53, 1.01, 1.49, 1.97)):
    counter.box((BX, 6.77, FL + z), (BX + 0.4, 8.62, FL + z + 0.03), 'cj_wood1', skip='x', tile=0.6)
    for i, y in enumerate(np.arange(6.8, 8.3, 0.46)):
        for n in range(2 + (i * 3 + k) % 3):
            low = FL + z + 0.03 + 0.1 * n
            counter.box((BX + 0.04, y, low), (BX + 0.37, y + 0.42, low + 0.095), 'tn_white', skip='xzX', colour=(244, 224, 224))
            counter.face([(BX + 0.37, y, low), (BX + 0.37, y + 0.42, low), (BX + 0.37, y + 0.42, low + 0.095), (BX + 0.37, y, low + 0.095)],
                         (1, 0, 0), 'tn_box', fit=True)
counter.stop((BX, 6.74, FL), (BX + 0.4, 8.65, FL + 2.45))
# The mat inside the door.
counter.face([(14.4, 2.16, FL + 0.008), (15.55, 2.16, FL + 0.008), (15.55, 3.36, FL + 0.008), (14.4, 3.36, FL + 0.008)], (0, 0, 1),
             'cj_sheetmetal2', (78, 66, 56), 0.4)
# The rack with the newspapers, south of the door.
for y in (0.75, 1.62):
    counter.box((15.24, y, FL), (15.56, y + 0.03, FL + 1.1), 'cj_chrome2', skip='z', tile=0.5)
for z in (0.12, 0.45, 0.78):
    counter.box((15.24, 0.78, FL + z), (15.56, 1.62, FL + z + 0.02), 'cj_chrome2', tile=0.5)
    for y in (0.81, 1.22):
        counter.face([(15.26, y, FL + z + 0.04), (15.26, y + 0.37, FL + z + 0.04), (15.5, y + 0.37, FL + z + 0.29),
                      (15.5, y, FL + z + 0.29)], (-0.72, 0, 0.7), 'newspaper1', fit=True)
counter.stop((15.24, 0.75, FL), (15.58, 1.65, FL + 1.1))
# The bin by the north window.
counter.rod((15.3, 4.15, FL), (15.3, 4.15, FL + 0.86), 0.22, 'cj_sheetmetal2', 8, colour=(84, 124, 98))
counter.rod((15.3, 4.15, FL + 0.86), (15.3, 4.15, FL + 0.96), 0.235, 'cj_chrome2', 8, end_radius=0.1, caps=True)
counter.stop((15.08, 3.93, FL), (15.52, 4.37, FL + 0.96))
counter.face([(13.05, SHOP_S + WALL + 0.012, FL + 2.18), (13.85, SHOP_S + WALL + 0.012, FL + 2.18), (13.85, SHOP_S + WALL + 0.012, FL + 2.38),
              (13.05, SHOP_S + WALL + 0.012, FL + 2.38)], (0, 1, 0), 'tn_wc', fit=True)
# The newspaper of the man at the table lies open before him.
TABLES = ((12.4, 5.9),)
paper_at = [(11.9, -3.3), (12.3, -3.3), (12.3, -2.9), (11.9, -2.9)]
counter.face([(x, y, FL + 0.845) for x, y in paper_at], (0, 0, 1), 'newspaper1', fit=True)
# Doughnuts and paper cups on the tables that are in use.
for x, y, z, kind in ((14.95, -5.25, FL + 0.84, 'chocolate'), (14.6, -5.0, FL + 0.84, 'pink'), (15.2, -5.05, FL + 0.84, 'glazed'),
                      (15.25, 6.15, FL + 1.09, 'sugar'), (12.6, 5.8, FL + 0.84, 'lemon')):
    counter.doughnut((x, y, z), kind)
for x, y, z in ((14.45, -5.35, FL + 0.84), (15.1, -4.9, FL + 0.84), (15.2, 6.45, FL + 1.09), (12.55, -3.1, FL + 0.84),
                (BX + 0.3, -0.4, FL + 0.95), (BX + 0.3, -0.25, FL + 0.95)):
    counter.rod((x, y, z), (x, y, z + 0.13), 0.035, 'tn_white', 6, end_radius=0.048, caps=True, colour=(236, 226, 206))
# The radio on the back counter: a box with two speakers and an aerial.
counter.box((BX + 0.12, 0.66, FL + 0.95), (BX + 0.36, 1.14, FL + 1.2), 'tn_white', skip='z', colour=(62, 58, 56))
for y in (0.76, 1.04):
    counter.rod((BX + 0.36, y, FL + 1.06), (BX + 0.368, y, FL + 1.06), 0.07, 'cj_chrome2', 8, caps=True, colour=(130, 130, 130))
counter.box((BX + 0.36, 0.84, FL + 1.12), (BX + 0.366, 0.96, FL + 1.17), 'cj_chrome2', skip='x')
counter.rod((BX + 0.2, 1.08, FL + 1.2), (BX + 0.2, 1.3, FL + 1.58), 0.006, sides=4, caps=False)
# Three high stools at each window, with a chrome foot and a red seat.
for a, b in WINDOWS:
    for y in (a + 0.45, (a + b) / 2, b - 0.45):
        counter.rod((14.62, y, FL), (14.62, y, FL + 0.03), 0.2, 'cj_chrome2', 8, caps=True)
        counter.rod((14.62, y, FL + 0.03), (14.62, y, FL + 0.7), 0.035)
        counter.rod((14.62, y, FL + 0.7), (14.62, y, FL + 0.77), 0.19, 'tn_white', 8, colour=(96, 14, 12))
        seat = [(14.62 + 0.19 * math.cos(a), y + 0.19 * math.sin(a), FL + 0.77) for a in np.arange(8) * math.pi / 4]
        counter.face(seat, (0, 0, 1), 'tn_seat', fit=True)
        counter.stop((14.45, y - 0.17, FL), (14.79, y + 0.17, FL + 0.77))


def hung(x, y, z, facing, wide, high, texture, frame=True):
    """A picture on a wall that runs along x. (x, y) is on the wall. facing: 1 or -1."""
    q = y + facing * 0.014
    counter.face([(x - wide / 2, q, z - high / 2), (x + wide / 2, q, z - high / 2), (x + wide / 2, q, z + high / 2), (x - wide / 2, q, z + high / 2)],
                 (0, facing, 0), texture, fit=True)
    if frame:
        for dz in (-high / 2 - 0.03, high / 2):
            counter.box((x - wide / 2 - 0.03, min(y, y + facing * 0.025), z + dz), (x + wide / 2 + 0.03, max(y, y + facing * 0.025), z + dz + 0.03),
                        'cj_wood1', skip='y' if facing > 0 else 'Y', tile=0.5)


hung(9.0, SHOP_S + WALL, FL + 1.85, 1, 0.8, 1.0, 'tn_poster1')
hung(10.6, SHOP_S + WALL, FL + 2.0, 1, 1.4, 1.05, 'tn_photo1')
hung(10.9, Y1, FL + 1.95, -1, 0.8, 1.0, 'tn_poster2')
hung(12.6, Y1, FL + 2.05, -1, 1.5, 1.1, 'tn_photo2')
hung(14.3, Y1, FL + 1.95, -1, 0.8, 1.0, 'tn_poster1')
flat(counter, X1, -1, -4.7, FL + 2.0, 1.0, 1.25, 'tn_poster2')
flat(counter, X1, -1, 3.85, FL + 1.9, 0.6, 0.75, 'tn_poster1')
hung(8.55, Y1 - 0.7, FL + 2.12, -1, 1.1, 0.27, 'tn_cold', frame=False)
# A cooler for cold drinks against the north wall.
counter.box((7.9, Y1 - 0.7, FL), (9.2, Y1, FL + 1.95), 'cj_chrome2', skip='zYy', tile=0.9, stop=True)
counter.face([(7.9, Y1 - 0.7, FL), (9.2, Y1 - 0.7, FL), (9.2, Y1 - 0.7, FL + 1.95), (7.9, Y1 - 0.7, FL + 1.95)], (0, -1, 0), 'sw_door07', fit=True)
counter.make()

# ---------------------------------------------------------------------------------------------------------------- things of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])


def stand(number, x, y, z=FL, yaw=0):
    """A model of the game, turned by `yaw` degrees, with the middle of its box over (x, y) and its lowest point at z."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = turn(yaw) @ p.building.rows
    q = p.building.local(np.vstack([thing.world(part.v) for part in thing.parts]))
    move = np.array((x, y, z)) - ((q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, q[:, 2].min()))
    thing.position = p.world(p.building.local(thing.position)[0] + move)[0]
    return thing


stand(2748, 12.15, -4.2, yaw=180)
stand(2747, 12.15, -2.98)
stand(2748, 12.15, -1.76)
# The booth of the two officers by the south end of the front, and a second one against the north wall.
# cj_donut_chair2 has its back towards +y.
stand(2748, 14.77, -6.36, yaw=180)
stand(2747, 14.77, -5.15)
stand(2748, 14.77, -3.94)
stand(2748, 10.75, 8.58, yaw=90)
stand(2747, 11.96, 8.58, yaw=90)
stand(2748, 13.17, 8.58, yaw=-90)
# Small tables with chairs in the middle.
for x, y in TABLES:
    stand(2635, x, y)
    stand(2636, x, y - 0.72, yaw=-90)  # this chair has its back towards +x
    stand(2636, x, y + 0.72, yaw=90)
# Behind the counter.
stand(2500, BX + 0.27, -0.4, FL + 0.95, yaw=90)
stand(2500, BX + 0.27, 0.05, FL + 0.95, yaw=90)
stand(2369, 9.35, 2.2, FL + 1.05, yaw=90)  # its keys are on its +y side: towards the seller
RADIO = (BX + 0.26, 0.9, FL + 0.95)
# A bin by the door and a plant in the corner.
stand(2245, 15.25, 8.9, FL)
# The bakery: the fryers on the west wall.
stand(2415, BK_X0 + 0.55, -4.4, yaw=90)
# The restroom.
stand(2514, 13.5, WC_Y0 + 0.45, yaw=180)
stand(2523, WC_X1 - 0.3, -8.45, yaw=-90)

# ---------------------------------------------------------------------------------------------------------------- the back rooms
back = Mesh()
for x, y in TABLES:
    for end in (-1, 1):
        back.stop((x - 0.27, y + end * 0.72 - 0.27, FL), (x + 0.27, y + end * 0.72 + 0.27, FL + 0.5))
        back.stop((x - 0.27, y + end * 0.96 - 0.06, FL + 0.5), (x + 0.27, y + end * 0.96 + 0.06, FL + 1.28))
# The long steel table in the middle, with trays of rings that rise.
x0, x1, y0, y1 = 2.85, 4.55, -4.3, -1.0
back.box((x0, y0, FL + 0.84), (x1, y1, FL + 0.9), 'cj_sheetmetal2', tile=0.9)
back.box((x0 + 0.08, y0 + 0.08, FL + 0.28), (x1 - 0.08, y1 - 0.08, FL + 0.31), 'cj_sheetmetal2', tile=0.9)
for x in (x0 + 0.08, x1 - 0.08):
    for y in (y0 + 0.08, y1 - 0.08):
        back.rod((x, y, FL), (x, y, FL + 0.84), 0.025, sides=4, caps=False)
back.stop((x0, y0, FL), (x1, y1, FL + 0.9))
back.stop((x0 + 0.15, y1 - 0.65, FL + 0.9), (x1 - 0.1, y1 - 0.15, FL + 1.18))  # the bowl and the bag on it
for ty in (y0 + 0.12, y0 + 1.25):
    back.box((x0 + 0.15, ty, FL + 0.9), (x1 - 0.15, ty + 1.0, FL + 0.915), 'cj_sheetmetal2', skip='z', colour=(150, 150, 152), tile=0.6)
    for x in np.linspace(x0 + 0.38, x1 - 0.38, 3):
        for y in (ty + 0.2, ty + 0.5, ty + 0.8):
            back.doughnut((x, y, FL + 0.915), 'glazed', sides=5)
back.rod((x0 + 0.3, y1 - 0.8, FL + 0.96), (x1 - 0.3, y1 - 0.8, FL + 0.96), 0.055, 'cj_wood1', 8, caps=True)  # a rolling pin
back.rod((x0 + 0.4, y1 - 0.4, FL + 0.9), (x0 + 0.4, y1 - 0.4, FL + 1.05), 0.13, 'cj_chrome2', 8, end_radius=0.22, caps=True,
         colour=(228, 214, 180))  # a bowl full of dough
# A paper sack of flour: folded shut at the top, with its name on two sides.
bx0, bx1, by0, by1 = x1 - 0.52, x1 - 0.18, y1 - 0.52, y1 - 0.24
back.box((bx0, by0, FL + 0.9), (bx1, by1, FL + 1.15), 'tn_white', colour=(214, 198, 160), skip='zZ')
ridge = [(bx0, (by0 + by1) / 2, FL + 1.24), (bx1, (by0 + by1) / 2, FL + 1.24)]
for y, n in ((by0, -1), (by1, 1)):
    back.face([(bx0, y, FL + 1.15), (bx1, y, FL + 1.15), ridge[1], ridge[0]], (0, n, 1.5), 'tn_white', (196, 178, 140))
for x, n, tip in ((bx0, -1, ridge[0]), (bx1, 1, ridge[1])):
    back.face([(x, by0, FL + 1.15), (x, by1, FL + 1.15), tip], (n, 0, 0), 'tn_white', (206, 190, 152))
for y, n in ((by0 - 0.003, -1), (by1 + 0.003, 1)):
    back.face([(bx0 + 0.03, y, FL + 0.94), (bx1 - 0.03, y, FL + 0.94), (bx1 - 0.03, y, FL + 1.1), (bx0 + 0.03, y, FL + 1.1)],
              (0, n, 0), 'tn_flour', uv=[(u if n < 0 else 1 - u, v) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))])
for x, n in ((bx0 - 0.003, -1), (bx1 + 0.003, 1)):
    back.face([(x, by0 + 0.02, FL + 0.94), (x, by1 - 0.02, FL + 0.94), (x, by1 - 0.02, FL + 1.1), (x, by0 + 0.02, FL + 1.1)],
              (n, 0, 0), 'tn_flour', uv=[(u if n > 0 else 1 - u, v) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))])
# Three trolleys with trays of rings on the wall to the shop.
for y in (-4.1, -3.0, -1.9):
    for x in (6.22, 6.87):
        for dy in (0.0, 0.5):
            back.rod((x, y + dy, FL), (x, y + dy, FL + 1.7), 0.018, sides=4)
    for i, z in enumerate((0.3, 0.65, 1.0, 1.35, 1.68)):
        back.box((6.22, y, FL + z), (6.87, y + 0.5, FL + z + 0.02), 'cj_sheetmetal2', tile=0.6)
        for dy in (0.14, 0.36) if i > 1 else ():  # CJ looks down on the upper three trays
            back.doughnut((6.45, y + dy, FL + z + 0.02), ('glazed', 'sugar', 'chocolate')[(i + int(dy * 9)) % 3], size=0.1, sides=5)
    back.stop((6.22, y, FL), (6.87, y + 0.5, FL + 1.72))
# Three ovens on the north wall, under one hood.
for x in (1.0, 2.55, 4.1):
    back.box((x, BK_Y1 - 0.85, FL), (x + 1.5, BK_Y1, FL + 1.75), 'cj_sheetmetal2', skip='zY', tile=0.9, stop=True)
    for z in (FL + 0.25, FL + 0.95):
        back.face([(x + 0.2, BK_Y1 - 0.855, z), (x + 1.3, BK_Y1 - 0.855, z), (x + 1.3, BK_Y1 - 0.855, z + 0.6), (x + 0.2, BK_Y1 - 0.855, z + 0.6)],
                  (0, -1, 0), 'sw_door07', fit=True)
back.box((BK_X0, BK_Y1 - 1.1, FL + 2.3), (5.75, BK_Y1, FL + 2.7), 'cj_sheetmetal2', skip='Yx', tile=0.9)
back.box((3.0, BK_Y1 - 0.6, FL + 2.7), (3.7, BK_Y1, CZ), 'cj_sheetmetal2', skip='zZY', tile=0.9)
# A large refrigerator beside the ovens.
x = SHOP_W - WALL - 0.75
back.box((x, -0.6, FL), (SHOP_W - WALL, 0.7, FL + 2.15), 'cj_sheetmetal2', skip='zXx', tile=0.9, stop=True)
back.face([(x - 0.002, -0.6, FL), (x - 0.002, 0.7, FL), (x - 0.002, 0.7, FL + 2.15), (x - 0.002, -0.6, FL + 2.15)],
          (-1, 0, 0), 'sw_door07', fit=True)
# The mixer and the sink on the west wall.
X0, MIX, SINK = BK_X0, -0.3, -2.3
back.box((X0, MIX - 0.5, FL), (X0 + 0.9, MIX + 0.5, FL + 0.18), 'cj_sheetmetal2', skip='zx')
back.rod((X0 + 0.55, MIX, FL + 0.2), (X0 + 0.55, MIX, FL + 0.75), 0.24, 'cj_chrome2', 8, end_radius=0.34, caps=True)
back.box((X0, MIX - 0.2, FL + 0.18), (X0 + 0.22, MIX + 0.2, FL + 1.3), 'cj_sheetmetal2', skip='zx')
back.box((X0, MIX - 0.25, FL + 1.3), (X0 + 0.75, MIX + 0.25, FL + 1.55), 'cj_sheetmetal2', skip='x')
back.rod((X0 + 0.55, MIX, FL + 1.3), (X0 + 0.55, MIX, FL + 0.7), 0.02)
back.stop((X0, MIX - 0.5, FL), (X0 + 0.9, MIX + 0.5, FL + 1.55))
back.box((X0, SINK - 1.1, FL), (X0 + 0.7, SINK + 1.1, FL + 0.86), 'cj_sheetmetal2', skip='zxZ', tile=0.9, stop=True)
back.box((X0, SINK - 1.1, FL + 0.86), (X0 + 0.72, SINK - 0.85, FL + 0.9), 'cj_chrome2', skip='x')
back.box((X0, SINK + 0.85, FL + 0.86), (X0 + 0.72, SINK + 1.1, FL + 0.9), 'cj_chrome2', skip='x')
back.box((X0, SINK - 0.85, FL + 0.86), (X0 + 0.12, SINK + 0.85, FL + 0.9), 'cj_chrome2', skip='x')
back.box((X0 + 0.6, SINK - 0.85, FL + 0.86), (X0 + 0.72, SINK + 0.85, FL + 0.9), 'cj_chrome2')
back.face([(X0 + 0.12, SINK - 0.85, FL + 0.74), (X0 + 0.6, SINK - 0.85, FL + 0.74), (X0 + 0.6, SINK + 0.85, FL + 0.74),
           (X0 + 0.12, SINK + 0.85, FL + 0.74)], (0, 0, 1), 'cj_sheetmetal2', (150, 155, 160))
for x, n in ((X0 + 0.12, 1), (X0 + 0.6, -1)):  # the inner sides of the basin
    back.face([(x, SINK - 0.85, FL + 0.74), (x, SINK + 0.85, FL + 0.74), (x, SINK + 0.85, FL + 0.86), (x, SINK - 0.85, FL + 0.86)],
              (n, 0, 0), 'cj_sheetmetal2', (170, 175, 180))
for y, n in ((SINK - 0.85, 1), (SINK + 0.85, -1)):
    back.face([(X0 + 0.12, y, FL + 0.74), (X0 + 0.6, y, FL + 0.74), (X0 + 0.6, y, FL + 0.86), (X0 + 0.12, y, FL + 0.86)],
              (0, n, 0), 'cj_sheetmetal2', (170, 175, 180))
back.rod((X0 + 0.08, SINK, FL + 0.9), (X0 + 0.08, SINK, FL + 1.18), 0.018)
back.rod((X0 + 0.08, SINK, FL + 1.18), (X0 + 0.32, SINK, FL + 1.14), 0.016)
def tin(at, high, radius, colour):
    """A round tin with a label on two sides and a metal lid."""
    x, y, z = at
    back.rod((x, y, z), (x, y, z + high), radius, 'tn_tin', 6, colour=colour)
    lid_ = [(x + radius * math.cos(a), y + radius * math.sin(a), z + high) for a in np.arange(6) * math.pi / 3]
    back.face(lid_, (0, 0, 1), 'cj_chrome2', fit=True)


# A shelf with tins and bags over the sink.
back.box((X0, SINK - 1.0, FL + 1.7), (X0 + 0.3, SINK + 1.0, FL + 1.73), 'cj_wood1', skip='x', tile=0.6)
for i, y in enumerate(np.arange(SINK - 0.9, SINK + 0.8, 0.28)):
    tin((X0 + 0.16, y + 0.1, FL + 1.73), 0.2 + 0.07 * (i % 3), 0.09, ((206, 188, 150), (170, 46, 38), (120, 150, 170))[i % 3])


def sack(x, y, z):
    """A full sack that stands, tied at the top."""
    paper_ = (214, 196, 156)
    back.rod((x, y, z), (x, y, z + 0.42), 0.23, 'tn_white', 6, end_radius=0.25, caps=True, colour=paper_)
    back.rod((x, y, z + 0.42), (x, y, z + 0.62), 0.25, 'tn_white', 6, end_radius=0.09, colour=paper_)
    back.rod((x, y, z + 0.62), (x, y, z + 0.7), 0.09, 'tn_white', 6, end_radius=0.13, caps=True, colour=(170, 46, 38))
    back.stop((x - 0.25, y - 0.25, z), (x + 0.25, y + 0.25, z + 0.7))


# The corner for the stock: a rack with cartons, and sacks of flour and sugar.
def rack(x0, y0, x1, y1, seed):
    r = np.random.default_rng(seed)
    for x in (x0, x1 - 0.05):
        for y in (y0, y1 - 0.05):
            back.box((x, y, FL), (x + 0.05, y + 0.05, FL + 2.0), 'cj_chrome2', skip='z', tile=0.5)
    for z in (FL + 0.2, FL + 0.85, FL + 1.5):
        back.box((x0, y0, z), (x1, y1, z + 0.03), 'cj_sheetmetal2', tile=0.9)
        x = x0 + 0.08
        while x < x1 - 0.55:
            wide, high = r.uniform(0.55, 0.8), r.uniform(0.25, 0.45)
            back.box((x, y0 + 0.06, z + 0.03), (x + wide, y1 - 0.06, z + 0.03 + high), 'tn_white', skip='z', colour=(188, 148, 100))
            back.box((x + wide / 2 - 0.05, y0 + 0.055, z + 0.03), (x + wide / 2 + 0.05, y1 - 0.055, z + 0.035 + high), 'tn_white',
                     skip='zxX', colour=(216, 196, 150))  # its tape
            x += wide + r.uniform(0.06, 0.3)
    back.stop((x0, y0, FL), (x1, y1, FL + 2.0))


rack(BK_X0 + 0.05, BK_Y0 + 0.05, BK_X0 + 2.5, BK_Y0 + 0.65, 3)
for x, y in ((3.9, -6.3), (4.45, -6.32), (5.0, -6.28), (5.55, -6.3), (4.18, -5.82), (4.75, -5.8)):
    sack(x, y, FL)
# A shelf with tins over the sacks, and tubs of dough beside the mixer.
back.box((3.6, BK_Y0, FL + 1.7), (5.9, BK_Y0 + 0.3, FL + 1.73), 'cj_wood1', skip='y', tile=0.6)
for i, x in enumerate(np.arange(3.75, 5.8, 0.3)):
    tin((x, BK_Y0 + 0.16, FL + 1.73), 0.21 + 0.06 * (i % 3), 0.1, ((170, 46, 38), (206, 188, 150), (120, 150, 170))[i % 3])
for x, y in ((BK_X0 + 0.35, 0.95), (BK_X0 + 0.35, 0.45)):
    back.rod((x, y - 0.1, FL), (x, y - 0.1, FL + 0.5), 0.2, 'cj_sheetmetal2', 8, end_radius=0.25, caps=True)
    back.stop((x - 0.25, y - 0.35, FL), (x + 0.25, y + 0.15, FL + 0.5))
# The mirror over the basin.
flat(back, WC_X1, -1, -8.45, FL + 1.55, 0.6, 0.75, 'tn_white', colour=(166, 190, 200))
for z in (1.15, 1.925):
    back.box((WC_X1 - 0.02, -8.78, FL + z), (WC_X1, -8.12, FL + z + 0.025), 'cj_chrome2', skip='X')
for y in (-8.775, -8.15):
    back.box((WC_X1 - 0.02, y, FL + 1.175), (WC_X1, y + 0.025, FL + 1.925), 'cj_chrome2', skip='XzZ')
back.make()

lamps.make()
frames.make()
for mesh in (glass, case):
    mesh.make().flags = 0x200004  # seen from both sides, and drawn last

# ---------------------------------------------------------------------------------------------------------------- doors
p.remove_door('FDDONUT', -2767.4, 788.8)
front_door = p.swap_door('gen_doorext05')
p.door('kitchen', (SHOP_W, KITCHEN_HOLE[0] - 0.03, FL), 90, (-90, 90))
p.door('panel', (WC_HOLE[0] - 0.03, SHOP_S, FL), 0)

# ---------------------------------------------------------------------------------------------------------------- the building
# The painted panes of the two windows go, and everything of the building inside the room: the giant ring on the roof reaches down
# through it.
room_cuts = [((x0 - WALL, y0, FL - 0.08), (x1, y1, CZ + 0.02)) for x0, y0, x1, y1 in ROOMS]
window_cuts = [((X1 - 0.05, a, SILL), (GLASS_AT + 0.005, b, HEAD)) for a, b in WINDOWS]
door_cut = ((X1 - 0.05, DOOR[0] + 0.01, FL - 0.08), (FACADE + 0.05, DOOR[1] - 0.01, DOOR[2] - 0.01))
parts = p.building.parts
for low, high in room_cuts + window_cuts:
    parts = [cut.part(q, low, high) for q in parts]
solid = p.building.collision
for low, high in room_cuts + [door_cut] + window_cuts:
    solid = cut.collision(solid, low, high)
p.change_building(parts, solid)

for a, b in WINDOWS:
    p.opening((X1 - 0.02, a, SILL), (FACADE + 0.02, b, HEAD), axis=0)
p.opening((X1 - 0.02, DOOR[0], FL - 0.03), (FACADE + 0.02, DOOR[1], DOOR[2]), axis=0)


# ---------------------------------------------------------------------------------------------------------------- the shop
# The seller, the menu and the trays: the doughnut counter of Open San Andreas. Its zone covers the room, so everything must be placed.
counter_script = donuts.Counter(p, VENDOR, (1, 0), FL)
p.explain('square metres of floor', 'it is the glass top of the doughnut case, 1.16 m up, which nobody walks on')
# The fire extinguisher behind the counter of the original room (weapon 42, model 366).
EXTINGUISHER = (8.72, 4.55, FL + 0.55)
p.script('AR TuffNutExtinguisher', people_.pickups(b'ARTNEX', tuple(world(11.3, 0.0, FL + 1.0)), [(366, 500, tuple(world(*EXTINGUISHER)))]))

# ---------------------------------------------------------------------------------------------------------------- people
# (model, (x, y), height over a standing person, direction of the look, animation, what they do)
CROWD = [(281, (14.45, -6.28), 0.35, (0, 1), 'FOOD, FF_Sit_Eat1', 'a police officer on a break, eating, south bench of the booth'),
         (281, (15.05, -4.02), 0.35, (0, -1), 'FOOD, FF_Sit_Look', 'the other officer, across the table'),
         (57, (12.1, -4.05), 0.35, (0, 1), 'INT_OFFICE, OFF_Sit_Read', 'reads the newspaper in the middle booth'),
         (141, (14.62, 6.41), 0.25, (1, 0), 'INT_OFFICE, OFF_Sit_Drink', 'drinks coffee on the middle stool of the north window, looks out')]
p.ini = counter_script.ini + '''[Indoor.TuffNutDonuts]
Box=%.2f,%.2f,%.1f, %.2f,%.2f,%.1f
Name=FDDONUT
Sky=4
Windows=1
''' % (*world(BK_X0, WC_Y0, FL - 0.6), *world(X1, Y1, CZ + 0.3))
p.ini += '\n[Crowd.TuffNutDonuts]\nCenter=%.2f,%.2f,%.2f\nRadius=45\n' % tuple(world(11.3, 0.0, FL + 1.0)) + ''.join(
    'Ped%d=%d, %.2f,%.2f,%.2f, %d\nPed%dAnim=%s\n' % (i + 1, model, *world(*at, FL + 1.0 + up), heading(*look), i + 1, anim)
    for i, (model, at, up, look, anim, _) in enumerate(CROWD))

# Guests from the street. Node 1 is before the door. Two ways lead out of sight around the corners of the building.
NODES = ((17.7, 2.76), (14.2, 2.76), (12.4, 2.76), (13.6, 4.6), (13.8, 6.2), (11.4, 4.6), (13.6, 1.0), (11.2, 0.6), (13.8, -0.9))
way = lambda q: '%.2f,%.2f,%.2f' % tuple(world(*q, FL + 1.0))
EXITS = ((18.5, 11.6), (17.7, -18.0))
p.ini += '\n[Shop.TuffNutDonuts]\nCenter=%s\nRadius=45\nPickRadius=30\nMax=2\nInterval=20,50\nOutside=1\n' % way((11.3, 0.0))
p.ini += ''.join('Exit%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(EXITS))
p.ini += ''.join('Node%d=%s\n' % (i + 1, way(q)) for i, q in enumerate(NODES))
p.ini += 'Links=1-2,2-3,2-4,4-5,4-6,6-3,2-7,7-8,7-9,8-3\nSpot1=9, %d\nSpot2=6, %d\nSpot3=5, %d\nPay=8, %d\n' % (
    heading(-1, -0.3), heading(-1, 0.3), heading(1, 0), heading(-1, 0))

music.add(p, 'radio', RADIO, 'CSR 103.9', hours=(6, 23), volume=0.4, reach=14)

# ---------------------------------------------------------------------------------------------------------------- checks and pictures
p.street = world(18.5, 2.76, FL + 1.0)
GOALS = {'inside the door': (14.6, 2.76), 'where CJ buys': tuple(BUY), 'behind the counter': (8.3, 0.0), 'the booth': (13.45, -5.15),
         'the middle booth': (13.4, -2.98), 'the north booth': (12.0, 7.3), 'the north window': (13.7, 7.3), 'the south window': (13.7, -1.4),
         'the bakery': (2.2, -3.0), 'the ovens': (3.3, -0.2), 'the stock': (3.4, -5.3), 'the restroom': (13.2, -8.1)}
p.goals = {name: world(*at, FL + 0.5) for name, at in GOALS.items()}
EYES = [world(x, y, FL + 1.65) for x, y in (
    (14.3, 2.76), (13.9, -1.1), (13.9, 6.4), (11.0, 2.76), (11.5, -3.0), (11.2, 7.2), (13.0, -5.1), (8.2, -2.0), (8.2, 5.0),
    (8.3, -5.6), (5.5, -5.5), (2.0, -4.8), (5.2, -0.2), (2.0, -0.6), (5.2, -3.6), (13.2, -7.6))]


def own_checks():
    """A floor that is not solid everywhere, a step before the door that is too high."""
    out = []
    tri = np.vstack([t.solid() for t in p.room if len(t.solid())])
    tri = p.building.local(tri.reshape(-1, 3)).reshape(-1, 3, 3)
    flat_ = tri[(abs(tri[:, :, 2] - FL) < 0.002).all(1)]
    area = np.linalg.norm(np.cross(flat_[:, 1] - flat_[:, 0], flat_[:, 2] - flat_[:, 0]), axis=1).sum() / 2
    want = sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in ROOMS) + (FACADE - X1) * (DOOR[1] - DOOR[0])
    print('note: solid floor %.1f m2 of %.1f' % (area, want))
    if area < want - 0.5:
        out.append('the floor of the room is not solid everywhere')
    # The trap of the kit: see in the saved collision file that the floor is solid.
    saved = col.read(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', p.name, shell_name + '.col'), 'rb').read())
    tri = saved[shell_name].triangles()
    down = scene.Thing(shell_name, '', p.building.position, p.building.rows, [], saved[shell_name])
    spots = [(x, y) for x0, y0, x1, y1 in ROOMS for x in np.arange(x0 + 0.2, x1, 0.5) for y in np.arange(y0 + 0.2, y1, 0.5)]
    floor_z = world(0, 0, FL)[2]
    found = {i for i, h in scene.heights(down, [world(x, y, FL) for x, y in spots]) if abs(h - floor_z) < 0.01}
    print('note: %d of %d points of the floor, every 0.5 m, are solid in %s.col' % (len(found), len(spots), shell_name))
    if len(found) < len(spots):
        out.append('the floor of the room has holes in the collision file')
    for x, y, what in ((FACADE + 0.1, 2.76, 'the door'), (FACADE + 0.1, -1.0, 'the south window'), (FACADE + 0.1, 6.4, 'the north window'),
                       (18.5, 2.76, 'the pavement before the door')):
        hits = []
        for t in p.context:
            if t.parts:
                hits += [h for _, h in scene.heights(t, [world(x, y, 0)])]
        high = max(h - p.building.position[2] for h in hits if h - p.building.position[2] < 1.5)
        print('note: ground at %s is %.2f, the floor %.2f: step %.2f m' % (what, high, FL, FL - high))
        if what.endswith('door') and abs(FL - high) > 0.25:
            out.append('the step before the door is too high')
    return out


def views():
    folder = p.save()
    things = p.things()

    def eye(e, t, size=(800, 500), fov=75, **kw):
        return scene.picture(things, world(*e), world(*t), size, fov, **kw)

    def sheet(shots, name):
        out = Image.new('RGB', (1600, 500 * ((len(shots) + 1) // 2)))
        for i, s in enumerate(shots):
            out.paste(s, (800 * (i % 2), 500 * (i // 2)))
        out.save(os.path.join(folder, name))

    eye((14.9, 7.6, 2.75), (9.0, -1.5, 0.9), (1600, 900), 95).save(os.path.join(folder, 'progress.png'))
    sheet([eye((14.9, 2.76, 1.85), (9.0, 2.0, 1.4), fov=95), eye((11.5, 3.0, 1.85), (7.0, 2.0, 1.8), fov=85),
           eye((11.2, -1.5, 1.65), (9.6, -2.6, 0.7), fov=65), eye((12.6, 6.8, 1.9), (9.3, 3.0, 0.9), fov=75),
           eye((10.6, -1.0, 2.0), (15.2, -5.8, 0.8), fov=85), eye((11.0, 2.5, 1.9), (15.6, 6.6, 1.3), fov=85),
           eye((11.5, 2.0, 2.0), (15.6, -1.8, 1.2), fov=85), eye((14.5, 2.0, 1.9), (10.0, 9.2, 0.9), fov=80),
           eye((8.0, -6.0, 1.9), (8.6, 3.0, 1.0), fov=80), eye((14.0, 3.0, 1.9), (11.5, -7.0, 1.3), fov=85),
           eye((6.6, -5.9, 2.7), (2.0, 0.0, 0.6), fov=95), eye((1.4, -5.6, 2.6), (6.0, 0.0, 0.8), fov=95),
           eye((6.2, 0.2, 2.6), (1.5, -6.0, 0.6), fov=95), eye((12.7, -7.3, 2.6), (13.9, -9.0, 0.5), fov=100)]
          + [scene.picture(things, world(*e), world(*t), (800, 500), 75) for e, t in counter_script.cameras], 'views.png')
    sheet([eye((27.0, 2.5, 2.1), (16.0, 2.5, 2.0), fov=75), eye((24.0, -13.0, 3.5), (15.0, 2.0, 1.8), fov=75),
           eye((18.6, 2.76, 1.9), (13.0, 2.6, 1.4), fov=75), eye((19.5, -0.8, 2.6), (14.0, -3.5, 1.2), fov=75),
           eye((19.5, 6.5, 2.6), (14.0, 8.0, 1.2), fov=75), eye((17.6, 1.2, 1.9), (16.0, 3.3, 1.2), fov=75),
           eye((17.4, 4.6, 1.9), (16.0, 2.2, 1.6), fov=75), eye((15.0, 4.0, 1.9), (16.0, 2.2, 1.6), fov=80),
           eye((8.0, 0.0, 40), (8.0, 0.05, 0), fov=38, cut=world(0, 0, FL + 2.4)[2]),
           eye((8.0, 0.0, 40), (8.0, 0.05, 0), fov=38, cut=world(0, 0, FL + 1.3)[2], collision=True),
           eye((24.0, 16.0, 6.0), (10.0, 4.0, 2.0), fov=75), eye((-14.0, -26.0, 7.0), (4.0, -6.0, 2.0), fov=75)], 'outside.png')
    # At night the game uses the second colours of each model. The pictures have only the first ones, so we swap them for a moment.
    parts = {id(q): q for t in things for q in t.parts if q.night is not None}.values()
    days = [(q, q.day) for q in parts]
    for q, _ in days:
        q.day = q.night
    sheet([eye((14.9, 2.76, 1.85), (9.0, 2.0, 1.4), fov=95), eye((24.0, 2.5, 2.2), (16.0, 2.5, 2.0)),
           eye((19.0, -5.0, 2.6), (15.0, 3.0, 1.6)), eye((11.0, 2.5, 1.9), (15.6, -3.0, 1.0), fov=85),
           eye((24.0, 16.0, 6.0), (10.0, 4.0, 2.0)), eye((6.6, -5.9, 2.7), (2.0, 0.0, 0.6), fov=95)], 'night.png')
    for q, day in days:
        q.day = day


if __name__ == '__main__':
    for t in p.things():
        for part in t.parts:
            for m in part.materials:
                if m['texture']:
                    txd.image(t.archive, m['texture'])
    views()
    problems = p.check(EYES) + own_checks()
    print('\n'.join(problems) or 'every check passed')
    print('music: radio at world %s' % np.round(world(*RADIO), 2).tolist())
    print('the seller at %s, CJ buys at %s, the extinguisher at %s' % tuple(np.round(world(*q), 2).tolist() for q in
          ((*VENDOR, FL + 1.0), (*BUY, FL + 1.0), EXTINGUISHER)))
    for model, at, up, look, anim, what in CROWD:
        print('ped %d %s at %s heading %d: %s' % (model, what, np.round(world(*at, FL + 1.0 + up), 2).tolist(), heading(*look), anim))
    for i, q in enumerate(NODES):
        print('node %d %s' % (i + 1, way(q)))
