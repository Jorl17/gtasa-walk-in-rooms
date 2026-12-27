"""The house that the player can buy in Whetstone, as a house that people walk into: the west wing of the big white farmhouse
on the hill, property 19. It is for sale and half empty. The family that left it kept the parlour under sheets.

Ground floor only: a farm kitchen with the barn doors and a bathroom, a living room with a stone fireplace, a hall between the
front and the back door, the parlour, and the bedroom where CJ saves and changes. The east wing stays the barn of the farm."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import col
import cut
import dff
import pictures
import saving
import scene
import sets
import txd
from place import Place

p = Place('HouseWhetstone', 'farmhouse02', (-1439, -1545), 18720)
building = p.building
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'HouseWhetstone')
# The land around the house is made of large models whose origins are far away.
p.context += [t for t in scene.around(-1439, -1545, 250, height=80) if t.number in (17084, 17085)]

# All positions are in the frame of the building, which is not turned. The front door is in the north wall (+y).
FLOOR, CEILING = -7.25, -4.55
UP = np.array((0.0, 0.0, 1.0))
WEST, EAST, SOUTH, NORTH = -17.40, 0.0, -7.60, 0.10
# Partitions, 0.1 m thick, from their west face or south face.
KITCHEN_X, HALL_W, HALL_E = -11.35, -7.28, -4.90
PARLOUR_Y = -3.10  # between the bedroom and the parlour
BATH_X, BATH_Y = -15.20, -5.20
DOOR_H = 2.07  # the openings of the inner doorways
KITCHEN_DOOR, LIVING_DOOR = (-2.35, -1.40), (-2.45, -1.50)  # along y
PARLOUR_DOOR, BEDROOM_DOOR = (-2.05, -1.11), (-4.45, -3.56)  # along y
BATH_DOOR = (-16.25, -15.36)  # along x
# The openings to the outside: 3 cm inside their doors.
FRONT_DOOR, FRONT_TOP = (-6.81, -5.38), FLOOR + 2.47
BACK_DOOR = (-6.745, -5.605)
BARN_DOOR = (-15.295, -12.955)
BARN_TOP = FLOOR + 2.16
# The ground floor windows of the building: (from x, to x), the y of the painted glass, and the wall that the room sees.
SILL_Z, HEAD_Z = -6.81, -4.72
WINDOWS = (((-10.52, -9.41), 0.38, NORTH), ((-8.51, -7.38), 0.38, NORTH),
           ((-13.94, -12.83), -7.69, SOUTH), ((-10.25, -9.14), -7.69, SOUTH), ((-3.20, -2.07), -7.69, SOUTH))


# ---- textures
for name, archive in (('ah_plnks1', 'svvgmid'), ('ah_yelplnks', 'svsfsm'), ('ah_blu_paper2', 'svlamid'), ('ah_pluskirt', 'svvgmid'),
                      ('ah_wpaper12', 'sweetsmain'), ('ah_wpaper7', 'bigsfsave'), ('ah_flroortile11', 'svvgmid'), ('ah_walltile2', 'svsfsm'),
                      ('cj_wood_dark', 'break_s_bins'), ('stonewall3_la', 'sw_oldshack'), ('whiteceil_int', 'svvgmid'),
                      ('cj_wood1', 'contachou1_lae2'), ('chipboard_256128', 'templae2land')):
    p.texture(name, like=(archive, name))


def font(size, name='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def grain(image, seed=1, amount=6):
    noise = np.random.default_rng(seed).normal(0, amount, (image.size[1], image.size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def paper(background, draw, size=(256, 256), seed=1):
    image = Image.new('RGB', size, background)
    draw(ImageDraw.Draw(image))
    return grain(image, seed)


def linen():
    """Old bed sheets, grey with dust: soft, uneven folds."""
    x, y = np.meshgrid(*[np.linspace(0, 2 * math.pi, 128, endpoint=False)] * 2)
    value = 188 + 6 * np.sin(2 * x + np.sin(y)) + 4 * np.sin(5 * x + 2 * np.sin(y) + 1.3) + 4 * np.sin(x + 3 * y)
    return grain(Image.fromarray(np.dstack([value, value - 4, value - 17]).clip(0, 255).astype(np.uint8)), 5, 5)


def calendar(d):
    d.rectangle((0, 0, 255, 90), fill=(62, 96, 66))
    d.text((20, 14), 'WHETSTONE', font=font(34), fill=(236, 230, 200))
    d.text((20, 54), 'FEED & SEED  1992', font=font(22, 'arial'), fill=(236, 230, 200))
    d.text((60, 100), 'NOVEMBER', font=font(28), fill=(30, 30, 30))
    for i in range(30):
        x, y = 16 + 33 * ((i + 0) % 7), 140 + 22 * ((i + 0) // 7)
        d.text((x, y), str(i + 1), font=font(15, 'arial'), fill=(40, 40, 40))
        if i < 17:
            d.line((x - 2, y + 16, x + 18, y + 2), fill=(170, 40, 30), width=2)
    d.text((150, 214), 'MOVE!', font=font(18, 'segoepr'), fill=(170, 40, 30))


def note(d):
    for i, text in enumerate(('To whoever buys it:', 'The stove sticks.', 'Kick it on the left.', 'The roof only leaks',
                              'when it rains.', '  - June')):
        d.text((14, 8 + 40 * i), text, font=font(23, 'segoepr'), fill=(30, 40, 92))


def heights(d):
    """Pencil marks of two children on the board beside a door. The picture is 0.25 m wide and reaches from 0.7 to 1.7 m."""
    for name, age, metres in (('Ann', 4, 0.98), ('Ann', 6, 1.14), ('Ann', 9, 1.34), ('Billy', 4, 1.02), ('Billy', 7, 1.24),
                              ('Ann', 12, 1.52), ('Billy', 10, 1.41)):
        y = int((1.7 - metres) * 1000)
        left = 12 if name == 'Ann' else 128
        d.line((left, y, left + 116, y), fill=(62, 58, 60), width=4)
        d.text((left + 4, y - 58), '%s %d' % (name, age), font=font(32, 'segoepr'), fill=(62, 58, 60))


def label(text):
    def draw(d):
        size = 48
        while d.textlength(text, font=font(size, 'segoepr')) > 228:
            size -= 2
        d.text(((256 - d.textlength(text, font=font(size, 'segoepr'))) / 2, 24), text, font=font(size, 'segoepr'), fill=(30, 28, 30))
    return paper((205, 180, 130), draw, (256, 128))


def pale(name, archive):
    """The wallpaper where a picture hung for years: the same paper, not faded and with a thin line of dust around it."""
    base = Image.fromarray(np.asarray(txd.image(archive, name, 256))[..., :3].astype(np.uint8)).resize((256, 256))
    a = np.clip(np.asarray(base, float) * 1.045 + 3, 0, 255)
    a[:5], a[-5:], a[:, :5], a[:, -5:] = a[:5] * 0.86, a[-5:] * 0.86, a[:, :5] * 0.86, a[:, -5:] * 0.86
    return Image.fromarray(a.astype(np.uint8))


def farm_photo():
    saved = os.path.join(OUT, 'photo.png')
    if not os.path.exists(saved):
        os.makedirs(OUT, exist_ok=True)
        pictures.photo((-1478, -1486, 121), (-1438, -1545, 106), (384, 288), radius=200, fov=55, old=True).save(saved)
    return Image.open(saved).convert('RGB').resize((256, 256))


p.texture('ar_sheet', linen(), plain=True)
p.texture('ar_dark', paper((28, 24, 22), lambda d: None, (64, 64)), plain=True)
p.texture('ar_calendar', paper((232, 228, 212), calendar))
p.texture('ar_note', paper((236, 232, 214), note))
p.texture('ar_heights', paper((214, 206, 182), heights, (256, 1024)))
p.texture('ar_annie', label("ANN'S ROOM"))
p.texture('ar_kitchen', label('KITCHEN'))
p.texture('ar_attic', label('ATTIC - KEEP'))
p.texture('ar_palea', pale('ah_blu_paper2', 'svlamid'), plain=True)
p.texture('ar_paleb', pale('ah_wpaper7', 'bigsfsave'), plain=True)
p.texture('ar_photo', farm_photo(), plain=True)

# The window of the building, with the glass made see-through. The frame stays as it is.
image = np.array(txd.image(building.archive, 'examwind1_lae', 512))
image[..., 3] = 255
for x0, x1 in ((29, 166), (195, 331), (361, 483)):
    for y0, y1 in ((34, 118), (131, 286), (305, 456)):
        image[y0:y1, x0:x1, 3] = 55
p.texture('ar_window', Image.fromarray(image, 'RGBA'), plain=True)


# ---- the walls, floor and ceiling
class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        c, uv, normal = np.asarray(corners, float), np.asarray(uv, float), np.asarray(normal, float)
        if abs(normal[2]) < 0.5:
            across = c @ np.cross(UP, normal)
            if (across - across.mean()) @ (uv[:, 0] - uv[:, 0].mean()) < -1e-6:
                uv = np.column_stack([uv[:, 0].min() + uv[:, 0].max() - uv[:, 0], uv[:, 1]])
        if np.cross(c[1] - c[0], c[2] - c[0]) @ normal < 0:
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        for q, t in zip(c, uv):
            # Darker towards the floor and the ceiling.
            k = shade * (0.80 + 0.20 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (128, 122, 112)] + [255])
            self.night.append([min(255, x * k) for x in (84, 72, 54)] + [255])
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.textures.index(texture)] * 2
        if solid:
            self.solid.append(c)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'house')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
        return c


shell = Mesh()
# style -> (low, high, texture, repeats per metre) from the floor to the ceiling
H = CEILING - FLOOR
STYLES = {
    'kitchen': ((0, H, 'ah_yelplnks', 0.7),),
    'bath': ((0, 1.4, 'ah_walltile2', 1.4), (1.4, H, 'ah_yelplnks', 0.7)),
    'living': ((0, 0.92, 'ah_pluskirt', 1.0), (0.92, H, 'ah_blu_paper2', 0.8)),
    'bed': ((0, H, 'ah_wpaper12', 0.8),),
    'parlour': ((0, 0.92, 'ah_pluskirt', 1.0), (0.92, H, 'ah_wpaper7', 0.8)),
}


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b (x, y). holes: (from, to, low, high), from and to along the wall, heights in the building."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s, z: (s, a[1], z) if axis == 0 else (a[0], s, z)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate in STYLES[style]:
            low, high = FLOOR + low, FLOOR + high
            pieces = [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]
            for z0, z1 in pieces:
                if z1 - z0 > 0.004:
                    v = lambda z: (high - z) * rate
                    shell.quad([point(s, z0), point(e, z0), point(e, z1), point(s, z1)], texture,
                               [(s * rate, v(z0)), (e * rate, v(z0)), (e * rate, v(z1)), (s * rate, v(z1))], (*normal, 0))


def box(mesh, low, high, texture, faces='xXyYzZ', rate=1.0, solid=False, shade=1.0):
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
        mesh.quad(corners, texture, [((q[a] - low[a]) * rate, (high[b] - q[b]) * rate) for q in corners], normal, solid, shade)


def doorway(axis, at, s, e, styles):
    """An inner doorway through a wall from `at` to at + 0.1 on the axis, with a dark wooden frame."""
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    top = FLOOR + DOOR_H
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((at, value, FLOOR), (at + 0.1, value, FLOOR), (at + 0.1, value, top), (at, value, top))],
                   'cj_wood_dark', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], swap((0, facing, 0)), True, 1.3)
    shell.quad([swap(q) for q in ((at, s, top), (at + 0.1, s, top), (at + 0.1, e, top), (at, e, top))],
               'cj_wood_dark', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False, 1.3)
    for x0, x1, outer in ((at - 0.015, at, 'x'), (at + 0.1, at + 0.115, 'X')):
        for y0, y1, z0, z1 in ((s - 0.07, s, FLOOR, top + 0.07), (e, e + 0.07, FLOOR, top + 0.07), (s, e, top, top + 0.07)):
            low, high = swap((x0, y0, z0)), swap((x1, y1, z1))
            box(shell, low, high, 'cj_wood_dark', shade=1.3)


hole = lambda d, top=FLOOR + DOOR_H: (d[0], d[1], FLOOR - 1, top)
window_hole = lambda i: (*WINDOWS[i][0], SILL_Z, HEAD_Z)
# kitchen, with the bathroom in its south west corner
wall((WEST, BATH_Y + 0.1), (WEST, NORTH), (1, 0), 'kitchen')
wall((WEST, NORTH), (KITCHEN_X, NORTH), (0, -1), 'kitchen', [hole(BARN_DOOR, BARN_TOP)])
wall((BATH_X + 0.1, SOUTH), (KITCHEN_X, SOUTH), (0, 1), 'kitchen', [window_hole(2)])
wall((KITCHEN_X, SOUTH), (KITCHEN_X, NORTH), (-1, 0), 'kitchen', [hole(KITCHEN_DOOR)])
wall((BATH_X + 0.1, SOUTH), (BATH_X + 0.1, BATH_Y + 0.1), (1, 0), 'kitchen')
wall((WEST, BATH_Y + 0.1), (BATH_X + 0.1, BATH_Y + 0.1), (0, 1), 'kitchen', [hole(BATH_DOOR)])
wall((WEST, BATH_Y), (BATH_X, BATH_Y), (0, -1), 'bath', [hole(BATH_DOOR)])
wall((BATH_X, SOUTH), (BATH_X, BATH_Y), (-1, 0), 'bath')
wall((WEST, SOUTH), (BATH_X, SOUTH), (0, 1), 'bath')
wall((WEST, SOUTH), (WEST, BATH_Y), (1, 0), 'bath')
doorway(1, BATH_Y, *BATH_DOOR, None)
# living room
wall((KITCHEN_X + 0.1, SOUTH), (KITCHEN_X + 0.1, NORTH), (1, 0), 'living', [hole(KITCHEN_DOOR)])
wall((KITCHEN_X + 0.1, NORTH), (HALL_W, NORTH), (0, -1), 'living', [window_hole(0), window_hole(1)])
wall((KITCHEN_X + 0.1, SOUTH), (HALL_W, SOUTH), (0, 1), 'living', [window_hole(3)])
wall((HALL_W, SOUTH), (HALL_W, NORTH), (-1, 0), 'living', [hole(LIVING_DOOR)])
doorway(0, KITCHEN_X, *KITCHEN_DOOR, None)
doorway(0, HALL_W, *LIVING_DOOR, None)
# hall
wall((HALL_W + 0.1, SOUTH), (HALL_W + 0.1, NORTH), (1, 0), 'living', [hole(LIVING_DOOR)])
wall((HALL_E, SOUTH), (HALL_E, NORTH), (-1, 0), 'living', [hole(PARLOUR_DOOR), hole(BEDROOM_DOOR)])
wall((HALL_W + 0.1, NORTH), (HALL_E, NORTH), (0, -1), 'living', [hole(FRONT_DOOR, FRONT_TOP)])
wall((HALL_W + 0.1, SOUTH), (HALL_E, SOUTH), (0, 1), 'living', [hole(BACK_DOOR, BARN_TOP)])
# parlour
wall((HALL_E + 0.1, PARLOUR_Y + 0.1), (HALL_E + 0.1, NORTH), (1, 0), 'parlour', [hole(PARLOUR_DOOR)])
wall((HALL_E + 0.1, NORTH), (EAST, NORTH), (0, -1), 'parlour')
wall((EAST, PARLOUR_Y + 0.1), (EAST, NORTH), (-1, 0), 'parlour')
wall((HALL_E + 0.1, PARLOUR_Y + 0.1), (EAST, PARLOUR_Y + 0.1), (0, 1), 'parlour')
doorway(0, HALL_E, *PARLOUR_DOOR, None)
# bedroom
wall((HALL_E + 0.1, SOUTH), (HALL_E + 0.1, PARLOUR_Y), (1, 0), 'bed', [hole(BEDROOM_DOOR)])
wall((HALL_E + 0.1, PARLOUR_Y), (EAST, PARLOUR_Y), (0, -1), 'bed')
wall((EAST, SOUTH), (EAST, PARLOUR_Y), (-1, 0), 'bed')
wall((HALL_E + 0.1, SOUTH), (EAST, SOUTH), (0, 1), 'bed', [window_hole(4)])
doorway(0, HALL_E, *BEDROOM_DOOR, None)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.6):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal))


plane(BATH_X + 0.1, SOUTH, KITCHEN_X, NORTH, FLOOR, 'ah_flroortile11', 1.0, 1)
plane(WEST, BATH_Y + 0.1, BATH_X + 0.1, NORTH, FLOOR, 'ah_flroortile11', 1.0, 1)
plane(WEST, SOUTH, BATH_X + 0.1, BATH_Y + 0.1, FLOOR, 'ah_flroortile11', 1.0, 1)  # not the wall tiles, so that one sees where the floor ends
plane(KITCHEN_X, SOUTH, EAST, NORTH, FLOOR, 'ah_plnks1', 0.55, 1)
plane(WEST, SOUTH, EAST, NORTH, CEILING, 'whiteceil_int', 0.5, -1)
# The beams of the old ceiling.
for x in (-16.0, -14.2, -12.4, -10.25, -8.35, -3.3, -1.6):
    box(shell, (x - 0.08, SOUTH, CEILING - 0.13), (x + 0.08, NORTH, CEILING), 'cj_wood_dark', 'xXz', shade=1.2)

# ---- the windows
panes = Mesh()


def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


for i, ((s, e), glass, inner) in enumerate(WINDOWS):
    out = 1 if glass > inner else -1  # towards the street
    y = glass - out * 0.02
    for facing in (1, -1):
        corners = [(s, y, SILL_Z - 0.01), (e, y, SILL_Z - 0.01), (e, y, HEAD_Z + 0.01), (s, y, HEAD_Z + 0.01)]
        uv = [(0.0, -1.0), (0.999, -1.0), (0.999, -1.999), (0.0, -1.999)]
        # The same picture from both sides, so that the bars are in the same places.
        panes.v += [np.array(q) for q in corners]
        panes.uv += uv
        panes.normal += [np.array((0, facing, 0))] * 4
        panes.day += [(200, 200, 200, 255)] * 4
        panes.night += [(105, 100, 90, 255)] * 4
        base = len(panes.v) - 4
        order = [(0, 1, 2), (0, 2, 3)] if facing < 0 else [(0, 2, 1), (0, 3, 2)]
        panes.t += [tuple(base + k for k in t) for t in order]
        panes.mat += [0, 0]
    panes.textures = ['ar_window']
    panes.solid.append(np.array([(s, y, SILL_Z), (e, y, SILL_Z), (e, y, HEAD_Z), (s, y, HEAD_Z)]))
    panes.solid.append(panes.solid[-1][::-1])
    for value, side in ((s, 1), (e, -1)):
        shell.quad([(value, inner, SILL_Z), (value, y, SILL_Z), (value, y, HEAD_Z), (value, inner, HEAD_Z)], 'ah_pluskirt',
                   [(0, 1), (0.3, 1), (0.3, 0), (0, 0)], (side, 0, 0), True, 1.2)
    for z, side in ((SILL_Z, 1), (HEAD_Z, -1)):
        shell.quad([(s, inner, z), (s, y, z), (e, y, z), (e, inner, z)], 'cj_wood1',
                   [(0, 0), (0.3, 0), (0.3, 1), (0, 1)], (0, 0, side), True, 1.2)

# ---- the doorways to the outside
for (x0, x1), top, y0, y1 in ((FRONT_DOOR, FRONT_TOP, NORTH, 0.715), (BARN_DOOR, BARN_TOP, NORTH, 0.152),
                              (BACK_DOOR, BARN_TOP, -7.62, SOUTH)):
    for value, side in ((x0, 1), (x1, -1)):
        shell.quad([(value, y0, FLOOR), (value, y1, FLOOR), (value, y1, top), (value, y0, top)], 'cj_wood_dark',
                   [(0, 1), (y1 - y0, 1), (y1 - y0, 0), (0, 0)], (side, 0, 0), True, 1.2)
    shell.quad([(x0, y0, top), (x0, y1, top), (x1, y1, top), (x1, y0, top)], 'cj_wood_dark', [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -1), False, 1.2)
# thresholds
for (x0, x1), y0, y1 in ((FRONT_DOOR, NORTH, 0.72), (BARN_DOOR, NORTH, 0.21), (BACK_DOOR, -7.69, SOUTH)):
    c = [(x0, y0, FLOOR), (x1, y0, FLOOR), (x1, y1, FLOOR), (x0, y1, FLOOR)]
    shell.quad(c, 'cj_wood_dark', [(q[0], q[1]) for q in c], (0, 0, 1))

# ---- our own things. x and y are those of the building, z is over the floor.
things = sets.Set(p, 'things', (0, 0, FLOOR), -90, 3)
m = things.mesh


def board(centre, normal, width, height, texture, light=1.2):
    """All of a texture on an upright rectangle."""
    n = np.asarray(normal, float)
    along = np.cross(UP, n)
    c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.face(c, n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], light=light)


# the chimney breast of the living room, on the kitchen wall, with its dark hearth
FIRE_Y, FACE = -4.9, KITCHEN_X + 0.1
m.box((FACE, FIRE_Y - 0.85, 0.95), (FACE + 0.38, FIRE_Y + 0.85, H), 'stonewall3_la', tile=1.2, skip='x')
for y0, y1 in ((FIRE_Y - 0.85, FIRE_Y - 0.45), (FIRE_Y + 0.45, FIRE_Y + 0.85)):
    m.box((FACE, y0, 0), (FACE + 0.38, y1, 0.95), 'stonewall3_la', tile=1.2, skip='xz')
m.box((FACE, FIRE_Y - 0.45, 0), (FACE + 0.02, FIRE_Y + 0.45, 0.95), 'ar_dark', skip='x')
m.box((FACE, FIRE_Y - 0.98, 1.22), (FACE + 0.52, FIRE_Y + 0.98, 1.31), 'cj_wood_dark')
m.box((FACE, FIRE_Y - 0.95, 0), (FACE + 0.75, FIRE_Y + 0.95, 0.04), 'stonewall3_la', tile=1.2, skip='xz')
for k, (y, z) in enumerate(((-0.2, 0.1), (0.12, 0.1), (-0.04, 0.2))):
    m.rod((FACE + 0.06, FIRE_Y + y - 0.04 * k, z), (FACE + 0.34, FIRE_Y + y + 0.05 * k, z), 0.055, 'cj_wood_dark')
m.solid((FACE, FIRE_Y - 0.95, 0), (FACE + 0.42, FIRE_Y + 0.95, 1.3))
# the one family photo that they forgot, on the mantel
m.box((FACE + 0.3, FIRE_Y + 0.35, 1.31), (FACE + 0.33, FIRE_Y + 0.69, 1.59), 'cj_wood1')
board((FACE + 0.333, FIRE_Y + 0.52, 1.45), (1, 0, 0), 0.29, 0.23, 'ar_photo')
# where their pictures hung
board((HALL_W - 0.004, -3.9, 1.6), (-1, 0, 0), 0.5, 0.66, 'ar_palea', 0.96)
board((HALL_W - 0.004, -4.65, 1.7), (-1, 0, 0), 0.36, 0.3, 'ar_palea', 0.96)
board((-3.5, NORTH - 0.004, 1.75), (0, -1, 0), 0.4, 0.52, 'ar_paleb', 0.96)
board((-2.95, NORTH - 0.004, 1.62), (0, -1, 0), 0.34, 0.28, 'ar_paleb', 0.96)
board((-1.3, NORTH - 0.004, 1.7), (0, -1, 0), 0.7, 0.5, 'ar_paleb', 0.96)
# calendar and note in the kitchen, and the heights of the children beside the kitchen door
board((KITCHEN_X - 0.008, -3.3, 1.5), (-1, 0, 0), 0.4, 0.46, 'ar_calendar')
board((KITCHEN_X - 0.008, -0.8, 1.42), (-1, 0, 0), 0.26, 0.3, 'ar_note')
m.box((KITCHEN_X - 0.02, -1.31, 0.7), (KITCHEN_X, -1.06, 1.7), 'cj_wood1', skip='xX')
board((KITCHEN_X - 0.022, -1.185, 1.2), (-1, 0, 0), 0.25, 1.0, 'ar_heights', 1.0)
# coat hooks in the hall, with one old jacket
m.box((HALL_E - 0.035, -6.9, 1.6), (HALL_E, -5.7, 1.72), 'cj_wood1', skip='X')
for y in (-6.75, -6.45, -6.15, -5.85):
    m.rod((HALL_E - 0.035, y, 1.66), (HALL_E - 0.1, y, 1.69), 0.012, 'cj_wood_dark')
coat = ((-6.67, 0.85), (-6.23, 0.85), (-6.33, 1.66), (-6.57, 1.66))
m.face([(HALL_E - 0.11, y, z) for y, z in coat], (-1, 0, 0), 'ar_sheet', (84, 92, 60))
for (y0, z0), (y1, z1) in zip(coat, coat[1:] + coat[:1]):
    normal = np.array((0, z1 - z0, y0 - y1))
    m.face([(HALL_E - 0.11, y0, z0), (HALL_E - 0.11, y1, z1), (HALL_E - 0.04, y1, z1), (HALL_E - 0.04, y0, z0)],
           normal if normal @ (0, (y0 + y1) / 2 + 6.45, (z0 + z1) / 2 - 1.25) > 0 else -normal, 'ar_sheet', (70, 78, 50))


def cover(at, facing, width, section, seed, arms=False):
    """Furniture under a sheet. section: (y, z) from the floor at the front, over the top, to the floor at the back, with -y
    towards the front. The sheet has folds at the floor."""
    s = sets.Set(p, 'cover', at, facing, seed)
    r, n = random.Random(seed), max(4, round(width / 0.22))
    xs = np.linspace(-width / 2, width / 2, n + 1)
    rows = []
    for i, x in enumerate(xs):
        row = []
        for k, (y, z) in enumerate(section):
            low = z < 0.1
            if arms and not low and y < 0.3:
                # The sheet lies over two arms, and sags between them.
                z = max(z, 0.8) if min(i, n - i) <= 1 else z
            row.append((x + (r.uniform(-0.03, 0.03) if 0 < i < n else 0), y + (1 if y > 0 else -1) * (0.07 if i % 2 else 0) * low,
                        z + (0 if low else r.uniform(-0.05, 0.03))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(len(section) - 1):
            ring = [a[k], b[k], b[k + 1], a[k + 1]]
            u, w = np.subtract(ring[1], ring[0]), np.subtract(ring[3], ring[0])
            normal = np.cross(u, w)
            if normal @ (np.mean(ring, 0) - (np.mean(ring, 0)[0], 0, 0.2)) < 0:
                normal = -normal
            for tri in ((ring[0], ring[1], ring[2]), (ring[0], ring[2], ring[3])):
                s.mesh.face(list(tri), normal, 'ar_sheet', tile=0.7, light=0.82 + 0.22 * abs(normal[2]) / np.linalg.norm(normal))
    for row, side in ((rows[0], -1), (rows[-1], 1)):
        # The ends hang from the outline down to the floor.
        floor = [(row[k][0] + side * (0.05 if k % 2 else 0.0), row[k][1], 0.02) for k in range(len(row))]
        for k in range(len(row) - 1):
            for tri in ((row[k], row[k + 1], floor[k + 1]), (row[k], floor[k + 1], floor[k])):
                if np.linalg.norm(np.cross(np.subtract(tri[1], tri[0]), np.subtract(tri[2], tri[0]))) > 1e-4:
                    s.mesh.face(list(tri), (side, 0, 0), 'ar_sheet', tile=0.7, light=0.86)
    ys, zs = [q[0] for q in section], [q[1] for q in section]
    s.mesh.solid((-width / 2, min(ys), 0), (width / 2, max(ys), max(zs)))
    s.mesh.make()
    s.occupies((-width / 2, min(ys), 0), (width / 2, max(ys), max(zs)))


SOFA = ((-0.48, 0.02), (-0.46, 0.5), (-0.4, 0.6), (-0.05, 0.62), (0.1, 1.0), (0.36, 1.02), (0.46, 0.02))
CHEST = ((-0.42, 0.02), (-0.34, 0.6), (-0.27, 1.5), (-0.2, 1.72), (0.0, 1.66), (0.22, 1.74), (0.3, 0.02))
TABLE = ((-0.52, 0.02), (-0.46, 0.7), (-0.42, 0.79), (0.0, 0.8), (0.42, 0.79), (0.48, 0.02))
cover((-2.45, -0.45, FLOOR), -90, 2.3, SOFA, 5, arms=True)
cover((-0.4, -1.75, FLOOR), 180, 1.2, CHEST, 6)
cover((-2.1, -2.45, FLOOR), 90, 1.25, TABLE, 7)


def curtain(at, facing, window_width, sides=(-1, 1), seed=0, colour=(196, 176, 120)):
    """A rod over a window of the building and a curtain beside it. `at` is on the floor under the middle of the window."""
    s = sets.Set(p, 'curtain', at, facing, seed)
    low, high, w = SILL_Z - FLOOR - 0.12, HEAD_Z - FLOOR + 0.07, window_width / 2
    ends = [w + 0.26 if side in sides else w + 0.05 for side in (-1, 1)]
    s.mesh.rod((-ends[0], -0.1, high), (ends[1], -0.1, high), 0.016, 'cj_wood_dark')
    for x in (-ends[0] + 0.02, ends[1] - 0.02):
        s.mesh.rod((x, -0.1, high), (x, 0, high), 0.01, 'cj_wood_dark', sides=5)
    for side in sides:
        sets._drape(s.mesh, side * (w - 0.08), side * (w + 0.22), low, high - 0.01, 'ah_curtains1', colour)
    s.mesh.make()


# The window beside the hall wall has room for one curtain only.
curtain((-9.965, NORTH, FLOOR), -90, 1.11, seed=1)
curtain((-7.945, NORTH, FLOOR), -90, 1.11, sides=(-1,), seed=2)
curtain((-9.695, SOUTH, FLOOR), 90, 1.11, seed=3)
curtain((-2.635, SOUTH, FLOOR), 90, 1.13, seed=4, colour=(150, 165, 190))
curtain((-13.385, SOUTH, FLOOR), 90, 1.11, sides=(1,), seed=5, colour=(190, 90, 70))


# ---- furniture and doors of the game
def stand(number, x, y, degrees=0, z=0.0):
    """A model of the game, turned counter-clockwise, with the middle of its outline at (x, y) and its underside z over the floor."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, FLOOR + z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    p.room.append(thing)
    return thing


