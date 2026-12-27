"""The house that the player can buy in Blueberry, as a flat that people walk into. It is the upper floor at the south end of the
apartment block: the front door and two small windows are on the walkway, the other windows and a bay look east and south.
The surfaces and furniture are those of the game."""
import copy
import math
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw

import assets
import col
import cut
import dff
import pictures
import saving
import scene
import txd
from place import Place
import sets

p = Place('HouseBlueberry', 'sw_apartments02', (207, -112), 12360)
building = p.building
# The lit windows that the block shows at night are a model of their own, drawn from both sides. Over our south and kitchen
# windows they would be a wall of light that nobody can look out of, so those two are taken out of it.
nights = next(t for t in p.context if t.name == 'ce_nitewindows2')
night_parts = nights.parts
for low, high in (((11.3, -10.2, 0.0), (13.5, -9.8, 1.75)), ((14.2, -4.45, 0.0), (14.5, -2.55, 1.75))):
    night_parts = [cut.part(q, low, high, **p.in_building(nights)) for q in night_parts]
nights_cut = scene.Thing(nights.name, nights.archive, nights.position, nights.rows, night_parts, nights.collision, nights.number,
                         nights.quaternion)
p.context[p.context.index(nights)] = nights_cut

# All positions are in the frame of the building, which is not turned: x is east, y is north.
FLOOR, CEILING = -0.55, 2.05  # the floor of the walkway, and 2.60 m above it
# Inner faces of the outer walls. The outer faces are at x 6.34 and 14.34 and y -10.01 and -2.01.
WEST, EAST, SOUTH, NORTH = 6.57, 14.22, -9.89, -2.13
SOUTH_ROOMS = (-7.2, -7.1)  # the wall between the two rooms in the south and the living room
DRESSING = 10.45  # east face of the dressing room, the bedroom starts 0.1 m further
BATH_X, BATH_Y = 8.9, (-4.55, -4.45)  # the walls of the bathroom in the north-west corner
BOOTH_X = 9.2  # the middle of the wall of the changing corner
UP = np.array((0.0, 0.0, 1.0))

# ---- surfaces of the game, from its other rooms
SURFACES = {
    'ah_wpaper12': 'sweetsmain', 'ah_blu_paper2': 'svlamid', 'ah_wpaper7': 'bigsfsave', 'ah_walltile4': 'svvgmid',
    'ltgreenwallc1': 'svsfsm', 'ah_greencarp': 'bigsfsave', 'ah_flroortile8': 'savesfmid', 'ab_tile1': 'sweetsmain',
    'carpet3kb': 'svlamid', 'mp_diner_wood': 'burg_1', 'whiteceil_int': 'svvgmid', 'cj_wood5': 'cj_office', 'cj_wood1': 'gf1',
    'ah_blucurtain': 'svbits', 'motel_curt1': 'sweetsmain', 'curtain_sink2': 'gf1',
}
FOUND = None


def surface(name):
    """A texture of the game. The list above says where it was found; assets finds the exact archive."""
    global FOUND
    archive = SURFACES[name]
    if name not in txd.load(archive):
        if FOUND is None:
            import json
            FOUND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseBlueberry', 'tmp', 'tex.json')))
        archive = FOUND[name]
    p.texture(name, like=(archive, name))


for name in SURFACES:
    surface(name)

# ---- textures of our own
# The window of the building, with the glass made see-through. The white frames stay. In texture points of 512 x 512:
image = np.array(Image.fromarray(txd.image(building.archive, '4winscurt_law', 512)).resize((512, 512), Image.LANCZOS))
image[..., 3] = 255
for x0, y0, x1, y1 in ((12, 24, 120, 181), (12, 192, 120, 496), (138, 24, 246, 496), (266, 24, 375, 496), (394, 24, 500, 257),
                       (394, 268, 500, 496)):
    image[y0:y1, x0:x1, 3] = 60
p.texture('ar_bb_window', Image.fromarray(image, 'RGBA'), plain=True)


def noisy(background, size=(64, 64), amount=6):
    base = np.full((size[1], size[0], 3), background, float)
    noise = np.random.default_rng(2).normal(0, amount, (size[1], size[0], 1))
    return Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8))


p.texture('ar_bb_black', noisy((28, 27, 26)), plain=True)
p.texture('ar_bb_metal', noisy((150, 152, 150)), plain=True)


def county_map():
    """The part of the map of the game around Blueberry, as a folded road map with its title."""
    from PIL import ImageFont
    low, high, size = (-500, -650), (900, 400), (480, 360)
    sheet = Image.new('RGB', (512, 440), (226, 218, 194))
    sheet.paste(pictures.state_map(low, high, size), (16, 64))
    d = ImageDraw.Draw(sheet)
    big = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 40)
    title = 'RED COUNTY ROADS'
    d.text(((512 - d.textlength(title, font=big)) / 2, 12), title, font=big, fill=(70, 40, 26))
    small = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 24)
    x, y = pictures.on_map(206, -112, low, high, size)
    d.ellipse((16 + x - 7, 64 + y - 7, 16 + x + 7, 64 + y + 7), outline=(200, 20, 20), width=4)
    d.text((16 + x + 12, 64 + y - 14), 'BLUEBERRY', font=small, fill=(255, 255, 255), stroke_width=3, stroke_fill=(30, 30, 30))
    for k in (184, 344):
        d.line((k, 56, k, 428), fill=(200, 192, 170), width=2)
    return sheet.resize((512, 512), Image.LANCZOS)


p.texture('ar_bb_map', county_map())


