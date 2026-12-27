"""The house that the player can buy in Angel Pine, as a house that people walk into. The rooms follow the outside of the
building: its doors, windows, bays and chimney. The surfaces and furniture are those of the game, mostly of the room SVCUNT."""
import copy
import math
import os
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
import txd
from place import Place
import sets

p = Place('HouseAngelPine', 'cxrf_savhus2_', (-2076, -2313), 12140)
building = p.building
# The ground around the house is a large model of the land whose origin is far away.
p.context += [t for t in scene.around(-2076, -2313, 200, height=60) if t.number == 18338]

# All positions are in the frame of the building. The front door and the porch are at -y.
FLOOR, CEILING = -3.77, -1.22
# Inner faces of the outer walls. The house is an L: a wide wing on the left and a deep wing on the right.
LEFT, RIGHT, SPLIT = -6.96, 7.15, 1.35
FRONT, BACK = -5.49, 6.28
FRONT_LEFT, BACK_LEFT = -2.27, 3.46  # the back wall is 1.8 cm in front of the back door, so that their faces do not flicker
DRESSING = -2.58  # the wall between the dressing room (front right) and the living room, from here 0.1 m
BEDROOM = 2.28  # the wall between the living room and the bedroom, from here 0.1 m
BATH_X, BATH_Y = -4.78, 0.85  # the walls of the bathroom in the front left corner, 0.1 m thick
CLOTHES_X = 2.27  # the wall of the changing corner in the dressing room, 0.1 m thick. It ends west of the bay window.
DOOR_TOP = FLOOR + 2.47
OUTER_DOOR_TOP = -1.335  # 3 cm below the top of the doors to the outside

SOURCE = 'svcunthoose'
ROOM_ORIGIN = np.array((2333.0, -1077.0, 1048.0))
vanilla = next(t for t in scene.around(2333, -1074, 30, 6, 1049) if t.name == 'countrysavehouse')
source = vanilla.parts[0]
source_points = vanilla.world(source.v) - ROOM_ORIGIN
for name in sorted({m['texture'] for m in source.materials}):
    p.texture(name, like=(SOURCE, name))
UP = np.array((0.0, 0.0, 1.0))


# ---- textures of our own
def font(size, bold=True):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if bold else 'arial'), size)