def marked_box(number, x, y, degrees, text=None, z=0.0):
    """A moving box, with what is in it written on the side that the angle `degrees` turns to the south."""
    thing = stand(number, x, y, degrees, z)
    v = np.vstack([q.v for q in thing.parts])
    size = np.ptp(v, axis=0)
    if thing.collision is None or not (len(thing.collision.boxes) or len(thing.collision.t)):
        m.solid((x - size[0] / 2, y - size[1] / 2, z), (x + size[0] / 2, y + size[1] / 2, z + size[2]))
    if text:
        n = turn(degrees).T @ (0, -1, 0)
        board(np.array((x, y, z + size[2] * 0.6)) + n * (size[1] / 2 + 0.004), n, size[0] * 0.66, size[0] * 0.33, text, 1.0)
    return thing


# Doors. Each starts at the left end of its doorway.
front_door = p.swap_door('gen_doorext04', 'glazed')
front_door.limits = (-88, 88)
back_door = p.door('barn', (BACK_DOOR[0] - 0.03, -7.648, FLOOR), 0, (-88, 88))
barn_west = p.door('barn', (BARN_DOOR[0] - 0.03, 0.178, FLOOR), 0, (-88, 88))
barn_east = p.door('barn', (BARN_DOOR[1] + 0.03, 0.178, FLOOR), 180, (-88, 88))
p.door('panel', (BATH_DOOR[0] - 0.03, BATH_Y + 0.05, FLOOR), 0)
p.door('worn', (HALL_E + 0.05, BEDROOM_DOOR[1] + 0.03, FLOOR), 270)
p.door('worn', (HALL_E + 0.05, PARLOUR_DOOR[1] + 0.03, FLOOR), 270)