class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        """corners go around the rectangle. The face looks along `normal`."""
        c, uv = np.asarray(corners, float), np.asarray(uv, float)
        normal = np.asarray(normal, float) / np.linalg.norm(normal)
        if abs(normal[2]) < 0.5:
            across = c @ np.cross(UP, normal)  # to the right of someone who looks at the face
            if (across - across.mean()) @ (uv[:, 0] - uv[:, 0].mean()) < -1e-6:
                uv = np.column_stack([uv[:, 0].min() + uv[:, 0].max() - uv[:, 0], uv[:, 1]])
        if np.cross(c[2] - c[0], c[3] - c[1]) @ normal < 0:  # the diagonals, because two corners may be the same
            c, uv = c[::-1], uv[::-1]
        if texture not in self.textures:
            self.textures.append(texture)
        base = len(self.v)
        for q, t in zip(c, uv):
            # Darker towards the floor and the ceiling, as in the rooms of the game.
            k = shade * (0.82 + 0.18 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.6)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (96, 90, 80)] + [255])
            self.night.append([min(255, x * k) for x in (60, 52, 38)] + [255])
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.textures.index(texture)] * 2
        if solid:
            self.solid.append(c)

    def box(self, low, high, texture, solid=False, rate=1.0, faces='xXyYzZ', shade=1.0):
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
            uv = [((q[a] - low[a]) * rate, (high[b] - q[b]) * rate) for q in corners]
            self.quad(corners, texture, uv, normal, solid, shade)

    def panel(self, centre, normal, width, height, texture):
        """A picture on a wall: all of the texture on one rectangle."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, False, 1.25)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'house')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
        return c


# ---- the windows of the building
# name: the axis that goes through its wall, where the glass is, the inner face of our wall, (from, to) along the wall, the heights,
# and the u of the window texture at `from` and `to`.
WINDOWS = {
    'dressing': (0, 6.45, WEST, (-9.36, -7.98), (0.51, 1.45), (1.5, 1.0)),
    'bathroom': (0, 6.45, WEST, (-3.59, -3.09), (0.73, 1.58), (1.0, 0.75)),
    'bedroom': (0, 14.33, EAST, (-9.33, -7.70), (0.14, 1.60), (0.25, 0.75)),
    'kitchen': (0, 14.33, EAST, (-4.30, -2.68), (0.14, 1.60), (0.5, 1.0)),
    'south': (1, -10.0, SOUTH, (11.46, 13.36), (0.14, 1.60), (0.0, 0.5)),
}
# The bay: the corners of its three windows, with u at each end. Its mouth is in the east wall.
MOUTH = (-7.03, -4.98)
BAY_Z = (0.14, 1.60)
BAY = (((14.57, -6.98), (15.28, -6.86), 0.0, 0.25), ((15.52, -6.39), (15.52, -5.62), 0.25, 0.5), ((15.28, -5.16), (14.57, -5.02), 0.75, 0.5))
# The outline of the bay from the south end of its mouth to the north end, on the outside of the building.
OUTLINE = [(14.34, -7.03), (14.57, -6.98), (15.28, -6.86), (15.52, -6.81), (15.52, -6.39), (15.52, -5.62), (15.52, -5.20),
           (15.28, -5.16), (14.57, -5.02), (14.34, -4.98)]

# The front door is the one of the game at this building. The opening is 3 cm smaller on each side than the door.
DOOR = (-6.51, -5.07)
DOOR_TOP = 1.91
INNER_TOP = FLOOR + 2.07  # the openings of the inner doors
BATH_DOOR, BEDROOM_DOOR = (7.55, 8.44), (10.65, 11.54)
ARCH, ARCH_TOP = (7.05, 8.55), FLOOR + 2.25  # the dressing room has no door
# The changing scene of the game has its door here. CJ walks behind it, into the corner with the clothes.
HINGE = (BOOTH_X, -7.80, FLOOR + 1.177)
CHANGE_DOOR = (HINGE[1] - 1.38, HINGE[1] - 0.126)

# ---- walls, floors and ceiling
shell = Mesh()


def layers(style):
    """(low, high, texture, repeats per metre) from the floor to the ceiling."""
    skirting = (FLOOR, FLOOR + 0.12, 'cj_wood5', 2.0)
    cornice = (CEILING - 0.07, CEILING, 'cj_wood5', 2.0)
    if style == 'bath':
        return [(FLOOR, FLOOR + 1.55, 'ah_walltile4', 1.25), (FLOOR + 1.55, CEILING, 'ltgreenwallc1', 0.5)]
    paper = {'living': ('ah_wpaper12', 0.8), 'bed': ('ah_blu_paper2', 0.8), 'dress': ('ah_wpaper7', 0.9)}[style]
    return [skirting, (FLOOR + 0.12, CEILING - 0.07, *paper), cornice]


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b (x, y). holes: (from, to, low, high), from and to along the wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    across = np.abs(np.asarray(normal[:2], float))
    if min(across) > 0:
        axis = 0 if across[1] > across[0] else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s: a + (b - a) * (s - a[axis]) / (b[axis] - a[axis])
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate in layers(style):
            for z0, z1 in [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]:
                if z1 - z0 < 0.005:
                    continue
                c = [(*point(s), z0), (*point(e), z0), (*point(e), z1), (*point(s), z1)]
                thin = texture == 'cj_wood5'
                uv = [(q[axis] * rate, (high - q[2]) / (high - low) if thin else -q[2] * rate) for q in c]
                shell.quad(c, texture, uv, (*normal[:2], 0))


def doorway(axis, at, depth, s, e, top):
    """The inside of a doorway through an inner wall from `at` to at + depth along `axis`, with a wooden frame on both sides."""
    q = lambda d, v, z: (d, v, z) if axis == 0 else (v, d, z)
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([q(at, value, FLOOR), q(at + depth, value, FLOOR), q(at + depth, value, top), q(at, value, top)], 'cj_wood1',
                   [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], q(0, facing, 0))
    shell.quad([q(at, s, top), q(at + depth, s, top), q(at + depth, e, top), q(at, e, top)], 'cj_wood1',
               [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False)
    # The frame is a solid board on each side of the wall, so that nobody sees past its edge.
    for d0, d1 in ((at - 0.015, at), (at + depth, at + depth + 0.015)):
        for v0, v1, z0, z1 in ((s - 0.07, s, FLOOR, top + 0.07), (e, e + 0.07, FLOOR, top + 0.07), (s, e, top, top + 0.07)):
            shell.box(q(d0, v0, z0), q(d1, v1, z1), 'cj_wood1', shade=1.2)


door_hole = lambda d, top: (*d, FLOOR - 1, top)
hole = lambda name: (*WINDOWS[name][3], *WINDOWS[name][4])
bay_mouth = (*MOUTH, FLOOR - 1, CEILING + 1)

# living room, kitchen and entrance
wall((WEST, SOUTH_ROOMS[1]), (WEST, BATH_Y[0]), (1, 0), 'living', [door_hole(DOOR, DOOR_TOP)])
wall((WEST, BATH_Y[0]), (BATH_X + 0.1, BATH_Y[0]), (0, -1), 'living', [door_hole(BATH_DOOR, INNER_TOP)])
wall((BATH_X + 0.1, BATH_Y[0]), (BATH_X + 0.1, NORTH), (1, 0), 'living')
wall((BATH_X + 0.1, NORTH), (EAST, NORTH), (0, -1), 'living')
wall((EAST, NORTH), (EAST, MOUTH[1]), (-1, 0), 'living', [hole('kitchen')])
wall((EAST, MOUTH[0]), (EAST, SOUTH_ROOMS[1]), (-1, 0), 'living')
wall((WEST, SOUTH_ROOMS[1]), (EAST, SOUTH_ROOMS[1]), (0, 1), 'living', [door_hole(ARCH, ARCH_TOP), door_hole(BEDROOM_DOOR, INNER_TOP)])
# bathroom
wall((WEST, BATH_Y[1]), (WEST, NORTH), (1, 0), 'bath', [hole('bathroom')])
wall((WEST, NORTH), (BATH_X, NORTH), (0, -1), 'bath')
wall((BATH_X, BATH_Y[1]), (BATH_X, NORTH), (-1, 0), 'bath')
wall((WEST, BATH_Y[1]), (BATH_X, BATH_Y[1]), (0, 1), 'bath', [door_hole(BATH_DOOR, INNER_TOP)])
doorway(1, BATH_Y[0], 0.1, *BATH_DOOR, INNER_TOP)
# dressing room and its changing corner
wall((WEST, SOUTH), (WEST, SOUTH_ROOMS[0]), (1, 0), 'dress', [hole('dressing')])
wall((WEST, SOUTH), (BOOTH_X - 0.05, SOUTH), (0, 1), 'dress')
wall((BOOTH_X + 0.05, SOUTH), (DRESSING, SOUTH), (0, 1), 'dress')
wall((WEST, SOUTH_ROOMS[0]), (BOOTH_X - 0.05, SOUTH_ROOMS[0]), (0, -1), 'dress', [door_hole(ARCH, ARCH_TOP)])
wall((BOOTH_X + 0.05, SOUTH_ROOMS[0]), (DRESSING, SOUTH_ROOMS[0]), (0, -1), 'dress')
wall((DRESSING, SOUTH), (DRESSING, SOUTH_ROOMS[0]), (-1, 0), 'dress')
doorway(1, SOUTH_ROOMS[0], 0.1, *ARCH, ARCH_TOP)
wall((BOOTH_X - 0.05, SOUTH), (BOOTH_X - 0.05, SOUTH_ROOMS[0]), (-1, 0), 'dress', [door_hole(CHANGE_DOOR, FLOOR + 2.47)])
wall((BOOTH_X + 0.05, SOUTH), (BOOTH_X + 0.05, SOUTH_ROOMS[0]), (1, 0), 'dress', [door_hole(CHANGE_DOOR, FLOOR + 2.47)])
doorway(0, BOOTH_X - 0.05, 0.1, *CHANGE_DOOR, FLOOR + 2.47)
# bedroom
wall((DRESSING + 0.1, SOUTH), (DRESSING + 0.1, SOUTH_ROOMS[0]), (1, 0), 'bed')
wall((DRESSING + 0.1, SOUTH), (EAST, SOUTH), (0, 1), 'bed', [hole('south')])
wall((EAST, SOUTH), (EAST, SOUTH_ROOMS[0]), (-1, 0), 'bed', [hole('bedroom')])
wall((DRESSING + 0.1, SOUTH_ROOMS[0]), (EAST, SOUTH_ROOMS[0]), (0, -1), 'bed', [door_hole(BEDROOM_DOOR, INNER_TOP)])
doorway(1, SOUTH_ROOMS[0], 0.1, *BEDROOM_DOOR, INNER_TOP)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.5):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal))


KITCHEN_Y = -3.9  # the tiles of the kitchen floor start here
plane(WEST, SOUTH_ROOMS[1], EAST, BATH_Y[0], FLOOR, 'ah_greencarp', 0.7, 1)
plane(BATH_X + 0.1, BATH_Y[0], EAST, KITCHEN_Y, FLOOR, 'ah_greencarp', 0.7, 1)
plane(BATH_X + 0.1, KITCHEN_Y, EAST, NORTH, FLOOR, 'ah_flroortile8', 1.4, 1)
plane(WEST, BATH_Y[1], BATH_X, NORTH, FLOOR, 'ab_tile1', 1.0, 1)
plane(WEST, SOUTH, DRESSING, SOUTH_ROOMS[0], FLOOR, 'mp_diner_wood', 0.6, 1)
plane(DRESSING + 0.1, SOUTH, EAST, SOUTH_ROOMS[0], FLOOR, 'carpet3kb', 0.8, 1)
plane(WEST, SOUTH_ROOMS[1], EAST, NORTH, CEILING, 'whiteceil_int', 0.5, -1)
plane(WEST, SOUTH, EAST, SOUTH_ROOMS[0], CEILING, 'whiteceil_int', 0.5, -1)
# the floor in the arch and in the doorways
for x0, x1, y0, y1, texture in ((*ARCH, *SOUTH_ROOMS, 'mp_diner_wood'), (*BEDROOM_DOOR, *SOUTH_ROOMS, 'carpet3kb'),
                                (*BATH_DOOR, *BATH_Y, 'ab_tile1'), (BOOTH_X - 0.05, BOOTH_X + 0.05, *CHANGE_DOOR, 'mp_diner_wood')):
    plane(x0, y0, x1, y1, FLOOR, texture, 0.6, 1)

# the front door has a wooden lining and frame inside, like the inner doors
for y, side in ((DOOR[0] + 0.018, 1), (DOOR[1] - 0.018, -1)):
    shell.quad([(6.455, y, FLOOR), (WEST, y, FLOOR), (WEST, y, DOOR_TOP), (6.455, y, DOOR_TOP)], 'cj_wood1',
               [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], (0, side, 0), False)
shell.quad([(6.455, DOOR[0], DOOR_TOP - 0.018), (WEST, DOOR[0], DOOR_TOP - 0.018), (WEST, DOOR[1], DOOR_TOP - 0.018),
            (6.455, DOOR[1], DOOR_TOP - 0.018)], 'cj_wood1', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False)
for y0, y1, z0, z1 in ((DOOR[0] - 0.07, DOOR[0] + 0.02, FLOOR, DOOR_TOP + 0.07), (DOOR[1] - 0.02, DOOR[1] + 0.07, FLOOR, DOOR_TOP + 0.07),
                       (DOOR[0] + 0.02, DOOR[1] - 0.02, DOOR_TOP - 0.02, DOOR_TOP + 0.07)):
    shell.box((WEST, y0, z0), (WEST + 0.015, y1, z1), 'cj_wood1', faces='XyYzZ', shade=1.2)

# ---- the glass, and the reveal of each window through the wall
panes = Mesh()


def pane(a, b, z0, z1, u, normal):
    """The glass with its frame, from a to b (x, y). It is seen from both sides."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    panes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], 'ar_bb_window',
               [(u[0], 0.999), (u[1], 0.999), (u[1], 0.0), (u[0], 0.0)], normal, True)
    panes.solid.append(panes.solid[-1][::-1])
    # The second face of the pane, with the same picture, so that the frame is in the same place from both sides.
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]


