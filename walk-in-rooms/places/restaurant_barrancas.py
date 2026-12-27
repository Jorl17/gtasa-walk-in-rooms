"""The Smokin' Beef Grill of Las Barrancas, a western steakhouse under the big bull. Outside it is a plank saloon with a veranda,
so inside it has weathered boards under a tin roof, a brick grill pit, a long counter with wagon wheels, long plank tables for
visitors, and checked tables at the windows. The room of the game (REST2, a diner of the eighties) does not fit and stays where it is."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import col
import cut
import dff
import music
import pictures
import scene
from place import Place

p = Place('RestaurantBarrancas', 'des_bullgrill_', (-858, 1536), 18920)
BASE = p.building.position


def local(x, y, z):
    return p.world((x, y, z))[0]


# The inner faces of the walls, the floor and the ceiling, in the frame of the building.
XW, XE, YS, YN = -4.28, 4.68, -9.78, 10.18
F, CEIL = 0.08, 3.55
# The corner with the door is cut off. s runs along it from the east wall (P0), d goes into the room.
P0 = np.array((4.9, 8.29, 0.0))
ALONG = np.array((-2.7, 2.11, 0.0)) / math.hypot(2.7, 2.11)
IN = np.array((-ALONG[1], ALONG[0], 0.0))
CHAMFER = np.array((ALONG, IN, (0, 0, 1)))
DEEP = 0.22  # thickness of the outer wall


def corner(s, d, z):
    return P0 + ALONG * s + IN * d + (0, 0, z)


# Openings. The windows are inside the frames that the building paints.
EAST = [(a + 0.15, b - 0.15) for a, b in ((-7.64, -6.56), (-3.8, -2.72), (0.12, 1.2), (4.05, 5.12))]
EAST_Z = (0.76, 2.48)
WEST = [(-1.70, -0.78), (0.55, 1.47)]
WEST_Z = (0.76, 2.04)
SIDE_WINDOWS = [(0.12, 0.88), (2.55, 3.31)]  # beside the front door, along the corner
SIDE_Z = (0.66, 2.30)
DOOR = (1.02, 2.46)
DOOR_Z = (0.07, 2.46)
BACK_DOORS = (-7.31, 5.22)
BACK_Z = (0.07, 2.13)

# ---------------------------------------------------------------------------------------------------------------- textures
for name, archive in (('sw_barnwood4', 'ce_farmxref'), ('sw_barnwood1', 'ce_farmxref'), ('planks01', 'alleystuff'),
                      ('corrugated5_64hv', 'sawmillcs_t'), ('des_brick1', 'cxref_savhus'), ('des_ghotwood1', 'country_breakable'),
                      ('hotcoals_64hv', 'dynbarrels'), ('des_bullsign', 'des_steakhouse'), ('gen_log', 'griffobs_las'),
                      ('gen_log_end', 'griffobs_las'), ('cj_hay', 'break_farm'), ('cj_lightwood', 'bitsnbobs'),
                      ('metalic_64', 'contachou1_lae2'), ('cj_white_wall2', 'genintint711_1'), ('cj_red_leather', 'break_s_bins')):
    p.texture(name[:23], like=(archive, name))

BOARD, WHITEWASH, FLOORING, TIN, BRICK, BEAM = 'sw_barnwood4', 'sw_barnwood1', 'planks01', 'corrugated5_64hv', 'des_brick1', 'des_ghotwood1'
PINE, IRON, PLAIN, LEATHER, COALS, HAY = 'cj_lightwood', 'metalic_64', 'cj_white_wall2', 'cj_red_leather', 'hotcoals_64hv', 'cj_hay'
LOG, LOGEND = 'gen_log', 'gen_log_end'
BLACK, TINNED = (58, 56, 54), (150, 150, 145)

LAMPS = []  # points that light the room at night


class Model:
    """Faces with their texture and colour, and collision, for one model in the frame of the building."""

    def __init__(self, lit=True):
        self.faces, self.collision, self.lit = {}, col.Collision('new', 0), lit

    def face(self, points, normal, texture, colour=(255, 255, 255), tile=1.0, uv=None, glow=False, fit=False):
        q, n = np.asarray(points, float), np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        turned = np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0
        if uv is None:
            across = np.cross((0, 0, 1), n) if abs(n[2]) < 0.9 else np.array((1.0, 0, 0))
            across = across / np.linalg.norm(across)
            uv = np.stack([q @ across, q @ np.cross(across, n)], 1)
            uv = (uv - uv.min(0)) / np.ptp(uv, axis=0) if fit else uv / tile
        uv = np.asarray(uv, float)
        if turned:
            q, uv = q[::-1], uv[::-1]
        self.faces.setdefault(texture, []).append((q, n, uv, np.array(colour, float) / 255, glow))

    def rect(self, axis, at, low, high, facing, texture, **kw):
        a, b = [i for i in range(3) if i != axis]
        c = np.full((4, 3), at, float)
        c[:, a] = [low[0], high[0], high[0], low[0]]
        c[:, b] = [low[1], low[1], high[1], high[1]]
        n = np.zeros(3)
        n[axis] = facing
        self.face(c, n, texture, **kw)

    def box(self, low, high, texture=PINE, solid=False, skip='', frame=None, origin=(0, 0, 0), **kw):
        """skip: faces to leave out, of 'xXyYzZ'. frame: axes of a turned box, around origin."""
        rows = np.eye(3) if frame is None else np.asarray(frame, float)
        for i, letter in enumerate('xXyYzZ'):
            if letter in skip:
                continue
            axis, side = divmod(i, 2)
            a, b = [k for k in range(3) if k != axis]
            c = np.tile(np.array(low, float), (4, 1))
            c[:, axis] = (low, high)[side][axis]
            c[:, a] = [low[a], high[a], high[a], low[a]]
            c[:, b] = [low[b], low[b], high[b], high[b]]
            n = np.zeros(3)
            n[axis] = 2 * side - 1
            self.face(c @ rows + origin, n @ rows, texture, **kw)
        if solid:
            if frame is None:
                self.hard(low, high)
            else:
                v = np.array([[x, y, z] for z in (low[2], high[2]) for x, y in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))]) @ rows + origin
                t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
                self.collision.add_faces(v, np.array(t), 42)

    def hard(self, low, high, material=42):
        self.collision.boxes.append((*map(float, low), *map(float, high), material, 0, 187, 0))

    def rod(self, start, end, radius, texture=IRON, sides=6, end_radius=None, caps=True, inside=False, cap=None, **kw):
        a, b = np.asarray(start, float), np.asarray(end, float)
        axis = (b - a) / np.linalg.norm(b - a)
        x = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
        x /= np.linalg.norm(x)
        y = np.cross(axis, x)
        ring = [x * math.cos(k) + y * math.sin(k) for k in np.arange(sides + 1) * 2 * math.pi / sides]
        far = radius if end_radius is None else end_radius
        length = float(np.linalg.norm(b - a))
        for i, (u, v) in enumerate(zip(ring, ring[1:])):
            q = [a + u * radius, a + v * radius, b + v * far, b + u * far]
            uv = [(i / sides * 2, 0), ((i + 1) / sides * 2, 0), ((i + 1) / sides * 2, length), (i / sides * 2, length)]
            out = (u + v) / 2
            self.face(q, out, texture, uv=uv, **kw)
            if inside:
                self.face(q, -out, texture, uv=uv, **kw)
        if caps:
            for end, r, n in ((a, radius, -axis), (b, far, axis)):
                pts = [end + u * r for u in ring[:-1]]
                uv = [(0.5 + 0.5 * math.cos(k), 0.5 + 0.5 * math.sin(k)) for k in np.arange(sides) * 2 * math.pi / sides]
                self.face(pts, n, cap or texture, uv=uv, **kw)

    def make(self, name, double=False):
        v, t, mat, uv, normal, day, night = [], [], [], [], [], [], []
        names = list(self.faces)
        for m, texture in enumerate(names):
            for q, n, st, tint, glow in self.faces[texture]:
                shade = 1.0 if n[2] > 0.7 else 0.66 if n[2] < -0.7 else 0.9 if abs(n[1]) > 0.7 else 0.82
                start = len(v)
                for point, s in zip(q, st):
                    lamp = max([math.exp(-(np.linalg.norm(point - l) / 2.4) ** 2) for l in LAMPS] or [0])
                    d = np.array((198, 190, 176)) * tint * shade
                    k = np.array((122, 98, 74)) * tint * shade * (0.8 + 0.85 * lamp)
                    if glow:
                        d, k = np.array((255, 244, 200)), np.array((255, 226, 150))
                    v.append(point)
                    uv.append(s)
                    normal.append(n)
                    day.append([*np.clip(d, 0, 255), 255])
                    night.append([*np.clip(k, 0, 255), 255])
                for i in range(1, len(q) - 1):
                    t.append((start, start + i, start + i + 1))
                    mat.append(m)
        part = dff.Part(np.array(v), t, mat, [dff.material(n) for n in names], np.array(uv), np.array(normal), np.array(day, np.uint8),
                        np.array(night, np.uint8))
        thing = p.make([part], (0, 0, 0), self.collision, name=name)
        if double:
            thing.flags = 0x200004
        return thing


# Lamps come first, because the colours at night depend on them.
WINDOW_TABLES = (-3.26, 0.66, 4.58)
LONG = ((-1.75, -2.6), (-1.75, 0.9), (-1.75, 4.4))
COUNTER_Y = -5.5
LAMPS += [np.array((x, y, 2.35)) for x, y in LONG]
LAMPS += [np.array((3.6, y, 2.3)) for y in WINDOW_TABLES]
LAMPS += [np.array((x, COUNTER_Y + 0.2, 2.3)) for x in (-3.0, -0.8, 1.6)]
LAMPS += [np.array((-1.5, 8.6, 2.3)), np.array((2.6, 8.0, 2.4)), np.array((0.2, -8.9, 1.3))]


# ---------------------------------------------------------------------------------------------------------------- the shell
room = Model()


def wall(at, n, s0, s1, holes, spans=((F, 1.08, BOARD, 1.6), (1.08, CEIL, WHITEWASH, 2.2))):
    """A wall as cells: at(s) is its point on the floor plan. holes: (s0, s1, z0, z1)."""
    for z0, z1, texture, tile in spans:
        ss = sorted({s0, s1, *np.arange(s0, s1, 1.3), *[v for h in holes for v in h[:2] if s0 < v < s1]})
        zs = sorted({z0, z1, *np.arange(z0, z1, 1.25), *[v for h in holes for v in h[2:] if z0 < v < z1]})
        for a, b in zip(ss, ss[1:]):
            for c, d in zip(zs, zs[1:]):
                if b - a < 1e-3 or d - c < 1e-3 or any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                    continue
                pts = [at(a) + (0, 0, c), at(b) + (0, 0, c), at(b) + (0, 0, d), at(a) + (0, 0, d)]
                room.face(pts, n, texture, uv=[(a / tile, -c / tile), (b / tile, -c / tile), (b / tile, -d / tile), (a / tile, -d / tile)])


east_holes = [(a, b, *EAST_Z) for a, b in EAST]
west_holes = [(a, b, *WEST_Z) for a, b in WEST] + [(y - 0.445, y + 0.445, *BACK_Z) for y in BACK_DOORS]
P_EAST = corner(0.107, DEEP, 0)  # where the corner wall meets the east wall
P_NORTH = corner(3.35, DEEP, 0)
wall(lambda s: np.array((XE, s, 0.0)), (-1, 0, 0), YS, P_EAST[1], east_holes)
wall(lambda s: np.array((XW, s, 0.0)), (1, 0, 0), YS, YN, west_holes)
wall(lambda s: np.array((s, YN, 0.0)), (0, -1, 0), XW, P_NORTH[0] + 0.03, [])
wall(lambda s: corner(s, DEEP, 0), IN, 0.08, 3.39, [(a, b, *SIDE_Z) for a, b in SIDE_WINDOWS] + [(*DOOR, *DOOR_Z)])
# The south wall behind the grill is brick, up to the roof.
wall(lambda s: np.array((s, YS, 0.0)), (0, 1, 0), XW, XE, [], spans=((F, CEIL, BRICK, 1.5),))


def cells(x0, x1, y0, y1, z, up, texture, tile, colour=(255, 255, 255), step=1.3, along_y=False):
    xs = sorted({x0, x1, *np.arange(x0, x1, step)})
    ys = sorted({y0, y1, *np.arange(y0, y1, step)})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            pts = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
            uv = [((y if along_y else x) / tile, (x if along_y else y) / tile) for x, y, _ in pts]
            room.face(pts, (0, 0, up), texture, uv=uv, colour=colour)


def floor_and_ceiling(z, up, texture, tile, **kw):
    """The whole room, with the corner cut off."""
    cells(XW, P_NORTH[0], P_EAST[1], YN, z, up, texture, tile, **kw)
    cells(XW, XE, YS, P_EAST[1], z, up, texture, tile, **kw)
    cells_at = [(P_NORTH[0], P_EAST[1], z), (XE, P_EAST[1], z), (P_NORTH[0], YN, z)]
    room.face(cells_at, (0, 0, up), texture, uv=[(y / tile, x / tile) if kw.get('along_y') else (x / tile, y / tile) for x, y, _ in cells_at],
              colour=kw.get('colour', (255, 255, 255)))


floor_and_ceiling(F, 1, FLOORING, 2.0, colour=(228, 205, 178), along_y=True)
floor_and_ceiling(CEIL, -1, TIN, 1.6, colour=(196, 182, 164))
for low, high in (((XW - 0.1, YS - 0.1, -0.1), (XE + 0.1, P_EAST[1], F)), ((XW - 0.1, P_EAST[1], -0.1), (P_NORTH[0], YN + 0.1, F))):
    room.hard(low, high)
room.collision.add_faces(np.array([(P_NORTH[0], P_EAST[1], F), (XE, P_EAST[1], F), (P_NORTH[0], YN, F)]), np.array([(0, 1, 2)]), 42)


def doorway_step(low, high):
    """The floor in a doorway, from the room to the outside of the wall."""
    room.box((low[0], low[1], F - 0.02), (high[0], high[1], F), BEAM, skip='z', tile=1.0, solid=True)


# The inner sides of the openings, and boards around them.
def lining(axis, inner, outer, a, b, z0, z1, door=False):
    """An opening in a wall across `axis` (0 or 1), from the inner face to the outer one."""
    side = 1 - axis
    lo, hi = sorted((inner, outer))
    for value, facing in ((a, 1), (b, -1)):
        room.rect(side, value, (lo, z0), (hi, z1), facing, BEAM)
    room.rect(2, z1, (lo, a) if axis == 0 else (a, lo), (hi, b) if axis == 0 else (b, hi), -1, BEAM)
    if not door:
        room.rect(2, z0, (lo, a) if axis == 0 else (a, lo), (hi, b) if axis == 0 else (b, hi), 1, PINE)
    into = 1 if inner < outer else -1  # towards the outside
    for u0, u1, w0, w1 in ((a - 0.08, a, z0, z1 + 0.08), (b, b + 0.08, z0, z1 + 0.08), (a, b, z1, z1 + 0.08)) + (
            () if door else ((a - 0.1, b + 0.1, z0 - 0.06, z0),)):
        low, high = [0.0, 0.0, w0], [0.0, 0.0, w1]
        low[axis], high[axis] = sorted((inner, inner - into * (0.05 if w1 == z0 else 0.03)))
        low[side], high[side] = u0, u1
        room.box(low, high, PINE, colour=(160, 118, 82))


for a, b in EAST:
    lining(0, XE, 4.9, a, b, *EAST_Z)
for a, b in WEST:
    lining(0, XW, -4.5, a, b, *WEST_Z)
for y in BACK_DOORS:
    lining(0, XW, -4.5, y - 0.445, y + 0.445, *BACK_Z, door=True)
    doorway_step((-4.5, y - 0.445), (XW, y + 0.445))


def corner_lining(a, b, z0, z1, door=False):
    def quad(pts, facing, texture):
        room.face([corner(*q) for q in pts], np.asarray(facing) @ CHAMFER, texture)

    quad([(a, 0, z0), (a, DEEP, z0), (a, DEEP, z1), (a, 0, z1)], (1, 0, 0), BEAM)
    quad([(b, 0, z0), (b, DEEP, z0), (b, DEEP, z1), (b, 0, z1)], (-1, 0, 0), BEAM)
    quad([(a, 0, z1), (b, 0, z1), (b, DEEP, z1), (a, DEEP, z1)], (0, 0, -1), BEAM)
    quad([(a, 0, z0), (b, 0, z0), (b, DEEP, z0), (a, DEEP, z0)], (0, 0, 1), BEAM if door else PINE)
    for u0, u1, w0, w1 in ((a - 0.07, a, z0, z1 + 0.08), (b, b + 0.07, z0, z1 + 0.08), (a, b, z1, z1 + 0.08)) + (
            () if door else ((a - 0.09, b + 0.09, z0 - 0.06, z0),)):
        room.box((u0, DEEP, w0), (u1, DEEP + 0.03, w1), PINE, frame=CHAMFER, origin=P0, colour=(160, 118, 82))


for a, b in SIDE_WINDOWS:
    corner_lining(a, b, *SIDE_Z)
corner_lining(*DOOR, *DOOR_Z, door=True)
v = np.array([corner(a, d, F) for a, d in ((DOOR[0], 0.0), (DOOR[1], 0.0), (DOOR[1], DEEP), (DOOR[0], DEEP))])
room.collision.add_faces(v if np.cross(v[1] - v[0], v[2] - v[0])[2] > 0 else v[::-1], np.array([(0, 1, 2), (0, 2, 3)]), 42)


def solid_wall(at, s0, s1, holes, thick):
    """Thin solid boards on the inner face, so that nobody stands between our wall and that of the building."""
    cuts = sorted({s0, s1, *[v for h in holes for v in h]})
    for a, b in zip(cuts, cuts[1:]):
        if not any(h[0] < (a + b) / 2 < h[1] for h in holes):
            thick(a, b)


doors_w = [(y - 0.445, y + 0.445) for y in BACK_DOORS]
solid_wall(None, YS, YN, doors_w, lambda a, b: room.hard((XW - 0.06, a, F), (XW, b, 2.4)))
room.hard((XE, YS, F), (XE + 0.06, P_EAST[1], 2.4))
room.hard((XW, YN, F), (P_NORTH[0], YN + 0.06, 2.4))
room.hard((XW, YS - 0.06, F), (XE, YS, 2.4))
for a, b in ((0.107, DOOR[0]), (DOOR[1], 3.35)):
    v = np.array([corner(a, DEEP, F), corner(b, DEEP, F), corner(b, DEEP, 2.4), corner(a, DEEP, 2.4)])
    if np.cross(v[1] - v[0], v[2] - v[0]) @ IN < 0:
        v = v[::-1]
    room.collision.add_faces(v, np.array([(0, 1, 2), (0, 2, 3)]), 42)

# Beams under the tin roof, and two posts.
for y in (-5.45, -1.3, 2.7, 6.7):
    for a, b in ((XW, -1.3), (-1.3, 1.7), (1.7, XE)):
        room.box((a, y - 0.09, 3.2), (b, y + 0.09, 3.42), BEAM, skip='xX')
    for x in (XW + 0.02, XE - 0.02):
        room.box((x - 0.06, y - 0.08, 2.62), (x + 0.06, y + 0.08, 3.2), BEAM)
for x in (-1.75, 2.2):
    for a, b in ((YS, -3.4), (-3.4, 0.7), (0.7, 4.7), (4.7, P_EAST[1])):
        room.box((x - 0.07, a, 3.42), (x + 0.07, b, CEIL), BEAM, skip='yY')
POSTS = [(2.5, -1.3), (2.5, 2.7)]
for x, y in POSTS:
    room.rod((x, y, F), (x, y, 3.2), 0.11, LOG, sides=8, colour=(215, 180, 140))
    room.hard((x - 0.11, y - 0.11, F), (x + 0.11, y + 0.11, 3.2))
    for dy in (-1, 1):
        room.rod((x, y + dy * 0.09, 2.65), (x, y + dy * 0.6, 3.2), 0.05, BEAM, sides=4)
room.make('ar_barr_room')


# ---------------------------------------------------------------------------------------------------------------- wheels and lamps
def wheel(m, centre, radius, plane='xz', spokes=10, segments=16, thick=0.035, colour=(150, 112, 78)):
    """A wagon wheel. plane: the two axes in which it lies."""
    c = np.asarray(centre, float)
    a, b = (np.eye(3)['xyz'.index(k)] for k in plane)
    at = lambda k, r: c + (a * math.cos(k) + b * math.sin(k)) * r
    step = 2 * math.pi / segments
    for i in range(segments):
        m.rod(at(i * step, radius), at((i + 1) * step, radius), thick, PINE, sides=4, caps=False, colour=colour)
    for i in range(spokes):
        k = 2 * math.pi * (i + 0.5) / spokes
        m.rod(at(k, 0.07), at(k, radius - 0.02), thick * 0.55, PINE, sides=4, caps=False, colour=colour)
    normal = np.cross(a, b)
    m.rod(c - normal * 0.06, c + normal * 0.06, 0.09, IRON, sides=8, colour=BLACK)


def shade(m, x, y, z, radius=0.2):
    """A tin lamp: the rim at z, on a wire to the roof or to a wheel."""
    m.rod((x, y, z + 0.15), (x, y, z), 0.05, TIN, sides=8, end_radius=radius, caps=False, inside=True, colour=TINNED)
    m.rod((x, y, z + 0.15), (x, y, z + 0.2), 0.05, IRON, sides=8, colour=BLACK)
    m.box((x - 0.035, y - 0.035, z + 0.02), (x + 0.035, y + 0.035, z + 0.1), PLAIN, glow=True)


lamps = Model()
for x, y in LONG:
    wheel(lamps, (x, y, 2.6), 0.62, 'xy', spokes=8, segments=14, thick=0.05)
    for dx, dy in ((0.62, 0), (-0.62, 0), (0, 0.62), (0, -0.62)):
        shade(lamps, x + dx, y + dy, 2.37, 0.15)
        lamps.rod((x + dx, y + dy, 2.55), (x + dx, y + dy, 2.6), 0.012, IRON, sides=4, colour=BLACK)
        lamps.rod((x + dx, y + dy, 2.6), (x, y, CEIL), 0.008, IRON, sides=3, caps=False, colour=BLACK)
for x, y in [(3.6, y) for y in WINDOW_TABLES] + [(-1.5, 8.6), (2.6, 8.0)]:
    shade(lamps, x, y, 2.35)
    lamps.rod((x, y, 2.55), (x, y, CEIL), 0.008, IRON, sides=4, caps=False, colour=BLACK)
for x in (-3.0, -0.8, 1.6):
    shade(lamps, x, COUNTER_Y + 0.25, 2.25, 0.17)
    lamps.rod((x, COUNTER_Y + 0.25, 2.45), (x, COUNTER_Y + 0.25, CEIL), 0.008, IRON, sides=4, caps=False, colour=BLACK)
lamps.make('ar_barr_lamps')

# ---------------------------------------------------------------------------------------------------------------- the counter
bar = Model()
CX0, CX1 = XW, 3.1
for a, b in ((CX0, -2.4), (-2.4, -0.55), (-0.55, 1.3), (1.3, CX1)):
    bar.box((a, -5.72, F), (b, -5.28, F + 1.04), BOARD, skip='zZ' + ('' if a == CX0 else 'x') + ('' if b == CX1 else 'X'), tile=1.3,
            colour=(225, 190, 150))
    bar.box((a, -5.86, F + 1.04), (b, -5.12, F + 1.11), PINE, skip=('' if a == CX0 else 'x') + ('' if b == CX1 else 'X'), tile=1.4, colour=(190, 140, 95))
bar.hard((CX0, -5.74, F), (CX1, -5.26, F + 1.11))
bar.rod((CX0, -5.14, F + 0.18), (CX1, -5.14, F + 0.18), 0.025, IRON, sides=6, colour=(200, 165, 90))
for x in (-3.25, -1.45, 0.4, 2.2):
    wheel(bar, (x, -5.22, F + 0.55), 0.44, 'xz', spokes=10, segments=14, thick=0.03)


def stool(m, x, y, seat=0.74):
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        m.rod((x + dx * 0.17, y + dy * 0.17, F), (x + dx * 0.11, y + dy * 0.11, F + seat - 0.05), 0.025, PINE, sides=4, caps=False, colour=(150, 112, 78))
    for dx, dy, ex, ey in ((1, 1, -1, 1), (-1, 1, -1, -1), (-1, -1, 1, -1), (1, -1, 1, 1)):
        m.rod((x + dx * 0.15, y + dy * 0.15, F + 0.22), (x + ex * 0.15, y + ey * 0.15, F + 0.22), 0.016, IRON, sides=3, caps=False, colour=BLACK)
    m.rod((x, y, F + seat - 0.05), (x, y, F + seat), 0.18, LEATHER, sides=10, colour=(150, 110, 80))
    m.hard((x - 0.16, y - 0.16, F), (x + 0.16, y + 0.16, F + seat))


STOOLS = (-3.5, -2.45, -1.4, 0.35, 1.4, 2.45)
for x in STOOLS:
    stool(bar, x, -4.72)
# Sauce bottles and plates on the counter.
for x, colour in ((-3.0, (122, 16, 10)), (-2.86, (210, 160, 30)), (-0.7, (122, 16, 10)), (-0.56, (90, 45, 20)), (1.8, (122, 16, 10))):
    bar.rod((x, -5.3, F + 1.11), (x, -5.3, F + 1.28), 0.035, PLAIN, sides=6, colour=colour)
    bar.rod((x, -5.3, F + 1.28), (x, -5.3, F + 1.34), 0.015, PLAIN, sides=5, colour=colour)


# ------------------------------------------------------------------------------------------------------------- the grill and the kitchen
def pyramid(m, low, high, z0, z1, texture, **kw):
    """A hood: the four slanted sides from the rectangle low (x0, y0, x1, y1) at z0 to the rectangle high at z1."""
    a = [(low[0], low[1], z0), (low[2], low[1], z0), (low[2], low[3], z0), (low[0], low[3], z0)]
    b = [(high[0], high[1], z1), (high[2], high[1], z1), (high[2], high[3], z1), (high[0], high[3], z1)]
    for i, n in enumerate(((0, -1, 0.5), (1, 0, 0.5), (0, 1, 0.5), (-1, 0, 0.5))):
        j = (i + 1) % 4
        m.face([a[i], a[j], b[j], b[i]], n, texture, **kw)


kitchen = Model()
GX0, GX1, GY = -1.1, 1.5, YS + 0.95
for low, high in (((GX0, YS, F), (GX1, GY, F + 0.8)),):
    kitchen.box(low, high, BRICK, skip='zZy', tile=1.5, solid=True)
for low, high in (((GX0, YS, F + 0.8), (GX0 + 0.14, GY, F + 0.92)), ((GX1 - 0.14, YS, F + 0.8), (GX1, GY, F + 0.92)),
                  ((GX0 + 0.14, GY - 0.14, F + 0.8), (GX1 - 0.14, GY, F + 0.92))):
    kitchen.box(low, high, IRON, skip='z', colour=BLACK)
kitchen.face([(GX0 + 0.14, YS, F + 0.82), (GX1 - 0.14, YS, F + 0.82), (GX1 - 0.14, GY - 0.14, F + 0.82), (GX0 + 0.14, GY - 0.14, F + 0.82)],
             (0, 0, 1), COALS, tile=0.8, glow=True)
for x in np.arange(GX0 + 0.22, GX1 - 0.15, 0.16):
    kitchen.rod((x, YS + 0.05, F + 0.93), (x, GY - 0.14, F + 0.93), 0.012, IRON, sides=4, caps=False, colour=BLACK)
kitchen.hard((GX0, YS, F), (GX1, GY, F + 0.95))
pyramid(kitchen, (GX0 - 0.1, YS, GX1 + 0.1, GY + 0.1), (-0.25, YS, 0.65, YS + 0.55), F + 1.85, F + 2.65, IRON, colour=BLACK, tile=0.8)
for low, high in (((GX0 - 0.1, YS, F + 1.78), (GX1 + 0.1, GY + 0.1, F + 1.85)),):
    kitchen.box(low, high, IRON, skip='y', colour=(120, 90, 55))
kitchen.box((-0.25, YS, F + 2.65), (0.65, YS + 0.55, CEIL), IRON, skip='yzZ', tile=0.8, colour=BLACK)
# Wood for the fire, stacked beside the pit.
for row, count in enumerate((5, 4, 3, 2)):
    for i in range(count):
        x = 2.0 + i * 0.22 + row * 0.11
        kitchen.rod((x, YS + 0.02, F + 0.11 + row * 0.19), (x, YS + 0.6, F + 0.11 + row * 0.19), 0.105, LOG, sides=7, cap=LOGEND)
kitchen.hard((1.88, YS, F), (3.0, YS + 0.6, F + 0.6))
# A block to cut meat on, at the east wall, and an ice box in the west corner.
kitchen.box((4.02, -9.72, F + 0.82), (4.66, -8.15, F + 0.92), PINE, colour=(215, 170, 120))
for x, y in ((4.08, -9.66), (4.58, -9.66), (4.08, -8.21), (4.58, -8.21)):
    kitchen.box((x - 0.04, y - 0.04, F), (x + 0.04, y + 0.04, F + 0.82), BEAM, skip='zZ')
kitchen.box((4.08, -9.66, F + 0.25), (4.6, -8.21, F + 0.29), PINE, colour=(170, 130, 90))
kitchen.hard((4.02, -9.72, F), (4.66, -8.15, F + 0.92))
kitchen.box((-4.25, -9.75, F), (-3.35, -9.05, F + 1.75), PINE, skip='z', solid=True, colour=(176, 132, 90))
for z0, z1 in ((0.12, 1.05), (1.12, 1.68)):
    kitchen.box((-4.2, -9.05, F + z0), (-3.4, -9.03, F + z1), PINE, skip='y', colour=(206, 160, 110))
    kitchen.box((-3.52, -9.03, F + (z0 + z1) / 2 - 0.12), (-3.47, -8.99, F + (z0 + z1) / 2 + 0.12), IRON, colour=(190, 190, 190))
# A shelf with pans' hooks on the brick wall.
kitchen.box((-3.1, YS, F + 1.55), (-1.5, YS + 0.3, F + 1.6), PINE, colour=(170, 130, 90))
for x in (-2.95, -1.65):
    kitchen.box((x - 0.025, YS, F + 1.3), (x + 0.025, YS + 0.22, F + 1.55), BEAM)
for x, r in ((-2.9, 0.13), (-2.45, 0.16), (-1.95, 0.12)):
    kitchen.rod((x, YS + 0.04, F + 1.25), (x, YS + 0.07, F + 1.25), r, IRON, sides=10, colour=BLACK)
    kitchen.rod((x, YS + 0.05, F + 1.25 + r), (x, YS + 0.05, F + 1.53), 0.012, IRON, sides=4, colour=BLACK)
for x in (-2.8, -2.35, -1.85):
    kitchen.rod((x, YS + 0.15, F + 1.6), (x, YS + 0.15, F + 1.82), 0.09, PLAIN, sides=8, colour=(120, 140, 160))
kitchen.make('ar_barr_grill')
bar.make('ar_barr_bar')


# ---------------------------------------------------------------------------------------------------------------- tables
def check_picture():
    """A red and white checked cloth."""
    im = Image.new('RGB', (128, 128), (226, 216, 196))
    a = np.asarray(im).astype(float)
    red = np.array((162, 40, 32), float)
    band = (np.arange(128) // 16) % 2 == 0
    for mask, k in ((band[:, None] & band[None, :], 1.0), (band[:, None] ^ band[None, :], 0.55)):
        a[mask] = a[mask] * (1 - k) + red * k
    a += np.random.default_rng(5).normal(0, 7, (128, 128, 1))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


p.texture('br_check', check_picture(), plain=True)
dining = Model()
for x, y in LONG:
    y0, y1 = y - 1.3, y + 1.3
    for i in range(4):  # four planks
        dining.box((x - 0.46 + i * 0.232, y0, F + 0.71), (x - 0.46 + i * 0.232 + 0.224, y1, F + 0.77), PINE, colour=(205, 158, 108), tile=1.7)
    dining.box((x - 0.2, y0 + 0.25, F + 0.77), (x + 0.2, y1 - 0.25, F + 0.775), 'br_check', skip='z', tile=0.6)
    for yy in (y0 + 0.25, y1 - 0.25):
        for side in (-1, 1):
            dining.rod((x + side * 0.38, yy, F), (x - side * 0.2, yy, F + 0.71), 0.05, BEAM, sides=4)
        dining.box((x - 0.42, yy - 0.04, F + 0.63), (x + 0.42, yy + 0.04, F + 0.71), BEAM)
    dining.hard((x - 0.44, y0, F), (x + 0.44, y1, F + 0.77))
    dining.hard((x - 0.12, y0 + 0.1, F), (x + 0.12, y1 - 0.1, F + 0.6))  # filled, not only the faces of the box above
    for side in (-1, 1):
        bx = x + side * 0.74
        dining.box((bx - 0.15, y0, F + 0.41), (bx + 0.15, y1, F + 0.46), PINE, colour=(180, 134, 90), tile=1.7)
        for yy in (y0 + 0.2, y, y1 - 0.2):
            dining.box((bx - 0.12, yy - 0.03, F), (bx + 0.12, yy + 0.03, F + 0.41), BEAM, skip='zZ')
        dining.hard((bx - 0.15, y0, F), (bx + 0.15, y1, F + 0.46))


def chair(m, x, y, look):
    """A plank chair. look: +1 or -1 along y, the way someone on it looks."""
    for dx in (-0.18, 0.18):
        m.box((x + dx - 0.025, y + look * 0.16 - 0.025, F), (x + dx + 0.025, y + look * 0.16 + 0.025, F + 0.43), BEAM, skip='zZ')
        m.box((x + dx - 0.025, y - look * 0.18 - 0.025, F), (x + dx + 0.025, y - look * 0.18 + 0.025, F + 0.98), BEAM, skip='z')
    m.box((x - 0.21, y - 0.21, F + 0.43), (x + 0.21, y + 0.21, F + 0.47), PINE, colour=(180, 134, 90))
    for z in (0.68, 0.86):
        m.box((x - 0.155, y - look * 0.19 - 0.012, F + z), (x + 0.155, y - look * 0.19 + 0.012, F + z + 0.1), PINE, colour=(180, 134, 90), skip='xX')
    m.hard((x - 0.21, y - 0.21, F), (x + 0.21, y + 0.21, F + 0.47))
    m.hard((x - 0.2, y - look * 0.19 - 0.03, F + 0.47), (x + 0.2, y - look * 0.19 + 0.03, F + 0.98))


for y in WINDOW_TABLES:
    dining.box((3.2, y - 0.4, F + 0.72), (4.0, y + 0.4, F + 0.76), 'br_check', tile=0.6)
    dining.box((3.23, y - 0.37, F + 0.67), (3.97, y + 0.37, F + 0.72), BEAM, skip='Z')
    dining.rod((3.6, y, F), (3.6, y, F + 0.68), 0.06, BEAM, sides=6)
    dining.box((3.33, y - 0.04, F), (3.87, y + 0.04, F + 0.05), BEAM)
    dining.box((3.56, y - 0.27, F), (3.64, y + 0.27, F + 0.05), BEAM)
    dining.hard((3.2, y - 0.4, F), (4.0, y + 0.4, F + 0.76))
    dining.hard((3.45, y - 0.2, F), (3.75, y + 0.2, F + 0.6))
    for look in (1, -1):
        chair(dining, 3.6, y - look * 0.66, look)
    # a candle glass and two bottles of sauce
    dining.rod((3.95, y - 0.05, F + 0.76), (3.95, y - 0.05, F + 0.92), 0.028, PLAIN, sides=6, colour=(122, 16, 10))
    dining.rod((3.95, y + 0.06, F + 0.76), (3.95, y + 0.06, F + 0.9), 0.028, PLAIN, sides=6, colour=(200, 150, 30))
# A barrel as a table in the north-west corner, with two stools.
BARREL = (-2.9, 7.7)
dining.rod((*BARREL, F), (*BARREL, F + 0.45), 0.27, BOARD, sides=10, end_radius=0.34, caps=False, colour=(200, 150, 110))
dining.rod((*BARREL, F + 0.45), (*BARREL, F + 0.9), 0.34, BOARD, sides=10, end_radius=0.27, caps=False, colour=(200, 150, 110))
for z, r in ((0.12, 0.29), (0.42, 0.342), (0.76, 0.3)):
    dining.rod((*BARREL, F + z), (*BARREL, F + z + 0.05), r + 0.005, IRON, sides=10, caps=False, colour=BLACK)
dining.rod((*BARREL, F + 0.9), (*BARREL, F + 0.95), 0.44, PINE, sides=12, colour=(190, 140, 95))
dining.hard((BARREL[0] - 0.33, BARREL[1] - 0.33, F), (BARREL[0] + 0.33, BARREL[1] + 0.33, F + 0.95))
stool(dining, BARREL[0], BARREL[1] + 0.75, 0.5)
stool(dining, BARREL[0] + 0.75, BARREL[1], 0.5)
# Bales of hay by the north wall.
for x, y, z in ((-4.2, 9.5, 0.0), (-3.2, 9.5, 0.0), (-3.75, 9.55, 0.45)):
    dining.box((x, y, F + z), (x + 0.95, y + 0.6, F + z + 0.45), HAY, skip='z', tile=0.7, solid=True)
dining.make('ar_barr_tables')


# ---------------------------------------------------------------------------------------------------------------- signs and pictures
def font(size, name='georgiab'):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % name, size)


def worn(picture, seed):
    rng = np.random.default_rng(seed)
    a = np.asarray(picture.convert('RGB'), float)
    h, w = a.shape[:2]
    stains = np.asarray(Image.fromarray(rng.integers(0, 255, (9, 9), np.uint8)).resize((w, h), Image.BICUBIC), float)
    a = a * (0.84 + 0.16 * stains[..., None] / 255) + rng.normal(0, 6, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def middle(d, width, y, text, size, colour, face='georgiab'):
    f = font(size, face)
    assert d.textlength(text, font=f) <= width * 0.9, text
    d.text(((width - d.textlength(text, font=f)) / 2, y), text, font=f, fill=colour)


def boards(w, h, seed):
    """A painted board: the planks of the game, darkened."""
    wood = pictures.crop('alleystuff', 'planks01', size=(w, h)).convert('RGB')
    return Image.fromarray((np.asarray(wood) * np.array((0.42, 0.33, 0.27))).astype(np.uint8))


def menu(title, items, seed):
    im = boards(512, 384, seed)
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 503, 375), outline=(206, 170, 100), width=5)
    middle(d, 512, 22, title, 44, (240, 205, 120))
    f = font(30)
    for i, (what, price) in enumerate(items):
        y = 100 + 52 * i
        d.text((36, y), what, font=f, fill=(238, 230, 208))
        d.text((476 - d.textlength(price, font=f), y), price, font=f, fill=(238, 230, 208))
    return worn(im, seed).resize((512, 512), Image.LANCZOS)


p.texture('br_menu1', menu('FROM THE PIT', (('T-Bone', '8.50'), ('Rib Eye', '9.00'), ('Smoked Ribs', '6.75'), ('Brisket Plate', '5.50'),
                                            ('Half Chicken', '4.25')), 1))
p.texture('br_menu2', menu('ON THE SIDE', (('Pit Beans', '.75'), ('Baked Potato', '.90'), ('Corn on the Cob', '.60'), ('Sprunk', '.75'),
                                           ('Pie, a slice', '1.50')), 2))


def bull_sign():
    im = boards(512, 256, 3)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 501, 245), outline=(206, 170, 100), width=6)
    middle(d, 512, 36, 'PLEASE DO NOT', 46, (238, 230, 208))
    middle(d, 512, 100, 'FEED THE BULL', 46, (240, 205, 120))
    middle(d, 512, 164, 'ON THE ROOF', 46, (238, 230, 208))
    return worn(im, 3)


def seat_sign():
    im = boards(512, 128, 4)
    d = ImageDraw.Draw(im)
    middle(d, 512, 34, 'SEAT YOURSELF', 50, (240, 205, 120))
    return worn(im, 4)


p.texture('br_bull', bull_sign())
p.texture('br_seat', seat_sign())


def photo(name, eye, target, **kw):
    path = os.path.join(os.path.dirname(__file__), '..', 'out', p.name, 'photo_%s.png' % name)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pictures.photo(eye, target, (512, 384), **kw).save(path)
    return Image.open(path).convert('RGB')


def framed(image, caption, seed):
    im = Image.new('RGB', (512, 448), (226, 214, 186))
    im.paste(image.resize((472, 354), Image.LANCZOS), (20, 20))
    d = ImageDraw.Draw(im)
    middle(d, 512, 390, caption, 30, (56, 40, 28))
    return worn(im, seed).resize((512, 512), Image.LANCZOS)


# Old photos of the town and the land around it, taken in the game.
p.texture('br_photo1', framed(photo('bull', (-836, 1556, 28), (-861, 1527, 28), radius=120, old=True, fov=65), 'Up he goes - 1961', 5))
p.texture('br_photo2', framed(photo('town', (-700, 1620, 75), (-820, 1520, 25), radius=300, old=True, fov=70), 'Las Barrancas', 6))
p.texture('br_photo3', framed(photo('dam', (-690, 1880, 45), (-700, 2080, 30), radius=450, old=True, fov=75, lod=True), 'The Sherman Dam', 7))
p.texture('br_photo4', framed(photo('church', (-930, 1490, 40), (-800, 1600, 22), radius=300, old=True, fov=65), 'Main Street', 8))

art = Model()


def hang(texture, at, n, width, height, frame=True):
    """A flat thing on a wall: `at` is its middle on the wall, n the direction into the room."""
    at, n = np.asarray(at, float), np.asarray(n, float)
    n = n / np.linalg.norm(n)
    right = np.cross((0, 0, 1), n)
    up = np.array((0, 0, 1.0))
    q = lambda u, v, d: at + right * u + up * v + n * d
    x, y = width / 2, height / 2
    deep = 0.035
    art.face([q(-x, -y, deep), q(x, -y, deep), q(x, y, deep), q(-x, y, deep)], n, texture, uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    for (u0, v0), (u1, v1), out in (((-x, -y), (x, -y), -up), ((x, -y), (x, y), right), ((x, y), (-x, y), up), ((-x, y), (-x, -y), -right)):
        art.face([q(u0, v0, 0), q(u1, v1, 0), q(u1, v1, deep), q(u0, v0, deep)], out, BEAM, uv=[(0, 0), (1, 0), (1, 0.1), (0, 0.1)])


hang('br_photo1', (XW, -3.9, 1.75), (1, 0, 0), 0.9, 0.79)
hang('br_photo2', (XW, 3.05, 1.75), (1, 0, 0), 1.2, 1.05)
hang('br_photo3', (XE, -1.3, 1.75), (-1, 0, 0), 0.9, 0.79)
hang('br_photo4', (XE, 2.65, 1.75), (-1, 0, 0), 0.9, 0.79)
hang('br_bull', (XE, 6.55, 1.75), (-1, 0, 0), 1.2, 0.6)
hang('br_seat', (0.95, YN, 1.95), (0, -1, 0), 1.1, 0.275)
# The menu and the name of the house hang from the beam over the counter.
for texture, x, width, height in (('br_menu1', -2.35, 1.5, 1.12), ('des_bullsign', -0.1, 2.1, 0.86), ('br_menu2', 2.15, 1.5, 1.12)):
    z = 3.2 - 0.06 - height / 2
    hang(texture, (x, -5.45, z), (0, 1, 0), width, height)
    art.box((x - width / 2, -5.47, z - height / 2), (x + width / 2, -5.45, z + height / 2), BEAM, skip='Y')
    for dx in (-width / 2 + 0.1, width / 2 - 0.1):
        art.rod((x + dx, -5.45, z + height / 2), (x + dx, -5.45, 3.2), 0.008, IRON, sides=4, caps=False, colour=BLACK)
# Wagon wheels on the walls.
wheel(art, (XE - 0.06, -5.0, 1.85), 0.55, 'yz', spokes=12)
wheel(art, (XW + 0.06, 8.9, 1.9), 0.62, 'yz', spokes=12)
# Branding irons over the wood pile.
for i, x in enumerate((2.0, 2.3, 2.6)):
    art.rod((x, YS + 0.04, F + 1.1), (x, YS + 0.04, F + 1.95), 0.014, IRON, sides=4, colour=BLACK)
    for a, b in (((-0.08, 0), (0.08, 0)), ((0.08, 0), (0.08, -0.13)), ((0.08, -0.13), (-0.08, -0.13)), ((-0.08, -0.13), (-0.08, 0)))[: 4 - i % 2]:
        art.rod((x + a[0], YS + 0.04, F + 1.1 + a[1]), (x + b[0], YS + 0.04, F + 1.1 + b[1]), 0.012, IRON, sides=4, colour=BLACK)
art.box((1.85, YS, F + 1.95), (2.75, YS + 0.06, F + 2.02), BEAM)
art.make('ar_barr_walls')


# ---------------------------------------------------------------------------------------------------------------- outside: the windows
def cream_bars():
    out = Model()
    cream = (228, 214, 178)
    for a, b in EAST:
        z0, z1 = EAST_Z
        x0, x1 = 4.87, 4.905
        out.box((x0, (a + b) / 2 - 0.012, z0), (x1, (a + b) / 2 + 0.012, z1), PLAIN, colour=cream, skip='zZ')
        for k, thick in ((0.26, 0.012), (0.5, 0.035), (0.74, 0.012)):
            z = z0 + (z1 - z0) * k
            out.box((x0, a, z - thick), (x1, b, z + thick), PLAIN, colour=cream, skip='yY')
        for y in (a + 0.008, b - 0.008):
            out.box((x0, y - 0.015, z0), (x1, y + 0.015, z1), PLAIN, colour=cream, skip='zZ')
    for a, b in WEST:
        z0, z1 = WEST_Z
        for y in np.linspace(a, b, 7):
            out.box((-4.535, y - 0.012, z0 - 0.05), (-4.512, y + 0.012, z1 + 0.05), PLAIN, colour=(196, 196, 190), skip='zZ')
        for z in (z0 + 0.12, z1 - 0.12):
            out.box((-4.52, a - 0.05, z - 0.015), (-4.505, b + 0.05, z + 0.015), PLAIN, colour=(196, 196, 190))
    out.make('ar_barr_frames')


cream_bars()


def glass_picture():
    y, x = np.mgrid[0:64, 0:64] / 63.0
    band = np.exp(-((x + y - 0.8) / 0.22) ** 2)
    a = np.zeros((64, 64, 4))
    a[..., :3] = (170, 196, 208)
    a[..., 3] = 30 + 20 * band
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


p.texture('br_glass', glass_picture(), plain=True)
glass = Model()
FIT = [(0, 1), (1, 1), (1, 0), (0, 0)]
for x, spans, (z0, z1) in ((4.86, EAST, EAST_Z), (-4.46, WEST, WEST_Z)):
    for a, b in spans:
        glass.face([(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)], (1 if x > 0 else -1, 0, 0), 'br_glass', uv=FIT)
for a, b in SIDE_WINDOWS:
    z0, z1 = SIDE_Z
    glass.face([corner(a, 0.05, z0), corner(b, 0.05, z0), corner(b, 0.05, z1), corner(a, 0.05, z1)], -IN, 'br_glass', uv=FIT)
glass.make('ar_barr_glass', double=True)


# ---------------------------------------------------------------------------------------------------------------- things of the game
def stand(number, x, y, bottom, turn=0):
    """A model of the game with its middle over (x, y) and its lowest point at `bottom`, turned counter-clockwise."""
    thing = p.add(number, (0, 0, 0))
    thing.rows = scene.move([thing], turn, thing.position, thing.position)[0].rows
    v = p.building.local(np.vstack([thing.world(q.v) for q in thing.parts]))
    move = np.array([x, y, bottom]) - ((v.min(0) + v.max(0)) / 2 * (1, 1, 0) + (0, 0, v[:, 2].min()))
    thing.position = local(*(p.building.local(thing.position) + move))
    return thing


JUKE = (-1.5, YN - 0.32)
stand(1732, *JUKE, F)
stand(1736, -3.0, YN - 0.33, 1.95, 0)  # a stag's head over the bales
stand(2369, 2.55, -5.55, F + 1.11, 180)  # the till: its keys, at the +y of the model, face the waitress behind the counter
stand(2500, -3.9, -5.55, F + 1.11, 180)  # coffee
for x in (-0.55, 0.05, 0.75):
    stand(2804, x, YS + 0.45, F + 0.945, 90 if x < 0.5 else 70)  # steaks on the grill
stand(2804, 4.35, -8.7, F + 0.92, 20)
stand(2829, -1.75, -2.1, F + 0.775)
stand(2831, -1.75, 0.45, F + 0.775)
stand(2829, -1.75, 5.1, F + 0.775, 90)
stand(2829, 3.5, 4.58, F + 0.76, 180)
for x, y, z in ((-1.55, -3.3, F + 0.775), (-1.95, 1.3, F + 0.775), (-1.6, 3.8, F + 0.775), (-2.8, 7.6, F + 0.95), (-3.05, 7.85, F + 0.95), (-0.3, -5.45, F + 1.11),
                (3.4, -3.15, F + 0.76)):
    stand(1950, x, y, z)

# ---------------------------------------------------------------------------------------------------------------- the building
building = p.building
keep_out = []
for q in building.parts:
    v = building.local(building.world(q.v))
    drop = []
    for i, f in enumerate(q.t):
        c = v[f].mean(0)
        tex = q.texture(i)
        inside = -4.4 < c[0] < 4.8 and -9.9 < c[1] < 10.3 and (c - P0) @ IN > 0.12 and c[2] < 2.6
        if tex in ('des_backdoor1', 'des_creamshopdoor') or tex == 'des_ntwnwall1' and inside:
            drop.append(i)
    keep_out.append(q.keep([i for i in range(len(q.t)) if i not in drop]))
parts = keep_out
holes = [((4.6, a, EAST_Z[0]), (5.05, b, EAST_Z[1])) for a, b in EAST] + [((-4.65, a, WEST_Z[0]), (-4.2, b, WEST_Z[1])) for a, b in WEST] + \
    [((-4.65, y - 0.445, BACK_Z[0]), (-4.2, y + 0.445, BACK_Z[1])) for y in BACK_DOORS]
for low, high in holes:
    parts = [cut.part(q, low, high) if len(q.t) else q for q in parts]
for (a, b), (z0, z1) in [(w, SIDE_Z) for w in SIDE_WINDOWS] + [(DOOR, DOOR_Z)]:
    parts = [cut.part(q, (a, -0.15, z0), (b, 0.3, z1), CHAMFER, P0) if len(q.t) else q for q in parts]
parts = [q for q in parts if len(q.t)]
solid = building.collision
solid = cut.collision(solid, (XW, YS, 0.04), (XE, P_EAST[1], 3.9))
solid = cut.collision(solid, (XW, P_EAST[1], 0.04), (P_NORTH[0], YN, 3.9))
solid = cut.collision(solid, (0.1, DEEP - 0.02, 0.04), (3.36, 5.5, 2.7), CHAMFER, P0)
solid = cut.collision(solid, (DOOR[0], -0.2, 0.04), (DOOR[1], 0.5, DOOR_Z[1]), CHAMFER, P0)
for y in BACK_DOORS:
    solid = cut.collision(solid, (-4.7, y - 0.445, 0.04), (-4.1, y + 0.445, BACK_Z[1]))
p.change_building(parts, solid)

# ---------------------------------------------------------------------------------------------------------------- doors and the zone
# The painted door of the front is a real door of the map in a painted corner: we turn it into a see-through one.
p.swap_door('gen_doorshop3')
back = [p.door('worn', (-4.40, y - 0.475, 0.06), 90) for y in BACK_DOORS]
p.remove_door('REST2', -857.938, 1535.56)
p.date_door('REST2')

low, high = p.box()
mid = local((XW + XE) / 2, (YS + YN) / 2, 0)
box = '%.2f,%.2f,%.1f, %.2f,%.2f,%.1f' % (mid[0] - (XE - XW) / 2 - 0.2, mid[1] - (YN - YS) / 2 - 0.2, low[2] - 0.3,
                                          mid[0] + (XE - XW) / 2 + 0.2, mid[1] + (YN - YS) / 2 + 0.2, high[2] + 0.3)
p.ini = '''[Indoor.RestaurantBarrancas]
Box=%s
Name=REST2
Sky=4
Windows=1
''' % box

# A radio station with country music from the jukebox.
music.add(p, 'jukebox', (JUKE[0], JUKE[1] - 0.2, F + 1.55), 'K-Rose', hours=(11, 23), volume=0.5, reach=16)

# ---------------------------------------------------------------------------------------------------------------- people
GROUND = 0.0


def ped(x, y, z=F + 1.0):
    return '%.2f,%.2f,%.2f' % tuple(local(x, y, z))


def heading(dx, dy):
    return round(math.degrees(math.atan2(-dx, dy))) % 360


# (model, x, y, height over a standing person, look, animation, what they do). The loops of FOOD have the body 35 cm low.
CROWD = [(168, 0.25, -8.4, 0.0, (0, -1), 'INT_SHOP, shop_loop', 'the cook, turns the steaks on the grill'),
         (93, 1.0, -6.2, 0.0, (0, 1), 'BAR, Barserve_loop', 'the waitress, behind the counter'),
         (161, -2.48, -2.6, 0.35, (1, 0), 'FOOD, FF_Sit_Eat1', 'eats at the first long table'),
         (157, -1.02, -2.6, 0.35, (-1, 0), 'FOOD, FF_Sit_Look', 'sits across from that guest'),
         (15, -1.02, 4.4, 0.35, (-1, 0), 'FOOD, FF_Sit_Eat2', 'eats at the second long table'),
         (159, -1.4, -4.72, 0.25, (0, -1), 'INT_OFFICE, OFF_Sit_Drink', 'drinks on a stool at the counter'),
         (131, -2.05, 7.7, 0.25, (-1, 0), 'INT_OFFICE, OFF_Sit_Idle_Loop', 'sits at the barrel'),
         (44, -2.9, 8.5, 0.25, (0, -1), 'GANGS, prtial_gngtlkA', 'talks to the guest at the barrel')]
p.ini += '\n[Crowd.RestaurantBarrancas]\nCenter=%s\nRadius=45\n' % ped(0.0, 0.0) + ''.join(
    'Ped%d=%d, %s, %d\nPed%dAnim=%s\n' % (i + 1, c[0], ped(c[1], c[2], F + 1 + c[3]), heading(*c[4]), i + 1, c[5]) for i, c in enumerate(CROWD))

# Guests from the street: in at the corner door, down the wide aisle to the counter, a window table and the jukebox.
NODES = [tuple(corner(1.74, -1.4, 0)[:2]), tuple(corner(1.74, 1.15, 0)[:2]), (1.2, 6.2), (1.2, 2.0), (1.2, -1.9), (1.2, -4.3),
         (2.45, -4.0), (-0.9, 8.6), (2.6, 0.66)]
LINKS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (3, 8), (4, 9)]
SPOTS = [(6, (0, -1)), (8, (-0.6, 1)), (9, (1, 0)), (7, (0, -1))]  # the counter, the jukebox, a window, the till
EXITS = [(-3.0, 17.0), (-9.0, 17.0)]  # round the north end of the building, behind the wall without windows
p.ini += '''
[Shop.RestaurantBarrancas]
Center=%s
Radius=45
PickRadius=30
Max=2
Interval=20,50
Outside=1
Exit1=%s
Exit2=%s
%s
Links=%s
%s
Pay=7, %d
''' % (ped(0.0, 2.0), *[ped(x, y, GROUND + 1.0) for x, y in EXITS],
       '\n'.join('Node%d=%s' % (i + 1, ped(x, y, F + 1.0 if i else GROUND + 1.0)) for i, (x, y) in enumerate(NODES)),
       ','.join('%d-%d' % q for q in LINKS), '\n'.join('Spot%d=%d, %d' % (i + 1, n, heading(*d)) for i, (n, d) in enumerate(SPOTS)),
       heading(0, -1))

# ---------------------------------------------------------------------------------------------------------------- what must work
for name in ('des_ntwnwin3', 'des_creamshopwin', 'des_hooswin2'):
    p.explain(name + ' is still painted glass', 'only the painted wooden frame around each window is left of it, the pane is cut out '
              'and is real glass')
p.street = local(*corner(1.74, -1.5, 0.6))
p.opening((DOOR[0], 0.0, DOOR_Z[0]), (DOOR[1], DEEP + 0.03, DOOR_Z[1]))
p.openings[-1].update(rows=CHAMFER @ p.building.rows, origin=local(*P0))
for a, b in SIDE_WINDOWS:
    p.opening((a, 0.0, SIDE_Z[0]), (b, DEEP + 0.03, SIDE_Z[1]))
    p.openings[-1].update(rows=CHAMFER @ p.building.rows, origin=local(*P0))
for a, b in EAST:
    p.opening((XE - 0.03, a, EAST_Z[0]), (4.9, b, EAST_Z[1]), axis=0)
for a, b in WEST:
    p.opening((-4.5, a, WEST_Z[0]), (XW + 0.03, b, WEST_Z[1]), axis=0)
for y in BACK_DOORS:
    p.opening((-4.5, y - 0.445, BACK_Z[0]), (XW + 0.03, y + 0.445, BACK_Z[1]), axis=0)
g = lambda x, y: local(x, y, F + 0.55)
p.goals = {'inside the door': local(*corner(1.74, 1.2, F + 0.55)), 'middle of the aisle': g(1.2, 0.0), 'at the counter': g(0.9, -4.3),
           'behind the counter': g(1.0, -6.6), 'in front of the grill': g(0.2, -8.2), 'at the jukebox': g(-1.5, 9.1),
           'west of the long tables': g(-3.4, 0.0), 'by a window table': g(2.8, 0.66), 'behind the back door': local(-5.2, BACK_DOORS[1], 0.6)}
e = lambda x, y: local(x, y, F + 1.65)
EYES = [e(x, y) for x, y in ((2.7, 8.2), (1.2, 8.8), (1.2, 4.0), (1.2, -0.5), (1.2, -4.0), (-3.4, -4.2), (-3.4, 0.3), (-3.3, 5.2),
                             (-1.0, 8.0), (3.9, -5.6), (0.5, -7.0), (-3.3, -7.3), (3.6, 2.6), (-0.3, 0.0))]


def look(eye, target, size=(800, 500), fov=75, **kw):
    return scene.picture(p.things(), local(*eye), local(*target), size, fov, **kw)


def progress():
    path = os.path.join(p.save(), 'progress.png')
    look((0.7, 7.9, 2.45), (-0.3, -4.5, 0.9), (1600, 900), 88).save(path + '.new.png')
    os.replace(path + '.new.png', path)


def sheet(name, views):
    im = Image.new('RGB', (1600, 500 * ((len(views) + 1) // 2)))
    for i, view in enumerate(views):
        im.paste(view, (800 * (i % 2), 500 * (i // 2)))
    im.save(os.path.join(os.path.dirname(__file__), '..', 'out', p.name, name + '.png'))


if __name__ == '__main__':
    progress()
    print(p.save(), 'zone box:', box)
    if 'views' not in sys.argv:
        problems = p.check(EYES)
        print('\n'.join(map(str, problems)) or 'every check passed')
        sys.exit()
    sheet('views', [look((1.6, 8.3, 1.9), (-1.0, -3.0, 0.9), fov=85), look((1.3, -4.3, 1.9), (-1.0, 4.0, 0.9), fov=85),
                    look((1.9, -2.6, 2.0), (-1.5, -7.5, 1.2), fov=85), look((-2.6, -6.4, 1.9), (1.5, -9.3, 0.9), fov=80),
                    look((-3.6, -4.2, 1.9), (3.5, 2.0, 0.9), fov=85), look((3.6, 2.8, 2.0), (-4.0, -2.0, 1.0), fov=85),
                    look((0.3, 5.4, 1.9), (-3.5, 9.5, 0.8), fov=80), look((-2.0, 6.0, 1.9), (3.5, 9.6, 1.2), fov=85)])
    sheet('outside', [look((13, 17, 2.0), (2, 6, 1.4), fov=60), look((7.6, 12.0, 1.7), (3.4, 9.2, 1.3), fov=60),
                      look((12, -3.0, 1.8), (4.8, -0.5, 1.5), fov=60), look((7.3, -2.0, 1.7), (4.7, -3.4, 1.5), fov=55),
                      look((-13, 0.0, 1.8), (-4.5, -1.0, 1.4), fov=75), look((-6.8, 3.6, 1.7), (-4.4, 1.0, 1.4), fov=70),
                      look((16, 16, 8), (0, 0, 2), fov=60), look((0, -0.2, 32), (0, 0, 0), fov=45, cut=BASE[2] + 2.8)])