# kitchen: the units along the west wall, the table that stayed
sets.kitchen(p, (WEST, -2.55, FLOOR), 0, units=('fridge', 'sink', 'unit', 'cooker'), style='steel', splash='ah_walltile2',
             things=1, seed=4)
stand(1737, -13.6, -3.35, 0)
for x, y, degrees in ((-14.05, -4.0, -90), (-13.15, -4.05, -98), (-13.5, -2.65, 90)):  # the front of this chair is at its -x
    stand(2636, x, y, degrees)
    m.solid((x - 0.25, y - 0.25, 0), (x + 0.25, y + 0.25, 1.2))
stand(2851, -13.35, -3.3, 30, 0.8)
marked_box(1221, -12.0, -4.6, -90, 'ar_kitchen')
marked_box(1220, -12.05, -5.75, -75)
# bathroom
sets.bathroom(p, (-16.3, SOUTH, FLOOR), 90, width=2.1, mirror='cabinet', tiles=None, towel=(150, 120, 90), seed=6)
# living room
stand(2834, -9.75, -4.9, 90, 0.001)                 # worn rug before the fire
stand(1768, -8.65, -4.95, -90)                      # sofa that looks at the fire
stand(1769, -9.95, -6.75, 140)                      # armchair
marked_box(2912, -10.75, -3.0, 0)
stand(1781, -10.75, -3.0, 58, 0.71)                 # the small television on a crate
marked_box(1221, -7.85, -7.0, -90, 'ar_attic')
# hall
marked_box(1220, -5.35, -5.2, -90, 'ar_annie')
# parlour
marked_box(1220, -0.55, -0.45, -12)
# bedroom
stand(1794, -3.6, -6.55, 90)                        # bed with its head at the hall wall, in the corner under the window
stand(2328, -4.45, -5.25, 90)                       # night stand
m.rod((-4.45, -5.25, 0.72), (-4.45, -5.25, 0.96), 0.014, 'cj_wood_dark')
m.rod((-4.45, -5.25, 0.93), (-4.45, -5.25, 1.13), 0.15, 'ar_sheet', (235, 205, 150), sides=10, caps=False, end_radius=0.09, inside=True)
stand(1741, -0.95, -7.2, 180)                       # chest of drawers
stand(2834, -3.1, -4.4, 0, 0.001)