for axis, glass, inner, (s, e), (z0, z1), u in WINDOWS.values():
    q = lambda d, v, z=0.0: (d, v, z) if axis == 0 else (v, d, z)
    out = 1 if glass > inner else -1  # towards the street
    # uv of the pane follows the building: u[0] at `s`. quad() mirrors a picture that would read backwards, so give it the
    # corners in the order in which someone outside reads them.
    pane(q(glass, s)[:2], q(glass, e)[:2], z0, z1, u, q(out, 0))
    for value, side in ((s, 1), (e, -1)):
        shell.quad([q(inner, value, z0), q(glass, value, z0), q(glass, value, z1), q(inner, value, z1)], 'cj_wood1',
                   [(0, 1), (0.15, 1), (0.15, 0), (0, 0)], q(0, side), True, 1.3)
    for z, side in ((z0, 1), (z1, -1)):
        shell.quad([q(inner, s, z), q(glass, s, z), q(glass, e, z), q(inner, e, z)], 'cj_wood1',
                   [(0, 0), (0.15, 0), (0.15, 1), (0, 1)], (0, 0, side), True, 1.3)

# ---- the bay
ring = [np.array(q) for q in OUTLINE]
middle = np.array((14.5, sum(MOUTH) / 2))


def inward(a, b):
    n = np.array((a[1] - b[1], b[0] - a[0])) / np.linalg.norm(b - a)
    return n if n @ (middle - a) > 0 else -n