def paper(background, draw, size=(256, 256)):
    image = Image.new('RGB', size, background)
    draw(ImageDraw.Draw(image))
    noise = np.random.default_rng(1).normal(0, 7, (size[1], size[0], 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype(np.uint8))


def centred(d, y, text, size, fill, bold=True):
    d.text(((256 - d.textlength(text, font=font(size, bold))) / 2, y), text, font=font(size, bold), fill=fill)


def calendar(d):
    d.rectangle((0, 0, 255, 96), fill=(170, 42, 30))
    centred(d, 8, "CLUCKIN' BELL", 30, (255, 225, 90))
    centred(d, 52, '1992 family calendar', 20, (255, 255, 255), False)
    centred(d, 104, 'DECEMBER', 24, (30, 30, 30))
    for i in range(31):
        x, y = 16 + 33 * ((i + 2) % 7), 138 + 22 * ((i + 2) // 7)
        d.text((x, y), str(i + 1), font=font(15, False), fill=(40, 40, 40))
    d.ellipse((110, 180, 142, 202), outline=(180, 20, 20), width=3)


def note(d):
    for i, text in enumerate(('MILK', 'SPRUNK x2', 'BEANS', 'FIREWOOD', 'FIX THE ROOF!')):
        d.text((18, 22 + 44 * i), text, font=font(30, False), fill=(35, 40, 90))


p.texture('ar_calendar', paper((235, 230, 215), calendar))


def chiliad():
    """A photo of Mount Chiliad taken in the game, on a card with its name."""
    saved = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'HouseAngelPine', 'chiliad.png')
    if not os.path.exists(saved):
        os.makedirs(os.path.dirname(saved), exist_ok=True)
        pictures.photo((-2040, -2250, 60), (-2300, -1650, 330), (472, 390), radius=900, fov=62, lod=True).save(saved)
    card = Image.new('RGB', (512, 512), (232, 224, 204))
    card.paste(Image.open(saved), (20, 20))
    d = ImageDraw.Draw(card)
    d.text(((512 - d.textlength('MOUNT CHILIAD', font=font(48))) / 2, 432), 'MOUNT CHILIAD', font=font(48), fill=(60, 40, 24))
    return card


p.texture('ar_chiliad', chiliad())
p.texture('ar_note', paper((232, 226, 150), note))
p.texture('ar_wood', paper((92, 60, 36), lambda d: [d.line((0, y, 255, y + 6), fill=(74, 46, 28), width=3) for y in range(0, 256, 19)]), plain=True)
p.texture('ar_black', paper((26, 25, 24), lambda d: None, (64, 64)), plain=True)
CREAM = (214, 205, 180)
p.texture('ar_phone', paper(CREAM, lambda d: [d.rectangle((150 + 30 * i, 70 + 34 * j, 170 + 30 * i, 92 + 34 * j), fill=(96, 92, 84)) for i in range(3) for j in range(4)], (256, 256)), plain=True)
p.texture('ar_cream', paper(CREAM, lambda d: None, (64, 64)), plain=True)
p.texture('ar_parka', paper((58, 72, 104), lambda d: [d.line((x, 0, x, 255), fill=(40, 52, 80), width=5) for x in range(20, 256, 60)]), plain=True)
p.texture('ar_jacket', paper((70, 84, 52), lambda d: [d.line((x, 0, x, 255), fill=(52, 62, 40), width=5) for x in range(20, 256, 60)]), plain=True)
p.texture('ar_mat', paper((88, 66, 42), lambda d: (d.rectangle((10, 10, 245, 117), outline=(40, 28, 18), width=8),
                                                  centred(d, 52, 'WIPE YOUR BOOTS', 18, (30, 20, 12))), (256, 128)))

# The window textures of the building, with the glass made see-through. The frames stay as they are.
PANES = {'sw_wind10': [(a, b, c, d) for a, c in ((27, 83), (96, 151), (164, 222), (289, 343), (357, 412), (426, 480))
                       for b, d in ((60, 174), (196, 314), (335, 455))],
         'sw_wind07': [(22, 40, 116, 238), (22, 258, 116, 455), (158, 46, 354, 240), (158, 264, 354, 455), (396, 40, 488, 238),
                       (396, 254, 488, 455)]}
for name, panes in PANES.items():
    image = np.array(txd.image(building.archive, name, 512))
    image[..., 3] = 255
    for x0, y0, x1, y1 in panes:
        inside = image[y0:y1, x0:x1]
        glass = inside[..., :3].mean(2) < 128 if name == 'sw_wind07' else np.ones(inside.shape[:2], bool)
        inside[..., 3][glass] = 55
    p.texture('ar_' + name[3:], Image.fromarray(image, 'RGBA'), plain=True)


class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        """corners go around the rectangle. The face looks along `normal`."""
        c = np.asarray(corners, float)
        uv = np.asarray(uv, float)
        normal = np.asarray(normal, float)
        if abs(normal[2]) < 0.5:
            across = c @ np.cross(UP, normal)  # to the right of someone who looks at the face
            if (across - across.mean()) @ (uv[:, 0] - uv[:, 0].mean()) < -1e-6:
                uv = np.column_stack([uv[:, 0].min() + uv[:, 0].max() - uv[:, 0], uv[:, 1]])
        if np.cross(c[1] - c[0], c[2] - c[0]) @ normal < 0:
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
            self.day.append([min(255, x * k) for x in (92, 86, 77)] + [255])
            self.night.append([min(255, x * k) for x in (58, 50, 37)] + [255])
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


# ---- the walls, floor and ceiling
shell = Mesh()


def band(a, b, normal, low, high, texture, rate_u, v_low, v_high):
    """A strip of wall from a to b (x, y) between two heights."""
    if high - low < 0.005:
        return
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    start = (a[0] + a[1]) * rate_u
    end = start + np.linalg.norm(b - a) * rate_u
    shell.quad([a + UP * low, b + UP * low, b + UP * high, a + UP * high], texture,
               [(start, v_low), (end, v_low), (end, v_high), (start, v_high)], (*normal, 0))


def layers(style):
    """(low, high, texture, repeats per metre, v at low, v at high) from the floor to the ceiling."""
    if style == 'bath':
        return [(FLOOR, FLOOR + 1.45, 'sl_gallerywall1', 1.0, 1.45, 0.0), (FLOOR + 1.45, CEILING, 'mcstraps_wall2', 0.75, 0.75, 0.25)]
    upper = 'ab_flakeywall' if style == 'bed' else 'mcstraps_wall2'
    return [(FLOOR, FLOOR + 0.22, 'ah_fitlhskirting', 1.0, 1.0, 0.0), (FLOOR + 0.22, FLOOR + 1.05, 'ah_pnwainscot12', 1.0, 1.0, 0.28),
            (FLOOR + 1.05, CEILING - 0.14, upper, 0.75, 1.0, 0.45), (CEILING - 0.14, CEILING, 'ah_whtcorn', 0.5, 1.0, 0.0)]


def wall(a, b, normal, style, holes=()):
    """A wall face from a to b with its boards below and its paper above. holes: (from, to, low, high), from and to along the wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
    start, end = sorted((a[axis], b[axis]))
    point = lambda s: (s, a[1]) if axis == 0 else (a[0], s)
    stops = sorted({start, end} | {x for h in holes for x in h[:2] if start < x < end})
    for s, e in zip(stops, stops[1:]):
        hole = next((h for h in holes if h[0] < (s + e) / 2 < h[1]), None)
        for low, high, texture, rate, v0, v1 in layers(style):
            pieces = [(low, high)] if not hole else [(low, min(high, hole[2])), (max(low, hole[3]), high)]
            for z0, z1 in pieces:
                if z1 > z0:
                    v = lambda z: v0 + (v1 - v0) * (z - low) / (high - low)
                    band(point(s), point(e), normal, z0, z1, texture, rate, v(z0), v(z1))


def inner_doorway(axis, at, s, e, top=DOOR_TOP):
    """The inside of a doorway through an inner wall from `at` to at + 0.1, with a wooden frame on both sides."""
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    for value, facing in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((at, value, FLOOR), (at + 0.1, value, FLOOR), (at + 0.1, value, top), (at, value, top))],
                   'ah_fitlhskirting', [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], swap((0, facing, 0)))
    shell.quad([swap(q) for q in ((at, s, top), (at + 0.1, s, top), (at + 0.1, e, top), (at, e, top))],
               'ah_fitlhskirting', [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, -1), False)
    # The frame is a solid board on each side of the wall, so that nobody sees past its edge.
    for x0, x1 in ((at - 0.015, at), (at + 0.1, at + 0.115)):
        for y0, y1, z0, z1 in ((s - 0.07, s, FLOOR, top + 0.07), (e, e + 0.07, FLOOR, top + 0.07), (s, e, top, top + 0.07)):
            low, high = swap((x0, y0, z0)), swap((x1, y1, z1))
            shell.box(low, high, 'ah_fitlhskirting', shade=1.2)


# Openings of the two doors to the outside, 3 cm smaller on each side than the doors.
FRONT_DOOR = (-3.64, -2.206)
BACK_DOOR = (-3.169, -1.735)
BATH_DOOR, DRESSING_DOOR, BEDROOM_DOOR = (-1.09, -0.20), (5.0, 5.89), (1.75, 2.64)
INNER_TOP = FLOOR + 2.07  # the openings of the inner doors, 3 cm inside the doors on each side
door_hole = lambda d, top=DOOR_TOP: (*d, FLOOR - 1, top)

# The windows of the building that are flat on a wall: the axis that goes through the wall, the outer and inner face there,
# (from, to) along the wall, the heights, the texture and its u at `from` and `to`.
WINDOWS = ((0, 7.29, RIGHT, (-2.45, -1.22), (-3.34, -1.30), 'ar_wind10', (0.01, 0.5)),
           (0, 7.29, RIGHT, (2.48, 3.62), (-3.34, -1.30), 'ar_wind10', (0.5, 0.99)),
           (0, -7.10, LEFT, (-0.73, 0.55), (-3.19, -1.30), 'ar_wind10', (0.5, 0.01)),
           (1, 3.62, BACK_LEFT, (-4.93, -3.98), (-2.86, -1.30), 'ar_wind10', (0.99, 0.5)))
# The room sees a window only below its ceiling.
window_hole = lambda i: (*WINDOWS[i][3], WINDOWS[i][4][0], min(WINDOWS[i][4][1], CEILING - 0.14))
# The two bays of the building: from left to right seen on the plan, the corners of their three windows, with u at each end.
BAYS = (dict(wall=FRONT, z=(-3.59, -1.52), mouth=(2.47, 6.04), faces=(((2.47, -5.71), (3.47, -6.60), 0.02, 0.27),
             ((3.54, -6.66), (4.97, -6.66), 0.27, 0.74), ((5.03, -6.60), (6.04, -5.71), 0.75, 0.99))),
        dict(wall=BACK, z=(-3.19, -1.30), mouth=(2.62, 5.88), faces=(((5.88, 6.42), (4.98, 6.72), 0.99, 0.74),
             ((4.98, 6.72), (3.52, 6.72), 0.74, 0.27), ((3.52, 6.72), (2.62, 6.42), 0.27, 0.02))))
bay_hole = lambda bay: (*bay['mouth'], FLOOR - 1, min(bay['z'][1], CEILING - 0.02))

# outer walls
wall((LEFT, FRONT_LEFT), (LEFT, BATH_Y), (1, 0), 'bath', [window_hole(2)])
wall((LEFT, BATH_Y), (LEFT, BACK_LEFT), (1, 0), 'room')
wall((LEFT, FRONT_LEFT), (BATH_X, FRONT_LEFT), (0, 1), 'bath')
wall((BATH_X, FRONT_LEFT), (SPLIT, FRONT_LEFT), (0, 1), 'room', [door_hole(FRONT_DOOR, OUTER_DOOR_TOP)])
wall((LEFT, BACK_LEFT), (SPLIT, BACK_LEFT), (0, -1), 'room', [door_hole(BACK_DOOR, OUTER_DOOR_TOP), window_hole(3)])
wall((SPLIT, BEDROOM), (SPLIT, BACK_LEFT), (-1, 0), 'room')
wall((SPLIT, DRESSING + 0.1), (SPLIT, FRONT_LEFT), (1, 0), 'room')
wall((RIGHT, DRESSING + 0.1), (RIGHT, BEDROOM), (-1, 0), 'room', [window_hole(0)])
wall((RIGHT, BEDROOM + 0.1), (RIGHT, BACK), (-1, 0), 'bed', [window_hole(1)])
wall((SPLIT + 0.1, BACK), (RIGHT, BACK), (0, -1), 'bed', [bay_hole(BAYS[1])])
wall((SPLIT + 0.1, BEDROOM + 0.1), (SPLIT + 0.1, BACK), (1, 0), 'bed')
shell.box((SPLIT, BACK_LEFT, FLOOR), (SPLIT + 0.1, BACK, CEILING), 'ab_flakeywall', faces='x')
wall((SPLIT, FRONT), (SPLIT, DRESSING), (1, 0), 'room')
wall((SPLIT, FRONT), (RIGHT, FRONT), (0, 1), 'room', [bay_hole(BAYS[0])])
wall((RIGHT, FRONT), (RIGHT, DRESSING), (-1, 0), 'room')
# inner walls: dressing room, bedroom, bathroom, changing corner
wall((SPLIT, DRESSING), (RIGHT, DRESSING), (0, -1), 'room', [door_hole(DRESSING_DOOR, INNER_TOP)])
wall((SPLIT, DRESSING + 0.1), (RIGHT, DRESSING + 0.1), (0, 1), 'room', [door_hole(DRESSING_DOOR, INNER_TOP)])
inner_doorway(1, DRESSING, *DRESSING_DOOR, INNER_TOP)
wall((SPLIT, BEDROOM), (RIGHT, BEDROOM), (0, -1), 'room', [door_hole(BEDROOM_DOOR, INNER_TOP)])
wall((SPLIT + 0.1, BEDROOM + 0.1), (RIGHT, BEDROOM + 0.1), (0, 1), 'bed', [door_hole(BEDROOM_DOOR, INNER_TOP)])
inner_doorway(1, BEDROOM, *BEDROOM_DOOR, INNER_TOP)
wall((BATH_X, FRONT_LEFT), (BATH_X, BATH_Y), (-1, 0), 'bath', [door_hole(BATH_DOOR, INNER_TOP)])
wall((BATH_X + 0.1, FRONT_LEFT), (BATH_X + 0.1, BATH_Y + 0.1), (1, 0), 'room', [door_hole(BATH_DOOR, INNER_TOP)])
inner_doorway(0, BATH_X, *BATH_DOOR, INNER_TOP)
wall((LEFT, BATH_Y), (BATH_X, BATH_Y), (0, -1), 'bath')
wall((LEFT, BATH_Y + 0.1), (BATH_X + 0.1, BATH_Y + 0.1), (0, 1), 'room')
shell.box((CLOTHES_X, FRONT, FLOOR), (CLOTHES_X + 0.1, FRONT + 0.001, CEILING), 'ah_fitlhskirting', faces='y')
# The changing scene of the game has its door here. CJ walks behind it, into the corner with the clothes.
CHANGE_DOOR = (-4.774, -3.52)
wall((CLOTHES_X, FRONT), (CLOTHES_X, DRESSING), (-1, 0), 'room', [door_hole(CHANGE_DOOR)])
wall((CLOTHES_X + 0.1, FRONT), (CLOTHES_X + 0.1, DRESSING), (1, 0), 'room', [door_hole(CHANGE_DOOR)])
inner_doorway(0, CLOTHES_X, *CHANGE_DOOR)


def plane(x0, y0, x1, y1, z, texture, rate, normal, step=1.5):
    for x in np.arange(x0, x1 - 1e-6, step):
        for y in np.arange(y0, y1 - 1e-6, step):
            c = [(x, y, z), (min(x + step, x1), y, z), (min(x + step, x1), min(y + step, y1), z), (x, min(y + step, y1), z)]
            shell.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, normal))


AREAS = ((LEFT, FRONT_LEFT, SPLIT, BACK_LEFT), (SPLIT, FRONT, RIGHT, BACK))
plane(BATH_X, FRONT_LEFT, SPLIT, BACK_LEFT, FLOOR, 'ah_wrnplnks', 0.6, 1)
plane(LEFT, BATH_Y, BATH_X, BACK_LEFT, FLOOR, 'ah_wrnplnks', 0.6, 1)
plane(LEFT, FRONT_LEFT, BATH_X, BATH_Y, FLOOR, 'ws_terratiles', 1.0, 1)
plane(*AREAS[1], FLOOR, 'ah_wrnplnks', 0.6, 1)
for area in AREAS:
    plane(*area, CEILING, 'ah_badceil', 0.37, -1)

# ---- the windows: the frame through the wall and the pane, where the outside of the building has them
panes = Mesh()


def pane(a, b, z0, z1, u, texture, normal):
    """The glass with its painted frame, from a to b (x, y). It is seen from both sides."""
    a, b = np.array((*a, 0.0)), np.array((*b, 0.0))
    panes.quad([a + UP * z0, b + UP * z0, b + UP * z1, a + UP * z1], texture,
               [(u[0], -1.01), (u[1], -1.01), (u[1], -1.99), (u[0], -1.99)], normal, True)
    panes.solid.append(panes.solid[-1][::-1])
    # The second face of the pane, with the same picture, so that the frame is in the same place from both sides.
    first = len(panes.v) - 4
    for values in (panes.v, panes.uv, panes.day, panes.night):
        values.extend(values[first:first + 4])
    panes.normal.extend(-q for q in panes.normal[first:first + 4])
    panes.t += [tuple(i + 4 for i in q[::-1]) for q in panes.t[-2:]]
    panes.mat += panes.mat[-2:]


for i, (axis, outer, inner, (s, e), (z0, z1), texture, u) in enumerate(WINDOWS):
    swap = (lambda q: q) if axis == 0 else (lambda q: (q[1], q[0], q[2]))
    facing = 1 if outer > inner else -1  # towards the street
    glass = outer - facing * 0.02
    pane(swap((glass, s, 0))[:2], swap((glass, e, 0))[:2], z0 - 0.02, z1 + 0.02, u, texture, swap((facing, 0, 0)))
    top = window_hole(i)[3]
    for value, side in ((s, 1), (e, -1)):
        shell.quad([swap(q) for q in ((inner, value, z0), (glass, value, z0), (glass, value, top), (inner, value, top))],
                   'ah_fitlhskirting', [(0, 1), (0.15, 1), (0.15, 0), (0, 0)], swap((0, side, 0)), True, 1.3)
    for z, side in ((z0, 1), (top, -1)):
        shell.quad([swap(q) for q in ((inner, s, z), (glass, s, z), (glass, e, z), (inner, e, z))], 'ar_wood',
                   [(0, 0), (0.15, 0), (0.15, 1), (0, 1)], (0, 0, side), True, 1.3)

for bay in BAYS:
    z0, z1 = bay['z']
    top = bay_hole(bay)[3]
    out = -1 if bay['wall'] < 0 else 1
    left, right = bay['mouth']
    corners = [np.array(q) for f in bay['faces'] for q in f[:2]]
    outline = sorted(corners, key=lambda q: q[0])
    # Under the sill of the back bay, the building has a wall behind the mouth, which closes the bay from outside. A seat
    # covers it from the room, and the floor ends there, because beyond it the floor would be seen from outside.
    front = bay['faces'][0][0][1] - 0.01 if out > 0 else None
    # floor and ceiling of the bay, strip by strip from the wall to its windows
    for a, b in zip(outline, outline[1:]):
        for z, texture, side in ((FLOOR, 'ah_wrnplnks', 1), (top, 'ah_badceil', -1)):
            far = (front, front) if front and side == 1 else (a[1], b[1])
            c = [(a[0], bay['wall'], z), (b[0], bay['wall'], z), (b[0], far[1], z), (a[0], far[0], z)]
            shell.quad(c, texture, [(q[0] * 0.6, q[1] * 0.6) for q in c], (0, 0, side), side == 1)
    if front:
        shell.quad([(left, front, FLOOR), (right, front, FLOOR), (right, front, z0), (left, front, z0)], 'ah_pnwainscot12',
                   [(0, 1), (right - left, 1), (right - left, 0.6), (0, 0.6)], (0, -1, 0))
        for a, b in zip(outline, outline[1:]):
            c = [(a[0], front, z0), (b[0], front, z0), (b[0], b[1], z0), (a[0], a[1], z0)]
            shell.quad(c, 'ar_wood', [(q[0] * 0.6, q[1] * 0.6) for q in c], (0, 0, 1))
    for a, b, u0, u1 in bay['faces']:
        along = np.subtract(b, a)
        normal = np.array((-along[1], along[0])) / np.linalg.norm(along)
        if normal[1] * out > 0:
            normal = -normal  # into the room
        pane(np.add(a, 0.02 * normal), np.add(b, 0.02 * normal), z0 - 0.02, z1 + 0.02, (u0, u1), 'ar_wind07', (*-normal, 0))
        for low, high in ((z1, top),) if front else ((FLOOR, z0), (z1, top)):
            band(a, b, normal, low, high, 'ah_pnwainscot12', 1.0, 1.0, 0.6)
    # the posts between the three windows and at the walls
    posts = [((left, bay['wall']), tuple(outline[0])), (tuple(outline[1]), tuple(outline[2])), (tuple(outline[3]), tuple(outline[4])),
             (tuple(outline[-1]), (right, bay['wall']))]
    middle = np.array(((left + right) / 2, bay['wall']))
    for a, b in posts:
        along = np.subtract(b, a)
        if np.linalg.norm(along) < 0.005:
            continue
        normal = np.array((-along[1], along[0])) / np.linalg.norm(along)
        if normal @ (middle - a) < 0:
            normal = -normal
        band(a, b, normal, FLOOR, top, 'ah_fitlhskirting', 1.0, 1.0, 0.0)

# ---- curtains and fireplace, taken from the room of the game
fittings = []


def take(select, change, turn_normal):
    """The faces of the vanilla room for which select(points of one face) is true, moved by change(points)."""
    faces = [i for i in range(len(source.t)) if select(source_points[source.t[i]], source.texture(i))]
    piece = source.keep(faces)
    used = np.unique(source.t[faces])
    piece.v = change(source_points[used])
    piece.normal = turn_normal(piece.normal)
    piece.extension = b''
    fittings.append(piece)


CURTAIN_PARTS = (lambda y: y < 11.6, lambda y: y > 11.6)  # the two curtains of the window of the game, along its wall
rails = []


def curtains(axis, face, facing, frame, low, high, walls=(-99, 99)):
    """A rail just above a window and one curtain at each side of its frame.

    The wall of the room is at `face` on the axis `axis` and faces `facing` (1 or -1) along it. `frame` holds the two sides of the
    window along the wall, and `walls` the faces of the walls that end this wall."""
    n = np.zeros(3)
    n[axis] = facing
    along, side = np.cross(n, UP), 1 - axis
    width = min(0.45, max(0.3, 0.3 * (frame[1] - frame[0])))
    overlap = 0.07  # the cloth covers this much of the frame
    spans = [(frame[0] - width + overlap, frame[0] + overlap), (frame[1] - overlap, frame[1] + width - overlap)]
    spans = [(max(a, walls[0] + 0.005), max(b, walls[0] + 0.2)) if i == 0 else (min(a, walls[1] - 0.2), min(b, walls[1] - 0.005))
             for i, (a, b) in enumerate(spans)]
    if along[side] < 0:
        spans = spans[::-1]  # the first curtain of the game is at the start of the direction `along`
    for part, (a, b) in zip(CURTAIN_PARTS, spans):
        chosen = lambda v, t, part=part: t == 'ah_curtains1' and v[:, 0].mean() > 10 and part(v[:, 1].mean())

        def change(v, a=a, b=b):
            k = (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1])
            q = np.zeros((len(v), 3))
            q[:, side] = (a + b) / 2 + along[side] * (k - 0.5) * (b - a)
            q[:, axis] = face + facing * (0.012 + (12.19 - v[:, 0]) * 0.25)
            q[:, 2] = low + (v[:, 2] - 1.03) * (high - low) / 2.1
            return q
        old = np.array(((0, 1, 0), (-1, 0, 0), (0, 0, 1)), float)
        take(chosen, change, lambda q: q @ old.T @ np.array((along, n, UP)))
    ends = [min(a for a, _ in spans) - 0.02, max(b for _, b in spans) + 0.02]
    corners = np.zeros((2, 3))
    corners[:, side] = max(ends[0], walls[0]), min(ends[1], walls[1])
    corners[:, axis] = face + facing * 0.04, face + facing * 0.065
    corners[:, 2] = high - 0.01, high + 0.015
    rails.append((corners.min(0), corners.max(0)))


# The living room window, the bedroom window and the kitchen window over the sink.
for i, walls, low in ((0, (DRESSING + 0.1, BEDROOM), None), (1, (BEDROOM + 0.1, BACK), None), (3, (LEFT, SPLIT), -2.70)):
    axis, outer, inner, frame, (z0, _), _, _ = WINDOWS[i]
    curtains(axis, inner, 1 if inner > outer else -1, frame, z0 - 0.12 if low is None else low, window_hole(i)[3] + 0.04, walls)
for bay in BAYS:
    walls = (CLOTHES_X + 0.1, RIGHT) if bay['wall'] == FRONT else (SPLIT + 0.1, RIGHT)
    curtains(1, bay['wall'], 1 if bay['wall'] == FRONT else -1, bay['mouth'], max(FLOOR + 0.02, bay['z'][0] - 0.15),
             bay_hole(bay)[3] + 0.04, walls)


def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


# The fireplace stands under the chimney of the building.
FIRE = 1.25
take(lambda v, t: (v.min(0) > (3.3, 14.9, -0.01)).all() and (v.max(0) < (5.3, 15.72, 1.1)).all(),
     lambda v: (v - (4.3, 15.7, 0.02)) @ turn(-90) + (RIGHT - 0.01, FIRE, FLOOR), lambda q: q @ turn(-90))
fire_solid = col.Collision('new', 0)
fire_solid.boxes = [(RIGHT - 0.62, FIRE - 0.93, FLOOR, RIGHT, FIRE + 0.93, FLOOR + 1.05, 0, 0, 0, 0)]
# the chimney breast above it
shell.box((RIGHT - 0.22, FIRE - 0.55, FLOOR + 1.07), (RIGHT, FIRE + 0.55, CEILING), 'fakestone1_la', faces='xyY', rate=0.6, shade=1.2)

# ---- small things of our own
things = Mesh()
things.panel((RIGHT - 0.235, FIRE, FLOOR + 1.72), (-1, 0, 0), 0.66, 0.66, 'ar_chiliad')
things.panel((LEFT + 0.012, 1.55, FLOOR + 1.55), (1, 0, 0), 0.42, 0.52, 'ar_calendar')
# a shelf over the cooker
things.box((LEFT, 1.45, FLOOR + 1.9), (LEFT + 0.24, 2.45, FLOOR + 1.94), 'ar_wood', faces='XyYzZ')
for y, texture, height in ((1.55, 'alumox64', 0.24), (1.85, 'redstuff', 0.17), (2.15, 'alumox64', 0.13)):
    things.box((LEFT + 0.04, y, FLOOR + 1.94), (LEFT + 0.2, y + 0.16, FLOOR + 1.94 + height), texture, faces='XyYZ')
# the telephone on the wall beside the back door: a cream body with keys, the handset on its left and the cord below it
things.box((-1.35, BACK_LEFT - 0.07, FLOOR + 1.3), (-1.13, BACK_LEFT, FLOOR + 1.62), 'ar_cream', faces='xXzZ')
things.panel((-1.24, BACK_LEFT - 0.07, FLOOR + 1.46), (0, -1, 0), 0.22, 0.32, 'ar_phone')
for z0, z1, out in ((1.33, 1.59, 0.105), (1.54, 1.60, 0.13), (1.32, 1.38, 0.13)):  # the grip, the ear and the mouth piece
    things.box((-1.34, BACK_LEFT - out, FLOOR + z0), (-1.28, BACK_LEFT - 0.07, FLOOR + z1), 'ar_cream', shade=1.15)
things.box((-1.318, BACK_LEFT - 0.085, FLOOR + 1.02), (-1.302, BACK_LEFT - 0.07, FLOOR + 1.32), 'ar_black')
things.panel((-0.75, BACK_LEFT - 0.012, FLOOR + 1.45), (0, -1, 0), 0.24, 0.3, 'ar_note')
# a board with coats by the front door
things.box((-1.75, FRONT_LEFT, FLOOR + 1.68), (-0.55, FRONT_LEFT + 0.04, FLOOR + 1.8), 'ar_wood')
for x, low, texture in ((-1.62, 0.82, 'ar_jacket'), (-1.12, 0.95, 'ar_parka')):
    body = [(x, FLOOR + low), (x + 0.4, FLOOR + low), (x + 0.33, FLOOR + 1.68), (x + 0.07, FLOOR + 1.68)]
    for y, facing in ((FRONT_LEFT + 0.16, 1), (FRONT_LEFT + 0.045, -1)):
        things.quad([(a, y, z) for a, z in body], texture, [(0, 1), (1, 1), (1, 0), (0, 0)], (0, facing, 0), False, 1.2)
    for (a, z), (b, w) in zip(body, body[1:] + body[:1]):
        n = np.array((w - z, 0, a - b))
        things.quad([(a, FRONT_LEFT + 0.045, z), (b, FRONT_LEFT + 0.045, w), (b, FRONT_LEFT + 0.16, w), (a, FRONT_LEFT + 0.16, z)],
                    texture, [(0, 0), (1, 0), (1, 0.2), (0, 0.2)], n / np.linalg.norm(n), False, 1.2)
# mats inside both doors
for y0, y1, x in ((FRONT_LEFT + 0.1, FRONT_LEFT + 0.65, -2.91), (BACK_LEFT - 0.65, BACK_LEFT - 0.1, -2.45)):
    things.quad([(x - 0.55, y0, FLOOR + 0.012), (x + 0.55, y0, FLOOR + 0.012), (x + 0.55, y1, FLOOR + 0.012), (x - 0.55, y1, FLOOR + 0.012)],
                'ar_mat', [(0, 1), (1, 1), (1, 0), (0, 0)], (0, 0, 1), False, 1.2)
# a mirror cabinet over the basin, and a towel on the wall
things.box((-5.95, FRONT_LEFT, FLOOR + 1.3), (-5.45, FRONT_LEFT + 0.12, FLOOR + 1.95), 'cj_sheetmetal2', faces='xXYzZ', shade=1.3)
things.box((-5.3, FRONT_LEFT, FLOOR + 0.75), (-4.95, FRONT_LEFT + 0.05, FLOOR + 1.35), 'carp11s', faces='xXYzZ', shade=1.6)
things.box((-5.36, FRONT_LEFT, FLOOR + 1.35), (-4.89, FRONT_LEFT + 0.07, FLOOR + 1.38), 'ar_black')  # the rail of the towel
# the clothes rail at the far end of the changing corner, with a shelf above it
things.box((SPLIT, DRESSING - 0.55, FLOOR + 1.9), (CLOTHES_X, DRESSING, FLOOR + 1.94), 'ar_wood', faces='yzZ')
things.box((SPLIT, DRESSING - 0.3, FLOOR + 1.77), (CLOTHES_X, DRESSING - 0.27, FLOOR + 1.8), 'ar_black', faces='yYzZ')
# the rails of the curtains
for low, high in rails:
    things.box(low, high, 'ar_black')

# the thresholds of the doors to the outside
for (x0, x1), y0, y1 in ((FRONT_DOOR, -2.47, FRONT_LEFT), (BACK_DOOR, BACK_LEFT, 3.66)):
    c = [(x0, y0, FLOOR), (x1, y0, FLOOR), (x1, y1, FLOOR), (x0, y1, FLOOR)]
    shell.quad(c, 'ar_wood', [(q[0], q[1]) for q in c], (0, 0, 1))

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_apine_house')
fitted = dff.merge(fittings)
fire_solid.add_faces(fitted.v, fitted.t, 0)  # the curtains are solid like the wall behind them
p.make([fitted], (0, 0, 0), fire_solid, name='ar_apine_fit')
bits_solid = things.collision()
bits_solid.boxes = [(SPLIT, DRESSING - 0.55, FLOOR, CLOTHES_X, DRESSING, FLOOR + 1.9, 0, 0, 0, 0)]  # nobody walks into the clothes
p.make([things.part()], (0, 0, 0), bits_solid, name='ar_apine_bits')


# ---- furniture and doors of the game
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


# Doors. They start at the left end of their doorway.
front_door = next(t for t in p.context if t.number == 1506 and np.linalg.norm(building.local(t.position)[:2] - (-3.68, -2.37)) < 0.2)
front_door = p.swap_door(front_door.name, 'front')
back_door = p.door('front', (-3.21, 3.54, -3.81), 0, (-88, 88))
p.door('panel', (BATH_X + 0.05, BATH_DOOR[0] - 0.03, FLOOR), 90)
p.door('panel', (BEDROOM_DOOR[0] - 0.03, BEDROOM + 0.05, FLOOR), 0)
p.door('worn', (DRESSING_DOOR[1] + 0.03, DRESSING + 0.05, FLOOR), 180)

# bathroom
stand(2526, -6.45, -1.1, 90)                      # bath tub along the outer wall, under the window
stand(2514, -5.45, 0.55, 0)                       # toilet against the back wall
stand(2523, -5.7, -1.98, 180)                     # basin with its taps under the mirror cabinet, clear of the tub

# kitchen
stand(2147, -5.55, 1.38, 180)                     # fridge against the bathroom wall
stand(2339, -6.54, 1.95, 90)                      # cooker under the shelf
corner = stand(2341, -6.46, 2.97, 90)             # corner
# The inner fronts of the corner of the game have no texture and are plain white. Ours have the wood of the other units,
# with its grain upright, and a handle on the drawer and on the door.
for q in corner.parts:
    bare = [i for i, m in enumerate(q.materials) if not m['texture']]
    if not bare:
        continue
    at = building.local(corner.world(q.v))
    used = np.unique(q.t[np.isin(q.mat, bare)])
    q.uv = np.array(q.uv, float)
    q.uv[used] = np.column_stack([at[used, 0] + at[used, 1], -at[used, 2] - 2.7])  # one metre of front is one texture
    for i in bare:
        q.materials[i]['texture'] = 'cj_shelf_white'
p.model(corner)
knobs = sets.Set(p, 'corner handles', (0, 0, 0), 270, 0)  # turned like this, a set has the coordinates of the building
for low, high in (((-6.15, 2.68, -2.915), (-6.03, 2.695, -2.89)), ((-6.05, 2.68, -3.30), (-6.025, 2.695, -3.08))):
    knobs.mesh.box(low, high, sets.STEEL, (95, 95, 98))
    for end in (low, (high[0] - 0.02, low[1], high[2] - 0.02)):  # the two posts that hold the bar
        knobs.mesh.box((end[0], 2.695, end[2]), (end[0] + 0.02, 2.71, end[2] + 0.02), sets.STEEL, (95, 95, 98), skip='Y')
knobs.mesh.make()
stand(2132, -4.96, 3.07, 0)                       # sink under the small window
stand(2134, -3.68, 3.07, 0)
stand(2821, -3.7, 3.05, 0, FLOOR + 1.06)          # left-over food
stand(2831, -6.55, 2.9, 0, FLOOR + 1.06)          # dirty plates
stand(2112, -0.06, 1.83, 0)                       # dining table
stand(2120, -0.91, 1.83, 180)
stand(2120, 0.79, 1.83, 0)
stand(2120, -0.06, 2.73, 90)
stand(2822, -0.26, 1.78, 0, FLOOR + 0.87)

# living room
stand(1828, 5.4, 0.2, 90, FLOOR - 0.008)          # rug before the fireplace
stand(1764, 3.9, 0.1, 90)                         # couch that faces the fire, clear of the bedroom door
stand(1815, 5.2, 0.2, 0)                          # low table
stand(2328, 6.7, -0.5, -90)                       # stand of the television
stand(1747, 6.7, -0.5, -90, FLOOR + 0.76)

# bedroom
stand(2302, 2.98, 4.96, 90)                       # bed, head at the left wall
stand(2328, 1.75, 6.0, 0)                         # night stand
stand(2329, 4.0, BEDROOM + 0.45, 180)             # wardrobe beside the door, clear of the window
# The wardrobe of the game is a bare block of wood. A gap between two doors, and a handle on each.
wardrobe = sets.Set(p, 'wardrobe doors', (0, 0, 0), 270, 0)  # turned like this, a set has the coordinates of the building
wardrobe.mesh.box((3.994, BEDROOM + 0.86, FLOOR + 0.12), (4.006, BEDROOM + 0.872, FLOOR + 2.18), sets.STEEL, (40, 30, 24), skip='y')
for x in (3.9, 4.1):
    wardrobe.mesh.box((x - 0.015, BEDROOM + 0.867, FLOOR + 1.0), (x + 0.015, BEDROOM + 0.897, FLOOR + 1.22), sets.STEEL, (225, 190, 110))
wardrobe.mesh.make()
stand(2121, 6.7, 4.3, -90)                         # chair with his trousers
stand(2384, 6.7, 4.3, 0, FLOOR + 0.53)
bedside = stand(2842, 3.3, 3.55, 90, FLOOR)                 # bedside rug

# Pictures and a bookshelf on the bare walls of the living room. A frame at 0 degrees looks to -y.
stand(1742, 3.25, DRESSING + 0.3, 180)
for number, x in ((2272, 3.55), (2280, 6.35)):
    stand(number, x, BEDROOM - 0.06, 0, FLOOR + 1.15)
for number, x in ((2282, 1.95), (2269, 4.5)):
    stand(number, x, DRESSING + 0.14, 180, FLOOR + 1.25)

# The dressing room: a chest of drawers with a picture over it, a rug and a chair.
stand(1743, 3.45, DRESSING - 0.42, 0)
stand(2273, 3.45, DRESSING - 0.04, 0, FLOOR + 1.45)
dressing_rug = stand(2842, 4.5, -4.1, 90)
# The two rugs join the model of the things that we make, or the house is over the limit of draw calls.
own, origin = p.set_models[False]
rugs = [own.parts[0]]
for thing in (bedside, dressing_rug):
    p.room.remove(thing)
    for q in thing.parts:
        rugs.append(dff.Part(building.local(thing.world(q.v)) - origin, q.t, q.mat, q.materials, q.uv, q.normal @ thing.rows @ building.rows.T,
                             np.full((len(q.v), 4), 178, np.uint8), np.full((len(q.v), 4), 126, np.uint8), flags=q.flags))
p.texture('gb_rugbedroom02', like=('gb_bedrmrugs01', 'gb_rugbedroom02'))
own.parts = [dff.merge(rugs)]
stand(2120, 6.55, -3.9, 90)

# dressing room: clothes behind the changing wall
for number, x in ((2374, 1.62), (2396, 2.0)):
    stand(number, x, DRESSING - 0.29, 0, FLOOR + 0.92)

# the glass is drawn last
glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_apine_glass')
glass.flags = 0x4  # drawn last
for q in glass.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)

# lamps: a copy of the hanging lamp of the game, so that its glow does not shine through the roof
lamp = stand(2074, 0, 0, 0, 0, middle=False)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
# Each lamp is its own model, because kit/audit.py cannot read two placements of one new model.
for i, (x, y) in enumerate(((-2.6, 0.7), (-5.6, 2.2), (-5.9, -0.9), (4.2, -0.2), (4.3, 4.5), (5.0, -3.9))):
    t = scene.Thing(lamp.name, lamp.archive, p.world((x, y, CEILING - 0.245))[0], building.rows, lamp.parts, copy.copy(lamp.collision), lamp.number)
    p.model(t, 'ar_apine_lamp%d' % i)
    t.archive = lamp.archive  # the textures are those of the lamp of the game
    p.room.append(t)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows. Our copies are
# drawn from 100 m. The doors stay as they are, because the game moves them by their model number.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and t not in p.doors and t is not front_door and size > 2 and assets.models()[t.number][2] < 60:
        archive = t.archive
        t.collision = copy.copy(t.collision)
        p.model(t, 'ar_apine_far%d' % i)
        t.archive = archive

# ---- the building: its doorways and windows, the painted back door and windows, and the space inside
OUT_FRONT = p.room_wall(p.original, 1, -2.44, (-5.5, -3.5), (-4.3, -1.6))
OUT_BACK = p.room_wall(p.original, 1, 3.64, (-6.5, -3.5), (-5.0, -1.6))
SILL = FLOOR - 0.03
INSIDE = [((LEFT - 0.01, FRONT_LEFT - 0.1, FLOOR - 0.1), (SPLIT + 0.02, BACK_LEFT + 0.08, CEILING)),
          ((SPLIT - 0.02, FRONT - 0.06, FLOOR - 0.1), (RIGHT + 0.01, BACK + 0.07, CEILING))]
STREET = ((FRONT_DOOR[0], OUT_FRONT - 0.06, SILL), (FRONT_DOOR[1], FRONT_LEFT + 0.06, OUTER_DOOR_TOP))
YARD = ((BACK_DOOR[0], BACK_LEFT - 0.06, SILL), (BACK_DOOR[1], OUT_BACK + 0.06, OUTER_DOOR_TOP))
HOLES = []
for i, (axis, outer, inner, (s, e), (z0, _), texture, u) in enumerate(WINDOWS):
    low, high = sorted((inner - 0.02 if outer > inner else inner + 0.02, outer + (0.05 if outer > inner else -0.05)))
    top = window_hole(i)[3]
    HOLES.append(((low, s, z0), (high, e, top)) if axis == 0 else ((s, low, z0), (e, high, top)))
for bay in BAYS:
    left, right = bay['mouth']
    y0, y1 = sorted((bay['wall'], bay['wall'] + (-1.0 if bay['wall'] < 0 else 0.36)))
    HOLES.append(((left + 0.1, y0, bay['z'][0]), (right - 0.1, y1, min(bay['z'][1], bay_hole(bay)[3]) - 0.012)))
parts = []
for q in building.parts:
    q = q.keep([i for i in range(len(q.t)) if q.texture(i) not in ('des_adobedoor1', 'sw_wind10', 'sw_wind07')])
    for low, high in INSIDE + HOLES + [STREET, YARD]:
        q = cut.part(q, low, high)
    parts.append(q)
# The front frame starts 1 cm behind the face of the front door, because a frame that sticks out of it shows as a line on it.
parts.append(cut.frame((FRONT_DOOR[0], -2.425, SILL), (FRONT_DOOR[1], FRONT_LEFT, OUTER_DOOR_TOP), 1, 'des_ghotwood1'))
parts.append(cut.frame((BACK_DOOR[0], BACK_LEFT, SILL), (BACK_DOOR[1], OUT_BACK, OUTER_DOOR_TOP), 1, 'des_ghotwood1'))
# A wooden landing behind the back door, a step down to the yard.
landing = Mesh()
LANDING = ((-3.4, 3.67, -4.41), (-1.5, 4.95, FLOOR - 0.25))
landing.box(*LANDING, 'des_ghotwood1', solid=True, faces='xXYZ')
parts.append(landing.part())
solid = building.collision
wide = lambda o: ((o[0][0] - 0.08, o[0][1] - 0.06, o[0][2] - 0.05), (o[1][0] + 0.08, o[1][1] + 0.06, o[1][2]))
for low, high in [((LEFT - 0.01, FRONT_LEFT - 0.05, FLOOR - 0.035), (SPLIT + 0.02, BACK_LEFT + 0.01, CEILING + 0.02)),
                  ((SPLIT - 0.02, FRONT - 0.01, FLOOR - 0.035), (RIGHT + 0.01, BACK + 0.01, CEILING + 0.02)), wide(STREET), wide(YARD)] + HOLES:
    solid = cut.collision(solid, low, high)
# The collision of the building ends at the wall. The bays get their own walls and lid.
for bay in BAYS:
    top = bay_hole(bay)[3] + 0.02
    outline = sorted((q for f in bay['faces'] for q in f[:2]), key=lambda q: q[0])
    ring = [(bay['mouth'][0], bay['wall']), *outline, (bay['mouth'][1], bay['wall'])]
    for a, b in zip(ring, ring[1:]):
        for quad in ([(*a, FLOOR), (*b, FLOOR), (*b, top), (*a, top)], [(a[0], bay['wall'], top), (b[0], bay['wall'], top), (*b, top), (*a, top)]):
            solid.add(np.array(quad), [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], int(solid.mat[0]))
for q in landing.solid:
    solid.add(q, [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], int(solid.mat[0]))
# The model also stands in Fort Carson, so this one gets a copy with its own number, and Open San Andreas swaps it.
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_apine_shell')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas: the teleport goes, the save point, the wardrobe and the locks come
p.remove_door('SVCUNT', -2075.91, -2312.55)
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
at = lambda x, y, z: xyz(p.world((x, y, z))[0])


def box_around(cx, cy, half_x, half_y, z0, z1):
    q = p.world((cx, cy, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (q[0] - half_x, q[1] - half_y, building.position[2] + z0, q[0] + half_x, q[1] + half_y, building.position[2] + z1)


def turned_box(x0, y0, x1, y1):
    """A box for [Indoor.]: straight sides around its middle, then turned by Rotation."""
    c = p.world(((x0 + x1) / 2, (y0 + y1) / 2, 0))[0]
    return '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (c[0] - (x1 - x0) / 2, c[1] - (y1 - y0) / 2, building.position[2] + FLOOR - 0.3,
                                               c[0] + (x1 - x0) / 2, c[1] + (y1 - y0) / 2, building.position[2] + CEILING + 0.3)


# The changing scene of the game has the arrangement of CJ's house, around the hinge of its door.
HINGE = (CLOTHES_X + 0.05, -4.9, FLOOR + 1.177)
CAMERA = (HINGE[0] + 2.47, HINGE[1] + 0.09, HINGE[2] - 0.084)
# The game needs an upright box, and the house is turned. This one covers most of the floor before the changing wall and no spot in
# another room or outside. CJ has to stay in it until the script of the scene is loaded.
# The scene starts when he is within 1 m of its spot, 0.84 m before the changing wall.
WARDROBE_BOX = (CLOTHES_X + 1.73, -4.1, 1.30, 1.46)
ROTATION = (ANGLE + 90) % 360  # the x of the scene goes along the y of the building
# The save point of the room SVCUNT is slot 5 of the save script.
SAVE_PICKUP, SAVE_POINT = (5.4, 4.6, FLOOR + 0.9), (3.0, 3.4, FLOOR + 0.02)
# The faces of the bedroom walls that CJ can stand before from elsewhere: the yard, with the bay, and the living room.
back_bay = [BAYS[1]['faces'][0][0], *(face[1] for face in BAYS[1]['faces'])]
bedroom_walls = [((SPLIT, BEDROOM), (RIGHT, BEDROOM)), ((WINDOWS[1][1], BEDROOM), (WINDOWS[1][1], back_bay[0][1])),
                 ((WINDOWS[1][1], back_bay[0][1]), back_bay[0]), *zip(back_bay, back_bay[1:]),
                 (back_bay[-1], (SPLIT, back_bay[-1][1])), ((SPLIT, BEDROOM), (SPLIT, back_bay[-1][1]))]
door_corners = [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts])
                                               for t in p.doors + [back_door, front_door])]
saving.check(SAVE_PICKUP, SAVE_POINT, bedroom_walls, door_corners)

away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
DOOR_LINES = ['Door%d=%d, %s' % (n + 1, t.number, xyz(t.position)) for n, t in enumerate((front_door, back_door))]
p.ini = '''[Indoor.HouseAngelPine]
Box=%(left)s
Rotation=%(angle).2f
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Indoor.HouseAngelPineWing]
Box=%(right)s
Rotation=%(angle).2f
Name=SVCUNT
Audio=svcunt
Sky=12
Windows=1

[Zone.HouseAngelPineWardrobe]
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

[SavePoint.HouseAngelPine]
Slot=5
Pickup=%(pickup)s
Point=%(point)s,%(heading).1f
Vanilla=2342.873,-1063.939,1048.523,2339.254,-1063.86,1048.023,90.773
Radius=60

; shut until the house is bought (property 22: $Property_Bought_Flags[22] = 1)
[LockedDoors.HouseAngelPine]
Bit=3000,0
%(doors)s

[SwingDoors.HouseAngelPine]
%(swing)s
''' % {'left': turned_box(LEFT, FRONT_LEFT, SPLIT, BACK_LEFT), 'right': turned_box(SPLIT, FRONT, RIGHT, BACK), 'angle': ANGLE % 180,
       'wardrobe': box_around(*WARDROBE_BOX, FLOOR - 0.3, CEILING), 'rotation': ROTATION, 'hinge': at(*HINGE), 'camera': at(*CAMERA),
       'pickup': at(*SAVE_PICKUP), 'point': at(*SAVE_POINT), 'heading': HEADING, 'doors': '\n'.join(DOOR_LINES),
       'swing': DOOR_LINES[0] + ', -88,88'}  # p.door writes the line of the back door

# ---- what must work
p.street = p.world((-2.9, -7.6, FLOOR - 0.55))[0]
p.opening((FRONT_DOOR[0], OUT_FRONT, SILL), (FRONT_DOOR[1], FRONT_LEFT, OUTER_DOOR_TOP))
p.opening((BACK_DOOR[0], BACK_LEFT, SILL), (BACK_DOOR[1], OUT_BACK, OUTER_DOOR_TOP))
for (axis, outer, inner, *_), (low, high) in zip(WINDOWS, HOLES):
    low, high = list(low), list(high)
    low[axis], high[axis] = sorted((inner, outer))
    p.opening(tuple(low), tuple(high), axis)
# The bays reach out past the collision of the building, so they are openings too, as far out as their brick base.
for bay in BAYS:
    low, high = sorted((-6.78 if bay['wall'] < 0 else 6.766, bay['wall']))
    p.opening((bay['mouth'][0] - 0.1, low, FLOOR + 0.25), (bay['mouth'][1] + 0.1, high, bay_hole(bay)[3]))
p.explain('des_ghotwood1 on ar_apine_shell is mirrored', 'plain boards without text, inside the two doorways and on the landing')
p.explain('sill: no floor or ground', 'the two bays are windows, not doors: there is a floor inside them and open air outside')
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'inside the front door': spot(-2.9, -1.5), 'kitchen': spot(-4.6, 2.0), 'bathroom': spot(-5.55, -0.7),
           'living room by the fire': spot(5.6, -0.6), 'bedroom': spot(3.6, 3.6), 'save point': spot(SAVE_POINT[0], SAVE_POINT[1]), 'save icon': spot(SAVE_PICKUP[0], SAVE_PICKUP[1]),
           'wardrobe': spot(4.5, -4.1), 'corner behind the changing wall': spot(1.8, -4.1), 'table side of the back door': spot(-2.4, 2.6),
           'behind the house': p.world((-2.45, 5.4, FLOOR - 0.55))[0]}
eye = lambda x, y: p.world((x, y, FLOOR + 1.65))[0]
EYES = [eye(*q) for q in ((-2.9, -1.0), (-2.45, 2.3), (-4.6, 1.8), (-5.6, -0.8), (3.9, -1.0), (4.0, 3.8), (5.3, -3.6), (2.6, -3.9))]
DOORS = ()


def shot(eye_at, target, fov=85, size=(800, 500), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 500)):
    image = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        image.paste(shot(s[0], s[1], s[2] if len(s) > 2 else 85, size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return image


VIEWS = (((-2, -17, -1.0), (0, -3, -2.3), 70), ((-3, 15, 0.0), (0, 3, -2.5), 70), ((-0.5, -1.7, -2.0), (-5.5, 2.6, -2.9)),
         ((1.6, -1.8, -2.0), (6.5, 1.6, -3.0)), ((1.8, 2.7, -2.0), (6.0, 5.2, -3.1)), ((6.8, -2.9, -1.9), (2.4, -5.0, -2.9)),
         ((-5.0, -1.9, -1.8), (-6.4, 0.3, -3.2)), ((0.3, 0.5, 14.0), (0.3, 0.55, -3), 62, CEILING - 0.1))

if __name__ == '__main__':
    # With the argument "views" we only draw the sheet of views, so that each run stays short.
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
    else:
        problems = p.check(EYES, DOORS)
        print('\n'.join(problems) or 'every check passed')
        print(p.save())
        print(p.ini)