wardrobe = sets.changing_corner(p, (EAST, PARLOUR_Y - 1.3, FLOOR), 180, width=2.6, behind=1.2, height=H, wall='ah_wpaper12', end='right',
                                door_frame='cj_wood_dark', zone=False, floor=(-1.1, 1.3, 1.9), seed=8)

# lamps on cords in each room
for x, y, columns, spacing, colour in ((-13.55, -3.35, 1, 1, (210, 150, 90)), (-9.3, -3.9, 1, 1, (225, 205, 150)),
                                       (-6.1, -3.8, 1, 1, (225, 205, 150)), (-2.4, -1.5, 1, 1, (190, 190, 175)),
                                       (-3.2, -5.4, 1, 1, (170, 180, 200)), (-16.3, -6.4, 1, 1, (230, 230, 220))):
    sets.ceiling_lamps(p, (x, y, FLOOR), -90, ceiling=H, columns=columns, style='shade', colour=colour, seed=int(-x * 3))
m.make()

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_whet_house')
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_whet_glass')
glass.flags = 0x4  # drawn last

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows. Our copies are
# drawn from 100 m.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and t is not front_door and size > 1.9 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = __import__('copy').copy(t.collision)
        p.model(t, 'ar_whet_far%d' % i)
        t.archive = archive