# The inner face of the bay is 8 cm inside its outline.
normals = [inward(a, b) for a, b in zip(ring, ring[1:])]
inner_ring = [np.array((EAST, MOUTH[0]))]
for i in range(1, len(ring) - 1):
    n = normals[i - 1] + normals[i]
    inner_ring.append(ring[i] + 0.08 * n / (1 + normals[i - 1] @ normals[i]))
inner_ring.append(np.array((EAST, MOUTH[1])))
for i, (a, b) in enumerate(zip(inner_ring, inner_ring[1:])):
    is_window = any(np.allclose(ring[i], w[0]) for w in BAY)
    n = inward(a, b) if np.linalg.norm(b - a) > 1e-3 else normals[i]
    for low, high, texture, rate in layers('living'):
        for z0, z1 in [(low, high)] if not is_window else [(low, min(high, BAY_Z[0])), (max(low, BAY_Z[1]), high)]:
            if z1 - z0 > 0.005:
                length = np.linalg.norm(b - a)
                shell.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], texture, [(0, -z0 * rate), (length * rate, -z0 * rate),
                           (length * rate, -z1 * rate), (0, -z1 * rate)], (*n, 0))
for a, b, u0, u1 in BAY:
    a, b = np.array(a), np.array(b)
    n = inward(a, b)
    i = next(i for i, q in enumerate(ring) if np.allclose(q, a))
    ia, ib = inner_ring[i], inner_ring[i + 1]
    # The glass is set back into the wall, and ends on the sides of the reveal.
    ga, gb = a + 0.55 * (ia - a), b + 0.55 * (ib - b)
    pane(ga, gb, *BAY_Z, (u0, u1), (*-n, 0))
    z0, z1 = BAY_Z
    for z, side in ((z0, 1), (z1, -1)):
        shell.quad([(*ia, z), (*ib, z), (*b, z), (*a, z)], 'cj_wood1', [(0, 0), (1, 0), (1, 0.1), (0, 0.1)], (0, 0, side), True, 1.3)
    for q0, q1, other in ((ia, a, ib), (ib, b, ia)):
        t = (other - q0) / np.linalg.norm(other - q0)
        shell.quad([(*q0, z0), (*q1, z0), (*q1, z1), (*q0, z1)], 'cj_wood1', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], (*t, 0), True, 1.3)
# floor and ceiling of the bay, strip by strip from the mouth out to its windows
for a, b in zip(inner_ring, inner_ring[1:]):
    for z, texture, side in ((FLOOR, 'ah_greencarp', 1), (CEILING, 'whiteceil_int', -1)):
        if abs(b[1] - a[1]) > 1e-3:
            c = [(EAST, a[1], z), (EAST, b[1], z), (b[0], b[1], z), (a[0], a[1], z)]
            shell.quad(c, texture, [(q[0] * 0.7, q[1] * 0.7) for q in c], (0, 0, side), side == 1)

