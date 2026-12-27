"""CJ's trailer in the trailer park of Angel Pine, as a trailer that people walk into.

The rooms have the real size of the outside, so the game's trailer room (4.2 x 13.7 m) does not fit. We build our own, 3.34 x 11.5 m,
with the textures and many pieces of that room (kb_tr_*). From the front: living room with the sofas, the kitchen bar, then the door and
kitchen, and the bedroom.

Only this trailer changes: the model is used all over the map, so the changed one has its own number, and `Swap` of Open San Andreas
puts it in the place of this one. All positions are in the frame of the building."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import checks
import col
import cut
import dff
import music
import pictures
import saving
import scene
import txd
from place import Place
import sets

p = Place('TrailerAngelPine', 'trailer_large2_01', (-2045, -2522), 12320)
building = p.building
UP = np.array((0.0, 0.0, 1.0))

LEFT, RIGHT, FRONT, BACK = -1.67, 1.67, -5.57, 5.92  # inner faces of the walls
FLOOR, CEILING = 0.47, 2.62  # the porch deck is at 0.45
WALL_X = 1.75  # outer face of the long walls
PARTITION = 2.25  # the wall of the bedroom, from here 0.1 m
BEDROOM_DOOR = (0.11, 1.00)
DOOR = (-0.615, 0.275)  # the front door along y. The painted door is from -0.70 to 0.36, with its frame at both sides
DOOR_TOP = 2.47

# ---- the room of the game, for its textures and pieces
game = {t.name: t for t in scene.around(0, 0, 15, 2, 999) if t.name.startswith('kb_tr')}
GAME_Z = 998.43  # this height of the room of the game comes to our height 0
for t in game.values():
    for q in t.parts:
        for m in q.materials:
            p.texture(m['texture'], like=(t.archive, m['texture']))

p.texture('ar_black', Image.new('RGB', (32, 32), (24, 23, 22)), plain=True)
p.texture('ar_steel', Image.new('RGB', (32, 32), (150, 150, 146)), plain=True)

# the textures of the two kinds of window of the trailer, with the glass made see-through
for name, new, panes in (('trail_win', 'ar_twin', [(28, 36, 478, 162), (28, 196, 478, 322), (28, 354, 478, 482)]),
                         ('trail_win2', 'ar_twin2', [(62, 62, 240, 246), (266, 62, 450, 246), (62, 266, 240, 452), (266, 266, 450, 452)])):
    image = np.array(txd.image(building.archive, name, 512))
    image[..., 3] = 255
    for x0, y0, x1, y1 in panes:
        image[y0:y1, x0:x1, 3] = 60
    p.texture(new, Image.fromarray(image, 'RGBA'), plain=True)

photo_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'TrailerAngelPine', 'grove.png')
if not os.path.exists(photo_file):
    os.makedirs(os.path.dirname(photo_file), exist_ok=True)
    pictures.photo((2455, -1668, 22), (2505, -1690, 13), (472, 344), radius=120, fov=65).save(photo_file)
card = Image.new('RGB', (512, 512), (228, 220, 200))
card.paste(Image.open(photo_file), (20, 20))
draw = ImageDraw.Draw(card)
large = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 46)
draw.text(((512 - draw.textlength('GROVE STREET', font=large)) / 2, 420), 'GROVE STREET', font=large, fill=(62, 42, 26))
p.texture('ar_grove', card)


class Mesh:
    """Flat faces with textures, in the frame of the building, with collision when asked."""

    def __init__(self):
        self.v, self.t, self.uv, self.normal, self.day, self.night, self.mat, self.textures, self.solid = [], [], [], [], [], [], [], [], []

    def quad(self, corners, texture, uv, normal, solid=True, shade=1.0):
        c, uv, normal = np.asarray(corners, float), np.asarray(uv, float), np.asarray(normal, float)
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
            k = shade * (0.8 + 0.2 * min(1.0, max(0.0, min(q[2] - FLOOR, CEILING - q[2] + 0.25) / 0.5)))
            self.v.append(q)
            self.uv.append(t)
            self.normal.append(normal)
            self.day.append([min(255, x * k) for x in (118, 110, 98)] + [255])
            self.night.append([min(255, x * k) for x in (74, 64, 48)] + [255])
        self.t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        self.mat += [self.textures.index(texture)] * 2
        if solid:
            self.solid.append(c)

    def box(self, low, high, texture, solid=True, faces='xXyYzZ', shade=1.0, rate=1.0):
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

    def panel(self, centre, normal, width, height, texture, shade=1.25):
        """All of the texture on one upright rectangle."""
        n = np.asarray(normal, float)
        along = np.cross(UP, n)
        c = [np.asarray(centre) + along * width / 2 * i + UP * height / 2 * j for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        self.quad(c, texture, [(0, 0), (1, 0), (1, 1), (0, 1)], n, False, shade)

    def part(self):
        materials = [dff.material(t) for t in self.textures]
        return dff.Part(np.array(self.v), self.t, self.mat, materials, self.uv, np.array(self.normal), np.array(self.day, np.uint8),
                        np.array(self.night, np.uint8), 'trailer')

    def collision(self):
        c = col.Collision('new', 0)
        for q in self.solid:
            c.add_faces(q, [(0, 1, 2), (0, 2, 3)], 0)
        return c


# ---- windows: (axis through the wall, side of the wall, from, to, bottom, top, texture, u at from, u at to)
WINDOWS = ((0, -1, -3.67, -2.91, 1.36, 2.34, 'ar_twin', (0, 1)),
           (0, -1, 0.32, 1.57, 1.36, 2.34, 'ar_twin', (0, 2)),
           (0, -1, 2.51, 3.70, 1.36, 2.34, 'ar_twin', (0, 2)),
           (0, 1, -4.84, -4.04, 1.36, 2.34, 'ar_twin', (0, 1)),
           (0, 1, 0.80, 1.55, 1.65, 2.41, 'ar_twin2', (0, 1)),
           (0, 1, 3.47, 4.82, 1.36, 2.34, 'ar_twin', (0, 2)),
           (1, -1, -0.53, 0.02, 1.36, 2.12, 'ar_twin2', (0, 1)),
           (1, 1, -1.23, 1.20, 1.36, 2.34, 'ar_twin', (0, 3)))
EDGE = 0.01


def outer_and_inner(axis, side):
    """(the pane, the inner face of our wall) along the axis that goes through the wall."""
    if axis == 0:
        return side * 1.72, side * RIGHT
    return (-5.64, FRONT) if side < 0 else (5.975, BACK)


shell, panes = Mesh(), Mesh()


def wall(axis, at, s, e, facing, texture='tr_wall2', holes=()):
    """A wall face at `at` on the axis, from s to e along the other one, which looks to `facing`. holes: (from, to, low, high)."""
    stops = sorted({s, e} | {x for h in holes for x in h[:2] if s < x < e})
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    normal = (facing, 0, 0) if axis == 0 else (0, facing, 0)
    for a, b in zip(stops, stops[1:]):
        cuts = sorted((h[2], h[3]) for h in holes if h[0] < (a + b) / 2 < h[1])
        z = FLOOR
        for low, high in cuts + [(CEILING, CEILING)]:
            if low > z + 0.005:
                shell.quad([point(a, z), point(b, z), point(b, low), point(a, low)], texture,
                           [(a * 0.8, -z * 0.8), (b * 0.8, -z * 0.8), (b * 0.8, -low * 0.8), (a * 0.8, -low * 0.8)], normal)
            z = max(z, high)


def holes_of(axis, side):
    return [(s - EDGE, e + EDGE, z0 - EDGE, z1 + EDGE) for a, sd, s, e, z0, z1, *_ in WINDOWS if a == axis and sd == side]


def reveals(axis, pane_at, inner, s, e, z0, z1, texture='tr_wood1'):
    """The four faces inside an opening, from our wall to the pane or the outer face."""
    point = lambda d, a, z: (d, a, z) if axis == 0 else (a, d, z)
    side = lambda v: (0, v, 0) if axis == 0 else (v, 0, 0)
    for a, f in ((s, 1), (e, -1)):
        shell.quad([point(inner, a, z0), point(pane_at, a, z0), point(pane_at, a, z1), point(inner, a, z1)], texture,
                   [(0, 1), (0.1, 1), (0.1, 0), (0, 0)], side(f))
    for z, f in ((z0, 1), (z1, -1)):
        shell.quad([point(inner, s, z), point(pane_at, s, z), point(pane_at, e, z), point(inner, e, z)], texture,
                   [(0, 0), (0.1, 0), (0.1, 1), (0, 1)], (0, 0, f))


wall(0, LEFT, FRONT, BACK, 1, holes=holes_of(0, -1))
wall(0, RIGHT, FRONT, BACK, -1, holes=holes_of(0, 1) + [(*DOOR, FLOOR, DOOR_TOP)])
wall(1, FRONT, LEFT, RIGHT, 1, holes=holes_of(1, -1))
wall(1, BACK, LEFT, RIGHT, -1, holes=holes_of(1, 1))
reveals(0, WALL_X, RIGHT, *DOOR, FLOOR, DOOR_TOP)
BEDROOM_TOP = FLOOR + 2.07
for at, facing in ((PARTITION, -1), (PARTITION + 0.1, 1)):
    wall(1, at, LEFT, RIGHT, facing, holes=[(*BEDROOM_DOOR, FLOOR, BEDROOM_TOP)])
reveals(1, PARTITION + 0.1, PARTITION, *BEDROOM_DOOR, FLOOR, BEDROOM_TOP)

for axis, side, s, e, z0, z1, texture, u in WINDOWS:
    at, inner = outer_and_inner(axis, side)
    reveals(axis, at, inner, s - EDGE, e + EDGE, z0 - EDGE, z1 + EDGE)
    outer = side * WALL_X if axis == 0 else (-5.66 if side < 0 else 6.0)
    reveals(axis, outer, at, s - EDGE, e + EDGE, z0 - EDGE, z1 + EDGE, 'ar_steel')  # the metal frame outside the glass
    point = lambda a, z: (at, a, z) if axis == 0 else (a, at, z)
    corners = [point(s - EDGE, z0 - EDGE), point(e + EDGE, z0 - EDGE), point(e + EDGE, z1 + EDGE), point(s - EDGE, z1 + EDGE)]
    uv = [(u[0], 1), (u[1], 1), (u[1], 0), (u[0], 0)]
    normal = (side, 0, 0) if axis == 0 else (0, side, 0)
    for n in (normal, tuple(-x for x in normal)):  # the glass is seen from both sides
        panes.quad(corners, texture, uv, n, True)


def flat(x0, y0, x1, y1, z, texture, rate, up, mesh=shell, solid=True):
    for x in np.arange(x0, x1 - 1e-6, 1.4):
        for y in np.arange(y0, y1 - 1e-6, 1.4):
            c = [(x, y, z), (min(x + 1.4, x1), y, z), (min(x + 1.4, x1), min(y + 1.4, y1), z), (x, min(y + 1.4, y1), z)]
            mesh.quad(c, texture, [(q[0] * rate, q[1] * rate) for q in c], (0, 0, up), solid)


KITCHEN = -0.75  # the tiles start here, behind the bar
flat(LEFT, FRONT, RIGHT, KITCHEN, FLOOR, 'carp19s', 0.9, 1)
flat(LEFT, KITCHEN, RIGHT, PARTITION, FLOOR, 'tr_floor2', 0.8, 1)
flat(LEFT, PARTITION, RIGHT, BACK, FLOOR, 'carp19s', 0.9, 1)
flat(RIGHT, DOOR[0], WALL_X, DOOR[1], 0.452, 'tr_wood1', 1.0, 1)  # low, so that it does not show under the closed door
flat(LEFT, FRONT, RIGHT, PARTITION, CEILING, 'tr_wood1', 0.5, -1)
flat(LEFT, PARTITION, RIGHT, BACK, CEILING, 'tr_wood1', 0.5, -1)

# ---- pieces of the room of the game
pieces = []  # (part, solid)


def take(room_name, textures, select, change, turn=np.eye(3), solid=True, cuts=()):
    """The faces with these textures for which select(points) is true, moved by change(points). The points are those of the room of
    the game, with GAME_Z taken off. cuts: boxes that are removed afterwards."""
    thing = game[room_name]
    for q in thing.parts:
        v = thing.world(q.v) - (0, 0, GAME_Z)
        faces = [i for i in range(len(q.t)) if q.texture(i) in textures and select(v[q.t[i]])]
        if not faces:
            continue
        piece = q.keep(faces)
        used = np.unique(q.t[faces])
        piece.v = change(v[used])
        piece.normal = None if piece.normal is None else piece.normal @ turn
        piece.extension = b''
        for low, high in cuts:
            piece = cut.part(piece, low, high)
        pieces.append((piece, solid))


ALL_V = lambda v: True
COUNTER_HIGH = 0.835  # the rim of the sink stays below the window sill
# The room of the game has its cushions 0.48 above the floor, on wooden bases. Here they are lower, so that the backs stay under
# the windows.
SEAT = 0.75
low_sofa = lambda dx, dy: lambda v: v * (1, 1, SEAT) + (dx, dy, FLOOR)
# The sofa at the front end. The room of the game is 0.86 m wider, so a slice comes out of its middle.
sofa = lambda v: (v[:, 1] < -4.0).all()
FAR = 100
take('kb_tr_main', ('cj_floral',), sofa, low_sofa(0.08, 0.65), cuts=[((0.28, -FAR, -FAR), (FAR, FAR, FAR))])
take('kb_tr_main', ('cj_floral',), sofa, low_sofa(-0.78, 0.65), cuts=[((-FAR, -FAR, -FAR), (0.28, FAR, FAR))])
# the corner sofa along the bar, narrowed in the same way
corner = lambda v: (v[:, 1] > -2.1).all() and (v[:, 1] < 0.2).all()
take('kb_tr_main', ('cj_floral',), corner, low_sofa(-0.37, -1.24), cuts=[((0.73, -FAR, -FAR), (FAR, FAR, FAR))])
take('kb_tr_main', ('cj_floral',), corner, low_sofa(-0.77, -1.24), cuts=[((-FAR, -FAR, -FAR), (0.73, FAR, FAR))])
# the lamp that hangs over the table, with its cord
HANG = np.array((0.47 - 0.905, -2.2 + 1.43, FLOOR + 1.5 - 2.0))
shade_of = lambda v: (v[:, 0] > 0.55).all() and (v[:, 0] < 1.25).all() and (v[:, 1] > -1.8).all() and (v[:, 1] < -1.1).all()
take('kb_tr_main', ('curtain_sink2',), shade_of, lambda v: v + HANG, solid=False)
inside = pieces[-1][0].keep(range(len(pieces[-1][0].t)))  # people also see into the shade from below
inside.t = np.asarray(inside.t)[:, ::-1]
inside.normal = None if inside.normal is None else -inside.normal
pieces.append((inside, False))
cord = lambda v: (v[:, 0] > 0.85).all() and (v[:, 0] < 0.96).all() and (v[:, 1] > -1.47).all() and (v[:, 1] < -1.39).all()
take('kb_tr_main', ('tr_kit_1a',), cord, lambda v: np.minimum(v + HANG, (FAR, FAR, CEILING)), solid=False)
# the two speakers: on the cupboards of the bar, and on the shelf unit
SPEAKER = FLOOR + 1.75
for select, middle, place in ((lambda v: (v[:, 0] > 0).all(), (1.37, 0.17, 2.49), (0.45, -0.95, SPEAKER)),
                              (lambda v: (v[:, 0] < 0).all(), (-1.255, -0.525, 2.39), (-1.42, -0.51, SPEAKER))):
    take('kb_tr_bits', ('blak_speaker',), select, lambda v, a=middle, b=place: (v - a) * 0.8 + b, solid=False)
take('kb_tr_bits', ('ab_rug',), ALL_V, lambda v: v + (-0.38, 0.1, FLOOR - 0.04), solid=False)
# the bed, its head at the end wall of the trailer, along the left wall
BED = lambda v: (v[:, 1] > 5.84).all() and (v[:, 2] < 0.9).all() and (v[:, 0] > -0.8).all() and (v[:, 0] < 1.65).all()
quarter = np.array(((0, -1, 0), (1, 0, 0), (0, 0, 1.0)))  # a quarter turn clockwise
take('kb_tr_main', ('cj_pillowcase', 'cj_tartan', 'tr_kit_1a'), BED,
     lambda v: (v - (0.425, 6.68, 0)) @ quarter + (-0.84, 4.735, FLOOR), quarter)
# the washing machine under the counter, the sink on it, the microwave, the record player on the fridge
take('kb_tr_bits', ('washmchne_1',), ALL_V, lambda v: (v - (middle := np.r_[(v.min(0) + v.max(0))[:2] / 2, 0])) * (0.86, 0.56, 0.78) + middle + (-0.25, -1.0, FLOOR))  # under the counter top, with a round door
take('kb_tr_bits', ('sink1',), ALL_V, lambda v: np.column_stack([LEFT + (v[:, 0] + 1.75) * 0.64, 0.23 + (v[:, 1] - 0.71) * 0.75,
                                                                v[:, 2] - 1.05 + FLOOR + COUNTER_HIGH + 0.013]), solid=False)
half = np.diag((-1.0, -1.0, 1.0))
take('kb_tr_bits', ('micro1',), ALL_V, lambda v: (v - (2.02, 3.84, 1.05)) * 0.7 + (1.36, 1.85, FLOOR + COUNTER_HIGH))
sets.tap(p, (LEFT + 0.05, 1.32, FLOOR + COUNTER_HIGH + 0.013), 0, reach=0.2, high=0.2)  # behind the two basins
record_front = np.array([(0, 1, 0), (-1, 0, 0), (0, 0, 1.0)])  # its buttons face the room
take('kb_tr_bits', ('hifi_1', 'hifi_2'), ALL_V, lambda v: (v - (-1.05, -0.57, 1.15)) @ record_front * 0.72 + (-1.38, -0.51, FLOOR + 1.16), record_front)  # on the fridge

# ---- built-in furniture with the doors and drawers of the kitchen of the game
things = Mesh()


def cupboard(x0, y0, x1, y1, top, front, texture, board='tr_floor1', low=FLOOR):
    """A unit against a long wall. front: 1 when it faces +x, -1 when it faces -x. Its fronts are about 0.65 m wide."""
    at = x1 if front > 0 else x0
    things.box((x0, y0, low), (x1, y1, top - 0.04), 'tr_wood1', faces='yY')
    things.box((x0, y0, top - 0.04), (x1, y1, top), board, faces='xXyYZ' if board else '', shade=1.2)
    count = max(1, round((y1 - y0) / 0.65))
    wide = (y1 - y0) / count
    for i in range(count):
        things.panel((at, y0 + wide * (i + 0.5), (low + top - 0.04) / 2), (front, 0, 0), wide, top - 0.04 - low, texture, 1.35)
    things.solid.extend(box_faces((x0, y0, low), (x1, y1, top)))


def box_faces(low, high):
    m = Mesh()
    m.box(low, high, 'ar_black')
    return m.solid


TOP = FLOOR + COUNTER_HIGH
COUNTER = LEFT + 0.65
# the kitchen at the left wall: the washing machine, the cupboard under the sink, drawers
things.box((LEFT, -0.3, TOP - 0.04), (COUNTER, 0.72, TOP), 'tr_floor1', faces='XZ', shade=1.2)
things.solid.extend(box_faces((LEFT, -0.3, FLOOR), (COUNTER, 0.72, TOP)))
cupboard(LEFT, 0.72, COUNTER, 1.76, TOP, 1, 'tr_kit_3a', '')
cupboard(LEFT, 1.76, COUNTER, 2.22, TOP, 1, 'tr_kit_4b')
BASINS = (-1.61, 0.98, -1.11, 1.66)  # the hole in the counter top for the two basins of the sink
for x0, y0, x1, y1 in ((LEFT, 0.72, BASINS[0], 1.76), (BASINS[2], 0.72, COUNTER, 1.76), (BASINS[0], 0.72, BASINS[2], BASINS[1]),
                       (BASINS[0], BASINS[3], BASINS[2], 1.76)):
    things.box((x0, y0, TOP - 0.04), (x1, y1, TOP), 'tr_floor1', False, 'xXyYZ', shade=1.2)
# at the right wall, past the door: the cooker and drawers with the microwave on them
RIGHT_COUNTER = RIGHT - 0.6
cupboard(RIGHT_COUNTER, 0.5, RIGHT, 1.18, TOP, -1, 'cooker1')
cupboard(RIGHT_COUNTER, 1.18, RIGHT, 2.22, TOP, -1, 'tr_kit_4b')
for x, y in ((1.22, 0.68), (1.5, 0.68), (1.22, 1.0), (1.5, 1.0)):  # the rings of the cooker
    things.box((x - 0.09, y - 0.09, TOP), (x + 0.09, y + 0.09, TOP + 0.012), 'ar_black', False, 'xXyYZ')


def wall_cupboard(x0, y0, x1, y1, low, high, fronts, texture='tr_kit_2ba'):
    """A closed box above head height or high on a wall, with doors on the sides in fronts: 'x', 'X', 'y', 'Y'."""
    faces = ''.join(c for c in 'xXyYzZ' if c not in fronts and not (c == 'Z' and high >= CEILING))
    things.box((x0, y0, low), (x1, y1, high), 'tr_wood1', faces=faces)
    for side in fronts:
        axis = 0 if side in 'xX' else 1
        at = (x1 if side == 'X' else x0) if axis == 0 else (y1 if side == 'Y' else y0)
        s, e = (y0, y1) if axis == 0 else (x0, x1)
        count = max(1, round((e - s) / 0.6))
        for i in range(count):
            a = s + (e - s) / count * (i + 0.5)
            normal = [0, 0, 0]
            normal[axis] = 1 if side.isupper() else -1
            things.panel((at, a, (low + high) / 2) if axis == 0 else (a, at, (low + high) / 2), normal, (e - s) / count, high - low,
                         texture, 1.35)
    things.solid.extend(box_faces((x0, y0, low), (x1, y1, high)))


# the cupboards high on the walls: above the drawers, and beside the television and the shelves
wall_cupboard(RIGHT - 0.32, 1.6, RIGHT, 2.22, FLOOR + 1.25, CEILING, 'x')
wall_cupboard(LEFT, -1.45, LEFT + 0.32, -0.74, FLOOR + 1.2, CEILING, 'X')
wall_cupboard(LEFT, -4.15, LEFT + 0.32, -3.72, FLOOR + 1.2, CEILING, 'X')

# ---- the kitchen bar between the living room and the kitchen, with cupboards hanging above it
BAR, BAR_HIGH = -0.05, FLOOR + 0.95  # it starts here and ends at the right wall
things.box((BAR, -1.15, FLOOR), (RIGHT, -0.75, BAR_HIGH - 0.05), 'tr_wood1', faces='xy')
for i in range(3):
    wide = (RIGHT - BAR) / 3
    things.panel((BAR + wide * (i + 0.5), -0.75, (FLOOR + BAR_HIGH - 0.05) / 2), (0, 1, 0), wide, BAR_HIGH - 0.05 - FLOOR, 'tr_kit_4b', 1.35)
things.box((BAR - 0.04, -1.18, BAR_HIGH - 0.05), (RIGHT, -0.72, BAR_HIGH), 'tr_floor1', False, shade=1.25)
things.solid.extend(box_faces((BAR, -1.15, FLOOR), (RIGHT, -0.75, BAR_HIGH)))
wall_cupboard(BAR, -1.12, RIGHT, -0.78, FLOOR + 1.38, FLOOR + 1.75, 'yY')
things.box((BAR, -0.98, BAR_HIGH), (BAR + 0.05, -0.92, FLOOR + 1.38), 'tr_wood1', faces='xXyY')  # the post at its free end

# ---- along the left wall: the low cupboard with the television, the shelves above it, and the shelf unit with the record player
cupboard(LEFT, -3.5, LEFT + 0.52, -0.74, FLOOR + 0.62, 1, 'tr_kit_3a', 'tr_wood1')
for z in (1.18, 1.44, 1.7):
    things.box((LEFT, -2.85, FLOOR + z), (LEFT + 0.26, -1.85, FLOOR + z + 0.035), 'tr_wood1', False, 'XyYzZ', shade=1.4)
# a small fridge under the shelves, at the end of the kitchen
door = Image.new('RGB', (128, 256), (222, 222, 214))
d = ImageDraw.Draw(door)
d.rectangle((2, 2, 125, 253), outline=(150, 150, 146), width=3)
d.line((0, 80, 127, 80), fill=(120, 120, 118), width=4)
for low, high in ((30, 68), (94, 150)):
    d.rounded_rectangle((104, low, 114, high), 4, fill=(130, 132, 136))
for box, colour in (((18, 104, 46, 132), (196, 62, 48)), ((54, 116, 76, 130), (70, 110, 170)), ((24, 150, 58, 196), (232, 214, 140))):
    d.rectangle(box, fill=colour)     # magnets and a note
p.texture('ar_fridge', door)
p.texture('ar_fridgeside', Image.new('RGB', (16, 16), (206, 206, 200)), plain=True)
things.box((LEFT, -0.76, FLOOR), (LEFT + 0.55, -0.26, FLOOR + 1.16), 'ar_fridgeside', faces='yYZ')
things.panel((LEFT + 0.551, -0.51, FLOOR + 0.58), (1, 0, 0), 0.5, 1.16, 'ar_fridge', 1.3)
things.solid.extend(box_faces((LEFT, -0.76, FLOOR), (LEFT + 0.55, -0.26, FLOOR + 1.16)))
for x, y in ((LEFT + 0.51, -0.76), (LEFT + 0.51, -0.3)):
    things.box((x, y, FLOOR + 1.16), (x + 0.04, y + 0.04, SPEAKER), 'tr_wood1', False, 'xXyY')
for z in (SPEAKER - 0.035,):
    things.box((LEFT, -0.76, z), (LEFT + 0.55, -0.26, z + 0.035), 'tr_wood1', False, shade=1.4)
# the chest of drawers in the bedroom
cupboard(RIGHT - 0.5, 2.36, RIGHT, 3.3, FLOOR + 0.85, -1, 'tr_kit_4b', 'tr_wood1')
# the wooden bases of the two sofas
for x0, y0, x1, y1 in ((LEFT, FRONT, RIGHT, -4.93), (LEFT, -4.93, -1.05, -3.55), (1.05, -4.93, RIGHT, -3.55),
                       (0.08, -1.72, RIGHT, -1.16), (1.1, -3.2, RIGHT, -1.72)):
    things.box((x0, y0, FLOOR), (x1, y1, FLOOR + 0.48 * SEAT), 'tr_wood1', faces='xXyY')
    things.solid.extend(box_faces((x0, y0, FLOOR), (x1, y1, FLOOR + 0.62 * SEAT)))

# curtains pulled open beside the window at the front end. They do not cover the glass.
for a, b, u in ((-1.55, -1.25, 0.0), (1.22, 1.52, 0.3)):
    things.quad([(a, FRONT + 0.05, 2.5), (b, FRONT + 0.05, 2.5), (b, FRONT + 0.05, 1.25), (a, FRONT + 0.05, 1.25)], 'curtain_sink2',
                [(u, 0), (u + 0.3, 0), (u + 0.3, 1), (u, 1)], (0, 1, 0), False, 1.2)
things.box((-1.6, FRONT, 2.5), (1.57, FRONT + 0.08, 2.54), 'tr_wood1', False, 'xXYzZ')


def table(x0, y0, x1, y1, height):
    things.box((x0, y0, FLOOR + height - 0.05), (x1, y1, FLOOR + height), 'tr_wood1', shade=1.4)
    for x in (x0 + 0.04, x1 - 0.1):
        for y in (y0 + 0.04, y1 - 0.1):
            things.box((x, y, FLOOR), (x + 0.06, y + 0.06, FLOOR + height - 0.05), 'tr_wood1', faces='xXyY')


table(-0.5, -4.35, 0.5, -3.75, 0.42)  # in front of the sofa
table(0.1, -2.55, 0.85, -1.85, 0.62)  # in the corner of the other sofa
things.panel((RIGHT - 0.012, 3.0, 1.92), (-1, 0, 0), 0.56, 0.56, 'ar_grove')  # a photo of Grove Street, seen from the bed

# ---- our models
p.make([shell.part()], (0, 0, 0), shell.collision(), name='ar_trailer_room')
fitted = [q for q, _ in pieces]
fit_solid = col.Collision('new', 0)
for q, solid in pieces:
    if solid:
        fit_solid.add_faces(q.v, q.t, 0)
p.make(fitted, (0, 0, 0), fit_solid, name='ar_trailer_fit')
p.make([things.part()], (0, 0, 0), things.collision(), name='ar_trailer_bits')


# ---- furniture of the game
def turn(degrees):
    a = math.radians(degrees)
    return np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))


def stand(number, x, y, degrees=0, z=FLOOR):
    """A model of the game, turned counter-clockwise, with (x, y) the middle of its outline and z its underside."""
    name, archive = assets.models()[number][:2]
    thing = scene.Thing(name, archive, (0, 0, 0), turn(degrees) @ building.rows, number=number)
    v = np.vstack([q.v for q in thing.parts]) @ turn(degrees)
    thing.position = p.world(np.array((x, y, z)) - (*((v.min(0) + v.max(0))[:2] / 2), v.min(0)[2]))[0]
    p.room.append(thing)
    return thing


stand(1748, LEFT + 0.29, -2.45, 23, FLOOR + 0.62)              # television
stand(2253, LEFT + 0.3, -1.55, 0, FLOOR + 0.62)               # the red flowers beside it
stand(2252, 0.47, -2.2, 0, FLOOR + 0.62)                      # the plant on the table
stand(2274, LEFT + 0.03, -4.95, 90, 1.6)
stand(2268, LEFT + 0.03, -4.45, 90, 1.55)
stand(2275, 0.9, FRONT + 0.03, 180, 1.55)
# the bedroom is CJ's: clothes on the floor, his shoe box, a basketball and his weights
stand(2845, -0.95, 2.95, 30)
stand(2819, 0.85, 5.4, 100)
stand(2694, -1.4, 2.5, 15)
stand(2114, 0.35, 5.6)
stand(2915, 1.45, 3.8, 90)

# the lamps of the game room on the walls. Their glow must not come through the outer wall.
lamp = stand(1731, 0, 0, 0, 0)
p.room.remove(lamp)
for q in lamp.parts:
    q.extension = dff.hide_glow_behind_walls(q)
for i, (x, y, degrees) in enumerate(((RIGHT - 0.16, -3.42, 0), (LEFT + 0.16, -5.35, 180), (RIGHT - 0.16, 5.3, 0), (LEFT + 0.16, 3.95, 180))):
    name, archive = lamp.name, lamp.archive
    t = stand(1731, x, y, degrees, 1.55)
    t.parts, t.collision = lamp.parts, copy.copy(lamp.collision)
    p.room.remove(t)
    p.model(t, 'ar_trailer_lamp%d' % i)
    t.archive = archive
    p.room.append(t)

# Large furniture of the game is only drawn from 30 to 50 m, and people would see it appear behind the windows.
for i, t in enumerate(p.room):
    size = np.ptp(np.vstack([t.world(q.v) for q in t.parts]), axis=0).max()
    if t not in p.new and size > 2 and assets.models()[t.number][2] < 60:
        archive, t.collision = t.archive, copy.copy(t.collision)
        p.model(t, 'ar_trailer_far%d' % i)
        t.archive = archive

glass = p.make([panes.part()], (0, 0, 0), panes.collision(), name='ar_trailer_glass')
glass.flags = 0x4  # drawn last
for q in glass.parts:
    q.day[:], q.night[:] = (200, 200, 200, 255), (105, 100, 90, 255)

# ---- the doors: the front door opens both ways, onto the porch and into the room
front_door = p.door('worn', (1.71, DOOR[1] + 0.03, 0.45), -90, (-95, 95))
p.door('panel', (BEDROOM_DOOR[0] - 0.03, PARTITION + 0.05, FLOOR), 0, (-100, 100))

# ---- the trailer itself: the openings in its walls and the space inside. It gets its own number.
holes = [((1.6, DOOR[0], 0.46), (1.82, DOOR[1], DOOR_TOP))]  # just above the deck, or a strip of it goes too
for axis, side, s, e, z0, z1, *_ in WINDOWS:
    low, high = [0, s - EDGE, z0 - EDGE], [0, e + EDGE, z1 + EDGE]
    near, far = sorted((side * 1.6, side * 1.82) if axis == 0 else ((-5.73, -5.50) if side < 0 else (5.85, 6.06)))
    if axis == 0:
        low[0], high[0] = near, far
    else:
        low, high = [s - EDGE, near, z0 - EDGE], [e + EDGE, far, z1 + EDGE]
    holes.append((tuple(low), tuple(high)))
parts = []
for q in building.parts:
    for low, high in holes:
        q = cut.part(q, low, high)
    parts.append(q)
solid = building.collision
for low, high in [((LEFT, FRONT, 0.40), (RIGHT, BACK, CEILING + 0.03)), ((1.6, DOOR[0], 0.46), (1.85, DOOR[1], DOOR_TOP))] + holes[1:]:
    solid = cut.collision(solid, low, high)
ours = scene.Thing(building.name, building.archive, building.position, building.rows, parts, solid, building.number, building.quaternion)
p.model(ours, 'ar_trailer_cj')
p.context[p.context.index(building)] = p.building = ours
p.map_lines.append('Swap=%d, %d, %.3f, %.3f, %.3f' % (building.number, ours.number, *building.position))

# ---- Open San Andreas: the teleport goes, the save point and the lock come
p.remove_door('E_CAMPI', -2045.232, -2522.631)
ANGLE = math.degrees(math.atan2(building.rows[0, 1], building.rows[0, 0]))
xyz = lambda q: '%.3f,%.3f,%.3f' % tuple(q)
centre = p.world(((LEFT + RIGHT) / 2, (FRONT + BACK) / 2, 0))[0]
BOX = '%.2f,%.2f,%.2f, %.2f,%.2f,%.2f' % (centre[0] - RIGHT, centre[1] - (BACK - FRONT) / 2, building.position[2] + FLOOR - 0.3,
                                          centre[0] + RIGHT, centre[1] + (BACK - FRONT) / 2, building.position[2] + CEILING + 0.1)
# The game takes a pickup within 1.342 m of CJ's middle, also through a wall (kit/saving.py). In a trailer this narrow only the middle
# of the bedroom is far enough from both long walls, the end wall, the kitchen and the door. From outside, CJ's middle is at least
# 1.56 m (to the nearest wall) + 0.35 m = 1.91 m away. CJ cannot stand 2.5 m from the icon inside the bedroom, so he comes out of
# saving in the kitchen.
SAVE_PICKUP, SAVE_POINT = (0.1, 4.44, FLOOR + 0.9), (-0.4, 1.4, FLOOR + 0.02)
OUT_SIDE, OUT_END = 1.75, 6.0  # the outer faces of the long walls and of the end wall
saving.check(SAVE_PICKUP, SAVE_POINT,
             [((-OUT_SIDE, PARTITION), (-OUT_SIDE, OUT_END)), ((OUT_SIDE, PARTITION), (OUT_SIDE, OUT_END)),
              ((-OUT_SIDE, OUT_END), (OUT_SIDE, OUT_END)), ((LEFT, PARTITION), (RIGHT, PARTITION))],
             [(v.min(0), v.max(0)) for v in (np.vstack([building.local(t.world(q.v)) for q in t.parts]) for t in p.doors)])
away = p.world(SAVE_POINT)[0] - p.world(SAVE_PICKUP)[0]
HEADING = math.degrees(math.atan2(-away[0], away[1])) % 360  # CJ looks away from the icon
# The save slot of this trailer is 13. EHI.ini (AngelPineTrailer = 2) sets it to a point in the room of the game, which nobody can
# reach any more, and these are its values. LockedDoors: the game variable at byte 1832 counts the missions of the end of Los Santos.
# EHI opens the trailer when it is 2, which is its bit 1.
p.ini = '''[Indoor.TrailerAngelPine]
Box=%s
Rotation=%.2f
Name=SVCUNT
Sky=12
Windows=1

[SavePoint.TrailerAngelPine]
Slot=13
Pickup=%s
Point=%s,%.1f
Vanilla=0.407,3.969,999.230,-0.252,0.816,998.430,180.000
Radius=60

[LockedDoors.TrailerAngelPine]
Bit=1832,1
Door1=%d, %s
''' % (BOX, ANGLE % 180, xyz(p.world(SAVE_PICKUP)[0]), xyz(p.world(SAVE_POINT)[0]), HEADING, front_door.number, xyz(front_door.position))

# The record player on the shelf unit. It is silent until CJ switches it on.
music.add(p, 'record player', (-1.25, -0.51, FLOOR + 0.95), 'Radio Los Santos', hours=(0, 0), volume=0.6, reach=12)

# ---- what must work
p.street = p.world((2.8, 4.5, 0.6))[0]
p.opening((RIGHT, DOOR[0], 0.45), (WALL_X, DOOR[1], DOOR_TOP), 0)
for axis, side, s, e, z0, z1, *_ in WINDOWS:
    near, far = sorted((side * RIGHT, side * WALL_X) if axis == 0 else ((-5.66, FRONT) if side < 0 else (BACK, 6.0)))
    p.opening((near, s - EDGE, z0 - EDGE) if axis == 0 else (s - EDGE, near, z0 - EDGE),
              (far, e + EDGE, z1 + EDGE) if axis == 0 else (e + EDGE, far, z1 + EDGE), axis)
spot = lambda x, y: p.world((x, y, FLOOR + 0.2))[0]
p.goals = {'on the porch': p.world((2.5, -0.2, 0.65))[0], 'inside the door': spot(0.9, -0.17), 'in front of the sofa': spot(-0.4, -3.3),
           'past the bar': spot(-0.6, -0.95), 'at the sink': spot(-0.4, 1.2), 'at the cooker': spot(0.5, 0.85), 'bedroom door': spot(0.55, 2.0),
           'beside the bed': spot(1.0, 4.2), 'save icon': spot(*SAVE_PICKUP[:2]), 'save point': spot(*SAVE_POINT[:2])}
eye = lambda x, y: p.world((x, y, FLOOR + 1.6))[0]
EYES = [eye(*q) for q in ((0.6, -0.2), (-0.6, -2.6), (-0.3, -4.4), (0.0, 0.9), (0.2, 3.0), (0.9, 4.6), (-0.6, -1.0))]


def shot(eye_at, target, fov=80, size=(800, 450), cut_at=None):
    return scene.picture(p.things(), p.world(eye_at)[0], p.world(target)[0], size, fov, cut=None if cut_at is None else building.position[2] + cut_at)


def sheet(shots, size=(800, 450)):
    image = Image.new('RGB', (2 * size[0], (len(shots) + 1) // 2 * size[1]))
    for i, s in enumerate(shots):
        image.paste(shot(*s, size=size) if len(s) == 2 else shot(s[0], s[1], s[2], size, *s[3:]), (size[0] * (i % 2), size[1] * (i // 2)))
    return image


VIEWS = (((9, -5, 2.6), (1, 0, 1.4)), ((-9, 3, 2.6), (0, 0, 1.4)),
         ((-0.3, -5.0, 2.05), (-0.2, 0.0, 1.15), 90), ((0.55, 2.0, 2.1), (-0.5, -2.0, 1.1), 90),
         ((-0.6, 0.1, 2.15), (0.4, -4.5, 1.0), 90), ((-0.7, -0.6, 2.15), (0.5, 2.0, 1.0), 90),
         ((0.9, 2.55, 2.2), (-0.7, 5.4, 0.9), 95), ((-0.9, 5.4, 2.2), (1.0, 2.6, 1.0), 95),
         ((4.2, -0.6, 2.0), (1.7, -0.1, 1.4), 70), ((-0.7, -0.3, 2.0), (1.67, -0.1, 1.4), 80),
         ((0.01, 0.2, 17.0), (0.01, 0.22, 0), 45, CEILING - 0.05), ((2.8, 6.0, 2.0), (1.0, 3.5, 1.6), 75))


def compare():
    """The room of the game and ours, from the same two points of view: from the front end, and from the far end of the kitchen."""
    there = lambda q: np.array(q) + (0, 0, GAME_Z)
    pairs = ((((-0.1, -5.6, 1.85), (0.2, 1.0, 1.15)), VIEWS[2]), (((0.9, 3.6, 2.1), (-0.2, -3.0, 1.1)), VIEWS[3]))
    image = Image.new('RGB', (1600, 900))
    for i, ((eye_at, target), ours) in enumerate(pairs):
        theirs = scene.picture(list(game.values()), there(eye_at), there(target), (800, 450), 90)
        image.paste(theirs, (0, 450 * i))
        image.paste(shot(*ours), (800, 450 * i))
    draw = ImageDraw.Draw(image)
    for x, name in ((8, 'the room of the game'), (808, 'the trailer')):
        draw.text((x, 6), name, font=large, fill=(255, 255, 255))
    return image


if __name__ == '__main__':
    if 'views' in sys.argv:
        sheet(VIEWS).save(os.path.join(p.save(), 'views.png'))
        sheet(VIEWS[2:6], (800, 450)).save(os.path.join(p.save(), 'progress.png'))
        compare().save(os.path.join(p.save(), 'compare.png'))
    else:
        problems = p.check(EYES) + checks.inside_out(p.building, p.original)
        print('\n'.join(problems) or 'every check passed')
        folder = p.save()
        print(folder)
        print(p.ini)