# ---- the building: its doorways and windows, and the space inside
HOLES = []
for (s, e), glass_y, inner in WINDOWS:
    low, high = sorted((inner - 0.02 if glass_y > inner else inner + 0.02, glass_y + (0.01 if glass_y > inner else -0.01)))
    HOLES.append(((s, low, SILL_Z), (e, high, HEAD_Z)))
DOORWAYS = [((FRONT_DOOR[0], NORTH - 0.02, FLOOR - 0.03), (FRONT_DOOR[1], 0.6, FRONT_TOP)),
            ((FRONT_DOOR[0], 0.6, FLOOR + 0.006), (FRONT_DOOR[1], 0.74, FRONT_TOP)),
            ((BARN_DOOR[0], NORTH - 0.02, FLOOR - 0.03), (BARN_DOOR[1], 0.19, BARN_TOP)),
            ((BARN_DOOR[0], 0.19, FLOOR + 0.006), (BARN_DOOR[1], 0.23, BARN_TOP)),
            ((BACK_DOOR[0], -7.71, FLOOR - 0.03), (BACK_DOOR[1], SOUTH + 0.02, BARN_TOP))]
INSIDE = ((WEST - 0.02, SOUTH - 0.02, FLOOR - 0.1), (EAST + 0.02, NORTH + 0.02, CEILING + 0.01))