# ---- curtains, computed from their windows
drapes, rails = Mesh(), []


def curtains(name, texture, walls, width=0.42, drop=0.14):
    """A rail above a window and a pleated curtain at each side. walls: where the wall of the window ends, along the wall."""
    axis, glass, face, (s, e), (z0, z1), _ = WINDOWS[name]
    facing = 1 if glass < face else -1  # into the room
    q = lambda d, v, z: (face + facing * d, v, z) if axis == 0 else (v, face + facing * d, z)
    over = min(0.09, 0.06 * (e - s))  # the cloth covers this much of the window
    spans = [(max(s - width + over, walls[0] + 0.02), s + over), (e - over, min(e + width - over, walls[1] - 0.02))]
    low, high = max(FLOOR + 0.03, z0 - drop), min(CEILING - 0.09, z1 + 0.09)
    for a, b in spans:
        folds = max(4, int(round((b - a) / 0.07)))
        points = [(a + (b - a) * k / folds, 0.035 if k % 2 == 0 else 0.085) for k in range(folds + 1)]
        for (v0, d0), (v1, d1) in zip(points, points[1:]):
            n = np.array((v1 - v0, -(d1 - d0))) * (1, 1)
            normal = q(n[0], 0, 0) if False else None
            # the normal of the fold, towards the room
            dn, vn = v1 - v0, -(d1 - d0)
            normal = (facing * dn, vn, 0) if axis == 0 else (vn, facing * dn, 0)
            c = [q(d0, v0, low), q(d1, v1, low), q(d1, v1, high), q(d0, v0, high)]
            u0, u1 = (v0 - a) / (b - a), (v1 - a) / (b - a)
            for side in (1, -1):
                drapes.quad(c, texture, [(u0, 1), (u1, 1), (u1, 0), (u0, 0)], np.multiply(normal, side), False,
                            1.35 if d0 < d1 else 1.15)
        drapes.solid.append(np.array([q(0.06, a, low), q(0.06, b, low), q(0.06, b, high), q(0.06, a, high)])[::facing if axis else -facing])
    ends = (spans[0][0] - 0.03, spans[1][1] + 0.03)
    corners = np.array((q(0.0, max(ends[0], walls[0]), high - 0.01), q(0.095, min(ends[1], walls[1]), high + 0.02)))
    rails.append((corners.min(0), corners.max(0)))


curtains('dressing', 'motel_curt1', (SOUTH, SOUTH_ROOMS[0]))
curtains('bathroom', 'curtain_sink2', (BATH_Y[1], NORTH), 0.22, 0.1)
curtains('bedroom', 'ah_blucurtain', (SOUTH, SOUTH_ROOMS[0]))
curtains('south', 'ah_blucurtain', (DRESSING + 0.1, EAST))
curtains('kitchen', 'curtain_sink2', (MOUTH[1], NORTH))

# ---- small things of our own
things = Mesh()
# the road map on the wall of the bathroom, seen from the entrance
things.panel((7.02, BATH_Y[0] - 0.012, FLOOR + 1.55), (0, -1, 0), 0.78, 0.78, 'ar_bb_map')
# a board with hooks and two jackets beside the front door
for name, colour in (('ar_bb_denim', (62, 80, 110)), ('ar_bb_canvas', (132, 102, 62))):
    p.texture(name, noisy(colour, (64, 64), 11), plain=True)
things.box((WEST, -5.03, FLOOR + 1.68), (WEST + 0.035, -4.59, FLOOR + 1.77), 'cj_wood5')
for y, low, texture in ((-5.02, 0.86, 'ar_bb_canvas'), (-4.82, 1.0, 'ar_bb_denim')):
    body = [(y, FLOOR + low), (y + 0.21, FLOOR + low), (y + 0.17, FLOOR + 1.68), (y + 0.04, FLOOR + 1.68)]
    front, back = WEST + 0.13, WEST + 0.04
    things.quad([(front, a, z) for a, z in body], texture, [(0, 1), (1, 1), (1, 0), (0, 0)], (1, 0, 0), False, 1.2)
    for (a, z), (b, w) in zip(body, body[1:] + body[:1]):
        things.quad([(back, a, z), (back, b, w), (front, b, w), (front, a, z)], texture, [(0, 0), (1, 0), (1, 0.2), (0, 0.2)],
                    (0, w - z, a - b), False, 1.2)
# a mirror cabinet over the basin, and a towel rail beside it
things.box((BATH_X - 0.13, -3.77, FLOOR + 1.25), (BATH_X, -3.23, FLOOR + 1.9), 'ar_bb_metal', faces='xyYzZ', shade=1.35)
# the tall mirror of the dressing room, on the north part of the changing wall
things.box((BOOTH_X - 0.075, -7.82, FLOOR + 0.28), (BOOTH_X - 0.05, -7.32, FLOOR + 1.88), 'cj_wood5', faces='xyYzZ')
things.box((BOOTH_X - 0.078, -7.78, FLOOR + 0.32), (BOOTH_X - 0.075, -7.36, FLOOR + 1.84), 'ar_bb_metal', faces='x', shade=1.35)
# the clothes rail at the south end of the changing corner, with a shelf above it
things.box((BOOTH_X + 0.05, SOUTH, FLOOR + 1.9), (DRESSING, SOUTH + 0.5, FLOOR + 1.94), 'cj_wood1', faces='YzZ')
things.box((BOOTH_X + 0.05, SOUTH + 0.27, FLOOR + 1.6), (DRESSING, SOUTH + 0.3, FLOOR + 1.63), 'ar_bb_black', faces='yYzZ')
# the rails of the curtains
for low, high in rails:
    things.box(low, high, 'ar_bb_black')
# the telephone on the kitchen wall beside the window, with its cord
p.texture('ar_bb_cream', noisy((214, 203, 170)), plain=True)
things.box((13.45, NORTH - 0.06, FLOOR + 1.3), (13.65, NORTH, FLOOR + 1.6), 'ar_bb_cream', shade=1.3)
things.box((13.47, NORTH - 0.11, FLOOR + 1.34), (13.53, NORTH - 0.06, FLOOR + 1.57), 'ar_bb_cream', shade=1.05)
for z in (FLOOR + 1.34, FLOOR + 1.52):  # the two ends of the handset
    things.box((13.46, NORTH - 0.13, z), (13.54, NORTH - 0.11, z + 0.06), 'ar_bb_cream', shade=0.8)