def old_window(q, face):
    """A face of one of the painted windows that become real."""
    if q.texture(face) != 'examwind1_lae':
        return False
    middle = building.local(building.world(q.v[q.t[face]])).mean(0)
    return any(s < middle[0] < e and abs(middle[1] - y) < 0.05 and middle[2] < -4.5 for (s, e), y, _ in WINDOWS)


parts = []
for q in building.parts:
    # The black box behind the front door goes too.
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'black64' and not old_window(q, i)])
    for low, high in [INSIDE] + HOLES + DOORWAYS:
        q = cut.part(q, low, high)
    parts.append(q)
# White boards around the front door, in the place of the black edge of the old box.
trim = Mesh()
for (x0, x1), z0, z1 in (((-7.12, FRONT_DOOR[0]), FLOOR, -4.71), ((FRONT_DOOR[1], -5.07), FLOOR, -4.71),
                         (FRONT_DOOR, FRONT_TOP, -4.71)):
    trim.quad([(x0, 0.715, z0), (x1, 0.715, z0), (x1, 0.715, z1), (x0, 0.715, z1)], 'gz_vic3d',
              [(x0, -z0), (x1, -z0), (x1, -z1), (x0, -z1)], (0, 1, 0))
trimmed = trim.part()
colours = building.parts[0]
trimmed.day[:] = np.median(colours.day, 0) if colours.day is not None and len(colours.day) else (160, 160, 160, 255)
trimmed.night[:] = np.median(colours.night, 0) if colours.night is not None and len(colours.night) else (80, 80, 80, 255)
parts.append(trimmed)
solid = building.collision
wide = lambda o: ((o[0][0] - 0.05, o[0][1] - 0.04, o[0][2] - 0.02), (o[1][0] + 0.05, o[1][1] + 0.04, o[1][2]))
for low, high in [((WEST - 0.03, SOUTH - 0.03, FLOOR - 0.04), (EAST + 0.02, NORTH + 0.03, CEILING + 0.02))] + HOLES + [wide(o) for o in DOORWAYS]:
    solid = cut.collision(solid, low, high)
for q in trim.solid:
    solid.add(q, [(0, 1, 2), (0, 2, 3)], int(solid.mat[0]))
p.change_building(parts, solid)

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe and the locks come
p.remove_door('SVCUNT', -1438.72, -1544.58)
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def box_around(x0, y0, x1, y1):
    low, high = p.world((x0, y0, FLOOR - 0.3))[0], p.world((x1, y1, CEILING + 0.3))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*low, *high)


# The save point of the room SVCUNT is slot 5 of the save script, the same for every house with that room.
SAVE_PICKUP, SAVE_POINT = (-0.8, -6.35, FLOOR + 0.9), (-3.3, -4.45, FLOOR + 0.02)
# The faces that CJ can stand before from elsewhere: the hall, the parlour and the yard. East of the bedroom is the closed barn.
save_walls = (((HALL_E, SOUTH), (HALL_E, PARLOUR_Y)), ((HALL_E, PARLOUR_Y + 0.1), (EAST, PARLOUR_Y + 0.1)),
              ((HALL_E, -8.02), (EAST, -8.02)))
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, save_walls, door_corners)
assert math.dist(SAVE_PICKUP[:2], wardrobe.spot[:2]) > saving.REACH + 0.2, 'the wardrobe scene would start a save'
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOORS_ = [front_door, back_door, barn_west, barn_east]
DOOR_LINES = ['Door%d=%d, %s' % (n + 1, t.number, xyz(t.position)) for n, t in enumerate(DOORS_)]
p.ini = '''[Indoor.HouseWhetstone]
Box=%(inside)s
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[SavePoint.HouseWhetstone]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 19: $Property_Bought_Flags[19] = 1, at byte 2912 + 4 * 19)
[LockedDoors.HouseWhetstone]
Bit=2988,0
%(doors)s

[SwingDoors.HouseWhetstone]
%(swing)s, -88,88
''' % {'inside': box_around(WEST, SOUTH, EAST, NORTH), 'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING,
       'doors': '\n'.join(DOOR_LINES), 'swing': DOOR_LINES[0]}  # p.door writes the lines of the other doors