things.box((13.495, NORTH - 0.085, FLOOR + 1.12), (13.505, NORTH - 0.075, FLOOR + 1.34), 'ar_bb_black')

# the threshold of the front door
c = [(6.34, DOOR[0], FLOOR), (WEST, DOOR[0], FLOOR), (WEST, DOOR[1], FLOOR), (6.34, DOOR[1], FLOOR)]
shell.quad(c, 'cj_wood1', [(q[0], q[1]) for q in c], (0, 0, 1))

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_bberry_house')
p.make([drapes.part()], (0, 0, 0), drapes.collision(), name='ar_bberry_drapes')
bits_solid = things.collision()
# nobody walks into the clothes
bits_solid.boxes = [(BOOTH_X + 0.05, SOUTH, FLOOR, DRESSING, SOUTH + 0.52, FLOOR + 1.9, 0, 0, 0, 0),
                    # the television has no collision of its own
                    (11.95, SOUTH_ROOMS[1] + 0.1, FLOOR + 0.75, 12.85, SOUTH_ROOMS[1] + 0.6, FLOOR + 1.4, 0, 0, 0, 0)]
p.make([things.part()], (0, 0, 0), bits_solid, name='ar_bberry_bits')


# ---- furniture and doors of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=FLOOR, middle=True):
    """A model of the game, turned counter-clockwise. With middle, (x, y) is the middle of its outline and z its underside."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    at = np.array((x, y, z), float)
    if middle:
        v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
        at -= (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2])
    thing.position = p.world(at)[0]
    p.room.append(thing)
    return thing


def hang(number, x, y, degrees, z):
    """A picture or a head on a wall: (x, y) is the middle of its back, z its underside. Degrees turn its front from -y."""
    t = stand(number, x, y, degrees, z)
    v = np.vstack([q.v for q in t.parts]) @ turn(degrees)
    front = np.array((0, -1, 0)) @ turn(degrees)
    t.position = t.position + front * (np.ptp(v @ front) / 2 + 0.008)
    return t


# Doors. They start at the left end of their doorway.
front_door = next(t for t in p.context if t.number == 1536 and np.linalg.norm(building.local(t.position)[:2] - (6.4, -6.55)) < 0.2)
p.door('panel', (BATH_DOOR[0] - 0.03, sum(BATH_Y) / 2, FLOOR), 0)
p.door('panel', (BEDROOM_DOOR[0] - 0.03, sum(SOUTH_ROOMS) / 2, FLOOR), 0)

# kitchen along the north wall: fridge, sink, cooker
stand(2147, 9.52, NORTH - 0.43, 0)
stand(2013, 11.02, NORTH - 0.5, 0, FLOOR + 0.15)
stand(2017, 12.52, NORTH - 0.5, 0)
stand(2831, 10.45, NORTH - 0.55, 0, FLOOR + 1.07)          # dirty plates
sets.tap(p, (11.55, NORTH - 0.1, FLOOR + 1.024), 270, reach=0.22, high=0.2)  # behind the two basins of the sink
stand(2856, 9.4, -4.85, 0, FLOOR + 0.87)                    # milk, on the table

# the table between the entrance and the living room
stand(2112, 9.85, -5.0, 0)
stand(1811, 8.95, -5.0, 180)
stand(1811, 10.75, -5.0, 0)
stand(2848, 9.85, -5.0, 0, FLOOR + 0.87)                   # what is left of a pizza

# living room: the sofa turns its back to the kitchen and looks at the television
stand(1763, 12.4, -4.6, 0)
stand(2328, 12.4, SOUTH_ROOMS[1] + 0.42, 180)
stand(2317, 12.4, SOUTH_ROOMS[1] + 0.34, 180, FLOOR + 0.75)
stand(2834, 12.4, -5.7, 0, FLOOR + 0.005)                  # rug
stand(2253, 13.75, -6.7, 0)                                # a plant in the corner beside the television
hang(2269, 12.4, SOUTH_ROOMS[1], 180, FLOOR + 1.5)         # a lake, above the television
hang(2268, 9.45, SOUTH_ROOMS[1], 180, FLOOR + 1.4)         # the cat of whoever lived here
hang(1736, BATH_X + 0.1, -3.45, 90, FLOOR + 1.5)           # a stag over the way into the kitchen

# bathroom: tub under the north wall, toilet under the window, basin below the mirror cabinet
stand(2519, 7.7, NORTH - 0.5, 0)
stand(2514, WEST + 0.31, -3.7, 90)
stand(2523, BATH_X - 0.3, -3.5, -90)

# dressing room
stand(2021, 7.55, SOUTH + 0.27, 180)                       # chest of drawers
stand(2121, 6.92, -7.52, 90)                              # chair with folded jeans
stand(2384, 6.92, -7.52, 0, FLOOR + 0.53)
for number, x in ((2374, 9.5), (2390, 9.72), (2378, 9.94)):
    stand(number, x, SOUTH + 0.29, 90, FLOOR + 0.68)
stand(2842, 7.9, -8.45, 0, FLOOR + 0.004)                  # rug
hang(2261, 7.55, SOUTH, 180, FLOOR + 1.25)                 # a bridge of San Fierro, over the chest

# bedroom: the head of the bed is at the wall of the living room
stand(1794, 13.19, SOUTH_ROOMS[0] - 1.19, 0)                 # no board at its foot, which is by the south window
stand(2331, 11.9, SOUTH_ROOMS[0] - 0.33, 0)
bedside = stand(2107, 11.9, SOUTH_ROOMS[0] - 0.33, 0, FLOOR + 0.67)
# Its glow would shine through the walls, and inside its shade the game cannot test for that. So it is a copy without a glow.
bedside.parts = copy.deepcopy(bedside.parts)
for q in bedside.parts:
    b = bytearray(q.extension)
    for o, kind in dff.effects(q.extension):
        if kind == 0:
            struct.pack_into('<f', b, o + 32, 0.0)
    q.extension = bytes(b)
archive = bedside.archive
p.model(bedside, 'ar_bberry_bedlamp')
bedside.archive = archive
hang(2273, 13.19, SOUTH_ROOMS[0], 0, FLOOR + 1.4)
stand(2844, 11.35, -9.25, 20, FLOOR + 0.005)               # clothes on the floor

# the glass is drawn last
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_bberry_glass')
glass.flags = 0x4
for q in glass.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)

# lamps: copies of the hanging lamp of the game, so that its glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0, middle=False)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
LAMPS = ((9.9, -5.0), (12.6, -5.6), (11.4, -3.1), (7.75, -3.15), (7.9, -8.55), (12.2, -8.4))
# Each lamp is its own model, because kit/audit.py cannot read two placements of one new model.
for i, (x, y) in enumerate(LAMPS):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, CEILING - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision),
                    lamp.number)
    p.model(t, 'ar_bberry_lamp%d' % i)
    t.archive = lamp.archive
    p.room.append(t)

# Large furniture of the game is only drawn from a short way off, and people would see it appear behind the windows. Our copies are
# drawn from 100 m.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and size > 2 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_bberry_far%d' % i)
        t.archive = archive

# ---- the building: its doorway and windows, the dark space behind the door, and the space inside
OUT_FRONT = 6.34
SILL = FLOOR - 0.03
HOLES = [((6.25, DOOR[0], SILL), (6.62, DOOR[1], DOOR_TOP))]
for axis, glass_at, inner, (s, e), (z0, z1), _ in WINDOWS.values():
    low, high = sorted((glass_at + (0.06 if glass_at > inner else -0.06), inner))
    HOLES.append(((low, s, z0), (high, e, z1)) if axis == 0 else ((s, low, z0), (e, high, z1)))
HOLES += [((15.45, -6.39, BAY_Z[0]), (15.6, -5.62, BAY_Z[1])), ((14.57, -7.02, BAY_Z[0]), (15.28, -6.82, BAY_Z[1])),
          ((14.57, -5.19, BAY_Z[0]), (15.28, -4.99, BAY_Z[1])), ((14.25, -6.8, SILL), (15.4, -5.21, CEILING - 0.01))]
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) != 'black16'])
    for low, high in [((WEST - 0.02, SOUTH - 0.02, FLOOR - 0.03), (EAST + 0.02, NORTH + 0.02, CEILING))] + HOLES:
        q = cut.part(q, low, high)
    parts.append(q)
# The front frame starts 1 cm behind the face of the front door, because a frame that sticks out of it shows as a line on it.
parts.append(cut.frame((OUT_FRONT + 0.08, DOOR[0], SILL), (WEST, DOOR[1], DOOR_TOP), 0, 'sjmrufhus3', uv=0.4))
solid = building.collision
for low, high in (((WEST - 0.01, SOUTH - 0.01, FLOOR - 0.035), (EAST + 0.01, NORTH + 0.01, CEILING + 0.02)),
                  ((6.335, DOOR[0] - 0.08, FLOOR - 0.035), (6.6, DOOR[1] + 0.08, DOOR_TOP)),
                  ((EAST - 0.02, -7.1, FLOOR - 0.035), (15.6, -4.75, CEILING + 0.02))):
    solid = cut.collision(solid, low, high)
both = [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)]
material = int(solid.mat[0])
# The bay gets walls of its own, and the frame of the door is solid.
for a, b in zip(ring, ring[1:]):
    solid.add(np.array([(*a, FLOOR - 0.04), (*b, FLOOR - 0.04), (*b, CEILING + 0.02), (*a, CEILING + 0.02)]), both, material)
solid.add(np.array([(14.34, -7.03, CEILING + 0.02), (15.52, -7.03, CEILING + 0.02), (15.52, -4.98, CEILING + 0.02),
                    (14.34, -4.98, CEILING + 0.02)]), both, material)
for y in (DOOR[0], DOOR[1]):
    solid.add(np.array([(OUT_FRONT, y, FLOOR), (WEST, y, FLOOR), (WEST, y, DOOR_TOP), (OUT_FRONT, y, DOOR_TOP)]), both, material)
solid.add(np.array([(OUT_FRONT, DOOR[0], DOOR_TOP), (WEST, DOOR[0], DOOR_TOP), (WEST, DOOR[1], DOOR_TOP),
                    (OUT_FRONT, DOOR[1], DOOR_TOP)]), both, material)
p.change_building(parts, solid)

# ---- Open San Andreas: the teleport goes; the save point, the wardrobe and the lock come
p.remove_door('SVCUNT', 206.8, -112.54)
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def box(x0, y0, x1, y1, z0=FLOOR - 0.3, z1=CEILING + 0.3):
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (*p.world((x0, y0, z0))[0], *p.world((x1, y1, z1))[0])


# The changing scene of the game has the arrangement of CJ's house, around the hinge of its door. Here it is turned by 270 degrees:
# the camera looks east at the changing wall.
CAMERA = (HINGE[0] - 2.47, HINGE[1] - 0.09, HINGE[2] - 0.084)
ROTATION = 270
# The scene starts when CJ is within 1 m of its spot, 0.84 m before the changing wall.
TRIGGER = (HINGE[0] - 0.84, HINGE[1] - 0.75)
# The save point of the room SVCUNT is slot 5 of the save script.
SAVE_PICKUP, SAVE_POINT = (14.8, -5.7, FLOOR + 0.9), (12.9, -3.62, FLOOR + 0.02)
# The game takes the icon through walls. These are the faces that look away from the room with the icon: into the bedroom, the
# dressing room and the bathroom, onto the walkway and to the north. The other walls of the bay have only air behind them.
save_walls = (((DRESSING + 0.1, SOUTH_ROOMS[0]), (EAST, SOUTH_ROOMS[0])), ((WEST, SOUTH_ROOMS[0]), (DRESSING, SOUTH_ROOMS[0])),
              ((WEST, BATH_Y[1]), (BATH_X, BATH_Y[1])), ((BATH_X, BATH_Y[1]), (BATH_X, NORTH)),
              ((6.34, -10.01), (6.34, -2.01)), ((6.34, -2.01), (14.34, -2.01)))
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, save_walls, door_corners)
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINE = 'Door1=%d, %s' % (front_door.number, xyz(front_door.position))
p.ini = '''[Indoor.HouseBlueberry]
Box=%(inside)s
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Indoor.HouseBlueberryBay]
Box=%(bay)s
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Zone.HouseBlueberryWardrobe]
Interior=CHANGER
Area=14
Shop=
Box=%(wardrobe)s
Rotation=%(rotation).3f
Anchor=257.403,-39.117,1002.212, %(hinge)s
Sub1Box=256.2,-42.3, 257.2,-41.2
Sub1Anchor=256.4005,-42.1216,1002.128, %(camera)s
Virtual=WARROBE
Aware=INTMAN
SceneObject=2877
SceneHide1=15399, %(hinge)s

[SavePoint.HouseBlueberry]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 31: $Property_Bought_Flags[31] = 1, at byte 2912 + 4 * 31)
[LockedDoors.HouseBlueberry]
Bit=3036,0
%(door)s

[SwingDoors.HouseBlueberry]
%(door)s, -88,88
''' % {'inside': box(WEST, SOUTH, EAST, NORTH), 'bay': box(EAST, MOUTH[0], 15.5, MOUTH[1]),
       'wardrobe': box(WEST - 0.1, SOUTH - 0.05, DRESSING, SOUTH_ROOMS[0], FLOOR - 0.3, CEILING), 'rotation': ROTATION,
       'hinge': at(*HINGE), 'camera': at(*CAMERA), 'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING,
       'door': DOOR_LINE}

# ---- the mirrors: over the basin and in the dressing room
def mirror(name, x, left, right, z0, z1):
    """A real mirror on a face at x that looks west. left and right are the y of its sides for who looks into it."""
    p.mirror(name, [p.world((x, y, z))[0] for y, z in ((left, z0), (right, z0), (right, z1), (left, z1))], 2.2)


mirror('HouseBlueberryBath', BATH_X - 0.135, -3.27, -3.73, FLOOR + 1.29, FLOOR + 1.86)
mirror('HouseBlueberryDressing', BOOTH_X - 0.08, -7.36, -7.78, FLOOR + 0.32, FLOOR + 1.84)

# ---- what must work
p.street = p.world((5.3, -5.8, FLOOR + 0.1))[0]
p.opening((OUT_FRONT, DOOR[0], SILL), (WEST, DOOR[1], DOOR_TOP), 0)
for axis, glass_at, inner, (s, e), (z0, z1), _ in WINDOWS.values():
    outer = {6.45: 6.34, 14.33: 14.34, -10.0: -10.01}[glass_at]
    low, high = sorted((outer, inner))
    p.opening((low, s, z0) if axis == 0 else (s, low, z0), (high, e, z1) if axis == 0 else (e, high, z1), axis)
p.opening((EAST, MOUTH[0], BAY_Z[0]), (15.52, MOUTH[1], BAY_Z[1]), 0)
# The two windows at the slanted sides of the bay. Each has its own direction: x along the window, y into the room.
for a, b, _, _ in (BAY[0], BAY[2]):
    along = np.array((b[0] - a[0], b[1] - a[1], 0.0))
    length = np.linalg.norm(along)
    along /= length
    p.openings.append({'low': (0.0, 0.0, BAY_Z[0]), 'high': (length, 0.09, BAY_Z[1]), 'axis': 1,
                       'rows': np.array((along, np.cross(UP, along), UP)), 'origin': building.position + (*a, 0.0)})
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(7.5, -5.8), 'kitchen': spot(11.0, -3.5), 'bathroom': spot(7.7, -3.65),
           'sofa': spot(12.4, -5.5), 'dressing room': spot(7.8, -8.0), 'wardrobe': spot(*TRIGGER),
           'changing corner': spot(9.7, -8.6), 'bedroom': spot(11.1, -8.4), 'save point': spot(*SAVE_POINT[:2]),
           'save icon': spot(*SAVE_PICKUP[:2])}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((7.3, -5.8), (10.0, -3.7), (13.4, -3.6), (12.5, -5.7), (14.6, -5.9), (7.9, -3.5), (7.8, -8.2),
                          (11.0, -8.6), (9.7, -6.2))]
DOORS = (front_door.name,)


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None, things_=None):
    return scene.picture(things_ or p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov,
                         cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500)):
    out = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        out.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return out


Z = FLOOR
PROGRESS = ((10.4, -6.05, 11.9), (10.4, -6.0, Z), 66, CEILING - 0.05)
VIEWS = (((-1.0, -6.0, 1.4), (6.4, -6.0, 0.7), 65), ((24, -6.0, 1.8), (14.3, -6.0, 0.7), 65),
         ((6.8, -6.6, Z + 1.7), (11.5, -3.6, Z + 1.0)), ((13.9, -3.4, Z + 1.7), (9.5, -6.5, Z + 0.9)),
         ((7.2, -5.2, Z + 1.75), (13.0, -6.6, Z + 0.8)), ((10.5, -7.6, Z + 1.7), (13.6, -9.4, Z + 0.7)),
         ((6.75, -7.35, Z + 1.75), (9.2, -9.2, Z + 0.8)), ((8.7, -4.0, Z + 1.8), (6.8, -2.6, Z + 0.5)), PROGRESS)

if __name__ == '__main__':
    # With the argument "views" we only draw the pictures, so that each run stays short.
    if 'views' in sys.argv:
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseBlueberry')
        sheet(VIEWS).save(os.path.join(folder, 'views.png'))
        shot(*PROGRESS[:3], (1600, 900), PROGRESS[3]).save(os.path.join(folder, 'progress.png'))
    else:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        p.changed[nights_cut.name] = nights_cut  # after the checks, which compare a changed model with the building
        print(p.save())
        print(p.ini)