p.ini += wardrobe.zone

# ---- what must work
p.street = p.world((-6.1, 3.0, FLOOR - 0.4))[0]
for low, high in ((( FRONT_DOOR[0], NORTH, FLOOR), (FRONT_DOOR[1], 0.72, FRONT_TOP)),
                  ((BARN_DOOR[0], NORTH, FLOOR), (BARN_DOOR[1], 0.72, BARN_TOP)),
                  ((BACK_DOOR[0], -8.02, FLOOR), (BACK_DOOR[1], SOUTH, BARN_TOP))):
    p.opening(low, high)
for (s, e), glass_y, inner in WINDOWS:
    outer = 0.72 if glass_y > inner else -8.02
    low, high = sorted((inner, outer))
    p.opening((s, low, SILL_Z), (e, high, HEAD_Z))
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(-6.1, -1.2), 'living room': spot(-9.6, -3.9), 'kitchen': spot(-14.9, -2.5),
           'barn doors': spot(-14.1, -0.6), 'bathroom': spot(-15.8, -5.9), 'parlour': spot(-4.0, -1.5),
           'bedroom': spot(-2.0, -4.4), 'wardrobe': p.world(wardrobe.spot)[0], 'save point': spot(*SAVE_POINT[:2]),
           'save icon': spot(*SAVE_PICKUP[:2]), 'behind the house': p.world((-6.1, -9.5, FLOOR - 0.4))[0],
           'before the barn doors': p.world((-14.1, 2.6, FLOOR - 0.4))[0]}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-6.1, -0.8), (-6.1, -6.6), (-9.5, -2.0), (-8.0, -6.6), (-14.1, -0.9), (-13.4, -5.6), (-15.9, -5.9),
                          (-4.1, -1.5), (-1.6, -2.2), (-4.0, -4.0), (-1.6, -6.0))]


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500), columns=2):
    out = Image.new('RGB', (columns * size[0], (len(shots) + columns - 1) // columns * size[1]))
    for i, s in enumerate(shots):
        out.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % columns), size[1] * (i // columns)))
    return out


Z = FLOOR
VIEWS = (((-11.45, -0.3, Z + 1.9), (-16.5, -4.0, Z + 0.7)), ((-16.3, -0.5, Z + 1.9), (-12.0, -5.5, Z + 0.7)),
         ((-7.5, -0.9, Z + 1.85), (-11.0, -5.8, Z + 0.7)), ((-10.9, -1.0, Z + 1.85), (-7.6, -6.0, Z + 0.7)),
         ((-6.1, -0.4, Z + 1.75), (-6.0, -7.0, Z + 1.0)), ((-4.6, -0.3, Z + 1.85), (-1.0, -2.6, Z + 0.6)),
         ((-4.5, -3.4, Z + 1.85), (-1.5, -7.0, Z + 0.6)), ((-0.4, -7.0, Z + 1.85), (-4.5, -5.0, Z + 0.7)),
         ((-6.0, 7.5, Z + 1.3), (-9.0, 0.0, Z + 1.2), 75), ((-8.0, -16.0, Z + 1.7), (-7.0, -7.0, Z + 1.2), 75))
PLAN = ((-8.7, -3.9, 24.0), (-8.7, -3.85, -7.0), 68, CEILING - 0.2)

if __name__ == '__main__':
    # With the argument "views" or "progress" we only draw pictures, so that each run stays short.
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
    elif 'progress' in sys.argv:
        image = Image.new('RGB', (1600, 900), (30, 30, 30))
        image.paste(sheet((VIEWS[8], VIEWS[2], VIEWS[1], VIEWS[6]), (533, 300)).crop((0, 0, 1066, 600)), (0, 0))
        image.paste(sheet((VIEWS[5], VIEWS[4]), (534, 300), 1), (1066, 0))
        image.paste(shot(PLAN[0], PLAN[1], PLAN[2], (1600, 300), PLAN[3]), (0, 600))
        image.save(os.path.join(p.save(), 'progress.png'))
    else:
        problems = sets.clashes(p) + p.check(EYES)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
